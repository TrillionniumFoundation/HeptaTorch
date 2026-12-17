#!/usr/bin/env python3
import sys
AUDIT={"process_attempts":0,"original_path_reads":0}
FORBIDDEN=set()
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty") or event.startswith(("os.exec","os.spawn")):
  AUDIT["process_attempts"]+=1;raise RuntimeError(event)
 if event=="import" and args[0].split(".")[0]=="torch":raise RuntimeError("Torch forbidden")
 if event=="open" and isinstance(args[0],str) and args[0] in FORBIDDEN:
  AUDIT["original_path_reads"]+=1;raise RuntimeError("original input forbidden")
sys.addaudithook(audit)
import argparse,hashlib,json,os,pathlib,stat,zipfile
def need(v,m):
 if not v:raise ValueError(m)
def hp(p):
 p=pathlib.Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"regular file")
 with p.open("rb") as f:h=hashlib.file_digest(f,"sha256").hexdigest()
 b=p.lstat();keys=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
 need([getattr(a,k) for k in keys]==[getattr(b,k) for k in keys],"stable whole file")
 return dict(bytes=a.st_size,sha256=h,mode=stat.S_IMODE(a.st_mode),identity=[getattr(a,k) for k in keys])
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument("--package",type=pathlib.Path,required=True);p.add_argument("--output",type=pathlib.Path,required=True)
 a=p.parse_args();M=a.package/"manifest.json";m=json.loads(M.read_bytes());A=a.package/"complete.zip"
 need(m["schema"]=="heptatorch.fixed32.complete-reference-originals.v1","manifest schema")
 need({k:hp(A)[k] for k in ("bytes","sha256")}==m["archive"],"complete archive bytes")
 rows=m["files"];need(len(rows)==m["total_files"] and len(set(r["member"] for r in rows))==len(rows),"all-only unique members")
 need(len(set(r["path"] for r in rows))==len(rows),"one member per physical path")
 FORBIDDEN.update(r["path"] for r in rows)
 a.output.mkdir()
 with zipfile.ZipFile(A) as z:
  need(len(z.infolist())==len(rows) and set(z.namelist())=={r["member"] for r in rows},"complete ZIP census")
  for r in rows:
   rel=pathlib.PurePosixPath(r["member"]);need(not rel.is_absolute() and ".." not in rel.parts,"safe member")
   zi=z.getinfo(r["member"]);need(zi.file_size==r["bytes"] and stat.S_IMODE(zi.external_attr>>16)==r["mode"],"complete member bytes/mode")
   q=a.output/rel;q.parent.mkdir(parents=True,exist_ok=True);h=hashlib.sha256();n=0
   with z.open(zi) as src,q.open("xb") as out:
    while b:=src.read(1048576):out.write(b);h.update(b);n+=len(b)
   need(n==r["bytes"] and h.hexdigest()==r["sha256"],"complete member SHA")
   os.chmod(q,r["mode"]);got=hp(q)
   need(all(got[k]==r[k] for k in ("bytes","sha256","mode")),"restored complete bytes/mode")
 for rel,mode in sorted(m["directories"].items(),key=lambda x:-len(pathlib.PurePosixPath(x[0]).parts)):
  q=a.output/rel;q.mkdir(parents=True,exist_ok=True);os.chmod(q,mode)
 need({q.relative_to(a.output).as_posix() for q in a.output.rglob("*") if q.is_file()}=={r["member"] for r in rows},"restored exact file census")
 report=dict(status="PASS_COMPLETE_REFERENCE_ARCHIVE_INDEPENDENT_RESTORE",files=len(rows),bytes=m["total_bytes"],directories=len(m["directories"]),
 archive=m["archive"],manifest={k:hp(M)[k] for k in ("bytes","sha256")},all_original_file_directory_modes=True,
 audit=AUDIT,Torch_executed=False,native_executed=False,private_installation_reexecuted=False,
 scope="whole completed reference tree; exact source11, original oracle3 and declared provenance inputs; complete installation inventories, not a second full private installation")
 dest=a.output.parent/"restore-report.json"
 with dest.open("xb") as f:f.write((json.dumps(report,sort_keys=True,indent=2)+"\n").encode())
 print(json.dumps(report),flush=True)
if __name__=="__main__":main()
