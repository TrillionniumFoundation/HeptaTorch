"""Admit strict dense tracked leaves through the entire original source chain."""
from pathlib import Path
import argparse, ast, hashlib, importlib.util, json, os, re, stat, sys
HERE=Path(__file__).resolve().parent
NEW=HERE.parent
PARENT=Path('/tmp/HeptaTorch-scan3924-rank5-view-audit-H-v3')
ORIGINAL=Path('/tmp/HeptaTorch-scan3924-native-H-v2')
NAME='rankn_descriptor_valid'
FULL_BEFORE=dict(bytes=12854503,sha256='41a6dbef4b37d58df498b299510cc48de7046b121919da03e83208aa45092398')
PROJECTED_BEFORE=dict(bytes=11713524,sha256='23776d1aed3f3e5a8c8a5bb0cbb8581ea094578223a7179ede0e8ba0a13753b4')
MANIFEST_BEFORE=dict(bytes=5561,sha256='97fe19f86ff8e63661e2d8106ef2c390c6a069bffa246f372535e2be489fa47f')
FULL_AFTER=dict(bytes=12854820,sha256='64f3cdb5d211eb9e3f3b4fe9ebb543a0d2fdc05e50e674fdc906985bf37f75d5')
INPUTS={}

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def ident(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)

def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink == 1,
         'ordinary complete input: ' + str(path))
    raw = path.read_bytes()
    need(ident(before) == ident(path.lstat()) and len(raw) == before.st_size, 'stable complete read')
    if expected is not None:
        need(pin(raw)['sha256'] == expected if isinstance(expected, str) else pin(raw) == expected,
             'whole pinned input: ' + str(path))
    row = dict(**pin(raw), physical=list(ident(before)), mode=stat.S_IMODE(before.st_mode))
    need(str(path) not in INPUTS or INPUTS[str(path)] == row, 'unchanged whole input')
    INPUTS[str(path)] = row
    return raw

def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
    path.chmod(0o644)
    need(path.read_bytes() == raw, 'whole fresh output')

def module(path, name):
    read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result

def verify_checker():
    before = read(HERE / 'parent-check.py')
    need(before == read(PARENT / 'source/check.py'), 'entire actual parent source checker')
    after = read(HERE / 'check.py')
    proof = json.loads(read(HERE / 'checker-inverse.json'))
    need(pin(before) == proof['before'] and pin(after) == proof['after'], 'entire source checker identities')
    current = before
    for edit in proof['edits']:
        old, new = edit['before'].encode(), edit['after'].encode()
        need(current.count(old) == edit['count'], 'exact counted source checker derivation')
        current = current.replace(old, new, edit['count'])
    need(current == after, 'entire source checker derivation')
    for edit in reversed(proof['edits']):
        old, new = edit['before'].encode(), edit['after'].encode()
        need(current.count(new) == edit['count'], 'exact counted source checker inverse')
        current = current.replace(new, old, edit['count'])
    need(current == before, 'entire original source checker restored')

def closed(expected):
    raw = read(HERE / 'source-index.json', expected)
    index = json.loads(raw)
    need(set(index) == {'schema', 'files'} and index['schema'] == 'heptatorch.scan3924.tracked-leaf-source.v4', 'closed rank5 source schema')
    need(all('/' not in n and n not in ('.', '..', 'source-index.json') for n in index['files']), 'normalized complete source names')
    need({p.name for p in HERE.iterdir()} == set(index['files']) | {'source-index.json'}, 'closed actual source package')
    for name, wanted in index['files'].items():
        read(HERE / name, wanted)
    return pin(raw)

