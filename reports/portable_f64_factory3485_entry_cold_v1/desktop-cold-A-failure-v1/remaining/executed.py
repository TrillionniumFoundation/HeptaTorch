#!/usr/bin/env python3
"""Bounded compiler diagnostics on untouched unvisited cold units; no cold qualification."""
import hashlib, importlib.util, json, os, resource, shutil, stat, struct, subprocess, sys, time, traceback, zipfile
from pathlib import Path
HERE=Path("/tmp/heptatorch-final3485-entry-coldA-remaining-diagnostic-c10d-v1")
COLD=Path("/tmp/heptatorch-final3485-entry-python31216-cold-A-c10d-v1")
PARENT=Path("/tmp/heptatorch-final3485-entry-python31216-parent-source-c10d-v1/source")
WRAPPER=PARENT/"dense-support/tools/current_runtime/linker_image16_v1/portable.py"
INSPECTOR=PARENT/"dense-support/tools/stack_budget/inspect_stack.py"
COMPILER=COLD/"native/toolchain/stack-module-compiler"
EXPECTED={"source":"bf03720529a4afca0dc18f7294f4b60e8335ec8c4c4ba3c87697a0dab3f262e8","manifest":"135a62b21fe174d8d6d098eca94bda6c383c5d98ffe1f2295a94b8b973c1187a","receipt":"c85fb491a58224e28f8ffbd13ec98cc2a43279457c93f0b0b3cddb799cc93d93","wrapper":"26aa32b28074b19b30a89ab8e529869e9373bb97e70d55c4d1800dc27c44bd0c","compiler":"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f","inspector":"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"}
FIELDS=("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")
snapshots={}
def need(value,label):
    if not value:raise AssertionError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def identity(p):return {k:getattr(p.lstat(),k) for k in FIELDS}
def read(p,want=None):
    p=Path(p);a=identity(p)
    need(stat.S_ISREG(a["st_mode"]) and a["st_nlink"]==1 and p.resolve(strict=True)==p,"regular canonical independent source")
    raw=p.read_bytes();need(identity(p)==a,"whole read stable")
    if want is not None:need(sha(raw)==want,("whole fixed input",str(p)))
    old=snapshots.get(str(p));record={"path":str(p),"bytes":len(raw),"sha256":sha(raw),"physical":a}
    need(old is None or old==record,"same actual input before and after")
    snapshots[str(p)]=record
    return raw
