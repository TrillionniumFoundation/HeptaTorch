#!/usr/bin/env python3
"""Validate every complete source file and reversible build-controller adaptation; run no native tool."""
import argparse,ast,hashlib,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary source file "+str(p))
 raw=p.read_bytes();b=p.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"whole stable source "+str(p));return raw
def constants(raw):
 tree=ast.parse(raw)
 return {n.targets[0].id:ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in ("LIMITS","RESOURCE","SUPERVISOR","BAD")}
def check():
 manifest_raw=read(HERE/"native-source-manifest.json");manifest=json.loads(manifest_raw)
 need(manifest["schema"]=="heptatorch.owned-adagrad3633.native-source.v1" and manifest["functions"]==3633,"new whole source contract")
 present={p.relative_to(HERE).as_posix() for p in HERE.rglob("*") if p.is_file()}
 need(present==set(manifest["files"])|{"native-source-manifest.json"},"complete source population")
 raw={}
 for name,want in manifest["files"].items():
  p=Path(name);need(not p.is_absolute() and ".." not in p.parts and str(p)==name,"relative source")
  raw[name]=read(HERE/name);need(pin(raw[name])==want,"whole source identity "+name)
  if name.endswith(".py"):ast.parse(raw[name],filename=name)
 proof=json.loads(raw["build-controller-derivations.json"]);inverse={}
 for name,basis in (("build.py","native-basis-build.py"),("resource_build.py","native-basis-resource-build.py")):
  row=proof["files"][name];need(pin(raw[basis])==row["before"] and pin(raw[name])==row["after"],"whole derivation pins "+name)
  forward=raw[basis].decode()
  for edit in row["edits"]:
   need(forward.count(edit["before"])==edit["occurrences"],"complete forward edit")
   forward=forward.replace(edit["before"],edit["after"])
  need(forward.encode()==raw[name],"entire controller forward "+name)
  back=forward
  for edit in reversed(row["edits"]):
   need(back.count(edit["after"])==edit["occurrences"],"complete inverse edit")
   back=back.replace(edit["after"],edit["before"])
  need(back.encode()==raw[basis],"entire original controller inverse "+name)
  need(constants(raw[basis])==constants(raw[name]),"unchanged original budgets, cleanup predicates and supervisor")
  inverse[name]=dict(original=pin(raw[basis]),derived=pin(raw[name]),complete_original_file_inverse=True)
 lock=json.loads(raw["native-builder-lock.json"])
 need(len(lock["builder_pins"])==8,"all eight complete frozen builder inputs")
 for name,want in lock["builder_pins"].items():need(pin(raw["frozen-builder/"+name])==want,"original frozen builder "+name)
 need(pin(raw["native-basis-resource.py"])==proof["complete_original_resource_unchanged"],"original whole resource reader")
 need(pin(raw["native-builder-lock.json"])==proof["complete_original_frozen_builder_lock_unchanged"],"original whole builder lock")
 need(pin(raw["native-basis-process.py"])==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"original complete supervisor")
 for name,data in raw.items():need(read(HERE/name)==data,"all complete source reread")
 need(read(HERE/"native-source-manifest.json")==manifest_raw,"manifest reread")
 return dict(status="PASS_COMPLETE_BUILD_SOURCE_ONLY",source=manifest["source"],production_parent=manifest["production_parent"],
             functions=3633,files=len(raw)+1,manifest=pin(manifest_raw),complete_controller_inverses=inverse,
             frozen_builder_files=8,original_resource_and_supervisor_unchanged=True,all_inputs_unchanged=True,
             native_compilation_executed=False,native_execution_performed=False,Torch_executed=False,numerically_qualified=False)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"checked isolated source gate")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 report=check();encoded=(json.dumps(report,indent=2,sort_keys=True)+"\n").encode()
 with a.output.open("xb") as f:f.write(encoded)
 print(json.dumps(report),flush=True)
if __name__=="__main__":main()
