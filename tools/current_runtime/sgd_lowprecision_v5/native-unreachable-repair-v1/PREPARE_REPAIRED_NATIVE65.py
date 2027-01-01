#!/usr/bin/env python3
"""Bind the original bounded native controller to the exact unreachable-block repair."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACKAGE = HERE / 'source-repair-v3/package'

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def write(path, raw):
    with path.open('xb') as stream:
        need(stream.write(raw) == len(raw), 'complete create-only output')
    need(path.read_bytes() == raw, 'whole output readback')

def main():
    parent = HERE / 'RUN_NATIVE65.py'
    raw = parent.read_bytes()
    need(pin(raw) == {'bytes': 12243, 'sha256': '9c9d1c2b2560e7af4258a5980e5b71f2ae204c2634e37e2d5a7dc6948b0cff16'}, 'fixed original015 controller')
    profile = (PACKAGE / 'PROFILE.json').read_bytes()
    need(pin(profile) == {'bytes': 58666, 'sha256': '9603706bdc390c65eedd86234824a8e3c5d4784a23ec6c0f3e81d78336336ba5'}, 'fixed repaired full profile')
    runtime = (PACKAGE / 'source82/tools/current_runtime/source/runtime.hepta').read_bytes()
    need(pin(runtime) == {'bytes': 15789081, 'sha256': 'd96409664eb10aab8fdc47b71dbd7b46865b8cebd7594d4fdfe8943af280ade4'}, 'fixed reachable-equivalent runtime')
    source_report = json.loads((HERE / 'source-repair-v3/REPORT.json').read_bytes())
    need(source_report['status'] == 'PASS_COMPLETE113_ORIGINAL64_UNREACHABLE_BLOCK_REPAIR', 'complete source gate passed')
    need(source_report['whole_inputs_unchanged'] is True, 'original source inputs preserved')
    before = raw.decode()
    after = before
    edits = [
        ('PACKAGE=Path("/workspace/library-files/heptatorch-execution-cp175/precision/lowprecision-rankn-sgd-v5/actual-package-v3/source/package")', 'PACKAGE=Path(' + json.dumps(str(PACKAGE)) + ')', 1),
        ('native015469e5-lowprecision-local-v1', 'natived9640966-lowprecision-reachable-local-v1', 1),
        ('EXPECTED_PROFILE={"bytes":56333,"sha256":"c4c13181021c816c785d9fcbe7bd41f03a56cd2bfafb422e4c9026f8ed890b18"}', 'EXPECTED_PROFILE=' + json.dumps(pin(profile), separators=(',', ':')), 1),
        ('SOURCE={"bytes":15789215,"sha256":"015469e59111b68db0315fe26f6502682addf93eafcec70f1f54f522bdbe1095"}', 'SOURCE=' + json.dumps(pin(runtime), separators=(',', ':')), 1),
        ('{"blocks":44723,"functions":4539,"instructions":210816,"units_planned":64}', '{"blocks":44722,"functions":4539,"instructions":210815,"units_planned":64}', 2),
        ('exact015469e5 lowprecision runtime', 'exactd9640966 reachable lowprecision runtime', 1),
        ('heptatorch.current015469e5-lowprecision.new-local-original65-diagnostic.v1', 'heptatorch.currentd9640966-lowprecision-reachable.new-local-original65-diagnostic.v1', 1),
    ]
    for old, new, count in edits:
        need(after.count(old) == count and new not in after, 'exact candidate binding ' + old)
        after = after.replace(old, new)
    restored = after
    for old, new, count in reversed(edits):
        need(restored.count(new) == count, 'exact inverse binding')
        restored = restored.replace(new, old)
    need(restored == before, 'whole controller inverse')
    ast.parse(after)
    write(HERE / 'RUN_REPAIRED_NATIVE65.py', after.encode())
    write(HERE / 'REPAIRED_NATIVE65_SOURCE_RELATION.json', enc({
        'schema': 'heptatorch.lowprecision-d964.native65.exact-bindings.v1',
        'before': pin(raw), 'after': pin(after.encode()),
        'before_utf8': before, 'after_utf8': after,
        'edits': [{'before': a, 'after': b, 'count': n} for a, b, n in edits],
        'complete_forward_inverse': True, 'complete_reverse_inverse': True,
        'all_original14_limits_unchanged': True,
        'original600_total_120_per_tool_4GiB_per_process_unchanged': True,
        'objects_reused': False, 'original015_execution_repeated': False,
        'original015_refusal_retained': True,
        'known_public53_admission_failure_not_reclassified': True,
        'new_native_started_by_preparation': False,
    }))
    write(HERE / 'REPAIRED_NATIVE65_FROZEN_PROFILE.json', profile)
    need(parent.read_bytes() == raw and (PACKAGE / 'PROFILE.json').read_bytes() == profile and (PACKAGE / 'source82/tools/current_runtime/source/runtime.hepta').read_bytes() == runtime, 'whole original inputs unchanged')
    print(json.dumps({'status': 'PASS_BINDINGS_ONLY', 'controller': pin(after.encode()), 'profile': pin(profile), 'runtime': pin(runtime)}, sort_keys=True), flush=True)

if __name__ == '__main__':
    main()
