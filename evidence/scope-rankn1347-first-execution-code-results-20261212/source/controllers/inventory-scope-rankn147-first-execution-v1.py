#!/usr/bin/env python3
"""Inventory only completed rankN execution evidence; never execute a qualifier."""
from pathlib import Path,PurePosixPath
import base64,hashlib,json,os,stat,sys,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs"
PUB=B/"publication-scope-rankn147-first-execution-evidence-v1"
HANDOFF=C/"rankn1347-first-execution-evidence-scope-handoff-v1.json"
HANDOFF_SHA="00dd68bacc28412bd4067f062894c407912d722162e5860f5c932f458d1a6cea"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def stable(p):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"single regular original "+str(p))
 for q in(p,*p.parents):need(not q.is_symlink(),"no source symlink")
 b=p.read_bytes();z=p.lstat();f=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(f(s)==f(z)and len(b)==s.st_size,"stable whole original");return b,stat.S_IMODE(s.st_mode)
def describe(p):
 b,m=stable(p);return dict(path=str(p),bytes=len(b),mode=m,sha256=sha(b),git_blob_sha1=git(b))
def checked(p,row):
 b,m=stable(p);need(len(b)==row["bytes"]and sha(b)==row["sha256"]and git(b)==row["git_blob_sha1"]and m==row["mode"],"complete byte/mode identity "+str(p));return b
def write(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(mode);need(stable(p)==(b,mode),"actual written bytes and mode")
def copy(src,dst):
 b,m=stable(src);write(dst,b,m)
def restored_path(p):
 p=Path(p);need(p.is_absolute()and str(p)==str(PurePosixPath(str(p)))and ".."not in p.parts,"canonical physical original")
 return "rootfs/"+str(p).lstrip("/")
def transport(source,dest,compressed=False):
 raw,_=stable(source);data=zlib.compress(raw,9)if compressed else raw
 if compressed:need(zlib.decompress(data)==raw,"complete zlib roundtrip")
 dest.mkdir(parents=True);chunks=[]
 for ordinal,offset in enumerate(range(0,len(data),45000)):
  block=data[offset:offset+45000];encoded=base64.b64encode(block);path=dest/("chunk-"+str(ordinal).zfill(4)+".txt");write(path,encoded)
  need(base64.b64decode(encoded,validate=True)==block,"complete chunk roundtrip")
  chunks.append(dict(index=ordinal,path=str(path),offset=offset,raw_bytes=len(block),raw_sha256=sha(block),base64_bytes=len(encoded),base64_sha256=sha(encoded)))
 index=dict(schema="heptatorch.scope.zlib9-base64-text.v1"if compressed else"heptatorch.scope.immutable-blob-base64.v1",
  original=dict(path=str(source),bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw)),
  transport=dict(compression="zlib9"if compressed else"none",bytes=len(data),sha256=sha(data),chunk_raw_bytes=45000,chunk_count=len(chunks)),chunks=chunks)
 ip=dest/"index.json";write(ip,js(index));return dict(path=str(ip),bytes=ip.stat().st_size,sha256=sha(ip.read_bytes()),original=index["original"],chunk_count=len(chunks))

def all_json(value):
 yield value
 if isinstance(value,dict):
  for item in value.values():yield from all_json(item)
 elif isinstance(value,list):
  for item in value:yield from all_json(item)
 elif isinstance(value,str)and value.lstrip().startswith(("{","[")):
  try:inner=json.loads(value)
  except (ValueError,TypeError):return
  if inner!=value:yield from all_json(inner)
