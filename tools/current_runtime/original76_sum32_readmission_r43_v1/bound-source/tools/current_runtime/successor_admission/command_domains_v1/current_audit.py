"""Pinned complete original12 proof; original predicates.py stays byte identical."""
import sys,types
from pathlib import Path
def prove(a,h,G,contents):
 def module(label,name):
  raw=contents[name];m=types.ModuleType(label);m.__file__=str(Path(__file__).resolve().parent/name);sys.modules[label]=m
  exec(compile(raw,m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__);return m
 D=module("_heptatorch_original_descriptor_original_rank_v1","audit_original12_v1/descriptor_contract.py")
 P=module("_heptatorch_current_audit_original12_v1","audit_original12_v1/command_delta.py")
 N=module("_heptatorch_current_audit_original12_controls_v1","audit_original12_v1/additional_controls.py")
 proof=P.prove(a,h,G,contents)
 proof["additional_corruption_controls"]=N.run(a,h,G,contents,P,D,sys.modules["_heptatorch_original_command_v1_lemmas"])
 return proof
