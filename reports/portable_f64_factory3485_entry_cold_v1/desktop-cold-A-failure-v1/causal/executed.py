#!/usr/bin/env python3
"""Finite exact-call compiler controls; never a production repair or runtime qualification."""
import hashlib, importlib.util, json, os, resource, shutil, struct, subprocess, sys, time, traceback, zipfile
from pathlib import Path
ROOT=Path("/tmp/heptatorch-final3485-entry-unit22-borrow-causal-c10d-v1")
COLD=Path("/tmp/heptatorch-final3485-entry-python31216-cold-A-c10d-v1")
PARENT=Path("/tmp/heptatorch-final3485-entry-python31216-parent-source-c10d-v1/source")
UNIT=COLD/"native/hiafactory3485entry_22.hepta"
TOOL=COLD/"native/toolchain/stack-module-compiler"
WRAPPER=PARENT/"dense-support/tools/current_runtime/linker_image16_v1/portable.py"
INSPECTOR=PARENT/"dense-support/tools/stack_budget/inspect_stack.py"
OLD=b'  factory_result:u64 = call(fr,fo,fs,fs,frec,fat,ffloor) {"function":"f64factory60029_typed_command"}\n'
POSIT=b'  factory_result:u64 = const() {"value":0}\n'
NEGAT=b'  factory_result:u64 = call(fr,fo,fs,fo,frec,fat,ffloor) {"function":"f64factory60029_typed_command"}\n'
WATCH={}
def need(ok,msg):
    if not ok:raise AssertionError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def meta(p):
    s=p.lstat()
    return {n:getattr(s,n) for n in ("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")}
def read(p,want=None):
    a=meta(p);need(p.is_file() and not p.is_symlink() and a["st_nlink"]==1 and p.resolve(strict=True)==p,"regular original input")
    b=p.read_bytes();need(meta(p)==a,"stable complete read")
    if want:need(sha(b)==want,"whole fixed original input")
    row={"path":str(p),"bytes":len(b),"sha256":sha(b),"physical":a}
    need(str(p) not in WATCH or WATCH[str(p)]==row,"original input immutable")
    WATCH[str(p)]=row
    return b
