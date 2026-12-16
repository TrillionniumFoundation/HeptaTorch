"""Whole frozen unary gate with exact inverse for typed classification."""
import hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / 'tests/rankn_logical_not_v2/binding.py'
ORIGINAL_SHA256 = '873001482ad2ccd77d4968a6df166cbab6dbbbccbcc9bba136394e03e4c243c0'
DERIVED_SHA256 = '681d5383715471a4bb2ee2eadc8227f15107e1a27340956fa33b044e5fd11405'
EDITS = (('EDITS = ((\'SOURCE_SHA256 = "a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a"\', \'SOURCE_SHA256 = "4d78f900c395ba41c71514340b77cbcc75643e3715002a25ce60cc6ae5eaf37d"\', 1), (\'PARENT_SHA256 = "8cc11c0cf49f3f3d11d36eeffad0ae3e901c8a7d0002d60a074038f7d86bfbb1"\', \'PARENT_SHA256 = "021d62103c57c404f81f7de375fde2fb7507529412f1e1bae8fd4f3dcb8cb6cb"\', 1), (\'tools/current_runtime/rankn_mixed_compare_v1\', \'tools/current_runtime/rankn_logical_not_v2\', 2), (\'every original 2527 byte\', \'every original 2547 byte\', 1), (\'admission["opcode"] == 60023\', \'admission["opcode"] == 60026\', 1), (\'admission["dtype_pairs"] == 36\', \'admission["unary_input"] is True and admission["dtype_conversion"] is False\', 1))\n', 'EDITS = ((\'SOURCE_SHA256 = "a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a"\', \'SOURCE_SHA256 = "4d78f900c395ba41c71514340b77cbcc75643e3715002a25ce60cc6ae5eaf37d"\', 1), (\'PARENT_SHA256 = "8cc11c0cf49f3f3d11d36eeffad0ae3e901c8a7d0002d60a074038f7d86bfbb1"\', \'PARENT_SHA256 = "021d62103c57c404f81f7de375fde2fb7507529412f1e1bae8fd4f3dcb8cb6cb"\', 1), (\'tools/current_runtime/rankn_mixed_compare_v1\', \'tools/current_runtime/rankn_logical_not_v2\', 2), (\'every original 2527 byte\', \'every original 2547 byte\', 1), (\'admission["opcode"] == 60023\', \'admission["opcode"] == 60026\', 1), (\'admission["dtype_pairs"] == 36\', \'admission["unary_input"] is True and admission["dtype_conversion"] is False\', 1), (\'SOURCE_SHA256 = "4d78f900c395ba41c71514340b77cbcc75643e3715002a25ce60cc6ae5eaf37d"\', \'SOURCE_SHA256 = "ef7434d951eb45054b0d783d2f9444ceabd6a1c9d071784198f49deac3ddf96f"\', 1), (\'PARENT_SHA256 = "021d62103c57c404f81f7de375fde2fb7507529412f1e1bae8fd4f3dcb8cb6cb"\', \'PARENT_SHA256 = "4d78f900c395ba41c71514340b77cbcc75643e3715002a25ce60cc6ae5eaf37d"\', 1), (\'tools/current_runtime/rankn_logical_not_v2\', \'tools/current_runtime/rankn_typed_classify_v1\', 2), (\'every original 2547 byte\', \'every original 2553 byte\', 1), (\'admission["opcode"] == 60026\', \'admission["opcode"] == 60027\', 1))\n', 1), ("DERIVED_SHA256 = '6b20280d5abeccce52ccd12e1100f476ce0e7868e31ef95d5eabf44f3a386374'", "DERIVED_SHA256 = 'bd341f1fc65f99b28a7d6e940564e704c64a72d34234e53223febb3202af3aa9'", 1))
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
scope = dict(__name__="typed_classify_complete_binding", __file__=str(Path(__file__).resolve()))
exec(compile(source, str(HERE / "derived-binding.py"), "exec"), scope)
DERIVATION = dict(original_path='tests/rankn_logical_not_v2/binding.py', original_sha256=ORIGINAL_SHA256, derived_sha256=DERIVED_SHA256,
                  complete_original_inverse=True, inherited=scope["DERIVATION"],
                  edits=[dict(before=a, after=b, occurrences=n) for a,b,n in EDITS])
bind = scope['bind']
SOURCE_SHA256 = scope['SOURCE_SHA256']
PARENT_SHA256 = scope['PARENT_SHA256']

def source_paths():
    return [Path(__file__).resolve(), ORIGINAL, *scope["source_paths"]()]
