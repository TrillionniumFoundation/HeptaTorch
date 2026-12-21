"""Independent complete ordinary-protocol reader for the frozen neg capture."""
import collections
import hashlib
import json
import math
from pathlib import Path
import struct

CODES = {0: ('float32', 4), 4: ('float64', 8), 7: ('complex64', 8), 8: ('complex128', 16)}
BY_NAME = {v[0]: (k, v[1]) for k, v in CODES.items()}

def pin(data):
    return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}

def key(row):
    return json.dumps({k: v for k, v in row.items() if k != 'label'}, sort_keys=True)

class Reader:
    def __init__(self):
        self.inputs = {}

    def read(self, path, expected=None):
        path = Path(path)
        s = path.stat()
        physical = [s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_mode, s.st_nlink]
        data = path.read_bytes()
        a = path.stat()
        assert physical == [a.st_dev, a.st_ino, a.st_size, a.st_mtime_ns, a.st_ctime_ns, a.st_mode, a.st_nlink]
        p = pin(data)
        if expected is not None:
            assert p == {k: expected[k] for k in ('bytes', 'sha256')}, str(path)
        value = {**p, 'physical': physical}
        assert str(path) not in self.inputs or self.inputs[str(path)] == value
        self.inputs[str(path)] = value
        return data

    def json(self, path):
        return json.loads(self.read(path))

    def check_unchanged(self):
        for path, expected in list(self.inputs.items()):
            self.read(path, expected)

