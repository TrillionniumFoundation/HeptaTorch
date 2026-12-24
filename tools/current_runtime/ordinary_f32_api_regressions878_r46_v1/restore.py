"""Restore the complete original 878 controls, references and actual evidence."""
import argparse,base64,hashlib,json,lzma,os
from pathlib import Path,PurePosixPath
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def safe(name):
 p=PurePosixPath(name)
 if p.is_absolute()or not p.parts or ".."in p.parts or "\\"in name:raise ValueError("unsafe package member")
 return p
ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);a=ap.parse_args()
here=Path(__file__).resolve().parent;manifest=json.loads((here/"BUNDLE.json").read_bytes());raw=bytearray()
for row in manifest["shards"]:
 p=here/row["name"];b=p.read_bytes()
 if pin(b)!=row["file"]:raise ValueError("shard file pin")
 j=json.loads(b);chunk=base64.b64decode(j["data"],validate=True)
 if pin(chunk)!=j["decoded"]:raise ValueError("shard decoded pin")
 raw.extend(chunk)
if pin(raw)!=manifest["compressed"]:raise ValueError("complete archive pin")
decoder=lzma.LZMADecompressor();decoded=decoder.decompress(raw,max_length=manifest["uncompressed"]["bytes"]+1)
if not decoder.eof or decoder.unused_data or pin(decoded)!=manifest["uncompressed"]:raise ValueError("archive exact decoded extent")
data=json.loads(decoded);out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=False)
blobs={}
for digest,row in data["blobs"].items():
 b=base64.b64decode(row["data"],validate=True)
 if pin(b)!={"bytes":row["bytes"],"sha256":digest}:raise ValueError("complete content blob")
 blobs[digest]=b
for name,row in data["files"].items():
 rel=safe(name);b=blobs[row["sha256"]]
 if len(b)!=row["bytes"]:raise ValueError("member size")
 p=out.joinpath(*rel.parts);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 if pin(p.read_bytes())!={"bytes":row["bytes"],"sha256":row["sha256"]}:raise ValueError("restored member pin")
 os.chmod(p,row["mode"])
inventory={"schema":"heptatorch.hard-api.portable-restoration.v1","files":data["files"],"bundle":pin((here/"BUNDLE.json").read_bytes())}
(out/"RESTORATION.json").write_text(json.dumps(inventory,sort_keys=True,indent=2)+"\n")
print(json.dumps({"status":"PASS_COMPLETE_RESTORATION","files":len(data["files"]),"unique_blobs":len(blobs)},sort_keys=True))
