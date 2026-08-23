#!/usr/bin/env python3
"""Exercise the webhook HMAC gate without starting a network listener."""
from __future__ import annotations

import hashlib
import hmac
import os

os.environ["WEBHOOK_SECRET"] = "local-test-secret"

import server  # noqa: E402  # Environment must be set before the server module is imported.

payload = b'{"ref":"refs/heads/main","after":"0123456789abcdef0123456789abcdef01234567"}'
signature = "sha256=" + hmac.new(b"local-test-secret", payload, hashlib.sha256).hexdigest()

assert server.verify_signature(payload, signature)
assert not server.verify_signature(payload, "sha256=" + "0" * 64)
assert not server.verify_signature(payload, "")
print("Webhook signature validation test: pass")
