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
 def get(e):
  assert e["path"]in inventory;b=strict(R/e["path"]);assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
 I=json.loads(strict(R/"SOURCE_INDEX.json"));Q=json.loads(strict(R/"PACKAGE.json"));D=json.loads(strict(R/"COMPOSITION.json"))
 current={n:get(e)for n,e in I["candidate"]["source"].items()};client={n:get(e)for n,e in I["candidate"]["client"].items()}
 assert len(current)==82 and len(client)==14 and set(I["parents"])==set(D["parent_inverses"])=={"avgpool-a2e76","f32-forward-shared-capacity","f32-clone-shared-capacity","f32-query-selector-capacity"}
 for name,b in client.items():compile(b,name,"exec")
 rr="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";br="tools/current_runtime/build.py"
 assert pin(current[br])=={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
 M=types.ModuleType("original_builder");M.__file__=str(R/I["candidate"]["source"][br]["path"]);exec(compile(current[br],M.__file__,"exec"),M.__dict__);assert M.LIMITS==Q["limits"]and len(M.LIMITS)==14
 def callback(p,e):
  b=strict(p);assert pin(b)["sha256"]==(e if isinstance(e,str)else e["sha256"])
  if isinstance(e,dict)and"bytes"in e:assert len(b)==e["bytes"]
  return b
 rt,units,summary=M.check_sources(json.loads(current[mr]),R/"candidate/tools/current_runtime/source",callback)
 assert rt==current[rr]and len(units)==64 and summary["functions"]==Q["functions"]==4372
 P=M.parse_source(rt);defs=P["definitions"];owners={n:u["name"]for u,b,p in units if u["name"]not in M.SUPPORT for n in p["definitions"]}
 assert set(defs)==set(owners)and len(defs)==4372
 external=sum(t.decode()in p["imports"]for u,b,p in units for body in p["definitions"].values()for t in M.CALL.findall(body));assert external==Q["external_calls"]==24210
 results={}
 for label,parent in I["parents"].items():
  old={n:get(e)for n,e in parent["source"].items()};oldcl={n:get(e)for n,e in parent["client"].items()};assert set(old)==set(current)and set(oldcl)==set(client)
  assert len(old)==82 and len(oldcl)==14 and old[br]==current[br]
  pr,us,ss=M.check_sources(json.loads(old[mr]),R/"parents"/label/"source82/tools/current_runtime/source",callback);assert pr==old[rr]and len(us)==64
  PP=M.parse_source(pr);pd=PP["definitions"];po={n:u["name"]for u,b,p in us if u["name"]not in M.SUPPORT for n in p["definitions"]}
  assert set(po)==set(pd)and all(owners[n]==po[n]and P["signatures"][n]==PP["signatures"][n]for n in set(pd)&set(defs))
  proof=D["parent_inverses"][label];rec={"source":{},"client":{}}
  for category,values,entries in(("source",current,parent["source"]),("client",client,parent["client"])):
   specs=proof[category];assert set(specs)==set(values)
   for rel,spec in specs.items():
    data=values[rel];assert pin(data)==spec["current"]
    if spec["kind"]=="literal":data=get(spec["before_file"])
    else:assert spec["kind"]=="same"
    assert pin(data)==spec["before"]and data==get(entries[rel]);rec[category][rel]=data
    dest=O/label/("source82"if category=="source"else"client14")/rel;dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open("xb")as f:f.write(data);os.fchmod(f.fileno(),entries[rel]["mode"]);f.flush();os.fsync(f.fileno())
    assert strict(dest)==data
  assert rec["source"]==old and rec["client"]==oldcl
  changed={n for n in set(pd)&set(defs)if defs[n]!=pd[n]};added=set(defs)-set(pd);removed=set(pd)-set(defs);clchanged={n for n in client if client[n]!=oldcl[n]}
  assert changed==set(proof["functions"])and added==set(proof["added_functions"])and removed==set(proof["removed_functions"])and clchanged==set(parent["client_changed"])
  assert removed==({"adam_f32_element_capacity_r46_v1","adam_f32_rsqrt_correction_r46_v1","adam_f32_rsqrt_popcount_r46_v1","adam_f32_rsqrt_quantized_r46_v1","adam_f32_sqrt_exha_r46_v1","adam_public_state_bind_r46_v1","adam_public_state_command_r46_v1","adam_public_state_tensor_r46_v1","conv2d_tracking_core_r46_v1","native_public_conv2d_r46_v1","native_public_conv2d_squeeze_r46_v1"}if label=="f32-query-selector-capacity"else set())
  for name,v in proof["functions"].items():assert get(v["before"])==pd[name]and get(v["after"])==defs[name]and v["owner"]==owners[name]==po[name]
  for name,v in proof["added_functions"].items():assert get(v["after"])==defs[name]and v["owner"]==owners[name]
  for name,v in proof["removed_functions"].items():assert get(v["before"])==pd[name]and v["owner"]==po[name]
  assert {n for n in current if current[n]!=old[n]}==set(parent["source_changed"])
  results[label]={"source_files":82,"client_files":14,"parent_functions":len(pd),"changed_functions":len(changed),"added_functions":len(added),"removed_functions":len(removed),"client_changed":sorted(clchanged),"whole_source_and_client_inverse":True,"all_common_owners_and_typed_ABIs_preserved":True}
 assert (results["avgpool-a2e76"]["parent_functions"],results["avgpool-a2e76"]["changed_functions"],results["avgpool-a2e76"]["added_functions"],results["avgpool-a2e76"]["removed_functions"])==(4369,18,3,0)
 assert len(results["avgpool-a2e76"]["client_changed"])==3 and len(results)==4
 result={"status":"PASS_COMPLETE_SOURCE_AND_FOUR_PARENT_INVERSES","functions":4372,"units":64,"source_files":82,"client_files":14,"external_calls":external,"parents":results,"original_typed_ABI_owners_preserved":True,"original14limits":Q["limits"],"native_not_executed":True}
 print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
