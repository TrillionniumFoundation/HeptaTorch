#!/usr/bin/env python3
"""Entire original resource source inverse, with explicitly bounded retained-gradient additions."""
import ast
import hashlib
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASIS=HERE/'basis-read.py'
EDIT_SPEC=HERE/'read-edits.json'
raw=BASIS.read_bytes();spec_raw=EDIT_SPEC.read_bytes();spec=json.loads(spec_raw)
if hashlib.sha256(raw).hexdigest()!=spec["original_sha256"] or spec["original_sha256"]!='9de48fcec8c1b1e18e673a03b7d53643fcdd13b379534253098fa960b0f7c421':
 raise ValueError("entire immutable original resource producer")
source=raw.decode()
for edit in spec["edits"]:
 before,after=edit["before"],edit["after"]
 if source.count(before)!=edit["count"] or after in source:raise ValueError("whole counted resource adaptation")
 source=source.replace(before,after)
inverse=source
for edit in reversed(spec["edits"]):
 before,after=edit["before"],edit["after"]
 if inverse.count(after)!=edit["count"]:raise ValueError("whole resource inverse cardinality")
 inverse=inverse.replace(after,before)
if inverse.encode()!=raw:raise ValueError("all original resource source bytes recovered")
def definitions(text):
 return {n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
old,new=definitions(raw.decode()),definitions(source)
if any(old[n]!=new[n] for n in spec["unchanged_whole_functions"]):raise ValueError("whole allocation limit and Owner predicates unchanged")
DERIVATION=dict(original=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),
 specification=dict(bytes=len(spec_raw),sha256=hashlib.sha256(spec_raw).hexdigest()),
 derived=dict(bytes=len(source.encode()),sha256=hashlib.sha256(source.encode()).hexdigest()),
 complete_original_inverse=True,unchanged_whole_functions=spec["unchanged_whole_functions"],
 host_gradient_arithmetic=False,internal_specific_allocation_instruction_qualified=False)
scope={"__name__":"retained2478_resource_derived","__file__":str(Path(__file__).resolve()),
 "BASIS":BASIS,"EDIT_SPEC":EDIT_SPEC,"DERIVATION":DERIVATION}
exec(compile(source,str(HERE/'derived-read.py'),"exec"),scope)
for name,value in scope.items():
 if not name.startswith("__"):globals()[name]=value
def __getattr__(name):
 if name in scope:return scope[name]
 raise AttributeError(name)
def main():
 wrapper=Path(__file__).read_bytes()
 result=scope["main"]()
 if BASIS.read_bytes()!=raw or EDIT_SPEC.read_bytes()!=spec_raw or Path(__file__).read_bytes()!=wrapper:
  raise ValueError("entire original and adapted resource sources remain unchanged")
 return result
if __name__=="__main__":raise SystemExit(main())
