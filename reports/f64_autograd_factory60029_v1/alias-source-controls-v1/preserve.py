"""Preserve the complete new alias-source execution; never run source or native gates."""
from pathlib import Path
import hashlib,io,json,lzma,stat,tarfile
ROOT=Path("/tmp/heptatorch-f64-factory60029-consumer-review-c10d-v1")
OUT=Path("/tmp/heptatorch-f64-factory60029-alias-checkpoint-c10d-v2")
def need(v,m):
 if not v:raise ValueError(m)
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1,"regular unique input")
 return {k:getattr(s,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")}
def read(p):
 a=ident(p);b=p.read_bytes();need(ident(p)==a and len(b)==a["st_size"],"stable whole input");return b,a
OUT.mkdir(parents=True,exist_ok=False)
inventory=json.loads((ROOT/"producer/writer-aliases.json").read_bytes())
paths={}
for p in sorted((ROOT/"producer").glob("*")):
 if p.is_file():paths["producer/"+p.name]=p
for oid in sorted({r["git_blob_sha1"] for r in inventory}):
 paths["originals/"+oid+".py"]=ROOT/"originals"/(oid+".py")
for p in sorted((ROOT/"alias-controls-v1").rglob("*")):
 if p.is_file():paths["execution/"+str(p.relative_to(ROOT/"alias-controls-v1"))]=p
for n in ("alias-controls-terminal.json","core-e81cae5d-whole-postread.json","source-interface.json","source-interface-v1.json","ALIAS_SCOPE.md"):
 paths[n]=ROOT/n
paths["preserve.py"]=Path(__file__).resolve()
before={};records={};payload={}
for name,p in paths.items():
 b,i=read(p);before[name]=i;payload[name]=b
 records[name]=dict(pin(b),mode=stat.S_IMODE(i["st_mode"]))
manifest=dict(schema="heptatorch.f64-factory60029.alias-source-archive.v1",core_commit="e81cae5d0a2680ff521609f212de9ca5a12b849f",files=records,file_count=len(records),logical_bytes=sum(r["bytes"] for r in records.values()),native_or_Torch_executed=False,scope="77 explicit derived aliases; complete original predicates remain. Dynamic loaders and historical suite pins are not rewritten by this checkpoint.")
mb=enc(manifest);(OUT/"manifest.json").write_bytes(mb)
tar_path=OUT/"complete.tar"
with tarfile.open(tar_path,"x",format=tarfile.PAX_FORMAT) as t:
 for name,b in {**payload,"archive-manifest.json":mb}.items():
  info=tarfile.TarInfo(name);info.size=len(b);info.mode=records[name]["mode"] if name in records else 0o644;info.mtime=0
  t.addfile(info,io.BytesIO(b))
tb=tar_path.read_bytes();xb=lzma.compress(tb,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=9)
(OUT/"complete.tar.xz").write_bytes(xb)
dec=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);decoded=dec.decompress((OUT/"complete.tar.xz").read_bytes())
need(dec.eof and not dec.unused_data and dec.check==lzma.CHECK_CRC64 and decoded==tb,"whole original TAR/XZ CRC64/EOF")
seen=set()
with tarfile.open(fileobj=io.BytesIO(decoded),mode="r:") as t:
 for m in t:
  need(m.name not in seen and m.isfile(),"unique regular archive member");seen.add(m.name)
  b=t.extractfile(m).read()
  if m.name=="archive-manifest.json":need(b==mb and m.mode==0o644,"whole embedded manifest")
  else:need(pin(b)=={k:records[m.name][k] for k in ("bytes","sha256")} and m.mode==records[m.name]["mode"],"full archive member bytes/mode")
need(seen==set(payload)|{"archive-manifest.json"},"complete member population")
for name,p in paths.items():
 b,i=read(p);need(i==before[name] and b==payload[name],"all input bytes and physical identities unchanged")
report=dict(status="PASS_COMPLETE77_ALIAS_SOURCE_ARCHIVE_FULL_READBACK",archive=pin(xb),tar=pin(tb),manifest=pin(mb),original_files=len(records),archive_members=len(seen),logical_bytes=manifest["logical_bytes"],XZ_CRC64=True,EOF=True,all_member_sha256_and_modes=True,all_source_inputs_before_after_identical=True,native_or_Torch_executed=False,original_numerical_qualification_transferred=False)
(OUT/"readback.json").write_bytes(enc(report));tar_path.unlink()
print(json.dumps(report,sort_keys=True),flush=True)
