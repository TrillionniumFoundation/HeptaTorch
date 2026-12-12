#!/usr/bin/env python3
"""Capture complete independent cumprod pure source/provenance; no numerical replay or execution."""
from pathlib import Path
import base64,hashlib,json,os,stat,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");Q=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_cumprod_pure_v1");C=B/"continuation-inputs"
O=B/"cumprod156-pure-complete-source-handoff-v1"
CONTRACT="bb890d0a0508ef42971db7fe991770fd6ef200d6102a8ac4d2498b88eed53e91"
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
contract=json.loads(read(Q/"source-contract.json",CONTRACT))
P=Q.with_name("rankn_i64_cumsum_pure_v1")
parent=json.loads(read(P/"source-contract.json",contract["parent_pure_contract_sha256"]))
files=[];mapping=[]
for root,source_contract,contract_name,role in (
 (Q,contract,"source-contract.json","pure-source"),
 (P,parent,"source-contract.json","whole-parent20")):
 pins=dict(source_contract["local_inputs"])
 pins[contract_name]={"sha256":CONTRACT if root==Q else contract["parent_pure_contract_sha256"]}
 need(len(pins)==20,"exact frozen20 source files")
 actual=set()
 for directory,dirs,members in os.walk(root):
  for d in dirs:need(not(Path(directory)/d).is_symlink(),"no linked directory")
  for name in members:actual.add((Path(directory)/name).relative_to(root).as_posix())
 need(actual==set(pins),"whole source census "+str(root))
 for name,pin in sorted(pins.items()):
  p=root/name;b=read(p,pin["sha256"]);record=watched[str(p)]
  need(all(record[k]==v for k,v in pin.items()),"complete source bytes and physical modes")
  files.append({"role":role,"relative_path":role+"/"+name,"physical_path":str(p),**record,"text":b.decode("utf-8")})
  if root==P:mapping.append({"original_path":str(p),**record})
need(len(mapping)==20,"all20 whole parent source files")
inverse=json.loads(read(Q/"successor-code-derivation.json",contract["local_inputs"]["successor-code-derivation.json"]["sha256"]))
need(set(inverse["files"])=={"lineage.py","read_record.py","source_controls.py"},"all3 complete changed source files")
for name,row in inverse["files"].items():
 old=read(P/name);new=read(Q/name);need(old.decode()==row["before_text"]and new.decode()==row["after_text"],"complete before/after")
 text=old.decode()
 for edit in row["semantic_edits"]:
  need(text.count(edit["before"])==edit["count"],"every literal before occurrence")
  text=text.replace(edit["before"],edit["after"])
 need(text.encode()==new,"whole forward derivation")
 for edit in reversed(row["semantic_edits"]):
  need(text.count(edit["after"])==edit["count"],"every literal inverse occurrence")
  text=text.replace(edit["after"],edit["before"])
 need(text.encode()==old,"whole reverse derivation")
for name in("evidence.py","replay.py","boundary.py","transport.py"):
 need(read(Q/name)==read(P/name),"four original decoder modules byte identical")
