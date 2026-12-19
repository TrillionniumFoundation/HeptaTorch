"""Admit one complete F64 audit-tail change after rerunning the unchanged parent gate."""
from pathlib import Path
import argparse, ast, hashlib, importlib.util, json, os, re, stat, sys

HERE = Path(__file__).resolve().parent
NEW = HERE.parent
OLD = Path('/tmp/HeptaTorch-scan3924-native-H-v2')
OLD_SOURCE = Path('/tmp/HeptaTorch-scanad3924-common-graph-H-v2/generated/aggregate.hepta')
OLD_PARTITION = Path('/tmp/HeptaTorch-scan3924-complete31-carry-H-v1/actual/partition')
NAME = 'f64_dtype_audit'
CALLEE = 'scanad3845_view_state'
FULL_BEFORE = dict(bytes=12852747, sha256='e622bfcd33c68df0b267171cfff85cd134d3d3bd808f8c0880fd690184c46f69')
FULL_AFTER = dict(bytes=12853780, sha256='66b338e13b467b3e63d344766a882036166f8936adbb925a4eb8e60c926ff863')
PROJECTED_BEFORE = dict(bytes=11711768, sha256='c1419a962f49451cbe6ed3351fb139344ca159454fe7ec8b742c7969331b6424')
MANIFEST_BEFORE = dict(bytes=5570, sha256='89499f968c7d0d509df0757758f6fbbf17d25c06cf22fbde5e19d038f26b2fb5')
INPUTS = {}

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

def closed(expected):
    raw = read(HERE / 'source-index.json', expected)
    index = json.loads(raw)
    need(set(index) == {'schema', 'files'} and index['schema'] == 'heptatorch.scan3924.audit-tail-source.v1',
         'closed source index schema')
    need(all('/' not in n and n not in ('.', '..', 'source-index.json') for n in index['files']),
         'normalized closed source member names')
    need({p.name for p in HERE.iterdir()} == set(index['files']) | {'source-index.json'},
         'exact closed source members')
    for name, wanted in index['files'].items():
        read(HERE / name, wanted)
    return pin(raw)

def verify_patch(before, after, proof):
    need(pin(before) == proof['basis'] and pin(after) == proof['derived'], 'whole audit body pins')
    edit = proof['edit']
    old, new = edit['before'].encode(), edit['after'].encode()
    need(before.count(old) == after.count(new) == edit['occurrences'] == 1, 'one exact tail insertion')
    need(before.replace(old, new, 1) == after and after.replace(new, old, 1) == before,
         'whole original function inverse')
    need(before[:4831] == after[:4831] and before.index(old) == 4831, 'all earlier audit checks unchanged')
    need(after.endswith(before[before.index(old) + len(old):]), 'complete legacy fallback and final tail unchanged')

def verify_builder():
    before = read(HERE / 'parent-build-paired.py')
    after = read(HERE / 'build-paired.py')
    proof = json.loads(read(HERE / 'build-paired-inverse.json'))
    need(pin(before) == proof['basis'] and pin(after) == proof['derived'], 'whole paired builder pins')
    need(before == read(OLD / 'strict31-package-v3/build-paired.py'), 'actual complete original paired builder')
    current = before
    for edit in proof['edits']:
        a, b = edit['before'].encode(), edit['after'].encode()
        need(current.count(a) == edit['count'], 'counted complete builder forward')
        current = current.replace(a, b)
    need(current == after, 'entire paired builder derivation')
    for edit in reversed(proof['edits']):
        a, b = edit['before'].encode(), edit['after'].encode()
        need(current.count(b) == edit['count'], 'counted complete builder reverse')
        current = current.replace(b, a)
    need(current == before, 'entire original paired builder inverse')
    marker = b'  for name in("native-first","native-second"):\n'
    need(before.count(marker) == after.count(marker) == 2, 'both original paired native loops')
    suffix = before[before.index(marker):]
    need(after[after.index(marker):] == suffix, 'all native builds, products, process receipts and limits unchanged')
    trees = [ast.parse(raw) for raw in (before, after)]
    for name in ('read', 'save', 'mod'):
        nodes = [next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name) for tree in trees]
        need(ast.dump(nodes[0], include_attributes=False) == ast.dump(nodes[1], include_attributes=False),
             'unchanged original paired input helper: ' + name)
    run_nodes = [next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == 'run') for tree in trees]
    need(ast.dump(run_nodes[0], include_attributes=False) == ast.dump(run_nodes[1], include_attributes=False),
         'whole original1200 phase supervisor retained')
    return dict(basis=pin(before), derived=pin(after), whole_original_inverse=True,
                unchanged_native_validation_suffix=pin(suffix), unchanged_original_phase_supervisor=True)

