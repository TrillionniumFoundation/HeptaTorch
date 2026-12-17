"""Retain every original complete leaf, view, clone, inline-witness and output-lifetime predicate."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_mixed_compare_v1/gradient.py"
ORIGINAL_SHA256 = '68c38f9c0c9cfdcc4e70ec641f8ee132ed4e157e8b591ef090bffbb1ae0685c4'
DERIVED_SHA256 = 'a2afeb2ec2646b55be261f034259adf764be22c99058e84012e41b974b553546'
EDITS = (('60023', '60024', 1),)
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
scope = dict(__name__="logical_binary_complete_gradient", __file__=str(Path(__file__).resolve()))
exec(compile(source, str(HERE / "derived-gradient.py"), "exec"), scope)
DERIVATION = dict(original_sha256=ORIGINAL_SHA256, derived_sha256=DERIVED_SHA256,
                  complete_original_inverse=True, inherited=scope.get("DERIVATION"),
                  edits=[dict(before=a, after=b, occurrences=n) for a, b, n in EDITS])
execute = scope['execute']
observer = scope['observer']
s = scope['s']
cases = scope['cases']

