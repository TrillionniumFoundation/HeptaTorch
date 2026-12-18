#!/usr/bin/env python3
"""Join complete saved request, launch, terminal and stream records for failed64de and archive650f."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def require(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def normalize(value):
    for _ in range(8):
        if not isinstance(value, dict):
            break
        if value.get('structuredContent') is not None:
            value = value['structuredContent']
            continue
        content = value.get('content')
        if isinstance(content, list):
            text = next((part.get('text') for part in content if part.get('type') == 'text'), None)
            if text is not None:
                value = json.loads(text)
                continue
        break
    return value


def main():
    inputs = {}

    def get(name):
        raw = (HERE / name).read_bytes()
        inputs[name] = raw
        return normalize(json.loads(raw))

    cases = [('', '1a28ad92643-774e-64de',
              '3633044c828ef9d546e834ac74dec8e03d32a124fc4bae7feb2b669e26a1a742',
              'failed', 1, 4230, 57),
             ('archive-evidence/archive-', '1a28ae08b8a-774e-650f',
              '1bd5ee41cb5341d788412d2c48235fad22774b7700985fe2a5b4815baf16b43e',
              'succeeded', 0, 458, 0)]
    results = []
    for prefix, job_id, digest, state, exit_code, stdout_bytes, stderr_bytes in cases:
        request = get(prefix + 'request.json')
        launch = get(prefix + 'launch-sdk.json')
        authority = get(prefix + 'authority-sdk.json')
        streams = get(prefix + 'complete-streams-sdk.json')
        job = launch['job']
        require(job['id'] == job_id and job['request_digest'] == digest and
                job['launch_state'] == 'launched' and launch['reused'] is False and
                launch['launch']['ok'] is True, 'one actual original launch identity')
        require(all(job[k] == request[k] for k in ('executable', 'args', 'cwd', 'idempotency_key')),
                'entire request command and identity bound to launch')
        require(authority['job_id'] == job_id and authority['state'] == state and
                authority['exit_code'] == exit_code and authority['audit_recorded'] and
                authority['output_complete'] and authority['output_durable'] and
                authority['terminal_publication_confirmed'] and
                not authority['timed_out'] and not authority['cancelled'] and
                authority['automatic_retry'] is False, 'complete authoritative terminal')
        require(streams['job_id'] == job_id and streams['audit_recorded'], 'complete stream job binding')
        rows = {}
        for name, size in [('stdout', stdout_bytes), ('stderr', stderr_bytes)]:
            stream = streams[name]
            raw = bytes.fromhex(stream['bytes_hex'])
            require(len(raw) == size and stream['offset'] == 0 and stream['size'] == size and
                    stream['next_offset'] == size and stream['eof'] and raw.decode() == stream['text'],
                    'whole exact stream and EOF: ' + name)
            require(authority['log_bytes'][name] == {'seen': size, 'stored': size} and
                    authority['log_synced'][name] and not authority['log_truncated'][name] and
                    authority['log_errors'][name] is None, 'entire durable stream authority: ' + name)
            rows[name] = {**pin(raw), 'offset': 0, 'next_offset': size, 'EOF': True,
                          'text_and_bytes_hex_equal': True, 'durable_and_untruncated': True}
        results.append({'job_id': job_id, 'request_digest': digest, 'state': state,
                        'exit_code': exit_code, 'one_actual_launch': True,
                        'entire_request_bound': True, 'complete_authoritative_terminal': True,
                        'streams': rows})
    require(all((HERE / name).read_bytes() == raw for name, raw in inputs.items()),
            'all original complete SDK inputs unchanged')
    result = {'schema': 'heptatorch.core3670.failed-build-and-archive-authority-join.v1',
              'status': 'PASS_COMPLETE_ORIGINAL_AUTHORITIES_AND_STREAMS', 'jobs': results,
              'inputs': {name: pin(raw) for name, raw in inputs.items()},
              'original_production_failure_retained': True, 'all_inputs_unchanged': True,
              'new_process_launched_by_check': False, 'native_or_numerical_qualification_granted': False}
    (HERE / 'authority-join.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
    print(json.dumps({'status': result['status'], 'jobs': 2, 'streams': 4}))


if __name__ == '__main__':
    main()
