"""Fixed F32 clone-chain inputs; no Tensor or gradient result model."""
import hashlib
import importlib.util
import json
import math
from pathlib import Path

ORIGINAL = Path('/data/heptatorch-26f138-native-clone-retained720-v1/source/tests/rankn_clone_retain_grad_v1/cases.py')
ORIGINAL_SHA = '6750da85152f3fff89f18fa7eb6a32bd14e240c630a3f42ad1098069ac39b0b7'
LAYOUTS = ('direct', 'transpose', 'gapped-offset', 'zero-row', 'empty')
FORMATS = ('preserve_format', 'contiguous_format')


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def cases():
    raw = ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA:
        raise ValueError('entire original finite literal-input producer')
    spec = importlib.util.spec_from_file_location('clone_chain_original_literal_inputs', ORIGINAL)
    old = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(old)
    rows = []

    def make(root_rank, output_rank, layout, depth, fmt, release, family):
        shape = [1] * (root_rank - 2) + [4, 6]
        leaf = old.tensor(shape, old.strides(shape), 3, 40, root_rank % len(old.WORDS))
        views = []
        if layout != 'direct':
            tail, steps, offset = {
                'transpose': ([3, 2], [1, 3], 4),
                'gapped-offset': ([2, 3], [6, 2], 5),
                'zero-row': ([3, 3], [0, 1], 4),
                'empty': ([0, 3], [0, 0], 43),
            }[layout]
            shape = [1] * (output_rank - 2) + tail
            geometry = dict(dtype=0, shape=shape, strides=[0] * (output_rank - 2) + steps,
                            offset=offset, storage_elements=40)
            views = [dict(geometry)]
            if family == 'deep-clone':
                views.append(dict(geometry))
        count = math.prod(shape)
        normal = old.strides(shape)
        singleton = normal.copy(); singleton[0] = 0
        gapped = [2 * value for value in normal]
        broadcast = normal.copy(); broadcast[-2] = 0
        seeds = [old.tensor(shape, normal, 0, count, 0),
                 old.tensor(shape, singleton, 2, count + 5, 2),
                 old.tensor(shape, gapped, 2, 2 * count + 5, 4),
                 old.tensor(shape, broadcast, 1, count + 5, 6)]
        rows.append(dict(id='chain-r%02d-o%02d-%s-d%d-%s-%s' %
            (root_rank, output_rank, layout, depth, fmt, release), family=family, layout=layout,
            leaf=leaf, views=views, seeds=seeds, clone_depth=depth, memory_format=fmt,
            native_clone_mode=FORMATS.index(fmt), retain_graph=[True, True, False, False],
            create_graph=False, retain_each_node=True, clear_gradients_after_backward=1,
            release_order=release, source_population_sha256=
            '4d25bc8923c72222551e17e350133247acf0a0609724b8aefa26b186b431c8c0'))

    for rank in (5, 16, 64):
        for layout in LAYOUTS:
            for depth in (2, 3):
                for fmt in FORMATS:
                    for release in ('leaf-first', 'output-first'):
                        make(rank, rank, layout, depth, fmt, release, 'same-rank')
    for left, right in ((5, 64), (64, 5)):
        for layout in LAYOUTS[1:]:
            for fmt in FORMATS:
                for release in ('leaf-first', 'output-first'):
                    make(left, right, layout, 3, fmt, release, 'cross-rank-view')
    for rank in (5, 64):
        for layout in ('direct', 'transpose'):
            for fmt in FORMATS:
                for release in ('leaf-first', 'output-first'):
                    make(rank, rank, layout, 9, fmt, release, 'deep-clone')
    if len(rows) != 168 or len({row['id'] for row in rows}) != 168 or ORIGINAL.read_bytes() != raw:
        raise ValueError('entire unique fixed population and unchanged literal-input source')
    return rows


def coverage(rows):
    return dict(cases=len(rows), backward_calls=4 * len(rows),
        clone_constructions=sum(row['clone_depth'] for row in rows),
        view_constructions=sum(len(row['views']) for row in rows),
        retention_calls=sum(1 + len(row['views']) + row['clone_depth'] for row in rows),
        leaf_ranks=sorted({len(row['leaf']['shape']) for row in rows}),
        output_ranks=sorted({len(row['seeds'][0]['shape']) for row in rows}),
        clone_depths=sorted({row['clone_depth'] for row in rows}),
        view_depths=sorted({len(row['views']) for row in rows}),
        layouts={kind: sum(row['layout'] == kind for row in rows) for kind in LAYOUTS},
        families={kind: sum(row['family'] == kind for row in rows) for kind in sorted({row['family'] for row in rows})},
        memory_formats={kind: sum(row['memory_format'] == kind for row in rows) for kind in FORMATS},
        release_orders={kind: sum(row['release_order'] == kind for row in rows) for kind in ('leaf-first', 'output-first')},
        create_graph=False, expected_tensor_arithmetic_computed=False)
