"""Restore complete original33 preparation archives without executing their code."""
import argparse,base64,hashlib,json,zlib
from pathlib import Path
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def restore(source,output):
 source=Path(source).resolve(strict=True);output=Path(output).absolute()
 need(not output.exists(),"fresh output directory required")
 index=json.loads((source/"archives.json").read_bytes());output.mkdir(parents=True)
 results={}
 for name,row in index["files"].items():
  parts=[]
  for p in row["parts"]:
   part=source/"parts"/p["path"];raw=part.read_bytes()
   need(pin(raw)==dict(bytes=p["bytes"],sha256=p["sha256"]),"entire original archive part")
   parts.append(raw)
  raw=b"".join(parts);need(pin(raw)==dict(bytes=row["bytes"],sha256=row["sha256"]),"entire base64 transport")
  packed=base64.b64decode(raw.strip(),validate=True)
  key="inputs_bundle" if name=="inputs.bundle.base64" else "package_gzip"
  need(pin(packed)==index[key],"whole binary archive")
  target=output/("inputs.bundle" if key=="inputs_bundle" else "overlay-package.json.gz")
  target.write_bytes(packed);need(target.read_bytes()==packed,"whole binary readback");results[target.name]=pin(packed)
  if key=="package_gzip":
   z=zlib.decompressobj(16+zlib.MAX_WBITS);body=z.decompress(packed,index["package_raw"]["bytes"]+1)
   need(z.eof and not z.unused_data and not z.unconsumed_tail,"entire bounded gzip EOF")
   body+=z.flush();need(pin(body)==index["package_raw"],"whole original package")
   (output/"overlay-package.json").write_bytes(body);package=json.loads(body)
   need(set(package["files"])==set(package["pins"]) and len(package["files"])==188,"all188 overlay files")
   for relative,encoded in package["files"].items():
    p=Path(relative);need(not p.is_absolute() and ".." not in p.parts,"bounded overlay member")
    member=base64.b64decode(encoded,validate=True);need(pin(member)==package["pins"][relative],"whole candidate member")
    dest=output/"overlay"/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(member)
    need(dest.read_bytes()==member,"whole restored candidate member")
   results["complete_overlay_files"]=188
 return results
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--source",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 print(json.dumps(restore(a.source,a.output),sort_keys=True))