def main():
 O=PUB/"inventory-v1";O.mkdir(parents=True,exist_ok=False)
 hraw,_=stable(HANDOFF);need(sha(hraw)==HANDOFF_SHA,"complete original handoff");h=json.loads(hraw)
 files={};census={};stats={};reports=[];authorities=[]
 def add(p,pin=None):
  row=describe(p);need(pin is None or row["sha256"]==pin,"fixed original "+str(p))
  need(row["path"]not in files or files[row["path"]]==row,"one original byte identity");files[row["path"]]=row;return row
 def scan(root):
  root=Path(root);need(root.is_absolute()and root.is_dir()and not root.is_symlink(),"whole original directory")
  found=[]
  for p in sorted(root.rglob("*")):
   st=p.lstat();need(not stat.S_ISLNK(st.st_mode),"no symlink original")
   if stat.S_ISDIR(st.st_mode):continue
   need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"ordinary single-link member")
   row=add(p);found.append(str(p))
  need(len(found)==len(set(found)),"unique source census");census[str(root)]=found
  stats[str(root)]=dict(files=len(found),bytes=sum(files[p]["bytes"]for p in found),xz_files=sum(p.endswith(".xz")for p in found))
 roots=list(h["production_directories"])+list(h["reference_source_directories"])+[r["root"]for r in h["execution_roots"]+h["model_roots"]+h["reference_roots"]]+[h["negative_plan_root"]]
 need(len(roots)==len(set(roots)),"unique frozen roots")
 for root in roots:
  scan(root);print(json.dumps(dict(stage="inventoried-complete-original-root",root=root,**stats[root])),flush=True)
 for group in ("execution_roots","model_roots"):
  for row in h[group]:
   r=add(row["report"]["path"],row["report"]["sha256"]);report=json.loads(stable(r["path"])[0])
   reports.append(dict(group=group,root=row["root"],job_id=row["job_id"],file=r,report=report))
   a=add(row["authority"]["path"],row["authority"]["sha256"]);raw,_=stable(a["path"]);authority=json.loads(raw)
   states=[v for v in all_json(authority)if isinstance(v,dict)and v.get("state")=="succeeded"and v.get("exit_code")==0 and v.get("output_complete")is True and v.get("output_durable")is True]
   need(states and row["job_id"]in raw.decode(),"actual successful complete durable authority")
   stream_sets=[v for v in all_json(authority)if isinstance(v,dict)and isinstance(v.get("stdout"),dict)and isinstance(v.get("stderr"),dict)and v["stdout"].get("eof")is True and v["stderr"].get("eof")is True]
   need(stream_sets,"actual complete stdout/stderr EOF")
   authorities.append(dict(group=group,job_id=row["job_id"],file=a,state="succeeded",exit_code=0,full_EOF=True,output_durable=True,original_tool_text_not_rewritten=True))
 for row in h["reference_roots"]:
  add(Path(row["root"])/"report.json",row["report_sha256"])
  matches=[p for p in census[row["root"]]if files[p]["sha256"]==row["observations_sha256"]];need(len(matches)==1,"one complete frozen reference observations")
  contract=[p for root in h["reference_source_directories"]for p in census[root]if files[p]["sha256"]==row["contract_sha256"]];need(len(contract)==1,"complete frozen reference contract")
 for row in h["source_files"]:add(row["path"],row["sha256"])
 add(h["checkpoint"]["path"],h["checkpoint"]["sha256"]);add(HANDOFF,HANDOFF_SHA);add(Path(__file__))
 for root,paths in census.items():need({str(p)for p in Path(root).rglob("*")if p.is_file()}==set(paths),"unchanged complete original root")
 source_refs={}
 for p,row in files.items():
  if p.endswith(".py"):
   raw,_=stable(p)
   try:txt=raw.decode("utf-8")
   except UnicodeDecodeError:continue
   if str(B)in txt:source_refs[p]=dict(bytes=row["bytes"],sha256=row["sha256"])
 unique={}
 for row in files.values():
  v=dict(bytes=row["bytes"],git_blob_sha1=row["git_blob_sha1"]);need(row["sha256"]not in unique or unique[row["sha256"]]==v,"unique CAS identity");unique[row["sha256"]]=v
 inventory=dict(schema="heptatorch.scope.rankn-first-execution.original-inventory.v1",handoff=describe(HANDOFF),candidate=h["candidate"],roots=census,root_stats=stats,files=sorted(files.values(),key=lambda x:x["path"]),unique_objects=unique,source_path_inputs=source_refs,raw_compressed_owner_archives_not_inflated=True)
 write(O/"inventory.json",js(inventory));write(O/"complete-reports.json",js(reports));write(O/"actual-authority-summary.json",js(authorities))
 v=os.statvfs(PUB);report=dict(status="PASS_COMPLETE_FROZEN_RANKN_FIRST_EXECUTION_INVENTORY_ONLY",roots=len(census),files=len(files),bytes=sum(r["bytes"]for r in files.values()),unique_objects=len(unique),unique_bytes=sum(r["bytes"]for r in unique.values()),authorities=len(authorities),root_stats=stats,candidate=h["candidate"],native_frame_counts=h["native_frame_counts"],model_scope=h["model_scope"],outside_scope=h["still_pending_outside_this_packet"],disk_available_bytes=v.f_bavail*v.f_frsize,native_executed=False,Torch_executed=False,HIA_model_executed=False,source_or_qualifier_executed=False,original_inputs_modified=False,archive_created=False)
 write(O/"report.json",js(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
