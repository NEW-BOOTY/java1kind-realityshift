"""Typed, versioned domain records used by the Reality Gap engine."""
from dataclasses import asdict, dataclass
from typing import Any

EVIDENCE_SCHEMA = "realityshift.evidence/v1"

@dataclass(frozen=True)
class Observation:
    status: int
    body: dict[str, Any]
    duration_ms: float

@dataclass(frozen=True)
class RealityGap:
    verdict: str
    expected: dict[str, Any]
    observed: dict[str, Any]
    evidence_source: str
    scenario_id: str
    confidence_note: str

@dataclass(frozen=True)
class VerificationReport:
    schema: str
    execution_id: str
    scenario_id: str
    fixture: str
    started_at: str
    finished_at: str
    reproduction: str
    gap: RealityGap
    evidence_sha256: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
