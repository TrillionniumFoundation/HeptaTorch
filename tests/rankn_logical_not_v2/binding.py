"""Whole original producer with exact complete inverse and fixed unary specialization."""
import hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / 'tests/rankn_mixed_compare_v1/binding.py'
ORIGINAL_SHA256 = 'f682c4fbc4446a1e2225f1c44eb9d29b56a9746fe2e48f5577a06e1b061f4666'
DERIVED_SHA256 = '6b20280d5abeccce52ccd12e1100f476ce0e7868e31ef95d5eabf44f3a386374'
EDITS = (('SOURCE_SHA256 = "a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a"', 'SOURCE_SHA256 = "4d78f900c395ba41c71514340b77cbcc75643e3715002a25ce60cc6ae5eaf37d"', 1), ('PARENT_SHA256 = "8cc11c0cf49f3f3d11d36eeffad0ae3e901c8a7d0002d60a074038f7d86bfbb1"', 'PARENT_SHA256 = "021d62103c57c404f81f7de375fde2fb7507529412f1e1bae8fd4f3dcb8cb6cb"', 1), ('tools/current_runtime/rankn_mixed_compare_v1', 'tools/current_runtime/rankn_logical_not_v2', 2), ('every original 2527 byte', 'every original 2547 byte', 1), ('admission["opcode"] == 60023', 'admission["opcode"] == 60026', 1), ('admission["dtype_pairs"] == 36', 'admission["unary_input"] is True and admission["dtype_conversion"] is False', 1))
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
scope = dict(__name__="logical_not_complete_binding_py", __file__=str(Path(__file__).resolve()))
exec(compile(source, str(HERE / 'derived-binding.py'), "exec"), scope)
DERIVATION = dict(original_path='tests/rankn_mixed_compare_v1/binding.py', original_sha256=ORIGINAL_SHA256, derived_sha256=DERIVED_SHA256,
                  complete_original_inverse=True, inherited=scope.get("DERIVATION"),
                  edits=[dict(before=a, after=b, occurrences=n) for a,b,n in EDITS])
bind = scope['bind']
SOURCE_SHA256 = scope['SOURCE_SHA256']
PARENT_SHA256 = scope['PARENT_SHA256']

def source_paths():
    return [ORIGINAL, *scope["source_paths"]()]
