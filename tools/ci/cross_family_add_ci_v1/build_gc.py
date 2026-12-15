#!/usr/bin/env python3
"""Rebind the complete original Add builder to the entirely rebuilt CI parent."""
import argparse,hashlib,importlib.util,json,stat,sys,types
from pathlib import Path
ORIGINAL="824c3a6eee219b6223d73a85802153d19452a9af0b3d5525f6952454d5b67a41"
OLD_INVENTORY="499e9ac4f78af56889bbcdba01ad7ea414d2d8a9401df22b703ad10be655e825"
def need(ok,message):
 if not ok:raise ValueError(message)
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"ordinary complete input")
 raw=p.read_bytes();b=p.lstat()
 need(all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"whole stable input")
 return raw
def sha(b):return hashlib.sha256(b).hexdigest()
def derive(repository,inventory):
 repository=Path(repository).resolve(strict=True);inventory=Path(inventory).resolve(strict=True)
 raw_inventory=read(inventory);rows=json.loads(raw_inventory)
 need(len(rows)==527 and all(set(x)=={"bytes","mode","sha256"}for x in rows.values()),"complete actual527 byte/mode inventory")
 original=repository/"tools/current_runtime/cross_family_add_v2/build.py"
 need(sha(read(original))==ORIGINAL,"whole fixed terminal_Add builder")
 spec=importlib.util.spec_from_file_location("ci_complete_terminal_Add_builder",original)
 v3=importlib.util.module_from_spec(spec);spec.loader.exec_module(v3)
 parent,depth,previous,old,path,source,image_proof,role_proof,depth_proof,add_proof,old_inputs,gc_proof,own=v3.derive()
 changes=[
  ('PARENT_INVENTORY = "'+OLD_INVENTORY+'"','PARENT_INVENTORY = "'+sha(raw_inventory)+'"'),
  ('    started = time.monotonic()\n','    report["ci_parent_inventory_adapter"] = _CI_PARENT_PROOF\n    started = time.monotonic()\n'),
  ('        bind(_ADD_BUILDER, _ADD_BUILDER_SHA)\n','        bind(_ADD_BUILDER, _ADD_BUILDER_SHA)\n        bind(_CI_ADAPTER, _CI_ADAPTER_SHA)\n')]
 derived=source
 for before,after in changes:
  need(derived.count(before.encode())==1,"one exact CI inventory adaptation")
  derived=derived.replace(before.encode(),after.encode(),1)
 inverse=derived
 for before,after in reversed(changes):
  need(inverse.count(after.encode())==1,"one exact CI inventory inverse")
  inverse=inverse.replace(after.encode(),before.encode(),1)
 need(inverse==source,"whole original terminal_Add build source restored")
 proof=dict(schema="heptatorch.cross-family-add.ci.parent-inventory-adapter.gc-v2",
  original_derived_sha256=sha(source),derived_sha256=sha(derived),
  actual_parent_inventory_sha256=sha(raw_inventory),whole_original_builder_inverse=True,
  complete527_parent_bytes_modes_physical_census_preserved=True,
  complete_source_tool_compile_link_and_129_artifact_predicates_preserved=True,
  adapter_sha256=sha(read(Path(__file__))),declared_changes=len(changes))
 namespace=dict(_DERIVATION=image_proof,_ORIGINAL_SHA=old.ORIGINAL_SHA,
  _ADAPTER=previous.PREVIOUS/"build_image16.py",_ADAPTER_SHA=previous.ADAPTER_SHA,
  _PORTABLE_SHA=old.PORTABLE_SHA,_LOCK_SHA=old.LOCK_SHA,
  _CURRENT_DERIVATION=role_proof,_CURRENT_ADAPTER=depth.PREVIOUS/"build.py",_CURRENT_ADAPTER_SHA=depth.PREVIOUS_SHA,
  _CURRENT_COMPOSER=depth.PREVIOUS/"compose.py",_CURRENT_COMPOSER_SHA=previous.COMPOSER_SHA,
  _DEPTH_DERIVATION=depth_proof,_DEPTH_ADAPTER=parent.PREVIOUS/"build.py",_DEPTH_ADAPTER_SHA=parent.PREVIOUS_SHA,
  _DEPTH_COMPOSER=parent.PREVIOUS/"compose.py",_DEPTH_COMPOSER_SHA=depth.COMPOSER_SHA,
  _ADD_DERIVATION=add_proof,_ADD_BUILDER=v3.PREVIOUS/"build.py",_ADD_BUILDER_SHA=v3.PREVIOUS_SHA,_ADD_INPUTS=old_inputs,
  _GC_DERIVATION=gc_proof,_GC_BUILDER=original,_GC_BUILDER_SHA=ORIGINAL,_GC_INPUTS=own,
  _CI_PARENT_PROOF=proof,_CI_ADAPTER=Path(__file__).resolve(),_CI_ADAPTER_SHA=proof["adapter_sha256"])
 return path,derived,namespace,proof
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"Python -I -S -B")
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--repository",type=Path,required=True)
 for n in("runtime","parent-build","parent-inventory","support","compiler","linker","output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args()
 path,derived,namespace,proof=derive(a.repository,a.parent_inventory)
 m=types.ModuleType("ci_terminal_Add_entire_build");m.__file__=str(path);m.__dict__.update(namespace)
 exec(compile(derived,str(path)+":ci-parent-inventory","exec",dont_inherit=True,optimize=0),m.__dict__)
 sys.argv=[str(path)]
 for n in("runtime","parent-build","parent-inventory","support","compiler","linker","output"):sys.argv+=["--"+n,str(getattr(a,n.replace("-","_")))]
 m.main()
if __name__=="__main__":main()
