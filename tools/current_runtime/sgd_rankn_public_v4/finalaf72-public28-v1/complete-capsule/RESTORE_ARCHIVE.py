#!/usr/bin/env python3
"""Export the exact original ZIP and verify every member; no directory expansion."""
import argparse,base64,hashlib,json,os,resource,signal,time,zipfile
from pathlib import Path
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def read(p,w):
    need(p.is_file() and not any(q.is_symlink()for q in(p,*p.parents)),"ordinary fixed input")
    b=p.read_bytes();need(pin(b)=={k:w[k]for k in("bytes","sha256","git_blob_sha")},"whole fixed input");return b
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--capsule",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)));started=time.monotonic();cpu=time.process_time()
    manifest=read(a.capsule/"CAPSULE.json",dict(bytes=41168,sha256="1f8a4e130156756be6248420c27aaac8abda49769e3c8f0c0f5f63a98a698111",git_blob_sha="e73884ac352a5fd5bb6b334f7fb565020f42bdd4"));m=json.loads(manifest)
    index=read(a.capsule/"COMPLETE_CAPTURE_INDEX.json",m["complete_member_index"]);rows=json.loads(index)["files"]
    need(len(m["parts"])==89 and len(rows)==5150,"entire fixed populations")
    need(not a.output.exists() and a.output.parent.is_dir() and not any(q.is_symlink()for q in a.output.parents),"fresh archive output")
    offset=0
    with a.output.open("xb")as f:
        for part in m["parts"]:
            carrier=json.loads(read(a.capsule/part["path"],part));b=base64.b64decode(carrier["base64"],validate=True)
            need(part["offset"]==carrier["offset"]==offset and carrier["archive_sha256"]==m["archive"]["sha256"] and pin(b)==part["decoded"]==carrier["decoded"],"ordered entire part")
            f.write(b);offset+=len(b)
        f.flush();os.fsync(f.fileno())
    read(a.output,m["archive"])
    with zipfile.ZipFile(a.output)as z:
        need(len(z.infolist())==len(rows) and {i.filename for i in z.infolist()}=={r["path"]for r in rows},"all exact ZIP members")
        for r in rows:
            b=z.read(r["path"]);need(pin(b)=={k:r[k]for k in("bytes","sha256","git_blob_sha")}and z.getinfo(r["path"]).CRC==r["zip_CRC32"],"complete member CRC SHA Git EOF")
    report=dict(schema="heptatorch.public28.archive-export-only.v1",status="PASS_EXACT_ARCHIVE_AND_ALL5150_MEMBER_BYTES",archive=m["archive"],members=len(rows),decoded_bytes=sum(r["bytes"]for r in rows),elapsed_seconds=time.monotonic()-started,CPU_seconds=time.process_time()-cpu,directory_expansion_performed=False,old_directory_restoration_resource_failures_unchanged=True,new_HIA_execution=False,new_Torch_execution=False,runtime_qualified=False)
    signal.alarm(0);print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
