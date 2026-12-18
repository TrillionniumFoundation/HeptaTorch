#!/usr/bin/env python3
"""Preserve complete failed cold output, finite diagnostics and the two full source reports."""
import hashlib,json,os,stat,sys,zipfile,time,traceback
from pathlib import Path
OUT=Path("/tmp/heptatorch-final3485-entry-coldA-complete-preservation-c10d-v1")
ROOTS={
 "failed-cold":Path("/tmp/heptatorch-final3485-entry-python31216-cold-A-c10d-v1"),
 "remaining-diagnostic":Path("/tmp/heptatorch-final3485-entry-coldA-remaining-diagnostic-c10d-v1"),
 "borrow-causal-diagnostic":Path("/tmp/heptatorch-final3485-entry-unit22-borrow-causal-c10d-v1"),
}
EXTRA={
 "failed-cold.attempt-failure.json":Path("/tmp/heptatorch-final3485-entry-python31216-cold-A-c10d-v1.attempt-failure.json"),
 "actual-source-prepare-report.json":Path("/tmp/heptatorch-final3485-entry-python31216-complete-source-c10d-v1/report.json"),
 "actual-source-independent-verify-report.json":Path("/tmp/heptatorch-final3485-entry-python31216-independent-verify-c10d-v1.json"),
}
FIXED={
 "actual-source-prepare-report.json":(97895377,"4760ba497162b62b769a7ed5fecd5c2c6c2f1fc4321674edb19e70bcb4c4dfa8"),
 "actual-source-independent-verify-report.json":(128632633,"c8f7ebddea8e6b369888d5bb6599e0c5984d30fc0cfd20ab2b3be7fdd16cad9d"),
}
FIELDS=("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")
def need(ok,label):
 if not ok:raise AssertionError(label)
def meta(path):return {k:getattr(path.lstat(),k) for k in FIELDS}
def digest(path):
 h=hashlib.sha256();n=0
 with path.open("rb") as f:
  while True:
   b=f.read(1<<20)
   if not b:break
   h.update(b);n+=len(b)
 return n,h.hexdigest()
def save(path,value):
 raw=(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
 with path.open("xb") as f:f.write(raw)
 return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def inventory():
 rows={}
 for label,root in ROOTS.items():
  need(root.resolve(strict=True)==root and root.is_dir(),"complete original output tree")
  for p in [root]+sorted(root.rglob("*")):
   a=meta(p);need(not p.is_symlink(),"no original symlink")
   name=label+("/"+str(p.relative_to(root)) if p!=root else "")
   if stat.S_ISDIR(a["st_mode"]):kind="directory"
   else:need(stat.S_ISREG(a["st_mode"]) and a["st_nlink"]==1,"regular independent original file");kind="file"
   rows[name]={"source_path":str(p),"type":kind,"physical":a,"mode":stat.S_IMODE(a["st_mode"])}
 for name,p in EXTRA.items():
  a=meta(p);need(p.resolve(strict=True)==p and stat.S_ISREG(a["st_mode"]) and a["st_nlink"]==1,"exact independent extra original")
  rows[name]={"source_path":str(p),"type":"file","physical":a,"mode":stat.S_IMODE(a["st_mode"])}
 return rows
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated preservation")
 need(not OUT.exists(),"fresh archive directory");old=os.umask(0o022);OUT.mkdir()
 with (OUT/"executed.py").open("xb") as f:f.write(Path(__file__).read_bytes())
 try:
  before=inventory();archive=OUT/"complete-originals.zip";total=0
  with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
   for name,row in before.items():
    source=Path(row["source_path"]);info=zipfile.ZipInfo(name+("/" if row["type"]=="directory" else ""));info.create_system=3;info.external_attr=((stat.S_IFDIR if row["type"]=="directory" else stat.S_IFREG)|row["mode"])<<16
    if row["type"]=="directory":z.writestr(info,b"");continue
    info.compress_type=zipfile.ZIP_DEFLATED;h=hashlib.sha256();size=0
    with source.open("rb") as f,z.open(info,"w",force_zip64=True) as w:
     while True:
      b=f.read(1<<20)
      if not b:break
      w.write(b);h.update(b);size+=len(b)
    need(meta(source)==row["physical"] and size==row["physical"]["st_size"],"complete original member stable")
    row["bytes"]=size;row["sha256"]=h.hexdigest();total+=size
    if name in FIXED:need((size,h.hexdigest())==FIXED[name],"complete actual source report exact pin")
  after=inventory();need(set(before)==set(after),"complete original tree membership unchanged")
  for name,row in before.items():
   need(all(row[k]==after[name][k] for k in ("source_path","type","physical","mode")),"all original metadata unchanged")
   if row["type"]=="file":need(digest(Path(row["source_path"]))==(row["bytes"],row["sha256"]),"all original bytes unchanged")
  with zipfile.ZipFile(archive) as z:
   need(z.namelist()==[n+("/" if r["type"]=="directory" else "") for n,r in before.items()],"exact complete archive member order")
   for name,row in before.items():
    entry=name+("/" if row["type"]=="directory" else "");i=z.getinfo(entry)
    need((i.external_attr>>16)&0o777==row["mode"],"original member mode")
    h=hashlib.sha256();size=0
    with z.open(entry) as f:
     while True:
      b=f.read(1<<20)
      if not b:break
      h.update(b);size+=len(b)
    if row["type"]=="file":need((size,h.hexdigest())==(row["bytes"],row["sha256"]),"full member decode CRC EOF SHA")
    else:need(size==0,"empty directory member")
  n,h=digest(archive)
  result={"schema":"heptatorch.entry3485.failed-cold.complete-preservation.v1","status":"PASS_COMPLETE_FAILED_COLD_AND_FINITE_DIAGNOSTIC_ORIGINALS_READBACK_ONLY","archive":{"path":str(archive),"bytes":n,"sha256":h},"members":before,"files":sum(r["type"]=="file" for r in before.values()),"directories":sum(r["type"]=="directory" for r in before.values()),"raw_file_bytes":total,"actual_source_report_pins":FIXED,"all_original_bytes_and_physical_metadata_unchanged":True,"all_members_whole_crc_eof_and_sha_verified":True,"full_external_source_input_tree_archived":False,"historical_cold_failure_remains_failure":True,"native_compiler_or_application_executed_by_archiver":False,"cold_or_numeric_qualification_transferred":False}
  save(OUT/"report.json",result)
  print(json.dumps({"status":result["status"],"archive":result["archive"],"files":result["files"],"raw_file_bytes":total},sort_keys=True),flush=True)
 except BaseException:
  save(OUT/"failure.json",{"status":"FAIL_ARCHIVE_PRESERVATION","traceback":traceback.format_exc()});raise
 finally:os.umask(old)
if __name__=="__main__":main()
