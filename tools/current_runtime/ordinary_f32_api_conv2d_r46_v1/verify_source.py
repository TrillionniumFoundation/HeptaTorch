import sys
if sys.flags.optimize:raise RuntimeError("Python assertions must remain enabled")
"""Verify the complete Conv2d source, immediate inverse and four foundation inverses."""
import argparse,ast,hashlib,json,os,stat,subprocess,types
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def strict(p,e=None):
 p=Path(p);assert not any(x.is_symlink()for x in(p,*p.parents))
 fields=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;identity=tuple(getattr(s,k)for k in fields);b=f.read();assert identity==tuple(getattr(os.fstat(f.fileno()),k)for k in fields)
 assert identity==tuple(getattr(p.stat(),k)for k in fields)
 if isinstance(e,str):assert pin(b)["sha256"]==e
 elif e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")}
 return b
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--package",required=True);ap.add_argument("--inverse-output",required=True);a=ap.parse_args()
 R=Path(a.package).absolute();O=Path(a.inverse_output).absolute();assert not O.exists()and not any(x.is_symlink()for x in O.parents);O.mkdir(parents=True,mode=0o700)
 inventory=json.loads(strict(R/"RESTORATION.json"))["files"]
 assert {p.relative_to(R).as_posix()for p in R.rglob("*")if p.is_file()}==set(inventory)|{"RESTORATION.json"}
 for rel,e in inventory.items():assert pin(strict(R/rel))=={k:e[k]for k in("bytes","sha256")}and stat.S_IMODE((R/rel).stat().st_mode)==e["mode"]
 I=json.loads(strict(R/"SOURCE_INDEX.json"));Q=json.loads(strict(R/"PACKAGE.json"));D=json.loads(strict(R/"COMPOSITION.json"))
 def get(e):assert e["path"]in inventory;return strict(R/e["path"],e)
 foundation=Q["foundation"];strict(R/foundation["verifier"]["path"],foundation["verifier"])
 command=[sys.executable,"-I","-B","-S",str(R/foundation["verifier"]["path"]),"--package",str(R/"foundation"),"--inverse-output",str(O/"foundation")]
 p=subprocess.run(command,capture_output=True,env={"PATH":""},timeout=600)
 (O/"foundation.stdout").write_bytes(p.stdout);(O/"foundation.stderr").write_bytes(p.stderr)
 assert p.returncode==0 and not p.stderr;fv=json.loads(p.stdout);assert fv["status"]=="PASS_COMPLETE_SOURCE_AND_FOUR_PARENT_INVERSES"and fv["functions"]==4352 and fv["units"]==64 and fv["native_not_executed"]
 assert pin(strict(R/"foundation/PACKAGE.json"))==foundation["package"]and pin(strict(R/"foundation/SOURCE_INDEX.json"))==foundation["source_index"]and pin(strict(R/"foundation/RESTORATION.json"))==foundation["restoration"]
 FI=json.loads(strict(R/"foundation/SOURCE_INDEX.json"))
 current={n:get(e)for n,e in I["candidate"]["source"].items()};client={n:get(e)for n,e in I["candidate"]["client"].items()};parent=I["parents"]["published_4b2f"]
 assert len(current)==len(parent["source"])==82 and len(client)==len(parent["client"])==14 and set(I["parents"])=={"published_4b2f"}
 for category in("source","client"):
  for rel,e in parent[category].items():assert e["path"]=="foundation/"+FI["candidate"][category][rel]["path"]and {k:e[k]for k in("bytes","sha256","mode")}=={k:FI["candidate"][category][rel][k]for k in("bytes","sha256","mode")}
 for category,data,folder in(("source",current,"source82"),("client",client,"client14")):
  assert set(D[category+"_inverse"])==set(data)==set(parent[category])
  for rel,b in data.items():
   rec=D[category+"_inverse"][rel];assert pin(b)==rec["after"]
   for edit in reversed(rec["edits"]):
    before=get(edit["before"]);after=get(edit["after"]);at=edit["offset"];assert b[at:at+len(after)]==after;b=b[:at]+before+b[at+len(after):]
   assert pin(b)==rec["before"]and b==get(parent[category][rel])
   dest=O/"published_4b2f"/folder/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b);assert strict(dest)==b
 for name,b in client.items():compile(b,name,"exec")
 rr="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";br="tools/current_runtime/build.py"
 assert current[br]==get(parent["source"][br])
 M=types.ModuleType("exact_builder");M.__file__=str(R/"candidate"/br);exec(compile(current[br],M.__file__,"exec"),M.__dict__)
 assert M.LIMITS==Q["limits"]==fv["limits"]
 raw,units,summary=M.check_sources(json.loads(current[mr]),R/"candidate/tools/current_runtime/source",strict)
 oldraw,oldunits,oldsummary=M.check_sources(json.loads(get(parent["source"][mr])),R/"foundation/candidate/tools/current_runtime/source",strict)
 assert raw==current[rr]and summary["functions"]==4355 and summary["units_planned"]==64 and summary["module_dependencies"]==oldsummary["module_dependencies"]
 new=M.parse_source(raw);old=M.parse_source(oldraw);assert len(old["definitions"])==4352 and len(new["definitions"])==4355
 changed={n for n in old["definitions"]if old["definitions"][n]!=new["definitions"][n]};added=set(new["definitions"])-set(old["definitions"])
 assert changed=={"conv2d","conv_point","conv_direct_point","publicinspect_typed_body_v1","softmin_protocol_previous_command"}and added=={"conv2d_tracking_core_r46_v1","native_public_conv2d_r46_v1","native_public_conv2d_squeeze_r46_v1"}
 owners={n:u["name"]for u,b,p in units if u["name"]not in M.SUPPORT for n in p["definitions"]};oldowners={n:u["name"]for u,b,p in oldunits if u["name"]not in M.SUPPORT for n in p["definitions"]}
 assert all(new["signatures"][n]==old["signatures"][n]and owners[n]==oldowners[n]for n in old["definitions"])
 assert all(owners[n]=="scan3920v1_19"for n in added)
 external=sum(t.decode()in p["imports"]for u,b,p in units for body in p["definitions"].values()for t in M.CALL.findall(body));assert external==Q["external_calls"]==24075
 changed_client={n for n,b in client.items()if b!=get(parent["client"][n])};assert changed_client=={"heptatorch/_functional.py","heptatorch/_tensor.py","heptatorch/nn.py"}
 result=dict(status="PASS_CONV2D_SOURCE_AND_ALL_FIVE_PARENT_INVERSES",functions=4355,units=64,source_files=82,client_files=14,external_calls=external,immediate_parent="published_4b2f",foundation_parents=sorted(fv["parents"]),complete_parent_trees=5,changed_functions=sorted(changed),new_functions=sorted(added),client_changed=sorted(changed_client),all_old_owners_ABIs_and_module_edges_preserved=True,limits=Q["limits"],native_not_executed=True)
 print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
