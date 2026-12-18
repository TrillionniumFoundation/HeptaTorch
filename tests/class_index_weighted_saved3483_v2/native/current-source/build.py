#!/usr/bin/env python3
"""Build class-index weighted NLL/CE twice with every original native gate."""
import argparse,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE={"bytes":11372821,"sha256":"5d5d7f951cc5193d2f61d491ceaf4f222b0ab7955591badc6b71b9ef2f7d244d"}
PARENT_CONFIG={"bytes":1744,"sha256":"e9c04a9f3c3375245f975cda5b333cd6b0179627ab1624a3dd5cb778a4563a59"}
SUPERVISOR={"bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"}
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def read(path):
    p=Path(path);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary input "+str(p))
    raw=p.read_bytes();b=p.lstat()
    need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable input "+str(p))
    return raw
def save(path,value):
    with Path(path).open("x") as f:f.write(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n")
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);obj=importlib.util.module_from_spec(spec)
    sys.modules[name]=obj;spec.loader.exec_module(obj);return obj
def inventory(root):
    result={}
    for p in sorted(root.rglob("*")):
        a=p.lstat();need(not p.is_symlink(),"ordinary product")
        if stat.S_ISDIR(a.st_mode):continue
        raw=read(p)
        if p!=root/"build.json":result[p.relative_to(root).as_posix()]={"mode":stat.S_IMODE(a.st_mode),**pin(raw)}
    return result
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in ("source-work","parent","builder","compiler","linker","supervisor","output"):ap.add_argument("--"+n,type=Path,required=True)
    a=ap.parse_args()
    # Child phases execute inside their fresh output directory.
    for key in ("source_work","parent","builder","compiler","linker","supervisor","output"):
        setattr(a,key,getattr(a,key).resolve())
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated checked execution")
    os.umask(0o022);out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    inputs={};phases=[]
    result={"schema":"heptatorch.class-index-weighted.saved-geometry3483.paired-native.v2","status":"FAIL_RETAINED",
            "Torch_executed":False,"native_application_executed":False,"numerical_qualification_transferred":False,
            "full_pytorch_rewrite_complete":False}
    try:
        def admit(path,want=None):
            raw=read(path);actual=pin(raw)
            if want is not None:need(actual==want,"fixed bytes "+str(path))
            inputs[str(Path(path).resolve())]=actual
            return raw
        admit(__file__)
        fixed=json.loads(admit(HERE/"builder-lock.json"))
        for n in ("compiler","linker"):admit(getattr(a,n),fixed["tool_pins"][n])
        admit(a.supervisor,SUPERVISOR)
        source=admit(a.source_work/"aggregate.hepta",SOURCE)
        proof=json.loads(admit(a.source_work/"source-admission.json"))
        need(proof["source"]==SOURCE and proof["functions"]==3483 and proof["status"]=="PASS_COMPLETE_CLASS_INDEX_WEIGHTED_SOURCE_ONLY","source report")
        admit(HERE/"compose.py")
        C=module(HERE/"compose.py","weighted_source_recheck")
        for name,want in proof["source_inputs"].items():admit(HERE/name,want)
        C.source_inputs()
        parent=admit(a.parent,C.PARENT)
        parent_proof=json.loads(admit(HERE/"basis-v1/parent3471-source-admission.json",dict(bytes=123315,sha256="0720fdf70bdde93d8b8834a0240bc75415fa12de8dcedf596367bf26fe1c037a")))
        parent_config=json.loads(admit(HERE/"basis-parent3471-config.json",PARENT_CONFIG))
        for path,want in parent_proof["input_files"].items():admit(path,want)
        original_composer=Path(parent_config["repository"])/"tools/current_runtime/joint_training3471_v1/compose.py"
        need(str(original_composer) in parent_proof["input_files"],"complete original3471 composer is pinned")
        O=module(original_composer,"weighted_complete_original3471_source_recheck")
        for path in O.source_input_paths():admit(path,parent_proof["input_files"][str(path)])
        admit(parent_config["parent"],O.PARENT)
        parent_rebuilt,_,parent_reproof=O.compose(Path(parent_config["parent"]))
        need(parent_rebuilt.encode()==parent and parent_reproof==parent_proof,"whole original3471 producer and full proof replay")
        rebuilt,reproof,current=C.generate(parent)
        need(rebuilt==source and reproof==proof["proof"],"complete checked weighted source derivation")
        need(C.negative_controls(parent,rebuilt,current)==proof["negative_controls"],"all complete weighted source rejection controls replayed")
        builder=out/"builder"
        for relative,want in fixed["builder_pins"].items():
            raw=admit(a.builder/relative,want);target=builder/relative;target.parent.mkdir(parents=True,exist_ok=True)
            with target.open("xb") as f:f.write(raw)
            target.chmod(0o644);admit(target,want)
        P=module(a.supervisor,"amsgrad_original_process")
        def phase(name,script,args):
            logs=out/"processes"/name;logs.mkdir(parents=True,exist_ok=False)
            argv=[sys.executable,"-I","-S","-B",str(script),*map(str,args)]
            save(logs/"request.json",{"argv":argv,"cwd":str(out),"timeout_seconds":1200})
            t=P.execute(argv,logs,1200,cwd=out,mirror_stderr=True)
            save(logs/"terminal.json",t);phases.append({"phase":name,"terminal":t})
            for ch in ("stdout","stderr"):
                need(pin(read(logs/("runner."+ch)))=={"bytes":t[ch+"_bytes"],"sha256":t[ch+"_sha256"]},"full phase stream")
            need(t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0
                 and not any(t.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"original phase terminal "+name)
            print(json.dumps({"phase":name,"status":"PASS","seconds":t["elapsed_seconds"]}),flush=True)
        part=builder/"tools/current_runtime/integrated_is_set_to1317_v1";units=out/"partition"
        phase("partition",part/"partition_portable.py",["--runtime",a.source_work/"aggregate.hepta","--rng",part/"rng03.hepta","--owners",part/"owners.hepta","--name","class-index-weighted-saved-geometry","--prefix","classweightedsaved3483","--output",units])
        pr=json.loads(read(units/"partition.json"));count=pr["units_planned"]
        need(pr["status"]=="SOURCE_CHECKED_NATIVE_NOT_RUN" and pr["source_sha256"]==SOURCE["sha256"] and 0<count<=64,"source partition")
        part_products=inventory(units);pairs=[];builds={}
        for name in ("native-first","native-second"):
            dest=out/name
            phase(name,builder/"tools/current_runtime/linker_image16_v1/portable.py",["--manifest",units/"manifest.json","--source-root",units,"--compiler",a.compiler,"--linker",a.linker,"--output",dest])
            raw=read(dest/"build.json");n=json.loads(raw);native=pin(read(dest/"heptatorch"))
            need(n["status"]=="PASS_NATIVE_BUILD_ONLY" and n["functions"]==3483 and n["source_sha256"]==SOURCE["sha256"]
                 and n["native_sha256"]==native["sha256"] and not n["objects_reused"] and n["all_inputs_unchanged"],"fresh native build")
            need(n["units_planned"]==count and len(n["processes"])==count+1 and n["limits"]["image_bytes"]==16777216
                 and n["limits"]["objects"]==64 and n["limits"]["instructions"]==8192 and n["limits"]["functions"]==256,"original limits")
            need(n["compiler_sha256"]==fixed["tool_pins"]["compiler"]["sha256"] and n["linker_sha256"]==fixed["tool_pins"]["linker"]["sha256"],"original tools")
            need(n["linker_image16_derivation"]["complete_original_source_inverse"] and n["linker_image16_derivation"]["original_sha256"]=="1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e","whole linker inverse")
            products=inventory(dest);required={"heptatorch","runtime.hepta","manifest.json","link.request.bin","link.stderr","toolchain/stack-module-compiler","toolchain/stack-linker-session"}
            for u in n["units"]:required.update(u["name"]+s for s in (".hepta",".o",".stderr"))
            need(set(products)==required,"complete product population")
            save(out/(name+"-products.json"),products);pairs.append(products)
            builds[name]={"native":native,"report":pin(raw),"units":count,"products":len(products)}
        need(pairs[0]==pairs[1],"all paired bytes and modes identical")
        for name,products in zip(("native-first","native-second"),pairs):
            need(inventory(out/name)==products and pin(read(out/name/"build.json"))==builds[name]["report"],"complete output reread")
        need(inventory(units)==part_products and all(pin(read(p))==v for p,v in inputs.items()),"all inputs unchanged")
        result.update(status="PASS_COMPLETE_PAIRED_NATIVE_BUILD",source=SOURCE,native=builds["native-first"]["native"],
                      functions=3483,units=count,products_per_build=len(pairs[0]),complete_products_identical=True,
                      native_limits_unchanged=True,inputs_unchanged=True,inputs=inputs,builds=builds)
    except BaseException:result["error"]=traceback.format_exc()
    result["processes"]=phases;save(out/"report.json",result)
    print(json.dumps({k:result.get(k) for k in ("status","native","functions","units","error")}),flush=True)
    return int(result["status"]!="PASS_COMPLETE_PAIRED_NATIVE_BUILD")
if __name__=="__main__":raise SystemExit(main())
