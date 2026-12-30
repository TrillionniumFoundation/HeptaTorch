"""Check the isolated two-body candidate with the original complete source gate.

The candidate contains no logical_not change.  Native, full SOURCE and copy112
remain unexecuted.  All 110 baseline members and all 64 parsed units are read.
"""
from pathlib import Path
import hashlib
import importlib.util
import json
import re
import resource
import signal
import time

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / 'precision-logical-not-v1/inputs/current110'
BUILDER = HERE.parent / 'precision-logical-not-v1/inputs/ORIGINAL_BUILD.py'
CANDIDATE = Path('/tmp/heptatorch-copy112-captured-fixes-v4/candidate')
RUNTIME = 'source82/tools/current_runtime/source/runtime.hepta'
MANIFEST = 'source82/tools/current_runtime/source/manifest.json'
FIXED_RUNTIME = {'bytes': 15711275, 'sha256': '1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755'}
PATCHES = {
    'retained_enable': 'retain-candidate-v1/COMPLETE_FUNCTION_INVERSE.json',
    'r45_leaf_view_route': 'low-parent-header-candidate-v1/COMPLETE_FUNCTION_INVERSE.json',
    'scanad3845_basic': 'low-f32-workspace-candidate-v1/scanad3845_basic.inverse.json',
    'retainedlayout_leaf_valid': 'low-bound-leaf-candidate-v1/CUMULATIVE_FUNCTION_INVERSE.json',
    'gradient_get_public': 'copy-gradient-query-candidate-v1/COMPLETE_FUNCTION_INVERSE.json',
    'rankn_cast_ad_view_backward_r46_v1': 'high-view-capture-candidate-v1/rankn_cast_ad_view_backward_r46_v1.inverse.json',
    'normalization_cast_capture_r46_v1': 'high-view-capture-candidate-v1/normalization_cast_capture_r46_v1.inverse.json',
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw)


def functions(raw):
    return {m[1].decode(): m[0] for m in re.finditer(rb'^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n', raw, re.M | re.S)}


def replace(raw, before, after, rows):
    need(raw.count(before) == 1 and before != after, 'one complete original body')
    offset = raw.index(before)
    changed = raw[:offset] + after + raw[offset + len(before):]
    need(changed[offset:offset + len(after)] == after, 'complete replacement span')
    rows.append({'offset': offset, 'before_utf8': before.decode(), 'after_utf8': after.decode(),
                 'whole_before': pin(raw), 'whole_after': pin(changed)})
    return changed


