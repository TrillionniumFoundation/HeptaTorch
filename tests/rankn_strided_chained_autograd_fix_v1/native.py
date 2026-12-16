#!/usr/bin/env python3
"""Run unchanged chained numerical/Owner predicates on an independently repaired native image."""
import ast
import hashlib
import json
from pathlib import Path
_MAIN=__name__=="__main__"
HERE=Path(__file__).resolve().parent
ORIGINAL=HERE.parent/"rankn_strided_chained_autograd_v1/native.py"
SPECIFICATION=HERE/"native-edits.json"
ORIGINAL_SHA="c582ce247a8a8826f175bae31751e13665ef85f6d1418bc27c5a01f3b4a38343"
def derive():
 raw=ORIGINAL.read_bytes();specraw=SPECIFICATION.read_bytes();spec=json.loads(specraw)
 if hashlib.sha256(raw).hexdigest()!=ORIGINAL_SHA or spec["original_sha256"]!=ORIGINAL_SHA:
  raise ValueError("whole original2409 failed-probe numerical gate")
 current=raw
 for e in spec["edits"]:
  before,after=e["before"].encode(),e["after"].encode()
  if current.count(before)!=e["count"] or after in current:raise ValueError("complete counted admission derivation")
  current=current.replace(before,after)
 inverse=current
 for e in reversed(spec["edits"]):
  before,after=e["before"].encode(),e["after"].encode()
  if inverse.count(after)!=e["count"]:raise ValueError("complete inverse cardinality")
  inverse=inverse.replace(after,before)
 if inverse!=raw:raise ValueError("whole original chained gate recovered")
 def functions(raw):
  source=raw.decode()
  return {n.name:ast.get_source_segment(source,n) for n in ast.walk(ast.parse(source)) if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 old,new=functions(raw),functions(current)
 stable=("Runner","command","view_command","state","continuity","execute_step","execute","controls")
 if any(old[n]!=new[n] for n in stable):raise ValueError("every original native execution/control and numerical predicate unchanged")
 if ORIGINAL.read_bytes()!=raw or SPECIFICATION.read_bytes()!=specraw:raise ValueError("entire derivation inputs unchanged")
 return current,dict(original_sha256=ORIGINAL_SHA,derived_sha256=hashlib.sha256(current).hexdigest(),
  specification_sha256=hashlib.sha256(specraw).hexdigest(),complete_original_inverse=True,
  complete_numerical_and_control_functions_unchanged=list(stable))
_SOURCE,DERIVATION=derive()
_SCOPE={"__name__":"chain2414_whole_original_native_gate","__file__":str(Path(__file__).resolve()),
 "CHAIN_ORIGINAL":ORIGINAL,"CHAIN_EDITS":SPECIFICATION}
exec(compile(_SOURCE,str(HERE/"derived-native.py"),"exec"),_SCOPE)
for _key,_value in _SCOPE.items():
 if _key not in ("__name__","__file__","__builtins__"):globals()[_key]=_value
if _MAIN:main()
