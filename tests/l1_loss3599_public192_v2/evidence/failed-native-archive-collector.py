from pathlib import Path
import base64,gzip,hashlib,io,json,os,stat,tarfile
src=Path("/tmp/HeptaTorch-l1-loss3599-public192-native-H-v2")
out=Path("/tmp/HeptaTorch-root-l1-native192-failure-complete-v2")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,b):
 with p.open("xb") as f:f.write(b)
def stable(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();t=p.lstat()
 assert len(b)==s.st_size and (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns)
 return b,s.st_mode&0o777
assert src.is_dir() and not src.is_symlink()
out.mkdir(exist_ok=False);objects={};rows=[]
for p in sorted(src.rglob("*")):
 if p.is_dir():assert not p.is_symlink();continue
 b,mode=stable(p);v=pin(b);rows.append(dict(path=p.relative_to(src).as_posix(),mode=mode,**v));objects.setdefault(v["sha256"],b)
assert len(rows)>=12 and any(x["path"]=="report.json" for x in rows)
idx=json.dumps(dict(schema="heptatorch.complete-source-observations.v1",source_root=str(src),files=rows),sort_keys=True,indent=2).encode()+b"\n"
archive=out/"complete.tar.gz"
with archive.open("xb") as raw:
 with gzip.GzipFile(filename="",mode="wb",fileobj=raw,mtime=0,compresslevel=9) as gz:
  with tarfile.open(fileobj=gz,mode="w|",format=tarfile.PAX_FORMAT) as tf:
   for name,b in [("index.json",idx)]+[("objects/"+h,objects[h]) for h in sorted(objects)]:
    ti=tarfile.TarInfo(name);ti.size=len(b);ti.mode=0o644;ti.mtime=0;tf.addfile(ti,io.BytesIO(b))
for row in rows:
 b,mode=stable(src/row["path"]);assert pin(b)==dict(bytes=row["bytes"],sha256=row["sha256"]) and mode==row["mode"]
current=[p.relative_to(src).as_posix() for p in sorted(src.rglob("*")) if not p.is_dir()]
assert current==[r["path"] for r in rows]
packed=archive.read_bytes();parts=[]
for i,start in enumerate(range(0,len(packed),49152)):
 b=base64.b64encode(packed[start:start+49152]);name="part-%04d.b64"%i;save(out/name,b);parts.append(dict(path=name,**pin(b)))
m=dict(schema="heptatorch.complete-readonly-archive.v1",status="PASS_COMPLETE_READ_ONLY_CAPTURE",source_root=str(src),files=len(rows),distinct_objects=len(objects),logical_bytes=sum(x["bytes"] for x in rows),archive=pin(packed),index=pin(idx),parts=parts,source_unchanged=True,torch_executed=False,native_executed=False)
save(out/"manifest.json",json.dumps(m,sort_keys=True,indent=2).encode()+b"\n")
print(json.dumps({k:v for k,v in m.items() if k!="parts"},sort_keys=True),flush=True)
