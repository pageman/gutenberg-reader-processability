# Temporary external webhook verification

This file records a one-time live verification of the signed external webhook path.

- **UTC test initiation:** 2026-08-23T20:45:40Z
- **Repository:** `pageman/gutenberg-reader-processability`
- **Trigger:** Push to `main`
- **Verifier boundary:** The webhook accepts signed GitHub Push deliveries only, clones the delivery SHA, and runs the release-relative deterministic verifier.
- **Temporary endpoint:** A Cloudflare Quick Tunnel was used for this connectivity test. Its hostname is intentionally not recorded because it expires when the local tunnel stops.

The repository’s local pre-push gate and manual attestation were run before this commit was pushed.
