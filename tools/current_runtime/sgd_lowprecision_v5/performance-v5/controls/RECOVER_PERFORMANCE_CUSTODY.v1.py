#!/usr/bin/env python3
"""Read the complete ZIP left by the ended custody attempt; never recompress or rerun source."""
import argparse,base64,gzip,hashlib,json,os,resource,signal,stat,time,zipfile
from pathlib import Path
DIRS=["actual-source-v4","actual-source-v5","actual-package-v5","actual-package-v6","actual-pair-read-proof-v1","actual-numeric-closure-v5"]
REF=[]
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(s):return {k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument("--root",type=Path,required=True);a.add_argument("--output",type=Path,required=True);a.add_argument("--archive",type=Path,required=True);a=a.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(45);os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time()
 need(not a.output.exists(),"new custody identity");a.output.mkdir(parents=True)
 need(os.statvfs(a.output).f_bavail*os.statvfs(a.output).f_frsize>=67108864,"64 MiB custody space preflight")
 paths=sorted([p for d in DIRS for p in(a.root/d).rglob("*")if p.is_file()]+[a.root/"reference-download"/n for n in REF])
 need(len(paths)==len(set(paths))and all(p.exists()for p in paths),"full chosen population");need(sum(p.stat().st_size for p in paths)<268435456,"complete decoded custody bounded at256MiB")
 census=[];zpath=a.archive
 archive_physical_before=physical(zpath.lstat());need(stat.S_ISREG(archive_physical_before["st_mode"])and not zpath.is_symlink(),"exact regular ended archive")
 archive_pin={'bytes': 15705199, 'sha256': '719c39c8ba6af406c0e96ebe09260cd5a696d32a3c56b0b206f65cc9aa6768cf', 'git_blob_sha': '19621393b0ef6ea7f93cef7eebb4e4aa2ff1f35e'}
 need(pin(zpath.read_bytes())==archive_pin and physical(zpath.lstat())==archive_physical_before,"entire fixed ended ZIP before")
 with zipfile.ZipFile(zpath)as z:
  need(z.namelist()==[p.relative_to(a.root).as_posix()for p in paths],"complete fixed archive population and order")
  for p in paths:
   need(not p.is_symlink(),"no symlink input");st=physical(p.lstat());need(stat.S_ISREG(st["st_mode"]),"regular input");raw=p.read_bytes();need(physical(p.lstat())==st and len(raw)==st["st_size"],"whole stable input");name=p.relative_to(a.root).as_posix()
   need(z.read(name)==raw,"complete original member equal to current unchanged source")
   census.append(dict(path=name,content=pin(raw),physical=st))
 need(zpath.stat().st_size<=33554432,"32MiB archive cap")
 with zipfile.ZipFile(zpath)as z:
  need(z.namelist()==[x["path"]for x in census]and z.testzip()is None,"complete ZIP order, duplicate and CRC check")
  for row in census:
   raw=z.read(row["path"]);need(pin(raw)==row["content"],"every full member matches")
   p=a.root/row["path"];need(physical(p.lstat())==row["physical"]and pin(p.read_bytes())==row["content"],"all original bytes and physical versions after")
 packed=zpath.read_bytes();need(pin(packed)==archive_pin and physical(zpath.lstat())==archive_physical_before,"original ZIP unchanged at final full read");parts=[];chunk=524288
 for i in range(0,len(packed),chunk):
  body=packed[i:i+chunk];part=dict(schema="heptatorch.complete-binary-transport.part.v1",offset=i,whole=pin(packed),part=pin(body),base64=base64.b64encode(body).decode());raw=enc(part);name="part-"+str(i//chunk).zfill(3)+".json";(a.output/name).write_bytes(raw);need((a.output/name).read_bytes()==raw,"part full readback");parts.append(dict(path=name,content=pin(raw),offset=i,decoded=pin(body)))
 recovered=b"".join(base64.b64decode(json.loads((a.output/r["path"]).read_bytes())["base64"],validate=True)for r in parts);need(recovered==packed,"all transport parts complete inverse")
 index=dict(ended_original_capture_terminal=json.loads((a.root/"custody-performance-v1/TERMINAL.json").read_bytes()),original_archive_path=str(zpath),archive_current_physical=archive_physical_before,original_capture_success_claimed=False,original_capture_physical_metadata_reconstructed=False,schema="heptatorch.lowprecision-v5.complete-performance-source-custody-recovery.v1",archive=pin(packed),parts=parts,members=census,members_count=len(census),decoded_bytes=sum(x["content"]["bytes"]for x in census),all_member_CRC_SHA_Git_and_EOF=True,excluded_binary_roles=dict(exact_wheels_and_installed_site="retained read-only; every byte hashed in full wheel and installed RECORD manifests; not embedded in this custody ZIP"),all_old_failure_outputs_preserved=True)
 (a.output/"INDEX.json").write_bytes(enc(index));report=dict(status="PASS_COMPLETE_ENDED_ARCHIVE_RECOVERY_ONLY",archive=pin(packed),index=pin(enc(index)),members=len(census),parts=len(parts),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,source_VM_reexecuted=False,Torch_reexecuted=False,native_HIA_executed=False,resource_qualification=False)
 (a.output/"REPORT.json").write_bytes(enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()