def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    if not isinstance(data,bytes):data=(json.dumps(data,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
    with path.open("xb") as f:f.write(data)
    return {"path":str(path.relative_to(ROOT)),"bytes":len(data),"sha256":sha(data)}
def load(path,want,name):
    raw=read(path,want);spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
    need(sys.version_info[:3]==(3,12,16) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"exact isolated Python")
    need(not ROOT.exists(),"fresh finite diagnostic root");inherited=os.umask(0o022);ROOT.mkdir()
    save(ROOT/"executed.py",Path(__file__).read_bytes());report={"schema":"heptatorch.entry3485.unit22.borrow-causal.v1","status":"RUNNING","compiler_processes":[],"source_repair":False,"native_application_executed":False,"linker_executed":False,"cold_qualification":False}
    try:
        need(shutil.disk_usage(ROOT).free>=21*(1<<30),"original initial free floor")
        soft,hard=resource.getrlimit(resource.RLIMIT_STACK);need(soft==-1 or soft>=8*(1<<20),"original 8 MiB stack")
        resource.setrlimit(resource.RLIMIT_STACK,(8*(1<<20),hard))
        original=read(UNIT,"84a0c9209f424e0900008059e7c5a88a4bc1dedbc4ca4d35498d07333996baa9")
        read(TOOL,"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f")
        wrapper=load(WRAPPER,"26aa32b28074b19b30a89ab8e529869e9373bb97e70d55c4d1800dc27c44bd0c","whole_original_wrapper")
        portable,_,derivation=wrapper.module()
        read(wrapper.ORIGINAL,wrapper.ORIGINAL_SHA);read(wrapper.LOCK)
        inspect=load(INSPECTOR,"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92","whole_original_inspector")
        need(original.count(OLD)==1,"exact one actual duplicate-mutbuf call")
        at=original.index(OLD)
        variants=[("original",original,None),("only_call_const_zero",original[:at]+POSIT+original[at+len(OLD):],POSIT),("duplicate_other_mutbuf",original[:at]+NEGAT+original[at+len(OLD):],NEGAT)]
        for label,payload,new in variants:
            need(shutil.disk_usage(ROOT).free>=20*(1<<30),"original per-stage disk floor")
            if new:need(payload[:at]+OLD+payload[at+len(new):]==original,"whole original unit inverse")
            parsed=portable.parse_source(payload,unit=True)
            need(len(parsed["signatures"])==256 and parsed["functions"]==133,"entire original unit population")
            case=ROOT/label;case.mkdir();save(case/"input.hepta",payload)
            proof={"original":{"bytes":len(original),"sha256":sha(original)},"derived":{"bytes":len(payload),"sha256":sha(payload)},"offset":at if new else None,"before":OLD.decode() if new else None,"after":new.decode() if new else None,"whole_inverse":True,"only_one_original_instruction_changed":bool(new),"current_production_source_modified":False}
            save(case/"derivation.json",proof)
            request={"argv":[str(TOOL)],"env":{"PATH":""},"cwd":str(case),"timeout_seconds":120,"input":proof["derived"]}
            save(case/"request.json",request);tick=time.monotonic()
            row={"case":label,"request":request,"stdout_EOF":False,"stderr_EOF":False}
            try:
                p=subprocess.run([str(TOOL)],input=payload,cwd=case,env={"PATH":""},capture_output=True,timeout=120)
                row.update(exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,timed_out=False);stdout,stderr=p.stdout,p.stderr
            except subprocess.TimeoutExpired as e:
                row.update(exit_code=None,timed_out=True);stdout,stderr=e.stdout or b"",e.stderr or b""
            row["elapsed_seconds"]=time.monotonic()-tick
            row["stdout"]=save(case/"stdout.bin",stdout);row["stderr"]=save(case/"stderr.bin",stderr)
            accepted=row.get("exit_code")==0 and not stderr and row["stdout_EOF"] and row["stderr_EOF"]
            row["accepted"]=accepted
            if accepted:
                need(len(stdout)>=64 and len(stdout)<=portable.LIMITS["object_bytes"] and stdout[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",stdout,16)[0]==1 and struct.unpack_from("<H",stdout,18)[0]==62,"complete original object envelope")
                save(case/"object-inspection.json",inspect.inspect(payload,stdout));row["original_stack_inspector_passed"]=True
            save(case/"terminal.json",row);report["compiler_processes"].append(row)
            print(json.dumps({"case":label,"exit_code":row.get("exit_code"),"stdout_bytes":len(stdout),"stderr_bytes":len(stderr)},sort_keys=True),flush=True)
        for p,r in list(WATCH.items()):read(Path(p),r["sha256"])
        report["original_inputs_unchanged"]=True;report["input_census"]=list(WATCH.values());report["all_original_limits"]=portable.LIMITS
        rows=report["compiler_processes"]
        report["observed_exact_causal_pattern"]=(rows[0]["exit_code"]==2 and not rows[0]["accepted"] and rows[1]["accepted"] and rows[2]["exit_code"]==2 and not rows[2]["accepted"])
        report["status"]="COMPLETE_FINITE_COMPILER_CAUSAL_OBSERVATION_NOT_PRODUCTION_QUALIFICATION"
        save(ROOT/"report.json",report)
        originals=sorted(p for p in ROOT.rglob("*") if p.is_file())
        manifest=[{"path":str(p.relative_to(ROOT)),"bytes":p.stat().st_size,"sha256":sha(p.read_bytes()),"mode":p.stat().st_mode&0o777} for p in originals]
        archive=ROOT/"complete-originals.zip"
        with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for row in manifest:
                info=zipfile.ZipInfo(row["path"]);info.create_system=3;info.external_attr=(0o100000|row["mode"])<<16
                z.writestr(info,(ROOT/row["path"]).read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
        with zipfile.ZipFile(archive) as z:
            need(z.namelist()==[r["path"] for r in manifest] and z.testzip() is None,"entire finite archive CRC")
            for r in manifest:
                b=z.read(r["path"]);need(len(b)==r["bytes"] and sha(b)==r["sha256"],"every full original member")
        save(ROOT/"archive.json",{"archive":{"path":str(archive),"bytes":archive.stat().st_size,"sha256":sha(archive.read_bytes())},"files":manifest})
        print(json.dumps({"status":report["status"],"observed_exact_causal_pattern":report["observed_exact_causal_pattern"],"archive_bytes":archive.stat().st_size,"archive_sha256":sha(archive.read_bytes())},sort_keys=True),flush=True)
    except BaseException:
        report.update(status="FAIL_FINITE_COMPILER_CAUSAL_DIAGNOSTIC",traceback=traceback.format_exc())
        save(ROOT/"failure.json",report);raise
    finally:os.umask(inherited)
if __name__=="__main__":main()
