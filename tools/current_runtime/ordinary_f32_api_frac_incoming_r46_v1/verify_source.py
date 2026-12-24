import sys
if sys.flags.optimize:raise RuntimeError("Python assertions must remain enabled")
"""Verify the Frac repair and recursively reconstruct the complete frozen source parents."""
import argparse,hashlib,json,os,stat,subprocess,types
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
 I=json.loads(strict(R/"SOURCE_INDEX.json"));Q=json.loads(strict(R/"PACKAGE.json"));D=json.loads(strict(R/"COMPOSITION.json"));base=I["parent4b2f"]
 current={n:get(e)for n,e in I["candidate"]["source"].items()};client={n:get(e)for n,e in I["candidate"]["client"].items()}
 assert len(current)==82 and len(client)==14
 for name,b in client.items():compile(b,name,"exec")
 parent=O/"parent4b2f";parent.mkdir()
 for rel,e in base["files"].items():
  b=get(dict(e,path="parent4b2f/"+rel));dest=parent/rel;dest.parent.mkdir(parents=True,exist_ok=True)
  with dest.open("xb")as f:f.write(b);os.fchmod(f.fileno(),e["mode"]);f.flush();os.fsync(f.fileno())
 (parent/"RESTORATION.json").write_text(json.dumps({"files":base["files"]},sort_keys=True,indent=2)+"\n")
 verifier=Path(__file__).with_name("verify_parent4b2f.py");assert pin(strict(verifier))==Q["parent_source_verifier"]
 proc=subprocess.run([sys.executable,"-I","-B","-S",str(verifier),"--package",str(parent),"--inverse-output",str(O/"four-ancestors")],stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={"PATH":""},timeout=300)
 (O/"parent-verify.stdout").write_bytes(proc.stdout);(O/"parent-verify.stderr").write_bytes(proc.stderr);assert proc.returncode==0 and not proc.stderr
 ancestor=json.loads(proc.stdout);assert ancestor["status"]=="PASS_COMPLETE_SOURCE_AND_FOUR_PARENT_INVERSES"
 PI=json.loads(strict(parent/"SOURCE_INDEX.json"));old={n:strict(parent/e["path"])for n,e in PI["candidate"]["source"].items()};oldcl={n:strict(parent/e["path"])for n,e in PI["candidate"]["client"].items()}
 assert set(current)==set(old)and client==oldcl
 rr="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";br="tools/current_runtime/build.py"
 assert pin(current[br])=={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}and current[br]==old[br]
 M=types.ModuleType("fixed_builder");M.__file__=str(R/I["candidate"]["source"][br]["path"]);exec(compile(current[br],M.__file__,"exec"),M.__dict__);assert M.LIMITS==Q["limits"]
 def cb(p,e):
  b=strict(p);assert pin(b)["sha256"]==(e if isinstance(e,str)else e["sha256"])
  if isinstance(e,dict)and"bytes"in e:assert len(b)==e["bytes"]
  return b
 raw,units,summary=M.check_sources(json.loads(current[mr]),R/"candidate/tools/current_runtime/source",cb)
 oldraw,oldunits,oldsummary=M.check_sources(json.loads(old[mr]),parent/"candidate/tools/current_runtime/source",cb)
 P=M.parse_source(raw);PP=M.parse_source(oldraw);defs=P["definitions"];before=PP["definitions"];assert len(defs)==len(before)==4352 and len(units)==len(oldunits)==64 and raw==current[rr]and oldraw==old[rr]
 owners={n:u["name"]for u,b,p in units if u["name"]not in M.SUPPORT for n in p["definitions"]};oldowners={n:u["name"]for u,b,p in oldunits if u["name"]not in M.SUPPORT for n in p["definitions"]}
 assert owners==oldowners and P["signatures"]==PP["signatures"]
 name="expm1_previous_incoming_describe";assert{n for n in defs if defs[n]!=before[n]}=={name}and D["function"]["name"]==name
 f=D["function"];assert get(f["before_file"])==before[name]and get(f["after_file"])==defs[name]and f["owner"]==owners[name]
 edit=f["edit"];i=edit["offset"];a=edit["before"].encode();b=edit["after"].encode()
 assert before[name][i:i+len(a)]==a and before[name][:i]+b+before[name][i+len(a):]==defs[name]
 assert defs[name][i:i+len(b)]==b and defs[name][:i]+a+defs[name][i+len(b):]==before[name]
 assert 'frac_alias_graph:u64 = const() {"value":55}'in edit["after"]and 'frac_alias_dtype_offset:u64 = const() {"value":576}'in edit["after"]and 'frac_alias_rank_limit:u64 = const() {"value":4}'in edit["after"]
 assert not any(x in edit["after"]for x in("putw","store.","version"))
 restored={}
 assert set(D["inverse"])==set(current)
 for rel,e in D["inverse"].items():
  value=current[rel];assert pin(value)==e["after"]
  if e["kind"]=="function":
   assert value.count(defs[name])==1;value=value.replace(defs[name],before[name],1)
  elif e["kind"]=="manifest":
   assert rel==mr;value=old[rel]
  else:assert e["kind"]=="same"
  assert value==old[rel]and pin(value)==e["before"];restored[rel]=value
 assert restored==old and set(n for n in current if current[n]!=old[n])==set(D["source_changed"])
 oldum={u["name"]:p for u,b,p in oldunits}
 for u,b,p in units:
  prior=oldum[u["name"]];assert p["imports"]==prior["imports"]and p["exports"]==prior["exports"]and p["signatures"]==prior["signatures"]and set(p["definitions"])==set(prior["definitions"])
 external=sum(t.decode()in p["imports"]for u,b,p in units for body in p["definitions"].values()for t in M.CALL.findall(body));assert external==Q["external_calls"]==24060
 result={"status":"PASS_COMPLETE_SOURCE_PARENT_AND_FOUR_ANCESTOR_INVERSES","source_files":82,"client_files":14,"functions":4352,"units":64,"external_calls":external,"changed_functions":[name],"all14_clients_unchanged":True,"old_owners_ABIs_module_edges_and14limits_preserved":True,"complete_parent82_inverse":True,"recursive_four_parent_verification":ancestor,"native_or_Torch_executed":False}
 print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
