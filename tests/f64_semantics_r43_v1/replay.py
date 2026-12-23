"""Replay complete observed native sessions and require byte-identical replies.

This is a reconstructed runner after temporary-workspace loss. It accepts only
fresh successful observation reports; it does not reconstruct historical raw
traces or infer any native responses from numerical expectations.
"""
import argparse
import hashlib
import importlib
import json
from pathlib import Path
import struct
import sys


def require(test, message):
    if not test:
        raise AssertionError(message)


def pin(path):
    raw = path.read_bytes()
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def frames(raw, magic):
    rows = []
    offset = 0
    while offset < len(raw):
        require(offset+16 <= len(raw), 'complete frame envelope')
        actual, length = struct.unpack_from('<8sQ', raw, offset)
        require(actual == magic, 'exact envelope magic')
        require(length <= 1 << 20 and offset+16+length <= len(raw), 'complete bounded frame')
        rows.append(raw[offset+16:offset+16+length])
        offset += 16+length
    require(offset == len(raw), 'complete stream consumed')
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client', type=Path, required=True)
    parser.add_argument('--binary', required=True)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--observations', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    binary = Path(args.binary)
    native_pin = pin(binary)
    require(native_pin['sha256'] == args.sha256, 'selected executable identity')
    report_path = args.observations/'report.json'
    observed = json.loads(report_path.read_text())
    require(observed['status'] == 'PASS' and observed['passed'] == observed['total'],
            'complete passing functional observations required')
    require(observed['native'] == native_pin, 'observation and replay native image match')
    inputs = {str(path): pin(path) for path in sorted((args.client/'heptatorch').glob('*.py'))}
    inputs[__file__] = pin(Path(__file__))
    inputs[str(report_path)] = pin(report_path)
    sys.path.insert(0, str(args.client))
    native = importlib.import_module('heptatorch._native')
    rows = []
    for case in observed['cases']:
        case_id = case['case']['id']
        original = args.observations/'cases'/case_id/'trace'
        request_path = original/'requests.frames.bin'
        response_path = original/'responses.frames.bin'
        transport_path = original/'transport.json'
        for path in (request_path, response_path, transport_path):
            inputs[str(path)] = pin(path)
        recorded_requests = request_path.read_bytes()
        recorded_responses = response_path.read_bytes()
        requests = frames(recorded_requests, b'HTOWNR01')
        responses = frames(recorded_responses, b'HTOWNS01')
        transport = json.loads(transport_path.read_text())
        require(len(requests) == len(responses) == case['frames'] == transport['completed_frames'],
                case_id + ': exact recorded frame count')
        require(transport['clean_eof'] and transport['exit_code'] == 0 and not transport['cleanup_errors'],
                case_id + ': original session terminated cleanly')
        require(transport['attempted_frames'] == len(requests), case_id + ': original frames complete')
        directory = args.output/'cases'/case_id
        directory.mkdir(parents=True)
        session = native.NativeSession(args.binary, expected_sha256=args.sha256, trace_directory=directory/'trace')
        try:
            for ordinal, (request, response) in enumerate(zip(requests, responses), 1):
                require(len(response) >= 32, case_id + ': complete application response')
                magic, version, count, expected_status = struct.unpack_from('<8s3Q', response)
                require(magic == b'HTORSP03' and version == 3, case_id + ': known response profile')
                status = 0
                try:
                    session.exchange(request)
                except native.NativeError as error:
                    status = error.status
                require(status == expected_status, case_id + ': native status at frame ' + str(ordinal))
        finally:
            session.close()
        actual_requests = (directory/'trace/requests.frames.bin').read_bytes()
        actual_responses = (directory/'trace/responses.frames.bin').read_bytes()
        require(actual_requests == recorded_requests, case_id + ': complete request stream identical')
        require(actual_responses == recorded_responses, case_id + ': complete response stream identical')
        ended = json.loads((directory/'trace/transport.json').read_text())
        require(ended['clean_eof'] and ended['exit_code'] == 0 and not ended['cleanup_errors'],
                case_id + ': replay process terminated cleanly')
        require(ended['attempted_frames'] == ended['completed_frames'] == len(requests),
                case_id + ': replay frames complete')
        require(ended['binary_before'] == ended['binary_after'] == native_pin, case_id + ': unchanged image')
        row = {'case': case_id, 'status': 'PASS', 'frames': len(requests),
               'exact_request_bytes': len(recorded_requests), 'exact_response_bytes': len(recorded_responses),
               'requests': pin(request_path), 'responses': pin(response_path)}
        (directory/'result.json').write_text(json.dumps(row, indent=2, sort_keys=True)+'\n')
        rows.append(row)
    require(inputs == {path: pin(Path(path)) for path in inputs}, 'all replay inputs unchanged')
    require(pin(binary) == native_pin, 'native image unchanged')
    result = {'schema': 'heptatorch.f64-lowrank-exact-replay.recovered.v1', 'status': 'PASS',
              'native': native_pin, 'sessions': len(rows), 'frames': sum(row['frames'] for row in rows),
              'cases': rows, 'inputs': inputs,
              'exact_request_bytes': sum(row['exact_request_bytes'] for row in rows),
              'exact_response_bytes': sum(row['exact_response_bytes'] for row in rows),
              'fresh_execution_after_environment_restart': True}
    require(result['sessions'] == observed['total'] and result['frames'] == observed['frames'],
            'complete observation matrix replayed')
    (args.output/'report.json').write_text(json.dumps(result, indent=2, sort_keys=True)+'\n')
    print(json.dumps({key: result[key] for key in ('status', 'sessions', 'frames', 'exact_request_bytes', 'exact_response_bytes')}))


if __name__ == '__main__':
    main()
