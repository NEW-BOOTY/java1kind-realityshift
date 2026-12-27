# Copyright © 2026 Devin B. Royal. All Rights Reserved.
"""Command line interface for local verification and bundled demonstrations."""
import argparse, errno, json, os, platform, sys, tempfile
from pathlib import Path
from . import __version__
from .demo import SCENARIOS
from .engine import compare_reports, run_lab, run_scenario
from .reporting import write_json, write_html
from .storage import record, recent

def _dump(obj, path=None):
    text=json.dumps(obj, indent=2, ensure_ascii=False)
    if path: write_json(obj, path); print(path)
    else: print(text)

def _serve_error_message(host, port, exc):
    """Actionable message for a dashboard bind failure (loopback only)."""
    if getattr(exc, "errno", None) in {errno.EADDRINUSE, 48, 98} or "address already in use" in str(exc).lower():
        alternate = port + 1 if isinstance(port, int) and 0 < port < 65535 else 8766
        return (
            f"Cannot start local server: {host}:{port} is already in use. "
            f"Another process is already listening on {host}:{port} (possibly an earlier REALITYSHIFT server).\n"
            f"Start the dashboard on a free loopback port instead:\n"
            f"  realityshift serve --host {host} --port {alternate}\n"
            f"Or identify the existing listener first "
            f"(macOS: lsof -nP -iTCP:{port} -sTCP:LISTEN; Linux: ss -ltnp 'sport = :{port}') "
            f"and stop it if it is yours. The server remains loopback-only."
        )
    return f"Cannot start local server on {host}:{port}: {exc}"

def doctor(as_json=False):
    checks={"python":sys.version.split()[0], "minimum_python":"3.12", "compatible":sys.version_info >= (3,12),
            "platform":platform.platform(), "runtime_dependencies":[], "database":"SQLite available",
            "execution_policy":"bundled fixtures only", "network_targets":"disabled", "plugins":"disabled"}
    if as_json: print(json.dumps(checks, indent=2))
    else:
        for k,v in checks.items(): print(f"{k}: {v}")
    return 0 if checks["compatible"] else 2

def build_parser():
    p=argparse.ArgumentParser(prog="realityshift", description="Challenge explicit expectations with reproducible bundled fixture runs.")
    p.add_argument("--version", action="version", version=f"realityshift {__version__}")
    sub=p.add_subparsers(dest="command")
    d=sub.add_parser("doctor"); d.add_argument("--json", action="store_true")
    sub.add_parser("init", help="Create a starter project configuration without overwriting files")
    demo=sub.add_parser("demo"); demo.add_argument("--fixture", choices=["defective","corrected"], default="defective"); demo.add_argument("--scenario", choices=sorted(SCENARIOS), default="empty-field"); demo.add_argument("--output")
    s=sub.add_parser("serve"); s.add_argument("--host", default="127.0.0.1"); s.add_argument("--port", type=int, default=8765)
    c=sub.add_parser("check"); c.add_argument("--contract", help="JSON contract path"); c.add_argument("--fixture", choices=["defective","corrected"], default="defective"); c.add_argument("--output")
    ch=sub.add_parser("challenge"); ch.add_argument("mode", choices=["reality-check","break-my-build","impossible-inputs","boss-battle"]); ch.add_argument("--fixture", choices=["defective","corrected"], default="defective"); ch.add_argument("--seed", type=int, default=1729); ch.add_argument("--output")
    v=sub.add_parser("verify"); v.add_argument("--fixture", choices=["defective","corrected"], default="defective"); v.add_argument("--scenario", choices=sorted(SCENARIOS), default="empty-field"); v.add_argument("--output")
    co=sub.add_parser("compare", help="Safely compare already-generated JSON reports (not Git execution)"); co.add_argument("base_report"); co.add_argument("candidate_report"); co.add_argument("--output")
    r=sub.add_parser("report"); r.add_argument("report_json"); r.add_argument("--format", choices=["json","html"], default="json"); r.add_argument("--output")
    pl=sub.add_parser("plugins"); pl.add_argument("--json", action="store_true")
    cf=sub.add_parser("config"); cf.add_argument("--show", action="store_true")
    sub.add_parser("self-test")
    return p

