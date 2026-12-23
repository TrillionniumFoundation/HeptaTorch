#!/usr/bin/env python3
"""Verify and optionally export the lossless evidence bundles without executing their contents."""
import argparse,base64,hashlib,io,json,lzma,os,pathlib,stat,sys,tarfile,zlib
P=pathlib.Path(__file__).absolute().parent
ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--inputs-sha256",required=True);ap.add_argument("--output");a=ap.parse_args()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,e=None):
 p=pathlib.Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents));b=p.read_bytes();t=p.lstat();assert(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_mode,t.st_nlink,t.st_uid,t.st_gid,t.st_size,t.st_mtime_ns,t.st_ctime_ns)
 if isinstance(e,str):assert pin(b)["sha256"]==e
 elif e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")}
 return b
def safe(n):
 p=pathlib.PurePosixPath(n);assert n and not p.is_absolute()and".."not in p.parts and"."not in p.parts and str(p)==n;return n
I=json.loads(read(P/"INPUTS.json",a.inputs_sha256));assert sorted(x.relative_to(P).as_posix()for x in P.rglob("*")if x.is_file())==sorted(["INPUTS.json"]+list(I["files"]))
for n,e in I["files"].items():read(P/safe(n),e)
C=json.loads(read(P/"EVIDENCE.json"));O=pathlib.Path(a.output).absolute()if a.output else None
if O:assert not O.exists()and O not in P.parents and P not in O.parents;O.mkdir(parents=True,mode=0o700)
reports={}
for name,e in sorted(C["evidence_assets"].items()):
 if "file"in e:raw=read(P/e["file"],e["raw"])
 else:
  encoded=b"".join(read(P/safe(c["file"]),c)for c in e["chunks"]);compressed=base64.b64decode(encoded,validate=True);assert pin(compressed)==e["compressed"];d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=268435456);raw=d.decompress(compressed,max_length=e["raw"]["bytes"]+1);assert len(raw)<=e["raw"]["bytes"]and d.eof and not d.unused_data and pin(raw)==e["raw"]
 assert e["format"]=="tar";tf=tarfile.open(fileobj=io.BytesIO(raw),mode="r:");entries=tf.getmembers();assert all(x.isfile()and not x.linkname and safe(x.name)for x in entries);assert len({x.name for x in entries})==len(entries);idxraw=tf.extractfile("ARCHIVE_MANIFEST.json").read();assert pin(idxraw)==e["manifest"];index=json.loads(idxraw);assert set(x.name for x in entries)=={"ARCHIVE_MANIFEST.json"}|set(index["files"])and len(index["files"])==e["files"]
 for x in entries:
  b=tf.extractfile(x).read();assert len(b)==x.size
  if x.name!="ARCHIVE_MANIFEST.json":assert pin(b)==index["files"][x.name]
  if O:
   p=O/safe(name.removesuffix(".tar"))/safe(x.name);p.parent.mkdir(parents=True,exist_ok=True)
   with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
   assert p.read_bytes()==b
 reports[name]=dict(files=e["files"],raw=e["raw"],manifest=e["manifest"])
result=dict(status="PASS_ALL_LOSSLESS_EVIDENCE_BUNDLES",bundles=reports,output=str(O)if O else None,executable_content_executed=False)
if O:
 with(O/"REPORT.json").open("x")as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n");f.flush();os.fsync(f.fileno())
print(json.dumps(result,sort_keys=True),flush=True)
