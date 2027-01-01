#!/usr/bin/env python3
"""Apply the exact empty-zero-stride HIA successor to the complete CP150 full64 source tree."""
import argparse,ast,copy,hashlib,importlib.util,json,platform,resource,signal,time
from pathlib import Path
PACKAGE=Path(__file__).resolve().parent.parent
def need(x,m):
    if not x:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def checked(p,n,h):
    b=p.read_bytes();need(pin(b)==dict(bytes=n,sha256=h),"fixed input "+str(p));return b
def enc(o):return(json.dumps(o,sort_keys=True,indent=2)+"\n").encode()
def timeout(*_):raise TimeoutError("complete candidate application 120-second wall bound")
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--baseline-root",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--builder",type=Path,default=PACKAGE/"controls/ORIGINAL_BUILDER.py")
    p.add_argument("--before-function",type=Path,default=PACKAGE/"before/te_empty_contiguous.hepta")
    p.add_argument("--after-function",type=Path,default=PACKAGE/"after/te_empty_contiguous.hepta")
    a=p.parse_args()
    signal.signal(signal.SIGALRM,timeout);signal.alarm(120);resource.setrlimit(resource.RLIMIT_CPU,(90,90))
    started=time.monotonic();cpu=time.process_time()
    raw=checked(a.builder,18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c")
    ast.parse(raw);sp=importlib.util.spec_from_file_location("fixed_original_full64_builder",a.builder)
    B=importlib.util.module_from_spec(sp);sp.loader.exec_module(B)
    limits={"source_bytes":1048576,"object_bytes":1048576,"functions":256,"blocks":2560,"blocks_per_function":256,"instructions":8192,"parameters":16,"results":3,"objects":64,"link_bytes":33554432,"image_bytes":16777216,"stack_path_bytes":8384512,"stack_bytes":8388608,"stack_reserve_bytes":4096}
    need(B.LIMITS==limits,"all fourteen original limits")
    manifest=json.loads(checked(a.baseline_root/"manifest.json",12282,"0d1c76fae0a6a687d6d0cf17dfdacb48ac5feedb22273c749ff1f720ac0d26b6"))
    before=checked(a.before_function,1989,"8a4b156422e2e04adeae15cf20bf212a7294cb326c7657dd80a98f60c7e7c372")
    after=checked(a.after_function,1989,"c9830bff971f9e16354ec01abd9cb3141e6fd1aa026003903f72179b99f02d62")
    oldline=b"  av31:bool = compare.gt(av26,av27)\n";newline=b"  av31:bool = compare.ge(av26,av27)\n"
    need(before.count(oldline)==1 and before.replace(oldline,newline)==after and after.replace(newline,oldline)==before,"complete function exact inverse")
    def bind(path,expected=None):return B.read_file(path,expected)
    runtime,units,summary=B.check_sources(manifest,a.baseline_root,bind)
    need(pin(runtime)==dict(bytes=15674964,sha256="c24a42acfaa059d30073dfe17d9342a3bf34867f5bbfd8e7c2c43bbe798211c8"),"complete original runtime")
    need(len(units)==64 and runtime.count(before)==1,"exact population and target")
    candidate=runtime.replace(before,after)
    need(candidate.replace(after,before)==runtime and pin(candidate)==dict(bytes=15674964,sha256="ee60db8a9d188540dea6ab39c65a09a91ea0697a37271a01a4fa092a84de95e2"),"whole candidate runtime")
    a.output.mkdir(mode=0o700)
    def write(relative,b):
        target=B.relative(a.output,relative);target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb")as f:f.write(b)
    new_manifest=copy.deepcopy(manifest);new_manifest["name"]=manifest["name"]+"__empty_zero_strides_v1"
    new_manifest["runtime"]["sha256"]=pin(candidate)["sha256"]
    write(manifest["runtime"]["path"],candidate)
    changed=[]
    for entry,body,parsed in units:
        name=entry["name"]
        if name=="alpha_f64_partition_r39_v1":
            need(pin(body)==dict(bytes=465126,sha256="8f8f4dc7752c187b3bde087f6b8fbd7cc90c254f2756051ac7988c56596a5346") and body.count(before)==1,"complete physical preimage")
            new=body.replace(before,after)
            need(new.replace(after,before)==body and pin(new)==dict(bytes=465126,sha256="e673108a75a9f7d8859adf986f298661387ccb78d067013786d0c651fd88823c"),"complete physical inverse")
            next(x for x in new_manifest["units"]if x["name"]==name)["sha256"]=pin(new)["sha256"]
            changed.append(name)
        else:new=body
        write(entry["path"],new)
    need(changed==["alpha_f64_partition_r39_v1"],"one entire physical unit")
    need("expected_native_sha256"not in new_manifest and not any("expected_object_sha256"in x for x in new_manifest["units"]),"no inherited native qualification")
    write("manifest.json",enc(new_manifest))
    reread_runtime,reread_units,new_summary=B.check_sources(new_manifest,a.output,bind)
    need(reread_runtime==candidate and len(reread_units)==64,"whole output readback")
    for key in("functions","blocks","instructions","units_planned","complete_core_bodies_matched","global_exports","module_dependencies"):
        need(summary[key]==new_summary[key],"unchanged complete source "+key)
    for (_,old,op),(_,new,np)in zip(units,reread_units):
        for key in("imports","signatures","exports","calls","functions","blocks","instructions"):
            need(op[key]==np[key],"all64 ABI/call/count equality")
        diffs=[name for name in op["definitions"]if op["definitions"][name]!=np["definitions"][name]]
        need(diffs==(["te_empty_contiguous"]if old!=new else []),"whole definition changes")
    report={"schema":"current4483.empty-zero-strides.actual-apply-full64.v1","status":"PASS_COMPLETE_CANDIDATE_TREE_APPLIED_AND_ORIGINAL_BUILDER_RECHECKED",
      "runtime_before":pin(runtime),"runtime_after":pin(candidate),"manifest_after":pin(enc(new_manifest)),
      "before":summary,"after":new_summary,"limits":B.LIMITS,"units":64,"unchanged_units":63,"unchanged_functions":4482,
      "whole_runtime_and_unit_inverse":True,"all_output_files_fully_reread":True,"output_directory":str(a.output),
      "platform":platform.platform(),"native_compiler_or_linker_executed":False,"AS_or_cgroup_memory_enforced":False,
      "full_SOURCE_admission":False,"Core_gate_grant_issued":False,"production_default_or_registry_changed":False,
      "CPU_limit_seconds":90,"wall_limit_seconds":120,"elapsed_seconds":time.monotonic()-started,"CPU_seconds":time.process_time()-cpu,
      "maximum_rss_native_units":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    write("APPLICATION_REPORT.json",enc(report));signal.alarm(0)
    print(json.dumps({"status":report["status"],"report":str(a.output/"APPLICATION_REPORT.json"),"identity":pin(enc(report))}),flush=True)
if __name__=="__main__":main()
