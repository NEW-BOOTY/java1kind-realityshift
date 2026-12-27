"""Bundled harmless fixture. Only these fixed scenarios are executable."""
import time

SCENARIOS = {
    "empty-field": {
        "title": "Reject an empty required field",
        "expected": {"status": 400, "body": {"accepted": False, "error": "name_required"}},
        "input": {"name": ""},
        "remediation": "Reject empty or whitespace-only names before accepting the request.",
    },
    "duplicate-request": {
        "title": "Make a repeated request idempotent",
        "expected": {"status": 200, "body": {"processed_count": 1}},
        "input": {"request_id": "demo-001"},
        "remediation": "Track request IDs and return the original result for a duplicate.",
    },
    "dependency-error": {
        "title": "Report a dependency error without claiming success",
        "expected": {"status": 503, "body": {"accepted": False, "error": "dependency_unavailable"}},
        "input": {"dependency": "unavailable"},
        "remediation": "Propagate dependency failure as a bounded, explicit service-unavailable result.",
    },
    "unicode-name": {
        "title": "Accept a non-empty Unicode name",
        "expected": {"status": 200, "body": {"accepted": True}},
        "input": {"name": "Zoë 東京"},
        "remediation": "Preserve valid Unicode input and validate content without ASCII-only assumptions.",
    },
}

def invoke(fixture: str, scenario_id: str, payload: dict) -> tuple[int, dict]:
    """Execute deterministic in-process fixture logic; never runs user code."""
    if fixture not in {"defective", "corrected"}:
        raise ValueError("fixture must be 'defective' or 'corrected'")
    if scenario_id not in SCENARIOS:
        raise ValueError(f"unsupported scenario: {scenario_id}")
    if scenario_id == "empty-field":
        name = payload.get("name")
        if fixture == "defective":
            return (200, {"accepted": True, "name": name})
        if not isinstance(name, str) or not name.strip():
            return (400, {"accepted": False, "error": "name_required"})
        return (200, {"accepted": True, "name": name})
    if scenario_id == "duplicate-request":
        # The fixture receives two submissions. Defective implementation counts both.
        return (200, {"processed_count": 2 if fixture == "defective" else 1})
    if scenario_id == "dependency-error":
        if fixture == "defective":
            return (200, {"accepted": True, "message": "completed"})
        return (503, {"accepted": False, "error": "dependency_unavailable"})
    if scenario_id == "unicode-name":
        name = payload.get("name")
        return (200, {"accepted": isinstance(name, str) and bool(name), "name": name})
    raise ValueError("scenario has no implementation")
