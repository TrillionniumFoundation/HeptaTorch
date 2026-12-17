#!/usr/bin/env python3
"""Complete seven-build closure and original direct10 predicates; source and real CLI checks only."""
import argparse
import ast
import importlib.util
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]


def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


def verify_entire_preflight():
    raw=(HERE/"source-derivation.json").read_bytes();proof=json.loads(raw)["preflight"]
    original_path=ROOT/proof["original_path"];original=original_path.read_bytes()
    need=lambda ok,msg:None if ok else (_ for _ in ()).throw(ValueError(msg))
    need(len(original)==proof["original_bytes"] and hashlib.sha256(original).hexdigest()==proof["original_sha256"],
         "complete frozen original preflight identity")
    text=original.decode()
    for edit in proof["edits"]:
        need(text.count(edit["before"])==edit["occurrences"] and edit["after"] not in text,
             "complete preflight forward cardinality")
        text=text.replace(edit["before"],edit["after"])
    current=Path(__file__).read_bytes()
    need(text.encode()==current and len(current)==proof["derived_bytes"]
         and hashlib.sha256(current).hexdigest()==proof["derived_sha256"],"whole effective preflight")
    inverse=text
    for edit in reversed(proof["edits"]):
        need(inverse.count(edit["after"])==edit["occurrences"],"complete preflight inverse cardinality")
        inverse=inverse.replace(edit["after"],edit["before"])
    need(inverse.encode()==original and original_path.read_bytes()==original
         and (HERE/"source-derivation.json").read_bytes()==raw,"every original preflight byte restored")
    return dict(complete_original_file_inverse=True,
                original_sha256=proof["original_sha256"],effective_sha256=proof["derived_sha256"])


