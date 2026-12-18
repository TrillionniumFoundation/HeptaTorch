#!/usr/bin/env python3
"""Run the original1800-second complete206 source preparation; no native or Torch."""
import ast, hashlib, json, os, shutil, stat, sys, time, traceback, types
from pathlib import Path
ROOT = Path("/tmp/HeptaTorch-joint3395-full35-complete-inputs-v1/repository")
VALIDATION = ROOT.parent / "validation-source"
PRIOR = Path("/tmp/HeptaTorch-joint3395-full35-cold-bridge-v1/repository")
OUT = Path("/tmp/HeptaTorch-joint3395-full35-preparation-v1")
PREPARED = Path("/tmp/HeptaTorch-joint3395-full35-prepared-v1")
PACKAGE = "tools/current_runtime/training_f32_joint3395_full35_v1"
ADMISSION = PRIOR.parent / "actual-profile/admission.json"
ADMISSION_PIN = dict(bytes=585070, sha256="8144250db3060b939c327f1faf44fd1a08d69f259206102c66eef3acca7bd5b0")
COPY_PIN = dict(bytes=6303925, sha256="5630fa381bcb97c4fc964d3c86e75e64a5807215105d6ee7e0ff086f3699b5e5")
SUPERVISOR_PIN = dict(bytes=9586, sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
def need(v,m):
    if not v: raise ValueError("actual3395 full206 bootstrap: "+m)
def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
def encoded(x):
    return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def physical(path):
    a=path.lstat()
    need(path.is_absolute() and path.resolve(strict=True)==path
         and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical single-link full input: "+str(path))
    raw=path.read_bytes();b=path.lstat()
    keys=("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")
    need(all(getattr(a,k)==getattr(b,k) for k in keys),"whole physical input unchanged")
    return raw,dict(path=str(path),content=pin(raw),physical={k:getattr(b,k) for k in keys})
def resources():
    memory=[row.split() for row in Path("/proc/meminfo").read_text().splitlines() if row.startswith("MemAvailable:")]
    need(len(memory)==1 and memory[0][2]=="kB","actual memory units")
    return dict(memory_available_bytes=int(memory[0][1])*1024,disk_free_bytes=shutil.disk_usage(OUT.parent).free)
def write(path,raw,mode=0o644,existing=False):
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():
        need(existing,"fresh create-only output: "+str(path))
        current,row=physical(path)
        need(current==raw and stat.S_IMODE(row["physical"]["st_mode"])==mode,"full same-byte and same-mode existing source")
        return row
    with path.open("xb") as stream:
        stream.write(raw);stream.flush();os.fsync(stream.fileno())
    path.chmod(mode)
    current,row=physical(path);need(current==raw and stat.S_IMODE(row["physical"]["st_mode"])==mode,"complete independent source write")
    return row
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.version_info[:2]==(3,12),"original isolated CPython3.12 source semantics")
    os.umask(0o022);started=time.monotonic();payload_raw=sys.stdin.buffer.read();payload=json.loads(payload_raw)
    need(payload["schema"]=="heptatorch.actual3395.full206.source-request.v1","fixed source-only request")
    before=resources()
    need(before["memory_available_bytes"]>=3<<30 and before["disk_free_bytes"]>=2<<30,"full original source-preparation startup reserves")
    need(not OUT.exists() and not PREPARED.exists(),"fresh source-attempt and source-preparation roots")
    OUT.mkdir();write(OUT/"request-input.json",payload_raw)
    report=dict(schema="heptatorch.actual3395.complete206.source-preparation-attempt.v1",status="RUNNING",
        native_executed=False,Torch_executed=False,original33_executed=False,original35_qualified=False,
        actual_outer_command_routes_admitted=False,resource_before=before)
    def save(): (OUT/"report.json").write_bytes(encoded(report))
    save();inputs={};copies={}
    failed=False
    try:
        raw,row=physical(ROOT.parent/"complete-copy-inputs.json");need(pin(raw)==COPY_PIN,"complete previously verified6139 copy manifest")
        inputs[str(ROOT.parent/"complete-copy-inputs.json")]=row
        raw,row=physical(ADMISSION);need(pin(raw)==ADMISSION_PIN,"entire actual original-and-current cold admission")
        need(json.loads(raw)["status"]=="PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY","actual cold-only scope")
        inputs[str(ADMISSION)]=row
        need(len(payload["prior_sources"])==25,"all prior ten adapter and fifteen shared-reader files")
        for relative,want in payload["prior_sources"].items():
            rel=Path(relative);need(not rel.is_absolute() and ".." not in rel.parts,"safe fixed source path")
            raw,row=physical(PRIOR/rel)
            need(pin(raw)=={k:want[k] for k in ("bytes","sha256")}
                 and stat.S_IMODE(row["physical"]["st_mode"])==want["mode"],"whole original prior source and mode")
            inputs[str(PRIOR/rel)]=row
            copies[relative]=write(ROOT/rel,raw,want["mode"],existing=True)
        for relative,want in payload["new_sources"].items():
            rel=Path(relative);need(not rel.is_absolute() and ".." not in rel.parts and relative not in copies,"unique new fixed source")
            raw=want["content"].encode()
            need(pin(raw)=={k:want[k] for k in ("bytes","sha256")} and want["mode"]==0o644,"full new frozen source")
            if relative.endswith(".py"):ast.parse(raw,filename=relative)
            copies[relative]=write(ROOT/rel,raw,want["mode"],existing=True)
        report["source_copies"]=copies;report["original_inputs"]=inputs;save()
        check_path=ROOT/PACKAGE/"check_preparation_source.py"
        check_raw,_=physical(check_path)
        check=types.ModuleType("actual3395_complete_prepare_source_check");check.__file__=str(check_path)
        sys.modules[check.__name__]=check
        exec(compile(check_raw,str(check_path),"exec",dont_inherit=True,optimize=0),check.__dict__)
        report["source_check"]=check.check();save()
        supervisor_path=ROOT/"tests/current_runtime_process.py"
        raw,row=physical(supervisor_path);need(pin(raw)==SUPERVISOR_PIN,"entire unchanged original process supervisor")
        inputs[str(supervisor_path)]=row
        m=types.ModuleType("actual3395_original206_process_supervisor");m.__file__=str(supervisor_path);sys.modules[m.__name__]=m
        exec(compile(raw,str(supervisor_path),"exec",dont_inherit=True,optimize=0),m.__dict__)
        stage=OUT/"prepare-original206";stage.mkdir()
        argv=[sys.executable,"-I","-S","-B",str(ROOT/PACKAGE/"prepare_execution.py"),
              "--admission",str(ADMISSION),"--expected-admission-sha256",ADMISSION_PIN["sha256"],
              "--output",str(PREPARED),"--validation-source",str(VALIDATION)]
        request=dict(argv=argv,cwd=str(ROOT),timeout_seconds=1800)
        write(stage/"request.json",encoded(request));report["request"]=request;save()
        print(json.dumps(dict(stage="complete-original206",state="starting",argv=argv)),flush=True)
        receipt=m.execute(argv,stage,1800,cwd=ROOT,mirror_stderr=False)
        write(stage/"process.json",encoded(receipt));report["receipt"]=receipt;save()
        need(receipt.get("started") is True and receipt.get("exit_code")==0
             and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True
             and receipt.get("stderr_bytes")==0 and not any(receipt.get(k) for k in
             ("timed_out","forced_cleanup","execution_error","cleanup_errors","running_descendants_after_cleanup")),
             "unchanged original full source supervisor and complete streams")
        for channel in ("stdout","stderr"):
            raw,row=physical(stage/("runner."+channel))
            need(pin(raw)==dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]),"whole original child stream")
            inputs[str(stage/("runner."+channel))]=row
        raw,row=physical(PREPARED/"preparation.json");p=json.loads(raw)
        need(p["status"]=="PREPARED_ALL206_SOURCE_INVERSES_ONLY"
             and (p["functions"],p["units"],p["whole_file_inverse_files"],p["fixed_validation_files"])==(3395,29,206,2829)
             and p["fixed_validation_bytes"]==708963896
             and p["source_sha256"]=="fc490a6d79ef389fb86b2fa4ba7a398589ef7931a8bfe0477a0bd8403ea86795"
             and p["native_sha256"]=="7addbce8a9aab618099a6296349b13db87f8b352fec634f57cddbac648b90d52"
             and p["actual_outer_command_routes_admitted"] is False,"complete actual3395 source population, no outer-route credit")
        report.update(status="PASS_COMPLETE_ORIGINAL206_SOURCE_PREPARATION_ONLY",preparation=row)
        print(json.dumps(dict(stage="complete-original206",state="completed",original_files=206,validation_files=2829)),flush=True)
    except BaseException:
        failed=True;report.update(status="FAIL_COMPLETE_ORIGINAL206_SOURCE_PREPARATION_RETAINED",error=traceback.format_exc())
        print(report["error"],file=sys.stderr,flush=True)
    finally:
        try:
            for path,row in inputs.items():need(physical(Path(path))[1]==row,"all original source/admission inputs unchanged after stage")
            for relative,row in copies.items():need(physical(ROOT/relative)[1]==row,"all exact copied sources unchanged after stage")
            after=resources();need(after["memory_available_bytes"]>=1<<30 and after["disk_free_bytes"]>=1<<30,"unchanged final source-stage reserves")
            report.update(inputs=inputs,resource_after=after,all_declared_input_files_unchanged=True)
        except BaseException:
            failed=True;report.update(status="FAIL_COMPLETE_ORIGINAL206_SOURCE_PREPARATION_RETAINED",readback_error=traceback.format_exc())
        report["elapsed_seconds"]=time.monotonic()-started;save()
        print(json.dumps({k:report[k] for k in ("status","native_executed","Torch_executed","original33_executed","original35_qualified")},sort_keys=True),flush=True)
    return int(failed)
if __name__=="__main__":raise SystemExit(main())
