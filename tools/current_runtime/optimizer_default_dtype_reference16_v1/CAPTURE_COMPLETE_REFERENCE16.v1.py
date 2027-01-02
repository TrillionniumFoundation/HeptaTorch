#!/usr/bin/env python3
"""Archive completed reference observations and their complete fixed inputs; no models."""
import argparse, hashlib, json, os, pathlib, resource, signal, stat, struct, sys, time, zipfile, zlib
def need(v,m):
    if not v: raise AssertionError(m)
def pin(b):
    return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),
            "git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def physical(st):
    return [str(x) for x in (st.st_dev,st.st_ino,st.st_mode,st.st_size,st.st_mtime_ns,st.st_ctime_ns)]
def read_stable(p):
    with p.open("rb") as f:
        a=os.fstat(f.fileno()); need(stat.S_ISREG(a.st_mode),"regular input")
        b=f.read(); c=os.fstat(f.fileno())
    need(physical(a)==physical(c)==physical(p.stat()),"physical stable "+str(p))
    return b,physical(a)
def exact(a,b):
    if type(a) is not type(b): return False
    if isinstance(a,dict): return a.keys()==b.keys() and all(exact(a[k],b[k]) for k in a)
    if isinstance(a,list): return len(a)==len(b) and all(exact(x,y) for x,y in zip(a,b))
    return a==b
def write_new(p,b):
    with p.open("xb") as f: f.write(b)
    need(p.read_bytes()==b,"new artifact readback")