def verify_patch(before, after, proof):
    need(proof['function'] == NAME and pin(before) == proof['before'] and pin(after) == proof['after'], 'whole exact descriptor admission bodies')
    need(len(proof['edits']) == 2 and proof['no_new_imports'], 'one strict tracked-leaf branch without new imports')
    current = before
    for edit in proof['edits']:
        old, new = edit['before'].encode(), edit['after'].encode()
        need(current.count(old) == edit['count'] == 1, 'one counted exact descriptor insertion')
        current = current.replace(old, new, 1)
    need(current == after, 'complete current descriptor body derivation')
    for edit in reversed(proof['edits']):
        old, new = edit['before'].encode(), edit['after'].encode()
        need(current.count(new) == 1, 'one counted exact descriptor inverse')
        current = current.replace(new, old, 1)
    need(current == before, 'entire original descriptor body restored')
    need(proof['edits'][0]['before'] == 'branch gradient_ok view_done(gradient_valid) previous(gradient_s,gradient_node)' and proof['edits'][0]['after'] == 'branch gradient_ok view_done(gradient_valid) tracked_leaf(gradient_s,gradient_node)', 'original gradient gate retained before strict tracked-leaf gate')
    need(proof['edits'][1]['before'] == 'block view_done(view_result:u64)', 'only one new control-flow block')
    added = proof['edits'][1]['after'].encode()
    need(added.count(b'"function":"scanad3845_chain"') == 1 and b'branch tracked_ok view_done(tracked_valid) previous(tracked_s,tracked_node)' in added, 'existing complete scan chain and unchanged legacy fallback')
    old_calls = re.findall(rb'"function":"([^"\n]+)"', before)
    new_calls = re.findall(rb'"function":"([^"\n]+)"', after)
    need(set(old_calls) == set(new_calls) and len(new_calls) == len(old_calls) + 1, 'one existing predicate call and no new dependency')
def verify_builder():
    before = read(HERE / 'parent-build-paired.py', dict(bytes=10213, sha256='98e681ad1b20a186b3b9198b7a5964394d2af12a9b4161053ff4119703b1ea21'))
    need(before == read(PARENT / 'source/build-paired.py'), 'entire actual original paired builder')
    after = read(HERE / 'build-paired.py')
    proof = json.loads(read(HERE / 'build-paired-inverse.json'))
    need(pin(before) == proof['before'] and pin(after) == proof['after'], 'whole builder identities')
    current = before
    for edit in proof['edits']:
        a, b = edit['before'].encode(), edit['after'].encode()
        need(current.count(a) == edit['count'] == 1, 'one explicit paired builder edit')
        current = current.replace(a, b, 1)
    need(current == after, 'entire new paired builder derivation')
    for edit in reversed(proof['edits']):
        a, b = edit['before'].encode(), edit['after'].encode()
        need(current.count(b) == edit['count'] == 1, 'one complete paired builder inverse')
        current = current.replace(b, a, 1)
    need(current == before, 'entire original paired builder inverse')
    marker = b'  for name in("native-first","native-second"):\n'
    need(before.count(marker) == after.count(marker) == 2, 'both complete native loops')
    suffix = before[before.index(marker):]
    need(after[after.index(marker):] == suffix, 'every cold build, product, limit, process and post-read check unchanged')
    trees = [ast.parse(raw) for raw in (before, after)]
    for name in ('read', 'save', 'mod', 'run'):
        nodes = [next(n for n in ast.walk(t) if isinstance(n, ast.FunctionDef) and n.name == name) for t in trees]
        need(ast.dump(nodes[0], include_attributes=False) == ast.dump(nodes[1], include_attributes=False), 'unchanged paired helper ' + name)
    return dict(before=pin(before), after=pin(after), whole_original_inverse=True, unchanged_native_validation_suffix=pin(suffix), unchanged_original_phase_supervisor=True)

