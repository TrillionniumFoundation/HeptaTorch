#!/usr/bin/env python3
"""Apply the complete2280 reader to the otherwise unchanged original mixed88 gate."""
import sys,types
from pathlib import Path
import support
HERE=Path(__file__).resolve().parent
def module(path,name):
 raw=path.read_bytes();m=types.ModuleType(name);m.__file__=str(path)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
B=module(HERE/"add_binding/build_binding.py","inherited88_full_Add_reader")
SOURCE_SHA,NATIVE_SHA=B.SOURCE_SHA,B.NATIVE_SHA
def bind_current(report_path,binary):
 original=(HERE/"frozen/original2230_execution_adapter.py").read_bytes()
 need=support.need
 need(support.sha(original)=="d1121da86dc2ff841c2ec98478e8a8a97a9cf9c417f789620a3a7b9340ea4aa6","entire frozen original88 execution adapter")
 before=b'report["build"]["functions"]==2230';after=b'report["build"]["functions"]==2281'
 actual=(HERE/"execution_adapter.py").read_bytes()
 need(original.count(before)==1 and actual==original.replace(before,after,1),"only explicit complete build function count changes in original88 execution adapter")
 artifact=module(HERE/"add_binding/artifact_adapter.py","inherited88_Add_artifact_reader")
 saved=sys.modules.get("artifact_adapter")
 try:
  sys.modules["artifact_adapter"]=artifact
  result=B.bind_current(report_path,binary)
 finally:
  if saved is None:sys.modules.pop("artifact_adapter",None)
  else:sys.modules["artifact_adapter"]=saved
 result["inherited_original88"]=dict(original_execution_adapter=support.identity(HERE/"frozen/original2230_execution_adapter.py"),
     derived_execution_adapter=support.identity(HERE/"execution_adapter.py"),whole_execution_adapter_inverse=True,
     numerical_gate_reference_full17_Owner_rollback_release_and_500_backward_counts_unchanged=True,
     runtime_qualified=False)
 return result
