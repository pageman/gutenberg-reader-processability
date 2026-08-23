# Local Verification Gate

The tracked `pre-push` hook runs the frozen-release verifier and the SHA-256 check before a configured maintainer push.

Install it once in a clone:

```sh
sh code/install_local_verifier.sh
```

The hook is local Git configuration. It protects configured maintainer clones but cannot prevent a deliberate `git push --no-verify`; use the independent webhook verifier for server-side status reporting.
