#!/usr/bin/env python3
"""Keep the original 48-case verifier and resource limits for the new client."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path('/workspace/library-files/heptatorch-execution-cp175')
OUT = Path(__file__).resolve().parent


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def write(path, raw):
    with path.open('xb') as stream:
        need(stream.write(raw) == len(raw), 'complete control output')
    need(path.read_bytes() == raw, 'whole control readback')


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()


def main():
    parent = ROOT / 'frontend-rankn-sgd-v1/overlap-order-repair-v1/CHECK_NATIVE_API48.v2.py'
    raw = parent.read_bytes()
    need(pin(raw) == {'bytes': 9785, 'sha256': '9674e2214a2fa74ad65d86c0cf10d175019a5fbca2ddded21c5a655ba6baf608'}, 'fixed full original verifier')
    before = raw.decode()
    after = before
    edits = [
        ('5740d04417a92693426e1010660ebf3d6eac881c0be4c16309711a56f191369d', '7db415a81adcaf5d820bbfefc98a762eedddd3983ac80194672cbfad9c6b364a'),
        ('0dca595e1fb925080ebbb40b4fb1bc2b97ec8def4c24bcc5a09f9fbd55138812', 'e46ee37ce07643ee25c7b2663d4a16a3a84821780847bd957407aa8b0418bd43'),
        ('a.image.stat().st_size==16773120', 'a.image.stat().st_size==16769024'),
        ('whole actual9177 native image', 'whole actual3d4d native image'),
    ]
    for old, new in edits:
        need(after.count(old) == 1 and new not in after, 'exact input binding')
        after = after.replace(old, new)
    restored = after
    for old, new in reversed(edits):
        need(restored.count(new) == 1, 'exact inverse binding')
        restored = restored.replace(new, old)
    need(restored == before, 'full unchanged numerical verifier')
    ast.parse(after)
    worker = OUT / 'CHECK_NATIVE_API48.py'
    write(worker, after.encode())
    write(OUT / 'NATIVE48_WORKER_SOURCE_RELATION.json', encode({'schema': 'heptatorch.client-v5.original-native48-bindings.v1', 'before': pin(raw), 'after': pin(after.encode()), 'before_utf8': before, 'after_utf8': after, 'edits': [{'before': a, 'after': b, 'count': 1} for a, b in edits], 'whole_inverse': True, 'original48_cases_oracle_assertions_limits_unchanged': True, 'lowprecision_execution_claimed': False}))
    supervisor = ROOT / 'frontend-rankn-sgd-v1/RUN_NATIVE_API_ONCE.py'
    body = supervisor.read_bytes()
    write(OUT / 'RUN_NATIVE_API_ONCE.py', body)
    request = {'schema': 'heptatorch.lowprecision-client.original-v4-native48.request.v1', 'worker': {'path': str(worker), **pin(after.encode())}, 'arguments': ['--client', str(OUT / 'client'), '--image', str(ROOT / 'source/native3d4d6ce9-parameters-sgd-local-v1/cold/heptatorch'), '--cases', str(ROOT / 'frontend-rankn-sgd-v1/CASES.json'), '--output', str(OUT / 'actual-native48-v1/result')], 'limits': {'CPU_seconds': 90, 'alarm_seconds': 120, 'outer_seconds': 150, 'AS_bytes': 2147483648, 'nice': 19, 'aggregate_cgroup_enforced': False}, 'native_executed': True, 'Torch_executed': False, 'lowprecision_native_executed': False}
    encoded = encode(request)
    write(OUT / 'NATIVE48_REQUEST.json', encoded)
    need(parent.read_bytes() == raw and supervisor.read_bytes() == body, 'original controls preserved')
    print(json.dumps({'status': 'PASS_BINDINGS_ONLY', 'request': {'path': str(OUT / 'NATIVE48_REQUEST.json'), **pin(encoded)}, 'supervisor': pin(body)}, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
