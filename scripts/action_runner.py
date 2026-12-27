"""GitHub composite-action runner: bundled demo only."""
import json, os, sys, subprocess
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"src"))
from realityshift.engine import run_lab

def main():
    mode=os.environ.get("INPUT_MODE","demo").strip()
    fmt=os.environ.get("INPUT_REPORT_FORMAT","json").strip()
    policy=os.environ.get("INPUT_POLICY","bundled-demo").strip()
    fail=os.environ.get("INPUT_FAIL_ON_VIOLATION","false").lower() in {"true","1","yes"}
    export=os.environ.get("INPUT_EXPORT_ARTIFACTS","true").lower()
    if os.environ.get("INPUT_CONFIG_PATH","").strip() or os.environ.get("INPUT_SCENARIO_PATH","").strip():
        raise SystemExit("config-path and scenario-path are unsupported and must be empty")
    if export not in {"true","false"}: raise SystemExit("export-artifacts must be true or false")
    try: seconds=int(os.environ.get("INPUT_MAX_SECONDS","15"))
    except ValueError: raise SystemExit("max-execution-seconds must be an integer")
    if mode!="demo" or fmt!="json" or policy!="bundled-demo" or not 1<=seconds<=60:
        raise SystemExit("unsupported inputs: mode=demo, report-format=json, execution-policy=bundled-demo, time 1-60 required")
    code="import json; from realityshift.engine import run_lab; print(json.dumps(run_lab('boss-battle','defective')))"
    env=os.environ.copy(); env["PYTHONPATH"]=str(Path(__file__).resolve().parents[1]/"src")
    try:
        proc=subprocess.run([sys.executable,"-c",code],env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                            timeout=seconds,check=False)
    except subprocess.TimeoutExpired:
        raise SystemExit(f"REALITYSHIFT bundled demo exceeded max-execution-seconds={seconds}")
    if proc.returncode: raise SystemExit("REALITYSHIFT runner failed: "+proc.stderr[-2000:])
    if len(proc.stdout)>100000: raise SystemExit("REALITYSHIFT report exceeded output limit")
    result=json.loads(proc.stdout)
    output=Path(os.environ.get("GITHUB_WORKSPACE","."))/"realityshift-report.json"
    output.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    count=result["verdict_counts"].get("BEHAVIORAL_MISMATCH",0)
    status="violations" if count else "completed"
    summary=f"REALITYSHIFT: {result['scenarios_executed']} scenario(s); {count} mismatch(es). See {output.name}."
    summ=os.environ.get("GITHUB_STEP_SUMMARY")
    if summ:
        with open(summ,"a",encoding="utf-8") as f: f.write("## JAVA1KIND REALITYSHIFT\n\n"+summary+"\n")
    out=os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out,"a",encoding="utf-8") as f:
            f.write(f"result-status={status}\nreport-path={output}\nevidence-path={output}\nviolations-count={count}\nscenarios-executed={result['scenarios_executed']}\n")
    print(summary)
    return 1 if fail and count else 0
if __name__=="__main__": raise SystemExit(main())
