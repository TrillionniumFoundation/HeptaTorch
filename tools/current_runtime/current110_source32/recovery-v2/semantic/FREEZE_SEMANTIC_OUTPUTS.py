#!/usr/bin/env python3
"""Exact single-stream archive of every completed semantic147 output."""
import argparse,base64,hashlib,json,os,zlib
from pathlib import Path
REPORT=dict(bytes=8747,sha256="3656ca7230ba80c35641a902a1786158bf25e12a3fc4fdab744082b1bfafd276")
NAMES=("COMPLETE_SOURCE_RELATION.json","COMPLETE_SOURCE_RELATION.json.zlib","CONSTRUCTION_NEGATIVES.json","CURRENT_SEMANTIC_VIEW.hepta","IMMUTABLE_PIN_CACHE_CONTROLS.json","OWNER147_UNION_SPEC.json")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(v,m):
 if not v:raise ValueError(m)
def pairs(xs):
 d={}
 for k,v in xs:need(k not in d,"unique JSON keys");d[k]=v
 return d
def parse(b):return json.loads(b.decode("utf-8","strict"),object_pairs_hook=pairs,parse_constant=lambda _:need(False,"finite JSON"))
def put(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole create-only archive readback");return dict(path=str(p),**pin(b))
def verify(raw):
 E=parse(raw);need(set(E)=={"schema","compressed","decoded","whole_compressed_base64"}and E["schema"]=="heptatorch.current110.semantic147-complete-byte-envelope.v2","exact envelope")
 b=base64.b64decode(E["whole_compressed_base64"],validate=True);need(base64.b64encode(b).decode()==E["whole_compressed_base64"]and pin(b)==E["compressed"],"whole compressed canonical bytes")
 need(0<E["decoded"]["bytes"]<=50000000,"bounded complete original payload")
 d=zlib.decompressobj();decoded=d.decompress(b,E["decoded"]["bytes"]+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b"","exact single complete zlib stream")
 need(pin(decoded)==E["decoded"]and zlib.adler32(decoded)&0xffffffff==int.from_bytes(b[-4:],"big"),"whole decoded bytes")
 P=parse(decoded);need(set(P)=={"schema","files"}and P["schema"]=="heptatorch.current110.semantic147-complete-outputs.v2","exact complete payload")
 need(set(P["files"])==set(NAMES)|{"REPORT.json"},"all seven original outputs")
 files={}
 for name,row in P["files"].items():
  need(set(row)=={"pin","utf8"}or set(row)=={"pin","base64"},"one exact original content encoding")
  content=row["utf8"].encode()if"utf8"in row else base64.b64decode(row["base64"],validate=True)
  if"base64"in row:need(base64.b64encode(content).decode()==row["base64"],"canonical exact original binary")
  need(pin(content)==row["pin"],"whole output identity "+name);files[name]=content
 need(pin(files["REPORT.json"])==REPORT,"whole actual original execution report")
 R=parse(files["REPORT.json"]);need(R["status"]=="PASS_COMPLETE_SOURCE_SEMANTIC147_PREPARATION_ONLY"and R["resource"]==dict(cpu_seconds=60,wall_seconds=90,memory_bytes=2147483648),"actual original preparation budget")
 for name in NAMES:need(pin(files[name])=={k:R["outputs"][name][k]for k in("bytes","sha256")},"all actual report output rows")
 proof=parse(files["COMPLETE_SOURCE_RELATION.json"])
 need(len(proof["complete18_physical_and_semantic_rows"])==18 and len(proof["complete33_projections"])==33 and len(proof["complete_original134_positioned_inverse"]["steps"])==148 and len(proof["complete_current147_positioned_inverse"]["steps"])==161,"complete original and new populations")
 need(proof["current147_union"]==pin(files["OWNER147_UNION_SPEC.json"])and proof["current_semantic"]==pin(files["CURRENT_SEMANTIC_VIEW.hepta"]),"full current source and union binding")
 d=zlib.decompressobj();same=d.decompress(files["COMPLETE_SOURCE_RELATION.json.zlib"],len(files["COMPLETE_SOURCE_RELATION.json"])+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b""and same==files["COMPLETE_SOURCE_RELATION.json"],"original full proof stream unchanged")
 need(R["full_SOURCE_admission"]is None and R["original32_admission"]is None and not R["model_executed"]and not R["native_executed"],"preparation-only qualification retained")
 return files
def main(a):
 root=Path(a.input);out=Path(a.output);need(not out.exists(),"new archive")
 report=(root/"REPORT.json").read_bytes();need(pin(report)==REPORT,"exact actual report")
 R=parse(report);rows={"REPORT.json":dict(pin=pin(report),utf8=report.decode())}
 for name in NAMES:
  b=(root/name).read_bytes();need(pin(b)=={k:R["outputs"][name][k]for k in("bytes","sha256")},"entire actual output before archive")
  rows[name]=dict(pin=pin(b),**({"base64":base64.b64encode(b).decode()}if name.endswith(".zlib")else{"utf8":b.decode("utf-8","strict")}))
 decoded=enc(dict(schema="heptatorch.current110.semantic147-complete-outputs.v2",files=rows));compressed=zlib.compress(decoded,9)
 raw=enc(dict(schema="heptatorch.current110.semantic147-complete-byte-envelope.v2",compressed=pin(compressed),decoded=pin(decoded),whole_compressed_base64=base64.b64encode(compressed).decode()))
 restored=verify(raw)
 for name,b in restored.items():need((root/name).read_bytes()==b,"every archive member equals complete actual original")
 row=put(out,raw)
 print(json.dumps(dict(envelope=row,compressed=pin(compressed),decoded=pin(decoded),members={name:pin(b)for name,b in restored.items()},all_original_members_exact=True,full_SOURCE_admission=None),sort_keys=True))
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--input",required=True);p.add_argument("--output",required=True);main(p.parse_args())
