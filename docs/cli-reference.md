# CLI reference

`--help`, `--version`, `doctor [--json]`, `init`, `demo --fixture defective|corrected --scenario ID [--output PATH]`, `serve [--host LOOPBACK --port N]`, `check [--contract JSON]`, `challenge MODE`, `verify`, `compare BASE_REPORT CANDIDATE_REPORT`, `report REPORT_JSON --format json|html`, `plugins [--json]`, `config`, and `self-test`.

Exit codes: 0 success/no violation, 1 executed assertion mismatch or self-test failure, 2 invalid input or environment/setup failure. A mismatch is expected behavior for the intentionally defective demo fixture.
