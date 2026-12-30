"""Whole frozen unary gate with exact inverse for typed classification."""
import hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / 'tests/rankn_logical_not_v2/controls.py'
ORIGINAL_SHA256 = '522498317be0584b75645ea112dddac9fac2e9092f03dcc604b7b46b85c74df3'
DERIVED_SHA256 = '303134738b4fbcc18c746acfbccbc4530edae51f5a6cdc021dca2c31d7a08790'
EDITS = (('EDITS = ((\'(2, (0, 7, s.MASK)),\', \'(2, (0, 2, 7, s.MASK)),\', 1), (\'(5, (1, s.MASK)), (6, (1, s.MASK)), (7, (1, s.MASK))\', \'(4, (1, s.MASK)), (5, (1, s.MASK)), (6, (1, s.MASK)), (7, (1, s.MASK))\', 1), (\'for field in (3, 4):\', \'for field in (3,):\', 1), (\'range(1, 7)\', \'range(1, 2)\', 2), (\'[(147, 1, 5, sources[1]), good]\', \'[(147, 1, 5, sources[0]), good]\', 1), (\'controls/release-right-then-use\', \'controls/release-unary-input-then-use\', 1), (\'        populations = [\\n            ("left-conversion", cases.custom(5, large, [0, 0], words=[0x3c00]), cases.custom(0, large, [0, 0], words=[0x3f800000]), False),\\n            ("right-conversion-after-left", cases.source(5, [1, 1]), cases.custom(6, large, [0, 0], words=[0x3f80]), False),\\n            ("output-after-both-conversions", cases.source(5, [4096, 1]), cases.source(6, [1, 4096]), False),\\n            ("same-dtype-output", cases.custom(0, large, [0, 0], words=[0x3f800000]), cases.custom(0, large, [0, 0], words=[0x40000000]), False),\\n            ("differentiable-left-conversion", cases.custom(0, large, [0, 0], words=[0x3f800000]), cases.source(4, [1, 1]), True),\\n        ]\\n\', \'        populations = [\\n            ("unary-output-d" + str(dtype), cases.custom(dtype, large, [0, 0], words=[1]),\\n             cases.custom(dtype, [1, 1], [1, 1], words=[0]), False)\\n            for dtype in (0, 1, 2, 4, 5, 6)\\n        ] + [("unary-differentiable-output", cases.custom(0, large, [0, 0], words=[0x3f800000]),\\n              cases.custom(0, [1, 1], [1, 1], words=[0]), True)]\\n\', 1))\n', 'EDITS = ((\'(2, (0, 7, s.MASK)),\', \'(2, (0, 2, 7, s.MASK)),\', 1), (\'(5, (1, s.MASK)), (6, (1, s.MASK)), (7, (1, s.MASK))\', \'(4, (1, s.MASK)), (5, (1, s.MASK)), (6, (1, s.MASK)), (7, (1, s.MASK))\', 1), (\'for field in (3, 4):\', \'for field in (3,):\', 1), (\'range(1, 7)\', \'range(1, 2)\', 2), (\'[(147, 1, 5, sources[1]), good]\', \'[(147, 1, 5, sources[0]), good]\', 1), (\'controls/release-right-then-use\', \'controls/release-unary-input-then-use\', 1), (\'        populations = [\\n            ("left-conversion", cases.custom(5, large, [0, 0], words=[0x3c00]), cases.custom(0, large, [0, 0], words=[0x3f800000]), False),\\n            ("right-conversion-after-left", cases.source(5, [1, 1]), cases.custom(6, large, [0, 0], words=[0x3f80]), False),\\n            ("output-after-both-conversions", cases.source(5, [4096, 1]), cases.source(6, [1, 4096]), False),\\n            ("same-dtype-output", cases.custom(0, large, [0, 0], words=[0x3f800000]), cases.custom(0, large, [0, 0], words=[0x40000000]), False),\\n            ("differentiable-left-conversion", cases.custom(0, large, [0, 0], words=[0x3f800000]), cases.source(4, [1, 1]), True),\\n        ]\\n\', \'        populations = [\\n            ("unary-output-d" + str(dtype), cases.custom(dtype, large, [0, 0], words=[1]),\\n             cases.custom(dtype, [1, 1], [1, 1], words=[0]), False)\\n            for dtype in (0, 1, 2, 4, 5, 6)\\n        ] + [("unary-differentiable-output", cases.custom(0, large, [0, 0], words=[0x3f800000]),\\n              cases.custom(0, [1, 1], [1, 1], words=[0]), True)]\\n\', 1), (\'(2, (0, 2, 7, s.MASK))\', \'(2, (0, 4, 7, s.MASK))\', 1), (\'range(1, 2)\', \'range(1, 4)\', 2))\n', 1), ("DERIVED_SHA256 = '38c00ce40f7cf4496c19d6159d9f21c31f0b91483a5676b15f102c400bc0881a'", "DERIVED_SHA256 = '86ef0ac4edd92936675748a39ee3881969aee14d13f605909f258141c8bc439d'", 1))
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
scope = dict(__name__="typed_classify_complete_controls", __file__=str(Path(__file__).resolve()))
exec(compile(source, str(HERE / "derived-controls.py"), "exec"), scope)
DERIVATION = dict(original_path='tests/rankn_logical_not_v2/controls.py', original_sha256=ORIGINAL_SHA256, derived_sha256=DERIVED_SHA256,
                  complete_original_inverse=True, inherited=scope["DERIVATION"],
                  edits=[dict(before=a, after=b, occurrences=n) for a,b,n in EDITS])
controls = scope['controls']
resources = scope['resources']
