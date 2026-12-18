#!/usr/bin/env python3
"""Reconstitute the previously frozen pure review inputs from immutable Git transports."""
import base64,copy,gzip,hashlib,json,sys
from pathlib import Path
R=Path("/dev/shm/heptatorch-audit-future35-recovery-r155-v2")
T=Path("/dev/shm/heptatorch-audit-future35-review-r155-v1")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 p=Path(p);need(p.is_file() and not p.is_symlink(),"whole ordinary transport");return p.read_bytes()
def item(p):
 j=json.loads(read(p));b=j["content"].encode();need("bytes" not in j or pin(b)=={k:j[k] for k in ("bytes","sha256")},"transport whole bytes")
 if "blob" in j:need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==j["blob"],"transport Git object")
 return j,b
def put(name,b):
 p=T/"inputs"/name;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(read(p)==b,"do not overwrite different retained input")
 else:p.write_bytes(b)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"pure isolated reconstruction")
 freeze_raw=read(T/"input-freeze.json");need(pin(freeze_raw)["sha256"]=="0d8daf1b0ccbcedb8f2970ab408e98ce43bea72fc7bf6f70ad05ffafdadb4c51","same old freeze")
 freeze=json.loads(freeze_raw);need(pin(read(T/"review.py"))==freeze["reviewer"],"same complete frozen reviewer")
 index=json.loads(read(R/"base188-archives-index.json"));description=index["files"]["overlay-package.json.gz.base64"]
 parts=[];offset=0
 for row in description["parts"]:
  _,raw=item(R/"transport"/(row["path"]+".json"));need(row["offset"]==offset and pin(raw)=={k:row[k] for k in ("bytes","sha256")},"exact part and offset");parts.append(raw);offset+=len(raw)
 joined=b"".join(parts);need(pin(joined)=={k:description[k] for k in ("bytes","sha256")},"entire base64 archive")
 zipped=base64.b64decode(b"".join(joined.split()),validate=True);need(pin(zipped)==index["package_gzip"],"entire old gzip")
 base_raw=gzip.decompress(zipped);need(pin(base_raw)==index["package_raw"],"entire old base package");base=json.loads(base_raw)
 _,transport=item(R/"transport"/"generator-supplement.json.gz.base64.json")
 need(pin(transport)==dict(bytes=518877,sha256="6d840742b4fd8d6d6284641f659638e1d6eb60f168f510598e22317bcd741484"),"exact original Generator supplement transport")
 graw=gzip.decompress(base64.b64decode(b"".join(transport.split()),validate=True));g=json.loads(graw)
 need(pin(base_raw)==g["base_package_raw"],"whole Generator parent")
 for name,text in g["files"].items():
  need(base["pins"][name]==g["previous_pins"][name],"exact prior source pin")
  body=base64.b64decode(text,validate=True);need(pin(body)==g["pins"][name],"complete Generator derived body")
  base["files"][name]=text;base["pins"][name]=g["pins"][name]
 base["candidate"]=g["candidate"];base["complete_preparation_report"]=g["complete_preparation_report"]
 if "final_schema" in g:base["schema"]=g["final_schema"]
 parent_raw=enc(base);need(pin(parent_raw)==freeze["files"]["parent-package.json"],"entire exact H2 parent");put("parent-package.json",parent_raw)
 for path in sorted((R/"transport").glob("input-*.json")):
  row,raw=item(path);put(row["name"],raw)
 for kind in ("f64","half"):
  row,raw=item(R/"transport"/(kind+"-source.tar.xz.b64.json"));put(kind+"-source.tar.xz.b64",raw)
 supplement_raw=gzip.decompress(base64.b64decode(b"".join(read(T/"inputs/supplement.json.gz.b64").split()),validate=True));put("supplement.json",supplement_raw)
 inverse_raw=gzip.decompress(base64.b64decode(b"".join(read(T/"inputs/whole-six-file-inverse.json.gz.b64").split()),validate=True));put("whole-six-file-inverse.json",inverse_raw)
 s=json.loads(supplement_raw);need(pin(parent_raw)==s["base_package_raw"],"complete future parent binding");final=copy.deepcopy(base)
 for name,text in s["files"].items():
  need(base["pins"][name]==s["previous_pins"][name],"future old complete pin")
  body=base64.b64decode(text,validate=True);need(pin(body)==s["pins"][name],"future complete derived pin")
  final["files"][name]=text;final["pins"][name]=s["pins"][name];put("overlay/"+name,body)
 final.update(candidate=s["candidate"],schema=s["final_schema"],complete_preparation_report=s["complete_preparation_report"])
 final_raw=enc(final);need(pin(final_raw)==s["final_package_raw"]==freeze["files"]["final-package.json"],"complete 20MB final package");put("final-package.json",final_raw)
 put("draft-report.json",enc(s["complete_preparation_report"]));put("draft-all52.json",enc(s["complete_preparation_report"]["all52_whole_inverse_and_forward_roundtrips"]))
 actual={str(p.relative_to(T/"inputs")):pin(read(p)) for p in sorted((T/"inputs").rglob("*")) if p.is_file()}
 need(actual==freeze["files"] and len(actual)==30,"all30 exact original immutable review inputs")
 report=dict(schema="heptatorch.future35-review-input-recovery.r155.v2",status="PASS_COMPLETE30_IMMUTABLE_REVIEW_INPUTS_RECOVERED",original_interrupted_freeze_terminal="UNKNOWN",old_directory_observed_absent=True,review_has_run=False,parent=pin(parent_raw),final=pin(final_raw),files=actual,base_archive_parts=len(parts),native_Torch_or_project_module_executed=False)
 (R/"recovery-report.json").write_bytes(enc(report));print(json.dumps({k:report[k] for k in ("status","base_archive_parts","review_has_run","parent","final")}),flush=True)
if __name__=="__main__":main()
