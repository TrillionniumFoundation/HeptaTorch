#!/usr/bin/env python3
"""Retain every original F64 case and add complete primitive bucket coverage."""
import importlib.util
from pathlib import Path
import random

HERE = Path(__file__).resolve().parent


def cases():
    path = HERE.parent / "f64_sqrt/cases.py"
    spec = importlib.util.spec_from_file_location("exha_amd_original_cases", path)
    original = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(original)
    for fixture in original.cases():
        yield {**fixture, "origin": "original-rne-matrix"}
    rng = random.Random(641220268192)

    def fixture(name, words):
        return {"name": name, "shape": (len(words),), "strides": (1,), "offset": 0,
                "words": words, "origin": "exha-profile-extension"}

    first, last, inner, scaled = [], [], [], []
    for bucket in range(8192):
        reduced = 0x3f800000 + (bucket << 11)
        fraction = (reduced & 0x7fffff) << 29
        exponent = (reduced >> 23) - 127 + 1023
        word = (exponent << 52) | fraction
        first.append(word)
        last.append(word + (1 << 40) - 1)
        inner.append(word + rng.randrange(1 << 40))
        selected_exponent = (1 if exponent & 1 else 2) + 2 * rng.randrange(1022)
        scaled.append((selected_exponent << 52) | fraction | rng.randrange(1 << 40))
    for name, words in (("rsqrt-all-bucket-first", first), ("rsqrt-all-bucket-last", last),
                        ("rsqrt-all-bucket-interior", inner), ("rsqrt-all-bucket-scaled", scaled)):
        yield fixture(name, words)
    rare_first = [((2045 + parity) << 52) | (fraction << 44)
                  for parity in (0, 1) for fraction in range(256)]
    yield fixture("rare-all-512-seeds-first", rare_first)
    yield fixture("rare-all-512-seeds-last", [word + (1 << 44) - 1 for word in rare_first])
    yield fixture("rare-subnormal-8192", [rng.randrange(1, 1 << 52) for _ in range(8192)])
    yield fixture("rare-high-normal-8192", [rng.randrange(0x7fd0000000000000, 0x7ff0000000000000)
                                          for _ in range(8192)])