def derive_unit(raw, before, after, D):
    need(raw.count(before) == 1, 'one complete original descriptor definition in its original unit')
    result = raw.replace(before, after, 1)
    need(result.replace(after, before, 1) == raw, 'whole original unit inverse')
    a, b = D.parse_source(raw, unit=True), D.parse_source(result, unit=True)
    need(list(a['definitions']) == list(b['definitions']) and a['exports'] == b['exports'], 'every function position and export unchanged')
    need(a['imports'] == b['imports'] and len(a['signatures']) == len(b['signatures']) == 256, 'all original imports and full signature budget unchanged')
    need([n for n in a['definitions'] if a['definitions'][n] != b['definitions'][n]] == [NAME], 'one changed complete function')
    return result
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, 'original isolated checked interpreter')
    os.umask(0o022)
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--source-lock-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--prepare', action='store_true')
    args = parser.parse_args()
    need(re.fullmatch(r'[0-9a-f]{64}', args.source_lock_sha256) is not None, 'exact source index identity')
    output = args.output.absolute()
    need(not output.exists() and not output.is_symlink(), 'fresh original source report')
    output.parent.mkdir(parents=True, exist_ok=True)
    lock = closed(args.source_lock_sha256)
    verify_checker()
    builder_proof = verify_builder()
    parent_raw_code = read(PARENT / 'source/check.py', dict(bytes=18690, sha256='446421f454e40e48250c88cf20f526c2235f9bf90443bd72d40e6ed6684939d0'))
    need(parent_raw_code == read(HERE / 'parent-check.py'), 'entire original v2 checker preserved')
    trees = [ast.parse(parent_raw_code), ast.parse(read(HERE / 'check.py'))]
    for name in ('need', 'pin', 'encode', 'ident', 'read', 'save', 'module'):
        nodes = [next(n for n in t.body if isinstance(n, ast.FunctionDef) and n.name == name) for t in trees]
        need(ast.dump(nodes[0], include_attributes=False) == ast.dump(nodes[1], include_attributes=False), 'whole unchanged source helper ' + name)
    parent_checker = module(PARENT / 'source/check.py', 'rank5_view_unchanged_v2_source_gate')
    parent_output = output.with_name(output.stem + '-parent-v3.json')
    argv_before = sys.argv[:]
    try:
        sys.argv = [str(PARENT / 'source/check.py'), '--source-lock-sha256', '7e44093f03ce7d253741c33fb624da7ab22c6bf090cd5fed58a1015f2869ed39', '--output', str(parent_output)]
        parent_checker.main()
    finally:
        sys.argv = argv_before
    parent_gate_raw = read(parent_output)
    parent_gate = json.loads(parent_gate_raw)
    need(parent_gate['status'] == 'PASS_COMPLETE_PARENT_AND_RANK5_VIEW_AUDIT_SOURCE_ONLY' and parent_gate['source'] == FULL_BEFORE and parent_gate['projected'] == PROJECTED_BEFORE and parent_gate['candidate_manifest'] == MANIFEST_BEFORE, 'actual whole prior source admission')
    need(parent_gate['unit_count'] == 31 and parent_gate['external_calls'] == 31898 and parent_gate['additional_function_relocations'] == 0 and parent_gate['all_other_function_positions_order_and_bytes_preserved'] and parent_gate['complete_source_and_projected_inverses'] and parent_gate['complete_original_parent_gate_executed'] and parent_gate['changed_functions'] == ['to_view_audit'], 'unchanged full earlier source and layout checks')
    parent_index_raw = read(PARENT / 'source/source-index.json', dict(bytes=1174, sha256='7e44093f03ce7d253741c33fb624da7ab22c6bf090cd5fed58a1015f2869ed39'))
    for n, w in json.loads(parent_index_raw)['files'].items():
        read(PARENT / 'source' / n, w)
    D = module(ORIGINAL / 'projection-package/basis-build-portable.py', 'rank5_original_portable_parser')
    C = module(ORIGINAL / 'projection-package/basis-source-checker.py', 'rank5_original_grammar')
    S = module(ORIGINAL / 'projection-package/basis-ssa-slot-checker.py', 'rank5_original_ssa')
    J = module(ORIGINAL / 'projection-package/basis-joint-compose.py', 'rank5_original_whole_math')
    N = module(ORIGINAL / 'strict31-package-v3/check.py', 'rank5_original_namespace_validator')
    before, after = read(HERE / 'before.hepta'), read(HERE / 'after.hepta')
    verify_patch(before, after, json.loads(read(HERE / 'inverse.json')))
    old_full = read(PARENT / 'generated/aggregate.hepta', FULL_BEFORE)
    old_projected = read(PARENT / 'reachable/aggregate.hepta', PROJECTED_BEFORE)
    need(old_full.count(before) == old_projected.count(before) == 1, 'one original body in both complete sources')
    full, projected = old_full.replace(before, after, 1), old_projected.replace(before, after, 1)
    need(pin(full) == FULL_AFTER and full.replace(after, before, 1) == old_full and projected.replace(after, before, 1) == old_projected, 'whole full and retained aggregate inverses')
    old_manifest_raw = read(PARENT / 'partition/manifest.json', MANIFEST_BEFORE)
    manifest = json.loads(old_manifest_raw)
    need(read(PARENT / 'partition/runtime.hepta') == old_projected, 'whole previous compiler aggregate')
    manifest['name'] = 'scan3924_dense_tracked_leaf_v4'
    parsed = D.parse_source(projected)
    manifest['runtime'] = dict(path='runtime.hepta', sha256=pin(projected)['sha256'], **{n: parsed[n] for n in ('functions', 'blocks', 'instructions')})
    expected = {'generated/aggregate.hepta': full, 'reachable/aggregate.hepta': projected, 'partition/runtime.hepta': projected}
    unit_inverses = []
    for row in manifest['units']:
        raw = read(PARENT / 'partition' / row['path'], row['sha256'])
        derived = derive_unit(raw, before, after, D) if row['name'] == 'scan3920v1_04' else raw
        need((raw != derived) == (row['name'] == 'scan3920v1_04'), 'exact one changed unit')
        row['sha256'] = pin(derived)['sha256'];expected['partition/' + row['path']] = derived
        unit_inverses.append(dict(name=row['name'], before=pin(raw), after=pin(derived), original_function_order_and_placement_preserved=True, whole_original_unit_inverse=True))
    expected['partition/manifest.json'] = encode(manifest)
    if args.prepare:
        need(all(not (NEW / n).exists() for n in ('partition', 'generated', 'reachable')), 'fresh complete successor')
        for name, raw in expected.items():save(NEW / name, raw)
    for name, raw in expected.items():need(read(NEW / name) == raw, 'whole reconstructed current source ' + name)
    partition = NEW / 'partition'
    need({p.relative_to(partition).as_posix() for p in partition.rglob('*') if p.is_file()} == {n[len('partition/'):] for n in expected if n.startswith('partition/')}, 'closed whole31 partition')
    _, units, source_check = D.check_sources(manifest, partition, read)
    math = {name: J.checked_math(raw, D, C, S) for name, raw in [('full3924', full), ('retained3720', projected)]}
    need(math['full3924']['functions'] == 3924 and math['retained3720']['functions'] == 3720 and all(r['highest_ssa_slot'] <= 2047 for r in math.values()), 'original population and SSA budget')
    for original, derived, count in [(old_full, full, 3924), (old_projected, projected, 3720)]:
        a, b = D.parse_source(original)['definitions'], D.parse_source(derived)['definitions']
        need(list(a) == list(b) and len(b) == count and [n for n in a if a[n] != b[n]] == [NAME], 'one changed body and every other full function identical')
    full_defs = D.parse_source(full)['definitions']
    need(all(full_defs[n] == b for n, b in parsed['definitions'].items()), 'every retained function equals full source')
    external, unit_rows, definitions, module_names, core_units = 0, [], {}, {}, []
    for entry, raw, unit in units:
        module_names[entry['name']] = set(unit['definitions'])
        if entry['name'] not in ('rng03', 'owners'):core_units.append(entry['name'])
        for name, body in unit['definitions'].items():
            C.check_function(name, body);N.add_actual_definition(definitions, entry['name'], name, body)
        highest = max(r['highest_ssa_slot'] for r in S.inspect_source(raw, D, unit=True))
        need(highest <= 2047 and unit['instructions'] <= 7000 and len(unit['signatures']) <= 256, 'unchanged SSA signature and conservative planning budgets')
        calls = re.findall(rb' = call\([^)]*\) \{"function":"(\w+)"\}', raw)
        need(len(calls) == raw.count(b' = call('), 'entire actual call census')
        outside = sum(n.decode() in unit['imports'] for n in calls);external += outside
        unit_rows.append(dict(name=entry['name'], source=pin(raw), functions=unit['functions'], signatures=len(unit['signatures']), instructions=unit['instructions'], highest_ssa_slot=highest, external_calls=outside))
    need(external == 31898 and external <= 32768, 'one actual new external call within original budget')
    counts = {scope:sum(k[0] == scope for k in definitions) for scope in ('core', 'rng03', 'owners')}
    need(counts == dict(core=3720, rng03=18, owners=10) and len(definitions) == 3748, 'complete actual namespaced population')
    core = {n:b for (scope,n),b in definitions.items() if scope == 'core'}
    need(core == parsed['definitions'], 'whole current core map')
    overlap = sorted(set(core) & module_names['rng03'])
    need(overlap == ['get4', 'getr', 'getw', 'put4', 'putw', 'read4'], 'unchanged private module overlap')
    owner = next(n for scope,n in definitions if scope == 'owners')
    controls = [('same_core_body',core_units[0],'getw',core['getw']), ('different_core_unit_and_body',core_units[-1],'getw',core['getw']+b'\n'), ('duplicate_rng03','rng03','getw',definitions['rng03','getw']), ('duplicate_owners','owners',owner,definitions['owners',owner])]
    rejected = []
    for label, unit, name, body in controls:
        original = definitions.copy()
        try:N.add_actual_definition(definitions, unit, name, body)
        except ValueError as error:
            need(str(error) == 'one actual candidate definition', 'original duplicate rejection');rejected.append(label)
        else:raise ValueError('namespace corruption admitted: ' + label)
        need(definitions == original, 'negative control leaves original complete map intact')
    need(len(rejected) == 4 and J.AUDIT == dict(process_attempts=0, Torch_import_attempts=0), 'all original namespace controls and pure source audit')
    need(closed(args.source_lock_sha256) == lock, 'whole source package unchanged')
    for path, row in list(INPUTS.items()):read(Path(path), {k:row[k] for k in ('bytes','sha256')})
    report = dict(schema='heptatorch.scan3924.tracked-leaf-source.v4',status='PASS_COMPLETE_PARENT_AND_TRACKED_LEAF_SOURCE_ONLY', source=pin(full),projected=pin(projected),candidate_manifest=pin(expected['partition/manifest.json']),source_lock=lock,parent_source_gate=pin(parent_gate_raw),parent_source=FULL_BEFORE,parent_manifest=MANIFEST_BEFORE,changed_functions=[NAME],unchanged_full_functions=3923,unchanged_projected_functions=3719,complete_original_parent_gate_executed=True,complete_source_and_projected_inverses=True,paired_builder_whole_inverse=builder_proof,all_earlier_audit_checks_and_legacy_fallback_preserved=True,full_function_population=3924,projected_function_population=3720,unit_count=31,changed_units=['scan3920v1_04'],added_import_units=[],units=unit_rows,original31_unit_inverses=unit_inverses,whole_source_checks=math,original_source_check=source_check,original_limits=D.LIMITS,external_calls=external,external_call_headroom=32768-external,original_partition_placement_preserved=True,additional_function_relocations=0,all_other_function_positions_order_and_bytes_preserved=True,original_math_and_new78_functions_unchanged=True,module_namespaced_function_counts=counts,legal_private_module_overlaps=overlap,original_namespace_negative_controls=rejected,inputs=INPUTS,audit=J.AUDIT,compiler_executed=False,native_executed=False,Torch_executed=False,numerical_qualification=False,full_pytorch_rewrite_complete=False)
    save(output,encode(report));print(json.dumps({k:report[k] for k in ('status','source','projected','candidate_manifest','changed_functions','unit_count','external_calls','external_call_headroom')},sort_keys=True),flush=True)

if __name__ == '__main__':main()
