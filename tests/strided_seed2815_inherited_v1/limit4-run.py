#!/usr/bin/env python3
"""Complete cold/source admission around four exact clone capacity observations."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import sys
import time
import traceback
HERE=Path(__file__).resolve().parent
WRAPPER=HERE/"boundary40-run.py"
spec=importlib.util.spec_from_file_location("stridedseed2822_original_full_admission",WRAPPER)
G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)
M=G.M
M.need(M.file_pin(WRAPPER)["sha256"]=="2492e14942291abaaddf4b50aa5ed68b67cc852aec126199a77b24505db94139","whole admitted source/outer/native reader wrapper")

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("root","build","parent","composer"):p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--stage",choices=("all","admit"),default="all")
    p.add_argument("--phase",choices=("before","after"))
    a=p.parse_args()
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    try:
        if a.stage=="admit":
            G.admission(a);return
        start=time.monotonic()
        common=[sys.executable,"-I","-S","-B",Path(__file__).resolve(),"--root",a.root,
            "--build",a.build,"--parent",a.parent,"--composer",a.composer]
        before=M.run(a,"admission-before",common+["--stage","admit","--phase","before"]);M.success(before)
        numeric=M.run(a,"native-capacity4",[sys.executable,"-I","-S","-B",a.root/"source/capacity_limits.py",
            "--binary",a.build/"native/heptatorch","--support",a.root/"source/source","--output",a.root/"actual"])
        after=M.run(a,"admission-after",common+["--stage","admit","--phase","after"]);M.success(after)
        left=json.loads((a.root/"admission-before.json").read_bytes());right=json.loads((a.root/"admission-after.json").read_bytes())
        for key in ("binding","source_admission","cold_census","producer_inputs","fixture_inverse",
                    "original_inputs","outer_processes","reference"):
            M.need(left[key]==right[key],"every complete cold/source/Owner observer input stable: "+key)
        actual=json.loads((a.root/"actual/report.json").read_bytes())
        passed=numeric["exit_code"]==0 and actual["status"]=="PASS_EXACT_TYPED_CLONE_CAPACITY_AND_OVERLIMIT_ROLLBACK4"
        report=dict(status="PASS_ACTUAL2822_EXACT_CAPACITY_AND_OVERLIMIT4" if passed else "FAIL_ACTUAL2822_EXACT_CAPACITY_AND_OVERLIMIT4",
            functions=2822,source_sha256=G.SOURCE,native_sha256=G.NATIVE,objects=54,native_processes=55,
            cases=actual["cases"],planned_cases=4,frames=actual["frames"],owner_snapshots=actual["owner_snapshots"],
            owner_logical_bytes=actual["owner_logical_bytes"],failures=actual["failures"],
            exact_capacity=262144,overlimit=262145,dtypes=[5,6],
            complete_before_after_native_reader_source_inverse_and_all_outer_inputs=True,
            original_full_tensor_and_final_owner_assertions_retained=True,
            overlimit_whole_owner_rollback_assertions_preserved=True,
            actual_new_native_executed=True,actual_new_Torch_executed=False,
            backward_tested_by_this_population=False,processes=[before,numeric,after],
            elapsed_seconds=time.monotonic()-start,full_pytorch_rewrite_complete=False)
        M.save(a.root/"report.json",report);print(json.dumps(report),flush=True)
        if not passed:sys.exit(1)
    except SystemExit:raise
    except BaseException:
        M.save(a.root/("failure-"+a.stage+("-"+a.phase if a.phase else "")+".json"),
            dict(status="FAIL_CAPACITY4_STAGE",stage=a.stage,traceback=traceback.format_exc()))
        raise

if __name__=="__main__":
    main()

