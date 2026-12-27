# Deployment and installation

Requirements: Python 3.12 or newer. No Docker, Node.js, administrator privileges, or paid services are required.

```bash
python3 realityshift_meta_builder.py --destination ./JAVA1KIND-REALITYSHIFT
cd JAVA1KIND-REALITYSHIFT
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
realityshift doctor
realityshift serve
```

The builder itself uses only the standard library and requires no network. The application server defaults to loopback. For packages, `python -m build` is an optional external build frontend; wheel build/install validation was performed only if recorded in the readiness report. Do not expose the local application publicly.
