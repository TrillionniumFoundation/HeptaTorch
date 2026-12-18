#!/usr/bin/env python3
"""Independent byte, AST and recorded-census review; never load project modules."""
import argparse
import ast
import base64
import collections
import copy
import gzip
import hashlib
import io
import json
import lzma
from pathlib import Path, PurePosixPath
import sys
import tarfile
import traceback

AUDIT = dict(process_attempts=0, network_attempts=0, torch_import_attempts=0)
def audit(event, args):
    if event in ('subprocess.Popen', 'os.system', 'os.fork', 'os.forkpty', 'os.posix_spawn', 'os.posix_spawnp') or event.startswith(('os.exec', 'os.spawn')):
        AUDIT['process_attempts'] += 1
        raise RuntimeError('source review cannot start processes')
    if event.startswith('socket.'):
        AUDIT['network_attempts'] += 1
        raise RuntimeError('source review cannot use a network')
    if event == 'import' and (args[0] == 'torch' or args[0].startswith('torch.')):
        AUDIT['torch_import_attempts'] += 1
        raise RuntimeError('source review cannot import Torch')
sys.addaudithook(audit)

P = 'tools/current_runtime/successor_admission/'
CONSUMERS = ('tests/current_runtime_f64_fixtures.py', 'tests/public_f64_logical/run736.py',
             'tests/public_f64_logical/qualify736.py', 'tests/current_runtime_public_f64_logical192.py')
BUILDER = 'tools/current_runtime/build.py'
QUALIFICATION = 'tools/current_runtime/qualification.py'
ORIGINAL_BUILDER = '9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d'
CURRENT_BUILDER = '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
PORTABLE_BUILDER = 'c77287ea13e98acc8b098697d5578a4df6e75b2d57b2e012aa0989ceaab7bd40'

def need(value, message):
    if not value:
        raise ValueError(message)
def sha(raw):
    return hashlib.sha256(raw).hexdigest()
def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw))
def git_blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
def read(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), 'regular whole review input: ' + str(path))
    first = path.stat()
    raw = path.read_bytes()
    last = path.stat()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(fields(first) == fields(last), 'input changed during complete read')
    return raw
def constants(raw):
    values = {}
    for node in ast.parse(raw).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            try:
                values[node.targets[0].id] = ast.literal_eval(node.value)
            except (ValueError, TypeError):
                pass
    return values
def path_literal(raw, name):
    nodes = [n for n in ast.parse(raw).body if isinstance(n, ast.Assign)
             and any(isinstance(t, ast.Name) and t.id == name for t in n.targets)]
    need(len(nodes) == 1 and isinstance(nodes[0].value, ast.Call)
         and isinstance(nodes[0].value.func, ast.Name) and nodes[0].value.func.id == 'Path'
         and len(nodes[0].value.args) == 1, 'one explicit fixed Path: ' + name)
    return PurePosixPath(ast.literal_eval(nodes[0].value.args[0]))
def source_defs(raw):
    text = raw.decode()
    found = {}
    def walk(node, prefix=''):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                name = prefix + child.name
                need(name not in found, 'unique qualified source definition')
                found[name] = ast.get_source_segment(text, child).encode()
                walk(child, name + '.')
            else:
                walk(child, prefix)
    walk(ast.parse(text))
    return found
def full_chain(raw, row, expected):
    need(sha(raw) == row['derived_sha256'], 'complete derived file pin')
    cursor = raw
    records = []
    for stage in reversed(row['stages']):
        need(sha(cursor) == stage['derived_sha256'], 'complete inverse stage output')
        for delta in reversed(stage['replacements']):
            old, new = delta['before'].encode(), delta['after'].encode()
            need(delta['count'] == 1 and cursor.count(new) == 1, 'unique entire inverse span')
            cursor = cursor.replace(new, old, 1)
        need(sha(cursor) == stage['original_sha256'], 'complete inverse stage predecessor')
        records.append(dict(original_sha256=stage['original_sha256'], derived_sha256=stage['derived_sha256'],
                            replacements=len(stage['replacements'])))
    original = cursor
    need(sha(original) == row['original_sha256'] == expected, 'complete original registered source')
    for stage in row['stages']:
        need(sha(cursor) == stage['original_sha256'], 'complete forward stage predecessor')
        for delta in stage['replacements']:
            old, new = delta['before'].encode(), delta['after'].encode()
            need(delta['count'] == 1 and cursor.count(old) == 1, 'unique complete forward span')
            cursor = cursor.replace(old, new, 1)
        need(sha(cursor) == stage['derived_sha256'], 'complete forward stage output')
    need(cursor == raw, 'every original and derived byte roundtrips')
    return original, records

