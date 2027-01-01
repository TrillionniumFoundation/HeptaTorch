#!/usr/bin/env python3
"""Freeze new-image machine and application bindings after the actual 65-tool build."""
import ast
import hashlib
import json
from pathlib import Path
import stat

ROOT = Path('/workspace/library-files/heptatorch-execution-cp175')
HERE = Path(__file__).resolve().parent
NATIVE = ROOT / 'source/native502e99cd-finite-regions-audit-local-v1'
PACKAGE = ROOT / 'source/finite-regions-owner-audit-v1/actual-v1/package'
WATCH = {}

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def enc(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()

def physical(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and not path.is_symlink(), 'regular input')
    return tuple(getattr(s, k) for k in ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns'))

def read(path, expected):
    before = physical(path)
    raw = path.read_bytes()
    need(before == physical(path) and (len(raw), hashlib.sha256(raw).hexdigest()) == expected, 'whole frozen input ' + str(path))
    WATCH[str(path)] = (before, pin(raw))
    return raw

def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        need(stream.write(raw) == len(raw), 'full create-only output')
        stream.flush()
    need(path.read_bytes() == raw, 'whole output readback')
    return dict(path=str(path), **pin(raw))

def derive(original, replacements):
    before = original.decode()
    after = before
    edits = []
    for old, new, count in replacements:
        need(after.count(old) == count and new not in after, 'exact replacement ' + old)
        after = after.replace(old, new)
        edits.append(dict(before=old, after=new, count=count))
    restored = after
    for edit in reversed(edits):
        need(restored.count(edit['after']) == edit['count'], 'inverse occurrence count')
        restored = restored.replace(edit['after'], edit['before'])
    need(restored == before, 'complete exact inverse')
    ast.parse(after)
    return after.encode(), dict(before=pin(original), after=pin(after.encode()), before_utf8=before, after_utf8=after, edits=edits, whole_forward_inverse=True, whole_reverse_inverse=True)

def main():
    report_raw = read(NATIVE / 'REPORT.json', (219247, 'c8971a517923d83dc661010b472520ecdb9e80b84025727ae5bdcaba0196a358'))
    build_raw = read(NATIVE / 'cold/build.json', (108394, 'f2d94f1e187304e8eed754cbce0207228b7979d7dd2b86d60cf852abe91ab69f'))
    image_raw = read(NATIVE / 'cold/heptatorch', (16777216, 'b9842e903c33b11ee2b4fc15c51e087de2d17a0bd9727449939083d383ff27e1'))
    profile_raw = read(PACKAGE / 'PROFILE.json', (89872, '0601daf27e3c3fc8b126e4f7e11c022d2605eff3a2d711605b8965d55e2f7d03'))
    report, build, profile = map(json.loads, (report_raw, build_raw, profile_raw))
    need(report['status'] == 'PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY' and report['exit_code'] == 0 and report['stdout_EOF'] and report['stderr_EOF'] and report['whole_inputs_after_equal'] and not report['cleanup_actions'], 'actual successful distinct native build')
    counts = dict(functions=4540, blocks=44565, instructions=210290, units_planned=64)
    need(profile['source_counts'] == counts and all(build[k] == v for k, v in counts.items()), 'whole fixed population')
    need(build['source_sha256'] == '502e99cd1a3ae0675d701e2a5adf21e74aba6fd5ce69b6e5201c1307ed91da5b' and len(build['units']) == 64 and len(build['processes']) == 65, 'all actual candidate units and processes')
    binding = dict(schema='heptatorch.actual-native-success-binding.v1', runtime_sha256=build['source_sha256'], image=dict(path=str(NATIVE / 'cold/heptatorch'), **pin(image_raw)), native_report=dict(path=str(NATIVE / 'REPORT.json'), **pin(report_raw)), native_build=dict(path=str(NATIVE / 'cold/build.json'), **pin(build_raw)), profile=dict(path=str(PACKAGE / 'PROFILE.json'), **pin(profile_raw)), allocated_image_headroom_bytes=0, actual_native_build_pass=True, new_application_or_machine_execution=False)
    binding_row = put(HERE / 'NATIVE_SUCCESS_BINDING.json', enc(binding))
    old_deriver = read(ROOT / 'machine3d4d-v1/DERIVE_MACHINE_BINDINGS.py', (9518, '24470e5b94a531912306fb954620b537bddf561375d4487265d7834c0f2bf62a'))
    text = old_deriver.decode()
    replacements = [
        ('3d4d native result', '502e native result', 1),
        ('new 3d4d reader identity', 'new 502e reader identity', 1),
        ('source/fixed-parameters-on9177-v1/actual-v1/package', 'source/finite-regions-owner-audit-v1/actual-v1/package', 1),
        ('source/native3d4d6ce9-parameters-sgd-local-v1', 'source/native502e99cd-finite-regions-audit-local-v1', 1),
        ("(80528, 'c2606c4f67759ec04170cb6372c5d909596faafa85475d022ad310a5423eead8')", "(89872, '0601daf27e3c3fc8b126e4f7e11c022d2605eff3a2d711605b8965d55e2f7d03')", 1),
        ("(217737, '31f9ca88b8b040a9aceb65da5dbd64d0030ee2ae7c22ecabf84a727edd266c32')", "(219247, 'c8971a517923d83dc661010b472520ecdb9e80b84025727ae5bdcaba0196a358')", 1),
        ("(108171, 'a2f7ca3cd2a0b7034f8509c5ba4beb184abd0bcddfb6cccd14c1e517fecf504e')", "(108394, 'f2d94f1e187304e8eed754cbce0207228b7979d7dd2b86d60cf852abe91ab69f')", 1),
        ("(16769024, '7db415a81adcaf5d820bbfefc98a762eedddd3983ac80194672cbfad9c6b364a')", "(16777216, 'b9842e903c33b11ee2b4fc15c51e087de2d17a0bd9727449939083d383ff27e1')", 1),
        ('4526', '4540', text.count('4526')),
        ('44616', '44565', text.count('44616')),
        ('209865', '210290', text.count('209865')),
        ('heptatorch.current3d4d6ce9-parameters-sgd.new-local-original65-diagnostic.v1', 'heptatorch.current502e99cd-finite-regions-audit.new-local-original65-diagnostic.v1', 1),
    ]
    provisional = text
    for old, new, count in replacements:
        need(provisional.count(old) == count, 'deriver frozen occurrence count')
        provisional = provisional.replace(old, new)
    replacements.append(('3d4d6ce9', 'new502image', provisional.count('3d4d6ce9')))
    new_deriver, deriver_relation = derive(old_deriver, replacements)
    machine_dir = ROOT / 'machine502e99cd-v1'
    rows = [binding_row, put(machine_dir / 'DERIVE_MACHINE_BINDINGS.py', new_deriver), put(machine_dir / 'DERIVER_FULL_SOURCE_INVERSE.json', enc(deriver_relation))]
    old_worker = read(ROOT / 'frontend-lowprecision-sgd-v5/CHECK_NATIVE_API48.py', (9785, '4f30099d4d3256fdd79e127c3477548b7d3d6ca8b7501fa5e2cfb762fd4908f0'))
    new_worker, worker_relation = derive(old_worker, [
        ('7db415a81adcaf5d820bbfefc98a762eedddd3983ac80194672cbfad9c6b364a', 'b9842e903c33b11ee2b4fc15c51e087de2d17a0bd9727449939083d383ff27e1', 1),
        ('a.image.stat().st_size==16769024', 'a.image.stat().st_size==16777216', 1),
        ('whole actual3d4d native image', 'whole actual502e native image', 1),
    ])
    worker_row = put(HERE / 'native48/CHECK_NATIVE_API48.py', new_worker)
    rows += [worker_row, put(HERE / 'native48/WORKER_FULL_SOURCE_INVERSE.json', enc(worker_relation))]
    runner_raw = read(ROOT / 'frontend-lowprecision-sgd-v5/RUN_NATIVE_API_ONCE.py', (3705, '8b2a92d11de429df63faf359256c0017f068dbda54d533a81af21d734bcc7f3f'))
    rows.append(put(HERE / 'RUN_NATIVE_API_ONCE.py', runner_raw))
    limits = dict(CPU_seconds=90, alarm_seconds=120, outer_seconds=150, AS_bytes=2147483648, nice=19, aggregate_cgroup_enforced=False)
    request48 = dict(schema='heptatorch.current502e99cd.old-dtype48.request.v1', worker=worker_row, arguments=['--client', str(ROOT / 'frontend-lowprecision-sgd-v5/client'), '--image', str(NATIVE / 'cold/heptatorch'), '--cases', str(ROOT / 'frontend-rankn-sgd-v1/CASES.json'), '--output', str(HERE / 'actual-native48-v1/result')], limits=limits, native_executed=True, Torch_executed=False, lowprecision_native_executed=False)
    rows.append(put(HERE / 'REQUEST_NATIVE48.json', enc(request48)))
    overlap_worker_path = ROOT / 'native-lowprecision-overlap12-v1/CHECK_NATIVE_OVERLAP12.py'
    overlap_raw = read(overlap_worker_path, (14317, '330467e5c2d953c85f7960a1fdb4783e8c381933071c8a90bbe343d7ddc90c9f'))
    overlap_request = dict(schema='heptatorch.current502e99cd.lowprecision-overlap12.request.v1', worker=dict(path=str(overlap_worker_path), **pin(overlap_raw)), arguments=['--client', str(ROOT / 'frontend-lowprecision-sgd-v5/client'), '--image_binding', binding_row['path'], '--image_binding_sha256', binding_row['sha256'], '--helpers', str(ROOT / 'frontend-lowprecision-public20-v1/CHECK_PUBLIC_FIXTURES.py'), '--cases', str(ROOT / 'precision/lowprecision-rankn-sgd-v5/overlap-plan-v1/PREDECLARED_CASES.json'), '--reference', str(ROOT / 'precision/lowprecision-rankn-sgd-v5/actual-overlap-reference-v1/result/REPORT.json'), '--output', str(ROOT / 'native-lowprecision-overlap12-v1/actual-v1/result')], limits=limits, native_executed=True, Torch_executed=False, lowprecision_native_executed=True)
    rows.append(put(HERE / 'REQUEST_OVERLAP12.json', enc(overlap_request)))
    for path, (before, wanted) in WATCH.items():
        need(physical(Path(path)) == before and pin(Path(path).read_bytes()) == wanted and physical(Path(path)) == before, 'whole physical input retained')
    result = dict(schema='heptatorch.current502e99cd.post-build-preparation.v1', status='PASS_BINDINGS_ONLY', files=rows, original_computation_and_limits_unchanged=True, application_or_machine_executed=False, whole_inputs_after_equal=True, inputs={p: dict(physical=v[0], content=v[1]) for p, v in WATCH.items()})
    row = put(HERE / 'PREPARATION_REPORT.json', enc(result))
    print(json.dumps(dict(status=result['status'], report=row, files=rows), sort_keys=True), flush=True)

if __name__ == '__main__':
    main()
