"""Bind the complete native image and all original-source inverse obligations."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_mixed_compare_v1/binding.py"
ORIGINAL_SHA256 = 'f682c4fbc4446a1e2225f1c44eb9d29b56a9746fe2e48f5577a06e1b061f4666'
DERIVED_SHA256 = '49081215d6a0bce59959a1be8394ca545e38818b5382339e8f6bcb4ad4385734'
EDITS = (('SOURCE_SHA256 = "a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a"', 'SOURCE_SHA256 = "7d753bcc23893c884c6a1ffc38a533808037e7b8ec74ba2e854dcb502087f97e"', 1), ('PARENT_SHA256 = "8cc11c0cf49f3f3d11d36eeffad0ae3e901c8a7d0002d60a074038f7d86bfbb1"', 'PARENT_SHA256 = "a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a"', 1), ('tools/current_runtime/rankn_mixed_compare_v1', 'tools/current_runtime/rankn_logical_binary_v1', 2), ('60023', '60024', 1), ('2527', '2537', 1))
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
scope = dict(__name__="logical_binary_complete_binding", __file__=str(Path(__file__).resolve()))
exec(compile(source, str(HERE / "derived-binding.py"), "exec"), scope)
DERIVATION = dict(original_sha256=ORIGINAL_SHA256, derived_sha256=DERIVED_SHA256,
                  complete_original_inverse=True, inherited=scope.get("DERIVATION"),
                  edits=[dict(before=a, after=b, occurrences=n) for a, b, n in EDITS])
bind = scope['bind']
SOURCE_SHA256 = scope['SOURCE_SHA256']
PARENT_SHA256 = scope['PARENT_SHA256']
def source_paths():
    return [ORIGINAL, *scope["source_paths"]()]

