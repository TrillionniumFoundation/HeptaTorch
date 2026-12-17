"""The original 100 literal requests only; no derivative or output oracle."""
import hashlib
import itertools
import json
import math
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
WIRE_SHA = 'c01149dab951fc7c5fa3b4e7636fb441b68220a0569c6ce42c75597d55cc4982'
NATIVE_SOURCE_SHA = 'f4a2a42f90b02be340ebea5507e75761ab74a0cf818a690d3ffb0d940f0bbb44'

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def dense(shape):
    answer = []
    step = 1
    for size in reversed(shape):
        answer.append(step)
        step *= max(size, 1)
    return list(reversed(answer))

def literal_words(dtype, values):
    if dtype == 5:
        return b''.join(struct.pack('<e', value) for value in values).hex()
    need(dtype == 6, 'the literal BFloat16 input dtype')
    words = []
    for value in values:
        raw = struct.unpack('<I', struct.pack('<f', value))[0]
        need(raw & 65535 == 0, 'every literal input and seed has exact BFloat16 bits')
        words.append(raw >> 16)
    return struct.pack('<' + 'H' * len(words), *words).hex()

def requests():
    rows = []
    for dtype, rank, chain, kind in itertools.product(
            (5, 6), (5, 64), ('CV', 'CCV', 'CVC', 'CVCV', 'VCVC'),
            ('slice', 'transpose', 'overlap', 'zero_stride', 'empty')):
        shape = [1] * (rank - 2) + [2, 3]
        initial = list(shape)
        steps = []
        for edge, operation in enumerate(chain):
            old = list(shape)
            n = math.prod(old)
            if operation == 'C':
                shape = list(old)
                row = dict(edge=edge, operation='C', input_shape=old,
                           output_shape=list(shape), torch_call='Tensor.clone()',
                           explicit_memory_format_argument=False)
            else:
                rows_count, cols = old[-2:]
                if kind == 'slice':
                    shape = [1] * (rank - 2) + [rows_count, max(cols - 1, 1)]
                    strides = dense(old)
                elif kind == 'transpose':
                    shape = [1] * (rank - 2) + [cols, rows_count]
                    strides = [n] * (rank - 2) + [1, cols]
                elif kind == 'overlap':
                    shape = [1] * (rank - 2) + [2, 2]
                    strides = [n] * (rank - 2) + [1, 1]
                elif kind == 'zero_stride':
                    shape = [1] * (rank - 2) + [2, 2]
                    strides = [n] * (rank - 2) + [0, 0]
                else:
                    need(kind == 'empty', 'the fifth literal geometry family')
                    shape = [1] * (rank - 2) + [0, 3]
                    strides = dense(shape)
                wire = struct.pack('<' + 'Q' * (4 + 2 * rank),
                                   dtype, rank, 0, n, *shape, *strides)
                row = dict(edge=edge, operation='V', input_shape=old,
                           output_shape=list(shape), strides=strides,
                           storage_offset=0, native_requested_storage_elements=n,
                           native_wire_geometry_hex=wire.hex(),
                           torch_call='torch.as_strided(input, size, stride, storage_offset=0)')
            steps.append(row)
        seed = [(1, -2, 3, -1)[i % 4] for i in range(math.prod(shape))]
        index = len(rows)
        rows.append(dict(index=index,
            case_id='%03d-dtype%d-rank%d-%s-%s' % (index, dtype, rank, chain, kind),
            dtype=dtype, rank=rank, chain=chain, kind=kind,
            leaf_shape=initial, leaf_strides=dense(initial),
            leaf_literal_hex=literal_words(dtype, [0, 1, -1, 0.5, -0.5, 2]),
            steps=steps, seed_shape=list(shape), seed_literal_hex=literal_words(dtype, seed),
            seed_literal_integers=seed, backward_cycles=2,
            graph_release_order=(list(range(len(chain) + 1)) if index % 2
                                 else list(reversed(range(len(chain) + 1))))))
    need(len(rows) == 100, 'complete original100 literal request population')
    return rows

def population(bind):
    original_raw = bind(HERE / 'basis-native2774-numeric.py', NATIVE_SOURCE_SHA, 18440)
    wire_raw = bind(HERE / 'original-view-wire-census100.json', WIRE_SHA, 195903)
    census = json.loads(wire_raw)
    rows = requests()
    seen = []
    for row in rows:
        views = []
        for step in row['steps']:
            if step['operation'] == 'V':
                raw = bytes.fromhex(step['native_wire_geometry_hex'])
                views.append(dict(edge=step['edge'], hex=raw.hex(),
                                  geometry=dict(bytes=len(raw),
                                                sha256=hashlib.sha256(raw).hexdigest())))
        seen.append(dict(index=row['index'], views=views))
    need(seen == census and sum(len(x['views']) for x in seen) == 140,
         'all140 original requested native geometry bytes remain exactly unchanged')
    need(rows[16]['steps'][3]['strides'][-2:] == [1, 2],
         'the second nominal-transpose literal request is preserved')
    return rows, dict(
        original_native_source=dict(bytes=len(original_raw), sha256=NATIVE_SOURCE_SHA),
        original_wire_census=dict(bytes=len(wire_raw), sha256=WIRE_SHA),
        complete_literal_cases=100, complete_original_view_requests=140,
        no_native_source_imported_or_executed=True,
        no_native_reference_function_used_as_oracle=True,
        request_geometries_not_inferred_from_expected_gradients=True)
