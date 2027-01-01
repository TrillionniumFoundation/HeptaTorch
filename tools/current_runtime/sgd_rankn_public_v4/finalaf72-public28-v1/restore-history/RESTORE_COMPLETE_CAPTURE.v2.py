#!/usr/bin/env python3
"""Restore exact original evidence into a fresh directory; never rerun models."""
import argparse,base64,hashlib,json,os,resource,signal,stat,time,zipfile
from concurrent.futures import ThreadPoolExecutor
from collections import deque
from pathlib import Path,PurePosixPath
MANIFEST=(41168,"1f8a4e130156756be6248420c27aaac8abda49769e3c8f0c0f5f63a98a698111")
def need(ok,msg):
    if not ok:raise AssertionError(msg)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def fixed(p,want):
    need(p.is_file() and not any(q.is_symlink() for q in (p,*p.parents)),"ordinary input path")
    a=p.stat();raw=p.read_bytes();b=p.stat()
    need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns),"input unchanged")
    need(pin(raw)=={k:want[k]for k in("bytes","sha256","git_blob_sha")},"complete fixed bytes")
    return raw
_created_directories=set()
def write(p,b):
    if p.parent not in _created_directories:
        p.parent.mkdir(parents=True,exist_ok=True);_created_directories.add(p.parent)
    with p.open("x+b")as f:
        f.write(b);f.flush();os.fsync(f.fileno());f.seek(0)
        need(f.read()==b,"whole materialized readback on the same durable file")
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--capsule",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
    started=time.monotonic();cpu=time.process_time();mb=(a.capsule/"CAPSULE.json").read_bytes()
    need((len(mb),hashlib.sha256(mb).hexdigest())==MANIFEST,"fixed complete manifest");m=json.loads(mb)
    index=fixed(a.capsule/"COMPLETE_CAPTURE_INDEX.json",m["complete_member_index"]);members=json.loads(index)["files"]
    need(len(m["parts"])==m["part_count"]==89 and len(members)==5150,"complete fixed populations")
    need(not a.output.exists() and not any(p.is_symlink() for p in a.output.parents),"fresh output")
    a.output.mkdir(parents=True,exist_ok=False);archive=a.output/"ORIGINAL_CAPTURE.zip";offset=0;sha=hashlib.sha256();git=hashlib.sha1(b"blob "+str(m["archive"]["bytes"]).encode()+b"\0")
    with archive.open("xb")as stream:
        for item in m["parts"]:
            raw=fixed(a.capsule/item["path"],item);carrier=json.loads(raw);b=base64.b64decode(carrier["base64"],validate=True)
            need(item["offset"]==carrier["offset"]==offset and pin(b)==item["decoded"]==carrier["decoded"],"complete ordered part")
            need(carrier["archive_sha256"]==m["archive"]["sha256"],"one exact archive")
            stream.write(b);sha.update(b);git.update(b);offset+=len(b)
    need(dict(bytes=offset,sha256=sha.hexdigest(),git_blob_sha=git.hexdigest())==m["archive"],"whole reconstructed archive")
    files=a.output/"files"
    with zipfile.ZipFile(archive)as z,ThreadPoolExecutor(max_workers=4)as pool:
        pending=deque()
        need(len(z.infolist())==len(members) and len({i.filename for i in z.infolist()})==len(members),"complete ZIP population")
        need({i.filename for i in z.infolist()}=={r["path"]for r in members},"whole ZIP membership")
        for row in members:
            q=PurePosixPath(row["path"]);need(not q.is_absolute() and ".." not in q.parts and str(q)==row["path"],"safe complete member")
            raw=z.read(row["path"]);need(pin(raw)=={k:row[k]for k in("bytes","sha256","git_blob_sha")} and z.getinfo(row["path"]).CRC==row["zip_CRC32"],"entire original ZIP CRC and identity")
            pending.append(pool.submit(write,files.joinpath(*q.parts),raw))
            if len(pending)>=8:pending.popleft().result()
        for future in pending:future.result()
    report=dict(schema="heptatorch.complete-original28-restoration.v1",status="PASS_ALL5150_ORIGINAL_FILES_AND_COMPLETE_ARCHIVE",archive=m["archive"],files=len(members),decoded_bytes=sum(r["bytes"]for r in members),elapsed_seconds=time.monotonic()-started,CPU_seconds=time.process_time()-cpu,source_models_rerun=False,Torch_rerun=False,original_resource_failed_cases=[22,23],runtime_qualified=False)
    write(a.output/"REPORT.json",(json.dumps(report,sort_keys=True,indent=2)+"\n").encode());signal.alarm(0);print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
