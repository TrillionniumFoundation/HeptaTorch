"""Fixed actual-Torch branch observations; no HIA or gradient expectations."""
import hashlib
import json
import struct


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def cases():
    layouts = [
        ('scalar', [], [], 0, 1),
        ('vector', [2], [1], 0, 2),
        ('matrix', [2, 2], [2, 1], 0, 4),
        ('transpose', [2, 2], [1, 2], 0, 4),
        ('holes', [2, 2], [3, 1], 0, 5),
        ('offset-dense', [2, 2], [2, 1], 1, 5),
        ('singleton-zero-stride', [1, 2], [0, 1], 0, 2),
        ('empty', [0], [1], 0, 1),
    ]
    rows = []
    for layout, shape, strides, offset, storage in layouts:
        recipe = dict(shape=shape, strides=strides, offset=offset,
                      physical_hex=struct.pack('<'+'d'*storage, *[1., -2., 3., -4., 5.][:storage]).hex())
        for target in ('direct', 'neg'):
            rows.append(dict(id=layout+'/'+target+'/held-explicit', recipe=recipe,
                             target=target, seed='held-explicit', actions=['backward0', 'backward1', 'clear', 'backward2']))
        if layout in ('scalar', 'vector', 'matrix', 'transpose'):
            rows.append(dict(id=layout+'/clone/held-explicit', recipe=recipe,
                             target='clone', seed='held-explicit', actions=['backward0', 'backward1', 'clear', 'backward2']))
        if layout == 'scalar':
            for target in ('direct', 'neg'):
                rows.append(dict(id=layout+'/'+target+'/implicit', recipe=recipe,
                                 target=target, seed='implicit', actions=['backward0', 'backward1', 'clear', 'backward2']))
        if layout == 'matrix':
            for target in ('direct', 'neg'):
                rows.append(dict(id=layout+'/'+target+'/temporary-explicit', recipe=recipe,
                                 target=target, seed='temporary-explicit', actions=['backward0', 'backward1', 'clear', 'backward2']))
    assert len(rows) == 24
    return rows
