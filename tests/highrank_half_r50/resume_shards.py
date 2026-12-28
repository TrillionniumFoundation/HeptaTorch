#!/usr/bin/env python3
"""Retry interrupted fixed-case shards sequentially, preserving prior evidence."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

def need(value,message):
    if not value:raise ValueError(message)
def pin(path):
    data=Path(path).read_bytes()
    return {"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}
def write(path,value):
    path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--prior",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();prior=a.prior.resolve(strict=True);out=a.output.absolute()
    need(not out.exists(),"fresh retry output")
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"use -I -S -B")
    runner=Path(__file__).resolve().parents[1]/"frozen_cast_r50.py"
    prior_pin=pin(prior/"RESULT.json");old=json.loads((prior/"RESULT.json").read_text())
    need(pin(runner)==old["runner"],"unchanged fixed runner")
    rows=old["shards"];need([r["index"] for r in rows]==list(range(len(rows))),"ordered original shards")
    expected=[case for row in rows for case in row["case_ids"]]
    need(len(expected)==old["cases"] and len(set(expected))==len(expected),"unique original population")
    out.mkdir(parents=True)
    report={"schema":"heptatorch.sequential-shard-recovery.r50.v1","status":"RUNNING",
      "prior":{"path":str(prior),"result":prior_pin,"status":old["status"]},
      "population":old["population"],"client":old["client"],"runner":old["runner"],
      "workers":1,"case_coverage_complete":False,"original_128_case_session_qualification":False,
      "original_owner_wire_qualification":False,"full_pytorch_rewrite_complete":False,"shards":[]}
    started=time.monotonic()
    for row in rows:
        target=prior/("shard-%03d"%row["index"])
        current={"index":row["index"],"case_ids":row["case_ids"],"prior_status":row["status"],
                 "prior_exit_code":row.get("exit_code"),"retry_executed":False}
        if row["status"] not in ("PASS","FAIL_DIFFERENCES"):
            target=out/("retry-shard-%03d"%row["index"])
            cmd=list(row["command"])
            need(cmd[:5]==[sys.executable,"-I","-S","-B",str(runner)],"fixed child entry")
            need(cmd.count("--output")==1,"one child output")
            cmd[cmd.index("--output")+1]=str(target)
            current.update(retry_executed=True,command=cmd,environment={},timeout_seconds=300)
            with (out/("retry-%03d.stdout"%row["index"])).open("xb") as stdout,(out/("retry-%03d.stderr"%row["index"])).open("xb") as stderr:
                child=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,
                                       env={},start_new_session=True)
                try:current["exit_code"]=child.wait(timeout=300)
                except subprocess.TimeoutExpired:
                    os.killpg(child.pid,signal.SIGKILL)
                    current.update(exit_code=child.wait(),timed_out=True)
        else:current["exit_code"]=row["exit_code"]
        current["result_path"]=str(target/"RESULT.json")
        if (target/"RESULT.json").exists():
            r=json.loads((target/"RESULT.json").read_text())
            current.update(result=pin(target/"RESULT.json"),status=r["status"],counts=r["counts"])
        else:current["status"]="ERROR"
        report["shards"].append(current)
        report["elapsed_seconds"]=time.monotonic()-started
        write(out/"RESULT.json",report)
        print(json.dumps({"index":current["index"],"retried":current["retry_executed"],
                          "status":current["status"],"counts":current.get("counts")}),flush=True)
    try:
        need(pin(prior/"RESULT.json")==prior_pin and pin(runner)==old["runner"],"unchanged prior and runner")
        observations=[];differences=[];image=None
        for row in report["shards"]:
            target=Path(row["result_path"]).parent
            r=json.loads((target/"RESULT.json").read_text())
            need(r["status"] in ("PASS","FAIL_DIFFERENCES"),"completed shard")
            need(row["exit_code"]==(0 if r["status"]=="PASS" else 1),"matching child exit")
            need(r["inputs_unchanged"] and r["case_ids"]==row["case_ids"],"exact shard inputs")
            need(r["counts"]["observed"]==len(row["case_ids"]),"complete observations")
            need(all(b["status"]=="PASS_CLEANUP" and b["audit_after_release"] and b["exit_code"]==0
                     for b in r["batches"]),"actual shard cleanup audit")
            image=r["native"] if image is None else image
            need(r["native"]==image,"same cold image")
            observations+=json.loads((target/"OBSERVATIONS.json").read_text())
            differences+=json.loads((target/"DIFFERENCES.json").read_text())
        need([c["case_id"] for c in observations]==expected,"ordered full fixed population")
        report.update(status="PASS" if not differences else "FAIL_DIFFERENCES",
                      case_coverage_complete=True,native=image,observed=len(observations),
                      matched=len(observations)-len(differences),mismatched=len(differences))
        write(out/"OBSERVATIONS.json",observations);write(out/"DIFFERENCES.json",differences)
    except Exception as error:report.update(status="ERROR",error=str(error))
    report["elapsed_seconds"]=time.monotonic()-started
    write(out/"RESULT.json",report)
    print(json.dumps({k:report.get(k) for k in ("status","observed","matched","mismatched","error")}),flush=True)
    return 0 if report["status"]=="PASS" else 1
if __name__=="__main__":raise SystemExit(main())

