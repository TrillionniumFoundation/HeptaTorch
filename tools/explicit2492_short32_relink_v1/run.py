#!/usr/bin/env python3
"""Receive, relink and execute exactly one original short32 case only after the actual dedicated tool is locked."""
import argparse
import hashlib
import importlib.util
from pathlib import Path
import sys
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
_raw=(HERE/"binding.py").read_bytes()
if hashlib.sha256(_raw).hexdigest()!="2393846c285e840935f55d67b9e63dc04400d85142c118834eec2fbecd48e3da":
    raise AssertionError("whole isolated run binding")
_spec=importlib.util.spec_from_file_location("short32_isolated_run_binding",HERE/"binding.py")
b=importlib.util.module_from_spec(_spec)
exec(compile(_raw,str(HERE/"binding.py"),"exec",dont_inherit=True,optimize=0),b.__dict__)
if (HERE/"binding.py").read_bytes()!=_raw:
    raise AssertionError("whole source binding changed during import")


def stages(root, preflight, python):
    prefix=[str(python),"-I","-S","-B"]
    return [
        dict(name="relink",argv=[*prefix,str(HERE/"relink.py"),"--root",str(root),
            "--preflight",str(preflight),"--output",str(root/"relink")],timeout=7200),
        dict(name="native",argv=[*prefix,str(HERE/"native.py"),"--root",str(root),
            "--preflight",str(preflight),"--output",str(root/"native")],timeout=7200),
        dict(name="pure",argv=[*prefix,str(HERE/"replay.py"),"--root",str(root),
            "--preflight",str(preflight),"--native",str(root/"native"),
            "--output",str(root/"pure")],timeout=7200),
    ]


def main():
    b.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "literal Python -I -S -B and all assertions")
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--preflight",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    value=b.contract()
    b.enabled(value)
    preflight_path=args.preflight.resolve(strict=True)
    pre=b.preflight(preflight_path)
    root=args.output.absolute()
    b.need(not root.exists(),"fresh entire isolated experimental run")
    root.mkdir(parents=True,exist_ok=False)
    (root/"processes").mkdir()
    b.snapshot(root,pre["sources"])
    ledger=b.parse(b.read(HERE/"source-edits.json"))
    receive=b.module(HERE/"receive.py",
        ledger["current_sources"][(HERE/"receive.py").relative_to(ROOT).as_posix()]["sha256"],
        "short32_authenticated_whole_receiving_entry")
    supervisor=b.module(ROOT/"tests/current_runtime_process.py",
        "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523",
        "short32_complete_original_ProcessTree")
    plan=stages(root,preflight_path,Path(sys.executable))
    report=dict(schema="heptatorch.explicit2492.short32-isolated-experiment.v1",status="RUNNING",
        preflight=pre,preflight_file=b.identity(b.read(preflight_path)),
        original_failed_run_remains="failure",dedicated_discovery=value["dedicated_discovery"],
        plan=plan,processes=[],old_production_linker_replaced=False,
        original_objects_recompiled=False,short63_executed=False,Torch_executed=False,
        complete3104_executed=False,old_boundary9_executed=False,
        runtime_qualified=False,public_qualification="HOLD")
    try:
        # Receive runs in this coordinator so the original authenticated downloader alone gets the token.
        # Native/relink/pure children use the unchanged ProcessTree environment with no token forwarding.
        prior_argv=sys.argv
        try:
            sys.argv=[str(HERE/"receive.py"),"--preflight",str(preflight_path),"--output",str(root/"received")]
            receive.main()
        finally:
            sys.argv=prior_argv
        report["complete_receiving"]=b.parse(b.read(root/"received/report.json"))
        for stage in plan:
            directory=root/"processes"/stage["name"]
            directory.mkdir(exist_ok=False)
            receipt=supervisor.execute(stage["argv"],directory,stage["timeout"],cwd=ROOT)
            inputs=b.old().program.admission.reference.Inputs()
            b.old().program.admission.reference.completed(receipt,directory,inputs)
            inputs.recheck()
            report["processes"].append(dict(name=stage["name"],complete_original_process_receipt=receipt,
                complete_receipt=b.identity(b.read(directory/"runner.json"))))
            b.replace_report(root/"report.json",report)
        relink,binary=b.relink_receipt(root,preflight_path)
        native=b.parse(b.read(root/"native/report.json"))
        pure=b.parse(b.read(root/"pure/report.json"))
        b.need(native["status"]=="PASS_ONE_ORIGINAL_SHORT32_NATIVE_CASE_WITH_NEW_LINKER"
               and pure["status"]=="PASS_ONE_ORIGINAL_SHORT32_CASE_AND_COMPLETE_RAW_OWNER_REPLAY"
               and pure["build"]==relink==native["complete_build_before"]==native["complete_build_after"]
               and pure["original_report"]==b.identity(b.read(root/"native/report.json"))
               and native["actual_native_children"]==pure["actual_native_children"]==1
               and native["actual_short_activation_refusals"]==pure["actual_short_activation_refusals"]==2,
               "one actual original short32 case, exact two refusals, complete independent pure replay")
        b.need(b.preflight(preflight_path)==pre and b.source_recheck(root,pre["sources"])==pre["sources"],
               "entire trusted source and original preflight retained after all stages")
        report.update(status="PASS_ISOLATED_SHORT32_RELINK_AND_ORIGINAL_CASE_ONLY",
            complete_relink=relink,complete_native=native,complete_pure_readback=pure,
            actual_relink_processes=1,actual_compile_processes=0,actual_application_children=1,
            actual_short32_response_refusals=2,all45_original_objects_reused_byte_identically=True,
            full_original_short32_case_replayed=True,new_experimental_ELF=b.identity(b.read(binary)),
            new_experiment_does_not_change_original_failed_run=True)
    except BaseException:
        report["status"]="FAIL_ISOLATED_SHORT32_RELINK_EXPERIMENT"
        report["traceback"]=traceback.format_exc()
        raise
    finally:
        b.replace_report(root/"report.json",report)
    print(b.canonical(dict(status=report["status"],actual_relink_processes=1,
        actual_compile_processes=0,actual_application_children=1,original_failed_run_remains="failure",
        runtime_qualified=False,public_qualification="HOLD")).decode(),flush=True)


if __name__=="__main__":
    main()
