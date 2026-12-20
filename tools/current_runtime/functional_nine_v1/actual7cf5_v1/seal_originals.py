"""Seal all prepared sources and the actual eleven-case execution."""
import base64,gzip,hashlib,io,json,os,shutil,stat,tarfile
from pathlib import Path
W=Path(__file__).resolve().parent
SEAL=W/"seal-actual7cf5-v1";PUB=W/"publication-actual7cf5-v1"
def enc(x):return (json.dumps(x,indent=2,sort_keys=True)+"\n").encode()
def digest(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def phys(s):return dict(device=s.st_dev,inode=s.st_ino,mode=s.st_mode,links=s.st_nlink,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def pin(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink();b=p.read_bytes();z=p.lstat();assert phys(a)==phys(z)
 return dict(path=p.relative_to(W).as_posix(),mode=stat.S_IMODE(a.st_mode),**digest(b),physical=phys(a))
def main():
 SEAL.mkdir(exist_ok=False);PUB.mkdir(exist_ok=False)
 sources=[Path(x["source"]) for x in json.loads((W/"publication-prepared-rows.json").read_bytes()) if not x["path"].endswith("/publication-manifest.json")]
 assert len(sources)==17
 files=sorted(set(sources+list((W/"7cf5-actual-v1").rglob("*"))+list((W/"7cf5-control-v1").rglob("*"))))
 files=[p for p in files if p.is_file()]
 rows=[pin(p) for p in files];by={r["path"]:r for r in rows}
 report=json.loads((W/"7cf5-actual-v1/report.json").read_bytes())
 assert report["status"]=="PASS" and report["passed"]==report["total"]==11 and report["total_checks"]==423 and report["total_frames"]==402
 assert report["inputs_before"]==report["inputs_after"]
 for name,p in report["inputs_before"].items():
  try:rel=Path(name).relative_to(W).as_posix()
  except ValueError:
   assert p["bytes"]==13819904 and p["sha256"]=="7cf5f7b088a2a97d7515bbf910b5addaa547e145ded6d74b8c84e6580c887bae";continue
  r=by[rel];assert {k:r[k] for k in ("bytes","sha256","physical")}==p
 manifest=dict(schema="heptatorch.functional-nine.originals.v1",original_root=str(W),files=rows,logical_files=len(rows),logical_bytes=sum(r["bytes"] for r in rows),actual_native_executions=11,source33_qualified=False,global_ownership_qualified=False)
 mr=enc(manifest);(SEAL/"manifest.json").write_bytes(mr)
 archive=SEAL/"originals.tar.gz"
 with archive.open("xb") as out,gzip.GzipFile(filename="",mode="wb",fileobj=out,mtime=0,compresslevel=6) as gz,tarfile.open(mode="w|",fileobj=gz,format=tarfile.PAX_FORMAT) as tf:
  t=tarfile.TarInfo("manifest.json");t.size=len(mr);t.mode=0o644;t.mtime=0;tf.addfile(t,io.BytesIO(mr))
  for p,r in zip(files,rows,strict=True):
   b=p.read_bytes();assert digest(b)=={k:r[k] for k in ("bytes","sha256")};t=tarfile.TarInfo("originals/"+r["path"]);t.size=len(b);t.mode=r["mode"];t.mtime=0;tf.addfile(t,io.BytesIO(b))
 complete=set()
 with tarfile.open(archive,"r|gz") as tf:
  for item in tf:
   b=tf.extractfile(item).read()
   if item.name=="manifest.json":assert b==mr;continue
   rel=item.name[len("originals/"):];r=by[rel];assert rel not in complete and item.mode==r["mode"] and digest(b)=={k:r[k] for k in ("bytes","sha256")};assert (W/rel).read_bytes()==b;complete.add(rel)
 assert complete==set(by) and rows==[pin(p) for p in files]
 transports=[];raw=archive.read_bytes()
 for number,at in enumerate(range(0,len(raw),48000)):
  data=raw[at:at+48000];b=base64.b64encode(data)+b"\n";name="archive/part-%05d.b64"%number;q=PUB/name;q.parent.mkdir(exist_ok=True);q.write_bytes(b);transports.append(dict(path=name,decoded=digest(data),**digest(b)))
 th=hashlib.sha256();tb=0
 with gzip.open(archive,"rb") as stream:
  for b in iter(lambda:stream.read(65536),b""):th.update(b);tb+=len(b)
 index=dict(schema="heptatorch.functional-nine.archive-index.v1",original_root=str(W),archive=digest(raw),tar=dict(bytes=tb,sha256=th.hexdigest()),manifest=digest(mr),parts=transports,logical_files=len(rows),logical_bytes=manifest["logical_bytes"],matrix=digest((W/"matrix.json").read_bytes()),report=digest((W/"7cf5-actual-v1/report.json").read_bytes()),native=dict(bytes=13819904,sha256="7cf5f7b088a2a97d7515bbf910b5addaa547e145ded6d74b8c84e6580c887bae"),native_image_included=False,prepared_checkpoint_commit="d5f81669ff1ea6c5d24771dae5c2c2b254852606")
 (PUB/"archive-index.json").write_bytes(enc(index))
 for p in sources:
  rel=p.relative_to(W);q=PUB/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q);os.chmod(q,stat.S_IMODE(p.stat().st_mode));assert q.read_bytes()==p.read_bytes()
 (SEAL/"complete-readback.json").write_bytes(enc(dict(status="ALL_ORIGINAL_FILES_AND_MODES_READ_BACK",archive=index["archive"],manifest=index["manifest"],logical_files=len(rows),logical_bytes=manifest["logical_bytes"],original_physical_identities_unchanged=True)))
 print(json.dumps(dict(index=index,public_root=str(PUB)),sort_keys=True))
if __name__=="__main__":main()
