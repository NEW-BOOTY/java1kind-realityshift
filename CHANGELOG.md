# Changelog

## 1.0.1 — occupied-port dashboard error repair
- `realityshift serve` now names the attempted loopback host/port when the address is already in use, explains that another process is listening, and gives an exact alternate-port command plus safe listener-identification commands for macOS/Linux. Loopback-only binding and token behavior are unchanged.
- Added a regression test for the occupied-port path.
- Deployment readiness reconciled: the v1.0.0 readiness file recorded a wheel SHA-256 that did not match the supplied v1.0.0 wheel; v1.0.1 readiness records the actual regenerated artifacts. macOS Intel evidence is recorded only for the v1.0.0 Mac run reported by Devin (install, doctor, self-test, demos passed; dashboard startup hit the occupied-port error); v1.0.1 was verified on Linux, not macOS.

## 1.0.0 — bootstrap implementation
- Initial local-first Reality Gap engine, bundled defective/corrected fixture, CLI, local dashboard, JSON reports, SQLite run index, and bounded laboratory modes.
- Revision execution and untrusted-code isolation are explicitly unsupported.
