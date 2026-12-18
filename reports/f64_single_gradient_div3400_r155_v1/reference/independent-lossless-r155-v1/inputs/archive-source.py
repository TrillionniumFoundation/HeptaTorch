#!/usr/bin/env python3
"""Archive complete, already-finished div80 reference files; no reference/runtime execution."""
import argparse,base64,gzip,hashlib,io,json,os,stat,sys,tarfile
from pathlib import Path
AUDIT={"process_attempts":0,"network_attempts":0,"Torch_import_attempts":0}
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
  AUDIT["process_attempts"]+=1;raise RuntimeError("data-only archive cannot start any process")
 if event.startswith("socket."):
  AUDIT["network_attempts"]+=1;raise RuntimeError("data-only archive cannot use a network")
 if event=="import" and (args[0]=="torch" or args[0].startswith("torch.")):
  AUDIT["Torch_import_attempts"]+=1;raise RuntimeError("data-only archive cannot load Torch")
sys.addaudithook(audit)
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def encode(obj):return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def identity(st):return [st.st_dev,st.st_ino,st.st_mode,st.st_nlink,st.st_size,st.st_mtime_ns,st.st_ctime_ns]
def read(path):
 path=Path(path);before=path.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"ordinary nonlinked source "+str(path))
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,"rb") as file:
  need(identity(before)==identity(os.fstat(file.fileno())),"same opened source inode")
  raw=file.read();after=os.fstat(file.fileno())
 need(identity(before)==identity(after)==identity(path.lstat()) and len(raw)==before.st_size,"complete stable source bytes")
 return raw,{"mode":stat.S_IMODE(before.st_mode),"identity":identity(before),**pin(raw)}
