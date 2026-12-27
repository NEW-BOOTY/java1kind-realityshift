# JAVA1KIND REALITYSHIFT

Created by Devin B. Royal

Copyright © 2026 Devin B. Royal. All Rights Reserved.

## Proprietary source snapshot

This repository contains proprietary JAVA1KIND™ source code created by Devin B. Royal. Publication of this source does not grant a licence to use, copy, modify, distribute, or create derivative works, except where a separate licence file in this repository expressly grants those rights.

Repository visibility at publication: **public**.

### Included source components

- `.` — source component `side-chats/d748e181-673b-48c7-8a17-011b91668104/shared/JAVA1KIND-REALITYSHIFT-v1.0.1.zip` (73 files)

Runtime state, credentials, private keys, environment files, dependency directories, databases, logs, backups, and generated build caches were excluded from this snapshot.

---

## Project README

# JAVA1KIND™ REALITYSHIFT

**The Interactive Software Reality Laboratory**  
“Don't just test your code. Challenge its reality.”

REALITYSHIFT is a local-first Python 3.12 tool for comparing explicit expectations with observed behavior. This initial implementation uses deterministic, bundled Python fixtures and standard-library infrastructure. It does not execute arbitrary repositories, make network requests, or claim system-wide correctness.

## Quick start

```bash
python3 realityshift_meta_builder.py --help
python3 -m venv .venv
. .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install .
realityshift doctor
realityshift demo --fixture defective --scenario empty-field
realityshift demo --fixture corrected --scenario empty-field
realityshift serve
```

Open the printed loopback URL. The dashboard can execute bundled demonstrations, inspect actual run evidence, and export JSON reports. No cloud account or third-party Python dependency is required.

## The Reality Gap

- **Intended reality:** the explicit expectation encoded by a contract.
- **Documented reality:** the machine-readable contract supplied to a run. Unmapped prose is not treated as proof.
- **Observed reality:** the output captured from an actual invocation of a bundled fixture.

Verdicts distinguish `VERIFIED_MATCH`, `BEHAVIORAL_MISMATCH`, `INCONCLUSIVE`, `NOT_EXECUTED`, `UNSUPPORTED`, and `EXECUTION_ERROR`. A pass applies only to the named scenario and assertion.

## Laboratories in this release

Reality Check runs the bundled contract scenarios. Break My Build runs bounded deterministic failure-path challenges. Impossible Inputs runs a seeded, finite edge-case set against the safe demo fixture. Boss Battle aggregates those scenarios. Time Traveler compares two already-produced JSON result reports; executable Git revision testing is deliberately **unsupported** because this release does not provide an isolation boundary for repository code. These are functional v1 slices, not claims that every requirement in the original brief is complete.

## Safety and limitations

The web server binds to `127.0.0.1` by default and uses a per-process token for state-changing requests. Scenario execution is limited to built-in fixture identifiers and a small bounded input set. User repositories, plugins, arbitrary URLs, and arbitrary commands are not executed. A Python subprocess is not a sandbox. The GitHub Action is a bundled-demo-only composite action that optionally uploads JSON evidence; not Marketplace-verified. v1.0.0 was reported by Devin to install and pass doctor/self-test/demos on macOS 15.8 x86_64 (Python 3.13.15), with dashboard startup failing on an occupied port; v1.0.1 repairs that error path and was verified on Linux x86-64, not re-verified on macOS. Windows and macOS Apple Silicon remain not tested.

A real sample execution is included at [examples/demo_application/sample-realityshift-report.json](examples/demo_application/sample-realityshift-report.json).

See [docs/security-model.md](docs/security-model.md), [docs/deployment-readiness.md](docs/deployment-readiness.md), and [ARCHITECTURE.md](ARCHITECTURE.md).

## Dashboard port already in use

The dashboard defaults to `127.0.0.1:8765` (loopback only). If that address is already in use, v1.0.1 names the host/port and prints an alternate-port command such as `realityshift serve --host 127.0.0.1 --port 8766`. See [docs/troubleshooting.md](docs/troubleshooting.md).

---

Created by Devin B. Royal

Copyright © 2026 Devin B. Royal. All Rights Reserved.