def main(argv=None):
    args=build_parser().parse_args(argv)
    if not args.command: build_parser().print_help(); return 0
    if args.command=="doctor": return doctor(args.json)
    if args.command=="init":
        path=Path("realityshift.json")
        sample={"schema":"realityshift.config/v1","fixture":"defective","mode":"reality-check","scenario":"empty-field"}
        if path.exists(): print(f"Refusing to overwrite {path}", file=sys.stderr); return 2
        path.write_text(json.dumps(sample,indent=2)+"\n",encoding="utf-8"); print(path); return 0
    if args.command in {"demo","verify"}:
        result=run_scenario(args.scenario,args.fixture); record(result); _dump(result,getattr(args,"output",None))
        return 1 if result["gap"]["verdict"]=="BEHAVIORAL_MISMATCH" else 0
    if args.command=="check":
        if args.contract:
            try:
                contract=json.loads(Path(args.contract).read_text(encoding="utf-8"))
                if contract.get("schema") != "realityshift.contract/v1" or contract.get("scenario") not in SCENARIOS: raise ValueError("contract must use schema realityshift.contract/v1 and a supported scenario")
                fixture=contract.get("fixture",args.fixture)
                if fixture not in {"defective","corrected"}: raise ValueError("unsupported fixture")
                out=run_scenario(contract["scenario"],fixture,contract.get("input"))
                expected=contract.get("expected")
                if expected and out["gap"]["expected"] != expected: raise ValueError("contract expected assertion differs from bundled scenario authority")
                out["reproduction"] = f"realityshift check --contract {args.contract}"
            except Exception as e: print(f"Invalid contract: {e}",file=sys.stderr); return 2
        else: out=run_scenario("empty-field",args.fixture)
        record(out); _dump(out,args.output); return 1 if out["gap"]["verdict"]=="BEHAVIORAL_MISMATCH" else 0
    if args.command=="challenge":
        result=run_lab(args.mode,args.fixture,args.seed)
        for item in result["results"]: record(item)
        _dump(result,args.output); return 1 if result["verdict_counts"].get("BEHAVIORAL_MISMATCH",0) else 0
    if args.command=="compare":
        try:
            a=json.loads(Path(args.base_report).read_text()); b=json.loads(Path(args.candidate_report).read_text())
            result=compare_reports(a,b)
            result["base_report"]=str(args.base_report); result["candidate_report"]=str(args.candidate_report)
            _dump(result,args.output); return 0
        except Exception as e: print(f"Cannot compare reports: {e}",file=sys.stderr); return 2
    if args.command=="report":
        try: obj=json.loads(Path(args.report_json).read_text(encoding="utf-8"))
        except Exception as e: print(f"Cannot read report: {e}",file=sys.stderr); return 2
        out=Path(args.output or ("report.html" if args.format=="html" else "report.json"))
        if args.format=="html": write_html(obj,out)
        else: write_json(obj,out)
        print(out); return 0
    if args.command=="plugins":
        obj={"enabled":False,"plugins":[],"reason":"Third-party plugin loading is not implemented; executable plugins are disabled by default."}
        print(json.dumps(obj,indent=2) if args.json else obj["reason"]); return 0
    if args.command=="config":
        path=Path("realityshift.json")
        if not path.exists(): print("No local config. Run `realityshift init`."); return 0
        print(path.read_text(encoding="utf-8")); return 0
    if args.command=="self-test":
        bad=run_scenario("empty-field","defective"); good=run_scenario("empty-field","corrected")
        ok=bad["gap"]["verdict"]=="BEHAVIORAL_MISMATCH" and good["gap"]["verdict"]=="VERIFIED_MATCH"
        print(json.dumps({"self_test":"PASS" if ok else "FAIL","defective":bad["gap"]["verdict"],"corrected":good["gap"]["verdict"]},indent=2)); return 0 if ok else 1
    if args.command=="serve":
        from .web import serve
        try: serve(args.host,args.port)
        except (OSError, ValueError) as e: print(_serve_error_message(args.host,args.port,e),file=sys.stderr); return 2
    return 0

if __name__=="__main__": raise SystemExit(main())
# Copyright © 2026 Devin B. Royal. All Rights Reserved.
