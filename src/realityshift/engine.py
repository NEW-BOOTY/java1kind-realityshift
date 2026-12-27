"""Deterministic execution and explicit Reality Gap classification."""
import hashlib, json, platform, sys, time, uuid
from datetime import datetime, timezone
from . import __version__
from .demo import SCENARIOS, invoke
from .models import EVIDENCE_SCHEMA, Observation, RealityGap, VerificationReport

def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()

def canonical_bytes(value) -> bytes:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")

def run_scenario(scenario_id: str, fixture: str = "defective", payload: dict | None = None, expected_override: dict | None = None) -> dict:
    if scenario_id not in SCENARIOS:
        raise ValueError(f"unsupported scenario: {scenario_id}")
    spec = SCENARIOS[scenario_id]
    actual_input = dict(spec["input"] if payload is None else payload)
    if len(canonical_bytes(actual_input)) > 4096:
        raise ValueError("scenario input exceeds 4096 bytes")
    started = utcnow(); tick = time.perf_counter()
    try:
        status, body = invoke(fixture, scenario_id, actual_input)
        observation = Observation(status, body, round((time.perf_counter()-tick)*1000, 3))
        expected = spec["expected"] if expected_override is None else expected_override
        if not isinstance(expected, dict) or not isinstance(expected.get("body"), dict) or not isinstance(expected.get("status"), int):
            raise ValueError("expected assertion must contain integer status and object body")
        match = status == expected["status"] and all(body.get(k) == v for k, v in expected["body"].items())
        verdict = "VERIFIED_MATCH" if match else "BEHAVIORAL_MISMATCH"
        observed = {"status": status, "body": body, "duration_ms": observation.duration_ms}
        gap = RealityGap(verdict, expected, observed, "bundled_fixture_execution", scenario_id,
                         "Applies only to the named assertion, fixture version, and captured input.")
    except Exception as exc:
        observed = {"error_type": type(exc).__name__, "message": str(exc)}
        verdict = "EXECUTION_ERROR"
        gap = RealityGap(verdict, spec["expected"], observed, "bundled_fixture_execution", scenario_id,
                         "Execution did not produce a comparable observation.")
    finished = utcnow(); eid = str(uuid.uuid4())
    evidence_basis = {"scenario_id": scenario_id, "fixture": fixture, "input": actual_input,
                      "expected": gap.expected, "observed": gap.observed, "verdict": gap.verdict}
    digest = hashlib.sha256(canonical_bytes(evidence_basis)).hexdigest()
    report = VerificationReport(EVIDENCE_SCHEMA, eid, scenario_id, fixture, started, finished,
        f"realityshift demo --fixture {fixture} --scenario {scenario_id}", gap, digest)
    result = report.to_dict()
    result["input"] = actual_input
    result["environment"] = {"python": sys.version.split()[0], "platform": platform.platform(), "architecture": platform.machine()}
    result["fixture_version"] = __version__
    result["remediation"] = spec["remediation"]
    return result

def run_lab(mode: str, fixture: str = "defective", seed: int = 1729) -> dict:
    if not isinstance(seed, int) or isinstance(seed, bool) or not -(2**31) <= seed <= 2**31-1:
        raise ValueError("seed must be a signed 32-bit integer")
    if mode == "reality-check":
        ids = ["empty-field"]
    elif mode == "break-my-build":
        ids = ["empty-field", "duplicate-request", "dependency-error"]
    elif mode == "impossible-inputs":
        # Finite, deterministic, bounded payloads; report is only contract-based.
        ids = ["empty-field", "unicode-name"]
    elif mode == "boss-battle":
        ids = list(SCENARIOS)
    else:
        raise ValueError("mode must be reality-check, break-my-build, impossible-inputs, or boss-battle")
    runs = [run_scenario(i, fixture) for i in ids]
    if mode == "impossible-inputs":
        reject = {"status": 400, "body": {"accepted": False, "error": "name_required"}}
        accept = {"status": 200, "body": {"accepted": True}}
        cases = [("empty", "empty-field", {"name": ""}, reject),
                 ("whitespace", "empty-field", {"name": "  "}, reject),
                 ("null", "empty-field", {"name": None}, reject),
                 ("wrong-type", "empty-field", {"name": 7}, reject),
                 ("unicode", "unicode-name", {"name": "Zoë 東京"}, accept),
                 ("special", "empty-field", {"name": "<>&\"'"}, accept)]
        runs = [run_scenario(scenario, fixture, obj, assertion)
                for label, scenario, obj, assertion in cases]
        for r, (label, _, _, _) in zip(runs, cases):
            r["input_case"] = label; r["seed"] = seed
            r["reproduction"] = f"realityshift challenge impossible-inputs --fixture {fixture} --seed {seed}"
    counts = {}
    for r in runs: counts[r["gap"]["verdict"]] = counts.get(r["gap"]["verdict"], 0) + 1
    return {"schema": EVIDENCE_SCHEMA, "mode": mode, "seed": seed, "fixture": fixture,
            "scenarios_executed": len(runs), "verdict_counts": counts, "results": runs,
            "note": "A pass is limited to these explicit assertions and captured fixture executions."}


def compare_reports(base: dict, candidate: dict) -> dict:
    """Compare captured report observations; never executes either revision."""
    def collect(doc):
        if not isinstance(doc, dict): raise ValueError("each report must be a JSON object")
        rows=doc.get("results", [doc])
        if not isinstance(rows, list) or len(rows)>100: raise ValueError("report results must be a list of at most 100 entries")
        out={}
        for row in rows:
            if not isinstance(row, dict): raise ValueError("report result entry must be an object")
            sid=row.get("scenario_id")
            if not isinstance(sid,str) or len(sid)>80: raise ValueError("each result requires a bounded scenario_id")
            observed=row.get("gap",{}).get("observed") if isinstance(row.get("gap"),dict) else row.get("observed")
            out[sid]=observed
        return out
    left,right=collect(base),collect(candidate)
    diffs=[]
    for sid in sorted(set(left)|set(right)):
        if left.get(sid)!=right.get(sid):
            payload={"scenario_id":sid,"base":left.get(sid),"candidate":right.get(sid)}
            digest=hashlib.sha256(canonical_bytes(payload)).hexdigest()
            diffs.append({"scenario_id":sid,"gap":{"verdict":"BEHAVIORAL_MISMATCH","expected":{"base_observation":left.get(sid)},"observed":{"candidate_observation":right.get(sid)},"evidence_source":"captured_report_comparison","confidence_note":"Compares supplied report data only; no source revision was executed."},"evidence_sha256":digest})
        else:
            payload={"scenario_id":sid,"observation":left.get(sid)}
            diffs.append({"scenario_id":sid,"gap":{"verdict":"VERIFIED_MATCH","expected":{"base_observation":left.get(sid)},"observed":{"candidate_observation":right.get(sid)},"evidence_source":"captured_report_comparison","confidence_note":"Compares supplied report data only; no source revision was executed."},"evidence_sha256":hashlib.sha256(canonical_bytes(payload)).hexdigest()})
    return {"schema":"realityshift.comparison/v1","mode":"time-traveler","execution_of_repository_code":"UNSUPPORTED","scenarios_executed":0,"results":diffs,"note":"Evidence-only comparison of uploaded reports; repository revisions were not executed."}
