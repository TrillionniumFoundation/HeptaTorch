"""Whole frozen unary gate with exact inverse for typed classification."""
import hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / 'tests/rankn_logical_not_v2/gradient.py'
ORIGINAL_SHA256 = '5632d34849500ecd19260c94073548bc9c492b71b1e63f1e826b7cbd4f00dd4b'
DERIVED_SHA256 = '43620557348cf604fdf8ef7b382fc8bedb5549d0ae950af9c1c82bf6e1c6ad35'
EDITS = (('EDITS = ((\'replies[0]["opcode"] == 60023\', \'replies[0]["opcode"] == 60026\', 1), (\'conversion_candidate_operands=sum(recipe["dtype"] != common for recipe in sample["tensors"]),\', \'conversion_candidate_operands=0,\', 1), (\'converted_operands=len(outputs) * sum(recipe["dtype"] != common for recipe in sample["tensors"]),\', \'converted_operands=0,\', 1))\n', 'EDITS = ((\'replies[0]["opcode"] == 60023\', \'replies[0]["opcode"] == 60026\', 1), (\'conversion_candidate_operands=sum(recipe["dtype"] != common for recipe in sample["tensors"]),\', \'conversion_candidate_operands=0,\', 1), (\'converted_operands=len(outputs) * sum(recipe["dtype"] != common for recipe in sample["tensors"]),\', \'converted_operands=0,\', 1), (\'60026\', \'60027\', 1))\n', 1), ("DERIVED_SHA256 = '9a25abe6c3282f26a9512f402c6d8d3ddbb61d78be46cc3436668c58e42f3279'", "DERIVED_SHA256 = '245492666c7d40a333376eaa9c01b15b8d0f6022bbbab27c568b036e9406ab13'", 1))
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
scope = dict(__name__="typed_classify_complete_gradient", __file__=str(Path(__file__).resolve()))
exec(compile(source, str(HERE / "derived-gradient.py"), "exec"), scope)
DERIVATION = dict(original_path='tests/rankn_logical_not_v2/gradient.py', original_sha256=ORIGINAL_SHA256, derived_sha256=DERIVED_SHA256,
                  complete_original_inverse=True, inherited=scope["DERIVATION"],
                  edits=[dict(before=a, after=b, occurrences=n) for a,b,n in EDITS])
execute = scope['execute']
observer = scope['observer']
s = scope['s']
cases = scope['cases']
