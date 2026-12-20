"""Seal all owned binary baseline and merged-run records without changing them."""
import base64,gzip,hashlib,io,json,os,stat,sys,tarfile,time
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-functional-binary-publication-v1/archive");ROOT.mkdir(exist_ok=False)
SOURCES={"baseline-root":"/workspace/scratch/d5c0a953b5f8/HeptaTorch-recovered-work-v2/functional-binary-v2","merged-root":"/tmp/HeptaTorch-functional-binary-merged07fa-root-v1"}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ph(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
 return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def stable(p):
 a=ph(p);b=p.read_bytes();assert a==ph(p);return a,b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
at=time.monotonic();save(ROOT/"executed-sealer.py",Path(__file__).read_bytes())
rows=[];contents={}
for label,root in SOURCES.items():
 r=Path(root);assert r.is_dir()and not r.is_symlink()
 for p in sorted(r.rglob("*")):
  assert not p.is_symlink()
  if p.is_dir():continue
  physical,b=stable(p);name=label+"/"+p.relative_to(r).as_posix();assert name not in contents
  rows.append({"path":name,"source":str(p),"physical":physical,"mode":stat.S_IMODE(physical[2]),**pin(b)});contents[name]=b
assert rows
manifest={"schema":"heptatorch.functional-binary.complete-originals.v1","sources":SOURCES,"files":rows,"logical_files":len(rows),"logical_bytes":sum(x["bytes"]for x in rows)}
mr=enc(manifest);save(ROOT/"manifest.json",mr)
buf=io.BytesIO()
with tarfile.open(fileobj=buf,mode="w",format=tarfile.PAX_FORMAT)as tf:
 def add(name,b,mode):
  info=tarfile.TarInfo(name);info.mode=mode;info.size=len(b);info.mtime=0;info.uid=info.gid=0;info.uname=info.gname="";tf.addfile(info,io.BytesIO(b))
 add("manifest.json",mr,0o644)
 for row in rows:add("originals/"+row["path"],contents[row["path"]],row["mode"])
tar=buf.getvalue();archive=gzip.compress(tar,compresslevel=6,mtime=0);save(ROOT/"complete-originals.tar.gz",archive)
assert gzip.decompress(archive)==tar
seen=[];table={r["path"]:r for r in rows}
with tarfile.open(fileobj=io.BytesIO(archive),mode="r:gz")as tf:
 it=iter(tf);first=next(it);assert first.name=="manifest.json"and first.isreg()and tf.extractfile(first).read()==mr
 for member in it:
  assert member.isreg()and member.name.startswith("originals/")
  name=member.name[10:];assert name in table and name not in seen
  row=table[name];b=tf.extractfile(member).read()
  assert b==contents[name]and pin(b)=={k:row[k]for k in("bytes","sha256")}and member.mode==row["mode"];seen.append(name)
assert set(seen)==set(table)
parts=[]
for index,start in enumerate(range(0,len(archive),48000)):
 b=archive[start:start+48000];raw=base64.b64encode(b)+b"\n";path="parts/part-"+str(index).zfill(5)+".b64";save(ROOT/path,raw)
 assert base64.b64decode(raw,validate=False)==b
 parts.append({"path":path,"decoded_offset":start,"decoded":pin(b),**pin(raw)})
for row in rows:
 physical,b=stable(Path(row["source"]));assert physical==row["physical"]and b==contents[row["path"]]
index={"schema":"heptatorch.functional-binary.complete-archive.v1","archive":pin(archive),"tar":pin(tar),"manifest":pin(mr),"logical_files":len(rows),"logical_bytes":manifest["logical_bytes"],"parts":parts,"sources":SOURCES}
save(ROOT/"archive-index.json",enc(index))
report={"status":"PASS_COMPLETE_REMOTE_ORIGINALS_ARCHIVE","logical_files":len(rows),"logical_bytes":manifest["logical_bytes"],"archive":pin(archive),"parts":len(parts),"all_originals_physically_unchanged":True,"complete_stream_readback":True,"elapsed_seconds":time.monotonic()-at,"native_executed":False,"Torch_executed":False,"source33_qualified":False,"original35_qualified":False}
save(ROOT/"report.json",enc(report));print(json.dumps(report,sort_keys=True),flush=True)
