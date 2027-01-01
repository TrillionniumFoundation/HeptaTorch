#!/usr/bin/env python3
"""Restore exact frozen RMSprop release-fix source bytes; execute no source/model/native."""
import argparse
import base64
import hashlib
import io
import json
import os
from pathlib import Path,PurePosixPath
import re
import resource
import signal
import stat
import struct
import sys
import time
import zipfile
import zlib

SPEC_PIN={"bytes":24631,"sha256":"48db3f4eeb0482e9059d824e7e188fa4046cf8ad5050717a8eba28b135988711"}
RUNTIME="source82/tools/current_runtime/source/runtime.hepta"
UNIT="source82/tools/current_runtime/source/units/scan3920v1_04.hepta"
MANIFEST="source82/tools/current_runtime/source/manifest.json"

def need(v,m):
    if not v: raise ValueError(m)

def pin(b):
    return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),
            "git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}

def matches(b,p):
    q=pin(b)
    return all(q[k]==p[k] for k in ("bytes","sha256","git_blob_sha") if k in p)

def enc(v):
    return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def parse(b):
    def pairs(items):
        d={}
        for k,v in items:
            need(k not in d,"duplicate JSON key")
            d[k]=v
        return d
    return json.loads(b,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))

def fields(s):
    return [s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]

def clean(p):
    p=Path(os.path.abspath(p))
    need(all(not x.is_symlink() for x in (p,*p.parents)),"no symlink path")
    return p

def relative(root,n):
    q=PurePosixPath(n)
    need(isinstance(n,str) and n and "\\" not in n and not q.is_absolute()
         and str(q)==n and all(x not in ("",".","..") for x in q.parts),"canonical relative path")
    return clean(root.joinpath(*q.parts))

def read(p,w):
    p=clean(p)
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
    try:
        a=os.fstat(fd);need(stat.S_ISREG(a.st_mode) and a.st_size==w["bytes"],"whole regular input")
        blocks=[];n=0
        while n<=w["bytes"]:
            q=os.read(fd,min(65536,w["bytes"]-n+1))
            if not q: break
            blocks.append(q);n+=len(q)
        b=b"".join(blocks);need(fields(a)==fields(os.fstat(fd))==fields(p.lstat()),"stable entire input")
        need(matches(b,w),"fixed complete input pin "+str(p))
        return b,{"path":str(p),"content":pin(b),"physical_fields":fields(a)}
    finally:
        os.close(fd)

