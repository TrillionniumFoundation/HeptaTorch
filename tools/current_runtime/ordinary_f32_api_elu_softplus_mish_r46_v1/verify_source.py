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
 assert len(current)==82 and len(client)==14 and set(I["parents"])==set(D["parent_inverses"])=={"base","c92","elu"}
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
 external=sum(t.decode()in p["imports"]for u,b,p in units for body in p["definitions"].values()for t in M.CALL.findall(body));assert external==Q["external_calls"]==23896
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
 assert len(parent_defs["base"])==len(parent_defs["elu"])==4328 and len(parent_defs["c92"])==4352
 changes={n for n in defs if defs[n]!=parent_defs["c92"][n]}
 assert changes==set(D["functions"])=={"native_celu_backward_word","native_f32_selu_backward_word","native_parameterized_elu_backward_word","publicinspect_typed_body_v1"}
 assert {n for n in client if client[n]!=parents["c92"][1][n]}=={"heptatorch/_tensor.py","heptatorch/nn.py"}
 def reverse(body,proof):
  assert pin(body)==proof["after"]
  for e in reversed(proof["edits"]):
   i=e["offset"];z=e["after"].encode();v=e["before"].encode();assert body[i:i+len(z)]==z;body=body[:i]+v+body[i+len(z):]
  assert pin(body)==proof["before"];return body
 for name,v in D["functions"].items():
  assert get(v["combined"])==defs[name]and v["owner"]==owners[name]
  for label in("base","c92","elu"):assert get(v[label])==parent_defs[label][name]
  if name=="publicinspect_typed_body_v1":
   assert reverse(defs[name],v["from_c92"])==parent_defs["c92"][name]
   assert reverse(defs[name],v["from_elu"])==parent_defs["elu"][name]and v["both_orders_equal"]
  else:assert v["direct_complete_donor_body"]and defs[name]==parent_defs["elu"][name]and parent_defs["c92"][name]==parent_defs["base"][name]
 for group in("units","client"):
  for name,v in D[group].items():
   before=get(v["before_file"]);after=get(v["after_file"]);assert reverse(after,v)==before
   rel=v["relative"]if group=="units"else name
   assert after==(current[rel]if group=="units"else client[rel])and before==parents["c92"][0 if group=="units"else 1][rel]
 newunits={u["name"]:p for u,b,p in units};added=[]
 assert set(D["units"])=={"scan3920v1_27","silu_inplace_f32_forward_v1"}
 for name,u in newunits.items():
  old=parent_units["c92"][name]
  assert u["exports"]==old["exports"]and set(u["definitions"])==set(old["definitions"])
  assert all(u["signatures"][n]==sig for n,sig in old["signatures"].items())
  before={owners[n]for n in old["imports"]if n in owners};after={owners[n]for n in u["imports"]if n in owners};assert before==after
  added.extend((name,n)for n in set(u["imports"])-set(old["imports"]))
 assert added==[("silu_inplace_f32_forward_v1","native_f32_softplus_precise_phase_exp_v1")]
 assert len(newunits["silu_inplace_f32_forward_v1"]["signatures"])==256
 classes={}
 for node in ast.parse(client["heptatorch/_tensor.py"]).body:
  if isinstance(node,ast.Assign)and len(node.targets)==1:
   t=node.targets[0]
   if isinstance(t,ast.Subscript)and isinstance(t.value,ast.Name)and t.value.id=="_GRAD_NODE_TYPES"and isinstance(t.slice,ast.Constant)and type(t.slice.value)is int and isinstance(node.value,ast.Name):
    assert t.slice.value not in classes;classes[t.slice.value]=node.value.id
 assert classes=={int(k):v for k,v in D["query_classes"].items()}and set(range(27,35))<=set(classes)
 result={"status":"PASS_COMPLETE_SOURCE_AND_THREE_PARENT_INVERSES","functions":4352,"units":64,"source_files":82,"client_files":14,"external_calls":external,"parents":results,"changed_from_c92":sorted(changes),"client_changed":["heptatorch/_tensor.py","heptatorch/nn.py"],"unchanged_client_files":12,"all_old_owner_ABIs_and_module_edges_preserved":True,"single_typed_import_added":added,"limits":Q["limits"],"native_not_executed":True}
 print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
