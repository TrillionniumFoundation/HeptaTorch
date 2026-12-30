"""Compose seven complete bodies with the actual logical_not source110 bytes.

This is a local source derivation. It runs the original full64 source parser;
it does not compile, link, execute a native image, or transfer qualification.
"""
import ast, copy, hashlib, importlib.util, json, re, resource, runpy, signal
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parent
OLD = WORK / 'numeric-recovery-v2/logical-not-source110-v1'
COPY = WORK / 'precision-copy112-autograd-v1'
LOCAL_PARENT = Path('/tmp/heptatorch-copy112-logical-not-parent-v1')
LOCAL_NEW = Path('/tmp/heptatorch-copy112-logical-not-combined-v1')
PREFIX = 'source82/tools/current_runtime/source/'
RUNTIME = PREFIX + 'runtime.hepta'
MANIFEST = PREFIX + 'manifest.json'


def need(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw)


def apply_steps(raw, steps):
    original = raw
    for e in steps:
        a, b, at = e['before_utf8'].encode(), e['after_utf8'].encode(), e['offset']
        need(pin(raw) == e['whole_before'] and raw.count(a) == 1 and raw.index(a) == at, 'whole fixed forward input')
        raw = raw[:at] + b + raw[at + len(a):]
        need(pin(raw) == e['whole_after'], 'whole forward output')
    after = raw
    for e in reversed(steps):
        a, b, at = e['before_utf8'].encode(), e['after_utf8'].encode(), e['offset']
        need(pin(raw) == e['whole_after'] and raw[at:at + len(b)] == b, 'whole fixed reverse input')
        raw = raw[:at] + a + raw[at + len(b):]
        need(pin(raw) == e['whole_before'], 'whole reverse output')
    need(raw == original, 'entire source inverse')
    return after


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (55, 55))
    resource.setrlimit(resource.RLIMIT_AS, (1536 << 20, 1536 << 20))
    signal.alarm(60)
    check = runpy.run_path(str(OLD / 'CHECK_LOGICAL_NOT_MATERIALIZER.py'))
    D, logical_packet, mapping, read, calls = check['fixture']()
    original_files, original_proof = D['derive'](read, logical_packet)
    need({n: pin(b) for n, b in original_files.items()} == D['EXPECTED_OUTPUTS'], 'all121 logical_not output bytes')
    report_raw = (HERE / 'inputs/LOGICAL_NOT_REPORT.actual.json').read_bytes()
    need(pin(report_raw) == {'bytes': 452678, 'sha256': '473f087203b867da2227223e559cabf98de6ec1b323331546c16a91691872425'}, 'whole actual logical_not report')
    report = json.loads(report_raw)
    need(all(report[k] == value for k, value in original_proof.items()), 'complete actual report and independent parent derivation')
    need(report['all_outputs_whole_readback'] is True and len(report['runtime_input_readback']) == 345, 'actual complete parent readback')
    need({n: {k: r[k] for k in ('bytes', 'sha256')} for n, r in report['output_rows'].items()} == D['EXPECTED_OUTPUTS'], 'all actual parent output identities')
    old = {n[len('candidate/'):]: b for n, b in original_files.items() if n.startswith('candidate/')}
    need(len(old) == 110 and not LOCAL_PARENT.exists() and not LOCAL_NEW.exists(), 'entire110 and fresh local fixtures')
    for n, b in original_files.items():
        put(LOCAL_PARENT / n, b)
    put(LOCAL_PARENT / 'REPORT.json', report_raw)
    gate_raw = (COPY / 'build-v4/COMPLETE_SOURCE_CHECK.json').read_bytes()
    need(pin(gate_raw) == {'bytes': 486289, 'sha256': 'c3a3fcace20495a55e19f5a3b15547af0efcf3ac2f40ffbea6965f6e3d8bd69f'}, 'complete seven-function source gate')
    gate = json.loads(gate_raw)
    expected_names = set(gate['changed_functions'])
    need(len(expected_names) == 7 and gate['instruction_delta'] == 373 and gate['block_delta'] == 60, 'exact isolated seven-function candidate')
    modified = dict(old)
    functions = {}
    runtime_steps = []
    current = old[RUNTIME]
    for e in gate['source_file_inverses'][RUNTIME]['steps']:
        before, after = e['before_utf8'].encode(), e['after_utf8'].encode()
        name = re.match(rb'fn ([A-Za-z0-9_]+)\(', before)[1].decode()
        need(name in expected_names and before.split(b'\n')[0] == after.split(b'\n')[0], 'full fixed function ABI')
        need(current.count(before) == 1, 'current actual logical_not source has exact original function body')
        at = current.index(before)
        changed = current[:at] + after + current[at + len(before):]
        runtime_steps.append(dict(offset=at, before_utf8=before.decode(), after_utf8=after.decode(), whole_before=pin(current), whole_after=pin(changed)))
        functions[name] = dict(before=pin(before), after=pin(after), before_utf8=before.decode(), after_utf8=after.decode(), owner=gate['function_owners'][name])
        current = changed
    need(set(functions) == expected_names and apply_steps(old[RUNTIME], runtime_steps) == current, 'complete current runtime forward and inverse')
    modified[RUNTIME] = current
    changes = {RUNTIME: dict(before=pin(old[RUNTIME]), after=pin(current), edits=runtime_steps)}
    for n, e in gate['source_file_inverses'].items():
        if '/units/' not in n:
            continue
        need(pin(old[n]) == e['before'], 'entire current physical owner remains exact baseline body')
        modified[n] = apply_steps(old[n], e['steps'])
        need(pin(modified[n]) == e['after'], 'complete physical owner after original seven-function changes')
        changes[n] = dict(before=e['before'], after=e['after'], edits=e['steps'])
    builder_raw = old['source82/tools/current_runtime/build.py']
    need(pin(builder_raw) == gate['original_builder'], 'entire original18797 source builder')
    ns = {'__name__': 'copy112_original_source_builder', '__file__': str(LOCAL_PARENT / 'candidate/source82/tools/current_runtime/build.py')}
    exec(compile(builder_raw, ns['__file__'], 'exec'), ns)
    before_manifest = json.loads(old[MANIFEST])
    need(encoded(before_manifest) == old[MANIFEST], 'entire original manifest encoding')
    manifest = copy.deepcopy(before_manifest)
    parsed = ns['parse_source'](modified[RUNTIME])
    manifest['runtime'].update(sha256=pin(modified[RUNTIME])['sha256'], **{k: parsed[k] for k in ('functions', 'blocks', 'instructions')})
    for entry in manifest['units']:
        name = PREFIX + 'units/' + entry['name'] + '.hepta'
        if name in changes:
            entry['sha256'] = pin(modified[name])['sha256']
    modified[MANIFEST] = encoded(manifest)
    changes[MANIFEST] = dict(before=pin(old[MANIFEST]), after=pin(modified[MANIFEST]), before_utf8=old[MANIFEST].decode(), after_utf8=modified[MANIFEST].decode())
    virtual = Path('/complete-copy112-source')
    def source_gate(meta, files):
        def bind(path, expected):
            b = files[PREFIX + path.relative_to(virtual).as_posix()]
            need(pin(b)['sha256'] == expected, 'complete original bound source')
            return b
        return ns['check_sources'](meta, virtual, bind)
    _, before_units, before_summary = source_gate(before_manifest, old)
    _, after_units, after_summary = source_gate(manifest, modified)
    need(len(before_units) == len(after_units) == 64 and ns['LIMITS'] == gate['original14limits'], 'all original64 and exact14 limits')
    need(before_summary['module_dependencies'] == after_summary['module_dependencies'], 'all original dependency edges preserved')
    signature_rows = []
    for (bn, br, b), (an, ar, a) in zip(before_units, after_units):
        need(bn['name'] == an['name'] and bn['path'] == an['path'] and b['exports'] == a['exports'], 'all64 ordered original providers')
        need(all(a['signatures'].get(n) == value for n, value in b['signatures'].items()), 'all original ABI and effects')
        need(all(a['imports'].get(n) == value for n, value in b['imports'].items()), 'all original imports unchanged')
        rel = PREFIX + 'units/' + bn['name'] + '.hepta'
        old_declarations = re.findall(rb'^fn [^\n]+ external\(\)\n', br, re.M)
        new_declarations = re.findall(rb'^fn [^\n]+ external\(\)\n', ar, re.M)
        extra = [x.encode() for x in gate['added_declarations'].get(rel, [])]
        need(new_declarations == old_declarations + extra, 'only exact ten reviewed existing-callee declarations appended')
        signature_rows.append(dict(name=bn['name'], original_signatures=len(b['signatures']), current_signatures=len(a['signatures']), original_imports=len(b['imports']), current_imports=len(a['imports']), original_exports_equal=True, all_original_abi_equal=True, added_declarations=[x.decode() for x in extra]))
    before_parsed = ns['parse_source'](old[RUNTIME])
    after_parsed = ns['parse_source'](modified[RUNTIME])
    need(before_parsed['signatures'] == after_parsed['signatures'], 'all4470 aggregate ABI/effects unchanged')
    actual_changed = sorted(n for n in before_parsed['definitions'] if before_parsed['definitions'][n] != after_parsed['definitions'][n])
    need(actual_changed == sorted(expected_names), 'only seven original complete functions change')
    logical_patch = json.loads(logical_packet['patch_utf8'])
    for name, e in logical_patch['functions'].items():
        need(before_parsed['definitions'][name] == after_parsed['definitions'][name] == e['after_utf8'].encode(), 'whole current logical_not function retained')
    for name, e in functions.items():
        need(before_parsed['definitions'][name] == e['before_utf8'].encode() and after_parsed['definitions'][name] == e['after_utf8'].encode(), 'all seven complete physical definitions')
    def calls(units):
        return sum(sum(t.decode('ascii') in u['imports'] for body in u['definitions'].values() for t in ns['CALL'].findall(body)) for _, _, u in units)
    before_external, after_external = calls(before_units), calls(after_units)
    need(before_external == 26479, 'actual logical_not all64 imported call occurrences')
    need(after_summary['instructions'] - before_summary['instructions'] == 373 and after_summary['blocks'] - before_summary['blocks'] == 60, 'exact full-source instruction and block delta')
    members = [dict(member=n, before=pin(old[n]), after=pin(b), changed=old[n] != b) for n, b in sorted(modified.items())]
    need(sum(r['changed'] for r in members) == 6 and all(old[n] == b for n, b in modified.items() if not n.startswith(PREFIX)), 'six files and all client bytes preserved')
    for n, b in modified.items():
        put(LOCAL_NEW / 'candidate' / n, b)
    patch = dict(schema='r54.copy112-seven.complete-whole-functions.v1', runtime=pin(old[RUNTIME]), functions=functions, files=changes, preserved_logical_not_functions=sorted(logical_patch['functions']), prior_isolated_gate=pin(gate_raw), native_executed=False)
    proof = dict(schema='r54.copy112-seven.complete110.v1', baseline=before_summary, candidate=after_summary, original14limits=ns['LIMITS'], original_builder=pin(builder_raw), members=members, changed_members=6, unchanged_members=104, changed_functions=actual_changed, unchanged_functions=4463, original_functions=4470, complete64_signature_relations=signature_rows, added_declarations=gate['added_declarations'], before_external_calls=before_external, after_external_calls=after_external, original_parent_report=pin(report_raw), input_readback_count=len(original_proof['ordered_whole_reads']), native_qualified=False, SOURCE_qualified=False)
    put(HERE / 'prepared/PATCH_WITH_WHOLE_INVERSES.json', encoded(patch))
    put(HERE / 'prepared/COMPLETE110_RELATION.json', encoded(proof))
    print(json.dumps(dict(status='PASS_LOCAL_CURRENT_LOGICAL_NOT_AND7_COMPLETE_FUNCTION_DERIVATION', logical_not_parent=report['source_index'], changed_members=6, unchanged_members=104, changed_functions=actual_changed, after_counts={k: after_summary[k] for k in ('functions', 'blocks', 'instructions')}, external_calls=after_external, patch=pin(encoded(patch)), prepared_relation=pin(encoded(proof)), native_executed=False), sort_keys=True), flush=True)


if __name__ == '__main__':
    main()
