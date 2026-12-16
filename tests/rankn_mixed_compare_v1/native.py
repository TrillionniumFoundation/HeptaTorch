"""Retain the complete minmax numerical/Owner harness through an exact inverse."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_minmax_v1/native.py"
ORIGINAL_SHA256 = '2d5bedd7df536b9b7a46266eac1b227a1438c268927f03aabb1f276f30398fba'
EDITS = (('60022', '60023', 2), ('result["dtype"] == s.DTYPE[reference["common_dtype"]]', 'result["dtype"] == 1', 1))
raw = ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
    raise ValueError("complete frozen binary numerical/Owner harness")
source = raw.decode()
for before, after, count in EDITS:
    if source.count(before) != count or after in source:
        raise ValueError("exact comparison harness specialization")
    source = source.replace(before, after)
inverse = source
for before, after, count in reversed(EDITS):
    if inverse.count(after) != count:
        raise ValueError("exact complete comparison harness inverse")
    inverse = inverse.replace(after, before)
if inverse.encode() != raw:
    raise ValueError("all original numerical, Owner and transaction predicates restore")
scope = dict(__name__="mixed_compare_complete_native", __file__=str(HERE / "derived-native.py"))
exec(compile(source, str(HERE / "derived-native.py"), "exec"), scope)
s, cases, module, execute, operation = [scope[name] for name in ("s", "cases", "module", "execute", "operation")]
DERIVATION = dict(original_sha256=ORIGINAL_SHA256, derived_sha256=hashlib.sha256(source.encode()).hexdigest(),
                  complete_original_inverse=True, expected_output_dtype="Bool", opcode=60023)
