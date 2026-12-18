"""Restore every complete source-proof output from its byte-pinned transport."""
import argparse,base64,hashlib,json,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(x,m):
 if not x:raise ValueError(m)
def restore(source,output):
 source=Path(source).resolve(strict=True);output=Path(output).absolute()
 need(not output.exists(),"fresh output directory")
 manifest=json.loads((source/"transport.json").read_bytes());result={}
 output.mkdir(parents=True)
 for name,row in manifest["files"].items():
  need(not Path(name).is_absolute() and ".." not in Path(name).parts,"bounded output member")
  if row["encoding"]=="utf-8":raw=(source/row["path"]).read_bytes()
  else:
   pieces=[]
   for part in row["parts"]:
    p=Path(part["path"]);need(not p.is_absolute() and ".." not in p.parts,"bounded transport member")
    b=(source/p).read_bytes();need(pin(b)==part["pin"],"whole original transport part");pieces.append(b)
   encoded=b"".join(pieces);need(pin(encoded)==row["base64"],"whole transport encoding")
   packed=base64.b64decode(encoded.strip(),validate=True);need(pin(packed)==row["gzip"],"whole original gzip")
   z=zlib.decompressobj(16+zlib.MAX_WBITS);raw=z.decompress(packed,row["original"]["bytes"]+1)
   need(z.eof and not z.unused_data and not z.unconsumed_tail,"whole single gzip EOF")
   raw+=z.flush()
  need(pin(raw)==row["original"],"every complete original output byte")
  dest=output/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
  need(dest.read_bytes()==raw,"complete restored file readback");result[name]=pin(raw)
 return result
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--source",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 print(json.dumps(restore(a.source,a.output),sort_keys=True))