def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    if not (sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__):
        raise ValueError("Python -I -S -B required")
    records=[]
    try:
        preflight_inverse=verify_entire_preflight()
        ci=load(HERE/"run.py","boundary_fresh_full_coordinator")
        before_lock,before=ci.fixed_inputs()
        plan=ci.make_plan(out/"not-executed-native",before_lock,before)
        ci.save(out/"complete-plan.json",plan)
        need=ci.need
        need(len(plan["stages"])==23 and plan["complete_cold_builds"]==[2671,2678,2699,2711,2712,2713,2764],
             "all seven complete cold builds in the explicit twenty-three-stage plan")
        need([x["name"] for x in plan["stages"]][-3:]==[
             "fresh-f64-reference","f64-native","f64-replay"],"fresh actual24 then every native/pure direct case")
        boundary=load(ci.BOUNDARY/"check.py","boundary_whole_source_admission").source_check()
        coordinator_inverse=ci.verify_coordinator_inverse()
        adapter=load(ci.GATE/"adapter.py","boundary_original2712_adapter")
        admission=load(ci.GATE/"admission.py","boundary_original2712_admission")
        adapter_inverse=adapter.derive()[1];admission_inverse=admission.derive()[1]
        need(adapter_inverse["whole_original_file_inverse"] is True
             and coordinator_inverse["complete_original_file_inverse"] is True,
             "whole original driver and original hosted execution inverses")
        reader=ci.reference_reader()
        need(callable(reader.read_reference) and reader.REFERENCE_PACKAGE==ci.REFERENCE,
             "actual complete-v3 reference reader entry")
        paths=[HERE/"run.py",ci.BOUNDARY/"run.py",ci.BOUNDARY/"check.py",ci.GATE/"run.py",ci.GATE/"check.py",
            ROOT/"tools/current_runtime/f64_leaf_seed_version_v1/build.py",
            ROOT/"tools/current_runtime/rankn_clone_leaf_overlap_v1/build.py",
            ci.REFERENCE/"collect_reference.py",ci.previous.HERE/"observe_build.py",
            ci.BOUNDARY/"observe_build.py",ROOT/"tools/current_runtime/f64_leaf_seed_layout_v1/build.py",
            ci.LAYOUT_BOUNDARY/"observe_build.py",ROOT/"tools/current_runtime/common2712_clone_union_v2/build.py"]
        for index,path in enumerate(paths):
            proc=subprocess.run([sys.executable,"-I","-S","-B",str(path),"--help"],
                capture_output=True,timeout=60)
            stdout,stderr=out/("help-%02d.stdout"%index),out/("help-%02d.stderr"%index)
            stdout.write_bytes(proc.stdout);stderr.write_bytes(proc.stderr)
            record=dict(path=str(path.relative_to(ROOT)),exit_code=proc.returncode,
                stdout=ci.identity(stdout),stderr=ci.identity(stderr),stdout_EOF=True,stderr_EOF=True)
            records.append(record)
            need(proc.returncode==0 and not proc.stderr and proc.stdout,"complete actual CLI help")
        workflow=json.loads(ci.WORKFLOW.read_bytes());job=workflow["jobs"]["complete2764"]
        checkout=job["steps"][0]["with"]["sparse-checkout"].splitlines()
        need(set(checkout)=={"/"+name for name in before} and len(checkout)==len(set(checkout)),
             "exact every frozen checkout path, no missing producer")
        need(set(workflow["on"]["push"]["paths"])==set(before),"all complete frozen input triggers")
        bash=[];inline=[]
        for index,step in enumerate(job["steps"]):
            if "run" not in step:continue
            shell=step["run"];path=out/("step-%02d.sh"%index);path.write_text(shell)
            proc=subprocess.run(["bash","-n",str(path)],capture_output=True,timeout=30)
            need(proc.returncode==0 and not proc.stdout and not proc.stderr,"full actual Bash syntax")
            bash.append(dict(step=index,source=ci.identity(path),exit_code=0))
            lines=shell.splitlines();start=0
            while start<len(lines):
                line=lines[start]
                if "<<'" not in line:
                    start+=1;continue
                marker=line.split("<<'",1)[1].split("'",1)[0]
                end=start+1
                while end<len(lines) and lines[end]!=marker:end+=1
                need(end<len(lines),"complete inline Python terminator")
                body="\n".join(lines[start+1:end])+"\n"
                compile(body,str(path)+":inline","exec",dont_inherit=True,optimize=0)
                inline.append(dict(step=index,marker=marker,bytes=len(body.encode())))
                start=end+1
        controls=[]
        for mode in ("native","replay"):
            for candidate in ({},dict(status="PASS_ALL10_ACTUAL_DIRECT_LAYOUTS_AND_COMPLETE_OWNER")):
                try:ci.qualify_report(candidate,mode)
                except (ValueError,KeyError):controls.append(dict(mode=mode,status="REJECTED_INCOMPLETE_REPORT"))
                else:raise ValueError("arbitrary incomplete terminal admitted")
        after_lock,after=ci.fixed_inputs()
        need((before_lock,before)==(after_lock,after),"every complete input unchanged before and after")
        report=dict(schema="heptatorch.common2764.f64-boundary-fresh-source-preflight.v1",
            status="PASS_COMPLETE_INPUTS_INVERSES_THIRTEEN_ACTUAL_HELPS_AND_TWENTY_THREE_STAGE_PLAN",
            source_inputs=before,source_count=len(before),planned_stages=[x["name"] for x in plan["stages"]],
            boundary_source=boundary,coordinator_source_inverse=coordinator_inverse,
            whole_original_preflight_inverse=preflight_inverse,
            original2712_driver_inverse=adapter_inverse,original2711_admission_inverse=admission_inverse,
            actual_help_processes=records,actual_bash_parses=bash,inline_python_compiles=inline,
            incomplete_result_controls=controls,exact_sparse_checkout=True,all_inputs_unchanged=True,
            Torch_executed=False,native_executed=False,numerical_qualification=False)
        ci.save(out/"report.json",report)
        print(json.dumps(dict(status=report["status"],sources=len(before),stages=23,helps=len(records)),sort_keys=True))
    except BaseException:
        (out/"failure.json").write_text(json.dumps(dict(status="FAIL_SOURCE_PREFLIGHT_RETAINED",
            traceback=traceback.format_exc(),completed_help_processes=records,
            native_executed=False,Torch_executed=False),sort_keys=True,indent=2)+"\n")
        raise


if __name__=="__main__":main()
