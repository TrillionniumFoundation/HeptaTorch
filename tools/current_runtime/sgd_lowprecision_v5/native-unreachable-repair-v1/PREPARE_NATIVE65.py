#!/usr/bin/env python3
"""Freeze the first low-precision native build with unchanged original bounds."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path('/workspace/library-files/heptatorch-execution-cp175')
HERE = Path(__file__).resolve().parent
PACKAGE = ROOT / 'precision/lowprecision-rankn-sgd-v5/actual-package-v3/source/package'


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def write(path, raw):
    with path.open('xb') as stream:
        need(stream.write(raw) == len(raw), 'complete output')
    need(path.read_bytes() == raw, 'whole output reread')


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()


def main():
    parent = ROOT / 'frontend-rankn-sgd-v1/overlap-order-repair-v1/RUN_NATIVE65_OVERLAP_ORDER.py'
    raw = parent.read_bytes()
    need(pin(raw) == {'bytes': 12245, 'sha256': 'd233e6777eb6df2b06c18ca28c4c540e1aa05b1cd12fa1a9ffcb91d4b71b0bc5'}, 'fixed original controller')
    profile = (PACKAGE / 'PROFILE.json').read_bytes()
    need(pin(profile) == {'bytes': 56333, 'sha256': 'c4c13181021c816c785d9fcbe7bd41f03a56cd2bfafb422e4c9026f8ed890b18'}, 'frozen complete015 profile')
    runtime = (PACKAGE / 'source82/tools/current_runtime/source/runtime.hepta').read_bytes()
    need(pin(runtime) == {'bytes': 15789215, 'sha256': '015469e59111b68db0315fe26f6502682addf93eafcec70f1f54f522bdbe1095'}, 'frozen complete015 runtime')
    before = raw.decode()
    after = before
    changes = [
        ('PACKAGE=Path("/workspace/library-files/heptatorch-execution-cp175/frontend-rankn-sgd-v1/overlap-order-repair-v1/source-v3/package")', 'PACKAGE=Path(' + json.dumps(str(PACKAGE)) + ')', 1),
        ('native9177c5fb-overlap-order-local-v1', 'native015469e5-lowprecision-local-v1', 1),
        ('EXPECTED_PROFILE={"bytes":75240,"sha256":"45dba95ba3b5f8d3d2ccf959553d95374f91647f0f7f1787530915672dff078e"}', 'EXPECTED_PROFILE=' + json.dumps(pin(profile), separators=(',', ':')), 1),
        ('SOURCE={"bytes":15856647,"sha256":"9177c5fbfb5dae63905741c89c014d5a3f6079fc7510cf2b5545ebea430615fb"}', 'SOURCE=' + json.dumps(pin(runtime), separators=(',', ':')), 1),
        ('{"blocks":44616,"functions":4526,"instructions":209865,"units_planned":64}', '{"blocks":44723,"functions":4539,"instructions":210816,"units_planned":64}', 2),
        ('exact9177c5fb overlap-order runtime', 'exact015469e5 lowprecision runtime', 1),
        ('build["complete_core_bodies_matched"]==4526', 'build["complete_core_bodies_matched"]==4539', 1),
        ('heptatorch.current9177c5fb-sgd-overlap-order.new-local-original65-diagnostic.v1', 'heptatorch.current015469e5-lowprecision.new-local-original65-diagnostic.v1', 1),
    ]
    for old, new, count in changes:
        need(after.count(old) == count and new not in after, 'exact candidate binding ' + old)
        after = after.replace(old, new)
    restored = after
    for old, new, count in reversed(changes):
        need(restored.count(new) == count, 'exact binding inverse')
        restored = restored.replace(new, old)
    need(restored == before, 'full original controller inverse')
    ast.parse(after)
    write(HERE / 'RUN_NATIVE65.py', after.encode())
    relation = {'schema': 'heptatorch.lowprecision015.native65.exact-bindings.v1', 'before': pin(raw), 'after': pin(after.encode()), 'before_utf8': before, 'after_utf8': after, 'edits': [{'before': a, 'after': b, 'count': n} for a, b, n in changes], 'complete_forward_inverse': True, 'complete_reverse_inverse': True, 'all_original14_limits_unchanged': True, 'original600_total_120_per_tool_4GiB_per_process_unchanged': True, 'objects_reused': False, 'previous_execution_repeated': False, 'new_native_started_by_preparation': False, 'known_public53_admission_failure_not_reclassified': True}
    write(HERE / 'CONTROLLER_SOURCE_RELATION.json', encode(relation))
    write(HERE / 'FROZEN_INPUT_PROFILE.json', profile)
    need(parent.read_bytes() == raw and (PACKAGE / 'PROFILE.json').read_bytes() == profile and (PACKAGE / 'source82/tools/current_runtime/source/runtime.hepta').read_bytes() == runtime, 'complete original inputs unchanged')
    print(json.dumps({'status': 'PASS_BINDINGS_ONLY', 'controller': pin(after.encode()), 'profile': pin(profile), 'runtime': pin(runtime)}, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
