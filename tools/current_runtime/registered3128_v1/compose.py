#!/usr/bin/env python3
"""Reconstruct the exact unified3128 runtime from the complete registered source checkout."""
import argparse,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE="tools/current_runtime/registered3112_v1"
JOIN="tools/current_runtime/unified3128_v1"
PROCESS="tools/current_runtime/combined_matmul2806_v1/leaf/process.py"
PROCESS_SHA="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
STAGES=(
 ("registered3112",3112,"2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17","PASS_REGISTERED3112_COMPLETE_SOURCE_LINEAGE"),
 ("unified3128",3128,"957b0f7dea1b1acfc70182a81a8f11dcf57781705129a6861513253176afb342","PASS_COMPLETE_SOURCE_INVERSE"))
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    p=Path(path);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary whole source")
    raw=p.read_bytes();z=p.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable complete source")
    return raw
def dump(path,value):
    with Path(path).open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def module(path,name):
    raw=read(path);s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
    need(read(path)==raw,"whole imported supervisor unchanged");return m
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated original source gate")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    inputs={}
    def bind(path,want=None):
        path=Path(path).resolve(strict=True);need(path.is_relative_to(ROOT),"bounded checkout input")
        raw=read(path);actual=pin(raw)
        if isinstance(want,str):need(actual["sha256"]==want,"whole source hash "+str(path))
        elif want is not None:need(actual==want,"whole source identity "+str(path))
        need(inputs.setdefault(str(path),actual)==actual,"stable repeated binding");return raw
    lock=json.loads(bind(HERE/"source-lock.json"))
    need(lock["schema"]=="heptatorch.registered3128.complete-checkout-inputs.v1","complete registered source lock")
    for rel,want in lock["files"].items():
        need(not Path(rel).is_absolute() and ".." not in Path(rel).parts,"bounded relative source");bind(ROOT/rel,want)
    bind(Path(__file__));bind(ROOT/PROCESS,PROCESS_SHA)
    baseline_profile=json.loads(bind(ROOT/BASE/"profile.json"))
    need(baseline_profile["functions"]==3112 and baseline_profile["source_sha256"]==STAGES[0][2],"whole registered3112 original profile")
    output=a.output.resolve();output.mkdir(parents=True,exist_ok=False)
    supervisor=module(ROOT/PROCESS,"registered3128_original_process")
    inherited={};processes=[];reports={};stages={}
    for name,count,sha,status in STAGES:
        if name=="registered3112":script=ROOT/BASE/"compose.py";extra=[]
        else:script=ROOT/JOIN/"compose.py";extra=["--parent",output/"registered3112/aggregate.hepta"]
        log=output/"processes"/name;log.mkdir(parents=True,exist_ok=False)
        argv=[sys.executable,"-I","-S","-B",str(script),*map(str,extra),"--output",str(output/name)]
        dump(log/"request.json",dict(argv=argv,cwd=str(ROOT),timeout_seconds=900))
        receipt=supervisor.execute(argv,log,900,cwd=ROOT,mirror_stderr=True);dump(log/"terminal.json",receipt)
        need(receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0 and not receipt["forced_cleanup"] and not any(receipt.get(k) for k in ("timed_out","execution_error","cleanup_errors","running_descendants_after_cleanup","terminated_process_groups")),"whole original successful source stage "+name)
        for channel in ("stdout","stderr"):
            need(pin(read(log/("runner."+channel)))==dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]),"complete source-stage stream")
        raw=read(output/name/"aggregate.hepta");report_raw=read(output/name/"source-admission.json");report=json.loads(report_raw)
        need(report["status"]==status and report["functions"]==count and report["source"]==pin(raw) and pin(raw)["sha256"]==sha,"entire actual stage source "+name)
        need(report["complete_parent_inverse"] is True,"complete original inverse "+name)
        if name=="registered3112":
            for key,want in baseline_profile["admission_required_fields"].items():
                need(type(report.get(key)) is type(want) and report[key]==want,"every original registered admission "+key)
            for path,want in report["parent_inputs"].items():
                actual=Path(path).resolve(strict=True)
                need(actual.is_relative_to(output/name) and pin(read(actual))==want,"whole original reconstructed predecessor")
                need(inherited.setdefault(str(actual),want)==want,"stable original predecessor")
        for path,want in report["inputs"].items():
            actual=Path(path).resolve(strict=True)
            if actual.is_relative_to(ROOT):bind(actual,want)
            else:need(str(actual) in inherited and inherited[str(actual)]==want and pin(read(actual))==want,"exact previously reconstructed artifact")
        for path in (output/name/"aggregate.hepta",output/name/"source-admission.json"):inherited[str(path)]=pin(read(path))
        processes.append(dict(name=name,receipt=receipt));reports[name]=report;stages[name]=pin(raw)
    final=reports["unified3128"];source=read(output/"unified3128/aggregate.hepta");baseline=reports["registered3112"]
    for path,want in {**inputs,**inherited}.items():need(pin(read(path))==want,"every original input and reconstructed artifact unchanged")
    need(final["all3128_function_SSA_checked"] and final["complete_predecessor_inverse"] and len(final["readonly_admission_closures"])==22,"entire combined runtime admission")
    (output/"aggregate.hepta").write_bytes(source)
    result=dict(final)
    result.update(schema="heptatorch.registered3128.complete-source-lineage.v1",status="PASS_REGISTERED3128_COMPLETE_SOURCE_LINEAGE",source_sha256=pin(source)["sha256"],
        inputs=inputs,parent_inputs=inherited,all_original_source_stages_reexecuted=True,actual_source_processes=processes,ordered_stage_sources=stages,
        registered3112_admission=baseline,source_from_complete_checkout_only=True,snapshot_source_rejoined_exactly=baseline["snapshot_source_rejoined_exactly"],
        snapshot_subject=baseline["snapshot_subject"],snapshot_parts=baseline["snapshot_parts"],inherited_snapshots=baseline["inherited_snapshots"],
        native_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    dump(output/"source-admission.json",result)
    print(json.dumps({k:result[k] for k in ("status","source","functions","complete_parent_inverse","complete_predecessor_inverse","all_original_source_stages_reexecuted","source_from_complete_checkout_only")},sort_keys=True),flush=True)
if __name__=="__main__":main()