def main():
    cpu=time.process_time(); wall=time.monotonic()
    resource.setrlimit(resource.RLIMIT_CPU,(30,31)); resource.setrlimit(resource.RLIMIT_AS,(256*1024**2,256*1024**2))
    signal.alarm(45)
    if os.getpriority(os.PRIO_PROCESS,0)<19: os.nice(19-os.getpriority(os.PRIO_PROCESS,0))
    a=argparse.ArgumentParser(); a.add_argument("--actual",required=True); a.add_argument("--output",required=True); q=a.parse_args()
    src=pathlib.Path(q.actual).resolve(); out=pathlib.Path(q.output).resolve()
    need(src.is_dir() and not out.exists(),"source exists / new custody directory")
    out.mkdir(parents=True)
    rr,_=read_stable(src/"REPORT.json"); tr,_=read_stable(src/"process"/"TERMINAL.json")
    r=json.loads(rr); t=json.loads(tr)
    need(r["status"]=="PASS_COMPLETE_FIXED_TORCH_DEFAULT_DTYPE16_144","worker original PASS")
    need(r["completed_cases"]==r["passed_cases"]==16 and r["completed_stages"]==144,"complete population")
    need(r["ordinary_public_API_only"] and not r["native_HIA_executed"] and not r["source_VM_executed"],"reference identity")
    need(t["status"]=="PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL" and t["exit_code"]==0,"original terminal")
    need(t["actual_child_CPU_seconds"]<=90 and t["elapsed_seconds"]<=150,"original resources")
    need(t["stdout_EOF"] and t["stderr_EOF"] and t["cleanup_complete"] and t["all_owned_process_identities_gone"],"EOF and cleanup")
    need(not t["supervisor_errors"] and not t["timed_out"] and t["retry_count"]==0,"original complete terminal")
    need(t["worker_report"]==pin(rr),"terminal whole report join")
    need(r["limits"]=={"AS_bytes":2147483648,"CPU_seconds":90,"aggregate_cgroup_enforced":False,"alarm_seconds":120,"nice":19,"outer_seconds":150},"original limits")
    need(r["input_bindings_before"]==r["input_bindings_after"],"original full fixed-input observations equal")
    need(r["site_before"]==r["site_after"] and r["site_before"]["files"]==15400 and r["site_before"]["bytes"]==794430212 and r["site_before"]["whole_population"],"both complete original site audits")
    need((src/"result"/"REPORT.json").read_bytes()==rr,"two original report files equal")
    staged=0
    for ci,c in enumerate(r["cases"]):
        need(c["case"]==ci and c["status"]=="PASS_COMPLETE_REFERENCE_CASE" and c["default_dtype_restored"],"case index / status / restore")
        cr,_=read_stable(src/"result"/("case-%02d.RESULT.json"%ci))
        need(exact(json.loads(cr),c),"complete case original equals report")
        need(len(c["stages"])==len(c["stage_custody"])==9,"all nine stages")
        for si,(s,entry) in enumerate(zip(c["stages"],c["stage_custody"])):
            p=src/"result"/entry["path"]; b,_=read_stable(p)
            need(entry["case"]==ci and entry["stage"]==si and pin(b)==entry["content"],"whole original stage pin")
            need(exact(json.loads(b),s),"complete original stage equals report")
            staged+=1
    need(staged==144,"all original stages")
    entries=[]
    for p in sorted(src.rglob("*")):
        if p.is_file():
            need(not p.is_symlink(),"no symlink")
            entries.append(("original/"+p.relative_to(src).as_posix(),p,None))
    need(len(entries)==166,"all 166 actual original files")
    seen=set()
    for binding in r["input_bindings_before"]:
        p=pathlib.Path(binding["path"])
        if str(p) in seen: continue
        seen.add(str(p))
        entries.append(("inputs/%03d/%s"%(len(seen)-1,p.name),p,binding["content"]))
    need(len(seen)==29 and len(entries)==195,"all 29 unique bound input bodies")
    rows=[]; zp=out/"COMPLETE_REFERENCE16.zip"
    with zipfile.ZipFile(zp,"x",zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=True) as z:
        for name,p,expected in entries:
            b,phys=read_stable(p); pp=pin(b)
            if expected is not None: need(pp==expected,"original bound input exact "+name)
            zi=zipfile.ZipInfo(name,(1980,1,1,0,0,0)); zi.compress_type=zipfile.ZIP_DEFLATED
            zi.external_attr=(int(phys[2])&0xffff)<<16; zi.create_system=3
            z.writestr(zi,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
            rows.append({"member":name,"original_path":str(p),"content":pp,"physical_decimal_strings":phys})
    zb,_=read_stable(zp)
    with zipfile.ZipFile(zp,"r") as z:
        infos=z.infolist(); need([x.filename for x in infos]==[x["member"] for x in rows],"full ZIP population and order")
        for inf,row in zip(infos,rows):
            need(inf.compress_type==zipfile.ZIP_DEFLATED and not (inf.flag_bits&1),"raw deflate and no encryption")
            off=inf.header_offset
            sig,version,flags,method,mt,md,crc,cs,us,nl,xl=struct.unpack_from("<IHHHHHIIIHH",zb,off)
            need(sig==0x04034b50 and method==8 and not (flags&1),"local header")
            name=zb[off+30:off+30+nl].decode("utf-8")
            need(name==inf.filename,"complete local/central name")
            payload=zb[off+30+nl+xl:off+30+nl+xl+inf.compress_size]
            d=zlib.decompressobj(-15); body=d.decompress(payload)+d.flush()
            need(d.eof and not d.unused_data and not d.unconsumed_tail,"raw deflate EOF")
            need(zlib.crc32(body)&0xffffffff==inf.CRC,"whole member CRC")
            need(pin(body)==row["content"],"whole member SHA/Git")
            need(z.read(inf)==body,"independent ZipFile complete reader")
            current,phys=read_stable(pathlib.Path(row["original_path"]))
            need(current==body and phys==row["physical_decimal_strings"],"original input after equals decoded member")
    index={"schema":"heptatorch.optimizer-default-dtype.reference16.complete-original-custody.v1",
           "archive":pin(zb),"members":rows,"member_count":len(rows),"expanded_bytes":sum(x["content"]["bytes"] for x in rows),
           "actual_originals":166,"bound_unique_inputs":29,"all_144_complete_stage_objects_equal_original_report":True,
           "original_report":pin(rr),"original_terminal":pin(tr),"original_session":38962,
           "source_or_native_execution":False,"Torch_reexecuted":False}
    ib=(json.dumps(index,sort_keys=True,indent=2)+"\n").encode(); write_new(out/"INDEX.json",ib)
    b64=__import__("base64"); parts=[]
    for k,off in enumerate(range(0,len(zb),150000)):
        chunk=zb[off:off+150000]; raw=b64.b64encode(chunk)+b"\n"; name="part-%03d.b64"%k
        write_new(out/name,raw); parts.append({"file":name,"offset":off,"decoded":pin(chunk),"carrier":pin(raw)})
    manifest={"schema":"heptatorch.optimizer-default-dtype.reference16.base64-carrier.v1",
              "archive":pin(zb),"index":pin(ib),"parts":parts}
    mb=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode(); write_new(out/"CARRIER.json",mb)
    rebuilt=b"".join(b64.b64decode((out/x["file"]).read_bytes(),validate=False) for x in parts)
    need(rebuilt==zb,"all independent carrier parts reconstruct complete archive")
    report={"schema":"heptatorch.optimizer-default-dtype.reference16.custody-result.v1","status":"PASS_COMPLETE_195_ORIGINALS_AND_ALL_144_STAGES",
            "source":str(src),"output":str(out),"archive":pin(zb),"index":pin(ib),"carrier":pin(mb),
            "actual_originals":166,"bound_unique_inputs":29,"members":195,"expanded_bytes":index["expanded_bytes"],"parts":len(parts),
            "original_reference_session":38962,"original_report":pin(rr),"original_terminal":pin(tr),
            "whole_ZIP_CRC_SHA_Git_EOF_and_original_after_readback":True,
            "all_144_stage_objects_type_sensitive_equal_to_original_report":True,
            "new_HIA_Torch_or_native_execution":False,"originals_modified":False,
            "capsule_resources":{"CPU":30,"wall":45,"AS":256*1024**2,"nice":19},
            "CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-wall}
    need(report["CPU_seconds"]<=30 and report["wall_seconds"]<=45,"custody own limits")
    rb=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode(); write_new(out/"REPORT.json",rb)
    print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
