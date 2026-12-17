#!/usr/bin/env python3
"""Execute the original unified source controls and two ordinary CLI cold builds."""
import hashlib, importlib.util, inspect, json, pathlib, sys
ROOT=pathlib.Path("/tmp/heptatorch-combined2806-profile-r52-v1")
REPO=ROOT/"repository"
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def write(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+"\n")
source=REPO/"tools/current_runtime/combined_matmul2806_v1/leaf/process.py"
need(pin(source.read_bytes())=={"bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"},"original complete supervisor")
spec=importlib.util.spec_from_file_location("unified_profile_supervisor",source)
P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
report={"schema":"heptatorch.combined2806.unified-cli-qualification.v1","status":"RUNNING","processes":[],"numerical_execution_repeated":False,"old_temporary_raw_recovered":False}
write(ROOT/"report.json",report)
def run(name,script,args):
    folder=ROOT/"processes"/name;folder.mkdir(parents=True,exist_ok=False)
    argv=[sys.executable,"-I","-S","-B",str(script),*map(str,args)]
    request={"argv":argv,"cwd":str(REPO),"timeout_seconds":900}
    write(folder/"request.json",request)
    inspect.signature(P.execute).bind(argv,folder,900,cwd=REPO,mirror_stderr=True)
    receipt=P.execute(argv,folder,900,cwd=REPO,mirror_stderr=True)
    report["processes"].append({"name":name,"request":request,"receipt":receipt})
    write(ROOT/"report.json",report)
    need(receipt["argv"]==argv and receipt["exit_code"]==0 and receipt["started"] and receipt["stdout_EOF"] and receipt["stderr_EOF"] and not receipt["forced_cleanup"] and not receipt.get("timed_out") and not receipt.get("execution_error") and not receipt.get("cleanup_errors") and not receipt.get("running_descendants_after_cleanup") and not receipt.get("terminated_process_groups"),"whole actual process "+name)
    for channel in ("stdout","stderr"):
        need(pin((folder/("runner."+channel)).read_bytes())=={"bytes":receipt[channel+"_bytes"],"sha256":receipt[channel+"_sha256"]},"whole actual stream "+name)
    need(receipt["stderr_bytes"]==0,"clean actual stage stderr "+name)
    return receipt
try:
    run("register",REPO/"reports/unified_combined2806_v1/register-combined2806-profile.py",["--repo-root",REPO,"--output",ROOT/"registration"])
    run("source-controls",REPO/"tests/rankn_current/check_profiles.py",["--profile","combined2806","--output",ROOT/"source-controls"])
    controls=json.loads((ROOT/"source-controls/report.json").read_bytes())
    need(controls["status"]=="PASS_SOURCE_PROFILES_ONLY" and controls["profiles_checked"]==1 and controls["registered_profiles"]==25 and controls["default_profile"]=="integrated1409","original complete selected controls")
    toolchain=pathlib.Path("/workspace/scratch/26f138161a0c/HeptaTorch-r42-clone-view/native2774-paired-v3/native-first/toolchain")
    compiler=toolchain/"stack-module-compiler";linker=toolchain/"stack-linker-session"
    need(hashlib.sha256(compiler.read_bytes()).hexdigest()=="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f","original compiler")
    need(hashlib.sha256(linker.read_bytes()).hexdigest()=="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68","original Image16 linker")
    for name in ("cold-first","cold-second"):
        run(name,REPO/"tools/current_runtime/rankn_current/build.py",["--profile","combined2806","--compiler",compiler,"--linker",linker,"--output",ROOT/name])
    def inventory(base):
        result={}
        for p in sorted(base.rglob("*")):
            need(not p.is_symlink(),"ordinary native product")
            if p.is_file() and p.name!="build.json":
                result[p.relative_to(base).as_posix()]=pin(p.read_bytes())
        return result
    first=inventory(ROOT/"cold-first/native");second=inventory(ROOT/"cold-second/native")
    need(first==second and len(first)==169,"all169 complete cold products identical")
    builds=[]
    for name in ("cold-first","cold-second"):
        j=json.loads((ROOT/name/"native/build.json").read_bytes())
        need(j["status"]=="PASS_NATIVE_BUILD_ONLY" and j["source_sha256"]=="5b8fba1a1f17792e0964a1223b1e0a17868946026704b4a50baeceaa4048057e" and j["manifest_sha256"]=="832536c064f2022e3884dd1a9fe957269824df0bb7da680f1468ccbc33749c87" and j["native_sha256"]=="94dd3682562b496905272314393f7e11ade119b237a7007139c08e5a173d79ac" and j["functions"]==2806 and j["units_planned"]==54 and j["all_inputs_unchanged"] is True and j["objects_reused"] is False,"complete exact ordinary CLI build")
        builds.append({"name":name,"report":pin((ROOT/name/"native/build.json").read_bytes())})
    report.update(status="PASS_ORIGINAL_PROFILE_CONTROLS_AND_TWO_COMPLETE_UNIFIED_COLD_BUILDS",builds=builds,complete_products=first,complete_product_count=len(first),both54_units=True,source_sha256="5b8fba1a1f17792e0964a1223b1e0a17868946026704b4a50baeceaa4048057e",native_sha256="94dd3682562b496905272314393f7e11ade119b237a7007139c08e5a173d79ac",runtime_qualified=False)
    write(ROOT/"report.json",report)
    print(json.dumps({k:report[k] for k in ("status","complete_product_count","source_sha256","native_sha256","runtime_qualified")}),flush=True)
except BaseException as error:
    report.update(status="FAIL_UNIFIED_PROFILE_EXECUTION",error=repr(error))
    write(ROOT/"report.json",report)
    raise
