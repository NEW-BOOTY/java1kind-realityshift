# Deployment readiness — generated locally

## Status

This bootstrap is a locally testable implementation slice, **not a production-ready or Marketplace-verified release**. See the runtime-generated `deployment-readiness.json` after running `realityshift self-test` / bootstrap validation for environment-specific checks.

## Explicitly blocked / not tested

- GitHub-hosted workflow execution and Marketplace publication: NOT_TESTED (requires owner-controlled GitHub repository and release actions).
- macOS Intel: v1.0.0 evidence reported by Devin on macOS 15.8 x86_64 / Python 3.13.15 — wheel install, doctor, self-test, and both demos passed; `serve` failed with address-in-use on the default loopback port. That is not a v1.0.1 macOS verification.
- macOS Apple Silicon and Windows: NOT_TESTED. Linux x86-64: v1.0.1 tests, clean-venv wheel install, CLI, dashboard HTTP, and occupied-port regression verified in a sandbox (see deployment-readiness.json).
- Hash reconciliation: the v1.0.0 deployment-readiness.json recorded wheel SHA-256 f267cbd46801fa552a5b3cd7aff8a3090e1573b87b5234435d017dcd14306156, which did not match the supplied v1.0.0 wheel (5c133b0af095718d7e7a5ccf853e22fb26d3cf0009e7721df80bf231c1a42c95). v1.0.1 readiness records hashes of the actual regenerated artifacts.
- Arbitrary untrusted-code isolation, executable Git revision comparisons, external HTTP testing, third-party plugin loading: UNSUPPORTED.
- Independent security review and external dependency/license audit: NOT_TESTED.
- Trademark/name availability: NOT_CHECKED.

The only validated claims are the commands and tests actually executed and recorded by the build operator.
