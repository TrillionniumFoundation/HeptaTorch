"""Retain complete rollback and five real-allocation-failure populations for three logical actions."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_mixed_compare_v1/controls.py"
ORIGINAL_SHA256 = '8677e773428f0a0938c19ca44a958abf0f0d21fadf41eb7b20fa3018a2500616'
DERIVED_SHA256 = 'f20195acf36906eada1744e70f53b945cbec6244359d7f2cd748c097d6e5f2ee'
EDITS = (('(0, 7, s.MASK)', '(0, 4, 6, s.MASK)', 1), ('range(1, 7)', 'range(1, 4)', 2))
raw = ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
    raise ValueError("entire frozen comparison producer identity")
source = raw.decode()
for before, after, count in EDITS:
    if source.count(before) != count or after in source:
        raise ValueError("exact logical-binary specialization site")
    source = source.replace(before, after)
inverse = source
for before, after, count in reversed(EDITS):
    if inverse.count(after) != count:
        raise ValueError("exact logical-binary inverse occurrence")
    inverse = inverse.replace(after, before)
if inverse.encode() != raw or hashlib.sha256(source.encode()).hexdigest() != DERIVED_SHA256:
    raise ValueError("entire original producer restores byte for byte")
scope = dict(__name__="logical_binary_complete_controls", __file__=str(Path(__file__).resolve()))
exec(compile(source, str(HERE / "derived-controls.py"), "exec"), scope)
DERIVATION = dict(original_sha256=ORIGINAL_SHA256, derived_sha256=DERIVED_SHA256,
                  complete_original_inverse=True, inherited=scope.get("DERIVATION"),
                  edits=[dict(before=a, after=b, occurrences=n) for a, b, n in EDITS])
controls = scope['controls']
resources = scope['resources']

