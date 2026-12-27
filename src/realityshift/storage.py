"""Small local SQLite run index; JSON report remains authoritative."""
import json, os, sqlite3
from pathlib import Path

def database_path() -> Path:
    base = Path(os.environ.get("REALITYSHIFT_HOME", Path.home() / ".realityshift"))
    base.mkdir(parents=True, exist_ok=True)
    return base / "runs.sqlite3"

def record(report: dict) -> None:
    with sqlite3.connect(database_path()) as db:
        db.execute("CREATE TABLE IF NOT EXISTS runs (execution_id TEXT PRIMARY KEY, started_at TEXT NOT NULL, scenario_id TEXT NOT NULL, verdict TEXT NOT NULL, report_json TEXT NOT NULL)")
        gap = report.get("gap", {})
        db.execute("INSERT OR REPLACE INTO runs VALUES (?, ?, ?, ?, ?)",
                   (report.get("execution_id", "campaign"), report.get("started_at", ""),
                    report.get("scenario_id", report.get("mode", "campaign")), gap.get("verdict", "CAMPAIGN"),
                    json.dumps(report, sort_keys=True)))
        db.commit()

def recent(limit: int = 20) -> list[dict]:
    with sqlite3.connect(database_path()) as db:
        db.execute("CREATE TABLE IF NOT EXISTS runs (execution_id TEXT PRIMARY KEY, started_at TEXT NOT NULL, scenario_id TEXT NOT NULL, verdict TEXT NOT NULL, report_json TEXT NOT NULL)")
        rows = db.execute("SELECT report_json FROM runs ORDER BY started_at DESC LIMIT ?", (max(1, min(limit, 100)),)).fetchall()
    return [json.loads(row[0]) for row in rows]
