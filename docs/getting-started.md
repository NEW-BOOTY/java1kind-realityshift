# Getting started

Install Python 3.12+, make a virtual environment, install this project with `python -m pip install .`, then run `realityshift doctor` and `realityshift self-test`. To observe a mismatch run `realityshift demo --fixture defective --scenario empty-field`; then rerun with `--fixture corrected`. Start the visual lab using `realityshift serve` and visit the loopback URL printed by the program. Export CLI output with `--output evidence.json`.
