import sys
if sys.flags.optimize:raise RuntimeError("Python assertions must remain enabled")
"""Verify full HIA source and reconstruct each complete declared parent."""
import argparse,ast,hashlib,json,os,stat,types
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def strict(p):
 p=Path(p);assert not any(x.is_symlink()for x in(p,*p.parents))
 fields=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
  identity=tuple(getattr(s,k)for k in fields);b=f.read();assert identity==tuple(getattr(os.fstat(f.fileno()),k)for k in fields)
 assert identity==tuple(getattr(p.stat(),k)for k in fields);return b
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--package",required=True);ap.add_argument("--inverse-output",required=True);a=ap.parse_args()
 R=Path(a.package).resolve();O=Path(a.inverse_output).absolute();assert not O.exists()and not any(p.is_symlink()for p in O.parents);O.mkdir(parents=True,mode=0o700)
 inventory=json.loads(strict(R/"RESTORATION.json"))["files"]
 assert {p.relative_to(R).as_posix()for p in R.rglob("*")if p.is_file()}==set(inventory)|{"RESTORATION.json"}
 for rel,e in inventory.items():
  p=R/rel;assert pin(strict(p))=={k:e[k]for k in("bytes","sha256")}and stat.S_IMODE(p.stat().st_mode)==e["mode"]
 I=json.loads(strict(R/"SOURCE_INDEX.json"));Q=json.loads(strict(R/"PACKAGE.json"));D=json.loads(strict(R/"COMPOSITION.json"))
 def get(e):
  assert e["path"]in inventory;b=strict(R/e["path"]);assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
 current={n:get(e)for n,e in I["candidate"]["source"].items()};client={n:get(e)for n,e in I["candidate"]["client"].items()}
 assert len(current)==82 and len(client)==14 and set(I["parents"])==set(D["parent_inverses"])=={"base","mother","capacity","prelu"}
 for name,b in client.items():compile(b,name,"exec")
 rr="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";br="tools/current_runtime/build.py"
 assert pin(current[br])=={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
 M=types.ModuleType("original_builder");M.__file__=str(R/I["candidate"]["source"][br]["path"]);exec(compile(current[br],M.__file__,"exec"),M.__dict__);assert M.LIMITS==Q["limits"]
 def callback(p,e):
  b=strict(p);assert pin(b)["sha256"]==(e if isinstance(e,str)else e["sha256"])
  if isinstance(e,dict)and"bytes"in e:assert len(b)==e["bytes"]
  return b
 rt,units,summary=M.check_sources(json.loads(current[mr]),R/"candidate/tools/current_runtime/source",callback)
 assert rt==current[rr]and len(units)==64 and summary["functions"]==Q["functions"]==4352
 P=M.parse_source(rt);defs=P["definitions"];owners={n:u["name"]for u,b,p in units if u["name"]not in M.SUPPORT for n in p["definitions"]}
 assert set(defs)==set(owners)and len(defs)==4352
 external=sum(t.decode()in p["imports"]for u,b,p in units for body in p["definitions"].values()for t in M.CALL.findall(body));assert external==Q["external_calls"]==24060
 results={};parents={};parent_defs={};parent_units={}
 for label,parent in I["parents"].items():
  old={n:get(e)for n,e in parent["source"].items()};oldcl={n:get(e)for n,e in parent["client"].items()};assert set(old)==set(current)and set(oldcl)==set(client)
  assert len(old)==82 and len(oldcl)==14 and old[br]==current[br]
  pr,us,ss=M.check_sources(json.loads(old[mr]),R/"parents"/label/"source82/tools/current_runtime/source",callback)
  assert pr==old[rr]and len(us)==64
  PP=M.parse_source(pr);pd=PP["definitions"];po={n:u["name"]for u,b,p in us if u["name"]not in M.SUPPORT for n in p["definitions"]}
  assert set(po)==set(pd)and all(owners[n]==po[n]and P["signatures"][n]==PP["signatures"][n]for n in pd)
  rec={"source":{},"client":{}}
  for category,values,entries in(("source",current,parent["source"]),("client",client,parent["client"])):
   specifications=D["parent_inverses"][label][category];assert set(specifications)==set(values)
   for rel,spec in specifications.items():
    b=values[rel];assert pin(b)==spec["current"]
    if spec["kind"]=="literal":b=get(spec["before_file"])
    elif spec["kind"]=="functions":
     assert category=="source";cd=M.parse_source(b,unit=rel!=rr)["definitions"];parts=[]
     for piece in spec["pieces"]:
      if "gap"in piece:assert set(piece)=={"gap"};parts.append(piece["gap"].encode())
      else:
       body=get(piece["before_file"])if"before_file"in piece else cd[piece["function"]]
       assert pin(body)==piece["before"];parts.append(body)
     b=b"".join(parts)
    else:assert spec["kind"]=="same"
    assert pin(b)==spec["before"]and b==get(entries[rel]);rec[category][rel]=b
    dest=O/label/("source82"if category=="source"else"client14")/rel;dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open("xb")as f:f.write(b);os.fchmod(f.fileno(),entries[rel]["mode"]);f.flush();os.fsync(f.fileno())
    assert strict(dest)==b
  assert rec["source"]==old and rec["client"]==oldcl
  source_changes={n for n in current if current[n]!=old[n]};client_changes={n for n in client if client[n]!=oldcl[n]}
  assert source_changes==set(parent["source_changed"])and client_changes==set(parent["client_changed"])
  results[label]={"source_files":82,"client_files":14,"changed_functions":sum(defs[n]!=pd[n]for n in pd),"removed_functions":len(set(defs)-set(pd)),"whole_source_and_client_inverse":True,"all_old_owners_and_typed_ABIs_preserved":True}
  parents[label]=(old,oldcl);parent_defs[label]=pd;parent_units[label]={u["name"]:p for u,b,p in us}
 assert all(len(pd)==4352 for pd in parent_defs.values())
 changes={n for n in defs if defs[n]!=parent_defs["mother"][n]}
 union={n for n in defs if defs[n]!=parent_defs["base"][n]}
 assert changes=={"hardswish_inplace_phase32_r46_v1","native_f32_silu_inplace_word_v1","native_f32_tanhshrink","opt_in_round_or_frac_f32_word","layernorm_dispatch_saved_failure_r46_v1","layernorm_saved_source_bridge_r46_v1","publicinspect_typed_body_v1"}
 assert union==set(D["functions"])==changes|{"native_f32_tanhshrink_backward_word","native_f32_tanhshrink_tanh_word"}
 assert {n for n in client if client[n]!=parents["mother"][1][n]}=={"heptatorch/_functional.py","heptatorch/_tensor.py","heptatorch/nn.py"}
 def reverse(body,proof):
  assert pin(body)==proof["after"]
  for e in reversed(proof["edits"]):
   i=e["offset"];z=e["after"].encode();v=e["before"].encode();assert body[i:i+len(z)]==z;body=body[:i]+v+body[i+len(z):]
  assert pin(body)==proof["before"];return body
 def forward(body,proof):
  assert pin(body)==proof["before"]
  for e in proof["edits"]:
   i=e["offset"];z=e["before"].encode();v=e["after"].encode();assert body[i:i+len(z)]==z;body=body[:i]+v+body[i+len(z):]
  assert pin(body)==proof["after"];return body
 for name,v in D["functions"].items():
  assert get(v["combined"])==defs[name]and v["owner"]==owners[name]
  for label in("base","mother","capacity","prelu"):assert get(v[label])==parent_defs[label][name]
  if name=="publicinspect_typed_body_v1":
   orders=v["both_query_orders"];assert len(orders)==2 and v["both_orders_byte_equal"]and orders==D["both_query_orders"]
   import itertools
   assert set(orders)=={"+".join(a)for a in itertools.permutations(("mother","prelu"))}
   for key,order in orders.items():
    assert [x["donor"]for x in order["steps"]]==key.split("+")and order["after"]==pin(defs[name])
    body=parent_defs["base"][name]
    for step in order["steps"]:body=forward(body,step)
    assert body==defs[name]
    for step in reversed(order["steps"]):body=reverse(body,step)
    assert body==parent_defs["base"][name]and order["all_whole_inverse"]
  else:
   donor=v["direct_complete_donor"];assert donor in("capacity","prelu")and defs[name]==parent_defs[donor][name]
   assert donor==("prelu"if name in("layernorm_dispatch_saved_failure_r46_v1","layernorm_saved_source_bridge_r46_v1")else"capacity")
 for rel,v in D["client"].items():
  before=get(v["before_file"]);after=get(v["after_file"]);assert reverse(after,v)==before
  assert before==parents["mother"][1][rel]and after==client[rel]
  if "from_prelu"in v:assert reverse(after,v["from_prelu"])==parents["prelu"][1][rel]
  else:assert after==parents["prelu"][1][rel]
 newunits={u["name"]:p for u,b,p in units};added=[];removed=[]
 assert set(D["units"])=={"hardswish_inplace_math_r46_v1","scan3920v1_05","silu_inplace_f32_forward_v1","scan3920v1_27","layernorm_interface_r46_v1"}
 for name,u in newunits.items():
  old=parent_units["mother"][name]
  assert u["exports"]==old["exports"]and set(u["definitions"])==set(old["definitions"])
  assert all(u["signatures"][n]==old["signatures"][n]for n in set(u["signatures"])&set(old["signatures"]))
  before_edges={owners[n]for n in old["imports"]if n in owners};after_edges={owners[n]for n in u["imports"]if n in owners};assert before_edges==after_edges
  new_imports=sorted(set(u["imports"])-set(old["imports"]));old_imports=sorted(set(old["imports"])-set(u["imports"]))
  assert new_imports==(["mish_phase32_r46_v1"]if name=="hardswish_inplace_math_r46_v1"else["native_softmax_exact_sub"]if name=="silu_inplace_f32_forward_v1"else[])
  assert old_imports==(["subf"]if name=="silu_inplace_f32_forward_v1"else[])
  assert all(not(set(old_imports)&targets)for targets in u["calls"].values())
  added.extend((name,n)for n in new_imports);removed.extend((name,n)for n in old_imports)
  if name in D["units"]:
   delta=D["units"][name];rel=delta["relative"]
   assert get(delta["before_file"])==parents["mother"][0][rel]and get(delta["after_file"])==current[rel]
   assert delta["imports_added"]==new_imports and delta["imports_removed"]==old_imports
   assert delta["signatures_before"]==len(old["signatures"])and delta["signatures_after"]==len(u["signatures"])
 assert len(newunits["silu_inplace_f32_forward_v1"]["signatures"])==256
 fraction=D["capacity_frac_proof"];assert fraction["caller"]=="opt_in_round_or_frac_f32_word"
 before=get(fraction["before"]);after=get(fraction["after"]);assert before==parent_defs["mother"][fraction["caller"]]and after==defs[fraction["caller"]]
 for name,e in fraction["donors"].items():assert get(e)==defs[name]==parent_defs["mother"][name]
 steps=[get(e)for e in fraction["steps"]];assert len(steps)==4
 assert fraction["formal_to_actual"]=={"v0":"wd","v1":"td"}and fraction["SSA_map"]=={"v0":"wd","v1":"td","v2":"capacity_sub_sign","v3":"capacity_sub_negated","v4":"out"}
 assert steps[0]==b'  out:u64 = call(wd,td) {"function":"subf"}\n'
 assert steps[1]==steps[0].replace(b'"subf"',b'"mish_log32_subf_r46_v1"')
 assert defs["subf"]==b'fn subf(v0:u64,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:u64,v1:u64)\n  reused:u64 = call(v0,v1) {"function":"mish_log32_subf_r46_v1"}\n  ret(reused)\nend\n'
 assert defs["addf"]==defs["subf"].replace(b'fn subf(',b'fn addf(').replace(b'"mish_log32_subf_r46_v1"',b'"mish_log32_addf_r46_v1"')
 import re
 private=defs["mish_log32_subf_r46_v1"].decode().splitlines(keepends=True)
 assert len(private)==7 and private[-2]=="  ret(v4)\n"
 operations="".join(private[2:-2])
 mapped=re.sub(r"\b(v[0-4])\b",lambda m:fraction["SSA_map"][m.group()],operations).encode()
 assert mapped==steps[2]and steps[3]==steps[2].replace(b'"mish_log32_addf_r46_v1"',b'"addf"')
 body=before
 for prior,next_body in zip(steps,steps[1:]):
  assert body.count(prior)==1;body=body.replace(prior,next_body)
 assert body==after
 for prior,next_body in reversed(list(zip(steps,steps[1:]))):
  assert body.count(next_body)==1;body=body.replace(next_body,prior)
 assert body==before
 classes={}
 for node in ast.parse(client["heptatorch/_tensor.py"]).body:
  if isinstance(node,ast.Assign)and len(node.targets)==1:
   t=node.targets[0]
   if isinstance(t,ast.Subscript)and isinstance(t.value,ast.Name)and t.value.id=="_GRAD_NODE_TYPES"and isinstance(t.slice,ast.Constant)and type(t.slice.value)is int and isinstance(node.value,ast.Name):
    assert t.slice.value not in classes;classes[t.slice.value]=node.value.id
 assert classes=={int(k):v for k,v in D["query_classes"].items()}and set(range(27,35))|{36,37,38}<=set(classes)
 assert D["softsign_existing_class"]==14 and D["tanhshrink_existing_class"]==13 and D["both_query_orders_equal"]
 result={"status":"PASS_COMPLETE_SOURCE_AND_FOUR_PARENT_INVERSES","functions":4352,"units":64,"source_files":82,"client_files":14,"external_calls":external,"parents":results,"changed_from_fa36":sorted(changes),"union_changed_from_3cfc":sorted(union),"client_changed":["heptatorch/_functional.py","heptatorch/_tensor.py","heptatorch/nn.py"],"unchanged_client_files":11,"all_old_owner_ABIs_and_module_edges_preserved":True,"typed_imports_added":added,"typed_imports_removed":removed,"both_query_orders_equal":True,"complete_Frac_sub_parameters_return_and_whole_body_inverse":True,"limits":Q["limits"],"native_not_executed":True}
 print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
