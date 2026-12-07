#!/usr/bin/env python3
"""Independently reconstruct every integral reciprocal input and native result."""
from fractions import Fraction
from functools import lru_cache
import argparse
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import struct

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--repo', required=True, type=Path)
parser.add_argument('--run', required=True, type=Path)
parser.add_argument('--output', required=True, type=Path)
args = parser.parse_args()
REPO = args.repo.resolve()
RUN = args.run.resolve()
Q = RUN / 'qualification'
OUT = args.output
sha = lambda b: hashlib.sha256(b).hexdigest()
load = lambda p: json.loads(p.read_bytes())
result, ci = load(Q / 'result.json'), load(RUN / 'ci.json')
assert result['status'] == ci['status'] == 'SCOPED_PASS'
assert sha((Q / 'result.json').read_bytes()) == ci['qualification_sha256']
spec = importlib.util.spec_from_file_location('integral_inputs', REPO / 'tools/current_runtime/native_integral_unary/cases.py')
fixtures = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixtures)

def exact32(word):
    exponent = (word >> 23) & 255
    assert exponent != 255
    mantissa = (word & 0x7fffff) + ((1 << 23) if exponent else 0)
    power = (exponent if exponent else 1) - 127 - 23
    return Fraction(mantissa << power) if power >= 0 else Fraction(mantissa, 1 << -power)

def nearest32(value):
    # A host float only locates a cell. Exact rational distances select the
    # nearest endpoint and resolve ties, including double-rounding neighbors.
    seed, = struct.unpack('<I', struct.pack('<f', float(value)))
    candidates = [word for word in (seed - 1, seed, seed + 1) if 0 <= word < 0x7f800000]
    return min(candidates, key=lambda word: (abs(exact32(word) - value), word & 1))

@lru_cache(maxsize=None)
def independently_rounded(value):
    if not value:
        return 0x7f800000
    promoted = nearest32(Fraction(abs(value)))
    quotient = nearest32(1 / exact32(promoted))
    return quotient | ((value < 0) << 31)

def outer_frames(raw, magic):
    frames, pos = [], 0
    while pos < len(raw):
        tag, size = struct.unpack_from('<8sQ', raw, pos)
        assert tag == magic and 32 <= size <= 1 << 20
        pos += 16
        assert pos + size <= len(raw)
        frames.append(raw[pos:pos + size]); pos += size
    assert pos == len(raw)
    return frames

def response(raw):
    tag, version, count, status = struct.unpack_from('<8s3Q', raw)
    assert tag == b'HTORSP03' and version == 3
    rows, pos = [], 32
    if status:
        assert count == 0 and len(raw) == 32
    for _ in range(count):
        op, error, value, size = struct.unpack_from('<4Q', raw, pos); pos += 32
        assert error == 0 and pos + size <= len(raw)
        rows.append((op, value, raw[pos:pos + size])); pos += size
    assert pos == len(raw)
    return status, rows

streams, total = {}, 0
for item in result['transports']:
    directory = Q / item['name']
    receipt = load(directory / 'transport.json')
    assert sha((directory / 'transport.json').read_bytes()) == item['receipt_sha256']
    assert receipt['exit_code'] == 0 and receipt['responses_before_stdin_eof']
    req, rsp = (directory / 'requests.frames.bin').read_bytes(), (directory / 'responses.frames.bin').read_bytes()
    assert sha(req) == item['requests_sha256'] and sha(rsp) == item['responses_sha256']
    requests, responses = outer_frames(req, b'HTOWNR01'), outer_frames(rsp, b'HTOWNS01')
    assert len(requests) == len(responses) == item['frames'] == receipt['frames']
    parsed = []
    for request, reply in zip(requests, responses, strict=True):
        magic, count, size, reserved = struct.unpack_from('<8s3Q', request)
        assert magic == b'HTORCH03' and size == len(request) and reserved == 0
        commands = [struct.unpack_from('<8Q', request, 32 + 64 * i) for i in range(count)]
        status, rows = response(reply)
        if not status:
            assert len(rows) == count and [row[0] for row in rows] == [command[0] for command in commands]
        parsed.append((commands, status, rows, request))
    streams[item['name']] = parsed; total += len(parsed)
assert total == result['protocol_frames'] == 5314 and len(streams) == 39

captures, offset = {}, 0
raw_capture = (Q / 'torch-words.bin').read_bytes()
assert sha(raw_capture) == result['torch_words_sha256']
while offset < len(raw_capture):
    size, = struct.unpack_from('<Q', raw_capture, offset)
    captures[offset] = raw_capture[offset + 8:offset + 8 + size]
    assert len(captures[offset]) == size
    offset += 8 + size
assert offset == len(raw_capture) and len(captures) == 512
used_captures = set()

def captured(row):
    data = captures[row['offset']]
    assert len(data) == row['bytes'] and sha(data) == row['sha256']
    assert row['offset'] not in used_captures
    used_captures.add(row['offset'])
    return data

def next_frame(events, pos, opcode):
    while pos < len(events):
        item = events[pos]; pos += 1
        if len(item[0]) == 1 and item[0][0][0] == opcode:
            return pos, item
    raise AssertionError(('missing frame', opcode))

