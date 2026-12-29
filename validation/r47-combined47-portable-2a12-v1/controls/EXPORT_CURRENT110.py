#!/usr/bin/env python3
"""Export the exact current110 candidate through the unchanged portable source loader.
No compiler, linker, native runtime, model or network execution is permitted.
"""
import argparse,ast,hashlib,io,json,lzma,os,resource,signal,stat,sys,tarfile,time,types
from pathlib import Path
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def enc(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
    p=argparse.ArgumentParser();p.add_argument("--request",type=Path,required=True);a=p.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(120)
    started=time.monotonic();request_raw=a.request.read_bytes();q=json.loads(request_raw);watched={}
    def read(row):
        path=Path(row["path"]);need(path.is_absolute() and not any(p.is_symlink() for p in (path,*path.parents)),"absolute ordinary input")
        with path.open("rb") as f:
            before=os.fstat(f.fileno());need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"single regular input")
            raw=f.read();after=os.fstat(f.fileno())
        fields=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")
        need(all(getattr(before,k)==getattr(after,k)==getattr(path.stat(),k) for k in fields),"stable complete input")
        need(pin(raw)=={k:row[k] for k in ("bytes","sha256")},"whole input pin "+str(path))
        watched[str(path)]={"path":str(path),**pin(raw)}
        return raw
    need(read(q["controller"])==Path(__file__).read_bytes(),"executing frozen exporter")
    def audit(event,arguments):
        if event in ("subprocess.Popen","os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("source export cannot execute children or network")
        if event=="import" and (arguments[0] in ("torch","numpy") or str(arguments[0]).startswith(("torch.","numpy."))):raise RuntimeError("source export cannot import a numerical runtime")
    sys.addaudithook(audit)
    out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
    package=out/"runtime"/"combined47_native_r47";package.mkdir(parents=True)
    written={}
    def put(path,value):
        raw=value if isinstance(value,bytes) else enc(value)
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open("xb") as f:f.write(raw)
        need(path.read_bytes()==raw,"whole create-only output")
        result={"path":str(path),**pin(raw)}
        written[str(path.relative_to(out))]=result
        return result
    put(out/"REQUEST.json",request_raw)
    index_raw=read(q["source_index"]);ix=json.loads(index_raw)
    need(pin(index_raw)=={"bytes":41555,"sha256":"2a124c73802a32ce90922926358795ef58468190df19a9a2119375935408453b"},"exact current index")
    need(ix["unit_count"]==64 and ix["functions"]==4461 and ix["blocks"]==44269 and ix["instructions"]==211637,"complete current structure")
    entry_raw=read(q["entrypoint"]);restore_raw=read(q["toolchain_restore"])
    need(pin(entry_raw)=={"bytes":13138,"sha256":"d036426e0a55eb3425cf0152e6f1df1964e758eff6c1075cc5219dff50b6769c"},"unchanged portable entry")
    need(pin(restore_raw)=={"bytes":4657,"sha256":"97963051f3037a74b07342387244711d68a55254a9c7a819529a582b8cccf86f"},"unchanged exact toolchain restorer")
    loader=types.ModuleType("_unchanged_portable_r50_loader");loader.__file__=q["entrypoint"]["path"]
    exec(compile(entry_raw,loader.__file__,"exec"),loader.__dict__)
    payloads={};origins={}
    for group,target,count in (("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14)):
        need(len(ix[group])==count,"all original group members")
        for name,row in ix[group].items():
            relative=target+"/"+name
            loader.relative_name(relative)
            need(relative not in payloads,"unique whole member")
            payloads[relative]=read(row);origins[relative]=row
    need(len(payloads)==110 and sum(len(b) for b in payloads.values())==32920153,"complete exact110 byte population")
    need(pin(payloads["source82/tools/current_runtime/build.py"])=={"bytes":18797,"sha256":loader.BUILDER_SHA256},"unchanged original cold builder")
    need(ix["limits"]==loader.LIMITS and len(loader.LIMITS)==14,"all original14 limits")
    manifest=json.loads(payloads["source82/tools/current_runtime/source/manifest.json"])
    need(len(manifest["units"])==64,"all original64 units")
    cold_raw=read(q["cold_report"]);cold=json.loads(cold_raw)
    need(cold["status"]=="PASS_NATIVE_BUILD_ONLY" and cold["limits"]==loader.LIMITS and cold["objects_reused"] is False and cold["all_inputs_unchanged"] is True,"actual complete cold build")
    need(len(cold["units"])==64 and len(cold["processes"])==65 and cold["processes"][-1]["name"]=="link","original64+1 processes")
    need(all(x["exit_code"]==0 and x["stdout_EOF"] and x["stderr_EOF"] and x["stderr_bytes"]==0 for x in cold["processes"]),"every original cold child successful")
    need(cold["source_sha256"]==ix["source82"]["tools/current_runtime/source/runtime.hepta"]["sha256"],"actual cold/source binding")
    native=read(q["native"])
    need(pin(native)=={"bytes":cold["native_bytes"],"sha256":cold["native_sha256"]}=={"bytes":16769024,"sha256":"3b17c3b2b83a19f4f30a42ac2ccae03da5ad9d5b7ba26eeddbf074553592ee72"},"current exact image")
    del native
    structure=json.loads(read(q["structure_report"]));pair=json.loads(read(q["pair_report"]))
    need(structure["status"].startswith("PASS") and pair["status"]=="PASS_FULL196_PAIR_OWNER_WIRE_AND_EXACT_FOUR_CASE_DELTA" and pair["source_index"]==q["source_index"] and pair["native"]==q["native"] and pair["cold_report"]==q["cold_report"],"actual current196 pair evidence")
    need(all(pair["clients"][k]["observed"]==pair["clients"][k]["matched"]==196 and pair["clients"][k]["mismatched"]==0 for k in ("canonical","matching")),"whole196 per client")
    history={k:json.loads(read(row)) for k,row in q["historical_package"].items() if k.endswith(".json")}
    for name,row in q["historical_package"].items():
        if not name.endswith(".json"):read(row)
    need(history["SOURCE_INDEX.json"]["native"]["sha256"]=="9cc20272f62172dd6ab82998dc2fcb7b711bc39b78ae47726a1aecd70c5b60d3","distinct historical package")
    tarbuf=io.BytesIO()
    with tarfile.open(fileobj=tarbuf,mode="w",format=tarfile.PAX_FORMAT) as tar:
        for name,raw in sorted(payloads.items()):
            info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o644;info.uid=info.gid=0;info.uname=info.gname="";info.mtime=0
            tar.addfile(info,io.BytesIO(raw))
    tar_raw=tarbuf.getvalue();packed=lzma.compress(tar_raw,format=lzma.FORMAT_XZ,preset=6)
    decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);restored=decoder.decompress(packed,max_length=len(tar_raw)+1)
    need(decoder.eof and not decoder.unused_data and restored==tar_raw,"one exact complete tar stream")
    archive_pin=put(package/"SOURCE.tar.xz",packed)
    portable={"schema":loader.SCHEMA,"archive":{"path":"SOURCE.tar.xz",**pin(packed)},"files":{n:pin(v) for n,v in sorted(payloads.items())},"native":{k:q["native"][k] for k in ("bytes","sha256")}}
    portable_pin=put(package/"SOURCE_INDEX.json",portable);origin_pin=put(package/"ORIGIN_SOURCE_INDEX.json",index_raw)
    pi,pi_raw,pa_raw,reloaded=loader.load_package(package)
    need(pi==portable and pi_raw==(package/"SOURCE_INDEX.json").read_bytes() and pa_raw==packed and reloaded==payloads,"unchanged original loader whole110 byte identity")
    restore_output=out/"source-only-readback"
    rc=loader.main(["--package",str(package),"--output",str(restore_output),"--source-only"])
    need(rc==0,"actual original source-only entry succeeds")
    restore_report_raw=(restore_output/"REPORT.json").read_bytes();restore_report=json.loads(restore_report_raw)
    need(restore_report["status"]=="PASS_SOURCE_RESTORE" and restore_report["source_files"]==110 and restore_report["groups"]==loader.GROUP_COUNTS and restore_report["all110_source_files_rechecked"] is True,"whole actual original entry restoration")
    need(restore_report["processes"]==[] and restore_report["runtime_qualified"] is False and restore_report["original_cgroup_qualification"] is False,"source-only starts no build/native and grants no qualification")
    for name,raw in payloads.items():need((restore_output/"candidate"/name).read_bytes()==raw,"every actual restored member equal")
    readme=read(q["readme_template"]).decode()
    values={"@@SOURCE_BYTES@@":"32920153","@@ARCHIVE_BYTES@@":str(len(packed)),"@@ARCHIVE_SHA256@@":pin(packed)["sha256"],"@@INDEX_SHA256@@":portable_pin["sha256"]}
    for token,value in values.items():
        need(readme.count(token)==1,"one README identity placeholder");readme=readme.replace(token,value)
    put(package/"README.md",readme.encode())
    review={"schema":"heptatorch.portable-source-export.v1","status":"PASS_COMPLETE_PORTABLE_SOURCE_EXPORT","source_index":q["source_index"],"origin_index_copy":origin_pin,"portable_index":portable_pin,"archive":archive_pin,"uncompressed_tar":pin(tar_raw),"source_files":110,"source_bytes":32920153,"groups":loader.GROUP_COUNTS,"all110_source_bytes_unchanged":True,"original_loader_readback":True,"actual_source_only_entry_passed":True,"actual_source_only_entry_report":{"path":str(restore_output/"REPORT.json"),**pin(restore_report_raw)},"unchanged_entrypoint":q["entrypoint"],"unchanged_toolchain_restorer":q["toolchain_restore"],"original_cold_builder":pin(payloads["source82/tools/current_runtime/build.py"]),"current_build_record":q["cold_report"],"native":q["native"],"native_image_headroom_bytes":8192,"original_units":64,"original_cold_children":65,"original_limits":loader.LIMITS,"current_structure":q["structure_report"],"current_original196_pair":q["pair_report"],"historical_package_inputs":q["historical_package"],"historical_execution_qualification_transferred":False,"compiler_executed":False,"linker_executed":False,"native_executed":False,"Torch_executed":False,"complete_SOURCE_admission":None,"full3043_qualification":False,"source257_qualification":None,"full_pytorch_rewrite_complete":False}
    review_pin=put(package/"PACKAGE_REVIEW.json",review)
    files={p.name:pin(p.read_bytes()) for p in sorted(package.iterdir()) if p.is_file()}
    put(package/"MANIFEST.json",{"schema":"heptatorch.complete-files-manifest.v1","files":files})
    for path,row in list(watched.items()):read(row)
    origin_ledger=put(out/"COMPLETE110_MEMBER_BINDING.json",{"schema":"r47.combined47.portable-whole110-binding.v1","original_index":q["source_index"],"portable_index":portable_pin,"members":{n:{"original":origins[n],"portable":portable["files"][n]} for n in sorted(origins)},"all110_original_bytes_unchanged":True})
    report={"schema":"r47.combined47.portable-export-execution.v1","status":"PASS_CURRENT110_PORTABLE_EXPORT_AND_ORIGINAL_SOURCE_ONLY_ENTRY","controller":q["controller"],"request":{"path":str(a.request),**pin(request_raw)},"package":str(package),"package_review":review_pin,"complete110_binding":origin_ledger,"files":written,"elapsed_seconds":time.monotonic()-started,"input_pins":watched,"all_inputs_unchanged":True,"no_child_processes":True,"compiler_executed":False,"native_executed":False,"model_executed":False,"complete_SOURCE_admission":None,"full3043_qualification":False,"resource":{"cpu_limit_seconds":60,"wall_limit_seconds":120,"address_space_limit_bytes":1073741824}}
    rp=put(out/"REPORT.json",report)
    print(json.dumps({"status":report["status"],"report":rp,"package":str(package),"archive":archive_pin,"portable_index":portable_pin}),flush=True)
if __name__=="__main__":main()
