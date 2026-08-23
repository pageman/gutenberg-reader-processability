#!/usr/bin/env python3
"""Signed push-webhook verifier for a pinned public Gutenberg release.

This service is deployable outside GitHub Actions. It accepts only signed push
events for the configured repository and main branch, checks out the event SHA,
runs a separately trusted read-only verifier, writes a report, and can optionally
post a GitHub commit status using a narrowly scoped credential held by the host.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOST = os.environ.get("WEBHOOK_BIND_HOST", "127.0.0.1")
PORT = int(os.environ.get("WEBHOOK_PORT", "8080"))
SECRET = os.environ.get("WEBHOOK_SECRET", "")
REPOSITORY = os.environ.get("VERIFIED_REPOSITORY", "pageman/gutenberg-reader-processability")
REPOSITORY_URL = os.environ.get("VERIFIED_REPOSITORY_URL", "https://github.com/pageman/gutenberg-reader-processability.git")
BRANCH = os.environ.get("VERIFIED_BRANCH", "main")
REPORT_DIR = Path(os.environ.get("VERIFIER_REPORT_DIR", "./webhook-reports")).resolve()
TIMEOUT_SECONDS = int(os.environ.get("VERIFIER_TIMEOUT_SECONDS", "120"))
STATUS_TOKEN = os.environ.get("GITHUB_STATUS_TOKEN", "")
SHA_PATTERN = re.compile(r"^[0-9a-f]{40,64}$")
MAX_BODY_BYTES = 1_000_000
TRUSTED_VERIFIER = Path(__file__).with_name("trusted_verify_release.py").resolve()


def post_status(sha: str, state: str, description: str, target_url: str = "") -> None:
    """Post an optional commit status; the host must provide a narrowly scoped token."""
    if not STATUS_TOKEN:
        return
    payload = {"state": state, "context": "external/frozen-release-verifier", "description": description[:140]}
    if target_url:
        payload["target_url"] = target_url
    request = urllib.request.Request(
        f"https://api.github.com/repos/{REPOSITORY}/statuses/{sha}",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Accept": "application/vnd.github+json", "Authorization": f"Bearer {STATUS_TOKEN}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=15) as response:
        if response.status >= 300:
            raise RuntimeError(f"Commit-status request returned HTTP {response.status}")


def verify_signature(body: bytes, header: str) -> bool:
    expected = "sha256=" + hmac.new(SECRET.encode("utf-8"), body, hashlib.sha256).hexdigest()
    return bool(header) and hmac.compare_digest(expected, header)


def run_verification(sha: str) -> None:
    started = time.time()
    report: dict[str, object] = {"repository": REPOSITORY, "commit_sha": sha, "branch": BRANCH, "started_at_epoch": started}
    try:
        with tempfile.TemporaryDirectory(prefix="gutenberg-webhook-") as temporary:
            checkout = Path(temporary) / "checkout"
            subprocess.run(["git", "clone", "--no-checkout", "--depth", "1", REPOSITORY_URL, str(checkout)], check=True, timeout=TIMEOUT_SECONDS, capture_output=True, text=True)
            subprocess.run(["git", "-C", str(checkout), "fetch", "--depth", "1", "origin", sha], check=True, timeout=TIMEOUT_SECONDS, capture_output=True, text=True)
            subprocess.run(["git", "-C", str(checkout), "checkout", "--detach", sha], check=True, timeout=TIMEOUT_SECONDS, capture_output=True, text=True)
            trusted_output = Path(temporary) / "trusted-report.json"
            completed = subprocess.run([sys.executable, str(TRUSTED_VERIFIER), str(checkout), "--output", str(trusted_output)], timeout=TIMEOUT_SECONDS, capture_output=True, text=True)
            report["trusted_verifier"] = json.loads(trusted_output.read_text(encoding="utf-8")) if trusted_output.exists() else {"status": "fail", "stderr": completed.stderr[-2000:]}
            report["stdout_tail"] = completed.stdout[-2000:]
            report["stderr_tail"] = completed.stderr[-2000:]
            report["status"] = "pass" if completed.returncode == 0 and report["trusted_verifier"].get("status") == "pass" else "fail"
    except Exception as error:  # Report the execution boundary; never expose secrets.
        report["status"] = "fail"
        report["error"] = f"{type(error).__name__}: {error}"
    report["finished_at_epoch"] = time.time()
    report["duration_seconds"] = round(report["finished_at_epoch"] - started, 3)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    destination = REPORT_DIR / f"{sha}.json"
    destination.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    post_status(sha, "success" if report["status"] == "pass" else "failure", "Frozen release verification " + report["status"], str(destination))


class Handler(BaseHTTPRequestHandler):
    server_version = "FrozenReleaseVerifier/1.0"

    def json_response(self, status: HTTPStatus, payload: dict[str, object]) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/healthz":
            self.json_response(HTTPStatus.OK, {"status": "ok", "repository": REPOSITORY, "branch": BRANCH})
        else:
            self.json_response(HTTPStatus.NOT_FOUND, {"status": "not_found"})

    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/github-webhook":
            self.json_response(HTTPStatus.NOT_FOUND, {"status": "not_found"})
            return
        if not SECRET:
            self.json_response(HTTPStatus.SERVICE_UNAVAILABLE, {"status": "misconfigured"})
            return
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0 or length > MAX_BODY_BYTES:
            self.json_response(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, {"status": "invalid_body_size"})
            return
        body = self.rfile.read(length)
        if not verify_signature(body, self.headers.get("X-Hub-Signature-256", "")):
            self.json_response(HTTPStatus.UNAUTHORIZED, {"status": "invalid_signature"})
            return
        if self.headers.get("X-GitHub-Event") != "push":
            self.json_response(HTTPStatus.ACCEPTED, {"status": "ignored_event"})
            return
        event = json.loads(body.decode("utf-8"))
        sha = event.get("after", "")
        allowed = event.get("repository", {}).get("full_name") == REPOSITORY and event.get("ref") == f"refs/heads/{BRANCH}" and not event.get("deleted", False) and bool(SHA_PATTERN.fullmatch(sha))
        if not allowed:
            self.json_response(HTTPStatus.ACCEPTED, {"status": "ignored_push"})
            return
        try:
            post_status(sha, "pending", "Frozen release verification queued")
        except Exception:
            self.json_response(HTTPStatus.SERVICE_UNAVAILABLE, {"status": "status_api_unavailable"})
            return
        threading.Thread(target=run_verification, args=(sha,), daemon=True).start()
        self.json_response(HTTPStatus.ACCEPTED, {"status": "queued", "commit_sha": sha})

    def log_message(self, format: str, *args: object) -> None:
        print("webhook", format % args, flush=True)


if __name__ == "__main__":
    if not shutil.which("git"):
        raise SystemExit("git is required by the webhook verifier")
    print(f"Listening on http://{HOST}:{PORT}/github-webhook for {REPOSITORY}:{BRANCH}", flush=True)
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
