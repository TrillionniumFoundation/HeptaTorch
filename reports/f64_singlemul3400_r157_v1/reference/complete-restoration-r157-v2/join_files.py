#!/usr/bin/env python3
"""Join previously restored bytes into the complete captured reference tree."""
import argparse,hashlib,json,os,stat,sys
from pathlib import Path,PurePosixPath
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_size<=33554432,"bounded regular file")
 with p.open("rb") as f:b=f.read(s.st_size+1);need(f.read(1)==b"","full EOF")
 q=p.lstat();need((s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)==(q.st_dev,q.st_ino,q.st_size,q.st_mode,q.st_mtime_ns,q.st_ctime_ns) and len(b)==s.st_size,"stable whole read")
 return b
def safe(name):
 p=PurePosixPath(name);need(not p.is_absolute() and ".." not in p.parts and p.as_posix()==name,"literal relative name");return p
def census(root):
 dirs=[];files=[]
 for current,ds,fs in os.walk(root,followlinks=False):
  p=Path(current);need(not p.is_symlink(),"plain directory");dirs.append(str(p.relative_to(root)))
  for n in ds:need(not (p/n).is_symlink(),"no directory links")
  for n in fs:need(not (p/n).is_symlink(),"no file links");files.append(str((p/n).relative_to(root)))
 return sorted(dirs),sorted(files)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--config",type=Path,required=True);p.add_argument("--sha256",required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated data join")
 config=read(a.config);need(pin(config)["sha256"]==a.sha256,"whole configuration");C=json.loads(config)
 need(pin(read(Path(__file__)))==C["copier"],"whole copier")
 mraw=read(Path(C["manifest"]["path"]));need(pin(mraw)==C["manifest"]["pin"],"whole captured manifest");M=json.loads(mraw)
 araw=read(Path(C["archive_report"]["path"]));need(pin(araw)==C["archive_report"]["pin"],"whole actual archive report");A=json.loads(araw)
 need(M["files"]==A["all_files"] and M["file_count"]==A["files"]==60 and M["total_file_bytes"]==A["file_bytes"]==31561800,"all60 complete records")
 need(A["status"]=="PASS_COMPLETE_ORIGINAL_REFERENCE_FILES_ARCHIVED_AND_REREAD" and A["every_original_tar_file_and_mode_reread"] is True and A["complete_original_input_tree_unchanged"] is True,"completed original data copy")
 rows=M["files"];names=[r["path"] for r in rows];need(names==sorted(set(names)),"complete unique file census")
 big=C["big"];need(set(big)=={"actual/actual-provenance/native-reference.json","actual/complete-private-before.json","actual/complete-private-after.json"},"exact three complete payload destinations")
 root=Path(C["small_root"]);small_dirs,small_names=census(root)
 need(set(small_names)==set(names)-set(big) and len(small_names)==57,"all57 complete small files")
 out=Path(C["output"]);need(not out.exists(),"fresh complete tree");out.mkdir(mode=0o700,parents=True);files=out/"files";files.mkdir(mode=0o700)
 for name in M["directories"]:
  rel=safe(name)
  if name!=".":(files/rel).mkdir(mode=0o700,parents=True,exist_ok=True)
 bound={};results=[]
 for row in rows:
  name=row["path"];rel=safe(name);source=Path(big[name]["path"]) if name in big else root/rel
  b=read(source);expected={k:row[k] for k in ("bytes","sha256")};need(pin(b)==expected,"whole original file "+name)
  if name in big:need(pin(b)==big[name]["pin"],"independent payload identity")
  else:need(stat.S_IMODE(source.lstat().st_mode)==row["mode"],"small original file mode")
  target=files/rel
  with target.open("xb") as f:f.write(b)
  os.chmod(target,row["mode"]);need(read(target)==b and stat.S_IMODE(target.lstat().st_mode)==row["mode"],"all restored original bytes and mode")
  bound[str(source)]=pin(b);results.append(dict(path=name,**expected,mode=row["mode"],input=str(source)))
 need(read(files/"actual/complete-private-before.json")==read(files/"actual/complete-private-after.json"),"both whole original custody payloads")
 need(census(files)==(M["directories"],names),"exact captured directory names and all60 files")
 for name,p in bound.items():need(pin(read(Path(name)))==p,"all restored inputs unchanged")
 need(read(a.config)==config and read(Path(C["manifest"]["path"]))==mraw and read(Path(C["archive_report"]["path"]))==araw,"all complete metadata unchanged")
 result={"status":"PASS_COMPLETE_60_CAPTURED_REFERENCE_FILES_RESTORED","files":results,"file_count":60,"total_file_bytes":sum(r["bytes"] for r in rows),"original_manifest":pin(mraw),"actual_archive_report":pin(araw),"complete_original_directory_name_set":M["directories"],"all_original_file_modes_preserved":True,"original_directory_modes_captured":False,"original_directory_modes_not_inferred":True,"new_native_Torch_or_observer_execution":False,"new_private_installation_scan":False}
 report=encode(result)
 with (out/"report.json").open("xb") as f:f.write(report)
 need(read(out/"report.json")==report,"whole report reread")
 print(json.dumps({"status":result["status"],"files":60,"bytes":result["total_file_bytes"],"report":pin(report)},sort_keys=True))
if __name__=="__main__":raise SystemExit(main())
