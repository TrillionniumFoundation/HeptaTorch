#!/usr/bin/env python3
"""Run unchanged frozen observations in independent native shards.

This numerical/API coverage is separate from the original 128-case session
execution and full Owner/wire qualification. All shard records are retained.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")

def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for key in ("basis", "assembly", "build", "output"):
        p.add_argument("--" + key, type=Path, required=True)
    p.add_argument("--population", choices=("half318", "highrank196", "all3043"), required=True)
    p.add_argument("--client", choices=("matching", "canonical"), default="matching")
    p.add_argument("--shard-size", type=int, default=16)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--timeout", type=int, default=1200)
    a = p.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize, "use -I -S -B")
    need(1 <= a.shard_size <= 128 and 1 <= a.workers <= 4 and a.timeout > 0, "bounded execution options")
    basis, assembly, build, output = (x.resolve() for x in (a.basis, a.assembly, a.build, a.output))
    need(not output.exists(), "fresh output required")
    runner = Path(__file__).resolve().with_name("frozen_cast_r50.py")
    runner_pin, plan_pin = pin(runner), pin(basis / "PLAN.json")
    need(plan_pin == {"bytes":4563016,"sha256":"2df008a1a3b446bd001f854f7ac799825a1c7d6b516559b0b0beed9b97800069"}, "frozen plan")
    cases = json.loads((basis / "PLAN.json").read_text())["cases"]
    ids = [c["id"] for c in cases if a.population == "all3043" or c["source"] in ("float16", "bfloat16") and ((c["rank"] <= 4) if a.population == "half318" else c["rank"] > 4)]
    need(len(ids) == {"half318":318,"highrank196":196,"all3043":3043}[a.population], "fixed population")
    groups = [ids[i:i+a.shard_size] for i in range(0,len(ids),a.shard_size)]
    output.mkdir(parents=True)
    started = time.monotonic()
    report = {"schema":"heptatorch.frozen-cast-parallel.r50.v1", "status":"RUNNING",
              "population":a.population,"client":a.client,"cases":len(ids),"shard_size":a.shard_size,
              "workers":a.workers,"timeout_seconds":a.timeout,"runner":runner_pin,"plan":plan_pin,
              "original_128_case_session_qualification":False,"original_owner_wire_qualification":False,
              "case_coverage_complete":False,"full_pytorch_rewrite_complete":False,"shards":[]}

    def run(index, selected):
        target = output / ("shard-%03d" % index)
        cmd = [sys.executable,"-I","-S","-B",str(runner),"--basis",str(basis),"--assembly",str(assembly),"--build",str(build),"--population",a.population,"--client",a.client,"--output",str(target)]
        for case_id in selected:
            cmd += ["--case",str(case_id)]
        row = {"index":index,"case_ids":selected,"command":cmd,"environment":{},"status":"ERROR","exit_code":None,"timed_out":False}
        remaining = a.timeout - (time.monotonic()-started)
        if remaining <= 0:
            row["timed_out"] = True
            return row
        begin = time.monotonic()
        with (output / ("shard-%03d.stdout"%index)).open("xb") as stdout, (output / ("shard-%03d.stderr"%index)).open("xb") as stderr:
            child = subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,env={},start_new_session=True)
            try:
                row["exit_code"] = child.wait(timeout=remaining)
            except subprocess.TimeoutExpired:
                os.killpg(child.pid,signal.SIGKILL)
                row.update(exit_code=child.wait(),timed_out=True)
        row["elapsed_seconds"] = time.monotonic()-begin
        for stream in ("stdout","stderr"):
            row[stream] = pin(output / ("shard-%03d.%s"%(index,stream)))
        if (target / "RESULT.json").exists():
            r = json.loads((target / "RESULT.json").read_text())
            row.update(result=pin(target/"RESULT.json"),counts=r["counts"],result_status=r["status"])
            if not row["timed_out"] and r["status"] in ("PASS","FAIL_DIFFERENCES") and row["exit_code"] == (0 if r["status"]=="PASS" else 1) and r["case_ids"]==selected and r.get("inputs_unchanged") is True and r["counts"]["observed"]==len(selected):
                row["status"] = r["status"]
        return row

    with ThreadPoolExecutor(max_workers=a.workers) as pool:
        futures = [pool.submit(run,i,group) for i,group in enumerate(groups)]
        for future in as_completed(futures):
            try:
                report["shards"].append(future.result())
            except Exception as error:
                report["shards"].append({"status":"ERROR","error":str(error)})
            report["elapsed_seconds"] = time.monotonic()-started
            save(output/"RESULT.json",report)
            print(json.dumps({"completed_shards":len(report["shards"]),"total_shards":len(groups)}),flush=True)
    report["shards"].sort(key=lambda r:r.get("index",-1))
    try:
        need(pin(runner)==runner_pin and pin(basis/"PLAN.json")==plan_pin,"unchanged runner and plan")
        need(len(report["shards"])==len(groups) and all(r["status"] in ("PASS","FAIL_DIFFERENCES") for r in report["shards"]),"complete shards")
        observations, differences, image = [], [], None
        for row in report["shards"]:
            target = output/("shard-%03d"%row["index"])
            r = json.loads((target/"RESULT.json").read_text())
            image = r["native"] if image is None else image
            need(r["native"]==image,"same native image in all shards")
            observations += json.loads((target/"OBSERVATIONS.json").read_text())
            differences += json.loads((target/"DIFFERENCES.json").read_text())
        need([x["case_id"] for x in observations]==ids,"complete ordered case coverage")
        report.update(case_coverage_complete=True,native=image,observed=len(observations),matched=len(observations)-len(differences),mismatched=len(differences),status="PASS" if not differences else "FAIL_DIFFERENCES")
        save(output/"OBSERVATIONS.json",observations)
        save(output/"DIFFERENCES.json",differences)
    except Exception as error:
        report.update(status="ERROR",error=str(error))
    report["elapsed_seconds"] = time.monotonic()-started
    save(output/"RESULT.json",report)
    print(json.dumps({k:report.get(k) for k in ("status","observed","matched","mismatched","elapsed_seconds","error")}),flush=True)
    return 0 if report["status"]=="PASS" else 1

if __name__ == "__main__":
    raise SystemExit(main())
