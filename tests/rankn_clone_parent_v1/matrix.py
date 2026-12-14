#!/usr/bin/env python3
"""Run all 5082 frozen parent recipes and controls on the selected clone image."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import types

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ADAPTER_SHA="a27f0fed3d32545a1cc865f78ba9d51ed21bb823a27b30221a5beec1ace4efb4"
raw=(HERE/"adapter.py").read_bytes()
if hashlib.sha256(raw).hexdigest()!=ADAPTER_SHA:
    raise AssertionError("complete fixed clone parent adapter")
a=types.ModuleType("clone_parent_serial_adapter")
a.__file__=str(HERE/"adapter.py")
exec(compile(raw,a.__file__,"exec"),a.__dict__)
q=a.q


def capture(command,directory,name):
    print(json.dumps(dict(stage=name,command=command)),flush=True)
    started=time.time()
    process=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=ROOT,start_new_session=True)
    timeout=False
    try:
        stdout,stderr=process.communicate(timeout=1800)
    except subprocess.TimeoutExpired:
        timeout=True
        os.killpg(process.pid,signal.SIGKILL)
        stdout,stderr=process.communicate()
    (directory/(name+".stdout")).open("xb").write(stdout)
    (directory/(name+".stderr")).open("xb").write(stderr)
    record=dict(command=command,cwd=str(ROOT),wrapper_pid=os.getpid(),child_pid=process.pid,
        started_epoch=started,ended_epoch=time.time(),exit_code=process.returncode,timeout=timeout,
        stdout_EOF=True,stderr_EOF=True,process_wait_completed=True,serial_execution=True,
        streams={name:dict(bytes=len(data),sha256=q.sha(data)) for name,data in (("stdout",stdout),("stderr",stderr))},
        supervisor_sha256=q.sha(q.read(HERE/"matrix.py")),adapter_sha256=ADAPTER_SHA)
    q.save(directory/(name+".process.json"),record)
    q.need(process.returncode==0 and not timeout and not stderr,"actual complete serial process: "+name)
    print(json.dumps(dict(stage=name,exit_code=process.returncode)),flush=True)
    return record


def reference(args,family):
    return args.relu_reference if family=="relu" else args.half_reference


def native(args,fixed):
    args.output.mkdir(parents=True,exist_ok=False)
    records={}
    for family in a.FAMILIES:
        name=family+"-native"
        command=[sys.executable,"-I","-S","-B",str(HERE/"adapter.py"),"native","--family",family,
            "--binary",str(args.build_report.parent/"heptatorch"),"--build-report",str(args.build_report),
            "--output",str(args.output/name)]
        if family in ("relu","half"):
            command+=["--reference",str(reference(args,family))]
        records[name]=capture(command,args.output,name)
    for family in a.CONTROLS:
        name=family+"-controls"
        command=[sys.executable,"-I","-S","-B",str(HERE/"adapter.py"),"controls","--family",family,
            "--binary",str(args.build_report.parent/"heptatorch"),"--build-report",str(args.build_report),
            "--output",str(args.output/name)]
        if family=="half":
            command+=["--reference",str(args.half_reference)]
        records[name]=capture(command,args.output,name)
    value=dict(schema="heptatorch.rankn-clone-parent.serial-native.v1",
        status="PASS_ALL_PARENT_NATIVE_POPULATIONS_AND_CONTROLS_ON_CLONE_SUCCESSOR",
        target=fixed["target"],processes=records,all_jobs_serial=True,
        original_results_inherited=False,torch_reference_collected_by_this_entry=False,
        native_executed=True,torch_executed=False,full_pytorch_rewrite_complete=False)
    q.save(args.output/"native-phase.json",value)


def verify(args,fixed):
    q.need(args.float_reference_root is not None and args.wheel is not None,
           "complete four-family reference custody and official wheel required")
    records,verified,natives={},{},{}
    for family in a.FAMILIES:
        name=family+"-verification"
        destination=args.output/(name+".json")
        if family in ("relu","half"):
            command=[sys.executable,"-I","-S","-B",str(HERE/"adapter.py"),"replay",
                "--execution",str(args.output/(family+"-native")),"--build-report",str(args.build_report),
                "--reference",str(reference(args,family)),"--output",str(destination)]
        else:
            ref=args.float_reference_root/("f64_binary-portable" if family=="f64_binary" else family)
            command=[sys.executable,"-I","-S","-B",str(HERE/"adapter.py"),"compare","--family",family,
                "--execution",str(args.output/(family+"-native")),"--build-report",str(args.build_report),
                "--reference",str(ref),"--wheel",str(args.wheel),"--output",str(destination)]
        records[name]=capture(command,args.output,name)
        verified[family]=q.document(q.read(destination))
        natives[family]=q.document(q.read(args.output/(family+"-native")/"report.json"))
    control_rows={}
    for family in a.CONTROLS:
        name=family+"-controls-replay"
        destination=args.output/(name+".json")
        command=[sys.executable,"-I","-S","-B",str(HERE/"adapter.py"),"replay",
            "--execution",str(args.output/(family+"-controls")),"--build-report",str(args.build_report),
            "--output",str(destination)]
        if family=="half":
            command+=["--reference",str(args.half_reference)]
        records[name]=capture(command,args.output,name)
        report=q.document(q.read(destination))
        control_rows[family]=(report["original_replay"]["original_replay"]
                              if family in ("relu","half") else report["original_replay"])
    totals={key:0 for key in ("cases","calls","values","frames","owner_observations")}
    for family in a.FAMILIES:
        native_row=natives[family]
        q.need(native_row["original_results_inherited"] is False
               and native_row["original_image_predicates_modified"] is False,"actual independent new-image results")
        a.selected(native_row["build"],fixed)
        a.selected(verified[family]["build"],fixed)
        counts=native_row["census"] if family in ("relu","half") else verified[family]
        for key in totals:
            q.need(counts[key]==fixed["populations"][family][key],"complete fixed population count")
            totals[key]+=counts[key]
    q.need(totals==dict(cases=5082,calls=10722,values=2548052,frames=31369,owner_observations=31050),
           "all full original parent arithmetic populations")
    controls={key:sum(row[key] for row in control_rows.values()) for key in ("frames","owner_observations")}
    q.need(controls==dict(frames=777,owner_observations=914),"all complete original control frames and Owners")
    previous=q.document(q.read(args.output/"native-phase.json"))
    all_processes={**previous["processes"],**records}
    q.need(len(all_processes)==18 and all(r["exit_code"]==0 and r["stdout_EOF"] is True
           and r["stderr_EOF"] is True and r["streams"]["stderr"]["bytes"]==0
           and r["timeout"] is False for r in all_processes.values()),"all eighteen actual serial jobs completed")
    result=dict(schema="heptatorch.rankn-clone-parent.full-matrix.v1",
        status="PASS_ALL5082_PARENT_RECIPES_ON_ACTUAL_CLONE_SUCCESSOR",target=fixed["target"],
        totals=totals,controls=controls,processes=all_processes,
        verification_files={family:dict(sha256=q.sha(q.read(args.output/(family+"-verification.json"))))
                            for family in a.FAMILIES},
        all_original_numeric_layout_ownership_lifetime_predicates_preserved=True,
        historical_f64_reference_entry_metadata_exception_explicit=True,
        original_parent_image_acceptance_predicates_modified=False,
        original_parent_execution_results_inherited=False,
        complete_provided_reference_records_revalidated=True,
        torch_reference_collected_by_this_entry=False,
        native_executed=False,torch_executed=False,actual_reference_comparison=True,
        whole_native_image_qualified=False,full_pytorch_rewrite_complete=False)
    q.save(args.output/"matrix.json",result)
    print(json.dumps({k:result[k] for k in ("status","target","totals","controls")},sort_keys=True))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=("native","verify"))
    for name in ("build-report","output","relu-reference","half-reference"):
        p.add_argument("--"+name,type=Path,required=True)
    for name in ("float-reference-root","wheel"):
        p.add_argument("--"+name,type=Path)
    args=p.parse_args()
    q.need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode,"isolated complete original assertions")
    for name,value in vars(args).items():
        if isinstance(value,Path):
            setattr(args,name,value.resolve())
    fixed=a.frozen()
    native(args,fixed) if args.phase=="native" else verify(args,fixed)


if __name__=="__main__":
    main()

