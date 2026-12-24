"""Restore every pinned source, client, inverse and toolchain member without executing it."""
import argparse,base64,hashlib,json,lzma,os,re
from pathlib import Path,PurePosixPath
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError("duplicate JSON key")
  d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def safe(n):
 p=PurePosixPath(n)
 if not isinstance(n,str)or p.is_absolute()or not p.parts or ".."in p.parts or "\\"in n or str(p)!=n:raise ValueError("unsafe member")
 return p
a=argparse.ArgumentParser();a.add_argument("--output",required=True);q=a.parse_args()
here=Path(__file__).resolve().parent;M=parse((here/"BUNDLE.json").read_bytes());packed=bytearray()
for index,row in enumerate(M["shards"]):
 p=here.joinpath(*safe(row["name"]).parts);raw=p.read_bytes()
 if pin(raw)!=row["file"]:raise ValueError("shard bytes")
 j=parse(raw);b=base64.b64decode(j["data"],validate=True)
 if j["index"]!=index or pin(b)!=j["decoded"]:raise ValueError("shard identity")
 packed.extend(b)
if pin(packed)!=M["compressed"]:raise ValueError("archive identity")
if M["uncompressed"]["bytes"]>1073741824:raise ValueError("archive size")
d=lzma.LZMADecompressor();decoded=d.decompress(packed,max_length=M["uncompressed"]["bytes"]+1)
if not d.eof or d.unused_data or pin(decoded)!=M["uncompressed"]:raise ValueError("archive exact extent")
P=parse(decoded);blobs={}
if len(P["files"])!=M["files"]or len(P["blobs"])!=M["unique_blobs"]:raise ValueError("complete membership counts")
for sha,row in P["blobs"].items():
 if not re.fullmatch("[0-9a-f]{64}",sha):raise ValueError("blob name")
 b=base64.b64decode(row["data"],validate=True)
 if pin(b)!={"bytes":row["bytes"],"sha256":sha}:raise ValueError("blob bytes")
 blobs[sha]=b
if set(blobs)!={x["sha256"]for x in P["files"].values()}:raise ValueError("unreferenced or missing blob")
out=Path(q.output).absolute()
if any(x.is_symlink()for x in(out,*out.parents)):raise ValueError("output symlink")
out.mkdir(parents=True,exist_ok=False)
for name,row in P["files"].items():
 rel=safe(name);b=blobs[row["sha256"]]
 if pin(b)!={k:row[k]for k in("bytes","sha256")}or row["mode"]not in(384,448):raise ValueError("member contract")
 p=out.joinpath(*rel.parts);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,row["mode"])
 if pin(p.read_bytes())!={k:row[k]for k in("bytes","sha256")}:raise ValueError("restored file")
if {p.relative_to(out).as_posix()for p in out.rglob("*")if p.is_file()}!=set(P["files"]):raise ValueError("restored membership")
inventory={"schema":"heptatorch.ordinary-f32-softplus-mish.restoration.r46.v1","files":P["files"],"bundle":pin((here/"BUNDLE.json").read_bytes())}
(out/"RESTORATION.json").write_text(json.dumps(inventory,sort_keys=True,indent=2)+"\n")
print(json.dumps({"status":"PASS_COMPLETE_RESTORATION","files":len(P["files"]),"unique_blobs":len(blobs)},sort_keys=True))
