#!/usr/bin/env python3
"""Source-only closed-input and full original-adapter checks for the fresh F64 job."""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]


def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    need=lambda ok,message: None if ok else (_ for _ in ()).throw(ValueError(message))
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated source-only Python with site and bytecode disabled")
    out=args.output.absolute();out.mkdir(parents=True,exist_ok=False)
    ci=load(HERE/"run.py","f64_fresh_preflight_full_coordinator")
    before_lock,before=ci.fixed_inputs()
    plan=ci.make_plan(out/"never-executed-native",before_lock,before)
    ci.save(out/"complete-plan.json",plan)
    adapter=load(ci.GATE/"adapter.py","f64_fresh_preflight_original_runner")
    admission=load(ci.GATE/"admission.py","f64_fresh_preflight_original_admission")
    runner_proof=adapter.derive()[1]
    reference_reader=ci.reference_reader()
    need(reference_reader.DERIVATION["whole_original_function_inverse"] is True,
         "actual original reference-reader imports and whole function inverse")
    admission_proof=admission.derive()[1]
    need(runner_proof["whole_original_file_inverse"] is True,"complete original native and pure runner inverse")
    help_paths=[HERE/"run.py",ci.GATE/"run.py",ci.GATE/"check.py",
       ROOT/"tools/current_runtime/f64_leaf_seed_version_v1/build.py",
       ROOT/"tools/current_runtime/rankn_clone_leaf_overlap_v1/build.py",
       ci.REFERENCE/"collect_reference.py",ci.previous.HERE/"observe_build.py"]
    helpers=[]
    for index,path in enumerate(help_paths):
        proc=subprocess.run([sys.executable,"-I","-S","-B",str(path),"--help"],
                            capture_output=True,timeout=60)
        prefix=out/("help-%02d"%index)
        prefix.with_suffix(".stdout").write_bytes(proc.stdout)
        prefix.with_suffix(".stderr").write_bytes(proc.stderr)
        need(proc.returncode==0 and not proc.stderr and proc.stdout,"actual unchanged CLI help")
        helpers.append(dict(path=str(path.relative_to(ROOT)),exit_code=proc.returncode,
          stdout=ci.identity(prefix.with_suffix(".stdout")),stderr=ci.identity(prefix.with_suffix(".stderr")),
          stdout_EOF=True,stderr_EOF=True))
    workflow=json.loads(ci.WORKFLOW.read_bytes())
    checkout=workflow["jobs"]["complete2712"]["steps"][0]["with"]["sparse-checkout"].splitlines()
    need(set(checkout)=={"/"+name for name in before},"exact complete sparse checkout without prefix omission")
    need(len(checkout)==len(set(checkout)),"one checkout entry per complete captured producer")
    for path in workflow["on"]["push"]["paths"]:
        need(path in before or path in ("tools/ci/package_evidence_v1.py",
            "tools/ci/split_evidence16_v1.py","tools/ci/split_evidence_v1.py"),
            "explicit executable input trigger")
    bash=[]
    for index,step in enumerate(workflow["jobs"]["complete2712"]["steps"]):
        if "run" not in step:continue
        p=out/("workflow-step-%02d.sh"%index);p.write_text(step["run"])
        proc=subprocess.run(["bash","-n",str(p)],capture_output=True,timeout=30)
        need(proc.returncode==0 and not proc.stdout and not proc.stderr,"actual complete Bash parse")
        bash.append(dict(step=index,source=ci.identity(p),exit_code=0))
    # An arbitrary failure exit must never grant the retained-original classification.
    controls=[]
    for candidate in ({},dict(status="FAIL_ORIGINAL_F64_REFUSAL_PREDICATES_RETAINED")):
        try:ci.qualify_report(candidate,"legacy")
        except (ValueError,KeyError):controls.append("REJECTED_INCOMPLETE_OR_ARBITRARY_EXIT1_REPORT")
        else:raise ValueError("incomplete original failure report admitted")
    after_lock,after=ci.fixed_inputs()
    need(before_lock==after_lock and before==after,"all complete source bytes unchanged")
    report=dict(schema="heptatorch.common2712.f64-fresh-source-preflight.v1",
       status="PASS_COMPLETE_INPUT_CLOSURE_ORIGINAL_INVERSES_SEVEN_ACTUAL_HELPS_AND_TWENTY_STAGE_PLAN",
       source_inputs=before,source_count=len(before),planned_stages=[x["name"] for x in plan["stages"]],
       native_and_pure_original_runner_inverse=runner_proof,original2711_complete_admission_inverse=admission_proof,
       actual_help_processes=helpers,actual_bash_parses=bash,
       exact_sparse_checkout=True,arbitrary_legacy_failure_controls=controls,
       all_inputs_unchanged=True,Torch_executed=False,native_executed=False,numerical_qualification=False)
    ci.save(out/"report.json",report)
    print(json.dumps(dict(status=report["status"],sources=len(before),stages=len(plan["stages"]),
                         actual_help_processes=len(helpers),actual_bash_parses=len(bash)),sort_keys=True))


if __name__=="__main__":
    main()
