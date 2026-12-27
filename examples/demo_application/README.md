# Bundled demonstration

The demonstration fixture is the in-process implementation in `src/realityshift/demo.py`, with intentionally defective and corrected behaviors. It is harmless and is not a production target.

`sample-realityshift-report.json` is a real captured execution from the defective `empty-field` fixture. Its result is a scoped behavioral mismatch, not a fabricated or systemwide finding. Reproduce it with `realityshift demo --fixture defective --scenario empty-field`.
