"""Execute and physically reread the complete original public-F64 logical192 group."""
import argparse
import contextlib
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import stat
import sys
import time
import traceback
import types

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
BUILD_SHA="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae"
SOURCE_SHA="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
NATIVE_SHA="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
SUPERVISOR_SHA="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
COMMON_SHA="29d25567c08e309c25d96d56f4476e3842ceda164c9647eb5c9397a04fad181a"

def need(ok,message):
    if not ok:raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def dump(path,value):
    with path.open("x")as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")

def stable(path):
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"whole ordinary single-link producer")
    digest=hashlib.sha256()
    with path.open("rb")as f:
        for block in iter(lambda:f.read(1048576),b""):digest.update(block)
    after=path.lstat()
    key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    need(key(before)==key(after),"complete stable producer read")
    return dict(bytes=before.st_size,sha256=digest.hexdigest(),mode=stat.S_IMODE(before.st_mode),
                device=before.st_dev,inode=before.st_ino,mtime_ns=before.st_mtime_ns,ctime_ns=before.st_ctime_ns,nlink=before.st_nlink)

def producers():
    result={}
    for folder in ("tools","tests","compatibility","original800","validation"):
        for path in sorted((ROOT/folder).rglob("*")):
            if path.is_file()or path.is_symlink():
                need(not path.is_symlink()and"__pycache__"not in path.parts and path.suffix!=".pyc",
                     "complete uncached producer census")
                result[str(path.relative_to(ROOT))]=stable(path)
    return result

