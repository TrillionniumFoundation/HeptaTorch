#!/usr/bin/env python3
"""One unchanged original short32 case over a separately relinked experimental ELF."""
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
_raw=(ROOT/"tests/typed_view_coexistence_v1/common.py").read_bytes()
if hashlib.sha256(_raw).hexdigest() != "9ac19b846549cf1aeee0e94d4fb37a2f37bc1c3bf2ed147b85c98e0dd90cec72":
    raise AssertionError("complete actual native boundary common source")
_spec=importlib.util.spec_from_file_location("coexist_boundary_common",ROOT/"tests/typed_view_coexistence_v1/common.py")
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
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ("root","preflight","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "literal Python -I -S -B with assertions")
    value=binding.contract()
    binding.enabled(value)
    root,preflight_path=(p.resolve(strict=True) for p in (args.root,args.preflight))
    preflight=binding.preflight(preflight_path)
    build,binary=binding.relink_receipt(root,preflight_path)
    census=common.census(sys.modules[__name__])
    sources=binding.source_inventory()
    plan=[binding.selected_spec()]
    output=args.output.absolute()
    need(not output.exists(),"fresh isolated actual short32 evidence")
    output.mkdir(parents=True,exist_ok=False)
    binding.snapshot(output,sources)
    report=dict(schema="heptatorch.explicit2492.short32-isolated-native.v1",status="RUNNING",
        complete_build_before=build,complete_predicates_before=census,sources=sources,plan=plan,
        preflight=identity(preflight_path),sessions=[],native_executed=False,Torch_executed=False,
        native_launch_attempted=False,native_child_created=False,
        complete_native_response_observed=False,complete_transport_responses_recorded=0,
        original_Runner_initialization_completed=False,
        complete3104_numerical_execution=False,old_qualification_transferred=False,
        original_failed_run_remains="failure",original_objects_recompiled=False,
        old_production_linker_replaced=False,short63_executed=False,
        short_caller_separately_declared=True,runtime_qualified=False,public_qualification="HOLD")
    run=None
    try:
        spec,=plan
        directory=output/spec["name"]
        directory.mkdir(exist_ok=False)
        need(type(program.Runner) is type and program.Runner.__mro__==(program.Runner,object)
             and program.Runner.__new__ is object.__new__,
             "unchanged ordinary original Runner allocation without custom metaclass or new")
        run=program.Runner.__new__(program.Runner)
        report["native_launch_attempted"]=True
        report["native_executed"]=None
        program.Runner.__init__(run,binary,directory,owner_cas=True)
        report["native_child_created"]=True
        report["complete_native_response_observed"]=run.session.frames>0
        report["complete_transport_responses_recorded"]=run.session.frames
        report["native_executed"]=True
        report["original_Runner_initialization_completed"]=True
        before=actual_process(run,binary,"before")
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
        need(result["kind"]=="short-output" and result["capacity"]==32
             and result["actual_status3_refusals"]==2
             and result["actual_unchanged_Owner_return_checked"] is True
             and result["production_stream_short_path_claimed"] is False,
             "whole original short32 two refusals and full ordinary Tensor lifetime")
        after_build,after_binary=binding.relink_receipt(root,preflight_path)
        report["complete_build_after"]=after_build
        report["complete_predicates_after"]=common.census(sys.modules[__name__])
        need(after_build==build and after_binary==binary
             and report["complete_predicates_after"]==census
             and binding.source_recheck(output,sources)==sources,
             "whole local admission, sources, CodeTypes and received evidence unchanged")
        report.update(status="PASS_ONE_ORIGINAL_SHORT32_NATIVE_CASE_WITH_NEW_LINKER",
            actual_native_children=1,actual_short_activation_refusals=2,
            complete_original_short32_case_executed=True,
            frames=session["frames"],owner_observations=session["owner_observations"],
            rollback_frames=session["rollback_frames"])
    except BaseException as original_error:
        report["status"]="FAIL_ISOLATED_SHORT32_NATIVE_CASE"
        report["traceback"]=traceback.format_exc()
        if run is not None:
            try:
                failure=binding.module(HERE/"failure.py","1d7a0f04f0c71cda1ab165c04fc0c474b324883530c52712933e758dd7308e28","short32_failure_only_raw_custody")
                session=failure.locate_session(run,original_error,program.wire.Session)
                observed=failure.launch_facts(session)
                report.update(native_child_created=observed["child_created"],
                    complete_native_response_observed=observed["complete_native_response_observed"],
                    complete_transport_responses_recorded=observed["complete_transport_responses_recorded"],
                    native_executed=observed["native_executed"])
                if session is not None:
                    run.session=session
                    report["failure_only_raw_custody"]=failure.capture(run,original_error,output/"failure")
                else:
                    report["failure_only_raw_custody"]=dict(complete=False,
                        reason="no original session object found in the exact constructor traceback",
                        original_failure_reclassified=False)
            except BaseException as diagnostic_error:
                report["failure_only_capture_error"]=dict(type=type(diagnostic_error).__name__,
                    message=str(diagnostic_error),complete=False,original_failure_reclassified=False)
            finally:
                session=getattr(run,"session",None)
                closers=[]
                if session is not None and getattr(session,"input",None) is not None:
                    closers.append(("stdin",session.close_input))
                for label in ("frames","witnesses"):
                    handle=getattr(run,label,None)
                    if handle is not None:
                        closers.append((label,handle.close))
                for label,close in closers:
                    try:
                        close()
                    except BaseException as cleanup_error:
                        report.setdefault("failure_cleanup_errors",[]).append(dict(
                            operation=label,error=repr(cleanup_error),original_failure_reclassified=False))
        raise
    finally:
        common.write_json(output/"report.json",report)
    print(common.canonical({key:report[key] for key in
        ("status","actual_native_children","actual_short_activation_refusals","frames",
         "owner_observations","rollback_frames","runtime_qualified","public_qualification")}),flush=True)


if __name__ == "__main__":
    main()
