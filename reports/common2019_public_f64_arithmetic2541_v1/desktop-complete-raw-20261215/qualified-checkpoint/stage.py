import hashlib,json,lzma,os,stat,sys
from pathlib import Path
p=json.loads(sys.stdin.read());assert sys.orig_argv[-1]==p["code"]
root=Path("/home/qian-qi/heptatorch-1b03-public2541-qualified-publication-v1");root.mkdir(exist_ok=False)
(root/"stage.py").write_text(p["code"])
def need(v,m):
 if not v:raise ValueError(m)
def ident(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha1":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def read(path):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular independent source")
 b=path.read_bytes();z=path.lstat();need(all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"))and len(b)==a.st_size,"stable entire source");return b
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
need(os.statvfs(root).f_bavail*os.statvfs(root).f_frsize>1073741824,"one GiB explicit output budget")
files=[];inspected={}
for row in p["files"]:
 raw=read(row["source"]);pin=ident(raw);need(pin["sha256"]==row["sha256"],"exact complete result")
 dest=root/row["name"]
 if row.get("compress"):
  data=lzma.compress(raw,format=lzma.FORMAT_XZ,preset=6)
  need(lzma.decompress(data)==raw,"whole result compression inverse")
 else:data=raw
 dest.write_bytes(data);need(read(dest)==data and read(row["source"])==raw,"full written output and unchanged input")
 files.append(dict(path=row["name"],source=row["source"],original=pin,encoded=ident(data),compression="xz"if row.get("compress")else"none"))
 if row["name"]=="complete-qualified-report.json.xz":
  report=json.loads(raw);inspected["top_keys"]=list(report)
  inspected["top_primitives"]={k:v for k,v in report.items()if isinstance(v,(bool,int,float,str))or v is None}
  inspected["nested_top_keys"]={k:list(v)for k,v in report.items()if isinstance(v,dict)}
  for k,v in report.items():
   if isinstance(v,dict):inspected[k+"_primitives"]={a:b for a,b in v.items()if isinstance(b,(bool,int,float,str))or b is None}
for name,text in p["receipts"].items():
 raw=text.encode();(root/name).write_bytes(raw);files.append(dict(path=name,source="literal full original H SDK response",original=ident(raw),encoded=ident(raw),compression="none"))
save(root/"report-shape.json",inspected)
out=dict(status="PASS_COMPLETE_UNMODIFIED_RESULT_PUBLICATION_STAGE",files=files,original_report_status=inspected["top_primitives"].get("status"),full_source_files_unchanged=True,native_rerun=False,torch_rerun=False,old_failed_attempt_relabelled=False,archive_remote_readback_pending=True)
save(root/"manifest.json",out)
print(json.dumps(dict(status=out["status"],files=len(files),encoded_bytes=sum(x["encoded"]["bytes"]for x in files),manifest=ident(read(root/"manifest.json")),report_shape=ident(read(root/"report-shape.json")),root=str(root)),sort_keys=True))
