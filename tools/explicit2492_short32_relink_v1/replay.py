#!/usr/bin/env python3
"""Replay the entire one original short32 case and all actual Owner evidence without native execution."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
_raw=(ROOT/"tests/typed_view_coexistence_v1/common.py").read_bytes()
if hashlib.sha256(_raw).hexdigest() != "9ac19b846549cf1aeee0e94d4fb37a2f37bc1c3bf2ed147b85c98e0dd90cec72":
    raise AssertionError("complete pure boundary common source")
_spec=importlib.util.spec_from_file_location("coexist_pure_common",ROOT/"tests/typed_view_coexistence_v1/common.py")
common=importlib.util.module_from_spec(_spec)
exec(compile(_raw,str(ROOT/"tests/typed_view_coexistence_v1/common.py"),"exec",dont_inherit=True,optimize=0),common.__dict__)
if (ROOT/"tests/typed_view_coexistence_v1/common.py").read_bytes() != _raw:
    raise AssertionError("common source changed on import")

_binding_raw=(HERE/"binding.py").read_bytes()
if hashlib.sha256(_binding_raw).hexdigest() != "2393846c285e840935f55d67b9e63dc04400d85142c118834eec2fbecd48e3da":
    raise AssertionError("complete local isolated short32 binding")
_binding_spec=importlib.util.spec_from_file_location("isolated_short32_binding",HERE/"binding.py")
binding=importlib.util.module_from_spec(_binding_spec)
exec(compile(_binding_raw,str(HERE/"binding.py"),"exec",dont_inherit=True,optimize=0),binding.__dict__)
if (HERE/"binding.py").read_bytes()!=_binding_raw:
    raise AssertionError("whole isolated binding unchanged during import")

program,cases,need=common.program,common.cases,common.need
identity,canonical=common.identity,common.canonical
def bind_process(directory, session, build, binary, transport):
    path = directory / "actual-process.json"
    need(identity(path) == session["actual_process"], "entire original actual-process receipt")
    receipt = json.loads(path.read_bytes())
    before, after = receipt["before"], receipt["after"]
    need(set(receipt) == {"before","after"}
         and before["pid"] == after["pid"] == transport["pid"]
         and before["frame"] == 1 and after["frame"] == session["frames"],
         "same actual native child covers every frame of all16 complete public graphs")
    fields = {"st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink"}
    for label, value in (("before", before), ("after", after)):
        need(value["stdin_open"] is True and value["process_alive"] is True
             and value["selected_executable"] == str(binary)
             and value["actual_proc_exe"] == build["binary"]
             and value["original_transport_executable_sha256"] == build["native_sha256"]
             and set(value["actual_proc_file_stat"]) == fields
             and value["actual_proc_file_stat"]["st_size"] == build["binary"]["bytes"]
             and stat.S_ISREG(value["actual_proc_file_stat"]["st_mode"]),
             "complete original actual mapped ELF, process state and file identity")
        for name in ("maps", "limits"):
            need(identity(directory / (label + "." + name)) == value[name],
                 "every original actual process map and limit byte")
        need(str(binary).encode() in (directory / (label + ".maps")).read_bytes(),
             "complete original process maps contain the selected actual native image")
    need(before["actual_proc_file_stat"] == after["actual_proc_file_stat"],
         "same entire executed file identity before and after all native public graph lifetimes")
    return dict(receipt=identity(path), pid=transport["pid"], entire_actual_executable=build["binary"],
                all_original_maps_and_limits_read=True)



def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ("root","preflight","native","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "literal Python -I -S -B with assertions")
    value=binding.contract()
    binding.enabled(value)
    root,preflight_path,native_root=(p.resolve(strict=True) for p in
        (args.root,args.preflight,args.native))
    output=args.output.absolute()
    need(root!=output and native_root!=output and native_root not in output.parents and not output.exists(),
         "fresh complete pure readback output outside actual native evidence")
    before_inventory=common.inventory(native_root)
    report=json.loads((native_root/"report.json").read_bytes())
    spec=binding.selected_spec()
    plan=[spec]
    need(report["schema"]=="heptatorch.explicit2492.short32-isolated-native.v1"
         and report["status"]=="PASS_ONE_ORIGINAL_SHORT32_NATIVE_CASE_WITH_NEW_LINKER"
         and report["plan"]==plan and len(report["sessions"])==1
         and report["actual_native_children"]==1 and report["actual_short_activation_refusals"]==2
         and report["complete_original_short32_case_executed"] is True
         and report["native_executed"] is True and report["Torch_executed"] is False
         and report["complete3104_numerical_execution"] is False
         and report["old_qualification_transferred"] is False
         and report["original_failed_run_remains"]=="failure"
         and report["original_objects_recompiled"] is False
         and report["old_production_linker_replaced"] is False and report["short63_executed"] is False
         and report["short_caller_separately_declared"] is True
         and report["runtime_qualified"] is False and report["public_qualification"]=="HOLD",
         "exact isolated original short32 population without a transferred or broader qualification")
    build,binary=binding.relink_receipt(root,preflight_path)
    native=common.load(HERE/"native.py","isolated_short32_actual_native_entry","952c6af76df34310c79a55520a3eed822572cb0f20c250a6a8c3bb4731c40d7d")
    census=common.census(native)
    need(build==report["complete_build_before"]==report["complete_build_after"]
         and census==report["complete_predicates_before"]==report["complete_predicates_after"]
         and report["preflight"]==identity(preflight_path)
         and report["sources"]==binding.preflight(preflight_path)["sources"],
         "complete actual physical admission and original nineteen-field CodeType receipts")
    binding.source_recheck(native_root,report["sources"])
    session,=report["sessions"]
    need(session["spec"]==spec and session["directory"]==spec["name"]
         and session["binary"]==identity(binary),"same whole original short32 session and actual ELF")
    image=identity(binary)
    run=program.Replay(native_root/spec["name"],dict(native_sha256=image["sha256"]))
    process=bind_process(native_root/spec["name"],session,
        dict(binary=image,native_sha256=image["sha256"]),binary,run.transport)
    actual=cases.execute(run,program,spec)
    need(actual==session["result"],"every original response, geometry, lifetime and full Owner replay")
    proof=run.finish(session)
    proof["actual_process"]=process
    for field in ("frames","owner_observations","rollback_frames"):
        need(proof[field]==report[field],"complete original "+field+" count and EOF")
    # The unchanged wire parser already enforces every failed reply's exact32-byte extent.
    selected=[row for row in run.frames if row["label"] in
              ("short32:activation-0","short32:activation-1")]
    need(len(selected)==2 and all(row["actual_status"]==row["expected_status"]==3
         and row["owner_unchanged"] is True
         and run.transport["rows"][row["frame"]-1]["response_bytes"]==32 for row in selected),
         "two entire actual short-output32 status3 responses and full pointer/Owner rollback")
    after_build,after_binary=binding.relink_receipt(root,preflight_path)
    need(after_build==build and after_binary==binary and common.census(native)==census
         and common.inventory(native_root)==before_inventory,
         "all physical admissions, CodeTypes and every actual saved byte unchanged during pure replay")
    binding.source_recheck(native_root,report["sources"])
    result=dict(schema="heptatorch.explicit2492.short32-isolated-readback.v1",
        status="PASS_ONE_ORIGINAL_SHORT32_CASE_AND_COMPLETE_RAW_OWNER_REPLAY",
        build=build,actual_predicates=census,source_inventory=report["sources"],
        original_report=identity(native_root/"report.json"),original_inventory=before_inventory,
        session=proof,actual_native_children=1,actual_short_activation_refusals=2,
        complete_original_short32_case_executed=True,complete3104_numerical_execution=False,
        frames=report["frames"],owner_observations=report["owner_observations"],
        rollback_frames=report["rollback_frames"],complete_owner_bytes_read=proof["complete_owner_bytes_read"],
        every_complete_original_frame_response_Owner_and_CAS_consumed=True,
        native_executed_by_reader=False,Torch_executed_by_reader=False,
        original_failed_run_remains="failure",short63_executed=False,
        old_qualification_transferred=False,runtime_qualified=False,public_qualification="HOLD")
    output.mkdir(parents=True,exist_ok=False)
    common.write_json(output/"report.json",result)
    print(canonical({key:result[key] for key in
        ("status","actual_native_children","actual_short_activation_refusals","frames","owner_observations",
         "rollback_frames","complete_owner_bytes_read","runtime_qualified","public_qualification")}),flush=True)


if __name__ == "__main__":
    main()
