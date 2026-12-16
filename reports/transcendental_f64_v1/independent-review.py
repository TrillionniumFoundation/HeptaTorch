#!/usr/bin/env python3
"""Read-only peer source validation; this does not execute or qualify native arithmetic."""
import ast,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
P=Path("/workspace/scratch/26f138161a0c/f64_unary_native_v1")
names=["emit_math.py","emit_log.py","emit_tanh.py","emit.py","hia_body.py","compose.py","source-checker.py"]
raw={n:(P/n).read_bytes() for n in names}
for n,b in raw.items():ast.parse(b,filename=n)
sys.path.insert(0,str(P))
import emit
spec=importlib.util.spec_from_file_location("peer_checker",P/"source-checker.py")
checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
math=emit.math_source();funcs=checker.functions(math)
assert len(funcs)==10
for name,body in funcs.items():checker.check_function(name,body)
original=(HERE/"original-opt_in_f64_unary.hepta").read_bytes()
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(original)==emit.ORIGINAL_TENSOR
edits=[("fn opt_in_f64_unary(","fn trans64_2448_tensor("),
 ('first:u64 = const() {"value":16}','first:u64 = const() {"value":12}'),
 ('last:u64 = const() {"value":18}','last:u64 = const() {"value":15}'),
 ('"function":"opt_in_f64_unary_word"','"function":"trans64_2448_word"')]
tensor=original.decode()
for a,b in edits:
 assert tensor.count(a)==1
 tensor=tensor.replace(a,b)
inverse=tensor
for a,b in reversed(edits):
 assert inverse.count(b)==1
 inverse=inverse.replace(b,a)
assert inverse.encode()==original
checker.check_function("trans64_2448_tensor",tensor.encode())
assert all((P/n).read_bytes()==b for n,b in raw.items())
r=json.loads((HERE/"review-notes.json").read_bytes())
r.update(inputs={str(P/n):{"bytes":len(b),"sha256":sha(b)} for n,b in raw.items()},
 math={"bytes":len(math),"sha256":sha(math),"functions":len(funcs)},
 complete_original_tensor_inverse_executed=True,
 all_math_and_cloned_tensor_native_block_checks_executed=True,
 whole_parent_source_inverse_executed_by_this_peer=False,
 original_tensor={"bytes":len(original),"sha256":sha(original)},
 cloned_tensor={"bytes":len(tensor.encode()),"sha256":sha(tensor.encode())},
 producer={"bytes":Path(__file__).stat().st_size,"sha256":sha(Path(__file__).read_bytes())})
with (HERE/"peer-review.json").open("x") as f:json.dump(r,f,sort_keys=True,indent=2);f.write("\n")
print(json.dumps({k:r[k] for k in ["status","math","complete_original_tensor_inverse_executed","native_executed","Torch_executed"]}))
