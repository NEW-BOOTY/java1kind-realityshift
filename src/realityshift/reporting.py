"""Portable JSON and escaped HTML report rendering."""
import html, json
from pathlib import Path

def write_json(data: dict, path: str | Path) -> Path:
    out = Path(path); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return out

def render_html(data: dict) -> str:
    escaped = html.escape(json.dumps(data, indent=2, ensure_ascii=False))
    return "<!doctype html><meta charset='utf-8'><title>REALITYSHIFT report</title><h1>REALITYSHIFT evidence</h1><pre>" + escaped + "</pre>"

def write_html(data: dict, path: str | Path) -> Path:
    out=Path(path); out.parent.mkdir(parents=True, exist_ok=True); out.write_text(render_html(data), encoding="utf-8"); return out
