#!/usr/bin/env python3
"""Independent local source-only verification of the published four Make targets.

This controller does not execute, replace, or grant a pass to the H controller
or its separate 8 GiB reserve gate. It starts no H job and imports no Torch.
"""
import hashlib,importlib.util,json,os,shutil,stat,sys,traceback
from pathlib import Path
CONFIG=Path("/tmp/heptatorch-source-offline-07fe418/local-source-config.json")
INTAKE=Path("/tmp/heptatorch-root-d5c0a953b5f8/intake/f32-make-source-inputs.json")
ORIGINAL=Path("/tmp/heptatorch-source-offline-07fe418/repository")
ROOT=Path("/heptatorch-local-source-make-07fe418-v1")
TARGETS=("unified3395-fma-source","unified3395-double-source","unified3410-triple-source","unified3424-amsgrad-source")
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path,mode=None):
    p=Path(path);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary complete single-link file "+str(p))
    if mode is not None:need(stat.S_IMODE(a.st_mode)==mode,"exact mode "+str(p))
    raw=p.read_bytes();b=p.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable whole file "+str(p))
    return raw
def save(path,obj):
    with Path(path).open("x") as f:f.write(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n")
def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:f.write(raw)
    path.chmod(0o644)
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated local controller")
    os.umask(0o022);ROOT.mkdir(exist_ok=False)
    result=dict(schema="heptatorch.f32-chain.independent-local-source-only.v1",
        status="FAIL_INDEPENDENT_LOCAL_SOURCE_MAKE",native_executed=False,Torch_executed=False,
        numerically_qualified=False,full_pytorch_rewrite_complete=False,
        H_controller_executed=False,H_resource_gate_passed=False,H_unknown_jobs_replayed=False)
    try:
        cfgraw=read(CONFIG);cfg=json.loads(cfgraw);intakeraw=read(INTAKE);intake=json.loads(intakeraw)
        external={str(CONFIG):pin(cfgraw),str(INTAKE):pin(intakeraw),str(Path(__file__).resolve()):pin(read(Path(__file__).resolve()))}
        need(cfg["source_ref"]=="07fe418e94c37942a0b266b863feaf9814281bc3","exact fixed repository ref")
        need(tuple(cfg["expected"])==TARGETS and len(cfg["file_pins"])==17,"exact four source stages and seventeen added inputs")
        save(ROOT/"local-request-config.json",cfg)
        save(ROOT/"local-execution-scope.json",dict(source_only=True,root=str(ROOT),local_disk_before=shutil.disk_usage(ROOT)._asdict(),
            H_resource_gate_passed=False,H_resource_gate_executed=False,
            explanation="Independent local source-only verification; the original H controller and its 8 GiB reserve gate are untouched."))
        lockraw=read(ORIGINAL/cfg["base_lock_path"],0o644)
        need(pin(lockraw)==cfg["base_lock_pin"] and lockraw.decode()==intake["base_lock"],"whole original source lock")
        lock=json.loads(lockraw);need(len(lock["files"])==869,"complete original population")
        need(set(intake["files"])==set(cfg["file_pins"]),"complete original seventeen supplied files")
        inputs=dict(lock["files"]);need(cfg["base_lock_path"] not in inputs,"separate original lockself")
        inputs[cfg["base_lock_path"]]=cfg["base_lock_pin"]
        for name,want in cfg["file_pins"].items():
            need(name not in inputs and pin(intake["files"][name].encode())==want,"whole supplied immutable input "+name)
            inputs[name]=want
        need(len(inputs)==887,"complete 887 fixed input population")
        repo=ROOT/"repository";repo.mkdir()
        old_inputs={};new_inputs={}
        for name,want in sorted(inputs.items()):
            rel=Path(name);need(not rel.is_absolute() and all(p not in ("",".","..") for p in rel.parts),"relative fixed input "+name)
            raw=read(ORIGINAL/rel,0o644);need(pin(raw)==want,"whole fixed input "+name)
            write(repo/rel,raw);need(pin(read(repo/rel,0o644))==want,"complete copied input "+name)
            old_inputs[str(ORIGINAL/rel)]=want;new_inputs[str(repo/rel)]=want
        actual_names={str(p.relative_to(repo)) for p in repo.rglob("*") if p.is_file()}
        need(actual_names==set(inputs),"exact fresh complete copied source domain")
        save(ROOT/"complete-source-inputs-before.json",dict(original=old_inputs,copied=new_inputs,external=external))
        sup=repo/"tools/current_runtime/unified_profiles_r126_v1/process.py"
        need(pin(read(sup,0o644))==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"complete unchanged original supervisor")
        spec=importlib.util.spec_from_file_location("independent_local_original_process",sup);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
        make=Path("/usr/bin/make");make_raw=read(make)
        argv=[str(make),"--no-print-directory","-j8",*TARGETS]
        logs=ROOT/"process";logs.mkdir()
        request=dict(argv=argv,cwd=str(repo),timeout_seconds=6300,make=pin(make_raw))
        save(logs/"request.json",request)
        print(json.dumps(dict(status="LOCAL_887_INPUTS_VERIFIED_STARTING_SOURCE_MAKE",copied_files=887,argv=argv)),flush=True)
        terminal=P.execute(argv,logs,6300,cwd=repo,mirror_stderr=True)
        save(logs/"terminal.json",terminal);result["process"]=terminal
        need(json.loads(read(logs/"runner.json"))==terminal and json.loads(read(logs/"request.json"))==request,"complete original actual receipt and request")
        for channel in ("stdout","stderr"):
            need(pin(read(logs/("runner."+channel)))==dict(bytes=terminal[channel+"_bytes"],sha256=terminal[channel+"_sha256"]),"whole actual stream "+channel)
        need(terminal["started"] and terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"]
             and terminal["stderr_bytes"]==0 and not any(terminal.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"complete actual original supervised Make")
        stages={}
        for name,want in cfg["expected"].items():
            stage=repo/"build"/name;source=read(stage/"aggregate.hepta");proof_raw=read(stage/"source-admission.json");proof=json.loads(proof_raw)
            need(pin(source)==want["source"] and proof["source"]==want["source"] and proof["functions"]==want["functions"] and proof["status"]==want["status"],"entire source and complete original gate "+name)
            stages[name]=dict(source=pin(source),functions=proof["functions"],status=proof["status"],proof=pin(proof_raw),
                              source_path=str(stage/"aggregate.hepta"),proof_path=str(stage/"source-admission.json"))
            write(ROOT/(name+"-source-admission.json"),proof_raw)
        need(all(pin(read(p,0o644))==want for p,want in old_inputs.items()),"all 887 original whole inputs unchanged")
        need(all(pin(read(p,0o644))==want for p,want in new_inputs.items()),"all 887 copied whole inputs unchanged")
        need(all(pin(read(p))==want for p,want in external.items()),"whole local config, intake and controller unchanged")
        need(read(make)==make_raw,"actual Make executable unchanged")
        save(ROOT/"complete-source-inputs.json",dict(original=old_inputs,copied=new_inputs,external=external))
        result.update(status="PASS_INDEPENDENT_LOCAL_MAKE_FMA_DOUBLE_TRIPLE_AMSGRAD_SOURCES",
            source_ref=cfg["source_ref"],stages=stages,original_files=887,copied_files=887,
            all_inputs_unchanged=True,source_only_make_targets=True,parallel_make_jobs=8,
            actual_make=pin(make_raw),complete_source_inputs=pin(read(ROOT/"complete-source-inputs.json")),
            local_disk_after=shutil.disk_usage(ROOT)._asdict())
    except BaseException:result["error"]=traceback.format_exc()
    save(ROOT/"report.json",result)
    print(json.dumps({k:result.get(k) for k in ("status","original_files","copied_files","stages","error")}),flush=True)
    return int(result["status"]!="PASS_INDEPENDENT_LOCAL_MAKE_FMA_DOUBLE_TRIPLE_AMSGRAD_SOURCES")
if __name__=="__main__":raise SystemExit(main())
