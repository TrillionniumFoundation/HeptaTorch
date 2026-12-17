#!/usr/bin/env python3
"""Consume every actual activation frame, response, complete Owner CAS block and process receipt without native execution."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
_raw=(HERE/"common.py").read_bytes()
if hashlib.sha256(_raw).hexdigest() != "119f446b9a10b30f269647567b4da1114f8aad3e8bbe36c73738e77d82ef99c0":
    raise AssertionError("complete pure boundary common source")
_spec=importlib.util.spec_from_file_location("coexist_pure_common",HERE/"common.py")
common=importlib.util.module_from_spec(_spec)
exec(compile(_raw,str(HERE/"common.py"),"exec",dont_inherit=True,optimize=0),common.__dict__)
if (HERE/"common.py").read_bytes() != _raw:
    raise AssertionError("common source changed on import")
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
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("parent-build","candidate-build","short-callers","native","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "literal Python -I -S -B with assertions")
    parent,candidate,short,root=(p.resolve(strict=True) for p in
        (args.parent_build,args.candidate_build,args.short_callers,args.native))
    output=args.output.resolve()
    need(root != output and root not in output.parents and not output.exists(),
         "fresh pure output outside complete original evidence")
    before_inventory=common.inventory(root)
    report=json.loads((root/"report.json").read_bytes())
    plan=cases.plan(program)
    need(report["schema"] == "heptatorch.typed-view-coexistence.native-boundaries.v1"
         and report["status"] == "PASS_COMPLETE_EXPLICIT2492_NATIVE_ACTIVATION_BOUNDARIES"
         and report["plan"] == plan and len(report["sessions"]) == 9
         and report["actual_native_children"] == 9 and report["production_native_children"] == 7
         and report["separate_short_native_children"] == 2
         and report["actual_activation_frames"] == 5 and report["complete_original_setup_cycles"] == 8
         and report["native_executed"] is True and report["Torch_executed"] is False
         and report["complete3104_numerical_execution"] is False
         and report["old_qualification_transferred"] is False
         and report["production_ELF_used_for_ordinary_cases"] is True
         and report["short_callers_separately_declared"] is True
         and report["runtime_qualified"] is False and report["public_qualification"] == "HOLD",
         "complete declared activation boundary population, without a transferred numerical qualification")
    build=common.builds(parent,candidate,short)
    binaries=common.binaries(parent,candidate,short)
    native=common.load(HERE/"native.py","coexist_actual_native_entry",
        "c47e9ec17718e2a39eae4dcb50a57b17ca0ab244ccceb4fa1e30a284cfa5f1a9")
    census=common.census(native)
    need(build == report["complete_build_before"] == report["complete_build_after"]
         and census == report["complete_predicates_before"] == report["complete_predicates_after"],
         "complete actual physical source/cold and original nineteen-field CodeType receipts")
    common.retained_sources(root,report["sources"])
    replayed=[]
    for spec,session in zip(plan,report["sessions"]):
        need(session["spec"] == spec and session["directory"] == spec["name"],
             "exact ordered whole boundary sessions")
        binary=binaries[spec["image"]]
        image=identity(binary)
        need(session["binary"] == image, "entire actual selected production or separate companion image")
        run=program.Replay(root/spec["name"],dict(native_sha256=image["sha256"]))
        process=bind_process(root/spec["name"],session,dict(binary=image,native_sha256=image["sha256"]),
                             binary,run.transport)
        actual=cases.execute(run,program,spec)
        need(actual == session["result"], "all original raw replies, geometry, lifetime and complete Owner results replay")
        proof=run.finish(session)
        proof["actual_process"]=process
        replayed.append(proof)
        print(canonical(dict(replayed=len(replayed),planned=len(plan),directory=spec["name"])),flush=True)
    for field in ("frames","owner_observations","rollback_frames"):
        need(sum(row[field] for row in replayed) == report[field],
             "entire original actual " + field + " population")
    need(common.builds(parent,candidate,short) == build and common.census(native) == census
         and common.inventory(root) == before_inventory,
         "all physical admissions, CodeTypes and every retained evidence byte unchanged during pure replay")
    common.retained_sources(root,report["sources"])
    result=dict(schema="heptatorch.typed-view-coexistence.boundary-readback.v1",
        status="PASS_COMPLETE_EXPLICIT2492_BOUNDARIES_AND_ALL_RAW_OWNER_REPLAY",
        build=build,actual_predicates=census,source_inventory=report["sources"],
        original_report=identity(root/"report.json"),original_inventory=before_inventory,
        sessions=replayed,actual_native_children=9,actual_activation_frames=5,
        complete_original_setup_cycles=8,complete3104_numerical_execution=False,
        frames=report["frames"],owner_observations=report["owner_observations"],
        rollback_frames=report["rollback_frames"],
        complete_owner_bytes_read=sum(row["complete_owner_bytes_read"] for row in replayed),
        every_complete_original_frame_response_Owner_and_CAS_consumed=True,
        native_executed_by_reader=False,Torch_executed_by_reader=False,
        old_qualification_transferred=False,runtime_qualified=False,public_qualification="HOLD")
    output.mkdir(parents=True,exist_ok=False)
    common.write_json(output/"report.json",result)
    print(canonical({key:result[key] for key in
        ("status","actual_native_children","actual_activation_frames","frames","owner_observations",
         "rollback_frames","complete_owner_bytes_read","runtime_qualified","public_qualification")}),flush=True)


if __name__ == "__main__":
    main()
