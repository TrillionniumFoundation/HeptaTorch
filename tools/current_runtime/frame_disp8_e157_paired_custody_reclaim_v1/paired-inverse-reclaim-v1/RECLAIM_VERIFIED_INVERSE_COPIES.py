#!/usr/bin/env python3
"""Reclaim only the completed paired inverse's reproducible copies after whole custody verification."""
import hashlib,json,os,stat,time
from pathlib import Path
D=Path("/workspace/library-files/heptatorch-execution-cp175/source/frame-disp8-compiler-v1")
HERE=Path(__file__).resolve().parent
F=("st_dev","st_ino","st_mode","st_uid","st_gid","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def read(p,w=None):
 p=Path(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode);v=[getattr(s,k)for k in F];b=f.read();assert v==[getattr(os.fstat(f.fileno()),k)for k in F]
 assert v==[getattr(p.stat(),k)for k in F]
 h=pin(b)
 if w:
  for k in("bytes","sha256","git_blob_sha"):
   if k in w:assert h[k]==w[k],(str(p),k)
 return b,dict(path=str(p),**h,nine_fields=v,allocated_bytes=s.st_blocks*512)
def put(n,v):
 b=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with (HERE/n).open("xb")as f:f.write(b)
 assert (HERE/n).read_bytes()==b
 return pin(b)
def main():
 start=time.monotonic();cpu=time.process_time()
 lb,lr=read(D/"paired-custody-delivery-v1/COMPLETE_DELIVERY.json",dict(bytes=80696,sha256="3c4c32c132f57c3a63602d577b8369aeb26c30680a65cbb75ca6d6465b1fcffb",git_blob_sha="a0d595dc3e9f34edf989c2b75dc41263358e9905"));ledger=json.loads(lb)
 ib,_=read(D/"paired-custody-delivery-v1/INVENTORY.json");inventory=json.loads(ib)
 if isinstance(inventory,dict):inventory=inventory["files"]
 assert len(ledger["files"])==len(inventory)==223 and ledger["whole_git_readback"]is True
 by={r["name"]:r for r in inventory};assert len(by)==223
 custody=[]
 for q in ledger["files"]:
  r=by[q["name"]];assert r["bytes"]==q["bytes"]and r["sha256"]==q["sha256"]and r["git_blob_sha"]==q["sha"]
  _,got=read(Path(r["path"]),r);custody.append(got)
 rb,rr=read(D/"paired-inverse-v1/REPORT.json",dict(bytes=194902,sha256="32ef338fcdb6225421933ff807f660bcf2430f0a0a12865390cdd87926da05cb",git_blob_sha="13be7a0b25ae066c0f6ad1d6b8fefc7d300688c6"));report=json.loads(rb)
 assert report["status"].startswith("PASS")and report["all_CRC_SHA256_GitSHA_DEFLATE_EOF_modes"]is True
 target=D/"paired-inverse-v1/restored";rows=[];seen=set()
 for m in report["all_members"]:
  o=m["original"];p=Path(m["restored"]["path"]);assert p.is_relative_to(target)and p not in seen;seen.add(p)
  b,r=read(p,o);assert stat.S_IMODE(r["nine_fields"][2])==o["mode"]
  original=Path(o["original_path"])if "original_path"in o else D/"paired-custody-v1/MANIFEST.json"
  bb,origin=read(original,o);assert bb==b
  rows.append(dict(copy=r,retained_original=origin))
 assert len(rows)==33 and {p for p in target.rglob("*")if p.is_file()}==seen
 for p in target.rglob("*"):assert not p.is_symlink()
 zp=D/"paired-inverse-v1/COMPLETE_PAIRED_ORIGINALS.zip";zb,zr=read(zp,ledger["capsule"]);ob,orr=read(D/"paired-custody-v1/COMPLETE_PAIRED_ORIGINALS.zip",ledger["capsule"]);assert zb==ob
 allocated=sum(x["copy"]["allocated_bytes"]for x in rows)+zr["allocated_bytes"]
 proof=dict(schema="heptatorch.disp8.paired-inverse-copy-reclaim.v1",status="VERIFIED_BEFORE_DELETE",complete_published_custody_ledger=lr,all223_complete_files_rechecked=custody,prior_whole_Git_readback_from_immutable_ledger=True,new_Git_fetch_performed=False,completed_inverse_report=rr,copies=rows,archive_copy=zr,retained_archive=orr,exact_targets=[str(target),str(zp)],file_allocated_bytes=allocated,original32_files_and_all_capsule_parts_retained=True)
 before_pin=put("VERIFIED_BEFORE_DELETE.json",proof)
 for x in rows:
  _,got=read(Path(x["copy"]["path"]),x["copy"]);assert got==x["copy"]
 for x in rows:Path(x["copy"]["path"]).unlink()
 for p in sorted((p for p in target.rglob("*")if p.is_dir()),key=lambda p:len(p.parts),reverse=True):p.rmdir()
 target.rmdir();assert read(zp,zr)[1]==zr;zp.unlink()
 assert not target.exists()and not zp.exists()
 for row in custody:read(row["path"],row)
 for x in rows:read(x["retained_original"]["path"],x["retained_original"])
 read(orr["path"],orr);read(rr["path"],rr)
 result=dict(status="PASS_RECLAIMED_ONLY_FULLY_FROZEN_REPRODUCIBLE_COPIES",before=before_pin,deleted_files=34,reclaimed_file_allocated_bytes=allocated,all_originals_and223_carriers_still_whole=True,restore_controls_report_request_terminal_stdout_stderr_retained=True,old_execution_replayed=False,native_or_model_executed=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,free_bytes=os.statvfs(D).f_bavail*os.statvfs(D).f_frsize)
 p=put("REPORT.json",result);print(json.dumps(dict(report=p,**result),sort_keys=True))
if __name__=="__main__":main()
