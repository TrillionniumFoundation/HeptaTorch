#!/usr/bin/env python3
"""Fixed direct-leaf F32 clone/retain recipes; no Tensor or gradient result model."""
import hashlib
import json
import math
import struct

SCHEMA = 'heptatorch.rankn-clone-retain-grad.population.v1'
RANKS = tuple(range(5, 65))
LAYOUTS = ('canonical', 'singleton-zero', 'empty')
FORMATS = ('preserve_format', 'contiguous_format')
WORDS = (0x00000000, 0x80000000, 0x3e800000, 0xbf000000, 0x3f800000,
         0xc0000000, 0x40800000, 0x41000000, 0x3e000000, 0xbe800000)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def strides(shape):
    result = [0] * len(shape)
    value = 1
    for axis in range(len(shape) - 1, -1, -1):
        result[axis] = value
        value *= max(shape[axis], 1)
    return result


def tensor(shape, steps, offset, storage, phase):
    assert 5 <= len(shape) <= 64 and len(shape) == len(steps)
    assert all(type(x) is int and x >= 0 for x in [*shape, *steps, offset, storage])
    if math.prod(shape):
        assert offset + sum((n - 1) * s for n, s in zip(shape, steps)) < storage
    physical = b''.join(struct.pack('<I', WORDS[(i * 3 + phase) % len(WORDS)]) for i in range(storage))
    return dict(dtype=0, shape=list(shape), strides=list(steps), offset=offset,
                storage_elements=storage, physical_hex=physical.hex())


def make(rank, layout, memory_format, mutation):
    shape = [1] * (rank - 2) + ([0, 3] if layout == 'empty' else [2, 3])
    leaf_strides = strides(shape)
    if layout == 'singleton-zero':
        leaf_strides[0] = 0
    leaf = tensor(shape, leaf_strides, 2, 15, rank % len(WORDS))
    normal = strides(shape)
    zero_singleton = normal.copy(); zero_singleton[0] = 0
    gapped = [2 * value for value in normal]
    broadcast = normal.copy(); broadcast[-2] = 0
    seeds = [tensor(shape, normal, 0, math.prod(shape), 0),
             tensor(shape, zero_singleton, 2, math.prod(shape) + 5, 2),
             tensor(shape, gapped, 2, 17, 4),
             tensor(shape, broadcast, 1, 7, 6)]
    return dict(schema=SCHEMA,
        id=f'clone-retain-rank{rank:02d}-{layout}-{memory_format}-mutation{int(mutation)}',
        family='all-60-ranks', leaf_layout=layout, leaf=leaf, seeds=seeds,
        memory_format=memory_format, native_clone_mode=FORMATS.index(memory_format),
        repeat_retain_calls=2, retain_leaf=True, retain_clone=True,
        retain_graph=[True, True, False, False], create_graph=False,
        clear_gradient_after_backward=1,
        mutation={'kind': 'detached-root-fill-after-clone-and-retain', 'value': 9} if mutation else None,
        direct_contiguous_leaf_parent=True, clone_chains=False)


def cases():
    rows = [make(rank, layout, memory_format, mutation)
            for rank in RANKS for layout in LAYOUTS for memory_format in FORMATS for mutation in (False, True)]
    assert len(rows) == len({r['id'] for r in rows}) == 720
    return rows


def coverage(rows):
    return dict(cases=len(rows), clone_calls=len(rows), backward_calls=sum(len(r['seeds']) for r in rows),
        retention_calls=sum(2 * r['repeat_retain_calls'] for r in rows),
        gradient_clear_assignments=2 * len(rows), ranks=sorted({len(r['leaf']['shape']) for r in rows}),
        layouts={x: sum(r['leaf_layout'] == x for r in rows) for x in LAYOUTS},
        memory_formats={x: sum(r['memory_format'] == x for r in rows) for x in FORMATS},
        detached_leaf_mutations=sum(r['mutation'] is not None for r in rows),
        nonempty_cases=sum(math.prod(r['leaf']['shape']) != 0 for r in rows),
        empty_cases=sum(math.prod(r['leaf']['shape']) == 0 for r in rows),
        finite_literal_F32_inputs=True, direct_contiguous_leaf_parent_only=True,
        graph_chaining_qualified=False, create_graph=False,
        actual_torch_executed=False, native_executed=False, expected_tensor_arithmetic_computed=False)


if __name__ == '__main__':
    values = cases()
    print(json.dumps(dict(schema=SCHEMA, population_sha256=digest(values), **coverage(values)), sort_keys=True))