def derive_unit(raw, before, after, full, D):
    parsed = D.parse_source(raw, unit=True)
    if NAME not in parsed['definitions']:
        return raw, False
    need(parsed['definitions'][NAME] == before and raw.count(before) == 1, 'one exact original audit body in unit')
    changed = raw.replace(before, after, 1)
    imported = False
    if CALLEE not in parsed['signatures']:
        header = D.parse_source(full)['definitions'][CALLEE].split(b'\n', 1)[0] + b'\n'
        external, count = re.subn(rb'entry\([A-Za-z_][A-Za-z_0-9]*\)\n$', b'external()\n', header)
        need(count == 1, 'whole actual validator import signature')
        position = changed.index(b'\nfn ') + 1
        changed = changed[:position] + external + changed[position:]
        imported = True
        need(changed.count(external) == 1 and changed.replace(external, b'', 1).replace(after, before, 1) == raw,
             'whole compiler-unit import and function inverse')
    else:
        need(changed.replace(after, before, 1) == raw, 'whole compiler-unit inverse')
    return changed, imported

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'original isolated checked interpreter')
    os.umask(0o022)
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--source-lock-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--prepare', action='store_true')
    args = parser.parse_args()
    need(re.fullmatch(r'[0-9a-f]{64}', args.source_lock_sha256) is not None, 'exact source lock')
    output = args.output.absolute()
    need(not output.exists() and not output.is_symlink(), 'fresh independent source report')
    output.parent.mkdir(parents=True, exist_ok=True)
    lock = closed(args.source_lock_sha256)
    builder_proof = verify_builder()
    package = OLD / 'projection-package'
    D = module(package / 'basis-build-portable.py', 'audit_tail_original_parser')
    C = module(package / 'basis-source-checker.py', 'audit_tail_original_grammar')
    S = module(package / 'basis-ssa-slot-checker.py', 'audit_tail_original_ssa')
    J = module(package / 'basis-joint-compose.py', 'audit_tail_original_joint')
    parent_checker_raw = read(OLD / 'strict31-package-v3/check.py')
    need(parent_checker_raw == read(HERE / 'parent-check.py'), 'entire unchanged original parent checker')
    parent_checker = module(OLD / 'strict31-package-v3/check.py', 'audit_tail_unchanged_parent_gate')
    parent_output = output.with_name(output.stem + '-parent.json')
    argv_before = sys.argv[:]
    try:
        sys.argv = [str(OLD / 'strict31-package-v3/check.py'), '--partition', str(OLD_PARTITION),
                    '--manifest-sha256', MANIFEST_BEFORE['sha256'], '--external-calls', '31894',
                    '--output', str(parent_output)]
        parent_checker.main()
    finally:
        sys.argv = argv_before
    parent_raw = read(parent_output)
    parent = json.loads(parent_raw)
    need(parent['status'] == 'PASS_COMPLETE_ORIGINAL_SOURCE_GATES_SCAN3924_V2'
         and parent['source'] == FULL_BEFORE and parent['projected'] == PROJECTED_BEFORE
         and parent['candidate_manifest'] == MANIFEST_BEFORE and parent['unit_count'] == 31
         and parent['external_calls'] == 31894 and parent['complete3845_parent_inverse']
         and parent['complete_private_math_inverse'] and parent['complete_body_inverses'] == 40
         and parent['original800_selection_preserved'] and parent['original32_partition_preserved'],
         'actual entire unchanged original source gate')
    before, after = read(HERE / 'before.hepta'), read(HERE / 'after.hepta')
    proof = json.loads(read(HERE / 'inverse.json'))
    verify_patch(before, after, proof)
    old_full = read(OLD_SOURCE, FULL_BEFORE)
    old_projected = read(OLD / 'reachable/aggregate.hepta', PROJECTED_BEFORE)
    old_manifest_raw = read(OLD_PARTITION / 'manifest.json', MANIFEST_BEFORE)
    old_manifest = json.loads(old_manifest_raw)
    full, projected = old_full.replace(before, after, 1), old_projected.replace(before, after, 1)
    need(old_full.count(before) == old_projected.count(before) == 1 and pin(full) == FULL_AFTER,
         'exact complete aggregate change')
    need(full.replace(after, before, 1) == old_full and projected.replace(after, before, 1) == old_projected,
         'both complete aggregate inverses')
    need(read(OLD_PARTITION / 'runtime.hepta') == old_projected, 'whole original compiler aggregate')
    expected = {'generated/aggregate.hepta': full, 'reachable/aggregate.hepta': projected,
                'partition/runtime.hepta': projected}
    new_manifest = json.loads(old_manifest_raw)
    new_manifest['name'] = old_manifest['name'] + '_f64_audit_tail_v1'
    parsed_projected = D.parse_source(projected)
    new_manifest['runtime'] = dict(path='runtime.hepta', sha256=pin(projected)['sha256'],
                                  **{n: parsed_projected[n] for n in ('functions', 'blocks', 'instructions')})
    changed_units, imported_units, unit_inverses = [], [], []
    for row in new_manifest['units']:
        original = read(OLD_PARTITION / row['path'], row['sha256'])
        derived, imported = derive_unit(original, before, after, full, D)
        if derived != original:
            changed_units.append(row['name'])
        if imported:
            imported_units.append(row['name'])
        row['sha256'] = pin(derived)['sha256']
        expected['partition/' + row['path']] = derived
        unit_inverses.append(dict(name=row['name'], before=pin(original), after=pin(derived),
                                  function_order_unchanged=list(D.parse_source(original, unit=True)['definitions'])
                                  == list(D.parse_source(derived, unit=True)['definitions']),
                                  whole_original_unit_inverse=True, added_actual_import=imported))
    need(len(changed_units) == 1 and len(imported_units) <= 1 and len(new_manifest['units']) == 31,
         'one changed whole unit and original31 placement')
    expected['partition/manifest.json'] = encode(new_manifest)
    if args.prepare:
        need(not (NEW / 'partition').exists() and not (NEW / 'generated').exists()
             and not (NEW / 'reachable').exists(), 'fresh complete successor source')
        for name, raw in expected.items():
            save(NEW / name, raw)
    for name, raw in expected.items():
        need(read(NEW / name) == raw, 'entire independently reconstructed source: ' + name)
    partition = NEW / 'partition'
    need({p.relative_to(partition).as_posix() for p in partition.rglob('*') if p.is_file()}
         == {name[len('partition/'):] for name in expected if name.startswith('partition/')},
         'closed actual31 partition')
    _, units, source_check = D.check_sources(new_manifest, partition, read)
    math = {name: J.checked_math(raw, D, C, S) for name, raw in [('full3924', full), ('retained3720', projected)]}
    need(math['full3924']['functions'] == 3924 and math['retained3720']['functions'] == 3720
         and all(row['highest_ssa_slot'] <= 2047 for row in math.values()), 'whole populations and original SSA2047')
    for original, derived, count in [(old_full, full, 3924), (old_projected, projected, 3720)]:
        old_defs, new_defs = D.parse_source(original)['definitions'], D.parse_source(derived)['definitions']
        need(list(old_defs) == list(new_defs) and len(new_defs) == count
             and [name for name in old_defs if old_defs[name] != new_defs[name]] == [NAME],
             'one whole changed function and every other original body unchanged')
    full_defs = D.parse_source(full)['definitions']
    need(all(full_defs[name] == body for name, body in parsed_projected['definitions'].items()),
         'every projected body equals complete aggregate')
    external, unit_rows, definitions, module_names, core_units = 0, [], {}, {}, []
    for entry, raw, parsed in units:
        module_names[entry['name']] = set(parsed['definitions'])
        if entry['name'] not in ('rng03', 'owners'):
            core_units.append(entry['name'])
        for name, body in parsed['definitions'].items():
            C.check_function(name, body)
            parent_checker.add_actual_definition(definitions, entry['name'], name, body)
        highest = max(row['highest_ssa_slot'] for row in S.inspect_source(raw, D, unit=True))
        need(highest <= 2047 and parsed['instructions'] <= 7000 and len(parsed['signatures']) <= 256,
             'original SSA, signature and conservative instruction budgets')
        calls = re.findall(rb' = call\([^)]*\) \{"function":"(\w+)"\}', raw)
        need(len(calls) == raw.count(b' = call('), 'complete actual call census')
        outside = sum(name.decode() in parsed['imports'] for name in calls)
        external += outside
        unit_rows.append(dict(name=entry['name'], source=pin(raw), functions=parsed['functions'],
                              signatures=len(parsed['signatures']), instructions=parsed['instructions'],
                              highest_ssa_slot=highest, external_calls=outside))
    need(external <= 32768, 'original whole relocation budget')
    counts = {scope: sum(key[0] == scope for key in definitions) for scope in ('core', 'rng03', 'owners')}
    need(counts == dict(core=3720, rng03=18, owners=10) and len(definitions) == 3748,
         'complete namespaced definition population')
    core = {name: body for (scope, name), body in definitions.items() if scope == 'core'}
    need(core == parsed_projected['definitions'], 'whole namespaced current core map')
    overlap = sorted(set(core) & module_names['rng03'])
    need(overlap == ['get4', 'getr', 'getw', 'put4', 'putw', 'read4'], 'all actual private module overlaps')
    owner = next(name for scope, name in definitions if scope == 'owners')
    controls = [('same_core_body', core_units[0], 'getw', core['getw']),
                ('different_core_unit_and_body', core_units[-1], 'getw', core['getw'] + b'\n'),
                ('duplicate_rng03', 'rng03', 'getw', definitions['rng03', 'getw']),
                ('duplicate_owners', 'owners', owner, definitions['owners', owner])]
    rejected = []
    for label, unit, name, body in controls:
        snapshot = definitions.copy()
        try:
            parent_checker.add_actual_definition(definitions, unit, name, body)
        except ValueError as error:
            need(str(error) == 'one actual candidate definition', 'original duplicate rejection')
            rejected.append(label)
        else:
            raise ValueError('original namespace negative control admitted: ' + label)
        need(definitions == snapshot, 'negative control leaves complete definition map unchanged')
    need(len(rejected) == 4, 'all original namespace controls on new actual units')
    need(J.AUDIT == dict(process_attempts=0, Torch_import_attempts=0), 'pure source audit')
    need(closed(args.source_lock_sha256) == lock, 'unchanged complete source package')
    for path, row in list(INPUTS.items()):
        read(Path(path), {k: row[k] for k in ('bytes', 'sha256')})
    report = dict(schema='heptatorch.scan3924.f64-audit-tail-source.v1',
                  status='PASS_COMPLETE_PARENT_AND_SINGLE_AUDIT_TAIL_SOURCE_ONLY',
                  source=pin(full), projected=pin(projected), candidate_manifest=pin(expected['partition/manifest.json']),
                  source_lock=lock, parent_source_gate=pin(parent_raw), parent_source=FULL_BEFORE,
                  changed_functions=[NAME], unchanged_full_functions=3923, unchanged_projected_functions=3719,
                  complete_original_parent_gate_executed=True, complete_source_and_projected_inverses=True,
                  paired_builder_whole_inverse=builder_proof,
                  all_earlier_audit_checks_and_legacy_fallback_preserved=True,
                  full_function_population=3924, projected_function_population=3720,
                  unit_count=31, changed_units=changed_units, added_import_units=imported_units,
                  units=unit_rows, original31_unit_inverses=unit_inverses, whole_source_checks=math,
                  original_source_check=source_check, original_limits=D.LIMITS,
                  external_calls=external, external_call_headroom=32768-external,
                  original_partition_placement_preserved=True, original_math_and_new78_functions_unchanged=True,
                  module_namespaced_function_counts=counts, legal_private_module_overlaps=overlap,
                  original_namespace_negative_controls=rejected,
                  inputs=INPUTS, audit=J.AUDIT, compiler_executed=False, native_executed=False,
                  Torch_executed=False, numerical_qualification=False, full_pytorch_rewrite_complete=False)
    save(output, encode(report))
    print(json.dumps({key: report[key] for key in ('status', 'source', 'projected', 'candidate_manifest',
          'changed_functions', 'unit_count', 'external_calls', 'external_call_headroom')}, sort_keys=True), flush=True)

if __name__ == '__main__':
    main()
