#!/usr/bin/env python3
"""Actual explicit2492 activation, per-descriptor refusal, reclamation and separate short-output callers."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import traceback

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
_raw=(HERE/"common.py").read_bytes()
if hashlib.sha256(_raw).hexdigest() != "9ac19b846549cf1aeee0e94d4fb37a2f37bc1c3bf2ed147b85c98e0dd90cec72":
    raise AssertionError("complete actual native boundary common source")
_spec=importlib.util.spec_from_file_location("coexist_boundary_common",HERE/"common.py")
common=importlib.util.module_from_spec(_spec)
exec(compile(_raw,str(HERE/"common.py"),"exec",dont_inherit=True,optimize=0),common.__dict__)
if (HERE/"common.py").read_bytes() != _raw:
    raise AssertionError("common source changed on import")
program,cases,need=common.program,common.cases,common.need
admission=program.admission
identity=common.identity
def actual_process(run, binary, label):
    session = run.session
    need(session.poll() is None and session.input is not None, "actual native child alive before stdin EOF")
    executable = Path("/proc") / str(session.pid) / "exe"
    selected = os.readlink(executable)
    need(selected == str(binary), "actual executed child image is the selected complete2440 native file")
    state, count = hashlib.sha256(), 0
    with executable.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode), "actual process executable is an ordinary file")
        for block in iter(lambda: stream.read(1 << 20), b""):
            state.update(block)
            count += len(block)
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(all(getattr(before, key) == getattr(after, key) for key in fields) and count == before.st_size,
         "entire actual process ELF identity stable throughout read")
    actual = dict(bytes=count, sha256=state.hexdigest())
    need(actual == identity(binary) and actual["sha256"] == session.binary_sha256,
         "every byte of the actual mapped executable equals the fully admitted cold image")
    maps = (Path("/proc") / str(session.pid) / "maps").read_bytes()
    limits = (Path("/proc") / str(session.pid) / "limits").read_bytes()
    need(str(binary).encode() in maps, "selected exact native file is mapped in this actual process")
    for name, raw in (("maps", maps), ("limits", limits)):
        (run.output / (label + "." + name)).write_bytes(raw)
    return dict(pid=session.pid, frame=run.calls, stdin_open=True, process_alive=True,
        selected_executable=selected, actual_proc_exe=actual,
        original_transport_executable_sha256=session.binary_sha256,
        actual_proc_file_stat={key:getattr(before,key) for key in fields},
        maps=admission.reference.byte_identity(maps), limits=admission.reference.byte_identity(limits))



def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("parent-build","candidate-build","short-callers","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "literal Python -I -S -B with assertions")
    parent,candidate,short=(p.resolve(strict=True) for p in
        (args.parent_build,args.candidate_build,args.short_callers))
    binaries=common.binaries(parent,candidate,short)
    build=common.builds(parent,candidate,short)
    census=common.census(sys.modules[__name__])
    sources=common.sources()
    plan=cases.plan(program)
    output=args.output.resolve()
    output.mkdir(parents=True,exist_ok=False)
    common.snapshot(output,sources)
    report=dict(schema="heptatorch.typed-view-coexistence.native-boundaries.v1",status="RUNNING",
        complete_build_before=build,complete_predicates_before=census,sources=sources,plan=plan,
        sessions=[],native_executed=False,Torch_executed=False,
        complete3104_numerical_execution=False,old_qualification_transferred=False,
        production_ELF_used_for_ordinary_cases=True,short_callers_separately_declared=True,
        runtime_qualified=False,public_qualification="HOLD")
    run=None
    try:
        for spec in plan:
            directory=output/spec["name"]
            directory.mkdir(exist_ok=False)
            binary=binaries[spec["image"]]
            run=program.Runner(binary,directory,owner_cas=True)
            before=actual_process(run,binary,"before")
            report["native_executed"]=True
            result=cases.execute(run,program,spec)
            after=actual_process(run,binary,"after")
            process=dict(before=before,after=after)
            common.write_json(directory/"actual-process.json",process)
            run.finish()
            storage=run.cas.report()
            session=dict(directory=spec["name"],spec=spec,result=result,binary=identity(binary),
                frames=run.calls,owner_observations=run.owners,rollback_frames=run.rollbacks,
                owner_storage=dict(kind="whole-owner-cas",writer=run.cas_source,**storage),
                actual_process=identity(directory/"actual-process.json"))
            report["sessions"].append(session)
            run=None
            common.write_json(output/"report.json",report)
            print(common.canonical(dict(completed=len(report["sessions"]),planned=len(plan),session=spec["name"],
                frames=session["frames"],owner_observations=session["owner_observations"])),flush=True)
        need(len(report["sessions"]) == len(plan) == 9, "every separate declared actual native child completed")
        report["complete_build_after"]=common.builds(parent,candidate,short)
        report["complete_predicates_after"]=common.census(sys.modules[__name__])
        need(report["complete_build_after"] == build and report["complete_predicates_after"] == census
             and common.retained_sources(output,sources) == sources,
             "entire physical admissions, source closure and actual CodeTypes unchanged after all cases")
        report.update(status="PASS_COMPLETE_EXPLICIT2492_NATIVE_ACTIVATION_BOUNDARIES",
            actual_native_children=9,production_native_children=7,separate_short_native_children=2,
            actual_activation_frames=5,complete_original_setup_cycles=8,
            frames=sum(s["frames"] for s in report["sessions"]),
            owner_observations=sum(s["owner_observations"] for s in report["sessions"]),
            rollback_frames=sum(s["rollback_frames"] for s in report["sessions"]))
    except BaseException:
        report["status"]="FAIL_EXPLICIT2492_NATIVE_BOUNDARIES"
        report["traceback"]=traceback.format_exc()
        if run is not None:
            try:
                run.session.close_input()
            finally:
                run.frames.close()
                run.witnesses.close()
        raise
    finally:
        common.write_json(output/"report.json",report)
    print(common.canonical({key:report[key] for key in
        ("status","actual_native_children","actual_activation_frames","frames","owner_observations",
         "rollback_frames","runtime_qualified","public_qualification")}),flush=True)


if __name__ == "__main__":
    main()