def wire(reader, folder, profile, spec, actual):
    tr = reader.json(folder / 'transport.json')
    assert tr['exit_code'] == 0 and tr['clean_eof'] and tr['process_stopped']
    assert tr['error'] is None and not tr['cleanup_errors'] and not tr['automatic_request_retry']
    image = {k: profile['image'][k] for k in ('bytes', 'sha256')}
    assert tr['binary_before'] == tr['binary_after'] == image
    data = {n: reader.read(folder / n, tr[n]) for n in ('frames.jsonl', 'requests.frames.bin', 'responses.frames.bin')}
    assert reader.read(folder / 'stderr.bin', tr['stderr']) == b''
    assert reader.read(folder / 'stdout-after-responses.bin', tr['stdout_after_responses']) == b''
    events = [json.loads(x) for x in data['frames.jsonl'].splitlines()]
    assert len(events) == tr['attempted_frames'] == tr['completed_frames'] == actual['terminal']['frames']
    req_at = res_at = 0
    metadata = {}
    seen = set()
    literals = []
    unary = []
    released = []
    statuses = collections.Counter()
    audits = 0
    for ordinal, event in enumerate(events, 1):
        assert event['frame'] == ordinal and 'transport_error' not in event
        nq, nr = event['request']['bytes'], event['response']['bytes']
        request = data['requests.frames.bin'][req_at:req_at + nq]
        response = data['responses.frames.bin'][res_at:res_at + nr]
        req_at += nq
        res_at += nr
        assert pin(request) == event['request'] and pin(response) == event['response']
        assert request[:8] == b'HTOWNR01' and struct.unpack_from('<Q', request, 8)[0] + 16 == nq
        assert response[:8] == b'HTOWNS01' and struct.unpack_from('<Q', response, 8)[0] + 16 == nr
        body, raw = request[16:], response[16:]
        magic, count, extent, version = struct.unpack_from('<8s3Q', body)
        assert (magic, version) == (b'HTORCH03', 0) and extent == len(body) and 32 + 64 * count <= extent
        commands = [struct.unpack_from('<8Q', body, 32 + 64 * i) for i in range(count)]
        rmagic, rversion, rcount, status = struct.unpack_from('<8s3Q', raw)
        assert rmagic == b'HTORSP03' and rversion == 3 and status == event['status']
        statuses[status] += 1
        if status:
            assert rcount == 0 and len(raw) == 32
            continue
        assert rcount == count
        rows = []
        offset = 32
        for command in commands:
            assert offset + 32 <= len(raw)
            opcode, error, value, length = struct.unpack_from('<4Q', raw, offset)
            offset += 32
            assert opcode == command[0] and error == 0 and offset + length <= len(raw)
            rows.append((opcode, value, raw[offset:offset + length]))
            offset += length
        assert offset == len(raw)
        for index, (command, row) in enumerate(zip(commands, rows)):
            opcode, value, payload = row
            assert opcode in (2, 3, 4, 6, 13, 41, 53, 57, 91, 96, 97, 98, 111, 116, 159)
            if opcode == 97:
                code = command[1]
                rank, requires, *config = struct.unpack_from('<8Q', body, command[2])
                assert rank <= 4 and requires in (0, 1) and code in CODES
                shape = tuple(config[:rank])
                assert config[rank:4] == [0] * (4 - rank)
                at, size = config[4:]
                assert at + size <= len(body) and size == math.prod(shape) * CODES[code][1]
                literals.append((code, shape, requires, body[at:at + size].hex()))
                assert not payload and value >> 32
            elif opcode == 13:
                assert index + 1 < len(rows) and commands[index + 1][:3] == (96, command[1], 0)
                typed = rows[index + 1]
                assert value == command[1] and len(payload) == 128 and len(typed[2]) == 32
                words = struct.unpack('<16Q', payload)
                code, width, incarnation, leaf = struct.unpack('<4Q', typed[2])
                rank, number, requires = words[:3]
                assert code in CODES and width == CODES[code][1] and typed[1] == code
                assert rank <= 4 and requires in (0, 1) and leaf in (0, 1) and incarnation
                assert math.prod(words[3:3 + rank]) == number and words[14] % width == 0
                metadata[command[1]] = {'handle': command[1], 'shape': list(words[3:3 + rank]),
                    'strides': list(words[7:7 + rank]), 'dtype': CODES[code][0], 'numel': number,
                    'requires_grad': bool(requires), 'is_leaf': bool(leaf), 'incarnation': incarnation,
                    'storage_id': words[11], 'version_id': words[12], 'version': words[13],
                    'storage_offset_bytes': words[14], 'storage_bytes': words[15]}
            elif opcode == 96:
                assert command[2] == 0 and index > 0 and commands[index - 1][:2] == (13, command[1])
            elif opcode == 98:
                m = metadata[command[1]]
                assert command[2] == 0 and command[3] == value == m['numel']
                assert len(payload) == m['numel'] * BY_NAME[m['dtype']][1]
                seen.add(key({**m, 'raw_hex': payload.hex()}))
            elif opcode == 3:
                source = command[2]
                if 0xFE000001 <= source <= 0xFE00FFFF:
                    previous = (source & 0xFFFF) - 1
                    assert 0 <= previous < index
                    source = rows[previous][1]
                unary.append({'kind': command[1], 'input': source, 'output': value, 'frame': ordinal})
                assert not payload and value >> 32
            elif opcode == 41:
                assert value == 1 and not payload
                if command[1] >> 32:
                    released.append(command[1])
            elif opcode == 53:
                assert value == 1 and not payload
                audits += 1
    assert req_at == len(data['requests.frames.bin']) and res_at == len(data['responses.frames.bin'])
    observed = {key(x) for x in actual['observations']}
    assert observed == seen, actual['id']
    assert collections.Counter(released) == collections.Counter(actual['released_handles'])
    assert audits == len(actual['audits']) and all(actual['audits'])
    source_dtype = spec.get('source_dtype', spec['dtype'])
    expected_literals = [(BY_NAME[source_dtype][0], tuple(spec['shape']), int(actual['category'] == 'real_ad'), spec['raw_hex'])]
    if 'complex_product' in spec:
        fmt = '<2f' if spec['dtype'] == 'complex64' else '<2d'
        expected_literals.append((BY_NAME[spec['dtype']][0], (), 0, struct.pack(fmt, *spec['complex_product']).hex()))
    assert collections.Counter(literals) == collections.Counter(expected_literals), actual['id']
    return {'id': actual['id'], 'frames': len(events), 'observations': len(actual['observations']),
            'status_counts': dict(statuses), 'unary': unary, 'complete_streams_consumed': True,
            'native_exit_code': 0, 'clean_eof': True}
