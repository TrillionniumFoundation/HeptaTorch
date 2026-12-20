#!/usr/bin/env python3
"""Run the unchanged original32 plan after full dependency restoration and exact cold binding."""
import argparse,ast,fcntl,hashlib,importlib.util,json,stat,sys,time,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
BUILD_SHA="54803e9359ef508c343e77841e0c671f0a7f0b7e08306749add730cad8cb9f8e"
SOURCE_SHA="8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2"
IMAGE_SHA="b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057"
ORACLE_LOCK="/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/strict-oracle.lock"
def need(ok,message):
    if not ok:raise ValueError("complete original live32: "+message)
def write(path,value):
    with path.open("x")as stream:stream.write(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n")
def load(path,name,inputs):
    raw=inputs.bind(path)
    module=types.ModuleType(name);module.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--preparation",type=Path,required=True)
    ap.add_argument("--build",type=Path,required=True)
    ap.add_argument("--original-package",type=Path,required=True)
    ap.add_argument("--torch-python",type=Path,required=True)
    ap.add_argument("--oracle-lock",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--prepare-only",action="store_true")
    ap.add_argument("--prepared-gate",type=Path)
    args=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and
         sys.version_info[:3]==(3,12,16),"exact original isolated Python3.12.16")
    prep=args.preparation.resolve(strict=True);candidate=prep/"candidate"
    build=args.build.resolve(strict=True);original=args.original_package.resolve(strict=True)
    need(str(args.oracle_lock)==ORACLE_LOCK and args.oracle_lock.is_file(),"same existing original35 Oracle lock")
    out=args.output.absolute();need(not out.exists(),"fresh separate execution directory");out.mkdir(parents=True)
    sys.path.insert(0,str(candidate/"tests"));sys.path.insert(0,str(candidate/"tests/current_runtime_original35"))
    from binding import Inputs
    inputs=Inputs()
    report=dict(schema="heptatorch.original-live32.complete-assembly-execution.v1",status="RUNNING",
        preparation=str(prep),candidate=str(candidate),build_directory=str(build),source_sha256=SOURCE_SHA,
        native_sha256=IMAGE_SHA,original_cases=32,original_frames=2132,timeout_seconds=1800,
        prepare_only=args.prepare_only,native_executed=False,Torch_executed=False,
        original_comparisons_changed=False,original_owner_checks_changed=False,
        full_pytorch_rewrite_complete=False,whole35_status="OPEN")
    try:
        inputs.bind(Path(__file__).resolve())
        inputs.bind(Path(sys.executable).resolve())
        source_lock=json.loads(inputs.bind(HERE/"source-lock.json"))
        need({p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}==
             {r["path"]for r in source_lock["files"]}|{"source-lock.json"},"entire executed source package")
        for row in source_lock["files"]:
            raw=inputs.bind(HERE/row["path"],row["sha256"])
            need(len(raw)==row["bytes"]and stat.S_IMODE((HERE/row["path"]).stat().st_mode)==row["mode"],"entire source bytes/modes")
        assembled=json.loads(inputs.bind(prep/"report.json"))
        need(assembled["status"]=="PASS_COMPLETE_PHYSICAL_ASSEMBLY_ONLY"and
             assembled["original_files"]==18842 and assembled["original_bytes"]==1750264671 and
             assembled["final_files"]==18843 and assembled["final_bytes"]==1750287248 and
             assembled["installed_new_files"]==assembled["explicitly_replaced_original_files"]==1 and
             assembled["full_original_candidate_unchanged"]is True and assembled["native_or_Torch_executed"]is False,
             "complete independent physical candidate assembly")
        copy_raw=inputs.bind(prep/"copy-index.json",assembled["copy_index"]["sha256"])
        need(len(copy_raw)==assembled["copy_index"]["bytes"],"entire physical copy census")
        census=json.loads(copy_raw)
        need(len(census["records"])==18842 and len(census["installed"])==2,"complete original and explicit candidate source census")
        proof=json.loads(inputs.bind(prep/"source-check.json",assembled["source_check"]["sha256"]))
        need(proof["status"]=="PASS_COMPLETE_SOURCE_AND_ORIGINAL32_READER_ONLY"and
             proof["original_group_seconds"]==1800 and proof["original_prepare_seconds"]==180,
             "complete source derivation and original process bounds")
        need(inputs.bind(candidate/"tests/current_runtime_live32.py")==inputs.bind(HERE/"derived/current_runtime_live32.py")and
             inputs.bind(candidate/"tests/current_runtime_live32_readback.py")==inputs.bind(HERE/"basis/current_runtime_live32_readback.py")and
             inputs.bind(candidate/"tests/pytorch_tensor_rng_backward_oracle.py")==inputs.bind(HERE/"recovered/pytorch_tensor_rng_backward_oracle.py"),
             "all three complete installed executable, readback and original observer sources")
        budget=ast.parse(inputs.bind(HERE/"basis/original35-qualifier.py"))
        rows=[n for n in budget.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="SUITE_TIMEOUT_SECONDS"for t in n.targets)]
        need(len(rows)==1 and ast.literal_eval(rows[0].value)["live32"]==1800,"exact original group1800")
        process_raw=inputs.bind(HERE/"basis/process.py","36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
        need(inputs.bind(candidate/"tests/current_runtime_process.py")==process_raw,"whole original process supervisor")
        process=types.ModuleType("live32_original_group_supervisor");process.__file__=str(HERE/"basis/process.py")
        exec(compile(process_raw,process.__file__,"exec",dont_inherit=True,optimize=0),process.__dict__)
        if not args.prepare_only:
            need(args.prepared_gate is not None,"a completed new physical prepare gate before first actual mathematical sample")
            raw=inputs.bind(args.prepared_gate)
            gate=json.loads(raw)
            need(gate["status"]=="PASS_ORIGINAL32_COMPLETE_PREPARE_ONLY"and gate["candidate"]==str(candidate)and
                 gate["build_directory"]==str(build)and gate["native_executed"]is False and gate["Torch_executed"]is False,
                 "same candidate and cold image actually prepared, no transferred numerical result")
            report["prepared_gate"]=dict(path=str(args.prepared_gate),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
        argv=[sys.executable,"-I","-S","-B",str(candidate/"tests/current_runtime_live32.py"),
              "--repository",str(candidate),"--source-package",str(original),"--build-directory",str(build),
              "--expected-build-sha256",BUILD_SHA,"--torch-python",str(args.torch_python.absolute()),
              "--output",str(out/"live32")]
        if args.prepare_only:argv.append("--prepare-only")
        report["argv"]=argv
        execution=out/"execution";execution.mkdir()
        with args.oracle_lock.open("a+b")as lock:
            started=time.monotonic();fcntl.flock(lock.fileno(),fcntl.LOCK_EX)
            report["oracle_lock_wait_seconds"]=time.monotonic()-started
            receipt=process.execute(argv,execution,1800,cwd=candidate,mirror_stderr=False)
        report["receipt"]=receipt
        if(out/"live32/report.json").exists():
            raw=inputs.bind(out/"live32/report.json");actual=json.loads(raw)
            report["original_report"]=dict(path="live32/report.json",bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
            report["native_executed"]=actual["native_executed"];report["Torch_executed"]=actual["Torch_executed"]
            report["actual_counts"]={k:actual.get(k)for k in("status","cases","frames","exact_binary32_words","serialized_state_bytes","failures","error")}
        need(receipt["started"]is True and receipt["exit_code"]==0 and receipt["stdout_EOF"]is True and
             receipt["stderr_EOF"]is True and receipt["stderr_bytes"]==0 and not any(receipt.get(k)for k in
             ("timed_out","execution_error","forced_cleanup","cleanup_errors","running_descendants_after_cleanup","terminated_process_groups")),
             "complete original group1800 execution and full stream/process custody")
        need(actual["all_inputs_unchanged"]is True and actual["changed_inputs"]==[]and actual["failures"]==[],
             "complete original bound input census after execution")
        if args.prepare_only:
            need(actual["status"]=="PREPARED_NOT_RUN"and actual["native_executed"]is False and actual["Torch_executed"]is False,
                 "new complete original32 preparation starts no numerical producer")
            report["status"]="PASS_ORIGINAL32_COMPLETE_PREPARE_ONLY"
        else:
            need(actual["status"]=="PASS"and actual["cases"]==32 and actual["frames"]==2132 and
                 actual["exact_binary32_words"]==17455 and actual["serialized_state_bytes"]==1137600 and
                 actual["native_executed"]is True and actual["Torch_executed"]is True,"all original32/frame/numerical/state denominators")
            reader=load(candidate/"tests/current_runtime_live32.py","live32_complete_current_physical_reader",inputs)
            report["physical_qualification"]=reader.qualify_live32(actual,BUILD_SHA,out/"live32",inputs)
            need(report["physical_qualification"]==actual["readback"],"independent complete original per-frame physical replay")
            report["status"]="PASS_ALL_ORIGINAL32_AND_COMPLETE_PHYSICAL_REPLAY"
        errors=inputs.recheck();report["changed_inputs"]=errors
        need(errors==[],"all original and new exact sources unchanged")
        report["all_inputs_unchanged"]=True
    except BaseException:
        report.update(status="FAIL",error=traceback.format_exc())
    finally:
        report["inputs"]=inputs.records;write(out/"report.json",report)
        print(json.dumps({k:report.get(k)for k in("status","actual_counts","native_executed","Torch_executed","error")}),flush=True)
    return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
