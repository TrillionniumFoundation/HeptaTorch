#!/usr/bin/env python3
"""Capture frozen cumprod reference source and review inputs; no Torch/HIA/native."""
from pathlib import Path
import base64,hashlib,json,os,stat,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");Q=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_cumprod_reference_v1");C=B/"continuation-inputs"
O=B/"cumprod156-reference-complete-source-handoff-v1"
CONTRACT="59eb29e29d486ca177c0d805b81ce75e46d030d4f0e9a0408643b36ac648b92c"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
watched={}
def read(p,pin=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link regular "+str(p))
 b=p.read_bytes();z=p.lstat()
 ident=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)
 need(ident(a)==ident(z)and len(b)==a.st_size and(pin is None or sha(b)==pin),"stable full input "+str(p))
 watched[str(p)]={"bytes":len(b),"sha256":sha(b),"mode":stat.S_IMODE(a.st_mode)}
 return b
def write(name,b):
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 return {"path":str(p),"bytes":len(b),"sha256":sha(b)}
def js(o):return(json.dumps(o,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
contract=json.loads(read(Q/"reference-contract.json",CONTRACT))
pins=dict(contract["local_inputs"]);pins["reference-contract.json"]=CONTRACT
need(len(pins)==31,"exact frozen31 files")
actual=set()
for root,dirs,files in os.walk(Q):
 for d in dirs:need(not(Path(root)/d).is_symlink(),"no linked directory")
 for name in files:actual.add((Path(root)/name).relative_to(Q).as_posix())
need(actual==set(pins),"complete source census")
files=[];mapping=[]
for name,pin in sorted(pins.items()):
 p=Q/name;b=read(p,pin);files.append({"role":"reference-source","relative_path":name,"physical_path":str(p),**watched[str(p)],"text":b.decode("utf-8")})
 if name.startswith("origins/cumsum-inputs/"):
  old=B/"HeptaTorch/tools/current_runtime/rankn_i64_cumsum_reference_v1"/name[len("origins/cumsum-inputs/"):]
  need(read(old,pin)==b,"whole original155 parent member")
  mapping.append({"original_path":str(old),"copied_path":str(p),**watched[str(p)]})
need(len(mapping)==23,"complete23 parent mapping")
extra=[["preparer","/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-rankn-i64-cumprod-reference-v1.py","7cc7fbb304841349d47b50563a8dc4ebb6ad9946dd851ea0e41ef6d8b0f39e2d"],["preparer-input","/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-rankn-i64-cumprod-reference-v1-input.json","3a5429a7524d7c299784b75a776236d7f977c29722eaac04026421d0990479e2"],["source-report","/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod-reference-source-v1/report.json","a4a53ef29dd148cc792ba9aae4bbbb2852be0eb5239bd178d6f0ea60f4b52d25"],["actual-source-authority","/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod-reference-source-v1/actual-authority-raw-v1.json","10164093c94b1269d3d78856283b58e01211ce30e5c59b70d0c13f7e8b1d81b8"],["new-reference-intent","/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/launch-cumprod156-fixed21422-reference-v1-intent.json","66d05569d1241fc29dce4b41c6d218a4f0c3df19ecb52176b2b88ed7749134a6"],["original-reference-intent","/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-cumsum155-fixed-reference-intent-v1.json","b2580cdd2648ad3524576f4929a3911431b6c1ffaabede967b4201bdd746faee"]]
for role,p,pin in extra:
 b=read(p,pin);files.append({"role":role,"relative_path":"review/"+Path(p).name,"physical_path":p,**watched[p],"text":b.decode("utf-8")})
payload={"schema":"heptatorch.cumprod156.reference-complete-source-handoff.v1","reference_source_files":31,"complete_original_parent_files":23,"files":files,"parent_mapping":mapping,"premeasurement_external":contract["finite_matrix_manifest"],"reference_not_started_by_packager":True,"Torch_executed":False,"HIA_or_native_executed":False}
raw=js(payload);compressed=zlib.compress(raw,9);need(zlib.decompress(compressed)==raw,"whole compression inverse")
for p,m in list(watched.items()):
 b=read(p,m["sha256"]);need(len(b)==m["bytes"]and watched[p]["mode"]==m["mode"],"complete before after")
O.mkdir(exist_ok=False)
payload_info=write("handoff.json",raw);zip_info=write("handoff.json.zlib",compressed)
chunks=[]
for i,start in enumerate(range(0,len(compressed),45000)):
 piece=compressed[start:start+45000];encoded=base64.b64encode(piece)
 need(base64.b64decode(encoded,validate=True)==piece,"canonical chunk")
 item=write("transport/chunk-%04d.b64"%i,encoded);item.update({"ordinal":i,"raw_bytes":len(piece),"raw_sha256":sha(piece)});chunks.append(item)
index={"schema":"heptatorch.complete-source.zlib-transport.v1","payload":payload_info,"compressed":zip_info,"chunks":chunks}
index_info=write("transport/index.json",js(index))
manifest={k:v for k,v in payload.items()if k!="files"};manifest["files"]=[{k:v for k,v in f.items()if k!="text"}for f in files]
manifest_info=write("manifest.json",js(manifest))
result={"status":"PASS_COMPLETE31_REFERENCE_SOURCE_AND23_PARENT_MAPPING_ONLY","files":len(files),"source_files":31,"parent_files":23,"all_bytes_modes_unchanged":True,"payload":payload_info,"manifest":manifest_info,"transport":index_info,"compressed":zip_info,"chunks":len(chunks),"reference_started":False}
write("report.json",js(result));print(json.dumps(result,sort_keys=True),flush=True)