def module(path,name,inputs,expected=None):
    raw=inputs.bind(path,expected)
    value=types.ModuleType(name);value.__file__=str(path);sys.modules[name]=value
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    return value

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-directory",required=True,type=Path)
    parser.add_argument("--expected-build-sha256",required=True)
    parser.add_argument("--f64-view-reference",required=True,type=Path)
    parser.add_argument("--f64-view-reference-execution",required=True,type=Path)
    parser.add_argument("--output",required=True,type=Path)
    args=parser.parse_args()
    args.build_directory=args.build_directory.resolve(strict=True)
    output=args.output.resolve();output.mkdir(parents=True,exist_ok=False)
    process=output/"processes";process.mkdir()
    started=time.monotonic()
    report=dict(schema="heptatorch.common2019.original-public-f64-logical192.driver.v1",status="FAIL",
                required_original35_group="public_f64_logical192",native_executed=False,Torch_executed=False,
                original192_numerical_predicates_unchanged=True,original196_session_population_unchanged=True,
                extra_f64_noAD1124_counted_as_this_original_group=False,
                full_pytorch_rewrite_complete=False,full_project_status="HOLD")
    before=None;inputs=None;common=None
    try:
        need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
             "complete unoptimized isolated actual qualification")
        need(args.expected_build_sha256==BUILD_SHA,"exact current2019 actual build")
        need(shutil.disk_usage(output).free>8*1024**3,"8GiB evidence budget on the actual output filesystem")
        raw=(ROOT/"tests/public_f64_logical/common.py").read_bytes()
        need(sha(raw)==COMMON_SHA,"whole original input binder")
        common=types.ModuleType("public192_driver_original_common")
        common.__file__=str(ROOT/"tests/public_f64_logical/common.py")
        exec(compile(raw,common.__file__,"exec"),common.__dict__)
        inputs=common.Inputs()
        inputs.bind(Path(__file__).resolve());inputs.bind(Path(sys.executable).resolve(strict=True))
        before=producers();dump(output/"producer-before.json",before)
        derive=module(HERE/"derive.py","public192_driver_source_inverse",inputs)
        relation=derive.verify(ROOT,inputs);dump(output/"source-inverse-before.json",relation)
        reader=module(HERE/"reader2019.py","public192_driver_complete_physical_reader",inputs)
        reference=reader.restore_reference(ROOT,output/"original192-reference",inputs)
        view=dict(root=str(args.f64_view_reference.resolve(strict=True)),
                  execution=str(args.f64_view_reference_execution.resolve(strict=True)))
        cli=reader.reader_cli(ROOT,args.build_directory,BUILD_SHA,reference,view)
        argv=[sys.executable,"-I","-S","-B",str(HERE/"qualify2019.py"),*cli,"--output",str(output/"qualification")]
        dump(process/"request.json",dict(argv=argv,cwd=str(ROOT),timeout_seconds=1200))
        supervisor=module(ROOT/"tests/current_runtime_process.py","public192_original_process_supervisor",inputs,SUPERVISOR_SHA)
        with(process/"console.stdout").open("x")as stream,(process/"console.stderr").open("x")as errors:
            with contextlib.redirect_stdout(stream),contextlib.redirect_stderr(errors):
                receipt=supervisor.execute(argv,process,1200,cwd=ROOT,mirror_stderr=False)
        need(receipt["started"]is True and receipt["stdout_EOF"]is True and receipt["stderr_EOF"]is True
             and receipt["forced_cleanup"]is False and not receipt.get("timed_out")
             and not receipt.get("error")and not receipt.get("execution_error")
             and receipt["cleanup_errors"]==[]and receipt["running_descendants_after_cleanup"]==[]
             and receipt["terminated_process_groups"]==[],"entire actual original1200-second process and descendant custody")
        actual=json.loads(inputs.bind(output/"qualification/report.json"))
        report.update(native_executed=actual.get("native_executed")is True,
                      original_status=actual.get("status"),original_process_exit_code=receipt["exit_code"],
                      actual_report=stable(output/"qualification/report.json"))
        need(receipt["exit_code"]==0,"actual unchanged192 observer completed successfully")
        checked=reader.qualify_public192(actual,ROOT,args.build_directory,BUILD_SHA,
                 output/"qualification",output/"original192-reference",inputs,process)
        dump(output/"complete-original196-physical-readback.json",checked)
        need(checked["cases"]==192 and checked["native_sessions"]==196
             and checked["packet_controls"]==18 and checked["allocation_controls"]==2
             and checked["native_boundary_controls"]==2
             and checked["complete_original_reader_reapplied"]is True
             and checked["complete_raw_frames_reparsed"]is True
             and checked["full_owner_archives_rechecked"]is True,
             "every original case, original control and all196 full physical sessions")
        with reader.frozen_reader(ROOT,inputs)as qualified:
            post_args=reader.reader_arguments(ROOT,args.build_directory,BUILD_SHA,
                output/"qualification",reference,view)
            actual_build,actual_reference,actual_execution,cold=qualified.run.admit(post_args,inputs)
            dump(output/"complete-current2019-after.json",post_args.current_admission)
            need(actual["cold_admission_inputs"]==cold,"entire actual before/after cold input population")
            need(actual_build["source_sha256"]==SOURCE_SHA and actual_build["native_sha256"]==NATIVE_SHA,
                 "same complete current2019 native image after every original physical replay")
        report.update(status="PASS_COMPLETE_CURRENT2019_ORIGINAL_PUBLIC_F64_LOGICAL192",
            native_executed=True,Torch_executed=False,original_actual_Torch_reference_reused=True,
            tensor_cases=192,native_sessions=196,packet_controls=18,allocation_controls=2,native_boundary_controls=2,
            retained_scope_refusals=1,explicit_original_view_successors=1,
            outside_native_scope_Torch_observations=6,actual_original_Torch_observations=200,
            original_inner900_outer1200_second_deadlines_unchanged=True,
            exact_current_cold_input_count=len(cold),complete_current_native_artifacts=117,
            complete_current2019_and_recursive_source_ancestry_before_after=True,
            complete_three_original_view_lifetime_companions_replayed=True,
            complete_original192_and196_physical_readback=True,
            source_sha256=SOURCE_SHA,native_sha256=NATIVE_SHA,actual_build_sha256=BUILD_SHA,
            frames=checked["frames"],assertions=checked["assertions"],
            source_relation=relation,reference_manifest_sha256=reader.MANIFEST_SHA,
            original_reference_sha256=reader.REFERENCE_SHA,original_reference_execution_sha256=reader.EXECUTION_SHA)
    except BaseException as error:
        report.update(error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
    finally:
        if before is not None:
            try:
                after=producers();dump(output/"producer-after.json",after)
                need(after==before,"entire independent source population unchanged after the complete actual gate")
                report["complete_producer_before_after_equal"]=True
            except BaseException as error:
                report.update(status="FAIL",producer_after_error=str(error))
        if inputs is not None:
            errors=inputs.recheck();report.update(inputs=inputs.records,input_recheck_errors=errors,all_inputs_unchanged=not errors)
            if errors:report["status"]="FAIL"
        report["elapsed_seconds"]=time.monotonic()-started
        dump(output/"report.json",report)
    print(json.dumps({key:report.get(key)for key in ("status","tensor_cases","native_sessions","frames","assertions","elapsed_seconds","error")},sort_keys=True),flush=True)
    return 0 if report["status"]=="PASS_COMPLETE_CURRENT2019_ORIGINAL_PUBLIC_F64_LOGICAL192"else 1

if __name__=="__main__":
    raise SystemExit(main())