COUNT_MESSAGES = {
    'all134 current physical inputs,29 fresh compilers and1 linker': 'all129 current physical inputs,29 fresh compilers and1 linker',
    'all 134 physical cold-build inputs are required': 'all 129 physical cold-build inputs are required',
    'native observer omitted one of the 134 physical cold-admission inputs': 'native observer omitted one of the 129 physical cold-admission inputs',
    'public F64 requires the same complete actual cold build and independent reference': 'public F64 requires the same complete actual cold build and independent reference',
}
ADDED_MESSAGE = 'the entire current builder restores the unchanged original bridge source premise'
def guards(raw, normalize=False):
    results, changed, added = [], [], []
    for node in ast.walk(ast.parse(raw)):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ('require', 'need')):
            continue
        current = copy.deepcopy(node)
        message = current.args[1].value if len(current.args) > 1 and isinstance(current.args[1], ast.Constant) else None
        if normalize and message == ADDED_MESSAGE:
            expected = ast.parse("require(sha(original_builder) == bridge.BUILDER and current_builder_inverse['whole_file_inverse_exact'] is True, " + repr(ADDED_MESSAGE) + ")").body[0].value
            need(ast.dump(current, include_attributes=False) == ast.dump(expected, include_attributes=False), 'exact additional full builder predicate')
            added.append(dict(line=node.lineno, predicate=ast.unparse(current)))
            continue
        if normalize and message in COUNT_MESSAGES:
            count_nodes = [n for n in ast.walk(current.args[0]) if isinstance(n, ast.Constant) and type(n.value) is int and n.value == 134]
            need(len(count_nodes) == 1, 'one exact physical census cardinality operand')
            count_nodes[0].value = 129
            current.args[1].value = COUNT_MESSAGES[message]
            changed.append(dict(line=node.lineno, predicate=ast.unparse(node)))
        results.append(ast.dump(current, include_attributes=False))
    return results, changed, added