def save(p,raw):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    if not isinstance(raw,bytes):raw=(json.dumps(raw,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with p.open("xb") as f:f.write(raw)
    return {"path":str(p.relative_to(HERE)),"bytes":len(raw),"sha256":sha(raw)}
def load(p,want,name):
    raw=read(p,want);spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def archive_selected(originals):
    path=HERE/"original-failure-inputs.zip"
    with zipfile.ZipFile(path,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name,raw in originals.items():
            info=zipfile.ZipInfo(name);info.create_system=3;info.external_attr=(stat.S_IFREG|0o644)<<16
            z.writestr(info,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
    with zipfile.ZipFile(path) as z:
        need(z.namelist()==list(originals),"all failure archive members in exact order")
        for name,raw in originals.items():need(z.read(name)==raw,"complete failure member CRC and bytes")
        need(z.testzip() is None,"failure ZIP all CRC")
    return {"path":str(path),"bytes":path.stat().st_size,"sha256":sha(path.read_bytes()),"members":len(originals)}
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"exact isolated assertions")
    need(sys.version_info[:3]==(3,12,16),"fixed source Python")
    need(not HERE.exists(),"fresh diagnostic output")
    oldmask=os.umask(0o022);HERE.mkdir()
    save(HERE/"executed.py",Path(__file__).read_bytes())
    report={"schema":"heptatorch.entry3485.remaining-compiler-diagnostic.v1","status":"RUNNING","cold_qualification":False,"native_application_executed":False,"linker_executed":False,"original_failed_job":"1a289de3227-774e-5c53","processes":[]}
    started=time.monotonic()
    try:
        need(shutil.disk_usage(HERE).free>=21*(1<<30),"original 21 GiB initial floor")
        soft,hard=resource.getrlimit(resource.RLIMIT_STACK)
        need(soft==-1 or soft>=8*(1<<20),"original stack budget available")
        resource.setrlimit(resource.RLIMIT_STACK,(8*(1<<20),hard))
        manifest_raw=read(COLD/"partition/manifest.json",EXPECTED["manifest"]);manifest=json.loads(manifest_raw)
        receipt_raw=read(COLD/"native/build.json",EXPECTED["receipt"]);receipt=json.loads(receipt_raw)
        need(receipt["status"]=="FAIL" and len(receipt["processes"])==24 and len(receipt["units"])==23,"original complete failed prefix")
        failed=receipt["processes"][-1]
        need(failed["name"]=="hiafactory3485entry_22" and failed["exit_code"]==2 and failed["stdout_EOF"] is True and failed["stderr_EOF"] is True and failed["stdout_bytes"]==failed["stderr_bytes"]==0,"actual original failure unchanged")
        module=load(WRAPPER,EXPECTED["wrapper"],"fixed_original_image16_wrapper")
        implementation,derived,proof=module.module()
        need(implementation.LIMITS==receipt["limits"],"all original actual limits unchanged")
        inspector=load(INSPECTOR,EXPECTED["inspector"],"fixed_original_inspector")
        read(COMPILER,EXPECTED["compiler"])
        runtime,units,summary=implementation.check_sources(manifest,COLD/"partition",read)
        need(sha(runtime)==EXPECTED["source"] and summary["functions"]==3485 and len(units)==30,"all original current source and thirty units")
        originals={"native-build.json":receipt_raw,"partition-manifest.json":manifest_raw,"image16-portable.py":read(WRAPPER),"native-input32-portable.py":read(module.ORIGINAL,module.ORIGINAL_SHA),"inspector.py":read(INSPECTOR),"failed-unit.hepta":read(COLD/"native/hiafactory3485entry_22.hepta",failed["input_sha256"]),"failed-unit.stdout":read(COLD/"native/hiafactory3485entry_22.o"),"failed-unit.stderr":read(COLD/"native/hiafactory3485entry_22.stderr")}
        need(originals["failed-unit.hepta"]==units[23][1] and not originals["failed-unit.stdout"] and not originals["failed-unit.stderr"],"original complete failed wire")
        report["original_failure_archive"]=archive_selected(originals)
        report["full_original_source_summary"]=summary;report["all_original_limits"]=implementation.LIMITS
        selected=units[24:];need([x[0]["name"] for x in selected]==["hiafactory3485entry_"+str(i) for i in range(23,28)]+["owners"],"exact six originally unvisited units")
        print(json.dumps({"stage":"fixed-inputs-and-failed-prefix","failure_archive":report["original_failure_archive"],"unvisited":[x[0]["name"] for x in selected]},sort_keys=True),flush=True)
        for entry,payload,parsed in selected:
            need(shutil.disk_usage(HERE).free>=20*(1<<30),"original 20 GiB stage floor")
            label=entry["name"];work=HERE/label;work.mkdir()
            save(work/"input.hepta",payload)
            request={"argv":[str(COMPILER)],"cwd":str(work),"env":{"PATH":""},"timeout_seconds":120,"input":{"bytes":len(payload),"sha256":sha(payload)}}
            save(work/"request.json",request);tick=time.monotonic()
            row={"name":label,"request":request,"stdout_EOF":False,"stderr_EOF":False,"started":False}
            try:
                p=subprocess.run([str(COMPILER)],input=payload,capture_output=True,cwd=work,env={"PATH":""},timeout=120)
                row.update(started=True,exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,timed_out=False)
                stdout,stderr=p.stdout,p.stderr
            except subprocess.TimeoutExpired as error:
                row.update(started=True,exit_code=None,timed_out=True)
                stdout,stderr=error.stdout or b"",error.stderr or b""
            row["elapsed_seconds"]=time.monotonic()-tick
            row["stdout"]=save(work/"stdout.bin",stdout);row["stderr"]=save(work/"stderr.bin",stderr)
            row["compiler_accepted"]=row.get("exit_code")==0 and not stderr and row["stdout_EOF"] and row["stderr_EOF"]
            if row["compiler_accepted"]:
                need(len(stdout)<=implementation.LIMITS["object_bytes"] and len(stdout)>=64 and stdout[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",stdout,16)[0]==1 and struct.unpack_from("<H",stdout,18)[0]==62,"all original object envelope/size gates")
                view=inspector.inspect(payload,stdout)
                save(work/"object-inspection.json",view)
                row["complete_original_object_inspection_passed"]=True
            save(work/"terminal.json",row);report["processes"].append(row)
            print(json.dumps({"stage":"remaining-compiler","name":label,"exit_code":row.get("exit_code"),"stdout_bytes":len(stdout),"stderr_bytes":len(stderr)},sort_keys=True),flush=True)
        for p,row in list(snapshots.items()):read(Path(p),row["sha256"])
        report["all_original_inputs_unchanged"]=True
        report["status"]="COMPLETE_FINITE_REMAINING_COMPILER_DIAGNOSTIC_NO_COLD_QUALIFICATION"
        report["elapsed_seconds"]=time.monotonic()-started;report["inputs"]=list(snapshots.values())
        save(HERE/"report.json",report)
        print(json.dumps({"status":report["status"],"accepted":sum(r["compiler_accepted"] for r in report["processes"]),"processes":len(report["processes"])},sort_keys=True),flush=True)
    except BaseException:
        report["status"]="FAIL_FINITE_COMPILER_DIAGNOSTIC";report["traceback"]=traceback.format_exc();report["inputs"]=list(snapshots.values())
        if not (HERE/"failure.json").exists():save(HERE/"failure.json",report)
        raise
    finally:os.umask(oldmask)
if __name__=="__main__":main()