def write(p,b,mode=0o644):
    p=clean(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:
        need(f.write(b)==len(b),"whole output write");f.flush();os.fsync(f.fileno())
    os.chmod(p,mode)
    rb,r=read(p,pin(b));need(rb==b,"complete output readback")
    return r

def no_exec(event,args):
    if event in ("subprocess.Popen","os.system","os.exec","os.posix_spawn") or event.startswith("socket."):
        raise PermissionError("byte restoration cannot execute source/native/network")

def extract_original(raw,info):
    at=info.header_offset
    need(at>=0 and at+30<=len(raw),"bounded local ZIP header")
    h=struct.unpack_from("<IHHHHHIIIHH",raw,at)
    need(h[0]==0x04034b50 and h[2]==info.flag_bits and h[3]==info.compress_type
         and not (h[2]&9) and h[6]==info.CRC and h[7]==info.compress_size and h[8]==info.file_size,
         "complete local/central ZIP identity")
    nl,xl=h[9],h[10];name=raw[at+30:at+30+nl]
    need(name.decode("utf-8" if h[2]&2048 else "cp437")==info.filename,"whole local ZIP name")
    off=at+30+nl+xl;packed=raw[off:off+info.compress_size]
    need(len(packed)==info.compress_size,"whole compressed member")
    if info.compress_type==0:
        need(len(packed)==info.file_size,"stored member extent");b=packed
    else:
        need(info.compress_type==8,"original DEFLATE only")
        d=zlib.decompressobj(-15);b=d.decompress(packed,info.file_size+1)
        need(len(b)<=info.file_size and d.eof and not d.unused_data and not d.unconsumed_tail,
             "strict complete raw DEFLATE endpoint")
        b+=d.flush()
    need(len(b)==info.file_size and zlib.crc32(b)&0xffffffff==info.CRC,"complete original decoded CRC/extent")
    return b

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in ("capsule","frozen","spec","output"): ap.add_argument("--"+n,type=Path,required=True)
    a=ap.parse_args()
    out=clean(a.output);capsule=clean(a.capsule);frozen=clean(a.frozen)
    need(not out.exists() and all(x!=out and x not in out.parents and out not in x.parents
         for x in (capsule,frozen)),"new separate restoration identity")
    resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
    need(os.getpriority(os.PRIO_PROCESS,0)>=19,"original byte-restoration nice19")
    signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError("original90wall")))
    signal.alarm(90);sys.addaudithook(no_exec);out.mkdir(parents=True)
    wall,cpu=time.monotonic(),time.process_time()
    report={"schema":"heptatorch.rmsprop-held-release.complete113-byte-restoration.v1","status":"FAIL",
        "limits":{"CPU_seconds":60,"wall_seconds":90,"address_space_bytes":536870912,"nice":19},
        "original_Python_source_gate_executed":False,"model_executed":False,"native_executed":False,
        "full_SOURCE_admission":None,"runtime_qualified":False,"original36796_terminal":"UNKNOWN",
        "input_bindings_before":[],"input_bindings_after":[],"output_files":[]}
    fixed=[]
    try:
        spec_raw,binding=read(a.spec,SPEC_PIN);report["input_bindings_before"].append(binding);fixed.append((a.spec,SPEC_PIN,binding))
        spec=parse(spec_raw);need(spec["schema"]=="heptatorch.rmsprop-held-release.frozen-complete113-byte-restoration.v1","fixed spec role")
        controls={}
        for n,w in spec["fixed_controls"].items():
            p=relative(frozen,n);controls[n],binding=read(p,w)
            report["input_bindings_before"].append(binding);fixed.append((p,w,binding))
        parent=parse(controls["PARENT_PROFILE.json"]);candidate=parse(controls["NEW_PROFILE.json"])
        need(parent["runtime_qualified"] is False and candidate["runtime_qualified"] is False
             and parent["full_pytorch_rewrite_complete"] is False and candidate["full_pytorch_rewrite_complete"] is False,
             "no qualification promotion")
        need(parent["original14_limits"]==candidate["original14_limits"] and len(candidate["files"])==110,
             "all original14 caps and complete source110")
        source_rows=dict(parent["files"])
        for k in ("builder","stack_inspector"):
            x=parent[k];need(x["path"] not in source_rows,"unique original helper")
            source_rows[x["path"]]={k:x[k] for k in ("bytes","sha256")}
        source_rows["PROFILE.json"]=spec["fixed_controls"]["PARENT_PROFILE.json"]
        target_rows=dict(candidate["files"])
        for k in ("builder","stack_inspector"):
            x=candidate[k];target_rows[x["path"]]={k:x[k] for k in ("bytes","sha256")}
        target_rows["PROFILE.json"]=spec["fixed_controls"]["NEW_PROFILE.json"]
        need(set(source_rows)==set(target_rows) and len(source_rows)==113,"same complete113 paths")
        chunks=[];offset=0
        for part in spec["original_parts"]:
            need(part["offset"]==offset,"exact ordered original parts")
            p=relative(capsule,part["file"]);body,binding=read(p,part["content"])
            report["input_bindings_before"].append(binding);fixed.append((p,part["content"],binding))
            envelope=parse(body)
            need(envelope["schema"]=="heptatorch.complete-capsule.binary-part.v1" and envelope["offset"]==offset
                 and envelope["encoding"]=="base64","exact original part role")
            b=base64.b64decode(envelope["data_base64"],validate=True)
            need(base64.b64encode(b).decode()==envelope["data_base64"]
                 and matches(b,part["binary"]) and matches(b,envelope["binary"]),"whole original decoded part")
            chunks.append(b);offset+=len(b)
        raw=b"".join(chunks);del chunks
        need(matches(raw,spec["original_capsule"]),"whole original ZIP bytes/SHA256/GitSHA")
        need(raw[-22:-18]==b"PK\x05\x06" and raw[-2:]==b"\0\0","original ZIP final EOF")
        z=zipfile.ZipFile(io.BytesIO(raw));infos=z.infolist()
        need(len(infos)==223 and len({x.filename for x in infos})==223,"complete original central census")
        for i in infos:
            relative(out,i.filename)
            need(not i.is_dir() and not stat.S_ISLNK(i.external_attr>>16),"ordinary non-symlink members")
        pref=spec["original_package_prefix"]
        chosen={i.filename[len(pref):]:i for i in infos if i.filename.startswith(pref)}
        need(set(chosen)==set(source_rows),"entire original package exactly113")
        before,after=controls["BEFORE.hepta"],controls["AFTER.hepta"]
        need(before.split(b"\n",1)[0]==after.split(b"\n",1)[0],"sole original definition ABI")
        changed=set()
        for n in sorted(source_rows):
            i=chosen[n];old=extract_original(raw,i);need(matches(old,source_rows[n]),"whole original source member "+n)
            if n==RUNTIME:
                need(matches(old,spec["original_runtime"]) and old.count(before)==1,"fixed aggregate and whole old body")
                new=old.replace(before,after)
                need(new.count(after)==1 and new.replace(after,before)==old and matches(new,spec["new_runtime"]),
                     "complete aggregate forward/inverse")
                count={"functions":len(re.findall(rb"^fn ",new,re.M)),"blocks":len(re.findall(rb"^block ",new,re.M)),
                       "instructions":new.count(b" = "),"units_planned":64}
                need(count==spec["new_source_counts"] and re.findall(rb"^fn [^\n]+",old,re.M)==re.findall(rb"^fn [^\n]+",new,re.M),
                     "complete aggregate count and all original4543 ABIs")
            elif n==UNIT:
                new=controls["NEW_UNIT04.hepta"];ext=spec["unit_external_to_remove"].encode()
                need(old.count(before)==1 and new.count(after)==1 and new.count(ext)==1
                     and new.replace(ext,b"").replace(after,before)==old,"whole unit and sole external inverse")
            elif n==MANIFEST:
                new=controls["NEW_MANIFEST.json"]
            elif n=="PROFILE.json":
                need(old==controls["PARENT_PROFILE.json"],"whole parent PROFILE");new=controls["NEW_PROFILE.json"]
            else: new=old
            need(matches(new,target_rows[n]),"whole exact new source member "+n)
            if old!=new: changed.add(n)
            mode=(i.external_attr>>16)&0o7777;need(mode&0o7000==0,"ordinary source mode")
            r=write(relative(out/"package",n),new,mode or 0o644)
            report["output_files"].append({"name":n,"original":pin(old),"candidate":pin(new),
                "unchanged":old==new,"physical_fields":r["physical_fields"],"mode":mode or 0o644})
        need(changed=={RUNTIME,UNIT,MANIFEST,"PROFILE.json"},"exact four changed original members")
        report["ENTRY"]=write(out/"ENTRY.py",controls["NEW_ENTRY.py"])
        for p,w,prior in fixed:
            _,later=read(p,w);need(later==prior,"complete original input final read")
            report["input_bindings_after"].append(later)
        for r in report["output_files"]:
            _,later=read(relative(out/"package",r["name"]),r["candidate"])
            need(later["physical_fields"]==r["physical_fields"],"complete113 stable final output")
        elapsed=time.monotonic()-wall;used=time.process_time()-cpu
        need(used<=60 and elapsed<=90,"actual byte-restoration CPU/wall")
        report.update(status="PASS_COMPLETE113_BYTE_RESTORATION_ONLY_SOURCE_GATE_PENDING",
            original_ZIP=pin(raw),complete_central_members=223,restored_source_members=113,
            unchanged_source_members=109,new_profile=pin(controls["NEW_PROFILE.json"]),source_counts=spec["new_source_counts"],
            original14_limits=candidate["original14_limits"],CPU_seconds=used,wall_seconds=elapsed)
    except BaseException as e:
        report.update(error_type=type(e).__name__,error=str(e),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-wall)
        raise
    finally:
        signal.alarm(0)
        write(out/"REPORT.json",enc(report))
        print(json.dumps({"status":report["status"],"output":str(out),"report":pin(enc(report))},sort_keys=True),flush=True)

if __name__=="__main__":
    main()
