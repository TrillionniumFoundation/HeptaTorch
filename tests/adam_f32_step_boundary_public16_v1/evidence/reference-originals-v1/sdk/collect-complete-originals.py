import gzip,hashlib,io,json,os,stat,tarfile
from pathlib import Path
R=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/adam-f32-step-boundary-public16-reference-v1")
O=Path("/tmp/HeptaTorch-adam-f32-step-boundary-complete-reference-export-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1
 b=p.read_bytes();t=p.lstat();assert len(b)==s.st_size and all(getattr(s,k)==getattr(t,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns","st_nlink"))
 return b,dict(dev=s.st_dev,ino=s.st_ino,mode=stat.S_IMODE(s.st_mode),nlink=s.st_nlink,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
paths=sorted(p for p in R.rglob("*") if p.is_file());assert len(paths)==10
outer=json.loads((R/"report.json").read_bytes());assert outer["status"]=="PASS_FIXED_TORCH_ADAM_F32_STEP_BOUNDARY_PUBLIC16_AND_FULL_CUSTODY" and outer["entire_before_after_custody_equal"] and outer["all_inputs_unchanged"]
oracle=R/"actual-provenance/adam-f32-step-boundary-report.json";want=dict(bytes=2422580,sha256="350aef2793e3a4491f0b285812470da7d294ecb3d6883aa3311b2002c6876da7")
blobs={};records=[]
for p in paths:
 b,identity=read(p);h=pin(b);assert len(b)<=16777216;blobs[h["sha256"]]=b;records.append(dict(path=p.relative_to(R).as_posix(),original=str(p),**h,identity=identity))
assert sum(r["bytes"] for r in records)<67108864 and pin(read(oracle)[0])==want
manifest=dict(schema="heptatorch.complete-fixed-reference-originals.v1",files=records,blobs={h:pin(b) for h,b in blobs.items()},original_files=len(records),unique_blobs=len(blobs),oracle=want)
mb=(json.dumps(manifest,indent=2,sort_keys=True)+"\n").encode();O.mkdir(parents=False,exist_ok=False)
with (O/"complete-originals.tar.gz").open("xb") as f:
 with gzip.GzipFile(filename="",mode="wb",fileobj=f,mtime=0,compresslevel=6) as gz:
  with tarfile.open(fileobj=gz,mode="w|",format=tarfile.USTAR_FORMAT) as t:
   for name,b in [("manifest.json",mb)]+[("blobs/"+h,b) for h,b in sorted(blobs.items())]:
    m=tarfile.TarInfo(name);m.size=len(b);m.mode=0o644;m.uid=m.gid=m.mtime=0;t.addfile(m,io.BytesIO(b))
compressed=gzip.compress(read(oracle)[0],compresslevel=6,mtime=0)
with (O/"oracle.json.gz").open("xb") as f:f.write(compressed)
for row in records:
 b,identity=read(Path(row["original"]));assert pin(b)=={k:row[k] for k in ("bytes","sha256")} and identity==row["identity"]
archive=(O/"complete-originals.tar.gz").read_bytes()
with tarfile.open(fileobj=io.BytesIO(archive),mode="r:gz") as t:
 members=t.getmembers();assert len(members)==len(blobs)+1 and set(m.name for m in members)=={"manifest.json"}|{"blobs/"+h for h in blobs}
 assert t.extractfile("manifest.json").read()==mb
 for h,b in blobs.items():assert t.extractfile("blobs/"+h).read()==b
seal=dict(status="PASS_COMPLETE_FIXED_REFERENCE_ORIGINALS_SEALED",original_files=len(records),unique_blobs=len(blobs),original_bytes=sum(x["bytes"] for x in records),archive=pin(archive),oracle=want,oracle_gzip=pin(compressed),manifest=pin(mb),all_input_bytes_and_physical_metadata_rechecked=True,Torch_executed=False,native_executed=False)
(O/"manifest.json").write_bytes(mb);(O/"seal.json").write_text(json.dumps(seal,indent=2,sort_keys=True)+"\n")
print(json.dumps(seal,sort_keys=True))
