#!/usr/bin/env python3
"""Supervise immutable archive recovery only; never execute recovered programs."""
import argparse,ast,hashlib,importlib.util,json,os,resource,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
PACKAGE="tools/ci/corrected2364_archive_recovery_v1"
def identity(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def original(path):
    first=path.lstat()
    assert stat.S_ISREG(first.st_mode) and first.st_nlink==1
    raw=path.read_bytes();last=path.lstat()
    keys=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
    assert tuple(getattr(first,k) for k in keys)==tuple(getattr(last,k) for k in keys)
    return raw,{"identity":identity(raw),"physical":dict(zip(keys,(getattr(last,k) for k in keys)))}
def save(path,value):
    raw=(json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
    with path.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--source-lock-sha256",required=True)
    args=parser.parse_args()
    repo=args.repository.resolve(strict=True);out=args.output.absolute()
    assert HERE==repo/PACKAGE
    out.parent.mkdir(parents=True,exist_ok=True);out.mkdir()
    before={};receipt=None
    try:
        lock_raw,lock_physical=original(HERE/"source-lock.json")
        assert hashlib.sha256(lock_raw).hexdigest()==args.source_lock_sha256
        lock=json.loads(lock_raw)
        assert set(p.name for p in HERE.iterdir())==set(lock["package_files"])
        before[PACKAGE+"/source-lock.json"]=lock_physical
        for name,pin in lock["inputs"].items():
            raw,observed=original(repo/name)
            assert identity(raw)==pin,name
            if name.endswith(".py"):ast.parse(raw,filename=name)
            elif name.endswith(".json"):json.loads(raw)
            before[name]=observed
        config_raw,_=original(HERE/"config.json");config=json.loads(config_raw)
        assert config["publication_commit"]=="68575e2be7ddd94107ebe63cb7f264d60008edc3"
        assert config["out"]=="/tmp/heptatorch_corrected2364_archive_recovery_ci_v1"
        assert len(config["routes"])==48
        controller=HERE/"recover.py"
        assert hashlib.sha256(original(controller)[0]).hexdigest()==config["controller_sha256"]
        support=repo/"tests/current_runtime_process.py"
        spec=importlib.util.spec_from_file_location("complete_original_recovery_process",support)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        command=[sys.executable,"-I","-S","-B",str(controller),hashlib.sha256(config_raw).hexdigest(),str(HERE/"config.json")]
        save(out/"execution-request.json",{"argv":command,"cwd":str(repo),"timeout_seconds":600,"memory_limit_bytes":1073741824,"cpu_seconds":600,"no_product_execution":True,"inputs_before":before})
        process=out/"process";process.mkdir()
        resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
        resource.setrlimit(resource.RLIMIT_CPU,(600,605))
        receipt=module.execute(command,process,600,cwd=repo)
        assert receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"],receipt
        assert not receipt["forced_cleanup"] and not receipt.get("cleanup_errors") and not receipt.get("running_descendants_after_cleanup"),receipt
        report_raw,report_physical=original(Path(config["out"])/"recovery-report.json")
        report=json.loads(report_raw)
        assert report["status"]=="PASS_FIVE_ARCHIVES_ALL6186_MEMBERS"
        assert report["files"]==6186 and report["bytes"]==190896871 and len(report["stages"])==5
        assert all(report[k] is False for k in ("native_executed","pure_executed","cold_executed","Torch_executed"))
        after={name:original(repo/name)[1] for name in before}
        assert after==before,"all exact execution sources unchanged"
        result={"schema":"heptatorch.corrected2364.ci-archive-recovery-supervision.v1","status":"PASS_READONLY_RECOVERY_ONLY","original_process":receipt,"recovery_report":report_physical,"inputs_before":before,"inputs_after":after,"no_product_executed":True,"no_old_process_replayed":True}
        save(out/"report.json",result);print(json.dumps(result,sort_keys=True))
        return 0
    except BaseException as error:
        failure={"schema":"heptatorch.corrected2364.ci-archive-recovery-supervision-failure.v1","type":type(error).__name__,"error":str(error),"traceback":traceback.format_exc(),"original_process":receipt,"inputs_before":before,"no_product_executed":True}
        save(out/"failure.json",failure);print(json.dumps(failure,sort_keys=True),file=sys.stderr)
        raise
if __name__=="__main__":raise SystemExit(main())
