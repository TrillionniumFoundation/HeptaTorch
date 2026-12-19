"""Repeat the complete five-edit inverse review without running native or Torch."""
import ast,hashlib,json
from pathlib import Path
p=Path(__file__).resolve().parent
before=(p/"basis-common.py").read_bytes();after=(p/"common.py").read_bytes();helper=(p/"header_domain.py").read_bytes()
proof=json.loads((p/"common-inverse.json").read_bytes())
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
assert pin(before)==proof["basis"]and pin(after)==proof["derived"]and pin(helper)==proof["helper"]
restored=after
for edit in reversed(proof["edits"]):
 old,new=edit["before"].encode(),edit["after"].encode()
 assert restored.count(new)==1
 restored=restored.replace(new,old,1)
assert restored==before and len(proof["edits"])==5
def defs(raw):
 lines=raw.splitlines(keepends=True)
 return {n.name:b"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
old,new=defs(before),defs(after)
assert old.keys()==new.keys()and [name for name in old if old[name]!=new[name]]==["admit"]
assert b"constructor.checked_transition("in helper and b"header.checker(bodies,constructor_proof,inputs)"in helper
assert b"PASS_ALL_FOUR_COMPLETE_ORIGINAL_HEADER_PARTITIONS"in helper and b'not proof["writes_or_allocations"]'in helper
assert b"unchanged_names.remove('state_header')"in after and b"current_admission.unchanged_native_functions(unchanged_names, inputs.bind)"in after
print(json.dumps(dict(status="PASS_FIVE_WHOLE_INVERSES_ONLY",whole_basis=pin(before),whole_selected=pin(after),whole_helper=pin(helper),native_executed=False,Torch_executed=False)))
