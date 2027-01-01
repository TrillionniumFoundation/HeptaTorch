#!/usr/bin/env python3
"""Bind the preserved whole-machine reader to the distinct 4c985266 low-precision Adam v5 native result."""
import ast
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import time
import types

ROOT = Path('/workspace/library-files/heptatorch-execution-cp175')
OLD = Path(__file__).resolve().parent / 'basis'
OUT = Path(__file__).resolve().parent / 'controls'
PACKAGE = ROOT / 'owner/adam-lowprecision-admission-v1/actual-source-v5-exact-v1/result/package'
NATIVE = ROOT / 'source/adam-lowp4c985-native65-machine64-v1/native4c985266-lowp-adam-v5-local-v1'
PINS = {
    'RUN_MACHINE64_LOCAL.py': (15821, '718e6f1aa547d78d290d36a329a85eb6af26033bdbd69c6651541b9e68e5b356'),
    'ENTRY.py': (11421, '2cbace49615849dfdac4643d14268eca38c8a70642f5277877535f13cddb9acc'),
    'ORIGINAL_MACHINE64_CONTROLLER.py': (43046, 'c559f8da34ef26931332214150215a076fcacd46f96250ca595c0582ef3fd345'),
    'ORIGINAL_SUPERVISED65.py': (21943, '127968b9fe07b1fd3f9eca56881e6bb6018a789caa6df8d11bd1774fda656ee8'),
    'CHECK_COMPLETE_ORIGINAL_HEADER.py': (24974, '039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c'),
}
WATCH = {}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(body):
    return {'bytes': len(body), 'sha256': hashlib.sha256(body).hexdigest()}


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def physical(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and not path.is_symlink(), 'ordinary input')
    return tuple(getattr(s, k) for k in ('st_dev', 'st_ino', 'st_mode', 'st_uid', 'st_gid', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns'))


def read(path, expected=None):
    before = physical(path)
    body = path.read_bytes()
    need(before == physical(path) and len(body) == before[6], 'stable complete input ' + str(path))
    if expected is not None:
        need((len(body), hashlib.sha256(body).hexdigest()) == expected, 'fixed pin ' + str(path))
    WATCH[str(path)] = (before, pin(body))
    return body


def put(name, body):
    path = OUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        need(stream.write(body) == len(body), 'full output')
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes() == body, 'output readback')
    return {'path': str(path), **pin(body), 'git_blob_sha': hashlib.sha1(b'blob ' + str(len(body)).encode() + b'\0' + body).hexdigest()}


def compact(value):
    return json.dumps(value, separators=(',', ':'))


def main():
    begin = time.monotonic()
    need(not OUT.exists(), 'new 4c985266 lowp Adam v5 reader identity')
    OUT.mkdir(parents=True)
    originals = {name: read(OLD / name, expected) for name, expected in PINS.items()}
    profile_raw = read(PACKAGE / 'PROFILE.json', (137452, '0fba0f600551f392f5795047b9681207ac60026e2ddf58e597e052ea04a7e5c7'))
    report_raw = read(NATIVE / 'REPORT.json', (228557, '241eb7fc976a48317a5ab26cde094f0e465dd713a74e6d194af5d8b5c95e4351'))
    build_raw = read(NATIVE / 'cold/build.json', (109885, 'f59c07df9b60eda4b2698c25019cbafcbd2c70b22529921f9023632868cd0e22'))
    image_raw = read(NATIVE / 'cold/heptatorch', (16510976, '7cd49583f4cfec8948b18d659eea494c69a67173effc0b740b40287f3ca4b3da'))
    profile = json.loads(profile_raw)
    need(profile['source_origin_index'] is None, 'historical source origin remains absent')
    need(profile['source_counts'] == {'functions': 4576, 'blocks': 44666, 'instructions': 211058, 'units_planned': 64}, 'fixed complete candidate counts')
    builder_path = PACKAGE / 'source82/tools/current_runtime/build.py'
    builder_raw = read(builder_path, (18797, '96cf1d4b7e9f047da196179208a8f20fac4525f45e2689c6cfd335193e001051'))
    builder = types.ModuleType('original_source_population_reader')
    builder.__file__ = str(builder_path)
    exec(compile(builder_raw, str(builder_path), 'exec', dont_inherit=True, optimize=0), builder.__dict__)
    source_root = PACKAGE / 'source82/tools/current_runtime/source'
    manifest_raw = read(source_root / 'manifest.json')
    manifest = json.loads(manifest_raw)
    need(len(manifest['units']) == 64, 'all64 source units')
    census = []
    imported_calls = 0
    for unit in manifest['units']:
        path = source_root / unit['path']
        raw = read(path)
        need(hashlib.sha256(raw).hexdigest() == unit['sha256'], 'manifest unit identity')
        parsed = builder.parse_source(raw, unit=True)
        n = sum(target.decode('ascii') in parsed['imports'] for body in parsed['definitions'].values() for target in builder.CALL.findall(body))
        census.append({'name': unit['name'], 'source': pin(raw), 'counts': {k: parsed[k] for k in ('functions', 'blocks', 'instructions')}, 'imported_call_occurrences': n})
        imported_calls += n
    counts = {'functions': 4576, 'blocks': 44666, 'instructions': 211058, 'external_calls': imported_calls, 'unit_count': 64}
    rows = [put('COMPLETE_IMPORTED_CALL_CENSUS.json', encode({'schema': 'heptatorch.new4c985266lowpadam.all64-import-census.v1', 'status': 'PASS', 'all64': census, 'counts': counts, 'original_parser': pin(builder_raw)}))]
    entry_before = originals['ENTRY.py'].decode()
    entry_old = next(line for line in entry_before.splitlines() if line.startswith('EXPECTED_PROFILE = '))
    entry_new = 'EXPECTED_PROFILE = ' + compact(pin(profile_raw))
    need(entry_before.count(entry_old) == 1 and entry_new not in entry_before, 'one exact profile binding')
    entry_after = entry_before.replace(entry_old, entry_new)
    need(entry_after.replace(entry_new, entry_old) == entry_before, 'whole entry inverse')
    ast.parse(entry_after)
    rows.append(put('ENTRY.py', entry_after.encode()))
    before = originals['RUN_MACHINE64_LOCAL.py'].decode()
    after = before
    edits = []

    def change(old, new, count=1):
        nonlocal after
        need(after.count(old) == count and new not in after, 'exact binding ' + old)
        after = after.replace(old, new)
        edits.append({'before': old, 'after': new, 'count': count})

    def assignment(name, expression):
        found = re.findall(r'^' + re.escape(name) + r'=.*$', after, re.M)
        need(len(found) == 1, 'one assignment ' + name)
        change(found[0], name + '=' + expression)

    change('Whole 49ca21e7 machine64', 'Whole new4c985266lowpadam machine64')
    assignment('PACKAGE', 'Path(' + json.dumps(str(PACKAGE)) + ')')
    assignment('BUILD_ROOT', 'Path(' + json.dumps(str(NATIVE)) + ')')
    assignment('EXPECTED_COUNTS', compact(counts))
    assignment('EXPECTED_ENTRY', compact(pin(entry_after.encode())))
    assignment('EXPECTED_PROFILE', compact(pin(profile_raw)))
    assignment('EXPECTED_REPORT', compact(pin(report_raw)))
    assignment('EXPECTED_BUILD', compact(pin(build_raw)))
    assignment('EXPECTED_IMAGE', compact(pin(image_raw)))
    change('heptatorch.49ca21e7.local-machine64', 'heptatorch.new4c985266lowpadam.local-machine64', 3)
    change('explicit_49ca21e7_complete113_entry', 'explicit_new4c985266lowpadam_complete113_entry')
    change('profile["source_counts"]=={"functions":4525,"blocks":44599,"instructions":210229,"units_planned":64}', 'profile["source_counts"]=={"functions":4576,"blocks":44666,"instructions":211058,"units_planned":64}')
    change('heptatorch.current49ca21e7-guarded-fixed89.new-local-original65-diagnostic.v1', 'heptatorch.current4c985266-lowprecision-adam-v5.new-local-original65-diagnostic.v1')
    change('J["complete_core_bodies_matched"]==4525', 'J["complete_core_bodies_matched"]==4576')
    inverse = after
    for edit in reversed(edits):
        need(inverse.count(edit['after']) == edit['count'], 'one inverse binding')
        inverse = inverse.replace(edit['after'], edit['before'])
    need(inverse == before, 'complete controller inverse')
    ast.parse(after)
    rows.append(put('RUN_MACHINE64_LOCAL.py', after.encode()))
    for name in ('ORIGINAL_MACHINE64_CONTROLLER.py', 'ORIGINAL_SUPERVISED65.py', 'CHECK_COMPLETE_ORIGINAL_HEADER.py'):
        rows.append(put(name, originals[name]))
    rows.append(put('INPUT_PROFILE.json', profile_raw))
    rows.append(put('COMPLETE_CONTROLLER_RELATION.json', encode({'schema': 'heptatorch.new4c985266lowpadam-machine64.complete-binding-inverse.v1', 'before': pin(before.encode()), 'after': pin(after.encode()), 'before_utf8': before, 'after_utf8': after, 'edits': edits, 'whole_forward_inverse': True, 'whole_reverse_inverse': True, 'entry': {'before': pin(entry_before.encode()), 'after': pin(entry_after.encode()), 'before_utf8': entry_before, 'after_utf8': entry_after, 'edit': {'before': entry_old, 'after': entry_new}}, 'original_four_computational_blocks_all_helpers_and_header_checker_unchanged': True, 'tool_binding_block_from_completed_MOV32_formal_CI': True, 'original600_wall_4GiB_AS_nice19_and14caps_unchanged': True, 'new_native_build_or_application_executed': False})))
    for path, (identity, wanted) in WATCH.items():
        p = Path(path)
        need(physical(p) == identity and pin(p.read_bytes()) == wanted and physical(p) == identity, 'final complete input ' + path)
    report = {'schema': 'heptatorch.new4c985266lowpadam-machine64.preparation.v1', 'status': 'PASS_BINDINGS_ONLY', 'files': rows, 'counts': counts, 'inputs': {path: {'physical': identity, **wanted} for path, (identity, wanted) in WATCH.items()}, 'new_machine_execution': False, 'elapsed_seconds': time.monotonic() - begin}
    row = put('PREPARATION_REPORT.json', encode(report))
    print(json.dumps({'status': report['status'], 'report': row, 'counts': counts, 'files': len(rows)}, sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
