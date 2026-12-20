"""Seal the complete finite Torch comparison, including the setup failure."""
import base64,gzip,hashlib,io,json,os,shutil,stat,tarfile
from pathlib import Path
W=Path("/workspace/scratch/d5c0a953b5f8/HeptaTorch-functional-nine-v1")
P=Path("/tmp/HeptaTorch-functional-nine-torch215-publication-v1")
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def physical(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def main():
 P.mkdir(exist_ok=False);files=[]
 for name in ("torch215-v1","torch215-v2"):
  files += [p for p in (W/name).rglob("*") if p.is_file()]
 files += [W/"matrix.json",W/"freeze_matrix.py",W/"recovery-copy-retirement.json"]
 files=sorted(set(files));rows=[]
 for p in files:
  s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink();b=p.read_bytes();assert physical(p.stat())==physical(s)
  rows.append(dict(path=p.relative_to(W).as_posix(),mode=stat.S_IMODE(s.st_mode),physical=physical(s),**pin(b)))
 mr=enc(dict(schema="heptatorch.functional-nine.torch-collector-originals.v1",original_root=str(W),files=rows,scope="All exact local source/controller/remote-file observations from the failed setup and successful finite Torch run. Native runtime and complete Torch installation remain external."))
 (P/"original-manifest.json").write_bytes(mr);a=P/"originals.tar.gz"
 with a.open("xb") as target,gzip.GzipFile(fileobj=target,mode="wb",mtime=0,filename="",compresslevel=6) as gz,tarfile.open(mode="w|",fileobj=gz) as tf:
  t=tarfile.TarInfo("manifest.json");t.size=len(mr);t.mode=0o644;tf.addfile(t,io.BytesIO(mr))
  for p,row in zip(files,rows,strict=True):
   b=p.read_bytes();assert pin(b)=={k:row[k] for k in ("bytes","sha256")};t=tarfile.TarInfo("originals/"+row["path"]);t.size=len(b);t.mode=row["mode"];tf.addfile(t,io.BytesIO(b))
 by={r["path"]:r for r in rows};seen=set()
 with tarfile.open(a,"r|gz") as tf:
  for t in tf:
   b=tf.extractfile(t).read()
   if t.name=="manifest.json":assert b==mr;continue
   assert t.isreg() and t.name.startswith("originals/");name=t.name[10:];r=by[name];assert name not in seen and t.mode==r["mode"] and pin(b)=={k:r[k] for k in ("bytes","sha256")} and (W/name).read_bytes()==b;seen.add(name)
 assert seen==set(by)
 az=a.read_bytes();parts=[]
 for i,at in enumerate(range(0,len(az),48000)):
  z=az[at:at+48000];b=base64.b64encode(z)+b"\n";name="archive/part-%04d.b64"%i;p=P/name;p.parent.mkdir(exist_ok=True);p.write_bytes(b);parts.append(dict(path=name,decoded=pin(z),**pin(b)))
 index=dict(schema="heptatorch.functional-nine.torch215.archive-index.v1",archive=pin(az),tar=pin(gzip.decompress(az)),manifest=pin(mr),parts=parts,logical_files=len(rows),logical_bytes=sum(r["bytes"] for r in rows),original_root=str(W),torch_report=pin((W/"torch215-v2/H-originals/actual/report.json").read_bytes()),comparison=pin((W/"torch215-v2/comparison.json").read_bytes()),matrix=pin((W/"matrix.json").read_bytes()),complete_installed_distribution_qualification=False,original35_strict_lock_reused=False)
 (P/"archive-index.json").write_bytes(enc(index))
 native=W/"publication-actual7cf5-v1"
 for rel in ["archive-index.json","archive/part-00000.b64","archive/part-00001.b64","verify.py"]:
  q=P/"native-packet"/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(native/rel,q)
 for source,name in [(W/"torch215-v2/compare.py","compare.py"),(W/"torch215-v2/oracle.py","oracle.py"),(W/"torch215-v2/bootstrap.py","bootstrap.executed.py"),(W/"matrix.json","matrix.json"),(W/"freeze_matrix.py","freeze_matrix.py"),(W/"execute.py","execute.py")]:
  shutil.copyfile(source,P/name)
 (P/"seal-readback.json").write_bytes(enc(dict(status="ALL_COLLECTOR_ORIGINALS_BYTES_MODES_VERIFIED",files=len(rows),logical_bytes=index["logical_bytes"],archive=index["archive"],complete_H_files_v1=4,complete_H_files_v2=12,native_packet_originals=90,native_packet_logical_bytes=549823)))
 (W/"torch215-packet-locator.json").write_bytes(enc(dict(publication_root=str(P),index=index)))
 print(json.dumps(dict(publication_root=str(P),index=index),sort_keys=True))
if __name__=="__main__":main()