def census(root):
 rows={};directories={}
 for p in sorted(root.rglob("*")):
  relative=p.relative_to(root).as_posix();need(relative and ".." not in relative.split("/"),"bounded relative archive path")
  st=p.lstat();need(not stat.S_ISLNK(st.st_mode),"no source symlink")
  if stat.S_ISDIR(st.st_mode):directories[relative]={"mode":stat.S_IMODE(st.st_mode)}
  else:
   need(stat.S_ISREG(st.st_mode) and st.st_nlink==1,"only regular original artifacts")
   _,rows[relative]=read(p)
 need(0<len(rows)<=1024 and sum(r["bytes"] for r in rows.values())<=128*1024*1024,"bounded completed reference archive")
 return rows,directories
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--config",type=Path,required=True);p.add_argument("--config-sha256",required=True);a=p.parse_args()
 cfgraw,_=read(a.config);need(pin(cfgraw)["sha256"]==a.config_sha256,"entire frozen data-copy configuration");cfg=json.loads(cfgraw)
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated ordinary pure data process")
 root=Path(cfg["source_root"]);out=Path(cfg["output_root"])
 need(root==root.resolve(strict=True) and root.is_dir() and out.parent==root.parent and root!=out and not out.exists(),"one original completed root and new sibling archive")
 source_rows,dirs=census(root);out.mkdir(mode=0o700)
 for relative,wanted in cfg["expected_files"].items():
  need(relative in source_rows and {k:source_rows[relative][k] for k in ("bytes","sha256")}==wanted,"whole original selected pin "+relative)
 source_names={p[len("source/"):] for p in source_rows if p.startswith("source/")}
 need(source_names==set(cfg["expected_source_files"]),"entire exact34 original source package")
 for name,wanted in cfg["expected_source_files"].items():need({k:source_rows["source/"+name][k] for k in ("bytes","sha256")}==wanted,"whole source capsule "+name)
 outer_raw,_=read(root/"actual/report.json");outer=json.loads(outer_raw)
 need(outer["status"]=="PASS_COMPLETE_FIXED_TORCH80_F64_DIVISION_AND_FULL_CUSTODY" and outer["cases"]==80 and outer["error"] is None,"completed original reference report")
 need(outer["process"]["exit_code"]==0 and outer["process"]["stdout_EOF"] and outer["process"]["stderr_EOF"] and not outer["process"]["forced_cleanup"] and outer["process"]["cleanup_errors"]==[],"original complete child outcome")
 archive=out/"complete-reference.tar.gz"
 with archive.open("xb") as destination:
  with gzip.GzipFile(fileobj=destination,mode="wb",filename="",mtime=0,compresslevel=9) as compressed:
   with tarfile.open(fileobj=compressed,mode="w|",format=tarfile.PAX_FORMAT) as tar:
    for relative,row in source_rows.items():
     raw,current=read(root/relative);need(current==row,"every archive source unchanged")
     info=tarfile.TarInfo(relative);info.size=len(raw);info.mode=row["mode"];info.uid=info.gid=0;info.uname=info.gname="";info.mtime=0
     tar.addfile(info,io.BytesIO(raw))
 archive_raw,archive_info=read(archive)
 with tarfile.open(fileobj=io.BytesIO(archive_raw),mode="r:gz") as tar:
  members=tar.getmembers();need(len(members)==len(source_rows) and len({m.name for m in members})==len(members),"entire exact tar census")
  for member in members:
   need(member.isfile() and member.name in source_rows,"regular bounded archive member");raw=tar.extractfile(member).read();row=source_rows[member.name]
   need(pin(raw)=={k:row[k] for k in ("bytes","sha256")} and member.mode==row["mode"],"entire tar bytes and mode "+member.name)
 manifest={"schema":"heptatorch.div80-complete-reference-archive-manifest.r155.v1","source_root":str(root),"files":source_rows,"directories":dirs,"file_count":len(source_rows),"payload_bytes":sum(r["bytes"] for r in source_rows.values()),"original_job_id":cfg["original_job_id"],"all_files_reread":True}
 manifest_raw=encode(manifest);(out/"manifest.json").write_bytes(manifest_raw)
 exported={}
 selected={"manifest.json":manifest_raw,"numeric-reference.json":read(root/"actual/actual-provenance/native-reference.json")[0],"worker-report.json":read(root/"actual/actual-provenance/singlediv80-report.json")[0],"outer-report.json":outer_raw}
 for name,raw in selected.items():
  zipped=gzip.compress(raw,compresslevel=9,mtime=0);need(gzip.decompress(zipped)==raw,"full lossless gzip inverse");(out/(name+".gz")).write_bytes(zipped);exported[name]={"raw":pin(raw),"gzip":pin(zipped),"path":str(out/(name+".gz"))}
 final,final_dirs=census(root);need(final==source_rows and final_dirs==dirs,"all original files and directory census unchanged")
 need(AUDIT=={"process_attempts":0,"network_attempts":0,"Torch_import_attempts":0} and "torch" not in sys.modules,"strict data-only copy")
 report={"schema":"heptatorch.div80-data-only-complete-reference-archive.r155.v1","status":"PASS_COMPLETE_ORIGINAL_REFERENCE_BYTES_ARCHIVED","source_root":str(root),"output_root":str(out),"configuration":pin(cfgraw),"original_job_id":cfg["original_job_id"],"original_job_reexecuted":False,"reference_or_native_executed":False,"manifest":pin(manifest_raw),"archive":pin(archive_raw),"file_count":manifest["file_count"],"payload_bytes":manifest["payload_bytes"],"all_original_source_and_result_files_unchanged":True,"all_tar_members_bytes_and_modes_reread":True,"exports":exported,"audit":AUDIT}
 report_raw=encode(report);(out/"report.json").write_bytes(report_raw)
 print(json.dumps({"status":report["status"],"report":pin(report_raw),"manifest":pin(manifest_raw),"archive":pin(archive_raw),"files":report["file_count"],"bytes":report["payload_bytes"],"exports":exported,"audit":AUDIT},sort_keys=True),flush=True)
if __name__=="__main__":main()
