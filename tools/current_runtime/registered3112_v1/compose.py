#!/usr/bin/env python3
"""Reconstruct current3112 from the complete registered source lineage."""
import argparse, hashlib, importlib.util, json, stat, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE="tools/current_runtime/typed_training3042_v1"
HALF="tools/current_runtime/half_graph3070_v1"
TANH="tools/current_runtime/f64_tanh_current3070_v1"
UNIFIED="tools/current_runtime/unified3112_v1"
PROCESS="tools/current_runtime/combined_matmul2806_v1/leaf/process.py"
PROCESS_SHA="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
STAGES=(
 ("base3042",3042,"fc3cd722ee1bcb84b2650be93b47a557be0c5f747b4c46609dd8b9a749254f29","PASS_UNIFIED_TRAINING3042_SOURCE_ONLY"),
 ("half3070",3070,"f885d6362c2b5c04b160a857ce161b132f91d32d71b479e28daefeeb1dbd6007","PASS_CURRENT3070_COMPLETE_SOURCE_CHECKS_ONLY"),
 ("tanh3070",3070,"38e93342621dd71cdfda15a943949c749358c0fd2b814665b660833e60e7f4f5","PASS_COMPLETE_SOURCE_INVERSE"),
 ("unified3112",3112,"2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17","PASS_COMPLETE_SOURCE_INVERSE"))
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary complete source")
    raw=p.read_bytes();b=p.lstat();need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable whole source");return raw
def dump(path,value):
    with Path(path).open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def module(path,name):
    before=read(path);s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);need(read(path)==before,"whole imported source unchanged");return m
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"use original isolated -I -S -B interpreter")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    inputs={}
    def bind(path,want=None):
        path=Path(path).resolve(strict=True);need(path.is_relative_to(ROOT),"bounded checkout source");raw=read(path);actual=pin(raw)
        if isinstance(want,str):need(actual["sha256"]==want,"whole frozen source "+str(path))
        elif want is not None:need(actual==want,"whole frozen source identity "+str(path))
        key=str(path);need(inputs.setdefault(key,actual)==actual,"stable repeated input");return raw
    lock=json.loads(bind(HERE/"source-lock.json"))
    need(lock["schema"]=="heptatorch.registered3112.complete-checkout-inputs.v1","fixed source lock")
    for rel,expected in lock["files"].items():
        need(not Path(rel).is_absolute() and ".." not in Path(rel).parts,"bounded source path");bind(ROOT/rel,expected)
    bind(Path(__file__));bind(ROOT/PROCESS,PROCESS_SHA)
    base_profile=json.loads(bind(ROOT/BASE/"profile.json"))
    need(base_profile["functions"]==3042 and base_profile["source_sha256"]==STAGES[0][2],"exact prior registered base")
    output=a.output.resolve();output.mkdir(parents=True,exist_ok=False)
    supervisor=module(ROOT/PROCESS,"registered3112_original_supervisor")
    inherited={};processes=[];stage_reports={};all_stage_sources={}
    for name,count,sha,status in STAGES:
        if name=="base3042":script=ROOT/BASE/"compose.py";extra=[]
        elif name=="half3070":script=ROOT/HALF/"compose.py";extra=["--parent",output/"base3042/aggregate.hepta","--donors",ROOT/HALF/"basis","--checks",ROOT/HALF/"checks","--graft",ROOT/HALF/"graft.py"]
        elif name=="tanh3070":script=ROOT/TANH/"compose.py";extra=["--parent",output/"half3070/aggregate.hepta"]
        else:script=ROOT/UNIFIED/"compose.py";extra=["--parent",output/"tanh3070/aggregate.hepta"]
        log=output/"processes"/name;log.mkdir(parents=True,exist_ok=False)
        argv=[sys.executable,"-I","-S","-B",str(script),*map(str,extra),"--output",str(output/name)]
        dump(log/"request.json",dict(argv=argv,cwd=str(ROOT),timeout_seconds=900))
        receipt=supervisor.execute(argv,log,900,cwd=ROOT,mirror_stderr=True)
        dump(log/"terminal.json",receipt)
        need(receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0 and not receipt["forced_cleanup"] and not any(receipt.get(k) for k in ("timed_out","execution_error","cleanup_errors","running_descendants_after_cleanup","terminated_process_groups")),"complete actual original source stage "+name)
        for channel in ("stdout","stderr"):need(pin(read(log/("runner."+channel)))==dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]),"whole original stage stream")
        raw=read(output/name/"aggregate.hepta");report_raw=read(output/name/"source-admission.json");report=json.loads(report_raw)
        need(report["status"]==status and report["functions"]==count and report["source"]==pin(raw) and pin(raw)["sha256"]==sha,"complete original stage result "+name)
        need(report["complete_parent_inverse"] is True,"whole original inverse "+name)
        if name=="base3042":
            for key,want in base_profile["admission_required_fields"].items():
                need(type(report.get(key)) is type(want) and report[key]==want,"complete original base admission "+key)
        for path,expected in report.get("inputs",{}).items():
            actual_path=Path(path).resolve(strict=True)
            if actual_path.is_relative_to(ROOT):
                bind(actual_path,expected)
            else:
                need(str(actual_path) in inherited and inherited[str(actual_path)]==expected
                     and pin(read(actual_path))==expected,
                     "exact already-produced predecessor artifact in child inputs")
        inherited.update(report.get("parent_inputs",{}))
        for path in (output/name/"aggregate.hepta",output/name/"source-admission.json"):
            inherited[str(path)]=pin(read(path))
        processes.append(dict(name=name,receipt=receipt));stage_reports[name]=report;all_stage_sources[name]=pin(raw)
    final=stage_reports["unified3112"];source=read(output/"unified3112/aggregate.hepta")
    for path,expected in {**inputs,**inherited}.items():need(pin(read(path))==expected,"every original source and reconstructed stage unchanged")
    (output/"aggregate.hepta").write_bytes(source)
    result=dict(final)
    result.update(schema="heptatorch.registered3112.complete-source-lineage.v1",status="PASS_REGISTERED3112_COMPLETE_SOURCE_LINEAGE",
        source_sha256=pin(source)["sha256"],inputs=inputs,parent_inputs=inherited,
        all_original_source_stages_reexecuted=True,actual_source_processes=processes,
        ordered_stage_sources=all_stage_sources,source_from_complete_checkout_only=True,
        snapshot_source_rejoined_exactly=stage_reports["base3042"]["snapshot_source_rejoined_exactly"],
        snapshot_subject=stage_reports["base3042"]["snapshot_subject"],
        snapshot_parts=stage_reports["base3042"]["snapshot_parts"],
        inherited_snapshots=stage_reports["base3042"]["inherited_snapshots"],
        native_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    dump(output/"source-admission.json",result)
    print(json.dumps({k:result[k] for k in ("status","source","functions","complete_parent_inverse","all_original_source_stages_reexecuted","source_from_complete_checkout_only")},sort_keys=True),flush=True)
if __name__=="__main__":main()
