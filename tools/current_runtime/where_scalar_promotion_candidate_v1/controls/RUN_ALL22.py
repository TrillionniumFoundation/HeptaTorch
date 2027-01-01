#!/usr/bin/env python3
"""Run the entire predeclared population sequentially, each with its fixed case budget."""
import hashlib,json,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
raw=(ROOT/"controls/FIXED_CASES.json").read_bytes();assert pin(raw)=={"bytes":27581,"sha256":"960ec5894a91e994d8d965623122a749e49132d9c9f81fec18bc72571339a090"}
plan=json.loads(raw);assert len(plan["cases"])==22
started=time.monotonic();rows=[]
for case in plan["cases"]:
 index=case["index"]
 command=[sys.executable,"-I","-S","-B",str(ROOT/"controls/RUN_ONE.py"),"--label","casev2-%02d"%index,"--script","CHECK_PUBLIC_CASE.v2.py",str(index)]
 child=subprocess.run(command,cwd=ROOT,stdin=subprocess.DEVNULL,capture_output=True,timeout=165)
 report_path=ROOT/"actual"/("case-v2-%02d"%index)/"REPORT.json";report=report_path.read_bytes() if report_path.exists() else None
 status=json.loads(report)["status"] if report else "NO_REPORT"
 row={"index":index,"name":case["name"],"outer_returncode":child.returncode,"runner_stdout_hex":child.stdout.hex(),"runner_stderr_hex":child.stderr.hex(),"report":pin(report) if report else None,"status":status}
 rows.append(row);print(json.dumps({"index":index,"name":case["name"],"returncode":child.returncode,"status":status,"elapsed_seconds":time.monotonic()-started}),flush=True)
 # Preserve every predeclared case and its failure; no outcome-dependent population changes.
out={"schema":"heptatorch.where-scalar-promotion.complete22-execution.v2","status":"PASS_ALL22_FIXED_CASES" if all(x["outer_returncode"]==0 and x["status"]=="PASS_FIXED_FINITE_PUBLIC_SOURCE_VM_CASE" for x in rows) else "FAIL_FIXED_POPULATION","population":pin(raw),"cases":rows,"wall_seconds":time.monotonic()-started,"per_case_limits_unchanged":True,"whole_batch_90_second_or_cgroup_claimed":False,"native_qualification":False}
body=(json.dumps(out,sort_keys=True,indent=2)+"\n").encode();p=ROOT/"actual/COMPLETE22.json";p.write_bytes(body);assert p.read_bytes()==body
print(json.dumps({"status":out["status"],"report":pin(body),"wall_seconds":out["wall_seconds"]}),flush=True)
raise SystemExit(0 if out["status"]=="PASS_ALL22_FIXED_CASES" else 1)
