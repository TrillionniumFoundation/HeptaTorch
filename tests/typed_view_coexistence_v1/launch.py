#!/usr/bin/env python3
"""Supervise both original isolation populations and all explicit activation/short-output native and pure stages."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
_raw=(HERE/"common.py").read_bytes()
if hashlib.sha256(_raw).hexdigest() != "9ac19b846549cf1aeee0e94d4fb37a2f37bc1c3bf2ed147b85c98e0dd90cec72":
    raise AssertionError("complete boundary orchestration common source")
_spec=importlib.util.spec_from_file_location("coexist_full_boundary_common",HERE/"common.py")
common=importlib.util.module_from_spec(_spec)
exec(compile(_raw,str(HERE/"common.py"),"exec",dont_inherit=True,optimize=0),common.__dict__)
if (HERE/"common.py").read_bytes() != _raw:
    raise AssertionError("common unchanged during import")
need=common.need

SUPERVISOR=ROOT/"tests/current_runtime_process.py"
SUPERVISOR_SHA="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"


def plan(parent,candidate,short,output,python):
    args=["--parent-build",str(parent),"--candidate-build",str(candidate),"--short-callers",str(short)]
    prefix=[str(python),"-I","-S","-B"]
    return [
        dict(name="old-parent8",argv=[*prefix,str(ROOT/"tests/unified_autograd_isolation_v1/run.py"),
            "--binary",str(parent/"cold-a/heptatorch"),"--repository",str(ROOT),
            "--output",str(output/"isolation/parent")],timeout=7200),
        dict(name="old-candidate8",argv=[*prefix,str(ROOT/"tests/unified_autograd_isolation_v1/run.py"),
            "--binary",str(candidate/"cold-a/heptatorch"),"--repository",str(ROOT),
            "--output",str(output/"isolation/candidate")],timeout=7200),
        dict(name="activation-native",argv=[*prefix,str(HERE/"native.py"),*args,
            "--output",str(output/"native")],timeout=7200),
        dict(name="activation-pure",argv=[*prefix,str(HERE/"replay.py"),*args,
            "--native",str(output/"native"),"--output",str(output/"pure")],timeout=7200),
        dict(name="old-isolation-pure",argv=[*prefix,str(HERE/"isolation_replay.py"),*args,
            "--native",str(output/"isolation"),"--output",str(output/"isolation-pure")],timeout=7200),
    ]


def preflight(path):
    report=json.loads(Path(path).read_bytes())
    need(report["schema"] == "heptatorch.typed-view-coexistence.runtime-source.v1"
         and report["status"] == "PASS_COMPLETE_EXPLICIT2492_RUNTIME_SOURCE_ONLY"
         and report["sources"] == common.sources()
         and report["checker"] == common.identity(HERE/"check.py")
         and report["native_executed"] is False and report["Torch_executed"] is False
         and report["runtime_qualified"] is False and report["public_qualification"] == "HOLD",
         "complete actual source preflight and every physical producer input")
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("parent-build","candidate-build","short-callers","preflight","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "literal Python -I -S -B and assertions")
    parent,candidate,short,preflight_path=(p.resolve(strict=True) for p in
        (args.parent_build,args.candidate_build,args.short_callers,args.preflight))
    source=preflight(preflight_path)
    build=common.builds(parent,candidate,short)
    output=args.output.resolve()
    need(not output.exists(), "fresh entire execution evidence root")
    output.mkdir(parents=True,exist_ok=False)
    (output/"processes").mkdir()
    (output/"isolation").mkdir()
    planned=plan(parent,candidate,short,output,Path(sys.executable))
    supervisor=common.load(SUPERVISOR,"coexist_original_whole_supervisor",SUPERVISOR_SHA)
    report=dict(schema="heptatorch.typed-view-coexistence.execution.v1",status="RUNNING",
        preflight=source,preflight_file=common.identity(preflight_path),
        complete_build_before=build,plan=planned,processes=[],
        original_unactivated_isolation8_per_image=True,native_boundary_children=9,
        original_native_children=16,actual_Torch_executed=False,
        old_qualification_transferred=False,runtime_qualified=False,public_qualification="HOLD")
    try:
        for stage in planned:
            directory=output/"processes"/stage["name"]
            directory.mkdir(exist_ok=False)
            receipt=supervisor.execute(stage["argv"],directory,stage["timeout"],cwd=ROOT)
            inputs=common.program.admission.reference.Inputs()
            common.program.admission.reference.completed(receipt,directory,inputs)
            inputs.recheck()
            report["processes"].append(dict(name=stage["name"],receipt=receipt,
                complete_receipt=common.identity(directory/"runner.json")))
            common.write_json(output/"report.json",report)
        report["complete_build_after"]=common.builds(parent,candidate,short)
        need(report["complete_build_after"] == build and preflight(preflight_path) == source,
             "whole source/preflight and all local physical cold receipts unchanged after all supervised stages")
        report["status"]="PASS_COMPLETE_EXPLICIT2492_BOUNDARY_EXECUTION"
    except BaseException:
        report["status"]="FAIL_EXPLICIT2492_BOUNDARY_EXECUTION"
        report["traceback"]=traceback.format_exc()
        raise
    finally:
        common.write_json(output/"report.json",report)
    print(common.canonical(dict(status=report["status"],supervised_stages=len(planned),
        original_native_children=16,native_boundary_children=9,runtime_qualified=False,
        public_qualification="HOLD")),flush=True)


if __name__ == "__main__":
    main()