cursors, row_at, elements = {}, 0, 0
for index, (dtype, geometry, raw_input) in enumerate(fixtures.cases()):
    if dtype == 2 and geometry['name'] == 'empty-high-offset':
        group = index - index % 16
        for prefix in ('candidate', 'parent'):
            name = f'{prefix}-{group:04d}'
            events, pos = streams[name], cursors.get(name, 2)
            pos, creation = next_frame(events, pos, 97)
            assert creation[1] == 0 and creation[0][0][1] == dtype and creation[3][160:] == raw_input
            root_token = creation[2][0][1]
            pos, refused = next_frame(events, pos, 69)
            assert refused[1] == 3 and refused[2] == [] and refused[0][0][1] == root_token
            pos, released = next_frame(events, pos, 41)
            assert released[1] == 0 and released[0][0][1] == root_token
            cursors[name] = pos
        continue
    row = result['cases'][row_at]; row_at += 1
    assert dtype == row['dtype'] and json.loads(json.dumps(geometry)) == row['geometry']
    assert sha(raw_input) == row['input_sha256']
    values = []
    for logical in itertools.product(*(range(n) for n in geometry['shape'])):
        at = geometry['offset'] + sum(i * stride for i, stride in zip(logical, geometry['strides'], strict=True))
        values.append(raw_input[at] if dtype == 1 else struct.unpack_from('<q', raw_input, at * 8)[0])
    expected = b''.join(struct.pack('<I', independently_rounded(value)) for value in values)
    physical, logical_capture = captured(row['torch_physical']), captured(row['torch_logical'])
    assert expected == logical_capture and len(expected) == 4 * row['elements']
    physical_expected = bytearray(len(expected))
    for ordinal, logical in enumerate(itertools.product(*(range(n) for n in geometry['shape']))):
        at = sum(i * stride for i, stride in zip(logical, row['output_strides'], strict=True))
        physical_expected[at * 4:at * 4 + 4] = expected[ordinal * 4:ordinal * 4 + 4]
    assert bytes(physical_expected) == physical
    group = index - index % 16
    for prefix in ('candidate', 'parent'):
        name = f'{prefix}-{group:04d}'
        events, pos = streams[name], cursors.get(name, 2)
        pos, creation = next_frame(events, pos, 97)
        # This case's raw input is bound to the actual native constructor.
        assert creation[1] == 0 and creation[0][0][1] == dtype
        assert creation[3][160:] == raw_input, (index, prefix, len(creation[3][160:]), len(raw_input), geometry['name'])
        root_token = creation[2][0][1]
        pos, unary = next_frame(events, pos, 3)
        assert unary[0][0][1] == 17
        if prefix == 'parent':
            assert unary[1] == 7 and unary[2] == []
            cursors[name] = pos
            continue
        assert unary[1] == 0
        output_token = unary[2][0][1]
        pos, meta = next_frame(events, pos, 13)
        assert meta[0][0][1] == output_token
        fields = struct.unpack('<16Q', meta[2][0][2])
        rank, count, grad = fields[:3]
        assert rank == len(geometry['shape']) and count == row['elements'] and grad == 0
        assert list(fields[3:3 + rank]) == list(geometry['shape'])
        assert list(fields[7:7 + rank]) == row['output_strides']
        assert fields[13] == fields[14] == 0 and fields[15] == len(physical)
        pos, first = next_frame(events, pos, 98)
        assert first[0][0][1] == output_token and first[2][0][2] == expected
        released = set()
        while True:
            commands, status, replies, _ = events[pos]; pos += 1
            assert status == 0
            for command in commands:
                if command[0] == 41:
                    released.add(command[1])
            if len(commands) == 1 and commands[0][0] == 98 and commands[0][1] == output_token:
                assert replies[0][2] == expected and root_token in released
                assert output_token not in released
                break
        cursors[name] = pos
    elements += row['elements']
assert row_at == result['case_count'] == 256 and elements == result['elements'] == 107103
assert used_captures == set(captures)
report = {'schema': 'heptatorch.integral-reciprocal-independent-readback.v1',
          'status': 'PASS_SCOPED_PHYSICAL_READBACK', 'cases': row_at, 'elements': elements,
          'independent_reference': 'Exact Fraction distances to neighboring binary32 cells, with ties-to-even',
          'actual_constructor_inputs_bound': 512, 'old_native_refusals_bound': 256,
          'native_outputs_bound_before_and_after_input_release': 512,
          'complete_protocol_frames_parsed': total, 'sessions': len(streams), 'capture_frames': len(captures),
          'source_sha256': result['source_sha256'], 'native_sha256': result['native_sha256'],
          'qualification_sha256': ci['qualification_sha256'],
          'physical_and_logical_words_match_independent_reference': True,
          'native_or_torch_execution_performed_here': False, 'canonical_credit': False,
          'full_pytorch_rewrite_complete': False,
          'limitations': ['Full Owner snapshots were not saved; original live Owner equality assertions are not re-executed here.',
                          'Existing source, build and oracle checks are covered by their original receipts and archive readback; this reader checks actual numerical streams.']}
OUT.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
print(json.dumps(report, sort_keys=True))
