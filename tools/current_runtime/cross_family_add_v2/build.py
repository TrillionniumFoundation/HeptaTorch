#!/usr/bin/env python3
"""Complete2280 image16 builder with one explicit family224 GC successor identity."""
import hashlib,importlib.util,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
PREVIOUS=HERE.parent/"cross_family_add_v1"
PREVIOUS_SHA="7a33a3731a3951afe0cb74874752fed8a7309f9f83b09d1a18cc330a5b5a1ead"
SOURCE="150d612de44a8566c9f08519375e1d4412b5d197b903d99618a3d297f6f8b3b4"
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def derive():
 p=PREVIOUS/"build.py";raw=p.read_bytes();need(sha(raw)==PREVIOUS_SHA,"whole fixed original2280 builder")
 spec=importlib.util.spec_from_file_location("Add2281_frozen_builder",p);parent=importlib.util.module_from_spec(spec);spec.loader.exec_module(parent)
 depth,previous,old,path,original,image_proof,role_proof,depth_proof,add_proof,old_inputs=parent.derive()
 own={str(HERE/name):sha((HERE/name).read_bytes())for name in("compose.py","gradient_gc_enqueue.hepta")}
 changes=[
  ('SOURCE = "784fbc8e557298783b9a75fa573fbcc689388a56da650ba465527e44cea25fd9"','SOURCE = "'+SOURCE+'"'),
  ('schema="heptatorch.cross-family-terminal-add.cold-build.v1"','schema="heptatorch.cross-family-terminal-add.cold-build.gc-preservation.v2"'),
  ('"cross224-terminal-add2280-v1"','"cross224-terminal-add2281-v2"'),
  ('native["functions"] == 2280','native["functions"] == 2281'),
  ('functions=2280, units=native["units_planned"]','functions=2281, units=native["units_planned"]'),
  ('    report["terminal_add_adapter"] = _ADD_DERIVATION\n','    report["terminal_add_adapter"] = _ADD_DERIVATION\n    report["terminal_add_gc_adapter"] = _GC_DERIVATION\n'),
  ('        bind(_ADD_BUILDER, _ADD_BUILDER_SHA)\n','        bind(_ADD_BUILDER, _ADD_BUILDER_SHA)\n        bind(_GC_BUILDER, _GC_BUILDER_SHA)\n        for gc_path, gc_sha in _GC_INPUTS.items():\n            bind(Path(gc_path), gc_sha)\n')]
 derived=original
 for before,after in changes:
  need(derived.count(before.encode())==1,"one complete GC builder context");derived=derived.replace(before.encode(),after.encode(),1)
 inverse=derived
 for before,after in reversed(changes):
  need(inverse.count(after.encode())==1,"one complete GC builder inverse");inverse=inverse.replace(after.encode(),before.encode(),1)
 need(inverse==original and p.read_bytes()==raw,"entire fixed2280 builder recovered")
 proof=dict(schema="heptatorch.cross-family-terminal-add.gc-build-adapter.v2",
  original2280_builder_sha256=sha(original),derived_sha256=sha(derived),complete_original2280_builder_inverse=True,
  declared_changes=len(changes),source_sha256=SOURCE,functions=2281,
  all_original_parent527_source_tool_compiler_object_stack_process_custody_predicates_preserved=True,
  native_runtime_qualified=False)
 return parent,depth,previous,old,path,derived,image_proof,role_proof,depth_proof,add_proof,old_inputs,proof,own
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"Python -I -S -B")
 parent,depth,previous,old,path,derived,image_proof,role_proof,depth_proof,add_proof,old_inputs,proof,own=derive()
 m=types.ModuleType("Add2281_complete_native_builder");m.__file__=str(path)
 m.__dict__.update(_DERIVATION=image_proof,_ORIGINAL_SHA=old.ORIGINAL_SHA,
  _ADAPTER=previous.PREVIOUS/"build_image16.py",_ADAPTER_SHA=previous.ADAPTER_SHA,
  _PORTABLE_SHA=old.PORTABLE_SHA,_LOCK_SHA=old.LOCK_SHA,
  _CURRENT_DERIVATION=role_proof,_CURRENT_ADAPTER=depth.PREVIOUS/"build.py",_CURRENT_ADAPTER_SHA=depth.PREVIOUS_SHA,
  _CURRENT_COMPOSER=depth.PREVIOUS/"compose.py",_CURRENT_COMPOSER_SHA=previous.COMPOSER_SHA,
  _DEPTH_DERIVATION=depth_proof,_DEPTH_ADAPTER=parent.PREVIOUS/"build.py",_DEPTH_ADAPTER_SHA=parent.PREVIOUS_SHA,
  _DEPTH_COMPOSER=parent.PREVIOUS/"compose.py",_DEPTH_COMPOSER_SHA=depth.COMPOSER_SHA,
  _ADD_DERIVATION=add_proof,_ADD_BUILDER=PREVIOUS/"build.py",_ADD_BUILDER_SHA=PREVIOUS_SHA,_ADD_INPUTS=old_inputs,
  _GC_DERIVATION=proof,_GC_BUILDER=Path(__file__).resolve(),_GC_BUILDER_SHA=sha(Path(__file__).read_bytes()),_GC_INPUTS=own)
 exec(compile(derived,str(path)+":terminal-add-GC2281","exec",dont_inherit=True,optimize=0),m.__dict__);m.main()
if __name__=="__main__":main()
