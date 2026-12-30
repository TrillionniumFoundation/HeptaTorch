"""Whole original producer with exact complete inverse and fixed unary specialization."""
import hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / 'tests/rankn_minmax_v1/native.py'
ORIGINAL_SHA256 = '2d5bedd7df536b9b7a46266eac1b227a1438c268927f03aabb1f276f30398fba'
DERIVED_SHA256 = 'af7cf159db15e949e7c985af85aa5b94c700141fd20217356a658bd4baaa6daf'
EDITS = (('(60022, 1, action, left, right, 0, 0, 0)', '(60026, 1, action, left, 0, 0, 0, 0)', 1), ('values[0]["opcode"] == 60022', 'values[0]["opcode"] == 60026', 1), ('result["dtype"] == s.DTYPE[reference["common_dtype"]]', 'result["dtype"] == 1', 1), ('conversion_candidate_operands=sum(recipe["dtype"] != common for recipe in sample["tensors"]),', 'conversion_candidate_operands=0,', 1), ('converted_operands=len(outputs) * sum(recipe["dtype"] != common for recipe in sample["tensors"]),', 'converted_operands=0,', 1))
raw = ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
    raise ValueError("complete original producer identity")
source = raw.decode()
for before, after, count in EDITS:
    if source.count(before) != count or after in source:
        raise ValueError("exact unary specialization site")
    source = source.replace(before, after)
inverse = source
for before, after, count in reversed(EDITS):
    if inverse.count(after) != count:
        raise ValueError("exact unary inverse site")
    inverse = inverse.replace(after, before)
if inverse.encode() != raw or hashlib.sha256(source.encode()).hexdigest() != DERIVED_SHA256:
    raise ValueError("every byte of the entire original producer restores")
scope = dict(__name__="logical_not_complete_native_py", __file__=str(Path(__file__).resolve()))
exec(compile(source, str(HERE / 'derived-native.py'), "exec"), scope)
DERIVATION = dict(original_path='tests/rankn_minmax_v1/native.py', original_sha256=ORIGINAL_SHA256, derived_sha256=DERIVED_SHA256,
                  complete_original_inverse=True, inherited=scope.get("DERIVATION"),
                  edits=[dict(before=a, after=b, occurrences=n) for a,b,n in EDITS])
s = scope['s']
cases = scope['cases']
module = scope['module']
execute = scope['execute']
operation = scope['operation']
