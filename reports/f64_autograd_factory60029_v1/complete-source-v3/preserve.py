"""Preserve this new source-only run, including every input and raw receipt."""
import base64,hashlib,io,json,lzma,os,stat,tarfile
from pathlib import Path
R=Path("/tmp/heptatorch-f64-factory60029-source-c10d-v3")
O=Path("/tmp/heptatorch-f64-factory60029-checkpoint-c10d-v3")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def inventory():
 rows={}
 for p in sorted(R.rglob("*")):
  s=p.lstat()
  need(not stat.S_ISLNK(s.st_mode),"no source symlink")
  if p.is_dir():continue
  need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"complete regular source")
  rows[str(p.relative_to(R))]=dict(pin(p.read_bytes()),mode=stat.S_IMODE(s.st_mode),
   physical=[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink])
 return rows
O.mkdir(exist_ok=False)
before=inventory()
need(json.loads((R/"execution-v3/report.json").read_bytes())["status"]=="PASS_ALL_FIVE_SOURCE_ONLY_STAGES","all actual source stages passed")
manifest=dict(schema="heptatorch.f64-factory60029.complete-source-checkpoint.v3",source_root=str(R),
 files=before,file_count=len(before),logical_bytes=sum(x["bytes"] for x in before.values()),
 native_or_Torch_executed=False,old_RAM_raw_reports_reused=False)
mb=encode(manifest);(O/"manifest.json").write_bytes(mb)
archive=O/"complete.tar.xz"
with lzma.open(archive,"wb",format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=9) as compressed:
 with tarfile.open(fileobj=compressed,mode="w|",format=tarfile.PAX_FORMAT) as t:
  for n,row in before.items():
   b=(R/n).read_bytes();need(pin(b)=={k:row[k] for k in ("bytes","sha256")},"source before tar")
   info=tarfile.TarInfo("originals/"+n);info.size=len(b);info.mode=row["mode"];info.mtime=0
   t.addfile(info,io.BytesIO(b))
  info=tarfile.TarInfo("checkpoint-manifest.json");info.size=len(mb);info.mode=0o644;info.mtime=0;t.addfile(info,io.BytesIO(mb))
seen=set()
with lzma.open(archive,"rb") as compressed:
 with tarfile.open(fileobj=compressed,mode="r|") as t:
  for m in t:
   need(m.isfile() and m.name not in seen and not m.issym() and not m.islnk(),"regular unique archive member")
   seen.add(m.name);f=t.extractfile(m);b=f.read();need(f.read()==b"","member EOF")
   if m.name=="checkpoint-manifest.json":need(b==mb and m.mode==0o644,"whole embedded manifest")
   else:
    n=m.name.removeprefix("originals/");row=before[n]
    need(m.name=="originals/"+n and pin(b)=={k:row[k] for k in ("bytes","sha256")} and m.mode==row["mode"],"whole original member SHA/mode")
  while compressed.read(1<<20):pass
need(seen=={"originals/"+n for n in before}|{"checkpoint-manifest.json"},"complete archive population")
need(inventory()==before,"whole physical input tree unchanged")
raw=archive.read_bytes();d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);whole=d.decompress(raw)
need(d.eof and not d.unused_data and d.check==lzma.CHECK_CRC64,"whole XZ CRC64 and EOF")
parts=[]
for i in range(0,len(raw),524288):
 b=raw[i:i+524288];name="part-"+str(i//524288).zfill(3)+".bin";(O/name).write_bytes(b);parts.append(dict(name=name,offset=i,**pin(b)))
report=dict(status="PASS_COMPLETE_SOURCE_CHECKPOINT_FULL_MEMBER_READBACK",archive=pin(raw),manifest=pin(mb),
 full_original_members=len(before),tar_members=len(seen),logical_bytes=manifest["logical_bytes"],
 whole_input_before_after_equal=True,all_modes_and_SHA256_verified=True,XZ_CRC64_and_EOF=True,
 parts=parts,native_or_Torch_executed=False)
(O/"readback.json").write_bytes(encode(report))
print(json.dumps(report,sort_keys=True),flush=True)
