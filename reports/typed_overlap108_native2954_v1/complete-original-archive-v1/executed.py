#!/usr/bin/env python3
"""Transport already-frozen reference archives with ordinary authenticated Git blob APIs.
This program never executes Torch, HIA or the native tensor image and never changes a Git ref.
Every failed attempt remains in its new directory; it has no retry loop.
"""
import base64,hashlib,json,os,shutil,stat,subprocess,sys,time
from pathlib import Path
ROOT=Path("/tmp/heptatorch-native108-originals-git-transport-c10d-v1")
REPO="TrillionniumFoundation/HeptaTorch"
ARTIFACTS=[
 dict(name="native108",path="/tmp/heptatorch-typed-overlap108-native2954-custody-c10d-v2/complete-originals.zip.xz",bytes=4240036,sha256="21d2704432380f0ef5130a5109dbdce74b09e80e6af9398a0f887cd4fd84f214")
]
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def meta(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,"original regular single-link file")
 return {k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")}
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+"\n")
def run_command(gh,args,label):
 target=ROOT/"processes"/label;target.mkdir(parents=True,exist_ok=False)
 request=dict(argv=[gh,*args],timeout_seconds=120,stdin_supplied=False,no_retry=True)
 save(target/"request.json",request);started=time.monotonic()
 try:
  r=subprocess.run(request["argv"],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120,check=False)
  (target/"stdout").write_bytes(r.stdout);(target/"stderr").write_bytes(r.stderr)
  receipt=dict(exit_code=r.returncode,elapsed_seconds=time.monotonic()-started,stdout=pin(r.stdout),stderr=pin(r.stderr),timeout_seconds=120,timed_out=False)
  save(target/"terminal.json",receipt)
  need(r.returncode==0,"Git API process failed: "+label)
  return r.stdout
 except subprocess.TimeoutExpired as e:
  out=e.stdout or b"";err=e.stderr or b""
  (target/"stdout").write_bytes(out);(target/"stderr").write_bytes(err)
  save(target/"terminal.json",dict(exit_code=None,elapsed_seconds=time.monotonic()-started,stdout=pin(out),stderr=pin(err),timeout_seconds=120,timed_out=True,effect_status="unknown; original operation is not retried"))
  raise
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated plain Python")
 need(not ROOT.exists(),"new unique custody directory")
 ROOT.mkdir();(ROOT/"processes").mkdir()
 (ROOT/"executed.py").write_bytes(SOURCE_BYTES)
 save(ROOT/"source-pin.json",pin(SOURCE_BYTES))
 gh=shutil.which("gh");need(gh is not None,"existing authorized gh client required")
 progress=dict(schema="heptatorch.original-archive.git-blob-transport.v1",status="RUNNING",repository=REPO,artifacts=[],completed_chunks=0,native_HIA_executed=False,Torch_executed=False,git_ref_modified=False,no_retry=True)
 save(ROOT/"progress.json",progress)
 try:
  rate_raw=run_command(gh,["api","rate_limit"],"00-natural-rate")
  rate=json.loads(rate_raw);progress["natural_rate_limit"]=rate
  save(ROOT/"progress.json",progress)
  need(rate["resources"]["core"]["remaining"]>=18,"natural core quota insufficient before every POST; no credentials or routes changed")
  for item in ARTIFACTS:
   path=Path(item["path"]);before=meta(path);raw=path.read_bytes()
   need(meta(path)==before and pin(raw)=={k:item[k]for k in("bytes","sha256")},"complete exact original before transport")
   record=dict(name=item["name"],source=dict(**item,physical_before=before),chunks=[],complete=False)
   progress["artifacts"].append(record)
   for i,at in enumerate(range(0,len(raw),1048576)):
    part=raw[at:at+1048576];expected=hashlib.sha1(("blob "+str(len(part))+"\0").encode()+part).hexdigest()
    request_path=ROOT/(item["name"]+"-"+str(i).zfill(2)+"-post.json")
    save(request_path,dict(encoding="base64",content=base64.b64encode(part).decode()))
    label=item["name"]+"-"+str(i).zfill(2)
    post_raw=run_command(gh,["api","--method","POST","repos/"+REPO+"/git/blobs","--input",str(request_path)],label+"-post")
    post=json.loads(post_raw);need(post["sha"]==expected,"Git content-addressed original blob")
    get_raw=run_command(gh,["api","repos/"+REPO+"/git/blobs/"+expected],label+"-readback")
    got=json.loads(get_raw);need(got["encoding"]=="base64"and got["sha"]==expected,"same exact returned Git blob")
    retrieved=base64.b64decode("".join(got["content"].split()),validate=True)
    need(retrieved==part and got["size"]==len(part),"entire transported original chunk byte equality")
    entry=dict(index=i,offset=at,**pin(part),git_blob=expected,whole_byte_readback=True)
    record["chunks"].append(entry);progress["completed_chunks"]+=1
    save(ROOT/"progress.json",progress);print(json.dumps(dict(event="chunk-complete",artifact=item["name"],**entry),sort_keys=True),flush=True)
   need(path.read_bytes()==raw and meta(path)==before,"entire physical original unchanged after transport")
   record.update(complete=True,physical_after=meta(path));save(ROOT/"progress.json",progress)
   print(json.dumps(dict(event="artifact-complete",artifact=record),sort_keys=True),flush=True)
  progress["status"]="PASS_ALL_ORIGINAL_ARCHIVE_BYTES_GIT_BLOBS_AND_WHOLE_READBACK"
  save(ROOT/"progress.json",progress);save(ROOT/"report.json",progress)
  print(json.dumps(dict(event="complete",status=progress["status"],chunks=progress["completed_chunks"],artifacts=len(progress["artifacts"])),sort_keys=True),flush=True)
 except BaseException as e:
  import traceback
  progress.update(status="FAIL_OR_UNKNOWN_ORIGINAL_ARCHIVE_TRANSPORT",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
  save(ROOT/"progress.json",progress);save(ROOT/"failure.json",progress)
  print(json.dumps(dict(event="failure",status=progress["status"],error_type=type(e).__name__,error=str(e),completed_chunks=progress["completed_chunks"]),sort_keys=True),flush=True)
  raise
SOURCE_BYTES=sys.stdin.buffer.read()
need(SOURCE_BYTES.startswith(b"#!/usr/bin/env python3\n"),"complete source stdin")
main()
