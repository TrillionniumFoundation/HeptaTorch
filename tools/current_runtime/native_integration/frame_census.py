#!/usr/bin/env python3
"""Read actual wire frames and preserve the original sign/frac denominator."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
BASELINE_SHA = '3429dfd62a41aa7039b74e66f74753863b36d9ae4bfe01bd22c3565b1cd90e83'
OWNER_SHA = 'dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b'
WIRE_SHA = '7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9'
PARENT_IMAGE = 'efa3e7164d6ad6a78f99d8632548585c43fe127713a3d4b967b2f5b340b894d4'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def read(path, expected=None):
    need(path.is_file() and not path.is_symlink(), 'regular census input required')
    raw = path.read_bytes()
    need(expected is None or sha(raw) == expected, 'census input differs: ' + str(path))
    return raw


def split_frames(raw, magic):
    result, offset = [], 0
    while offset < len(raw):
        need(raw[offset:offset+8] == magic and offset+16 <= len(raw), 'invalid actual transport frame')
        size = struct.unpack_from('<Q', raw, offset+8)[0]
        need(32 <= size <= 1 << 20 and offset+16+size <= len(raw), 'incomplete actual frame extent')
        result.append(raw[offset+16:offset+16+size])
        offset += 16+size
    need(offset == len(raw), 'transport contains trailing bytes')
    return result


def commands(raw):
    need(raw[:8] == b'HTORCH03', 'actual native request protocol differs')
    count = struct.unpack_from('<Q', raw, 8)[0]
    need(32+64*count <= len(raw), 'actual native command census is incomplete')
    return [struct.unpack_from('<8Q', raw, 32+64*i) for i in range(count)]


def response(raw):
    need(raw[:8] == b'HTORSP03', 'actual native response protocol differs')
    version, count, status = struct.unpack_from('<3Q', raw, 8)
    need(version == 3, 'actual native response version differs')
    if status:
        need(count == 0 and len(raw) == 32, 'refusal response contains records')
        return status, []
    at, records = 32, []
    for _ in range(count):
        need(at+32 <= len(raw), 'incomplete actual response record')
        op, error, value, size = struct.unpack_from('<4Q', raw, at)
        at += 32
        need(error == 0 and at+size <= len(raw), 'invalid actual response record')
        records.append((op, value, raw[at:at+size]))
        at += size
    need(at == len(raw), 'response contains trailing bytes')
    return 0, records


def method(raw, class_name, method_name):
    tree = ast.parse(raw)
    cls = next(row for row in tree.body if isinstance(row, ast.ClassDef) and row.name == class_name)
    return next(row for row in cls.body if isinstance(row, ast.FunctionDef) and row.name == method_name)


def self_calls(function):
    return [row.func.attr for row in ast.walk(function) if isinstance(row, ast.Call) and
            isinstance(row.func, ast.Attribute) and isinstance(row.func.value, ast.Name) and
            row.func.value.id == 'self']


def verify(directory, report=None):
    need(not sys.flags.optimize, 'transport census requires enabled predicates')
    directory = Path(directory).resolve()
    baseline_path = HERE / 'evidence/qualify/qualification.json'
    before = json.loads(read(baseline_path, BASELINE_SHA))
    report = json.loads(read(directory/'qualification.json')) if report is None else report
    owner = read(REPOSITORY/'tests/integer_tensor_review/wire/owner_client.py', OWNER_SHA)
    wire = read(REPOSITORY/'tests/integer_tensor_review/wire/protocol.py', WIRE_SHA)
    owner_calls = self_calls(method(owner, 'OwnerSession', 'owner'))
    need(not {'exchange', 'send', 'receive'} & set(owner_calls), 'owner reads must remain physical observations')
    error_calls = self_calls(method(wire, 'Session', 'error'))
    run_calls = self_calls(method(wire, 'Session', 'run'))
    need(error_calls.count('owner') == 2 and error_calls.count('exchange') == 1 and
         run_calls.count('exchange') == 1, 'original error/release transport semantics differ')
    original_frames = error_calls.count('exchange') + run_calls.count('exchange')
    need(original_frames == 2, 'original reciprocal refusal/release must contain exactly two wire frames')
    prior = {row['name']: row for row in before['transports']}
    current = {row['name']: row for row in report['transports']}
    need(len(prior) == len(current) == 14 and prior.keys() == current.keys(), 'complete original session set is required')
    streams, census = {}, []
    for name in sorted(current):
        path = directory/name
        receipt = json.loads(read(path/'transport.json', current[name]['receipt_sha256']))
        image = PARENT_IMAGE if name == 'parent-controls' else report['native_sha256']
        need(receipt['executable_sha256'] == current[name]['executable_sha256'] == image and
             receipt['exit_code'] == 0 and receipt['responses_before_stdin_eof'] is True,
             'actual original native process identity or completion differs')
        requests_raw, responses_raw = read(path/'requests.frames.bin'), read(path/'responses.frames.bin')
        requests = split_frames(requests_raw, b'HTOWNR01')
        responses = split_frames(responses_raw, b'HTOWNS01')
        need(len(requests) == len(responses) == len(receipt['rows']) == receipt['frames'] == current[name]['frames'],
             'original physical transport census differs')
        for number, (request, reply, row) in enumerate(zip(requests, responses, receipt['rows']), 1):
            need(row['frame'] == number and row['pid'] == receipt['pid'] and row['stdin_open'] is True and
                 row['response_bytes'] == len(reply), 'actual frame receipt differs')
            requested = commands(request)
            status, values = response(reply)
            need(status != 0 or [entry[0] for entry in values] == [entry[0] for entry in requested],
                 'actual command/response sequence differs')
        delta = current[name]['frames'] - prior[name]['frames']
        need(delta == {'parent-controls': 2, 'mutation-and-controls': 20}.get(name, 0),
             'unexpected change outside the two exact reciprocal successor controls: ' + name)
        census.append({'name': name, 'original_frames': prior[name]['frames'], 'observed_frames': len(requests),
                       'added_frames': delta, 'requests_sha256': sha(requests_raw), 'responses_sha256': sha(responses_raw)})
        if name in ('parent-controls', 'mutation-and-controls'):
            streams[name] = (requests, responses)
    original_resources = {row['operation']: row for row in before['actual_resource_controls']}
    resources = {row['operation']: row for row in report['actual_resource_controls']}
    need(len(resources) == 9 and resources.keys() == original_resources.keys() and
         all(resources[name]['attempt'] == original_resources[name]['attempt'] and
             resources[name]['full_owner_rollback'] is True and resources[name]['same_request_recovered'] is True
             for name in resources), 'every actual original resource refusal and recovery remains required')
    recorded = report['reciprocal_refusal_successors']
    need(len(recorded) == 2 and {row['operation'] for row in recorded} == {'sign', 'frac'},
         'both original reciprocal successor observations are required')
    successors = []
    positions = {}
    for name, (requests, responses) in streams.items():
        positions[name] = [i for i, raw in enumerate(requests) if len(commands(raw)) == 1 and commands(raw)[0][:2] == (3, 17)]
        need(len(positions[name]) == 2, 'the exact two original reciprocal requests are required')
    reqs, replies = streams['mutation-and-controls']
    parent_requests, parent_replies = streams['parent-controls']
    for order, (at, parent_at, row) in enumerate(zip(positions['mutation-and-controls'], positions['parent-controls'], recorded)):
        opcodes = [[word[0] for word in commands(reqs[index])] for index in range(at-1, at+11)]
        need(opcodes == [[13], [3], [13], [39], [97], [29], [59], [11], [13], [41, 41], [39], [41]],
             'complete actual successor operation sequence differs')
        x = commands(reqs[at])[0][2]
        y = response(replies[at])[1][0][1]
        seed = response(replies[at+3])[1][0][1]
        need(commands(reqs[at-1])[0][1] == x and commands(reqs[at+1])[0][1] == y and
             commands(reqs[at+4])[0][1:3] == (y, seed) and commands(reqs[at+5])[0][1] == x and
             commands(reqs[at+6])[0][1] == x and commands(reqs[at+7])[0][1] == x and
             [word[1] for word in commands(reqs[at+8])] == [seed, x] and commands(reqs[at+10])[0][1] == y,
             'actual successor token graph or release sequence differs')
        need(response(parent_replies[parent_at]) == (5, []), 'actual fixed858 reciprocal refusal must remain status5')
        need(all(response(replies[index])[0] == 0 for index in range(at-1, at+11)), 'successor contains a native error')
        forward = response(replies[at+2])[1][0][2]
        retained = response(replies[at+9])[1][0][2]
        gradient = response(replies[at+6])[1][0][2]
        need(forward == retained and sha(forward) == row['output_sha256'] and sha(gradient) == row['gradient_sha256'],
             'actual successful output, retained output or gradient differs from the observed oracle digest')
        observed = len(opcodes)+1
        need(observed == row['observed_control_frames'] == 13, 'measured complete successor census differs')
        successors.append({'operation': row['operation'], 'candidate_frame_interval': [at, at+11],
            'parent_refusal_frame': parent_at+1, 'observed_control_frames': observed,
            'original_control_frames': original_frames, 'added_frames': observed-original_frames,
            'original_recorded_control_frames': row['original_control_frames'],
            'original_recorded_added_frames': row['added_frames'], 'original_report_modified': False})
    added = sum(row['added_frames'] for row in successors)
    need(added == sum(row['added_frames'] for row in census) == report['frames']-before['frames'] == 22,
         'complete actual wire difference must equal only the explicit reciprocal successors')
    return {'schema': 'heptatorch.native-integration-wire-census.v1', 'status': 'PASS_PHYSICAL_TRANSPORT_CENSUS',
        'original_qualification_sha256': BASELINE_SHA, 'current_qualification_sha256': sha(read(directory/'qualification.json')),
        'original_qualify_frames': before['frames'], 'observed_qualify_frames': report['frames'],
        'successor_added_frames': added, 'owner_observations_are_wire_frames': False,
        'wire_source_sha256': WIRE_SHA, 'owner_transport_sha256': OWNER_SHA,
        'raw_sessions_verified': len(census), 'sessions': census, 'successors': successors,
        'all_nine_resource_attempt_counts_unchanged': True, 'original_reports_modified': False,
        'native_executed_by_census': False, 'torch_executed_by_census': False,
        'whole_native_run_qualified_here': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.directory)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True)+'\n')
    print(json.dumps({key: result[key] for key in ('status', 'raw_sessions_verified', 'successor_added_frames')}))


if __name__ == '__main__':
    main()
