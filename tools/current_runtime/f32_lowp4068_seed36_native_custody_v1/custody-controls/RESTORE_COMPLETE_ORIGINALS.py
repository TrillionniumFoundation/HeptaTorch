#!/usr/bin/env python3
"""Restore only the fully pinned360 original application files into a fresh directory."""
import argparse,base64,hashlib,io,json,os,resource,signal,stat,time,zipfile
from pathlib import Path,PurePosixPath
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parts",type=Path,required=True);p.add_argument("--index",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
 start=time.monotonic();cpu=time.process_time();need(a.output.is_absolute()and not a.output.exists(),"fresh absolute output")
 ir=a.index.read_bytes();need(len(ir)==195167 and hashlib.sha256(ir).hexdigest()=="152789f558f13c529bbcbd5c81a6ee52a63875b637c0b2e9340de75c4c9e3caa","whole frozen original index")
 idx=json.loads(ir);out=bytearray()
 for i in range(30):
  r=json.loads((a.parts/("part-%03d.json"%i)).read_bytes());b=base64.b64decode(r["base64"],validate=True)
  need(r["offset"]==len(out)and r["bytes"]==len(b)and r["sha256"]==hashlib.sha256(b).hexdigest(),"whole exact archive byte range")
  out.extend(b)
 need(pin(out)==idx["zip"]and len(out)==1957045 and hashlib.sha256(out).hexdigest()=="81b8a6e2982725dd8bba72c5333c2e152647001dd8d5090ca99fec22383f51b0","whole archive fixed identity")
 need(len(idx["files"])==360 and idx["total_bytes"]==20526271,"complete original population")
 a.output.mkdir(parents=True);rows=[];total=0
 with zipfile.ZipFile(io.BytesIO(out))as z:
  need(z.namelist()==[r["path"]for r in idx["files"]],"whole ZIP exact members")
  for r in idx["files"]:
   n=PurePosixPath(r["path"]);need(not n.is_absolute()and str(n)==r["path"]and ".."not in n.parts and "\\"not in str(n),"safe original member")
   b=z.read(r["path"]);need(pin(b)=={k:r[k]for k in("bytes","sha256","git_blob_sha")},"complete original CRC/content")
   total+=len(b);need(total<=67108864,"original decoded cap")
   f=a.output/"originals"/str(n);f.parent.mkdir(parents=True,exist_ok=True)
   with f.open("xb")as h:need(h.write(b)==len(b),"whole exclusive restored original");h.flush();os.fsync(h.fileno())
   need(f.read_bytes()==b,"whole restored readback");s=f.stat()
   rows.append(dict(path=r["path"],content=pin(b),new_physical=[getattr(s,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")]))
 need(total==20526271,"complete decoded byte census")
 result=dict(schema="heptatorch.lowp4068.complete360-restore.v1",status="PASS_COMPLETE_ORIGINAL_BYTES_ONLY",members=rows,total_original_bytes=total,original_physical_identity_inherited=False,native_reexecuted=False,Torch_reexecuted=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 need(result["CPU_seconds"]<=10 and result["wall_seconds"]<=15,"original restore resources")
 b=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with(a.output/"REPORT.json").open("xb")as f:f.write(b)
 print(json.dumps(dict(status=result["status"],members=len(rows),bytes=total,report=pin(b)),sort_keys=True));signal.alarm(0)
if __name__=="__main__":main()