def undo(raw, rows):
    for row in reversed(rows):
        need(pin(raw) == row['whole_after'], 'inverse complete after')
        p = row['offset']; old = row['before_utf8'].encode(); new = row['after_utf8'].encode()
        need(raw[p:p + len(new)] == new, 'inverse complete fixed span')
        raw = raw[:p] + old + raw[p + len(new):]
        need(pin(raw) == row['whole_before'], 'inverse complete before')
    return raw


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (55, 55))
    resource.setrlimit(resource.RLIMIT_AS, (1536 << 20, 1536 << 20))
    signal.alarm(60)
    started = time.monotonic()
    current = (BASE / RUNTIME).read_bytes()
    need(pin(current) == FIXED_RUNTIME, 'complete fixed 1cf8 runtime')
    original_functions = functions(current)
    need(len(original_functions) == 4470, 'entire function population')
    patches = {}
    for name, relative in PATCHES.items():
        record = json.loads((HERE / relative).read_bytes())
        before = record['before']['whole_utf8'].encode()
        after = record['after']['whole_utf8'].encode()
        need(before == original_functions[name], 'candidate complete original body')
        need(pin(before) == {k: record['before'][k] for k in ('bytes', 'sha256')}, 'before pin')
        need(pin(after) == {k: record['after'][k] for k in ('bytes', 'sha256')}, 'after pin')
        step_value = before
        for step in record['steps']:
            a, b = step['before'].encode(), step['after'].encode()
            need(pin(step_value) == step['input'] and step_value.count(a) == 1, 'entire direct input')
            step_value = step_value.replace(a, b)
            need(pin(step_value) == step['output'], 'entire direct output')
        need(step_value == after, 'complete forward function')
        for step in reversed(record['steps']):
            a, b = step['before'].encode(), step['after'].encode()
            need(pin(step_value) == step['output'] and step_value.count(b) == 1, 'entire inverse input')
            step_value = step_value.replace(b, a)
            need(pin(step_value) == step['input'], 'entire inverse output')
        need(step_value == before, 'complete inverse function')
        patches[name] = (before, after)

    files = sorted(p for p in BASE.rglob('*') if p.is_file())
    need(len(files) == 110 and not CANDIDATE.exists(), 'complete baseline and fresh candidate')
    owners = {}
    for name, (before, _) in patches.items():
        matches = [p for p in files if '/units/' in str(p) and before in p.read_bytes()]
        need(len(matches) == 1, 'one physical unit for complete changed body')
        owners[name] = matches[0].relative_to(BASE).as_posix()
    need(set(owners.values()) == {
        'source82/tools/current_runtime/source/units/scan3920v1_28.hepta',
        'source82/tools/current_runtime/source/units/alpha_view_partition_r40_v1.hepta',
        'source82/tools/current_runtime/source/units/alpha_f64_partition_r39_v1.hepta',
        'source82/tools/current_runtime/source/units/normalization_cast_high_r46_v1.hepta'}, 'fixed original owners')
    changed_files = {}
    added_declarations = {}
    for rel in [RUNTIME] + sorted(set(owners.values())):
        before = (BASE / rel).read_bytes(); after = before; edits = []
        for name, (old, new) in patches.items():
            if rel == RUNTIME or owners[name] == rel:
                after = replace(after, old, new, edits)
        if rel != RUNTIME:
            declared = set(re.findall(rb'^fn ([A-Za-z0-9_]+)\(', after, re.M))
            called = set(re.findall(rb'"function":"([A-Za-z0-9_]+)"', after))
            missing = sorted(called - declared)
            declarations = []
            for target in missing:
                header = original_functions[target.decode()].split(b'\n', 1)[0]
                declaration = re.sub(rb'entry\([^)]*\)$', b'external()', header) + b'\n'
                need(declaration != header + b'\n', 'fixed whole production ABI declaration')
                declarations.append(declaration)
            if declarations:
                first = re.search(rb'^fn [^\n]+ entry\([^)]*\)\n', after, re.M)
                need(first is not None, 'first full physical function')
                prefix = after[:first.start()]
                after = replace(after, prefix, prefix + b''.join(declarations), edits)
            added_declarations[rel] = [x.decode() for x in declarations]
        need(undo(after, edits) == before, 'complete source inverse')
        changed_files[rel] = {'before': pin(before), 'after': pin(after), 'steps': edits}
        put(CANDIDATE / rel, after)

    loader = importlib.util.spec_from_file_location('original_copy112_complete64', BUILDER)
    B = importlib.util.module_from_spec(loader); loader.loader.exec_module(B)
    old_manifest = (BASE / MANIFEST).read_bytes(); manifest = json.loads(old_manifest)
    need(enc(manifest) == old_manifest, 'original complete manifest encoding')
    current_parse = B.parse_source((CANDIDATE / RUNTIME).read_bytes())
    manifest['runtime']['sha256'] = changed_files[RUNTIME]['after']['sha256']
    for key in ('functions', 'blocks', 'instructions'):
        manifest['runtime'][key] = current_parse[key]
    for name, rel in owners.items():
        unit_name = Path(rel).stem
        found = [r for r in manifest['units'] if r['name'] == unit_name]
        need(len(found) == 1, 'one manifest unit')
        found[0]['sha256'] = changed_files[rel]['after']['sha256']
    new_manifest = enc(manifest)
    put(CANDIDATE / MANIFEST, new_manifest)
    changed_files[MANIFEST] = {'before': pin(old_manifest), 'after': pin(new_manifest),
                             'before_utf8': old_manifest.decode(), 'after_utf8': new_manifest.decode()}
    for path in files:
        rel = path.relative_to(BASE).as_posix()
        if rel not in changed_files:
            put(CANDIDATE / rel, path.read_bytes())

    reads = []
    def bind(path, sha):
        raw = path.read_bytes()
        need(hashlib.sha256(raw).hexdigest() == sha, 'original gate full fixed read')
        reads.append({'path': str(path), **pin(raw)})
        return raw
    _, old_units, old_summary = B.check_sources(json.loads(old_manifest), BASE / 'source82/tools/current_runtime/source', bind)
    _, new_units, summary = B.check_sources(manifest, CANDIDATE / 'source82/tools/current_runtime/source', bind)
    need(len(old_units) == len(new_units) == 64, 'all64 original units')
    dependency_changes = {n: {'before': old_summary['module_dependencies'][n], 'after': v}
                          for n, v in summary['module_dependencies'].items()
                          if old_summary['module_dependencies'][n] != v}
    for (old_entry, old_raw, old), (new_entry, new_raw, new) in zip(old_units, new_units):
        need(all(new['signatures'].get(n) == v for n, v in old['signatures'].items()), 'all original64 ABI and effects')
        need(all(new['imports'].get(n) == v for n, v in old['imports'].items()) and old['exports'] == new['exports'], 'all original64 exact declarations')
        old_import_lines = re.findall(rb'^fn [^\n]+ external\(\)\n', old_raw, re.M)
        new_import_lines = re.findall(rb'^fn [^\n]+ external\(\)\n', new_raw, re.M)
        need(new_import_lines[:len(old_import_lines)] == old_import_lines, 'all original import source bytes and order')
        name = new_entry['name']
        rel = 'source82/tools/current_runtime/source/units/' + name + '.hepta'
        additions = [x.encode() for x in added_declarations.get(rel, [])]
        need(new_import_lines[len(old_import_lines):] == additions, 'only explicitly derived new whole declarations')
    new_functions = functions((CANDIDATE / RUNTIME).read_bytes())
    need(set(new_functions) == set(original_functions), 'complete unchanged function names')
    changed = [n for n in original_functions if original_functions[n] != new_functions[n]]
    need(set(changed) == set(PATCHES), 'exactly seven changed functions')
    member_rows = []
    for path in files:
        rel = path.relative_to(BASE).as_posix(); old = path.read_bytes(); new = (CANDIDATE / rel).read_bytes()
        member_rows.append({'member': rel, 'before': pin(old), 'after': pin(new), 'changed': old != new})
    need(sum(x['changed'] for x in member_rows) == 6, 'six changed files only')
    result = {'schema': 'r54.copy112.captured-fixes.complete64-source.v4',
              'status': 'PASS_COMPLETE110_ORIGINAL64_SOURCE_CHECKS_ONLY',
              'baseline_runtime': FIXED_RUNTIME, 'original_builder': pin(BUILDER.read_bytes()),
              'original14limits': B.LIMITS, 'baseline': old_summary, 'candidate': summary,
              'changed_functions': changed, 'unchanged_functions': 4463,
              'function_owners': owners, 'changed_files': 6, 'unchanged_files': 104,
              'members': member_rows, 'source_file_inverses': changed_files, 'whole_gate_reads': reads,
              'added_declarations': added_declarations, 'dependency_changes': dependency_changes,
              'instruction_delta': summary['instructions'] - old_summary['instructions'],
              'block_delta': summary['blocks'] - old_summary['blocks'],
              'external_cuts': [], 'native_executed': False, 'SOURCE_executed': False,
              'full_copy112_executed': False, 'low_f32_as_strided_fixed': False,
              'elapsed': time.monotonic() - started}
    out = HERE / 'build-v4/COMPLETE_SOURCE_CHECK.json'
    put(out, enc(result))
    print(json.dumps({k: result[k] for k in ('status', 'changed_functions', 'instruction_delta', 'block_delta', 'elapsed')}, sort_keys=True))


if __name__ == '__main__':
    main()
