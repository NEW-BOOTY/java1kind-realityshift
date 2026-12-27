# Third-party notices

## Python runtime

The application and bootstrap use Python's standard library only. No third-party Python implementation code is vendored or required at runtime.

## GitHub Actions integrations

The composite action and repository workflows reference these upstream GitHub Actions by major version: `actions/checkout@v4`, `actions/setup-python@v5`, and `actions/upload-artifact@v4`. They are not vendored into this repository; the relevant upstream terms and release provenance apply. Before a public Marketplace release, review the current upstream licenses and security advisories, consider pinning each external action to a verified full commit SHA, and validate the workflows on GitHub-hosted runners. Those checks have not been performed in this build.