def review(root, out, freeze_sha):
    freeze_raw = read(root.parent / 'input-freeze.json')
    need(sha(freeze_raw) == freeze_sha, 'entire input freeze identity')
    freeze = json.loads(freeze_raw)
    frozen = freeze['files']
    initial = {name: read(root / name) for name in frozen}
    need(all(pin(raw) == frozen[name] for name, raw in initial.items()), 'all immutable input bytes')
    need(pin(read(root.parent / 'review.py')) == freeze['reviewer'], 'complete reviewer source')
    need(not out.exists(), 'fresh independent output directory')
    out.mkdir(parents=True)
    data = initial
    index = json.loads(data['published-index.json'])
    need(git_blob(data['published-index.json']) == '340cdebe9fc438cc2ac870d6d3f6ee16de826d3a', 'complete published subject index')
    need(pin(data['parent-package.json']) == {k: index['parent_package'][k] for k in ('bytes', 'sha256')}, 'whole prior H2 package')
    need(pin(data['final-package.json']) == index['complete_final_package'], 'whole final six-file draft')
    need(pin(data['supplement.json']) == index['portable_supplement']['raw'], 'whole supplemental payload')
    need(pin(data['supplement.json.gz.b64']) == index['portable_supplement']['base64'], 'whole compressed supplemental transport')
    compressed = base64.b64decode(data['supplement.json.gz.b64'].strip(), validate=True)
    need(pin(compressed) == index['portable_supplement']['gzip'] and gzip.decompress(compressed) == data['supplement.json'], 'entire supplemental transport roundtrip')
    need(pin(data['whole-six-file-inverse.json']) == index['whole_six_file_inverse']['raw'], 'whole six-file inverse')
    inverse_zip = base64.b64decode(data['whole-six-file-inverse.json.gz.b64'].strip(), validate=True)
    need(pin(inverse_zip) == index['whole_six_file_inverse']['gzip'] and gzip.decompress(inverse_zip) == data['whole-six-file-inverse.json'], 'whole inverse transport roundtrip')
    published_map = {
        'actual/report.json': 'draft-report.json', 'actual/all52-complete-inverses.json': 'draft-all52.json',
        'portable/supplement.json.gz.base64': 'supplement.json.gz.b64',
        'portable/whole-six-file-inverse.json.gz.base64': 'whole-six-file-inverse.json.gz.b64',
        'request.json': 'draft-request.json', 'actual/execution.json': 'draft-execution.json',
        'inputs/original-inputs.json': 'original-inputs.json', 'inputs/complete-cold-review.json': 'cold-review.json',
        'inputs/complete-physical-census.json': 'physical-census.json',
    }
    public_prefix = 'reports/future_original35_cold_metadata_draft_r155_v1/'
    verified_published = []
    for row in index['files']:
        rel = row['path'].removeprefix(public_prefix)
        local = published_map.get(rel)
        if rel.startswith('overlay/'):
            local = rel
        if row['path'] == 'tools/current_runtime/future35_cold_metadata_draft_r155_v1/prepare.py':
            local = 'draft-prepare.py'
        if local is not None:
            need(pin(data[local]) == {k: row[k] for k in ('bytes', 'sha256')} and git_blob(data[local]) == row['git_blob'], 'whole published input object: ' + local)
            verified_published.append(dict(local=local, **row))
    need(len(verified_published) == 16, 'all sixteen directly reviewed published objects')
    need(git_blob(data['common.py']) == '65f44693091729c1910db91d2cb7749f6554f656'
         and sha(data['common.py']) == '29d25567c08e309c25d96d56f4476e3842ceda164c9647eb5c9397a04fad181a', 'complete original public192 common source')
    parent, final, supplement = (json.loads(data[n]) for n in ('parent-package.json', 'final-package.json', 'supplement.json'))
    inverse = json.loads(data['whole-six-file-inverse.json'])
    before = {name: base64.b64decode(value, validate=True) for name, value in parent['files'].items()}
    after = {name: base64.b64decode(value, validate=True) for name, value in final['files'].items()}
    need(set(before) == set(after) == set(parent['pins']) == set(final['pins']) and len(before) == 188, 'same complete 188-file population')
    for name in before:
        need(pin(before[name]) == parent['pins'][name] and pin(after[name]) == final['pins'][name], 'all complete overlay files: ' + name)
    changed = sorted(name for name in before if before[name] != after[name])
    need(set(changed) == set(CONSUMERS) | {P + 'derivations.json', P + 'run-config.json'} == set(supplement['files']) == set(inverse), 'exact four consumers plus ledger and config')
    need(len(before) - len(changed) == 182, '182 other whole files unchanged')
    need(supplement['native_or_reference_execution_authorized_by_this_report'] is False, 'source draft cannot authorize numerical execution')
    replay = copy.deepcopy(parent)
    replay.update(candidate=supplement['candidate'], schema=supplement['final_schema'], complete_preparation_report=supplement['complete_preparation_report'])
    for name in changed:
        item = inverse[name]
        need(base64.b64decode(item['before'], validate=True) == before[name]
             and base64.b64decode(item['after'], validate=True) == after[name]
             and item['before_pin'] == parent['pins'][name] == supplement['previous_pins'][name]
             and item['after_pin'] == final['pins'][name] == supplement['pins'][name], 'six complete before/after inverses')
        need(data['overlay/' + name] == after[name], 'published derived file matches final payload')
        replay['files'][name] = supplement['files'][name]
        replay['pins'][name] = supplement['pins'][name]
    need(encode(replay) == data['final-package.json'] and pin(encode(replay)) == supplement['final_package_raw'], 'whole 20MB final package reproduced exactly')
    restored_package = copy.deepcopy(final)
    for name in changed:
        restored_package['files'][name] = inverse[name]['before']
        restored_package['pins'][name] = inverse[name]['before_pin']
    for key in ('candidate', 'schema', 'complete_preparation_report'):
        restored_package[key] = parent[key]
    need(encode(restored_package) == data['parent-package.json'], 'whole 19MB parent package restored exactly')
    old_ledger, ledger = (json.loads(v[P + 'derivations.json']) for v in (before, after))
    old_config, config = (json.loads(v[P + 'run-config.json']) for v in (before, after))
    need(set(ledger['files']) == set(old_ledger['files']) and len(ledger['files']) == 52, 'same entire 52-chain population')
    need({k for k in config if config[k] != old_config[k]} == {'derivations_sha256'}
         and config['derivations_sha256'] == sha(after[P + 'derivations.json']), 'only exact ledger digest changes in complete config')
    registry = json.loads(data['original-inputs.json'])['original_files']
    additional = constants(after[P + 'runtime.py'])['ADDITIONAL_ORIGINAL_INPUTS']
    need(len(registry) == 205 and len(additional) == 1 and not (set(registry) & set(additional)), 'original205 plus constructor')
    registry = registry | additional
    chain_rows, originals = [], {}
    for name, row in ledger['files'].items():
        old_original, _ = full_chain(before[name], old_ledger['files'][name], registry[name])
        original, stages = full_chain(after[name], row, registry[name])
        need(original == old_original, 'all original source bytes equal parent: ' + name)
        if name in CONSUMERS:
            need(row['stages'][:-1] == old_ledger['files'][name]['stages'] and len(row['stages']) == len(old_ledger['files'][name]['stages']) + 1, 'all original consumer stages retained')
            new_stage = row['stages'][-1]
            need(new_stage['complete_before_source'].encode() == before[name]
                 and new_stage['complete_after_source'].encode() == after[name], 'entire new stage before/after source bodies')
        else:
            need(row == old_ledger['files'][name], 'all other complete chains unchanged')
        chain_rows.append(dict(path=name, original=pin(original), derived=pin(after[name]), stages=stages,
                               full_inverse_and_forward=True, same_original_as_parent=True))
        originals[name] = original
    declared = {r['path']: r for r in json.loads(data['draft-all52.json'])}
    need(set(declared) == set(originals), 'declared complete chain population')
    for row in chain_rows:
        r = declared[row['path']]
        need(r['original'] == row['original'] and r['derived'] == row['derived'] and r['stages'] == row['stages'], 'independent whole-chain results match published record')
    need(sha(originals[BUILDER]) == ORIGINAL_BUILDER and sha(after[BUILDER]) == CURRENT_BUILDER, 'entire original/current builder relation')
    canonical_qualification = originals[QUALIFICATION]
    need(sha(canonical_qualification) == 'f4be6d41c29659c3132f1f64014ad9d8ebcf612db3a9cb556ee5ddd178a540b6', 'entire canonical800 reader')
    current_load = b"    exec(compile(builder_raw, str(builder_path), 'exec', dont_inherit=True, optimize=0), builder.__dict__)\n"
    old_load = b'    spec.loader.exec_module(builder)\n'
    need(canonical_qualification.count(current_load) == 1 and old_load not in canonical_qualification, 'whole original loader premise')
    original_qualification = canonical_qualification.replace(current_load, old_load, 1)
    need(sha(original_qualification) == '9a45cee45a289dae0a35b0a256f66f6a1ea2d3c8becd30bb2174da1ffb51e9bb'
         and original_qualification.replace(old_load, current_load, 1) == canonical_qualification, 'full historical loader inverse and forward')
    source_archives = []
    for kind, count, manifest_sha in [('f64', 110, '29c36cfe0b0b2861419457e69918d7e1382ecce96a7d46a1a7ac1c841fbc2edc'),
                                      ('half', 146, '6a0b3541412976672e7b4abeddc714aa198139f9ec705fcaa769748e7e72f9a0')]:
        manifest_raw = data[kind + '-source-manifest.json']
        need(sha(manifest_raw) == manifest_sha, 'entire original source package manifest')
        manifest = json.loads(manifest_raw)
        archive = base64.b64decode(b''.join(data[kind + '-source.tar.xz.b64'].split()), validate=True)
        need(pin(archive) == {k: manifest['archive'][k] for k in ('bytes', 'sha256')}, 'entire original compressed source package')
        members = {}
        with tarfile.open(fileobj=io.BytesIO(lzma.decompress(archive)), mode='r:') as tar:
            for member in tar:
                need(member.isfile() and member.name not in members, 'exact unique original source archive members')
                raw = tar.extractfile(member).read()
                members[member.name] = dict(**pin(raw), mode=member.mode)
                if member.name == 'bridge.py':
                    need(raw == data[kind + '-bridge.py'], 'complete original bridge bytes from archive')
        need(len(members) == count == manifest['file_count'] and members == manifest['files'], 'all source package bytes and modes')
        bridge = constants(data[kind + '-bridge.py'])
        need(bridge['BUILDER'] == sha(originals[BUILDER]) and bridge['QUALIFICATION'] == sha(original_qualification), 'unchanged exact frozen bridge premises')
        source_archives.append(dict(kind=kind, files=count, manifest=pin(manifest_raw), archive=pin(archive), bridge=pin(data[kind + '-bridge.py'])))
    guard_rows = []
    for name in CONSUMERS:
        previous, _, _ = guards(before[name])
        current, changed_guards, added_guards = guards(after[name], True)
        need(current == previous, 'every original guard predicate and order retained modulo physical count: ' + name)
        need(len(changed_guards) == 1 and len(added_guards) == (1 if name == CONSUMERS[0] else 0), 'exact count correction and new builder guard population')
        old_defs, new_defs = source_defs(before[name]), source_defs(after[name])
        need(list(old_defs) == list(new_defs), 'entire definition inventory and order unchanged')
        guard_rows.append(dict(path=name, original_guard_count=len(previous), physical_count_predicate=changed_guards,
                               added_whole_builder_predicate=added_guards,
                               changed_definitions=[k for k in old_defs if old_defs[k] != new_defs[k]],
                               unchanged_definitions={k: pin(v) for k, v in old_defs.items() if v == new_defs[k]}))
    fixture = constants(after[CONSUMERS[0]])
    need(fixture['CURRENT_SHARED_ADMISSION'] == sha(after[QUALIFICATION])
         and fixture['CURRENT_PARTITION'] == sha(data['actual-manifest.json']), 'actual complete qualification and manifest pins')
    need(constants(after[CONSUMERS[1]])['BUILDER_SHA'] == ORIGINAL_BUILDER, 'public192 retains original builder constant')
    run_admit = source_defs(after[CONSUMERS[1]])['admit'].decode()
    need("current_admission.historical_bind(inputs.bind)(ROOT / 'tools/current_runtime/build.py', BUILDER_SHA)" in run_admit
         and "built, bodies = common.bind_build(args.build_directory, pin(args.expected_build_sha256), cold_inputs)" in run_admit,
         'historical source comparison and actual cold admission remain separate calls')
    for name in (P + 'runtime.py', P + 'cold_binding.py', QUALIFICATION, BUILDER,
                 'tests/public_f64_logical/derive736.py', 'tests/current_runtime_f64_readback.py', 'tests/current_runtime_half_readback.py'):
        need(before[name] == after[name], 'complete unchanged supporting source: ' + name)
    for name in ('tests/current_runtime_f64_readback.py', 'tests/current_runtime_half_readback.py'):
        text = after[name].decode()
        need(text.index('adapter.candidate_admission(') < text.index('adapter.cold_admission('), 'existing readback establishes source fields before cold fields')
    runtime_defs = source_defs(after[P + 'runtime.py'])
    historical = runtime_defs['historical_bind'].decode()
    need("if relative in registered and path.suffix == '.py':" in historical
         and 'original, _ = restore_observer(relative, actual, bind)' in historical
         and 'expected is None or sha(original) == expected' in historical
         and 'return bind(path, expected)' in historical, 'historical binding stays restricted to registered Python sources')
    helper = constants(after[P + 'cold_binding.py'])
    need(helper['ORIGINAL_BUILDER_SHA'] == CURRENT_BUILDER and helper['ACTUAL_DERIVED_SHA'] == PORTABLE_BUILDER, 'current builder to actual portable producer identities')
    q_defs = source_defs(after[QUALIFICATION])
    q_text = q_defs['admit_build'].decode()
    need('builder, producer_proof = helper.actual_builder(builder_raw, bind)' in q_text
         and 'require(helper.bind_receipt(built, producer_proof)' in q_text, 'unchanged actual build reader requires full portable producer and receipt')
    manifest = json.loads(data['actual-manifest.json'])
    recorded = json.loads(after[P + 'cold3398-actual-readback.json'])
    need(recorded['status'] == 'PASS_COMPLETE_ORIGINAL_COLD_READER_ON_BOTH_EXISTING_BUILDS'
         and recorded['functions'] == 3398 and recorded['units'] == 29 and recorded['all_inputs_unchanged'] is True,
         'original complete successful cold-readback record')
    all_inputs = recorded['all_bound_inputs']
    need(len(all_inputs) == 239, 'all239 recorded physical inputs')
    qual_roots = [PurePosixPath(k).parents[2] for k in all_inputs if k.endswith('/repository/' + QUALIFICATION)]
    need(len(qual_roots) == 1, 'one actual previous cold-review repository')
    repository = qual_roots[0]
    partition_manifest = path_literal(after[QUALIFICATION], 'PROFILE_PATH')
    partition = partition_manifest.parent
    producers = path_literal(after[P + 'cold_binding.py'], 'ROOT')
    units = manifest['units']
    need(len(units) == len({x['name'] for x in units}) == 29, 'entire29 unit names')
    shared_paths = {str(repository / name) for name in (QUALIFICATION, BUILDER, P + 'cold_binding.py', P + 'cold-identity.json', 'tools/stack_budget/inspect_stack.py')}
    shared_paths |= {str(producers / rel) for rel in helper['PRODUCERS']}
    shared_paths |= {str(partition_manifest), str(partition / manifest['runtime']['path'])}
    shared_paths |= {str(partition / unit['path']) for unit in units}
    need(len(shared_paths) == 39 and shared_paths <= set(all_inputs), '39 exact shared reads reconstructed from unchanged producers and manifest')
    census = json.loads(data['physical-census.json'])
    physical_rows = {}
    for side in ('native-first', 'native-second'):
        directory = partition.parent / side
        fixed = ('build.json', 'runtime.hepta', 'manifest.json', 'toolchain/stack-module-compiler',
                 'toolchain/stack-linker-session', 'link.request.bin', 'link.stderr', 'heptatorch')
        local_paths = {str(directory / x) for x in fixed}
        local_paths |= {str(directory / (unit['name'] + ext)) for unit in units for ext in ('.hepta', '.o', '.stderr')}
        need(len(local_paths) == 95 and not (local_paths & shared_paths), '95 exact per-build reads: 29 triples plus8 fixed')
        expected_paths = shared_paths | local_paths
        physical = {name: all_inputs[name] for name in sorted(expected_paths)}
        need(len(physical) == 134 and physical == census['builds'][side]['files'], 'entire actual134 identity set, not just cardinality')
        built = recorded['complete_actual_builds'][side]
        need(built['manifest_sha256'] == sha(data['actual-manifest.json'])
             and built['source_sha256'] == manifest['runtime']['sha256']
             and built['linker_image16_derivation']['derived_sha256'] == PORTABLE_BUILDER
             and built['linker_image16_derivation']['complete_original_source_inverse'] is True,
             'actual build metadata records exact source and full portable derivation')
        need(built['linker_image16_derivation']['original_sha256'] == helper['PRODUCERS']['tools/current_runtime/linker_input32_v1/portable.py'][1], 'portable parent identity remains distinct from current and historical builder')
        physical_rows[side] = physical
    union = set(physical_rows['native-first']) | set(physical_rows['native-second'])
    need(len(union) == 229 and len(set(physical_rows['native-first']) & set(physical_rows['native-second'])) == 39, 'two-build union and shared intersection')
    extras = {name: all_inputs[name] for name in sorted(set(all_inputs) - union)}
    need(len(extras) == 10 and extras == census['outer_review_only_inputs'], 'all239 accounted including10 review-only files')
    for name in shared_paths:
        need(physical_rows['native-first'][name] == physical_rows['native-second'][name], 'same shared whole-file hash/bytes/mode')
    contexts = {}
    selections = {P + 'runtime.py': ('configuration', 'original_source_pins', 'read', 'original_path', 'restore_observer', 'historical_bind'),
                  P + 'cold_binding.py': ('actual_builder', 'bind_receipt'), QUALIFICATION: ('admit_build',),
                  CONSUMERS[0]: ('bind_shared_admission', 'current_adapter_type.CurrentAdapter.candidate_admission', 'current_adapter_type.CurrentAdapter.cold_admission'),
                  CONSUMERS[1]: ('admit',), 'tests/public_f64_logical/derive736.py': ('derive',)}
    for path, names in selections.items():
        definitions = source_defs(after[path])
        contexts[path] = {name: dict(pin=pin(definitions[name]), complete_source=definitions[name].decode()) for name in names}
    contexts['original-public192-common.py'] = {'bind_build': dict(pin=pin(source_defs(data['common.py'])['bind_build']), complete_source=source_defs(data['common.py'])['bind_build'].decode())}
    need(all(read(root / name) == raw for name, raw in initial.items()), 'all frozen review inputs unchanged')
    need(AUDIT == dict(process_attempts=0, network_attempts=0, torch_import_attempts=0) and 'torch' not in sys.modules, 'source-only execution scope')
    output_files = {
        'all52-independent-roundtrips.json': encode(chain_rows),
        'all134-independent-physical-sets.json': encode(dict(builds=physical_rows, shared=sorted(shared_paths), outer_review_only=extras)),
        'all-original-guard-comparison.json': encode(guard_rows),
        'complete-call-contexts.json': encode(contexts),
        'original-builder.py': originals[BUILDER],
        'canonical800-qualification.py': canonical_qualification,
        'original-qualification.py': original_qualification,
    }
    for name, raw in output_files.items():
        (out / name).write_bytes(raw)
    result = dict(schema='heptatorch.future35-six-file-independent-source-review.r155.v1',
                  status='PASS_INDEPENDENT_SOURCE_REVIEW_ONLY', subject_commit='0c3352e8f18c5cfe799c84615777155f5bc65b1c',
                  subject_index_blob='340cdebe9fc438cc2ac870d6d3f6ee16de826d3a', source_only=True,
                  whole_parent_package=pin(data['parent-package.json']), whole_final_package=pin(data['final-package.json']),
                  whole_six_file_supplement_replayed=True, all52_complete_inverse_and_forward=True, original_registry_count=206,
                  complete_files=188, changed_files=changed, unchanged_complete_files=182,
                  published_input_objects=verified_published, original_source_archives=source_archives,
                  original_builder_sha256=ORIGINAL_BUILDER, current_builder_sha256=CURRENT_BUILDER,
                  actual_portable_builder_sha256=PORTABLE_BUILDER,
                  actual_portable_parent_sha256=helper['PRODUCERS']['tools/current_runtime/linker_input32_v1/portable.py'][1],
                  physical_inputs_per_build=134, physical_shared=39, physical_build_local=95,
                  complete_recorded_cold_inputs=239, outer_review_only_inputs=10,
                  all_original_guards_preserved_modulo_exact_physical_count=True,
                  newly_confirmed_source_wiring_errors=[],
                  prior_H2_modified=False, project_module_imported=False, original_observer_executed=False,
                  native_executed=False, Torch_executed=False, runtime_qualification_transferred=False,
                  actual_cold_reader_reexecuted=False, full35_qualified=False, full_pytorch_rewrite_complete=False,
                  remaining_family_source='UNRESOLVED; no universal resource-family premise supplied or inferred',
                  limits=['The134 sets are reconstructed from the immutable existing complete cold readback; physical binaries were not reread.',
                          'The exact source guard and call relations are reviewed; no candidate_admission, cold_admission or observer is executed.',
                          'The independent draft is not applied to H2, and its original31PASS/2FAIL result remains unchanged.'],
                  input_freeze_sha256=freeze_sha, all_review_inputs_unchanged=True, audit=AUDIT,
                  outputs={name: pin(raw) for name, raw in output_files.items()})
    (out / 'report.json').write_bytes(encode(result))
    return result

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--inputs', type=Path, required=True)
    parser.add_argument('--freeze-sha256', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize, 'isolated complete-predicate interpreter')
    try:
        result = review(args.inputs, args.output, args.freeze_sha256)
    except BaseException as error:
        args.output.mkdir(parents=True, exist_ok=True)
        (args.output / 'failure.json').write_bytes(encode(dict(status='FAIL_INDEPENDENT_SOURCE_REVIEW', error=repr(error), traceback=traceback.format_exc(), audit=AUDIT)))
        raise
    print(json.dumps({key: result[key] for key in ('status', 'complete_files', 'unchanged_complete_files', 'physical_inputs_per_build', 'audit')}, sort_keys=True))
if __name__ == '__main__':
    main()
