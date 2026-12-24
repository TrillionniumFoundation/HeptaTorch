"""Restore the exact ELU/CELU/SELU source package into a fresh directory."""
import argparse,base64,hashlib,json,lzma,os,stat
from pathlib import Path,PurePosixPath
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def safe(name):
 p=PurePosixPath(name)
 if p.is_absolute()or not p.parts or ".."in p.parts or "\\"in name or p.as_posix()!=name:raise ValueError("unsafe package member")
 return p
def read(p):
 if p.is_symlink()or not p.is_file()or p.stat().st_nlink!=1:raise ValueError("expected direct single regular file")
 return p.read_bytes()
ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);a=ap.parse_args()
here=Path(__file__).resolve().parent;index=json.loads(read(here/"NAMESPACE.json"))
actual={p.relative_to(here).as_posix()for p in here.rglob("*")if p.is_file()}
if actual!=set(index["files"])|{"NAMESPACE.json"}:raise ValueError("exact namespace membership")
for n,e in index["files"].items():
 if pin(read(here.joinpath(*safe(n).parts)))!=e:raise ValueError("namespace member pin: "+n)
manifest=json.loads(read(here/"BUNDLE.json"));raw=bytearray()
for i,row in enumerate(manifest["shards"]):
 b=read(here.joinpath(*safe(row["name"]).parts))
 if pin(b)!=row["file"]:raise ValueError("shard pin")
 j=json.loads(b);chunk=base64.b64decode(j["data"],validate=True)
 if j["index"]!=i or pin(chunk)!=j["decoded"]:raise ValueError("shard content or order")
 raw.extend(chunk)
if pin(raw)!=manifest["compressed"]:raise ValueError("whole compressed extent")
decoder=lzma.LZMADecompressor();decoded=decoder.decompress(raw,max_length=manifest["uncompressed"]["bytes"]+1)
if not decoder.eof or decoder.unused_data or pin(decoded)!=manifest["uncompressed"]:raise ValueError("whole decoded extent")
data=json.loads(decoded)
if len(data["files"])!=manifest["files"]or len(data["blobs"])!=manifest["unique_blobs"]:raise ValueError("complete content inventory")
blobs={}
for digest,row in data["blobs"].items():
 b=base64.b64decode(row["data"],validate=True)
 if pin(b)!={"bytes":row["bytes"],"sha256":digest}:raise ValueError("content blob")
 blobs[digest]=b
if set(blobs)!={v["sha256"]for v in data["files"].values()}:raise ValueError("unreferenced or missing content blob")
out=Path(a.output).absolute()
if any(p.is_symlink()for p in(out,*out.parents)):raise ValueError("direct output path")
out.mkdir(parents=True,exist_ok=False)
for name,row in data["files"].items():
 b=blobs[row["sha256"]];rel=safe(name)
 if len(b)!=row["bytes"]or row["mode"]not in(0o600,0o700):raise ValueError("member size or mode")
 p=out.joinpath(*rel.parts);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,row["mode"])
 if pin(read(p))!={k:row[k]for k in("bytes","sha256")}or stat.S_IMODE(p.stat().st_mode)!=row["mode"]:raise ValueError("restored bytes or mode")
inventory={"schema":"heptatorch.elu-family.portable-restoration.r46.v1","files":data["files"],"bundle":pin(read(here/"BUNDLE.json")),"namespace":pin(read(here/"NAMESPACE.json"))}
(out/"RESTORATION.json").write_text(json.dumps(inventory,sort_keys=True,indent=2)+"\n")
print(json.dumps({"status":"PASS_COMPLETE_RESTORATION","files":len(data["files"]),"unique_blobs":len(blobs)},sort_keys=True))
