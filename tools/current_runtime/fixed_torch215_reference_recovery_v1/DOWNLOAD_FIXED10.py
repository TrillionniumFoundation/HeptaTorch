#!/usr/bin/env python3
"""Acquire the ten fixed public wheels into one fresh directory; no installation."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import resource
import signal
import sys
import time
import urllib.parse
import urllib.request

COMMON_SHA256="94d474a33333ff2edf207ad90462a18f2069183012187343a1a8d7dc595e2682"
ALLOWED_HOSTS={"files.pythonhosted.org","download-r2.pytorch.org","download.pytorch.org"}

def helper():
    p=Path(__file__).with_name("REFERENCE_COMMON.py")
    raw=p.read_bytes()
    if len(raw)!=4733 or hashlib.sha256(raw).hexdigest()!=COMMON_SHA256:
        raise ValueError("fixed complete common helper")
    spec=importlib.util.spec_from_file_location("_fixed_reference_common",p)
    m=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(p),"exec"),m.__dict__)
    return m,raw

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--frozen",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args();C,common=helper()
    root=C.plain_path(a.output);C.need(not root.exists(),"fresh download output")
    root.mkdir(parents=True)
    start=time.monotonic();cpu=time.process_time()
    report={"schema":"heptatorch.fixed-torch215.download10.v1","status":"FAIL",
            "limits":{"CPU_seconds":60,"wall_seconds":600,"outer_seconds":630,"address_space_bytes":268435456,"nice":19},
            "attempts_per_archive":1,"downloads":[],"Torch_executed":False,
            "installed":False,"reference_resource_budget_used":False}
    try:
        resource.setrlimit(resource.RLIMIT_CPU,(60,61))
        resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
        signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError("download wall600")))
        signal.alarm(600)
        C.need(os.getpriority(os.PRIO_PROCESS,0)>=19,"nice19")
        lock,lock_identity=C.load_lock(a.frozen)
        C.need(os.statvfs(root).f_bavail*os.statvfs(root).f_frsize>=3145728000,"3GiB free preparation floor")
        headers={"User-Agent":"HeptaTorch-fixed-reference-recovery-v1","Accept-Encoding":"identity"}
        for archive in lock["archives"]:
            C.member_name(archive["file"])
            parsed=urllib.parse.urlparse(archive["url"])
            C.need(parsed.scheme=="https" and parsed.hostname in ALLOWED_HOSTS and not parsed.username and not parsed.password,"fixed public HTTPS source")
            events=[]
            class Redirect(urllib.request.HTTPRedirectHandler):
                def redirect_request(self,req,fp,code,msg,hdrs,newurl):
                    u=urllib.parse.urlparse(newurl)
                    C.need(u.scheme=="https" and u.hostname in ALLOWED_HOSTS and not u.username and not u.password,"HTTPS redirect scope")
                    events.append({"status":code,"from":req.full_url,"to":newurl})
                    return super().redirect_request(req,fp,code,msg,hdrs,newurl)
            opener=urllib.request.build_opener(Redirect())
            partial=root/(archive["file"]+".partial")
            entry={"fixed":archive,"redirects":events,"partial_path":partial.name,
                   "status":"FAIL","started_monotonic":time.monotonic(),"attempt":1}
            report["downloads"].append(entry)
            h=hashlib.sha256();count=0
            with opener.open(urllib.request.Request(archive["url"],headers=headers),timeout=20) as response,partial.open("xb") as stream:
                u=urllib.parse.urlparse(response.geturl())
                C.need(u.scheme=="https" and u.hostname in ALLOWED_HOSTS,"final HTTPS source")
                C.need(response.status==200,"full HTTP response")
                length=response.headers.get("Content-Length")
                if length is not None:
                    C.need(int(length)==archive["bytes"],"fixed advertised length")
                C.need(response.headers.get("Content-Encoding","identity")=="identity","untransformed response bytes")
                entry.update(final_url=response.geturl(),http_status=response.status,
                             response_headers=dict(response.headers.items()))
                while True:
                    block=response.read(min(1048576,archive["bytes"]-count+1))
                    if not block:
                        entry["response_EOF"]=True
                        break
                    count+=len(block);C.need(count<=archive["bytes"],"download exceeds exact archive size")
                    stream.write(block);h.update(block)
                stream.flush();os.fsync(stream.fileno())
            C.need(count==archive["bytes"] and h.hexdigest()==archive["sha256"],"complete fixed archive bytes")
            final=root/archive["file"];C.need(not final.exists(),"no replacement download")
            partial.rename(final)
            _,identity=C.read(final,archive,retain=False)
            entry.update(status="PASS_FIXED_COMPLETE_ARCHIVE",identity=identity,finished_monotonic=time.monotonic())
        C.need(len(report["downloads"])==10 and all(x["status"]=="PASS_FIXED_COMPLETE_ARCHIVE" for x in report["downloads"]),"all ten complete")
        for archive,item in zip(lock["archives"],report["downloads"]):
            _,identity=C.read(root/archive["file"],archive,retain=False)
            C.need(identity==item["identity"],"final archive physical read")
        _,last_lock=C.load_lock(a.frozen);C.need(last_lock==lock_identity,"lock unchanged")
        C.need(Path(__file__).with_name("REFERENCE_COMMON.py").read_bytes()==common,"helper unchanged")
        observed_cpu=time.process_time()-cpu;observed_wall=time.monotonic()-start
        C.need(observed_cpu<=60 and observed_wall<=600,"download original separate preparation limits")
        report.update(status="PASS_COMPLETE_FIXED10_DOWNLOAD_ONLY",lock=lock_identity,
                      observed_CPU_seconds=observed_cpu,observed_wall_seconds=observed_wall,
                      wheel_count=10,decoded_member_audit_pending=True)
    except BaseException as ex:
        report.update(error_type=type(ex).__name__,error=str(ex),
                      observed_CPU_seconds=time.process_time()-cpu,observed_wall_seconds=time.monotonic()-start)
        raise
    finally:
        C.put(root/"REPORT.json",C.canonical(report))
        print(json.dumps({"status":report["status"],"output":str(root),"report":C.pin(C.canonical(report))},sort_keys=True),flush=True)

if __name__=="__main__":
    main()
