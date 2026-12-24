import sys
if sys.flags.optimize:raise RuntimeError('Python assertions must remain enabled')
"""Verify complete source, clients, whole functions and three parent inverses."""
import argparse,hashlib,json,os,stat,types
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def strict(p):
 p=Path(p)
 if any(x.is_symlink()for x in(p,*p.parents)):raise ValueError("symlink input")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;fields=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");identity=tuple(getattr(a,k)for k in fields);b=f.read();assert identity==tuple(getattr(os.fstat(f.fileno()),k)for k in fields)
 assert identity==tuple(getattr(p.stat(),k)for k in fields);return b
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--package",required=True);ap.add_argument("--inverse-output",required=True);a=ap.parse_args();R=Path(a.package).resolve();O=Path(a.inverse_output).resolve();assert not O.exists();O.mkdir(parents=True,mode=0o700)
 inventory=json.loads(strict(R/"RESTORATION.json"))["files"]
 assert {p.relative_to(R).as_posix()for p in R.rglob("*")if p.is_file()}==set(inventory)|{"RESTORATION.json"}
 for rel,e in inventory.items():
  p=R/rel;assert pin(strict(p))=={k:e[k]for k in("bytes","sha256")}and stat.S_IMODE(p.stat().st_mode)==e["mode"]
 I=json.loads(strict(R/"SOURCE_INDEX.json"));Q=json.loads(strict(R/"PACKAGE.json"))
 def get(e):
  b=strict(R/e["path"]);assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
 current={n:get(e)for n,e in I["candidate"]["source"].items()};client={n:get(e)for n,e in I["candidate"]["client"].items()};assert len(current)==82 and len(client)==14
 rr="tools/current_runtime/source/runtime.hepta";mr="tools/current_runtime/source/manifest.json";br="tools/current_runtime/build.py"
 assert pin(current[br])=={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
 M=types.ModuleType("fixed_source_verifier");M.__file__=str(R/I["candidate"]["source"][br]["path"]);exec(compile(current[br],M.__file__,"exec"),M.__dict__);assert M.LIMITS==Q["limits"]
 def callback(p,e):
  b=strict(p);assert pin(b)["sha256"]==(e if isinstance(e,str)else e["sha256"])
  if isinstance(e,dict)and"bytes"in e:assert len(b)==e["bytes"]
  return b
 rt,units,summary=M.check_sources(json.loads(current[mr]),R/"candidate/tools/current_runtime/source",callback)
 assert rt==current[rr]and len(units)==64 and summary["functions"]==4348
 P=M.parse_source(rt);defs=P["definitions"];owners={n:u["name"]for u,b,p in units if u["name"]not in M.SUPPORT for n in p["definitions"]}
 assert len(defs)==len(owners)==4348
 external=sum(t.decode()in p["imports"]for u,b,p in units for body in p["definitions"].values()for t in M.CALL.findall(body));assert external==23881
 results={}
 for label,parent in I["parents"].items():
  old={n:get(e)for n,e in parent["source"].items()};oldcl={n:get(e)for n,e in parent["client"].items()};assert len(old)==82 and len(oldcl)==14
  PP=M.parse_source(old[rr]);pd=PP["definitions"];po={}
  for u in json.loads(old[mr])["units"]:
   V=M.parse_source(old["tools/current_runtime/source/"+u["path"]],unit=True)
   if u["name"]not in M.SUPPORT:
    for n,b in V["definitions"].items():assert n not in po and pd[n]==b;po[n]=u["name"]
  assert set(po)==set(pd)and all(owners[n]==po[n]and P["signatures"][n]==PP["signatures"][n]for n in pd)
  inv=rt;removed=set(defs)-set(pd);changed={n for n in pd if pd[n]!=defs[n]}
  for n in sorted(removed):assert inv.count(defs[n])==1;inv=inv.replace(defs[n],b"",1)
  for n in sorted(changed):assert inv.count(defs[n])==1;inv=inv.replace(defs[n],pd[n],1)
  assert inv==old[rr]
  source_changes={n for n in old if old[n]!=current[n]};client_changes={n for n in oldcl if oldcl[n]!=client[n]}
  assert source_changes==set(parent["source_changed"])and client_changes==set(parent["client_changed"])
  reconstructed={n:old[n]if n in source_changes else b for n,b in current.items()};reconstructed[rr]=inv;assert reconstructed==old
  reconstructed_client={n:oldcl[n]if n in client_changes else b for n,b in client.items()};assert reconstructed_client==oldcl
  for category,values,entries in(("source82",reconstructed,parent["source"]),("client14",reconstructed_client,parent["client"])):
   for rel,b in values.items():
    dest=O/label/category/rel;dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
    os.chmod(dest,entries[rel]["mode"]);assert pin(strict(dest))=={k:entries[rel][k]for k in("bytes","sha256")}
  results[label]={"source_files":82,"client_files":14,"changed_functions":len(changed),"removed_functions":len(removed),"whole_runtime_inverse":True,"old_owner_and_typed_ABI":True}
 assert set(results)=={"common","cb9","mish"}
 D=json.loads(strict(R/"COMPOSITION.json"))
 for category in("units","client"):
  for name,d in D[category].items():
   b=get(d["after"]);old=get(d["before"])
   for e in reversed(d["edits"]):
    i=e["offset"];z=e["after"].encode();v=e["before"].encode();assert b[i:i+len(z)]==z;b=b[:i]+v+b[i+len(z):]
   assert b==old
 print(json.dumps({"status":"PASS_COMPLETE_SOURCE_AND_THREE_INVERSES","functions":4348,"source_files":82,"client_files":14,"units":64,"external_calls":external,"parents":results,"limits":Q["limits"],"native_not_executed":True},sort_keys=True))
if __name__=="__main__":main()
