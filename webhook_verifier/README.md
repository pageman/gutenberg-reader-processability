# External Webhook Verifier

This package provides a no-GitHub-Actions verification service. It uses only the Python standard library and Git. It receives signed GitHub `push` webhooks, accepts only `pageman/gutenberg-reader-processability` pushes to `main`, checks out the event SHA, and runs the separately trusted read-only verifier.

## Deployment boundary

Deploy this service on a machine or service with a stable HTTPS endpoint, Python 3.11 or later, Git, and persistent writable storage for reports. The default sandbox is not suitable because it hibernates. A local desktop can be used without additional service cost while it stays online; a managed web service or server can be used when an always-on public endpoint is required.

Run the trusted verifier from a reviewed, immutable copy of this package or release tag. Do not dynamically import the checkout's code. The server deliberately calls `trusted_verify_release.py` from its own deployment directory and reads the checked-out artifact files only.

## Minimal setup

1. Copy `.env.example` to a host-only environment file. Generate a high-entropy `WEBHOOK_SECRET`; never commit it.
2. Set `VERIFIER_REPORT_DIR` to a persistent host directory and set `WEBHOOK_BIND_HOST=127.0.0.1` behind an HTTPS reverse proxy, or otherwise expose the service only through TLS.
3. Start `python3 server.py` from this directory.
4. In the GitHub repository, add a webhook whose payload URL ends in `/github-webhook`, content type is `application/json`, secret matches `WEBHOOK_SECRET`, and event selection is **Pushes**.
5. Configure `GITHUB_STATUS_TOKEN` only if you want the service to post pending/success/failure commit statuses. Use a GitHub App installation token or fine-grained token restricted to this single repository and the commit-status permission. Keep it in the host secret manager, never in the repository.

GitHub recommends validating the `X-Hub-Signature-256` signature using a webhook secret and a constant-time comparison before acting on a delivery. See [GitHub’s webhook validation guidance](https://docs.github.com/en/webhooks/using-webhooks/validating-webhook-deliveries).

## Security controls

The service limits body size, requires a valid HMAC-SHA256 webhook signature, accepts only push events for the declared repository and `main` branch, validates the commit SHA format, clones from a fixed repository URL, and invokes fixed argument arrays rather than event-derived shell fragments. It does not process pull-request events or run untrusted fork code. Reports intentionally contain no configured secrets.

The endpoint needs ordinary network protections as well: TLS termination, process isolation, filesystem permissions that protect the report directory and environment file, log rotation, and a firewall that exposes only the proxy port. If the host is public, rate-limit the proxy and monitor webhook delivery failures.
