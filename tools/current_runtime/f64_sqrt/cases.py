"""Binary64 sqrt inputs chosen independently of measured output differences."""
import importlib.util
from pathlib import Path
import random

INF = 0x7ff0000000000000
SIGN = 1 << 63
FRACTION = (1 << 52) - 1
SPECIAL = (0, SIGN, 1, SIGN | 1, FRACTION, 1 << 52, (1 << 52) + 1,
           0x3fefffffffffffff, 0x3ff0000000000000, 0x4000000000000000,
           0x4010000000000000, 0xbff0000000000000, INF - 1, INF, SIGN | INF,
           INF | 1, SIGN | INF | 3, INF | (1 << 51), SIGN | INF | (1 << 51) | 31,
           0xffffffffffffffff)


def _blocks(name, words, size=4096):
    for start in range(0, len(words), size):
        block = words[start:start + size]
        yield {"name": name + "-" + str(start // size), "shape": (len(block),),
               "strides": (1,), "offset": 0, "words": block}


def cases():
    mantissas = (0, 1, 2, (1 << 51) - 1, 1 << 51, FRACTION - 1, FRACTION)
    words = [sign | exponent << 52 | fraction for exponent in range(2048)
             for sign in (0, SIGN) for fraction in mantissas]
    yield from _blocks("every-exponent-boundaries", words)
    rng = random.Random(641120261206)
    yield from _blocks("seeded-all-words", [rng.getrandbits(64) for _ in range(65536)])
    yield from _blocks("positive-finite-words", [rng.randrange(INF) for _ in range(65536)])
    # Every subnormal bit position, with immediate neighbors and both signs.
    words = sorted({sign | max(0, min(FRACTION, (1 << bit) + delta))
                    for bit in range(52) for delta in (-1, 0, 1) for sign in (0, SIGN)})
    yield from _blocks("subnormal-bit-neighbors", words)
    for word in SPECIAL:
        yield {"name": "scalar-" + format(word, "016x"), "shape": (),
               "strides": (), "offset": 0, "words": [word]}
    # Reuse actual alias geometries, not preserve-format materializations.
    path = Path(__file__).resolve().parent.parent / "half_view_arithmetic/cases.py"
    spec = importlib.util.spec_from_file_location("f64_sqrt_direct_geometries", path)
    fixtures = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fixtures)
    for index, geometry in enumerate(fixtures.geometries(6)):
        if geometry["nan_words"]:
            continue  # BF16-specific exhaustive words are not binary64 inputs.
        words = [SPECIAL[i % len(SPECIAL)] if i % 3 else rng.getrandbits(64)
                 for i in range(geometry["backing"])]
        yield {"name": "alias-" + str(index) + "-" + geometry["name"],
               "shape": tuple(geometry["shape"]), "strides": tuple(geometry["strides"]),
               "offset": geometry["offset"], "words": words}
    count = (1048576 - 160) // 8
    words = [SPECIAL[i % len(SPECIAL)] for i in range(count)]
    yield {"name": "maximum-constructor-frame", "shape": (count,), "strides": (1,),
           "offset": 0, "words": words}
    # The frame budget is byte-based: a direct F64 constructor cannot transport
    # 262,144 words in one request. A zero-stride alias exercises the unchanged
    # maximum tensor extent/output allocation without exceeding that input frame.
    yield {"name": "maximum-broadcast-output", "shape": (262144,), "strides": (0,),
           "offset": 0, "words": [0x4000000000000000]}
