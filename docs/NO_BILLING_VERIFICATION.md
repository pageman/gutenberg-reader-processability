# No-Billing Verification Workaround

The repository’s hosted GitHub Actions runs are blocked before job execution by an account-level billing condition. The frozen release can nevertheless be verified without GitHub Actions.

The first line of defense is the tracked local pre-push gate. Maintainers install it with `sh code/install_local_verifier.sh`; regular pushes then run `python3 code/manual_attestation.py --no-write --quiet`. That command executes the trusted read-only release verifier and checks every file listed in `docs/SHA256SUMS.txt`.

The second, optional line of defense is the `webhook_verifier/` package. A separate host receives signed GitHub push webhooks, clones only the declared main-branch SHA, runs a pinned trusted verifier, persists a report, and can post a commit status. This is independent of GitHub Actions billing but requires a reachable HTTPS endpoint and securely stored webhook secret. See `webhook_verifier/README.md` for deployment and threat-boundary details.

A self-hosted GitHub Actions runner is not the present workaround because GitHub Actions must schedule a workflow job before such a runner can receive it. The observed account lock stopped jobs before this scheduling phase. The repository retains its workflow file for future use, but the hosted workflow is disabled remotely to avoid repeated known-blocked runs while this condition remains.
