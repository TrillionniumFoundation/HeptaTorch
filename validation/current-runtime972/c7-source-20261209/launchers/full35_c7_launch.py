#!/usr/bin/env python3
"""Run all original35 suites on actual972 after the same-repository1124/1175 gate."""
from pathlib import Path
import fcntl,hashlib,importlib.util,json,os,stat,sys,time,traceback
B=Path("/home/qq/heptatorch-cbbf7222-20261208")
ROOT=B/"canonical972-original35-v1/candidate"
BUILD=B/"canonical972-integrated-build-v1/native"
STRICT=B/"strict-oracle-v1/bin/python"
OUT=B/"canonical972-original35-numeric-v1"
COORD=B/"full35-coordination-c7/full35-process-v1"
SOURCE_GATE=B/"canonical972-c7-source-preflight-v1/report.json"
F64=B/"canonical972-f64-view-c7-v1"
SOURCE="4abdf7a55b1d9d29c07a1ce3551772b704a7136bc6f66eabf03200aaf502e464"
IMAGE="ef542783cd5532b0aebb13c6ccad29549a9f4ed9185df34fa8a5fabd9cf4e7a5"
DIGEST="15d1b7a0142e4805fb05625c4b8cac94911745642c94d4f9de0bc35b5e9b9768"
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def need(value,message):
    if not value:raise ValueError(message)
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def save(path,value):
    path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def run():
    need(sys.flags.isolated and not sys.flags.optimize,"original predicates enabled in isolated Python")
    COORD.mkdir(parents=True,exist_ok=False)
    inputs={}
    def bind(path):
        path=Path(path).absolute();need(path.resolve(strict=True)==path and path.is_file() and not path.is_symlink(),"physical launch input")
        raw=path.read_bytes();row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(path.stat().st_mode))
        need(str(path) not in inputs or inputs[str(path)]==row,"launch input changed")
        inputs[str(path)]=row;return raw
    bind(Path(__file__).resolve());bind(Path(sys.executable).resolve())
    gate=json.loads(bind(SOURCE_GATE))
    need(gate["status"]=="PASS_SOURCE_ADMISSION_ONLY" and len(gate["stages"])==33
         and not gate["failures"] and gate["source_sha256"]==SOURCE and gate["native_sha256"]==IMAGE,
         "all31 original and2 explicit new source gates actually passed")
    built=json.loads(bind(BUILD/"build.json"))
    need(sha(bind(BUILD/"build.json"))==DIGEST and built["source_sha256"]==SOURCE
         and built["native_sha256"]==IMAGE and built["functions"]==972 and len(built["units"])==21,
         "one unchanged actual972 physical build")
    f64=json.loads(bind(F64/"report.json"));physical=json.loads(bind(F64/"physical-qualification.json"))
    need(f64["status"]=="PASS" and f64["cases"]==1124 and not f64["failures"]
         and f64["source_sha256"]==SOURCE and f64["native_sha256"]==IMAGE,
         "the actual same-repository complete1124 numerical gate")
    need(physical.get("cases")==1124 and physical.get("native_sessions")==1175
         and physical.get("complete_raw_physical_replay") is True
         and physical.get("status")=="PASS_PHYSICAL_F64_VIEW"
         and physical.get("source_sha256")==SOURCE and physical.get("native_sha256")==IMAGE
         and physical.get("actual_build_sha256")==DIGEST,
         "the original full1175 physical Replay precedes all35")
    witness_path=B/"canonical972-f64-sqrt-controls-native-v1/report.json"
    witness=json.loads(bind(witness_path))
    need(witness["status"]=="SCOPED_PASS_TWO_ORIGINAL_F64_SQRT_CONTROLS" and witness["actual_sessions"]==2
         and witness["source_sha256"]==SOURCE and witness["native_sha256"]==IMAGE,
         "both newly successful original unary control/lifetime sessions passed on actual972")
    supervisor_path=ROOT/"tests/current_runtime_process.py";bind(supervisor_path)
    supervisor=load(supervisor_path,"canonical972_original_complete_process_supervisor")
    core=[sys.executable,"-I","-S","-B"]
    report=dict(schema="heptatorch.canonical972.original35-launch-coordination.v1",
        status="RUNNING",source_sha256=SOURCE,native_sha256=IMAGE,build_sha256=DIGEST,
        original_groups=35,original_cases=16365,mandatory_F64_cases=1124,
        mandatory_F64_sessions=1175,original_per_group_deadlines_unchanged=True,
        stages=[],old_v4_29of35_failure_preserved=True,full_pytorch_rewrite_complete=False)
    def stage(name,argv,timeout):
        directory=COORD/name;directory.mkdir()
        print(json.dumps(dict(stage=name,status="RUNNING",argv=argv)),flush=True)
        receipt=supervisor.execute(argv,directory,timeout,cwd=ROOT,mirror_stderr=False)
        save(directory/"process.json",receipt)
        row=dict(name=name,process_directory=str(directory),process_sha256=sha((directory/"process.json").read_bytes()),receipt=receipt)
        report["stages"].append(row);save(COORD/"report.json",report)
        need(receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"]
             and receipt["stderr_bytes"]==0 and not receipt.get("timed_out") and not receipt.get("forced_cleanup")
             and not receipt.get("cleanup_errors") and not receipt.get("running_descendants_after_cleanup"),
             "complete clean original-supervisor stage: "+name)
    try:
        wait=time.monotonic()
        print(json.dumps(dict(stage="WAITING_FOR_ORACLE_LOCK")),flush=True)
        with (B/"oracle.lock").open("a+b") as lock:
            fcntl.flock(lock,fcntl.LOCK_EX);report["lock_wait_seconds"]=time.monotonic()-wait
            # These are unchanged strict original producers at their required physical roles.
            stage("strict16-semantic-reference",core+[str(ROOT/"tools/current_runtime/canonical927_integration/semantic_reference_runner.py"),
                "--torch-python",str(STRICT),"--output",str(B/"canonical972-semantic-reference-c7-v1")],600)
            stage("strict10-typed-control-reference",core+[str(ROOT/"tests/typed_relu_controls/run.py"),
                "--torch-python",str(STRICT),"--output",str(B/"canonical972-typed-reference-c7-v1")],600)
            command=core+[str(ROOT/"tests/qualify_current_runtime.py"),"--build-directory",str(BUILD),
                "--torch-python",str(STRICT),"--tool-build",str(B/"generator-prerequisites-v1/current-entropy"),
                "--stack-build",str(B/"generator-prerequisites-v1/stack-build"),
                "--f64-view-directory",str(F64),"--output",str(OUT)]
            stage("complete-original35",command,43200)
        result=json.loads(bind(OUT/"qualification.json"))
        report["qualification_sha256"]=sha((OUT/"qualification.json").read_bytes())
        report["qualified_report_status"]=result.get("status")
        report["status"]="COMPLETED_ORIGINAL35_PROCESS_REQUIRES_EXACT_REPORT_CENSUS"
    except BaseException:
        report.update(status="FAIL",error=traceback.format_exc())
    for path in list(inputs):bind(Path(path))
    report["inputs"]=inputs;report["all_launch_inputs_unchanged"]=True
    save(COORD/"report.json",report)
    print(json.dumps({k:report.get(k) for k in ("status","qualification_sha256","qualified_report_status","error")}),flush=True)
    return 0 if report["status"]=="COMPLETED_ORIGINAL35_PROCESS_REQUIRES_EXACT_REPORT_CENSUS" else 1
if __name__=="__main__":raise SystemExit(run())