extra=[["preparer","/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-runtime-cumprod156-pure-v1.py","c2f3e402082373e10b963bf698b04a1d70cc18a96045360bc5b007130d417750"],["preparer-inverse","/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-runtime-cumprod156-pure-v1-derivation.json","0e99592233cf50402d60ec699e0cb284dedb70e3b6cc3699d4e29049f3177f3b"],["complete-preparation-input","/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-cumprod156-pure-fixed-inputs-v1.json","af06d45fedb8068d0651dbb165172a23d902cc9413d9f925c3d471231b504276"],["source-preparation-report","/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod1437-pure-preparation-v1/report.json","1c3a5c4e416d91804224f30bf8e3258b4f6ff3046e30ab694ae24e923a514074"],["source-preparation-authority","/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod1437-pure-preparation-v1/actual-authority-raw-v1.json","55b5a31d63e8c9141b53d57e4b4790bfebff403d7a5f11ef935bed595d8b9f54"],["source-report","/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod1437-pure-source-controls-v1/report.json","91127b1291b1c5fb00778c8f894f4675e720b58c90c59cbca9b09dd683931221"],["actual-source-authority","/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod1437-pure-source-controls-v1/actual-authority-raw-v1.json","68600d56e9be776775ba7d5a55ea1d0f545a6301a6206463c1ff3d1ee7720c88"],["new-pure-intent","/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-cumprod1437-full21422-pure-intent-v1.json","2e5cc892ee1508dea0ae3f79fdf04345fc56de3b415d0ef6d3d4f2fb8b02dc25"],["original-pure-intent","/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-cumsum1431-full21422-pure-intent-v1.json","593ad32958acfbc1120a025161656aada64ec60e56e0de7c4b8c215ef4936531"],["original-source-authority","/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumsum1431-pure-source-controls-v1/actual-authority-raw-v1.json","8a8219bf852be88ade32cb875e8c511460f7bf6f3f62dd17844ffcd8abca8035"],["actual-native-authority","/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod1437-native-authority-v1/actual-authority-raw-v1.json","b6325609fe90839043bbcba0e5b24286fa74f40ac3473bb32d038f78951adc18"],["actual-native-report","/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-cumprod1437-native-qualification-v1/report.json","f0369cc848bf11656a746afe0b1d9a1421c91a4e7c0ef9d52184713a91ad0571"],["source-control-intent","/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-cumprod156-pure-source-controls-intent-v1.json","c01f72ed851a7be033d4034f2432ab30369c060bb4625bb032f0a0fb19e47b60"],["preparation-intent","/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/runtime-cumprod156-pure-source-preparation-intent-v1.json","3d169d81eb815221318fd93802a8d8787efa6a740ea2b0a2a58e92a9fef139ac"]]
for role,p,pin in extra:
 b=read(p,pin);files.append({"role":role,"relative_path":"review/"+role+"/"+Path(p).name,"physical_path":p,**watched[p],"text":b.decode("utf-8")})
# This exact packaging controller and its entire origin remain reviewable.
self_path=Path(__file__).absolute();derivation_path=self_path.with_name("prepare-cumprod156-pure-complete-source-handoff-v1-derivation.json")
derivation_raw=read(derivation_path);derivation=json.loads(derivation_raw)
self_raw=read(self_path,derivation["derived"]["sha256"])
origin_raw=read(Path(derivation["origin"]["path"]),derivation["origin"]["sha256"])
restored=self_raw.decode("utf-8")
for edit in reversed(derivation["edits"]):
 need(restored.count(edit["after"])==edit["count"],"whole handoff controller inverse occurrence")
 restored=restored.replace(edit["after"],edit["before"])
need(restored.encode()==origin_raw,"whole original handoff controller restored")
for role,p,b in(("handoff-controller",self_path,self_raw),("handoff-controller-inverse",derivation_path,derivation_raw),("handoff-controller-origin",Path(derivation["origin"]["path"]),origin_raw)):
 files.append({"role":role,"relative_path":"review/"+role+"/"+p.name,"physical_path":str(p),**watched[str(p)],"text":b.decode("utf-8")})
payload={"schema":"heptatorch.cumprod156.pure-complete-source-handoff.v1","pure_source_files":20,"complete_original_parent_files":20,"recursive_intermediate_files":16,"recursive_original_files":80,"files":files,"parent_mapping":mapping,"native_record_external":{"path":contract["native_record_directory"],"files":18360,"native_report_sha256":contract["native_report_sha256"],"not_copied_here":True},"recursive_sources_external":True,"source_contract_sha256":CONTRACT,"three_complete_module_inverses_verified":True,"four_decoder_modules_unchanged":True,"pure_replay_not_started_by_packager":True,"Torch_executed":False,"HIA_or_native_executed":False}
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
result={"status":"PASS_COMPLETE20_PURE_SOURCE_AND20_PARENT_MAPPING_ONLY","files":len(files),"source_files":20,"parent_files":20,"all_bytes_modes_unchanged":True,"payload":payload_info,"manifest":manifest_info,"transport":index_info,"compressed":zip_info,"chunks":len(chunks),"pure_replay_started":False}
write("report.json",js(result));print(json.dumps(result,sort_keys=True),flush=True)
