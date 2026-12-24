#!/usr/bin/env python3
"""Reconstruct the complete 4148-function source using only two whole-function changes."""
import argparse,copy,json,sys,types
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from portable import WATCH,archive,encoded,need,pin,put,read,source_inputs,stable,tree
p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--inputs-sha256",required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--base-source",type=Path);a=p.parse_args()
P=Path(__file__).resolve().parent;index,C=source_inputs(P,a.inputs_sha256);O=a.output.absolute();need(not O.exists(),"fresh output");O.mkdir(parents=True)
members=archive(read(P/"source-base.tar.xz"),C["archive_members"])
base={n:members["source62/"+n]for n in C["before_source62"]}
if a.base_source is not None:need(tree(a.base_source.absolute(),C["before_source62"])==base,"provided base equals all original 62 files")
for n,b in base.items():put(O/"base-source62"/n,b)
active={n:members["client14/"+n]for n in C["active_client14"]};original={n:members["original57-client14/"+n]for n in C["original57_client14"]}
for directory,files in(("client14",active),("original57-client14",original)):
 for n,b in files.items():put(O/directory/n,b)
after=dict(base);changes={}
for name,change in C["changes"].items():
 before=read(P/change["before"]);new=read(P/change["after"]);need(before!=new,"actual complete function change");changes[name]=(before,new)
 for relative in("tools/current_runtime/source/runtime.hepta",change["unit"]):
  need(after[relative].count(before)==1,"one whole function in "+relative);after[relative]=after[relative].replace(before,new,1)
after["tools/current_runtime/source/manifest.json"]=read(P/"delta/manifest.after.json")
need({n:pin(b)for n,b in after.items()}==C["after_source62"],"all final 62 files")
for n,b in after.items():put(O/"candidate"/n,b)
reverse={}
for n,b in after.items():
 restored=b
 if n.endswith(".hepta"):
  for before,new in changes.values():
   if new in restored:need(restored.count(new)==1,"one reverse whole function");restored=restored.replace(new,before,1)
 elif n=="tools/current_runtime/source/manifest.json":
  current=json.loads(b);old=json.loads(base[n]);normal=copy.deepcopy(current);normal["name"]=old["name"];normal["runtime"]=old["runtime"]
  if "expected_native_sha256"in old:normal["expected_native_sha256"]=old["expected_native_sha256"]
  need(len(normal["units"])==len(old["units"])==44,"same units")
  for entry,prior in zip(normal["units"],old["units"]):
   need(entry["name"]==prior["name"]and entry["path"]==prior["path"],"same owners")
   if entry["name"]in C["changed_units"]:
    entry["sha256"]=prior["sha256"]
    if "expected_object_sha256"in prior:entry["expected_object_sha256"]=prior["expected_object_sha256"]
  need(normal==old and encoded(normal)==base[n],"complete manifest inverse");restored=encoded(normal)
 need(restored==base[n],"whole source inverse: "+n);reverse[n]=restored;put(O/"reverse-source62"/n,restored)
for n,b in active.items():put(O/"reverse-client14"/n,b)
comp=types.ModuleType("fixed_highrank_composition");comp.__file__=str(P/"composition.py");exec(compile(read(P/"composition.py"),comp.__file__,"exec"),comp.__dict__);comp.Composition.bind=lambda self,p,e=None:read(p,e);prior=comp.Composition(O/"base-source62");final=comp.Composition(O/"candidate")
need(len(prior.old)==len(final.old)==4148 and list(prior.old)==list(final.old)and prior.ownership==final.ownership and len(prior.rows)==len(final.rows)==44,"same complete function and owner map")
need(prior.builder.LIMITS==final.builder.LIMITS==C["limits"],"all original 14 limits")
need({n for n in prior.old if prior.old[n]!=final.old[n]}==set(C["changes"]),"only the two complete functions")
for n in prior.old:need(prior.builder.HEADER.match(prior.old[n]).groups()==final.builder.HEADER.match(final.old[n]).groups(),"same ABI: "+n)
for n,(before,new)in changes.items():need(prior.old[n]==before and final.old[n]==new,"complete declared whole bodies")
need(prior.old["r41_selfmul_saved_check"].split(b"block capture(",1)[1]==final.old["r41_selfmul_saved_check"].split(b"block capture(",1)[1],"unchanged original F32 capture and marker")
external=sum(sum(t.decode()in parsed["imports"]for t in final.builder.CALL.findall(raw))for entry,raw,parsed in final.rows.values());need(external==21193,"complete external call count")
need(tree(O/"candidate",C["after_source62"])==after and tree(O/"reverse-source62",C["before_source62"])==base,"all source rereads");need(tree(O/"client14",C["active_client14"])==tree(O/"reverse-client14",C["active_client14"]),"complete client inverse");stable()
report={"schema":"heptatorch.f64-highrank.portable-source.r46.v1","status":"PASS_COMPLETE_SOURCE_AND_CLIENT_INVERSE","candidate":str(O/"candidate"),"client14":str(O/"client14"),"original57_client14":str(O/"original57-client14"),"functions":4148,"units":44,"external_calls":21193,"source_files":62,"active_client_files":14,"complete62_inverse":True,"complete14_inverse":True,"all_ABIs_owners_and_limits_unchanged":True,"changed_functions":sorted(changes),"all_other4146_whole_functions_unchanged":True,"source62":C["after_source62"],"limits":C["limits"],"expected_native":C["native"],"source_inputs":pin(read(P/"SOURCE_INPUTS.json")),"all_bound_bytes_and_nine_fields_unchanged":True,"inputs":WATCH,"native_executed":False,"full_pytorch_rewrite_complete":False}
rp=put(O/"SOURCE_PROOF.json",encoded(report));print(json.dumps({"status":report["status"],"report":rp,"candidate":report["candidate"],"client14":report["client14"]}),flush=True)
