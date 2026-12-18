import hashlib,io,json,os,stat,time,zipfile
from pathlib import Path
ROOT=Path("/tmp/heptatorch-e891-ai395-successor-source-c10d-v1")
PARENT=Path("/tmp/heptatorch-e891-ai395-parent-source-c10d-v1/report.json")
OUT=Path("/tmp/heptatorch-e891-ai395-source-mode-failure-c10d-v1")
def need(x,m):
 if not x: raise AssertionError(m)
def physical(p):
 s=p.lstat(); return {k:getattr(s,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}
def scan(root):
 need(root.resolve(strict=True)==root and root.is_dir(),"canonical existing source")
 rows={}
 for d,ds,fs in os.walk(root,followlinks=False):
  for name in sorted(ds+fs):
   p=Path(d)/name; s=p.lstat()
   need(not stat.S_ISLNK(s.st_mode),"no links")
   need(stat.S_ISDIR(s.st_mode) or stat.S_ISREG(s.st_mode),"only original dirs/files")
   if stat.S_ISREG(s.st_mode):
    need(s.st_nlink==1,"one original link")
    rows[str(p.relative_to(root))]=physical(p)
 return rows
def read(p,expected):
 need(physical(p)==expected,"before full read")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  s=os.fstat(fd);need(s.st_dev==expected["st_dev"] and s.st_ino==expected["st_ino"],"opened physical identity")
  raw=b""
  while True:
   chunk=os.read(fd,1<<20)
   if not chunk:break
   raw+=chunk
  need(len(raw)==expected["st_size"] and physical(p)==expected,"entire original after read")
 finally:os.close(fd)
 return raw
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
need(not OUT.exists() and OUT.parent.resolve(strict=True)==OUT.parent,"fresh output")
before=scan(ROOT);parent_before=physical(PARENT)
need(stat.S_ISREG(parent_before["st_mode"]) and parent_before["st_nlink"]==1,"regular parent report")
parent=read(PARENT,parent_before)
need(pin(parent)=={"bytes":134669,"sha256":"a5b7ec0b9b4b9407f55944539063ef78a14aaab03048e366ca271de19b79517b"},"actual original77 parent report")
need("parent-composed/aggregate.hepta" in before,"actual failed composition")
OUT.mkdir(mode=0o700)
archive=OUT/"complete-originals.zip"
members=[]
with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6,strict_timestamps=False) as z:
 for name,row in sorted(before.items()):
  raw=read(ROOT/name,row)
  if name=="parent-composed/aggregate.hepta":
   need(pin(raw)=={"bytes":11522765,"sha256":"a7d96720b8d61387df347ca8c3508c64512d99fe0d51430f5ed802adddf595a1"},"whole a7 composition bytes")
   need(stat.S_IMODE(row["st_mode"])==0o600,"retain actual refusing mode")
  arcname="failed-source-tree/"+name
  info=zipfile.ZipInfo(arcname);info.create_system=3;info.external_attr=row["st_mode"]<<16;info.compress_type=zipfile.ZIP_DEFLATED
  z.writestr(info,raw);members.append({"archive_path":arcname,"original_path":str(ROOT/name),"original":row,**pin(raw)})
 info=zipfile.ZipInfo("actual-parent77-report.json");info.create_system=3;info.external_attr=parent_before["st_mode"]<<16;info.compress_type=zipfile.ZIP_DEFLATED
 z.writestr(info,parent);members.append({"archive_path":info.filename,"original_path":str(PARENT),"original":parent_before,**pin(parent)})
need(before==scan(ROOT) and parent_before==physical(PARENT),"all original files unchanged")
with zipfile.ZipFile(archive,"r") as z:
 need(z.namelist()==[r["archive_path"] for r in members],"entire archive member population")
 for r in members:
  info=z.getinfo(r["archive_path"]);raw=z.read(info)
  need(pin(raw)=={k:r[k] for k in ("bytes","sha256")},"full CRC EOF SHA")
  need(info.external_attr>>16==r["original"]["st_mode"],"preserved actual member mode")
archive_raw=archive.read_bytes()
report={"schema":"heptatorch.ai395.e891.original-mode-failure-custody.v1","status":"PASS_COMPLETE_ORIGINAL_FAILURE_BYTES_PRESERVED_ONLY","failed_job":"1a28878d795-774e-4d1f","failed_exit_code":1,"original_failure":"AssertionError: exact file mode","original_failure_mode_decimal":384,"archive":{"path":str(archive),**pin(archive_raw)},"members":members,"complete_source_tree_file_count":len(before),"raw_source_bytes":sum(r["st_size"] for r in before.values()),"all_original_source_files_physically_unchanged":True,"member_mode_not_normalized":True,"compiler_executed":False,"native_application_executed":False,"Torch_executed":False,"source_success_claimed":False}
raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
with (OUT/"report.json").open("xb") as f:f.write(raw)
print(json.dumps({"status":report["status"],"archive":report["archive"],"report":{"path":str(OUT/"report.json"),**pin(raw)},"source_files":len(before),"all_originals_unchanged":True},sort_keys=True),flush=True)
