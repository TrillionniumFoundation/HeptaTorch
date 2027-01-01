#!/usr/bin/env python3
"""Preserve every physically present original portable-constructor history file."""
import argparse,base64,hashlib,json,os,resource,signal,stat,time,zipfile
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"regular original file")
 return{k:getattr(s,"st_"+k)for k in("dev","ino","mode","nlink","size","mtime_ns","ctime_ns","uid","gid")}
def read(p):
 before=physical(p);raw=p.read_bytes();need(physical(p)==before and len(raw)==before["size"],"complete stable original")
 return raw,before
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete saved custody")
 return pin(b)
def main():
 a=argparse.ArgumentParser();a.add_argument("--root",required=True);a.add_argument("--output",required=True);q=a.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(45);os.nice(max(0,19-os.nice(0)))
 start=time.monotonic();cp=time.process_time();root=Path(q.root).resolve(strict=True);out=Path(q.output);out.mkdir(parents=True,exist_ok=False)
 selected=["selfcheck-v1","new-parent-construction-v1","new-parent-construction-v2","new-parent-construction-v3","new-parent-stage-diagnostic-v4","frozen"]
 paths=[]
 for name in selected:
  sub=root/name;need(sub.is_dir()and not sub.is_symlink(),"required original history "+name)
  for p in sub.rglob("*"):
   need(not p.is_symlink(),"no historical symlink")
   if p.is_file():paths.append(p)
 paths.extend(root.glob("BUILD_ON_C9A_PORTABLE.v*.py"))
 names=sorted(p.relative_to(root).as_posix()for p in paths)
 need(len(names)==len(set(names))and all(not n.startswith("/")and ".."not in Path(n).parts for n in names),"unique complete relative inventory")
 census=[];archive=out/"complete.zip"
 with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for name in names:
   p=root/name;b,s=read(p);z.writestr(name,b);census.append(dict(path=name,**pin(b),physical_before=s,physical_after=physical(p)))
 with zipfile.ZipFile(archive)as z:
  need(z.namelist()==names,"every original ZIP member")
  for row in census:
   b=z.read(row["path"]);need(pin(b)=={k:row[k]for k in("bytes","sha256","git_blob_sha")},"whole CRC SHA Git EOF")
   info=z.getinfo(row["path"]);row.update(zip_crc32=info.CRC,compressed_bytes=info.compress_size)
 for row in census:need(physical(root/row["path"])==row["physical_before"],"all original files remain unchanged")
 after=[]
 for name in selected:after.extend(p.relative_to(root).as_posix()for p in(root/name).rglob("*")if p.is_file())
 after.extend(p.relative_to(root).as_posix()for p in root.glob("BUILD_ON_C9A_PORTABLE.v*.py"))
 need(sorted(after)==names,"same full history population after ZIP")
 raw=archive.read_bytes();archive_pin=pin(raw);parts=[]
 for offset in range(0,len(raw),196608):
  b=raw[offset:offset+196608];name="part-"+str(len(parts)).zfill(3)+".json"
  body=enc(dict(schema="heptatorch.complete-portable-history-base64-part.v1",offset=offset,archive=archive_pin,chunk=pin(b),base64=base64.b64encode(b).decode()))
  parts.append(dict(path=name,offset=offset,chunk=pin(b),**save(out/name,body)))
 reconstructed=b"".join(base64.b64decode(json.loads((out/p["path"]).read_bytes())["base64"],validate=True)for p in parts)
 need(reconstructed==raw,"whole archive exact reconstruction")
 report=dict(schema="heptatorch.portable-constructor-complete-history-custody.v1",status="PASS_COMPLETE_ORIGINAL_HISTORY_CUSTODY_ONLY",root=str(root),selected_original_directories=selected,member_count=len(census),decoded_file_bytes=sum(x["bytes"]for x in census),ZIP=archive_pin,all_original_inventory_and_physical_identities_stable=True,all_original_CRC_SHA_Git_EOF=True,original_failures_unchanged=True,source_or_model_or_native_executed=False,source_resource_qualification=False,archive_only_limits=dict(CPU=30,wall=45,AS=268435456,nice=19),elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cp,parts=parts,members=census)
 save(out/"INDEX.json",enc(report));signal.alarm(0);print(json.dumps({k:report[k]for k in("status","member_count","decoded_file_bytes","ZIP","elapsed_seconds","cpu_seconds")},sort_keys=True))
if __name__=="__main__":main()
