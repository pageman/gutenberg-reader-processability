#!/usr/bin/env sh
# Install the repository-managed pre-push verifier for the current clone.
set -eu

ROOT=$(git rev-parse --show-toplevel)
cd "$ROOT"
chmod +x .githooks/pre-push
git config core.hooksPath .githooks
printf '%s\n' 'Installed local pre-push verification gate.'
printf '%s\n' 'Every regular git push will now run: python3 code/manual_attestation.py --no-write --quiet'
