#!/usr/bin/env python3
"""Supervise new archive readers and the unchanged strict comparison predicates."""
import argparse,hashlib,importlib.util,json,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
PACKAGE="tools/ci/select60003_corrected2364_recomparison_v1"
READER="tests/rankn_select_backward60003_corrected2364_recomparison_v1"
RECOVERY="tools/ci/corrected2364_archive_recovery_v1"
RECOVERED=Path("/tmp/heptatorch_corrected2364_archive_recovery_ci_v1")
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def original(path):
    before=path.lstat()
    assert path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode) and before.st_nlink==1
    raw=path.read_bytes();after=path.lstat()
    keys=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
    assert tuple(getattr(before,k) for k in keys)==tuple(getattr(after,k) for k in keys)
    return raw,dict(**pin(raw),physical=[getattr(after,k) for k in keys])
def save(path,value):
    with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--source-lock-sha256",required=True)
    args=parser.parse_args()
    repo=args.repository.resolve(strict=True);out=args.output.absolute()
    assert HERE==repo/PACKAGE and __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    out.mkdir(mode=0o700,parents=True,exist_ok=False)
    before={};receipts={};comparison=None
    try:
        lock_raw,_=original(HERE/"source-lock.json")
        assert pin(lock_raw)["sha256"]==args.source_lock_sha256
        lock=json.loads(lock_raw)
        assert lock["schema"]=="heptatorch.select60003.corrected2364-recomparison-CI-sources.v1"
        assert set(p.name for p in HERE.iterdir())==set(lock["package_files"])
        before[PACKAGE+"/source-lock.json"]=original(HERE/"source-lock.json")[1]
        for name,expected in lock["inputs"].items():
            raw,identity=original(repo/name)
            assert pin(raw)=={k:expected[k] for k in ("bytes","sha256")},name
            before[name]=identity
        process_module=load(repo/"tests/current_runtime_process.py","new_archive_comparison_process_supervisor")
        source_lock=lock["reader_source_lock_sha256"];recovery_lock=lock["corrected2364_recovery_source_lock_sha256"]
        common=[sys.executable,"-I","-S","-B"]
        commands=[
          ("source-only",common+[str(repo/READER/"run.py"),"--official-payload",str(out/"official/compact/payload"),
            "--production-root",str(RECOVERED),"--output",str(out/"source-only"),"--source-lock-sha256",source_lock,"--source-only"],60),
          ("corrected2364-recovery",common+[str(repo/RECOVERY/"run.py"),"--repository",str(repo),
            "--output",str(out/"corrected2364-recovery"),"--source-lock-sha256",recovery_lock],900),
          ("original-official-restoration",common+[str(repo/READER/"restore_official.py"),"--output",str(out/"official")],1200),
          ("strict-comparison",common+[str(repo/READER/"run.py"),"--official-payload",str(out/"official/compact/payload"),
            "--production-root",str(RECOVERED),"--output",str(out/"strict"),"--source-lock-sha256",source_lock],300),
        ]
        save(out/"execution-request.json",dict(commands=[dict(stage=n,argv=c,timeout_seconds=t) for n,c,t in commands],
             source_lock_sha256=args.source_lock_sha256,inputs_before=before,native_executed=False,Torch_executed=False))
        for name,command,timeout in commands:
            directory=out/"processes"/name;directory.mkdir(parents=True)
            receipt=process_module.execute(command,directory,timeout,cwd=repo);receipts[name]=receipt
            save(out/(name+"-process.json"),receipt)
            assert receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"],receipt
            assert not any(receipt.get(k) for k in ("forced_cleanup","cleanup_errors","execution_error","timed_out","running_descendants_after_cleanup")),receipt
        comparison_raw,comparison_identity=original(out/"strict/comparison.json")
        comparison=json.loads(comparison_raw)
        assert comparison["status"]=="PASS_FINITE_STRICT17_NUMERIC_PUBLIC_REFERENCE_COMPARISON"
        assert comparison["differences"]==[] and comparison["fields"]==comparison["expected_fields"]==19584
        assert comparison["snapshots"]==1152 and comparison["shared_public_error_comparisons"]==1128
        assert comparison["Version_exceptions"]==comparison["numeric_tolerance"]==0 and comparison["byte_normalization"] is False
        after={name:original(repo/name)[1] for name in before};assert after==before
        result=dict(schema="heptatorch.select60003.corrected2364-recomparison-CI.v1",
            status="PASS_CORRECTED2364_SELECT144_VS_ORIGINAL_OFFICIAL144",original_reference_run=49601898345,
            actual_comparison=pin(comparison_raw),actual_comparison_physical=comparison_identity,
            original_processes=receipts,inputs_before=before,inputs_after=after,
            old_failure_preserved=True,old_native_rerun=False,old_Torch_rerun=False,old_pure_rerun=False,
            native_executed=False,Torch_executed=False,compiler_executed=False,Version_exceptions=0,numeric_tolerance=0)
        save(out/"report.json",result)
        print(json.dumps({k:result[k] for k in ("status","actual_comparison","native_executed","Torch_executed")},sort_keys=True),flush=True)
    except BaseException:
        save(out/"failure.json",dict(schema="heptatorch.select60003.corrected2364-recomparison-CI-failure.v1",
            traceback=traceback.format_exc(),original_processes=receipts,inputs_before=before,
            comparison_status=None if comparison is None else comparison["status"],
            native_executed=False,Torch_executed=False,compiler_executed=False,original_processes_rerun=False))
        raise
if __name__=="__main__":main()
