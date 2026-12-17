"""Actual fixed Torch logical operations with all original complete input and graph observations."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_mixed_compare_v1/reference.py"
ORIGINAL_SHA256 = '264dd66689b1e1939d9c3abbde251477ac5cd6f905e21001b7f5c1c1793fcc38'
DERIVED_SHA256 = 'd93d2fafedf310541e2614acec72eb9fd89a49f2ad824a24315b82a8b630848a'
EDITS = (('heptatorch.rankn-mixed-compare.', 'heptatorch.rankn-logical-binary.', 1), ('1125', '1269', 1), ('6750', '3807', 1))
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
scope = dict(__name__="logical_binary_complete_reference", __file__=str(Path(__file__).resolve()))
exec(compile(source, str(HERE / "derived-reference.py"), "exec"), scope)
DERIVATION = dict(original_sha256=ORIGINAL_SHA256, derived_sha256=DERIVED_SHA256,
                  complete_original_inverse=True, inherited=scope.get("DERIVATION"),
                  edits=[dict(before=a, after=b, occurrences=n) for a, b, n in EDITS])
collect = scope['collect']
main = scope['main']


if __name__ == "__main__":
    main()
