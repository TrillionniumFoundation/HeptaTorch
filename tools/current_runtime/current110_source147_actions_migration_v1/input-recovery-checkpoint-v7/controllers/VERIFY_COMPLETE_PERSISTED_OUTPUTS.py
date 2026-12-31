#!/usr/bin/env python3
import hashlib,json,os,resource,signal,stat,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(120)
ROOT=Path("/tmp/heptatorch-source147-archive-recovery-v7");OUT=ROOT/"complete-output-readback-v1";OUT.mkdir(exist_ok=False)
def need(v,m):
 if not v:raise RuntimeError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def fields(s):return dict(dev=s.st_dev,ino=s.st_ino,mode=s.st_mode,nlink=s.st_nlink,uid=s.st_uid,gid=s.st_gid,size=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def read(p,expected):
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  before=fields(os.fstat(fd));need(stat.S_ISREG(before["mode"]),"ordinary full output");blocks=[]
  while True:
   b=os.read(fd,1048576)
   if not b:break
   blocks.append(b)
  after=fields(os.fstat(fd))
 finally:os.close(fd)
 b=b"".join(blocks);need(before==after and len(b)==before["size"]and pin(b)==expected,"whole persisted output pin, EOF, nine stable descriptor fields")
 return b,dict(path=str(p),**pin(b),computed_git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest(),raw_Git_upload_claimed=False,before=before,after=after)
start=time.monotonic();report=dict(schema="heptatorch.source147.actual-whole-output-readback.v1",status="FAILED",SOURCE_executed=False,models_executed=False,native_executed=False,historical_entities_recreated=False,full_SOURCE_admission=False,reads=[])
try:
 plan,pr=read(ROOT/"COMPLETE_OUTPUT_READBACK_PLAN.json",dict(bytes=3957,sha256="3bf4b4592a28357a8c4313054ba2d33161be94d335bbc28ab3733ce10ffe1783"));m=json.loads(plan);report["plan_read"]=pr;need(len(m["files"])==m["expected_count"]==9,"complete expected output inventory")
 compressed=None;total=0
 for row in m["files"]:
  b,r=read(Path(row["path"]),dict(bytes=row["bytes"],sha256=row["sha256"]));report["reads"].append(r);total+=len(b)
  if row["sha256"]=="3161f120c04b00d81c6db3f5b4bc9c94ee51e038ca47a445186892b4c0d6370c":compressed=b
 need(total==m["expected_bytes"],"complete persisted output bytes")
 need(compressed is not None,"entire original compressed relation")
 z=zlib.decompressobj();raw=z.decompress(compressed,32709791);need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==dict(bytes=32709790,sha256="d41ab4bb7209945f243a9b210fb95ab01229c72cd3b30c2455f5610a7d34eaf5"),"full persisted compressed relation strict one-stream inverse")
 targets=[r for r in report["reads"]if r["sha256"]in m["fixed_new_targets"]];need(len(targets)==5 and sum(r["bytes"]for r in targets)==54398446,"all five original fixed recovered bodies")
 report.update(status="PASS_COMPLETE_PERSISTED_BYTES",complete_outputs=9,complete_output_bytes=total,new_fixed_bodies=5,new_fixed_bytes=54398446,strict_original_zlib_inverse=pin(raw),all_actual_current_entities_distinct_from_historical_identity_claims=True)
except BaseException as e:report.update(error_type=type(e).__name__,error=str(e))
finally:
 u=resource.getrusage(resource.RUSAGE_SELF);report.update(elapsed_seconds=time.monotonic()-start,maxrss_kib=u.ru_maxrss,observed_CPU_limit=list(resource.getrlimit(resource.RLIMIT_CPU)),observed_AS_limit=list(resource.getrlimit(resource.RLIMIT_AS)));(OUT/"REPORT.json").write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
print(json.dumps({k:report.get(k)for k in ("status","error","elapsed_seconds","complete_output_bytes","new_fixed_bodies","new_fixed_bytes")},sort_keys=True))
raise SystemExit(0 if report["status"]=="PASS_COMPLETE_PERSISTED_BYTES"else 1)
