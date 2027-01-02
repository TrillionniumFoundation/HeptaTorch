import hashlib,json,os,stat,resource,signal
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
source=Path("/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/actual-lawful-prefix1-v1")
out=source.parent/"capture-custody-physical-diagnostic-v1";out.mkdir()
fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
rows=[]
for p in sorted(source.rglob("*")):
 s=p.lstat()
 if stat.S_ISDIR(s.st_mode):continue
 if stat.S_ISLNK(s.st_mode):raw=os.readlink(p).encode()
 else:
  assert stat.S_ISREG(s.st_mode)
  raw=p.read_bytes()
 t=p.lstat()
 row={"path":p.relative_to(source).as_posix(),"kind":"symlink"if stat.S_ISLNK(s.st_mode)else"regular","bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"before":{n:str(getattr(s,n))for n in fields+("st_atime_ns",)},"after":{n:str(getattr(t,n))for n in fields+("st_atime_ns",)},"meaningful_identity_equal":all(getattr(s,n)==getattr(t,n)for n in fields),"whole_stat_tuple_equal":s==t}
 rows.append(row)
r={"schema":"heptatorch.lowp-contiguous.capture-file-read-identity-diagnostic.v1","source":str(source),"files":rows,"all_content_identity_fields_unchanged":all(x["meaningful_identity_equal"]for x in rows),"atime_changes":[x["path"]for x in rows if x["before"]["st_atime_ns"]!=x["after"]["st_atime_ns"]],"all_symlinks":[x["path"]for x in rows if x["kind"]=="symlink"],"native_or_VM_execution":False}
b=(json.dumps(r,sort_keys=True,indent=2)+"\n").encode();p=out/"REPORT.json";p.write_bytes(b);assert p.read_bytes()==b
print(json.dumps({"path":str(p),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"files":len(rows),"stable":r["all_content_identity_fields_unchanged"],"atime_changes":r["atime_changes"],"symlinks":r["all_symlinks"]}))
