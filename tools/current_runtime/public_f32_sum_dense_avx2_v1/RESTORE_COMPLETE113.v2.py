#!/usr/bin/env python3
"""Reconstruct the exact sum candidate from its complete fixed parent and inverse.

This is byte restoration, not a second source/native/model qualification.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import resource
import signal
import stat
import time

RELATION = {'bytes': 1064611, 'sha256': '91a0f13e1e9c795608b973f48dd372cb5fcb69312cb54a7b286b9b7982008e5d'}
PARENT = {'bytes': 74174, 'sha256': '39c5c954780294fa67d7d4d08aa05c77a336a56e57415975caf44508791c5c76'}
CANDIDATE = {'bytes': 77803, 'sha256': '11d4ba5de88f55bfb9cb208a2e3c9176a2131bfbd321e116a44765b85312b35e'}
RUNTIME = 'source82/tools/current_runtime/source/runtime.hepta'
MANIFEST = 'source82/tools/current_runtime/source/manifest.json'
UNIT = 'source82/tools/current_runtime/source/units/scan3920v1_19.hepta'

def need(v, message):
    if not v:
        raise AssertionError(message)

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def version(s):
    return [s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns, stat.S_IMODE(s.st_mode)]

def read_exact(path, expected):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), 'regular whole input: ' + str(path))
    with path.open('rb') as f:
        opened = os.fstat(f.fileno())
        need(version(opened) == version(before), 'same opened input')
        raw = f.read()
        need(version(os.fstat(f.fileno())) == version(before), 'unchanged open input')
    need(version(path.lstat()) == version(before), 'unchanged named input')
    need(pin(raw) == expected, 'complete length/hash: ' + str(path))
    return raw, version(before)

def safe_name(name):
    p = PurePosixPath(name)
    need(not p.is_absolute() and str(p) == name and all(v not in ('', '.', '..') for v in p.parts), 'safe relative member')
    return name

def inventory(root):
    found = []
    for p in root.rglob('*'):
        s = p.lstat()
        need(not stat.S_ISLNK(s.st_mode), 'no link in complete package')
        if stat.S_ISREG(s.st_mode):
            found.append(p.relative_to(root).as_posix())
        else:
            need(stat.S_ISDIR(s.st_mode), 'no special member')
    return sorted(found)

def exact_replace(raw, before, after):
    need(raw.count(before) == 1, 'one complete before body')
    result = raw.replace(before, after)
    need(result.count(after) == 1 and result.replace(after, before) == raw, 'complete reverse equality')
    return result

def put(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    path.chmod(mode)
    same, v = read_exact(path, pin(raw))
    need(same == raw, 'whole output byte equality')
    return v

def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    for field in ('parent', 'relation', 'output'):
        ap.add_argument('--' + field, type=Path, required=True)
    q = ap.parse_args()
    started, cpu = time.monotonic(), time.process_time()
    out = q.output.absolute()
    need(not out.exists(), 'fresh output identity')
    out.mkdir(parents=True)
    report = {'schema': 'heptatorch.public-f32-sum.complete113-byte-restoration.v2', 'status': 'FAIL', 'source_gate_rerun': False, 'native_executed': False, 'Torch_executed': False, 'source_VM_executed': False, 'runtime_qualified': False, 'limits': {'CPU': 10, 'wall': 15, 'outer': 20, 'address_space_bytes': 268435456, 'nice': 19}}
    try:
        resource.setrlimit(resource.RLIMIT_CPU, (10, 10))
        resource.setrlimit(resource.RLIMIT_AS, (268435456, 268435456))
        signal.signal(signal.SIGALRM, lambda *_: (_ for _ in ()).throw(TimeoutError('original15wall')))
        signal.alarm(15)
        need(os.getpriority(os.PRIO_PROCESS, 0) >= 19, 'nice19')
        rr, rv = read_exact(q.relation, RELATION)
        rel = json.loads(rr)
        need(rel['schema'] == 'heptatorch.public-f32-sum.dense-avx2.complete113-source-inverses.v1', 'fixed relation schema')
        pr, pv = read_exact(q.parent / 'PROFILE.json', PARENT)
        need(pr == rel['profile_before'].encode(), 'complete literal parent profile')
        parent = json.loads(pr)
        cr = rel['profile_after'].encode()
        need(pin(cr) == CANDIDATE, 'complete candidate profile pin')
        candidate = json.loads(cr)
        files, candidate_files = dict(parent['files']), dict(candidate['files'])
        need(len(files) == len(candidate_files) == 110, 'exact original110 production roles')
        for role in ('builder', 'stack_inspector'):
            for profile, rows in ((parent, files), (candidate, candidate_files)):
                item = profile[role]
                need(item['path'] not in rows, 'no duplicated production helper')
                rows[safe_name(item['path'])] = {k: item[k] for k in ('bytes', 'sha256')}
        expected_names = sorted(['PROFILE.json'] + [safe_name(k) for k in files])
        need(len(files) == 112 and len(expected_names) == len(set(expected_names)) == 113, 'complete113 unique population')
        need(inventory(q.parent) == expected_names, 'complete parent population before')
        need(set(candidate_files) == set(files), 'same complete112 roles')
        for key in ('original14_limits', 'toolchain', 'original_supervised_gate'):
            need(encode(candidate[key]) == encode(parent[key]), 'exact original contract: ' + key)
        need(candidate['source_counts'] == {'functions': 4668, 'blocks': 45290, 'instructions': 215006, 'units_planned': 64}, 'fixed candidate population')
        patch = rel['patch']
        need(patch['changed_functions'] == ['reduce'] and len(patch['changes']) == 1, 'one complete original body')
        change = patch['changes'][0]
        b, a = change['before']['source'].encode(), change['after']['source'].encode()
        need(change['name'] == 'reduce' and change['unit'] == UNIT, 'exact changed function/unit')
        for raw, source in ((b, change['before']), (a, change['after'])):
            need(pin(raw) == {k: source[k] for k in ('bytes', 'sha256')}, 'complete body pin')
        need(re.findall(rb'^fn [^\n]+', b, re.M) == re.findall(rb'^fn [^\n]+', a, re.M), 'same ABI')
        literal_unit_before = rel['units'][UNIT]['before'].encode()
        literal_unit_after = rel['units'][UNIT]['after'].encode()
        need(set(rel['units']) == {UNIT}, 'one literal complete unit')
        iu = patch['unit_import']
        rebuilt_unit = exact_replace(literal_unit_before, b, a)
        rebuilt_unit = exact_replace(rebuilt_unit, iu['before_anchor'].encode(), iu['after_anchor'].encode())
        need(rebuilt_unit == literal_unit_after, 'complete unit forward and reverse')
        replacements = {'PROFILE.json': cr, UNIT: literal_unit_after, MANIFEST: rel['manifest_after'].encode()}
        changed = set(replacements) | {RUNTIME}
        need(sorted(set(expected_names) - changed) == rel['unchanged_complete_members'] and len(rel['unchanged_complete_members']) == 109, 'exact109 untouched member roles')
        before_versions, after_versions, restored = {'PROFILE.json': pv}, {}, []
        for name in expected_names:
            raw, ver = (pr, pv) if name == 'PROFILE.json' else read_exact(q.parent / name, files[name])
            before_versions[name] = ver
            if name == RUNTIME:
                need(pin(raw) == rel['runtime_before'], 'whole parent runtime')
                result = exact_replace(raw, b, a)
                need(pin(result) == rel['runtime_after'], 'whole candidate runtime')
                need(re.findall(rb'^fn [^\n]+', raw, re.M) == re.findall(rb'^fn [^\n]+', result, re.M), 'all4668 complete ABI headers')
            else:
                if name == UNIT:
                    need(raw == literal_unit_before, 'complete literal original unit')
                if name == MANIFEST:
                    need(raw == rel['manifest_before'].encode(), 'complete literal original manifest')
                result = replacements.get(name, raw)
            expected = CANDIDATE if name == 'PROFILE.json' else candidate_files[name]
            need(pin(result) == expected, 'complete output role: ' + name)
            after_versions[name] = put(out / 'package' / name, result, ver[5])
            restored.append({'path': name, **expected, 'changed': name in changed})
        need(inventory(out / 'package') == expected_names, 'complete output population')
        entry = rel['entry_after'].encode()
        old_entry = rel['entry_before'].encode()
        before_line = ('EXPECTED_PROFILE = ' + json.dumps(PARENT, separators=(',', ':')) + '\n').encode()
        after_line = ('EXPECTED_PROFILE = ' + json.dumps(CANDIDATE, separators=(',', ':')) + '\n').encode()
        need(exact_replace(old_entry, before_line, after_line) == entry, 'full original ENTRY only fixed profile rebinding')
        put(out / 'ENTRY.py', entry)
        for row in restored:
            name = row['path']
            _, oldv = read_exact(q.parent / name, PARENT if name == 'PROFILE.json' else files[name])
            _, newv = read_exact(out / 'package' / name, CANDIDATE if name == 'PROFILE.json' else candidate_files[name])
            need(oldv == before_versions[name] and newv == after_versions[name], 'all113 final physical/content readback')
        need(inventory(q.parent) == expected_names and inventory(out / 'package') == expected_names, 'final complete populations')
        rr2, rv2 = read_exact(q.relation, RELATION)
        need(rr2 == rr and rv2 == rv, 'whole relation final readback')
        used, elapsed = time.process_time() - cpu, time.monotonic() - started
        need(used <= 10 and elapsed <= 15, 'observed original CPU/wall bounds')
        report.update(status='PASS_COMPLETE113_EXACT_BYTE_RESTORATION_ONLY', parent_profile=PARENT, candidate_profile=CANDIDATE, runtime=rel['runtime_after'], ENTRY=pin(entry), relation=RELATION, files=restored, total_files=len(restored), unchanged_files=109, original14_limits=candidate['original14_limits'], before_physical=before_versions, after_physical=after_versions, CPU_seconds=used, wall_seconds=elapsed)
        signal.alarm(0)
    except BaseException as exc:
        report.update(error_type=type(exc).__name__, error=str(exc), CPU_seconds=time.process_time() - cpu, wall_seconds=time.monotonic() - started)
        raise
    finally:
        raw_report = encode(report)
        put(out / 'REPORT.json', raw_report)
        print(json.dumps({'status': report['status'], 'report': pin(raw_report), 'output': str(out)}, sort_keys=True))

if __name__ == '__main__':
    main()
