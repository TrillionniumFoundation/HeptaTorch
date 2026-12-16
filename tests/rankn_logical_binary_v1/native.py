"""Retain every original binary numerical, Owner, layout and transaction predicate."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_mixed_compare_v1/native.py"
ORIGINAL_SHA256 = '81bcb46be7433e7ba9899fc788a89a78cbb829dbfbdab8f516424af95d1b312e'
DERIVED_SHA256 = 'bca39da64bbdf968650b0e6f56a25524d2b974e7cc6b2af0c69888c53b12e46b'
EDITS = (('60023', '60024', 2),)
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
scope = dict(__name__="logical_binary_complete_native", __file__=str(Path(__file__).resolve()))
exec(compile(source, str(HERE / "derived-native.py"), "exec"), scope)
DERIVATION = dict(original_sha256=ORIGINAL_SHA256, derived_sha256=DERIVED_SHA256,
                  complete_original_inverse=True, inherited=scope.get("DERIVATION"),
                  edits=[dict(before=a, after=b, occurrences=n) for a, b, n in EDITS])
s = scope['s']
cases = scope['cases']
module = scope['module']
execute = scope['execute']
operation = scope['operation']

