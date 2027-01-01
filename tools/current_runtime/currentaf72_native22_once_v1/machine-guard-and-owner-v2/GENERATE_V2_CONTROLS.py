#!/usr/bin/env python3
"""Create additive v2 controls; keep every installed CP179 v1 byte unchanged."""
import argparse,ast,hashlib,json
from pathlib import Path

PREFIX="tools/current_runtime/currentaf72_native22_once_v1"
OLD_COUNTS='profile["source_counts"] == {"functions": 4483, "blocks": 44388, "instructions": 210013, "units_planned": 64}'
NEW_COUNTS='profile["source_counts"] == {"functions": 4524, "blocks": 44594, "instructions": 210300, "units_planned": 64}'
NAMES={n:n[:-3]+".v2.py" for n in ("DERIVE_FORMAL_CONTROLS.py","PREPARE_CHAIN.py","LAUNCH_FORMAL_STAGE.py","PREPARE_NATIVE22_CI.py","AUDIT_NATIVE22_OUTPUT.py","RUN_NATIVE22_STAGE.py","VERIFY_CHECKOUT.py","PROTOCOL_PREFLIGHT.py")}
def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return (json.dumps(v,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def ident(b):return {**pin(b),"git_blob_sha":git(b)}
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--baseline",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 need(not a.output.exists(),"fresh additive delivery root");a.output.mkdir(parents=True)
 original={};changed={};relations={};pending={}
 for name in NAMES:original[name]=(a.baseline/PREFIX/name).read_bytes()
 bundle_raw=(a.baseline/PREFIX/"BUNDLE_INPUTS.json").read_bytes();bundle=json.loads(bundle_raw)
 expected={x["path"]:x for x in bundle["files"]}
 for name,b in original.items():need(pin(b)=={k:expected[PREFIX+"/"+name][k]for k in("bytes","sha256")} and git(b)==expected[PREFIX+"/"+name]["git_blob_sha"],"exact whole CP179 original "+name)
 def begin(name):pending[name]=[original[name].decode(),[]]
 def edit(name,before,after,count=1):
  text,edits=pending[name];need(before!=after and text.count(before)==count,"exact edit population "+name+" "+before[:100]);text=text.replace(before,after);edits.append({"before":before,"after":after,"count":count});pending[name]=[text,edits]
 def finish(name):
  text,edits=pending.pop(name);reverse=text
  for e in reversed(edits):need(reverse.count(e["after"])==e["count"],"exact inverse occurrence "+name);reverse=reverse.replace(e["after"],e["before"])
  need(reverse.encode()==original[name],"entire original source inverse "+name);ast.parse(text,filename=NAMES[name]);b=text.encode();changed[name]=b
  relations[name]={"original":ident(original[name]),"candidate":ident(b),"installed_original_path":PREFIX+"/"+name,"additive_candidate_path":PREFIX+"/"+NAMES[name],"edits":edits,"complete_before_utf8":original[name].decode(),"complete_after_utf8":text,"complete_forward_inverse":True}
 begin("DERIVE_FORMAL_CONTROLS.py")
 anchor='compact(actual_pin),1)])\n def tuple_text'
 replacement='compact(actual_pin),1),\n ('+repr(OLD_COUNTS)+','+repr(NEW_COUNTS)+',1)])\n def tuple_text'
 edit("DERIVE_FORMAL_CONTROLS.py",anchor,replacement);finish("DERIVE_FORMAL_CONTROLS.py")
 begin("AUDIT_NATIVE22_OUTPUT.py")
 helper='def continuous_owner(previous_endpoint,previous_raw,current_endpoint,current_raw):\n C.need(previous_raw==current_raw and C.enc({k:previous_endpoint[k]for k in("pointer","length","live")})==C.enc({k:current_endpoint[k]for k in("pointer","length","live")}),"entire adjacent actual Owner bytes pointer length live continuity")\n'
 edit("AUDIT_NATIVE22_OUTPUT.py","def audit(actual,root,prepared,N,P,wire,memory,lifetime,plans,oracle):",helper+"def audit(actual,root,prepared,N,P,wire,memory,lifetime,plans,oracle):")
 anchor='   left,right=owner(t["before"]),owner(t["after"])\n'
 edit("AUDIT_NATIVE22_OUTPUT.py",anchor,anchor+'   if j:continuous_owner(trace[j-1]["after"],endpoint_rows[-1][1],t["before"],left)\n')
 edit("AUDIT_NATIVE22_OUTPUT.py",'"Owner_endpoints":2*len(trace),"whole_owner_carriers"','"Owner_endpoints":2*len(trace),"adjacent_Owner_transitions":len(trace)-1,"whole_owner_carriers"')
 edit("AUDIT_NATIVE22_OUTPUT.py",'"Owner_endpoints":1284,"whole_unique_owner_carriers"','"Owner_endpoints":1284,"complete_adjacent_Owner_transitions":620,"whole_unique_owner_carriers"');finish("AUDIT_NATIVE22_OUTPUT.py")
 f0='"DERIVE_FORMAL_CONTROLS.py",(8730,"6f422aea635f22e285108c9e5f09de0fbf2fcd0c938c88f38c2464ba39bb7a80")'
 fp=pin(changed["DERIVE_FORMAL_CONTROLS.py"]);f1='"DERIVE_FORMAL_CONTROLS.v2.py",('+str(fp["bytes"])+',"'+fp["sha256"]+'")'
 for name in ("PREPARE_CHAIN.py","LAUNCH_FORMAL_STAGE.py","PREPARE_NATIVE22_CI.py","RUN_NATIVE22_STAGE.py"):
  begin(name);edit(name,f0,f1)
  own='C.PREFIX+"/'+name+'"'
  if own in pending[name][0]:edit(name,own,'C.PREFIX+"/'+NAMES[name]+'"')
  if name=="RUN_NATIVE22_STAGE.py":
   old='AUDITOR={"bytes":10948,"sha256":"b9651314976d7fac63b375352ffcdb01252b5a7c1636efdbde76fb2ac1611e8f"}'
   new='AUDITOR='+json.dumps(pin(changed["AUDIT_NATIVE22_OUTPUT.py"]),separators=(",",":"));edit(name,old,new)
   edit(name,'with_name("AUDIT_NATIVE22_OUTPUT.py")','with_name("AUDIT_NATIVE22_OUTPUT.v2.py")')
   anchor='  for row in watched.values():C.same(row)\n'
   edit(name,anchor,anchor+'  C.need(time.monotonic()<=deadline,"original1800-second whole stage after every complete input reread")\n')
  finish(name)
 begin("VERIFY_CHECKOUT.py")
 for before,after in [("/BUNDLE_INPUTS.json","/BUNDLE_INPUTS.v2.json"),("heptatorch-af72-original65-native22-once-v1","heptatorch-af72-original65-native22-once-v2"),("/TRIGGER.json","/TRIGGER.v2.json")]:edit("VERIFY_CHECKOUT.py",before,after)
 finish("VERIFY_CHECKOUT.py")
 begin("PROTOCOL_PREFLIGHT.py")
 raw=original["PROTOCOL_PREFLIGHT.py"].decode();tree=ast.parse(raw);nodes=[n for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="FIXED"for t in n.targets)];need(len(nodes)==1,"one whole protocol FIXED manifest")
 node=nodes[0];oldline=ast.get_source_segment(raw,node);fixed=ast.literal_eval(node.value)
 for name,newraw in changed.items():
  if name in fixed:del fixed[name];fixed[NAMES[name]]=pin(newraw)
 newline='FIXED='+json.dumps(fixed,separators=(",",":"));edit("PROTOCOL_PREFLIGHT.py",oldline,newline)
 for name,newname in NAMES.items():
  literal='"'+name+'"';count=pending["PROTOCOL_PREFLIGHT.py"][0].count(literal)
  if count:edit("PROTOCOL_PREFLIGHT.py",literal,'"'+newname+'"',count)
 finish("PROTOCOL_PREFLIGHT.py")
 def put(rel,b):
  p=a.output/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);need(p.read_bytes()==b,"whole new output reread");return {"path":rel,**ident(b)}
 rows=[]
 for name,b in changed.items():rows.append(put(PREFIX+"/"+NAMES[name],b))
 v2_bundle=json.loads(bundle_raw)
 for row in v2_bundle["files"]:
  name=row["path"][len(PREFIX)+1:]if row["path"].startswith(PREFIX+"/")else None
  if name in changed:row.update(path=PREFIX+"/"+NAMES[name],**ident(changed[name]))
 need(len(v2_bundle["files"])==68 and len({x["path"]for x in v2_bundle["files"]})==68,"same complete68 preflight population")
 v2_workflow_path=".github/workflows/heptatorch-af72-original65-native22-once-v2.yml";v2_bundle["workflow"]=v2_workflow_path
 bundle2=enc(v2_bundle);br=put(PREFIX+"/BUNDLE_INPUTS.v2.json",bundle2);rows.append(br)
 workflow_path=".github/workflows/heptatorch-af72-original65-native22-once-v1.yml";workflow_raw=(a.baseline/workflow_path).read_bytes();text=workflow_raw.decode();w_edits=[]
 def we(before,after,count=None):
  nonlocal text
  n=text.count(before);need(n>0 and(count is None or n==count),"exact workflow edit occurrence "+before);text=text.replace(before,after);w_edits.append({"before":before,"after":after,"count":n})
 we("heptatorch-af72-original65-native22-once-v1","heptatorch-af72-original65-native22-once-v2")
 we("heptatorch-af72-original65-native22-v1-","heptatorch-af72-original65-native22-v2-",1)
 we("/TRIGGER.json","/TRIGGER.v2.json",1)
 for name,newname in NAMES.items():
  if name in text:we(name,newname)
 we('--manifest-bytes '+str(len(bundle_raw)), '--manifest-bytes '+str(len(bundle2)),1);we(hashlib.sha256(bundle_raw).hexdigest(),hashlib.sha256(bundle2).hexdigest(),1)
 oldname='Complete af72 explicit source chain original65 machine64 and public native22 once';we(oldname,oldname+' v2 exact population and Owner continuity',1)
 reverse=text
 for e in reversed(w_edits):need(reverse.count(e["after"])==e["count"],"workflow full inverse count");reverse=reverse.replace(e["after"],e["before"])
 need(reverse.encode()==workflow_raw,"whole original workflow inverse");wdoc=json.loads(text);need(wdoc["concurrency"]=={"group":"heptatorch-af72-original65-native22-once-v2","cancel-in-progress":False},"independent non-cancelling v2 concurrency")
 need(wdoc["on"]=={"push":{"branches":["main"],"paths":[PREFIX+"/TRIGGER.v2.json"]}},"one distinct additive trigger")
 wr=put(v2_workflow_path,text.encode());rows.append(wr)
 trigger=json.loads((a.baseline/PREFIX/"TRIGGER.json").read_bytes());trigger["schema"]="heptatorch.af72.explicit-original65-machine64-native22-once-trigger.v2"
 trigger["workflow"]=wr;trigger["bundle"]=br;trigger["prior_failed_CI"]={"run_id":53126787313,"attempt":1,"head":"40599bb23ad2c1f91b7902d57a74c1f87bbbf3ac","machine_units_decoded":0,"first_refusal":"stale inline source_counts 4483/44388/210013 versus fixed af72 4524/44594/210300","old_run_retried":False}
 trigger["precise_changes"]=["One exact inline machine population update; source_origin_index is None and all14 limits retained byte for byte","Complete adjacent Owner bytes and type-sensitive pointer/length/live continuity","Original absolute1800 deadline rechecked after all whole input rereads"]
 trigger["new_CI_started_by_generator"]=False;trigger.pop("source_preparation_revision",None);rows.append(put(PREFIX+"/TRIGGER.v2.json",enc(trigger)))
 proof={"schema":"heptatorch.af72.additive-v2-machine-population-and-Owner-controls.full-inverses.v1","original_v1_all_bytes_preserved":True,"original_failed_CI":trigger["prior_failed_CI"],"source_controls":relations,"workflow":{"before":ident(workflow_raw),"after":ident(text.encode()),"edits":w_edits,"complete_before_utf8":workflow_raw.decode(),"complete_after_utf8":text,"complete_forward_inverse":True},"bundle":{"before":ident(bundle_raw),"after":ident(bundle2),"complete_before_utf8":bundle_raw.decode(),"complete_after_utf8":bundle2.decode(),"original_population":68,"new_population":68},"source_chain_manifest_unchanged":ident((a.baseline/PREFIX/"CHAIN_INPUTS.json").read_bytes()),"native_tools_executed":False,"model_executed":False,"new_CI_started":False,"qualification_inherited":False}
 rows.append(put(PREFIX+"/machine-guard-and-owner-v2/COMPLETE_CONTROL_INVERSES.json",enc(proof)))
 census={"schema":"heptatorch.af72.additive-v2.generated-payloads.v1","files":rows,"payload_count":len(rows),"payload_bytes":sum(x["bytes"]for x in rows),"new_CI_started":False};put("GENERATED_FILES.json",enc(census))
 print(json.dumps({"status":"PASS_GENERATED_COMPLETE_CONTROL_INVERSES_AND_AST_ONLY","files":len(rows),"bytes":census["payload_bytes"],"generator_native_execution":False,"output":str(a.output)},sort_keys=True))
if __name__=="__main__":main()
