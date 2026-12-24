import sys
if sys.flags.optimize:raise RuntimeError("Python assertions must remain enabled")
"""Verify current HIA and nine complete component, snapshot, and donor inverses."""
import argparse,hashlib,json,os,stat,types
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def strict(p):
 p=Path(p);assert not any(x.is_symlink()for x in(p,*p.parents));fields=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode)and s.st_nlink==1
  identity=tuple(getattr(s,k)for k in fields);b=f.read();assert identity==tuple(getattr(os.fstat(f.fileno()),k)for k in fields)
 assert identity==tuple(getattr(p.stat(),k)for k in fields);return b
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--package",required=True);ap.add_argument("--inverse-output",required=True);a=ap.parse_args();R=Path(a.package).resolve();O=Path(a.inverse_output).absolute();assert not O.exists()and not any(p.is_symlink()for p in O.parents);O.mkdir(parents=True,mode=0o700)
 inventory=json.loads(strict(R/"RESTORATION.json"))["files"];assert{p.relative_to(R).as_posix()for p in R.rglob("*")if p.is_file()}==set(inventory)|{"RESTORATION.json"}
 for rel,e in inventory.items():assert pin(strict(R/rel))=={k:e[k]for k in("bytes","sha256")}and stat.S_IMODE((R/rel).stat().st_mode)==e["mode"]
 def get(e):
  assert e["path"]in inventory;b=strict(R/e["path"]);assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
 I=json.loads(strict(R/"SOURCE_INDEX.json"));Q=json.loads(strict(R/"PACKAGE.json"));D=json.loads(strict(R/"COMPOSITION.json"))
 current={n:get(e)for n,e in I["candidate"]["source"].items()};client={n:get(e)for n,e in I["candidate"]["client"].items()};assert len(current)==82 and len(client)==14
 for name,b in client.items():compile(b,name,"exec")
 rr="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";br="tools/current_runtime/build.py"
 assert pin(current[br])=={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
 M=types.ModuleType("fixed_builder");M.__file__=str(R/I["candidate"]["source"][br]["path"]);exec(compile(current[br],M.__file__,"exec"),M.__dict__);assert M.LIMITS==Q["limits"]
 def cb(p,e):
  b=strict(p);assert pin(b)["sha256"]==(e if isinstance(e,str)else e["sha256"])
  if isinstance(e,dict)and"bytes"in e:assert len(b)==e["bytes"]
  return b
 raw,units,summary=M.check_sources(json.loads(current[mr]),R/"candidate/tools/current_runtime/source",cb)
 P=M.parse_source(raw);defs=P["definitions"];assert len(defs)==4374 and len(units)==64 and raw==current[rr]
 owners={n:u["name"]for u,b,p in units if u["name"]not in M.SUPPORT for n in p["definitions"]}
 expected={label:(v["functions"],v["changed_functions"],v["new_functions"])for label,v in Q["parent_contracts"].items()}
 assert set(expected)=={"base","capacity","conv","adam","d9ff","cumulative_v2","cumulative_v3","forward","clone"}
 assert set(I["parents"])==set(D["parents"])==set(expected);results={}
 for label,entry in D["parents"].items():
  PI=I["parents"][label];old={n:get(e)for n,e in PI["source"].items()};oldcl={n:get(e)for n,e in PI["client"].items()}
  assert set(old)==set(current)and set(oldcl)==set(client)and current[br]==old[br]and len(old)==82 and len(oldcl)==14
  for name,b in oldcl.items():compile(b,name,"exec")
  restored={}
  for category,cur,prior,recname in(("source82",current,old,"source_inverse"),("client14",client,oldcl,"client_inverse")):
   assert set(entry[recname])==set(cur)
   restored[category]={}
   for rel,value in cur.items():
    e=entry[recname][rel];assert pin(value)==e["after"];b=value
    for edit in reversed(e["edits"]):
     before=get(edit["before"]);after=get(edit["after"]);at=edit["offset"];assert b[at:at+len(after)]==after;b=b[:at]+before+b[at+len(after):]
    assert b==prior[rel]and pin(b)==e["before"]
    forward=b
    for edit in e["edits"]:
     before=get(edit["before"]);after=get(edit["after"]);at=edit["offset"];assert forward[at:at+len(before)]==before;forward=forward[:at]+after+forward[at+len(before):]
    assert forward==value
    dest=O/label/category/rel;dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open("xb")as f:f.write(b);os.fchmod(f.fileno(),PI["source"if category=="source82"else"client"][rel]["mode"]);f.flush();os.fsync(f.fileno())
    restored[category][rel]=b
   assert restored[category]==prior
  priorraw,priorunits,priorsummary=M.check_sources(json.loads(old[mr]),O/label/"source82/tools/current_runtime/source",cb)
  PP=M.parse_source(priorraw);before=PP["definitions"];assert priorraw==old[rr]and len(before)==expected[label][0]and len(priorunits)==64
  assert set(before)<=set(defs)and all(P["signatures"][n]==PP["signatures"][n]for n in before)
  oldowners={n:u["name"]for u,b,p in priorunits if u["name"]not in M.SUPPORT for n in p["definitions"]};assert all(owners[n]==o for n,o in oldowners.items())and summary["module_dependencies"]==priorsummary["module_dependencies"]
  changed={n for n in before if defs[n]!=before[n]};added=set(defs)-set(before)
  assert len(changed)==expected[label][1]and len(added)==expected[label][2]and changed==set(entry["changed_functions"])and added==set(entry["new_functions"])
  for n,e in entry["changed_functions"].items():assert get(e["before"])==before[n]and get(e["after"])==defs[n]and e["owner"]==owners[n]
  for n,e in entry["new_functions"].items():assert get(e["definition"])==defs[n]and e["owner"]==owners[n]
  oldum={u["name"]:p for u,b,p in priorunits}
  import_changes={}
  for u,b,p in units:
   prior=oldum[u["name"]];assert set(prior["definitions"])<=set(p["definitions"])
   removed=sorted(set(prior["signatures"])-set(p["signatures"]));added_imports=sorted(set(p["imports"])-set(prior["imports"]))
   assert all(p["signatures"][n]==prior["signatures"][n]for n in set(prior["signatures"])&set(p["signatures"]))
   calls={n.decode()for body in p["definitions"].values()for n in M.CALL.findall(body)}
   for name in removed:
    assert name in prior["imports"]and name not in prior["definitions"]and name not in calls and name in defs
    assert prior["signatures"][name]==PP["signatures"][name]==P["signatures"][name]
   if removed or added_imports:import_changes[u["name"]]=dict(removed=removed,added=added_imports)
  assert import_changes==Q["parent_contracts"][label]["unit_import_changes"]
  results[label]={"source_files":82,"client_files":14,"functions":len(before),"changed_functions":sorted(changed),"new_functions":sorted(added),"changed_clients":sorted(n for n in client if client[n]!=oldcl[n]),"full_forward_and_reverse_exact":True}
 assert all(results[label]["changed_clients"]==Q["parent_contracts"][label]["changed_clients"]for label in expected)
 assert results["conv"]["changed_clients"]==["heptatorch/optim.py"]and results["base"]["changed_clients"]==["heptatorch/_functional.py","heptatorch/_tensor.py","heptatorch/nn.py","heptatorch/optim.py"]
 external=sum(t.decode()in p["imports"]for u,b,p in units for body in p["definitions"].values()for t in M.CALL.findall(body));assert external==Q["external_calls"]==24053
 result={"status":"PASS_COMPLETE_SOURCE_AND_NINE_REFERENCE_TREE_INVERSES","source_files":82,"client_files":14,"functions":4374,"units":64,"external_calls":external,"component_parent_count":9,"parents":results,"client_changes_explicit":True,"old_owners_ABIs_module_edges_and14limits_preserved":True,"native_or_Torch_executed":False}
 print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
