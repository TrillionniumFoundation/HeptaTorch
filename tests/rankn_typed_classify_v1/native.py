"""Whole frozen unary gate with exact inverse for typed classification."""
import hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / 'tests/rankn_logical_not_v2/native.py'
ORIGINAL_SHA256 = '8b3f24c0e40ebb119e4972b05f5d15a0c061b6f12c628cd3332e5528d1d5b9bf'
DERIVED_SHA256 = '164fa93f988a8de163a139a2a836f34fa930fc40f9273a07f1b1707f0b2fb810'
EDITS = (('EDITS = ((\'(60022, 1, action, left, right, 0, 0, 0)\', \'(60026, 1, action, left, 0, 0, 0, 0)\', 1), (\'values[0]["opcode"] == 60022\', \'values[0]["opcode"] == 60026\', 1), (\'result["dtype"] == s.DTYPE[reference["common_dtype"]]\', \'result["dtype"] == 1\', 1), (\'conversion_candidate_operands=sum(recipe["dtype"] != common for recipe in sample["tensors"]),\', \'conversion_candidate_operands=0,\', 1), (\'converted_operands=len(outputs) * sum(recipe["dtype"] != common for recipe in sample["tensors"]),\', \'converted_operands=0,\', 1))\n', 'EDITS = ((\'(60022, 1, action, left, right, 0, 0, 0)\', \'(60026, 1, action, left, 0, 0, 0, 0)\', 1), (\'values[0]["opcode"] == 60022\', \'values[0]["opcode"] == 60026\', 1), (\'result["dtype"] == s.DTYPE[reference["common_dtype"]]\', \'result["dtype"] == 1\', 1), (\'conversion_candidate_operands=sum(recipe["dtype"] != common for recipe in sample["tensors"]),\', \'conversion_candidate_operands=0,\', 1), (\'converted_operands=len(outputs) * sum(recipe["dtype"] != common for recipe in sample["tensors"]),\', \'converted_operands=0,\', 1), (\'60026\', \'60027\', 2))\n', 1), ("DERIVED_SHA256 = 'af7cf159db15e949e7c985af85aa5b94c700141fd20217356a658bd4baaa6daf'", "DERIVED_SHA256 = 'e8967b2f6d1d037e4e2d402385765d7d76b4be330175f567b7fad8ff63ccec80'", 1))
raw = ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
    raise ValueError("complete frozen unary producer")
source = raw.decode()
for before, after, count in EDITS:
    if source.count(before) != count or after in source:
        raise ValueError("exact complete classification specialization")
    source = source.replace(before, after)
inverse = source
for before, after, count in reversed(EDITS):
    if inverse.count(after) != count:
        raise ValueError("exact complete classification inverse site")
    inverse = inverse.replace(after, before)
if inverse.encode() != raw or hashlib.sha256(source.encode()).hexdigest() != DERIVED_SHA256:
    raise ValueError("every byte of the complete prior unary gate restores")
scope = dict(__name__="typed_classify_complete_native", __file__=str(Path(__file__).resolve()))
exec(compile(source, str(HERE / "derived-native.py"), "exec"), scope)
DERIVATION = dict(original_path='tests/rankn_logical_not_v2/native.py', original_sha256=ORIGINAL_SHA256, derived_sha256=DERIVED_SHA256,
                  complete_original_inverse=True, inherited=scope["DERIVATION"],
                  edits=[dict(before=a, after=b, occurrences=n) for a,b,n in EDITS])
s = scope['s']
cases = scope['cases']
module = scope['module']
execute = scope['execute']
operation = scope['operation']
