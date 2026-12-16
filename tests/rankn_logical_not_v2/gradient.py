"""Whole original producer with exact complete inverse and fixed unary specialization."""
import hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / 'tests/rankn_mixed_compare_v1/gradient.py'
ORIGINAL_SHA256 = '68c38f9c0c9cfdcc4e70ec641f8ee132ed4e157e8b591ef090bffbb1ae0685c4'
DERIVED_SHA256 = '9a25abe6c3282f26a9512f402c6d8d3ddbb61d78be46cc3436668c58e42f3279'
EDITS = (('replies[0]["opcode"] == 60023', 'replies[0]["opcode"] == 60026', 1), ('conversion_candidate_operands=sum(recipe["dtype"] != common for recipe in sample["tensors"]),', 'conversion_candidate_operands=0,', 1), ('converted_operands=len(outputs) * sum(recipe["dtype"] != common for recipe in sample["tensors"]),', 'converted_operands=0,', 1))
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
scope = dict(__name__="logical_not_complete_gradient_py", __file__=str(Path(__file__).resolve()))
exec(compile(source, str(HERE / 'derived-gradient.py'), "exec"), scope)
DERIVATION = dict(original_path='tests/rankn_mixed_compare_v1/gradient.py', original_sha256=ORIGINAL_SHA256, derived_sha256=DERIVED_SHA256,
                  complete_original_inverse=True, inherited=scope.get("DERIVATION"),
                  edits=[dict(before=a, after=b, occurrences=n) for a,b,n in EDITS])
execute = scope['execute']
observer = scope['observer']
s = scope['s']
cases = scope['cases']
