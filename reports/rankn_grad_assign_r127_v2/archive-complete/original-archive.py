#!/usr/bin/env python3
"""Complete physical capture and independent stream readback of a finished normal cohort."""
import argparse,hashlib,json,os,stat,zipfile
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def identity(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink(),"single-link ordinary original");h=hashlib.sha256()
 with p.open("rb") as f:
  while b:=f.read(1<<20):h.update(b)
 t=p.lstat();need(all(getattr(s,k)==getattr(t,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete physical input")
 return dict(bytes=t.st_size,sha256=h.hexdigest(),mode=stat.S_IMODE(t.st_mode))
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--root",type=Path,required=True);p.add_argument("--include",action="append",type=Path,default=[]);p.add_argument("--output",type=Path,required=True);a=p.parse_args();need(not a.output.exists(),"new complete archive")
 files=set()
 for r in [a.root,*a.include]:
  need(r.exists() and not r.is_symlink(),"existing unredirected scope")
  if r.is_file():files.add(r)
  else:
   for q in r.rglob("*"):
    need(not q.is_symlink(),"no redirected member")
    if q.is_file():files.add(q)
    else:need(q.is_dir(),"no special scope member")
 rows=[dict(original_path=str(f),member="members/%06d.bin"%i,**identity(f)) for i,f in enumerate(sorted(files))]
 manifest=dict(schema="heptatorch.original48.finished-normal-physical-capture.v1",files=len(rows),logical_bytes=sum(x["bytes"] for x in rows),rows=rows,complete_raw_scope=str(a.root),runtime_qualification_transferred=False)
 raw=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode();manifest_path=a.output.with_suffix(".manifest.json");manifest_path.write_bytes(raw)
 with zipfile.ZipFile(a.output,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
  z.writestr("manifest.json",raw)
  for row in rows:
   f=Path(row["original_path"]);info=zipfile.ZipInfo(row["member"]);info.create_system=3;info.external_attr=(stat.S_IFREG|row["mode"])<<16;info.compress_type=zipfile.ZIP_DEFLATED
   with f.open("rb") as r,z.open(info,"w",force_zip64=True) as w:
    h=hashlib.sha256();n=0
    while b:=r.read(1<<20):w.write(b);h.update(b);n+=len(b)
   need((n,h.hexdigest())==(row["bytes"],row["sha256"]),"whole captured original")
   need(identity(f)=={k:row[k] for k in ("bytes","sha256","mode")},"complete original unchanged")
 total=0
 with zipfile.ZipFile(a.output) as z:
  need(z.read("manifest.json")==raw and len(z.infolist())==len(rows)+1 and len(set(z.namelist()))==len(rows)+1,"exact archive membership")
  need(set(z.namelist())=={"manifest.json",*(r["member"] for r in rows)},"no unlisted member")
  for row in rows:
   info=z.getinfo(row["member"]);need(stat.S_IMODE(info.external_attr>>16)==row["mode"] and info.file_size==row["bytes"],"complete mode and length")
   h=hashlib.sha256();n=0
   with z.open(info) as f:
    while b:=f.read(1<<20):h.update(b);n+=len(b)
    need(f.read(1)==b"","complete archive member EOF")
   need((n,h.hexdigest())==(row["bytes"],row["sha256"]),"independent whole archive SHA and CRC");total+=n
 need(total==manifest["logical_bytes"],"entire original physical population")
 proof=dict(schema="heptatorch.original48.finished-normal-physical-readback.v1",status="PASS_COMPLETE_FINISHED_COHORT_ARCHIVE_READBACK",files=len(rows),logical_bytes=total,archive=dict(path=str(a.output),**identity(a.output)),manifest=dict(path=str(manifest_path),**identity(manifest_path)),independent_verify_original_paths_opened=0,all_CRC_SHA_modes_verified=True,physical_restore_claimed=False,runtime_qualified=False)
 proof_path=a.output.with_suffix(".readback.json");proof_path.write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n");print(json.dumps(proof,sort_keys=True),flush=True)
if __name__=="__main__":main()
