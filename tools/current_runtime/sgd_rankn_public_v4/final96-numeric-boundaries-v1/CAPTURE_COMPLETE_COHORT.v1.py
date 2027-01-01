#!/usr/bin/env python3
"""Lossless complete single-cohort custody; never reruns the cohort."""
import argparse, gzip, hashlib, io, json, os, resource, signal, stat, sys, time, zipfile
from pathlib import Path
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def ph(s):return {k:getattr(s,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def read(p):
    need(not p.is_symlink(),"no symlinks")
    with p.open("rb") as f:
        a=ph(os.fstat(f.fileno()));need(stat.S_ISREG(a["st_mode"]),"regular file");raw=f.read();b=ph(os.fstat(f.fileno()))
    need(a==b and len(raw)==a["st_size"],"complete stable file");return raw,{"path":str(p),"content":pin(raw),"physical_before":a,"physical_after":b}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def save(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    rb,r=read(p);need(rb==b,"whole output inverse");return r
def main():
    a=argparse.ArgumentParser();a.add_argument("--cohort",required=True);a.add_argument("--output",required=True);o=a.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(19-os.nice(0))
    def alarm(*_):raise TimeoutError("capture original 15 second boundary")
    signal.signal(signal.SIGALRM,alarm);signal.alarm(15);started=time.monotonic()
    root=Path(o.cohort).resolve(strict=True);out=Path(o.output);out.mkdir(parents=True,exist_ok=False)
    paths=sorted(p for p in root.rglob("*") if p.is_file())
    need((root/"TERMINAL.json").is_file(),"actual terminal required; do not capture a still-running task")
    members=[];data={}
    for p in paths:
        b,r=read(p);rel=str(p.relative_to(root));need(rel not in data,"unique path");data[rel]=b;members.append({"member":rel,**r})
    terminal=json.loads(data["TERMINAL.json"]);need(terminal.get("reaped") is True,"original child terminal reaped")
    proof_info=None
    key="worker/COMPLETE_PROOF.jsonl.gz"
    if key in data:
        h=hashlib.sha256();n=lines=0
        try:
            with gzip.GzipFile(fileobj=io.BytesIO(data[key]),mode="rb") as f:
                while True:
                    b=f.read(65536)
                    if not b:break
                    h.update(b);n+=len(b);lines+=b.count(b"\n")
            proof_info={"complete_gzip_CRC_and_EOF":True,"decoded_bytes":n,"decoded_sha256":h.hexdigest(),"decoded_lines":lines}
            if "worker/REPORT.json" in data:
                rr=json.loads(data["worker/REPORT.json"])
                if "decoded_proof" in rr:
                    need(rr["decoded_proof"]=={"bytes":n,"sha256":h.hexdigest(),"lines":lines},"entire worker proof identity")
        except (OSError,EOFError,zipfile.BadZipFile) as e:
            proof_info={"complete_gzip_CRC_and_EOF":False,"actual_exception":str(e),"decoded_prefix_bytes":n,"decoded_prefix_sha256":h.hexdigest()}
    bio=io.BytesIO()
    with zipfile.ZipFile(bio,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6,strict_timestamps=True) as z:
        for name in sorted(data):
            i=zipfile.ZipInfo(name,(2026,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;i.external_attr=0o100644<<16;z.writestr(i,data[name])
    archive=bio.getvalue();reread=[]
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        need(len(z.namelist())==len(set(z.namelist()))==len(data),"complete exact ZIP population")
        for i in z.infolist():
            with z.open(i) as f:b=f.read();need(f.read()==b"","member EOF")
            need(b==data[i.filename],"member complete CRC/bytes");reread.append({"member":i.filename,**pin(b),"CRC32":i.CRC})
    arc=save(out/"complete.zip",archive);parts=[];chunk=196608
    for j,pos in enumerate(range(0,len(archive),chunk)):
        name="part-%03d.bin"%j;r=save(out/"parts"/name,archive[pos:pos+chunk]);parts.append({"name":name,"offset":pos,**r["content"]})
    need(b"".join((out/"parts"/p["name"]).read_bytes() for p in parts)==archive,"all transport parts whole inverse")
    census={"schema":"heptatorch.actual-cohort-complete-custody.v1","root":str(root),"actual_terminal_status":terminal["status"],
        "members":members,"member_count":len(members),"decoded_members_bytes":sum(x["content"]["bytes"] for x in members),
        "all_ZIP_members":reread,"inner_actual_proof":proof_info,"native_or_model_rerun":False,"complete_zip":arc["content"]}
    cp=save(out/"CENSUS.json",enc(census))
    index={"schema":"heptatorch.actual-cohort-complete-capsule-index.v1","archive":arc["content"],"parts":parts,"census":cp["content"],
           "member_count":len(data),"all_member_CRC_SHA_EOF":True,"original_terminal_status":terminal["status"],
           "elapsed_seconds":time.monotonic()-started,"observed_CPU":list(resource.getrlimit(resource.RLIMIT_CPU)),
           "observed_AS":list(resource.getrlimit(resource.RLIMIT_AS)),"nice":os.nice(0),"new_native_or_model_executed":False}
    ip=save(out/"INDEX.json",enc(index));signal.alarm(0)
    print(json.dumps({"status":"PASS_COMPLETE_CUSTODY_ONLY","index":ip["content"],"archive":arc["content"],"parts":len(parts),"members":len(data)},sort_keys=True),flush=True)
if __name__=="__main__":main()
