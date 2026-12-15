#!/usr/bin/env python3
"""Whole2280 reader and complete failed-parent pair retained for exact2281 GC successor."""
import json,types
from pathlib import Path
import custody,support
HERE=Path(__file__).resolve().parent
SOURCE_SHA="150d612de44a8566c9f08519375e1d4412b5d197b903d99618a3d297f6f8b3b4"
NATIVE_SHA="57329d5a9792f9823943f136e8727f89ba7fa26723f5ccf741c324f1e3c0e10a"
COMPOSER_SHA="b1de57d02145aa33114fb0c4658a55a7928e28bc24da1b462e7716e0112d88ee"
BUILDER_SHA="824c3a6eee219b6223d73a85802153d19452a9af0b3d5525f6952454d5b67a41"
FIRST_NATIVE=Path("/home/qian-qi/heptatorch-1b03-cross-add2281-build-a-v1/cold-a/native")
SECOND_NATIVE=Path("/home/qian-qi/heptatorch-1b03-cross-add2281-build-b-v1/cold-a/native")
GC_PROOF=json.loads('{"schema":"heptatorch.cross-family-terminal-add.gc-build-adapter.v2","original2280_builder_sha256":"2a39978a9d5d0618cc4fad18edd03420c3a48a0ae1f19b99bac6f211d940fdf8","derived_sha256":"6957b2d65b35e5faa14447d46a2bf9200406d4d2654aca55e492e57f5706bad6","complete_original2280_builder_inverse":true,"declared_changes":7,"source_sha256":"150d612de44a8566c9f08519375e1d4412b5d197b903d99618a3d297f6f8b3b4","functions":2281,"all_original_parent527_source_tool_compiler_object_stack_process_custody_predicates_preserved":true,"native_runtime_qualified":false}')
need=support.need
def original_reader():
 path=HERE/"frozen/build_binding2280.py";raw=path.read_bytes()
 need(support.sha(raw)=="a8847472518af096e9e7c03106b6270c5dcfebcb2b1b0bf0a075681e1a1cb0ac","entire frozen2280 build/parent custody reader")
 m=types.ModuleType("Add2281_original2280_binding");m.__file__=str(HERE/"original_build_binding2280.py")
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def derive():
 old=original_reader();prior,path,original,previous_proof=old.derive()
 changes=[
  ('SOURCE_SHA="'+old.SOURCE_SHA+'"','SOURCE_SHA="'+SOURCE_SHA+'"'),
  ('NATIVE_SHA="'+old.NATIVE_SHA+'"','NATIVE_SHA="'+NATIVE_SHA+'"'),
  ('COMPOSER_SHA="'+old.COMPOSER_SHA+'"','COMPOSER_SHA="'+COMPOSER_SHA+'"'),
  ('pair=reader.check(current,other,2280,"hiacrossview")','pair=reader.check(current,other,2281,"hiacrossview")'),
  ('full["functions"]==2280 and full["units"]==41','full["functions"]==2281 and full["units"]==41'),
  ('and full["terminal_add_adapter"]==_ADD_PROOF','and full["terminal_add_gc_adapter"]==_GC_PROOF\n             and full["terminal_add_adapter"]==_ADD_PROOF'),
  ('        source_paths=[Path(n)for n in full["inputs"]if n.endswith("/cross_family_add_v1/compose.py")]',
   '        gc_builders=[Path(n)for n in full["inputs"]if n.endswith("/cross_family_add_v2/build.py")]\n'
   '        need(len(gc_builders)==1 and custody.identity(gc_builders[0])["sha256"]==_GC_BUILDER_SHA,"whole fixed2281 GC builder")\n'
   '        source_paths=[Path(n)for n in full["inputs"]if n.endswith("/cross_family_add_v2/compose.py")]'),
  ('"whole actual2280 composer"','"whole actual2281 composer"'),
  ('        prior_path=Path(admission["complete2230_source_admission"]["path"])\n'
   '        prior_fact=custody.identity(prior_path)\n'
   '        need(prior_fact=={k:admission["complete2230_source_admission"][k]for k in("bytes","sha256")},"whole frozen2230 source admission")',
   '        previous_path=Path(admission["complete2280_source_admission"]["path"])\n'
   '        previous_fact=custody.identity(previous_path)\n'
   '        need(previous_fact=={k:admission["complete2280_source_admission"][k]for k in("bytes","sha256")},"entire frozen failed2280 source admission")\n'
   '        all_inputs[str(previous_path)]=previous_fact\n'
   '        previous_admission=json.loads(previous_path.read_bytes())\n'
   '        prior_path=Path(previous_admission["complete2230_source_admission"]["path"])\n'
   '        prior_fact=custody.identity(prior_path)\n'
   '        need(prior_fact=={k:previous_admission["complete2230_source_admission"][k]for k in("bytes","sha256")},"whole frozen2230 source admission")'),
  ('"whole Add2280 source and every complete2230/2228/2191 inverse reexecuted"','"whole GC2281 source and every complete2280/2230/2228/2191 inverse reexecuted"'),
  ('schema="heptatorch.cross-family-terminal-add.complete-build-binding.v1",functions=2280,units=41',
   'schema="heptatorch.cross-family-terminal-add.complete-build-binding.gc-v2",functions=2281,units=41')]
 derived=original
 for before,after in changes:
  need(derived.count(before.encode())==1,"one full original GC reader context")
  derived=derived.replace(before.encode(),after.encode(),1)
 inverse=derived
 for before,after in reversed(changes):
  need(inverse.count(after.encode())==1,"one full GC reader inverse context")
  inverse=inverse.replace(after.encode(),before.encode(),1)
 need(inverse==original,"entire original2280 build-reader recovered")
 proof=dict(schema="heptatorch.cross-family-terminal-add.gc-build-reader-adapter.v2",
  original_sha256=support.sha(original),derived_sha256=support.sha(derived),declared_changes=len(changes),
  complete_original2280_reader_inverse=True,previous_derivation=previous_proof,
  complete129_current_and129_failed_parent_and126_original_parent_and527_ancestor_custody=True,
  unchanged_whole_source_tool_stack_process_inode_and_artifact_predicates=True,runtime_qualified=False)
 return old,prior,path,derived,proof
def bind_current(report_path,binary):
 old,prior,path,derived,proof=derive()
 original_binding=old.bind_current(old.FIRST_NATIVE/"build.json",old.FIRST_NATIVE/"heptatorch")
 m=types.ModuleType("Add2281_full_GC_reader");m.__file__=str(path)
 m.__dict__.update(_DEPTH_PROOF=prior.DEPTH_PROOF,_DEPTH_BUILDER_SHA=prior.BUILDER_SHA,
  _ADD_PROOF=old.ADD_PROOF,_ADD_BUILDER_SHA=old.BUILDER_SHA,
  _GC_PROOF=GC_PROOF,_GC_BUILDER_SHA=BUILDER_SHA,_FIRST_NATIVE=FIRST_NATIVE,_SECOND_NATIVE=SECOND_NATIVE)
 exec(compile(derived,str(path)+":GC2281","exec",dont_inherit=True,optimize=0),m.__dict__)
 result=m.bind_current(report_path,binary)
 result["GC_build_reader_derivation"]=proof
 result["complete_original_failed2280_binding"]=original_binding
 return result
