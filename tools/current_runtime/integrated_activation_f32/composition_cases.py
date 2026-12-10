"""Freeze the original 180 compositions and 270 added mixed activation cases."""
import itertools
import struct

OLD_NAMES = ("hardsigmoid", "hardswish", "elu", "hardshrink", "softshrink")
NEW_NAMES = ("leaky_relu", "silu", "softplus")
NAMES = OLD_NAMES + NEW_NAMES
ORIGINAL_CHAINS = tuple(itertools.product(OLD_NAMES, repeat=2)) + (
    ("elu", "hardswish", "softshrink"),
    ("hardshrink", "elu", "hardsigmoid"),
    ("hardswish", "softshrink", "elu"),
    ("softshrink", "hardsigmoid", "hardshrink"),
    ("hardsigmoid", "elu", "hardswish"),
)
CHAINS = ORIGINAL_CHAINS + tuple(
    row for row in itertools.product(NAMES, repeat=2) if row not in ORIGINAL_CHAINS
) + tuple(itertools.permutations(NEW_NAMES))
GEOMETRIES = (
    ("scalar", (), (), 0, 1),
    ("vector-tail", (17,), (1,), 0, 17),
    ("singleton-middle", (2, 1, 3), (3, 17, 1), 2, 10),
    ("transpose", (2, 3), (1, 2), 1, 8),
    ("gapped", (2, 3), (9, 2), 1, 16),
    ("channels-last", (2, 3, 2, 2), (12, 1, 6, 3), 0, 24),
)
VALUES = (-4.0, -3.0, -1.25, -0.5, -0.125, 0.0, 0.125, 0.5, 1.25, 3.0, 4.0)


def cases():
    result = []
    for label, shape, strides, offset, span in GEOMETRIES:
        for index, chain in enumerate(CHAINS):
            raw = struct.pack("<" + "f" * span,
                              *(VALUES[(element + index) % len(VALUES)] for element in range(span)))
            result.append(dict(index=len(result), geometry=label, shape=list(shape),
                               input_strides=list(strides), input_offset=offset,
                               span=span, chain=list(chain), root_hex=raw.hex(),
                               original_exact_case=index < len(ORIGINAL_CHAINS),
                               requires_grad=True))
    assert len(ORIGINAL_CHAINS) == 30 and len(CHAINS) == 75
    assert len(result) == 450 and sum(row["original_exact_case"] for row in result) == 180
    return result
