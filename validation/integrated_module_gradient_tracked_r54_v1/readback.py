#!/usr/bin/env python3
"""Read exact previously published captures; this tool starts no native process."""
from pathlib import Path
import argparse
import hashlib
import json
import struct
import tarfile

ARCHIVE_SHA = '2bc69ab273776f21e28d29065413a47240ba50bdb614cb682e4905eba2633963'
NATIVE = {'bytes': 16764928, 'sha256': 'b7c2cf460eacb4fdfdcc75809bb54c5baf2a268bb0eba57a14f989700c9818b6'}
CASES = ('147-tracked_leaf-float32-r5', '148-tracked_leaf-float32-r5',
         '153-tracked_leaf-float64-r5', '154-tracked_leaf-float64-r5')


def pin(data):
    return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}


def word(data, offset):
    return struct.unpack_from('<Q', data, offset)[0]


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--archive', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    source = args.archive.read_bytes()
    assert pin(source) == {'bytes': 661976, 'sha256': ARCHIVE_SHA}
    records = []
    with tarfile.open(args.archive, 'r:xz') as archive:
        members = {m.name: m for m in archive if m.isfile()}
        assert len(members) == 7907
        for run in ('baseline-v2', 'client-qualification-v1'):
            for role in ('client14', 'canonical-client14'):
                for name in CASES:
                    stem = run + '/' + role + '/' + name
                    paths = [stem + '.json'] + [stem + '/' + n for n in (
                        'frames.jsonl', 'requests.frames.bin', 'responses.frames.bin',
                        'transport.json', 'stderr.bin', 'stdout-after-responses.bin')]
                    files = {n: archive.extractfile(members[n]).read() for n in paths}
                    case = json.loads(files[stem + '.json'])
                    transport = json.loads(files[stem + '/transport.json'])
                    frames = [json.loads(row) for row in files[stem + '/frames.jsonl'].splitlines()]
                    assert case['status'] == 'FAIL'
                    assert 'parameter.grad = gradient' in case['error'] and 'status 7' in case['error']
                    assert transport['exit_code'] == 0 and transport['clean_eof']
                    assert transport['process_stopped'] and transport['error'] is None
                    assert transport['binary_before'] == transport['binary_after'] == NATIVE
                    expected_frames = {'client14': 42, 'canonical-client14': 36}[role]
                    assert len(frames) == transport['attempted_frames'] == transport['completed_frames'] == expected_frames
                    assert files[stem + '/stderr.bin'] == files[stem + '/stdout-after-responses.bin'] == b''
                    requests = files[stem + '/requests.frames.bin']
                    responses = files[stem + '/responses.frames.bin']
                    assert pin(requests) == transport['requests.frames.bin']
                    assert pin(responses) == transport['responses.frames.bin']
                    assert pin(files[stem + '/frames.jsonl']) == transport['frames.jsonl']
                    assert pin(files[stem + '/transport.json']) == case['transport_pin']
                    request_offset = response_offset = 0
                    errors, all_opcodes = [], []
                    for ordinal, frame in enumerate(frames, 1):
                        assert frame['frame'] == ordinal
                        request = requests[request_offset:request_offset + frame['request']['bytes']]
                        response = responses[response_offset:response_offset + frame['response']['bytes']]
                        request_offset += len(request)
                        response_offset += len(response)
                        assert pin(request) == frame['request'] and pin(response) == frame['response']
                        assert request[:8] == b'HTOWNR01' and response[:8] == b'HTOWNS01'
                        assert word(request, 8) == len(request) - 16
                        assert word(response, 8) == len(response) - 16
                        assert request[16:24] in (b'HTORCH03', b'HTINSP01')
                        assert response[16:24] == b'HTORSP03' and word(response, 24) == 3
                        assert word(request, 32) == len(request) - 16
                        assert word(request, 40) == (1 if request[16:24] == b'HTINSP01' else 0)
                        count = word(request, 24)
                        assert count >= 1 and len(request) >= 48 + 64 * count
                        opcodes = [word(request, 48 + 64 * index) for index in range(count)]
                        all_opcodes.extend(opcodes)
                        status = word(response, 40)
                        assert status == frame['status']
                        response_count = word(response, 32)
                        assert len(response) >= 48 + 32 * response_count
                        if status:
                            assert response_count == 0
                            errors.append({'frame': ordinal, 'opcodes': opcodes, 'status': status,
                                           'request': pin(request), 'response': pin(response),
                                           'command_words': list(struct.unpack_from('<8Q', request, 48))})
                    assert request_offset == len(requests) and response_offset == len(responses)
                    assert len(errors) == 1 and errors[0]['frame'] == expected_frames - 5
                    assert errors[0]['opcodes'] == [92] and errors[0]['status'] == 7
                    assert 8 not in all_opcodes
                    records.append({'run': run, 'role': role, 'name': name, 'case': case['case'],
                                    'frame_count': expected_frames, 'error': errors[0], 'no_opcode8': True,
                                    'clean_terminal': True, 'files': {n: pin(v) for n, v in files.items()}})
    report = {'schema': 'heptatorch.module-tracked-gradient.frozen-readback.r54.v1',
              'status': 'PASS_ORIGINAL_FAILURE_READBACK', 'native_execution_performed': False,
              'archive': pin(source), 'reader': pin(Path(__file__).read_bytes()),
              'captures': len(records), 'frames': sum(r['frame_count'] for r in records),
              'all_existing_cases_still_fail': True, 'records': records}
    raw = (json.dumps(report, sort_keys=True, indent=2) + '\n').encode()
    with args.output.open('xb') as handle:
        handle.write(raw)
    assert args.output.read_bytes() == raw
    print(json.dumps({'status': report['status'], 'captures': report['captures'],
                      'frames': report['frames'], 'output': pin(raw)}, sort_keys=True))


if __name__ == '__main__':
    main()
