#!/usr/bin/env python3
"""Exercise every public Z0 interval and both adjacent binary64 boundary words."""
import json
import struct
from pathlib import Path


def value(word):
    return struct.unpack("<d", struct.pack("<Q", word))[0]


def main():
    numbers = []
    for index in range(1, 16):
        boundary_word = (0x3fc00000 + index * 0x80000) << 32
        for word in (boundary_word - 1, boundary_word, boundary_word + 1):
            numbers.extend((value(word), -value(word)))
    centers = [0.0625, 0.21875, 0.3125, 0.4375, 0.625, 0.875, 1.25, 1.75,
               2.5, 3.5, 5.0, 7.0, 10.0, 14.0, 20.0, 32.0]
    for center in centers:
        numbers.extend((center, -center))
    normal = float.fromhex("0x1.0000000000000p-1022")
    tiny = float.fromhex("0x0.0000000000001p-1022")
    huge = float.fromhex("0x1.fffffffffffffp+1023")
    numbers.extend((0.0, -0.0, normal, -normal, tiny, -tiny, huge, -huge))
    numbers.extend((-0.1, 0.1, -0.2, 0.2, -0.7, 0.7, -1.234567890123, 1.234567890123,
                    -9.876543210987, 9.876543210987, -1e-50, 1e-50, -1e50, 1e50))
    assert len(numbers) == 144
    cases = []
    for size in (1, 16):
        for start in range(0, len(numbers), size):
            cases.append(dict(name=f"op15-z0-n{size:02d}-offset{start:03d}",
                              inputs=[dict(id="a", shape=[1, size], values=numbers[start:start + size], requires=True),
                                      dict(id="b", shape=[size, size], requires=False,
                                           values=[float(i == j) for i in range(size) for j in range(size)])],
                              nodes=[dict(id="u", operation=15, input="a")],
                              left="u", right="b", clear=["a", "u"], guard=None))
    assert len(cases) == 153
    output = Path(__file__).resolve().parent / "tanh-z0-boundaries"
    output.mkdir(exist_ok=False)
    (output / "cases.json").write_text(json.dumps(dict(schema="heptatorch.f64-tanh-z0.boundary-cases.v1",
        cases=cases, public_intervals=16, boundaries=15, values=144,
        adjacent_boundary_words=True, finite_input_and_forward_only=True), allow_nan=False, indent=2) + "\n")
    print(json.dumps(dict(cases=len(cases), values=len(numbers))))


if __name__ == "__main__":
    main()
