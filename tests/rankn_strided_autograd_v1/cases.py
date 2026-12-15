#!/usr/bin/env python3
"""Fixed F32 rank 5..64 direct-leaf AsStrided graph population.

This module creates only byte fixtures and recipes. It imports neither Torch
nor a native runtime and computes no forward values or derivatives.
"""
import hashlib
import json
import math
import struct

SCHEMA = "heptatorch.rankn-strided-autograd.direct-leaf.v1"
DTYPE = 0
RANKS = tuple(range(5, 65))
CROSS_RANKS = (5, 6, 8, 16, 32, 64)
RETAIN_GRAPH = (True, True, False, False)
WORDS = (
    0x00000000, 0x80000000, 0x3f800000, 0xbf800000,
    0x3e800000, 0xbe800000, 0x4b800000, 0xcb800000,
    0x33800000, 0xb3800000, 0x00800000, 0x80800000,
    0x007fffff, 0x807fffff, 0x3f000001, 0xbf000001,
    0x3fc00000, 0xbfc00000, 0x40000000, 0xc0000000,
)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def contiguous_strides(shape):
    stride = 1
    result = [0] * len(shape)
    for axis in range(len(shape) - 1, -1, -1):
        result[axis] = stride
        stride *= max(shape[axis], 1)
    return result


def physical_words(count, phase):
    return b"".join(struct.pack("<I", WORDS[(index * 7 + phase) % len(WORDS)])
                    for index in range(count)).hex()


def tensor(shape, strides, offset, storage_elements, phase):
    assert len(shape) == len(strides) and 5 <= len(shape) <= 64
    assert all(value >= 0 for value in shape + strides) and offset >= 0
    count = math.prod(shape)
    if count:
        assert offset + sum((extent - 1) * stride
                            for extent, stride in zip(shape, strides)) < storage_elements
    return dict(dtype=DTYPE, shape=list(shape), strides=list(strides), offset=offset,
                storage_elements=storage_elements,
                physical_hex=physical_words(storage_elements, phase))


def lift(shape, strides, rank):
    assert 5 <= rank <= 64 and len(shape) <= rank
    padding = rank - len(shape)
    # Size-one dimensions deliberately have both zero and noncanonical strides.
    prefix = [0 if axis % 2 else 19 for axis in range(padding)]
    return [1] * padding + list(shape), prefix + list(strides)


def seed(shape, phase):
    count = math.prod(shape)
    # All numerical cases use a contiguous explicit seed. Noncontiguous seed
    # admission is outside this first contract and is tested as a refusal.
    return tensor(list(shape), contiguous_strides(shape), 0, count, phase)


PROFILES = (
    ("identity", (2, 3), (2, 3), (3, 1), 0),
    ("transpose", (2, 3), (3, 2), (1, 3), 0),
    ("gapped", (3, 4), (2, 3), (4, 1), 1),
    ("partial", (2, 3), (2, 2), (3, 1), 1),
    ("positive-overlap", (2, 3), (2, 3), (1, 1), 0),
    ("zero-row", (2, 3), (2, 3), (0, 1), 0),
    ("zero-all", (2, 3), (2, 3), (0, 0), 2),
    ("empty-view", (2, 3), (0, 3), (3, 1), 17),
    ("empty-leaf", (0, 3), (0, 3), (3, 1), 17),
    ("outside-leaf-logical-span", (2, 3), (2, 3), (3, 1), -2),
)

STRESS = (
    ("inner-vector8", (1, 8), (8, 8), (1, 0)),
    ("inner-vector33", (1, 33), (2, 33), (1, 0)),
    ("outer-vector33", (1, 33), (7, 33), (0, 1)),
    ("outer-vector64", (1, 64), (7, 64), (0, 1)),
    ("two-zero-axes", (1, 1), (17, 17), (0, 0)),
    ("positive-overlap17", (1, 33), (17, 17), (1, 1)),
    ("three-expanded-axes", (1, 3), (3, 2, 3), (0, 0, 1)),
    ("many-active-axes", None, None, None),
)


def make_case(label, leaf_rank, view_rank, leaf_tail, view_tail, view_strides,
              relative_offset, variant, family):
    leaf_shape = [1] * (leaf_rank - len(leaf_tail)) + list(leaf_tail)
    leaf_count = math.prod(leaf_shape)
    leaf_offset = 2
    storage_elements = leaf_offset + leaf_count + 4
    leaf = tensor(leaf_shape, contiguous_strides(leaf_shape), leaf_offset,
                  storage_elements, 3 + variant * 5)
    view_shape, strides = lift(view_tail, view_strides, view_rank)
    view_offset = leaf_offset + relative_offset
    # An empty view can carry an offset beyond the physical backing allocation.
    if math.prod(view_shape):
        assert view_offset + sum((size - 1) * stride
                                 for size, stride in zip(view_shape, strides)) < storage_elements
    geometry = dict(dtype=DTYPE, shape=view_shape, strides=strides,
                    offset=view_offset, storage_elements=storage_elements)
    seeds = [seed(view_shape, variant * 5 + step * 3) for step in range(4)]
    return dict(id=label, schema=SCHEMA, family=family, leaf=leaf, view=geometry,
                seeds=seeds, retain_graph=list(RETAIN_GRAPH),
                clear_gradient_after_backward=1,
                direct_contiguous_leaf=True, chained_view_input=False,
                create_graph=False, retain_view_gradient=False)


def cases():
    result = []
    for rank in RANKS:
        for name, leaf_tail, view_tail, strides, offset in PROFILES:
            for variant in range(3):
                result.append(make_case(f"rank{rank:02d}-{name}-v{variant}", rank, rank,
                    leaf_tail, view_tail, strides, offset, variant, "all-60-ranks"))
    for leaf_rank in CROSS_RANKS:
        for view_rank in CROSS_RANKS:
            for name, leaf_tail, view_tail, strides, offset in PROFILES[:4]:
                result.append(make_case(f"cross{leaf_rank:02d}-{view_rank:02d}-{name}",
                    leaf_rank, view_rank, leaf_tail, view_tail, strides, offset,
                    (leaf_rank + view_rank) % 3, "cross-rank"))
    for rank in CROSS_RANKS:
        for name, leaf_tail, view_tail, strides in STRESS:
            if name == "many-active-axes":
                axes = min(rank, 8)
                leaf_tail = (2,) * axes
                view_tail = (2,) * axes
                strides = (1,) * axes
            for variant in range(3):
                result.append(make_case(f"stress{rank:02d}-{name}-v{variant}", rank, rank,
                    leaf_tail, view_tail, strides, 0, variant, "reduction-stress"))
    assert len(result) == 2088 and len({row["id"] for row in result}) == len(result)
    assert all(math.prod(row["leaf"]["shape"]) <= 256
               and math.prod(row["view"]["shape"]) <= 4096 for row in result)
    return result


if __name__ == "__main__":
    rows = cases()
    print(json.dumps(dict(schema=SCHEMA, cases=len(rows), population_sha256=digest(rows),
        ranks=list(RANKS), direct_leaf_cases=len(rows), backward_calls=len(rows) * 4,
        zero_grad_calls=len(rows), actual_torch_executed=False, native_executed=False),
        sort_keys=True))
