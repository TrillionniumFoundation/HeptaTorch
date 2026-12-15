#!/usr/bin/env python3
"""Derive Saved2090 formal SOURCE and double-cold admission from frozen2077."""
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys

BASE = Path(__file__).resolve().parent
OLDROOT = Path('/workspace/scratch/96be4b2d4f31/root2077_formal_v333/package/files')
OLD = 'tools/ci/typed_chain2077_add_layout_cold_v1'
NEW = 'tools/ci/typed_saved2090_cold_v1'
OLDWORKFLOW = '.github/workflows/typed-chain2077-add-layout-v1-source-cold.yml'
WORKFLOW = '.github/workflows/typed-saved2090-source-cold.yml'
SAVED = 'tools/current_runtime/typed_saved219_v1'
PARENT = 'tools/current_runtime/typed_view_chain218_v1/add_layout2077_v1/generated/aggregate.hepta'
CANDIDATE = SAVED + '/aggregate.hepta'
PROFILE = 'typed_saved2090_v1'
REPOSITORY = BASE / 'repository'
DERIVATIONS = []

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())

def jbytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + '\n').encode()

def write(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)
    path.chmod(mode)
    need(path.read_bytes() == raw, ('complete exclusive materialization', str(path)))

def literals(text):
    out = {}
    for node in ast.parse(text).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            try:
                out[node.targets[0].id] = ast.literal_eval(node.value)
            except (TypeError, ValueError):
                pass
    return out

def block(text, name):
    lines = text.splitlines(keepends=True)
    node = next(n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name == name)
    return ''.join(lines[node.lineno - 1:node.end_lineno]) + ('\n' if not lines[node.end_lineno - 1].endswith('\n') else '')

def assign(text, name, value):
    lines = text.splitlines(keepends=True)
    node = next(n for n in ast.parse(text).body if isinstance(n, ast.Assign)
                and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and n.targets[0].id == name)
    before = ''.join(lines[node.lineno - 1:node.end_lineno])
    after = name + ' = ' + repr(value) + '\n'
    need(text.count(before) == 1, ('one whole assignment', name))
    return text.replace(before, after, 1)

def delete_assign(text, name):
    lines = text.splitlines(keepends=True)
    node = next(n for n in ast.parse(text).body if isinstance(n, ast.Assign)
                and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and n.targets[0].id == name)
    before = ''.join(lines[node.lineno - 1:node.end_lineno])
    need(text.count(before) == 1, ('one obsolete ancestor-specific assignment', name))
    return text.replace(before, '', 1)

def complete_inverse(name, before, after):
    import difflib
    sm = difflib.SequenceMatcher(a=before.splitlines(keepends=True), b=after.splitlines(keepends=True), autojunk=False)
    old, new = before.splitlines(keepends=True), after.splitlines(keepends=True)
    edits = [dict(before_start=i, before_end=j, after_start=k, after_end=l,
                  before=''.join(old[i:j]), after=''.join(new[k:l]))
             for tag, i, j, k, l in sm.get_opcodes() if tag != 'equal']
    restored = list(new)
    for e in reversed(edits):
        need(''.join(restored[e['after_start']:e['after_end']]) == e['after'], ('whole inverse current segment', name))
        restored[e['after_start']:e['after_end']] = e['before'].splitlines(keepends=True)
    need(''.join(restored) == before, ('whole module inverse', name))
    forward = list(old)
    for e in reversed(edits):
        need(''.join(forward[e['before_start']:e['before_end']]) == e['before'], ('whole forward old segment', name))
        forward[e['before_start']:e['before_end']] = e['after'].splitlines(keepends=True)
    need(''.join(forward) == after, ('whole module forward', name))
    DERIVATIONS.append(dict(path=name, before=before, after=after, before_pin=pin(before.encode()),
                            after_pin=pin(after.encode()), edits=edits,
                            full_forward_and_inverse_byte_equality=True))

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result

def rename_profile(text):
    text = text.replace(OLD, NEW)
    text = text.replace('typed-chain2077.add-layout-v1', 'typed-saved2090')
    text = text.replace('typed_chain2077_add_layout_v1', PROFILE)
    text = text.replace('typed-chain2077-add-layout-v1-source-cold', 'typed-saved2090-source-cold')
    for old, new in [('2077', '2090'), ('22721', '22845'), ('89254', '90104'), ('2071', '2075')]:
        text = re.sub(r'\b' + old + r'\b', new, text)
    text = text.replace('complete2077 Add-layout', 'complete2090 Saved')
    text = text.replace('complete2075', 'complete2090').replace('new2075', 'new2090').replace('derived2075', 'derived2090')
    text = text.replace('formal2075 SOURCE', 'formal2090 SOURCE')
    return text

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.version_info[:2] == (3, 12), 'isolated original Python3.12 source-only derivation')
    bundle_raw = (BASE / 'frozen-inputs.json').read_bytes()
    need(pin(bundle_raw) == dict(bytes=1737138,
        sha256='338ecb161809fb3198aabc5d956566d2ffc4bb286640eac4d6e2f4bdda12aa03',
        git_blob_sha1='7b6daa735cd612de9dd20a874dcc12d043df1be7'), 'whole original input bundle')
    bundle = json.loads(bundle_raw)
    old_files = bundle['formal_parent_files']
    original_build = old_files[OLD + '/build.py']
    old_globals = literals(original_build)
    original_fixed = old_globals['FIXED']
    need(not REPOSITORY.exists(), 'unique source-only derivation checkout')
    REPOSITORY.mkdir()
    fixed = {name: value for name, value in original_fixed.items()
             if not name.startswith(OLD + '/') and not name.startswith('tools/current_runtime/typed_view_chain218_v1/')}
    need(len(fixed) == 8, 'eight unchanged compiler/partition/process/reader support inputs')
    ci_support = literals(old_files[OLD + '/pair.py'])['CI_SUPPORT']
    for name, expected in {**fixed, **ci_support, old_globals['ARCHIVE']: old_globals['ARCHIVE_PIN'],
                           PARENT: old_globals['CANDIDATE_PIN']}.items():
        raw = (OLDROOT / name).read_bytes()
        need(pin(raw) == expected, ('whole actual frozen parent support', name))
        write(REPOSITORY / name, raw)
    saved_files = bundle['saved_source_files']
    for name, row in saved_files.items():
        raw = (BASE / 'saved2090-aggregate.hepta').read_bytes() if name == 'aggregate.hepta' else row['text'].encode()
        expected = {key: row[key] for key in ('bytes', 'sha256', 'git_blob_sha1')}
        need(pin(raw) == expected, ('whole published Saved source', name))
        write(REPOSITORY / SAVED / name, raw)
        if name != 'aggregate.hepta':
            fixed[SAVED + '/' + name] = expected
    parent = (REPOSITORY / PARENT).read_bytes()
    candidate = (REPOSITORY / CANDIDATE).read_bytes()
    parent_pin, candidate_pin = pin(parent), pin(candidate)
    parser_path = REPOSITORY / 'tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py'
    parser = module(parser_path, 'saved2090_frozen_original_parser')
    old_parsed, new_parsed = parser.parse_source(parent), parser.parse_source(candidate)
    need((old_parsed['functions'], old_parsed['blocks'], old_parsed['instructions']) == (2077, 22721, 89254)
         and (new_parsed['functions'], new_parsed['blocks'], new_parsed['instructions']) == (2090, 22845, 90104),
         'real original parser, exact complete own source counts')
    before, after = old_parsed['definitions'], new_parsed['definitions']
    old_order, new_order = list(before), list(after)
    scope_inv = bundle['saved_inverse']
    added = [row['name'] for row in scope_inv['added']]
    changed = [name for name in old_order if before[name] != after.get(name)]
    need(changed == ['command', 'so_audit_records'] and len(added) == 13
         and new_order == [child for name in old_order for child in (added + [name] if name == 'command' else [name])],
         'parent physical order projection and exact thirteen helper placement')
    header = parent[:parent.index(b'fn ')]
    unchanged = [dict(name=name, **pin(before[name])) for name in old_order if name not in changed]
    protected_names = [row['name'] for row in json.loads(old_files[OLD + '/source-contract.json'])['protected']]
    protected_names += ['tad218_add_layout_compare', 'tad218_add_output', 'tad218_create_add',
                        'tad218_backward', 'tad218_gradient_policy', 'tad218_leaf_edge']
    need(len(set(protected_names)) == len(protected_names), 'unique complete retained protected function census')
    saved_inverse_path = SAVED + '/whole-inverse.json'
    inverse = dict(schema='heptatorch.typed-saved2090.complete-immediate-parent-inverse.v1',
        parent=parent_pin, candidate=candidate_pin, header=header.decode(),
        original_order=old_order, candidate_order=new_order,
        replacements=[dict(name=name, before=before[name].decode(), after=after[name].decode()) for name in changed],
        additions=[dict(name=name, body=after[name].decode()) for name in added],
        unchanged_full_functions=unchanged, scope_inverse=fixed[saved_inverse_path])
    contract = dict(schema='heptatorch.typed-saved2090.source-contract.v1',
        parent=parent_pin, candidate=candidate_pin, parent_functions=2077, functions=2090,
        blocks=22845, instructions=90104, changes=2, added_functions=13, unchanged_functions=2075,
        changed_function_names=changed, added_function_names=added, wire=219,
        functions_full_identity={name: pin(after[name]) for name in changed + added},
        protected=[dict(name=name, **pin(after[name])) for name in protected_names],
        published_scope_inverse=fixed[saved_inverse_path], source_format=bundle['saved_scope'],
        actual={name: None for name in ('formal_SOURCE', 'cold', 'ELF', 'native', 'pure', 'reference')},
        original2077_numerical_qualification_transferred=False)
    own_files = {
        NEW + '/whole-inverse.json': jbytes(inverse),
        NEW + '/source-contract.json': jbytes(contract),
    }
    for name, raw in own_files.items():
        write(REPOSITORY / name, raw)
        fixed[name] = pin(raw)
    partition_path = REPOSITORY / 'tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py'
    prediction_dir = BASE / 'original-python-partition'
    command = [sys.executable, '-I', '-S', '-B', str(partition_path),
        '--runtime', str(REPOSITORY / CANDIDATE),
        '--rng', str(REPOSITORY / old_globals['FIXED_BASE'] / 'rng03.hepta'),
        '--owners', str(REPOSITORY / old_globals['FIXED_BASE'] / 'owners.hepta'),
        '--name', PROFILE, '--prefix', PROFILE, '--output', str(prediction_dir)]
    result = subprocess.run(command, cwd=REPOSITORY, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, timeout=60, check=False)
    write(BASE / 'original-partition.stdout', result.stdout, 0o600)
    write(BASE / 'original-partition.stderr', result.stderr, 0o600)
    original_receipt = dict(command=command, returncode=result.returncode,
        stdout=pin(result.stdout), stderr=pin(result.stderr), stdout_eof=True, stderr_eof=True,
        candidate_executed=False, compiler_executed=False)
    write(BASE / 'original-partition-receipt.json', jbytes(original_receipt), 0o600)
    need(result.returncode == 0, 'actual original Python partition must succeed without compiler execution')
    partition_raw = (prediction_dir / 'partition.json').read_bytes()
    partition_report = json.loads(partition_raw)
    manifest = json.loads((prediction_dir / 'manifest.json').read_bytes())
    names = ['rng03'] + [PROFILE + '_' + format(i, '02d') for i in range(36)] + ['owners']
    need(partition_report['status'] == 'SOURCE_CHECKED_NATIVE_NOT_RUN'
         and partition_report['functions'] == 2090 and partition_report['blocks'] == 22845
         and partition_report['instructions'] == 90104
         and partition_report['units_planned'] == 38
         and [row['name'] for row in manifest['units']] == names,
         'real new partition has36 own core units plus two unchanged support units')
    prediction = dict(schema='heptatorch.typed-saved2090.frozen-source-partition.v1',
        source=candidate_pin, manifest=manifest,
        units=[dict(name=row['name'], **pin((prediction_dir / row['path']).read_bytes()))
               for row in manifest['units']],
        summary={key: partition_report[key] for key in
                 ('functions', 'blocks', 'instructions', 'global_exports', 'units_planned', 'module_dependencies')},
        original_parser=fixed[old_globals['FIXED_BASE'] + '/build_portable.py'],
        original_partition=fixed[old_globals['FIXED_BASE'] + '/partition_portable.py'],
        derivation=dict(original_parser_executed_locally=True, original_partitioner_executed_locally=True,
            original_local_partition_report=pin(partition_raw), compiler_executed=False,
            candidate_executed=False, actual_current_ELF=None))
    own_files[NEW + '/expected-partition.json'] = jbytes(prediction)
    write(REPOSITORY / NEW / 'expected-partition.json', jbytes(prediction))
    fixed[NEW + '/expected-partition.json'] = pin(jbytes(prediction))
    artifact_old = old_files[OLD + '/artifacts38.py']
    artifact_new = artifact_old.replace('all38 Add-layout2077 units', 'all38 Saved2090 units')
    artifact_new = assign(artifact_new, 'FUNCTIONS', 2090)
    artifact_new = assign(artifact_new, 'PREFIX', PROFILE)
    own_files[NEW + '/artifacts38.py'] = artifact_new.encode()
    fixed[NEW + '/artifacts38.py'] = pin(artifact_new.encode())
    write(REPOSITORY / NEW / 'artifacts38.py', artifact_new.encode())
    complete_inverse(NEW + '/artifacts38.py', artifact_old, artifact_new)
    build = rename_profile(original_build)
    for name, value in {
        'PARENT': PARENT, 'PARENT_PIN': parent_pin, 'CANDIDATE': CANDIDATE, 'CANDIDATE_PIN': candidate_pin,
        'CHANGED': changed, 'SOURCE_CONTRACT': NEW + '/source-contract.json',
        'SOURCE_INVERSE': NEW + '/whole-inverse.json', 'PARTITION_PREDICTION': NEW + '/expected-partition.json',
        'FIXED': fixed, 'PROFILE': PROFILE, 'ARTIFACT_READER': NEW + '/artifacts38.py'}.items():
        build = assign(build, name, value)
    for name in ('LINEAGE_INVERSES', 'DRAFT_PIN', 'METADATA_PIN'):
        build = delete_assign(build, name)
    original_verify = block(build, 'verify_source')
    verify = (BASE / 'verify_source.body.py').read_text()
    need(build.count(original_verify) == 1, 'one exact candidate policy function replacement')
    build = build.replace(original_verify, verify, 1)
    anchor = "EXTERNALS = "
    where = build.index(anchor)
    build = build[:where] + 'SAVED_INVERSE = ' + repr(saved_inverse_path) + '\nSAVED_FORMAT = ' + repr(bundle['saved_scope']) + '\n' + build[where:]
    start, end = build.index('"""'), build.index('"""', build.index('"""') + 3) + 3
    build = build[:start] + '"""Complete immediate2077-to-Saved2090 SOURCE admission and pinned-toolchain cold build.\n\nTwo complete old bodies change; thirteen helpers are added before command.\nAll2075 other bodies and every original signature remain exact. The previous\ncommand is preserved in full. ELF identity is obtained only from actual cold bytes.\n"""' + build[end:]
    own_files[NEW + '/build.py'] = build.encode()
    write(REPOSITORY / NEW / 'build.py', build.encode())
    complete_inverse(NEW + '/build.py', original_build, build)
    source_old = old_files[OLD + '/source.py']
    source = assign(rename_profile(source_old), 'BUILD_PIN', pin(build.encode()))
    own_files[NEW + '/source.py'] = source.encode()
    write(REPOSITORY / NEW / 'source.py', source.encode())
    complete_inverse(NEW + '/source.py', source_old, source)
    pair_old = old_files[OLD + '/pair.py']
    pair = assign(rename_profile(pair_old), 'BUILD_PIN', pin(build.encode()))
    pair = assign(pair, 'SOURCE_PIN', pin(source.encode()))
    source_input_count = len(fixed) + 4
    cold_input_count = len(fixed) + 4 + 41
    need(pair.count("len(source_input_paths) == 28") == 1
         and pair.count("len(input_paths) == 69") == 1, 'one exact independently enumerated input cardinality each')
    pair = pair.replace("len(source_input_paths) == 28", "len(source_input_paths) == " + str(source_input_count))
    pair = pair.replace("'all28 explicit formal SOURCE inputs'", repr('all' + str(source_input_count) + ' explicit formal SOURCE inputs'))
    pair = pair.replace("len(input_paths) == 69", "len(input_paths) == " + str(cold_input_count))
    pair = pair.replace("'all69 independently enumerated build inputs'", repr('all' + str(cold_input_count) + ' independently enumerated build inputs'))
    own_files[NEW + '/pair.py'] = pair.encode()
    write(REPOSITORY / NEW / 'pair.py', pair.encode())
    complete_inverse(NEW + '/pair.py', pair_old, pair)
    expected = {**fixed, NEW + '/build.py': pin(build.encode()), NEW + '/source.py': pin(source.encode()),
                NEW + '/pair.py': pin(pair.encode()), PARENT: parent_pin, CANDIDATE: candidate_pin,
                **ci_support, old_globals['ARCHIVE']: old_globals['ARCHIVE_PIN']}
    expected_two = {name: [row['bytes'], row['sha256']] for name, row in expected.items()}
    module_count = sum(name.endswith('.py') for name in expected)
    workflow_old = old_files[OLDWORKFLOW]
    workflow = workflow_old.replace(OLDWORKFLOW, WORKFLOW)
    workflow = workflow.replace(OLD, NEW).replace(
        'typed-chain2077-add-layout-v1-source-cold', 'typed-saved2090-source-cold')
    workflow = workflow.replace('Typed chain2077 Add-layout', 'Typed Saved2090')
    workflow = workflow.replace('complete2077 Add-layout', 'complete2090 Saved')
    workflow = workflow.replace(old_globals['CANDIDATE'], CANDIDATE)
    workflow = workflow.replace(old_globals['CANDIDATE_PIN']['sha256'], candidate_pin['sha256'])
    workflow = workflow.replace('--source-bytes 6533180', '--source-bytes ' + str(candidate_pin['bytes']))
    paths_start = workflow.index('    paths:\n')
    paths_end = workflow.index('\npermissions:', paths_start)
    workflow = workflow[:paths_start] + '    paths:\n' + ''.join(
        '      - ' + path + '\n' for path in sorted(set(expected) | {WORKFLOW})) + workflow[paths_end:]
    match = re.search(r'^          expected = .*\n', workflow, re.M)
    need(match is not None, 'complete exact workflow source lock')
    workflow = workflow[:match.start()] + '          expected = ' + json.dumps(expected_two, separators=(',', ':')) + '\n' + workflow[match.end():]
    workflow = workflow.replace('assert len(result) == 33 and modules == 13',
                                'assert len(result) == ' + str(len(expected)) + ' and modules == ' + str(module_count))
    first = workflow.index('            --include workspace/.github/workflows/')
    last = workflow.index('\n      - name: Upload complete raw evidence', first)
    workflow = workflow[:first] + ''.join('            --include workspace/' + name +
        (' \\\n' if i != len(expected) else '\n')
        for i, name in enumerate([WORKFLOW, *expected])) + workflow[last:]
    old_summary = next(line for line in workflow.splitlines() if "printf 'Scope:" in line)
    new_summary = "          printf 'Scope: complete frozen2077-to-Saved2090 SOURCE with two whole replacements, thirteen inserted helpers and2075 unchanged original bodies; all2077 signatures and the complete old command retained. Actual original Python parser and38 source units, two independent38-object builds plus two links, and complete byte equality of all120 artifacts. No candidate or Torch execution or numerical qualification is claimed.\\n' >> \"$GITHUB_STEP_SUMMARY\""
    workflow = workflow.replace(old_summary, new_summary, 1)
    own_files[WORKFLOW] = workflow.encode()
    write(REPOSITORY / WORKFLOW, workflow.encode())
    complete_inverse(WORKFLOW, workflow_old, workflow)
    readme = """# Saved2090 formal SOURCE and two independent cold builds

The frozen candidate is tools/current_runtime/typed_saved219_v1/aggregate.hepta:
6,586,178 bytes, SHA-256 aa030e1fb2bdc341884dc773b2fa417aa162390ad5729e0607bf8244da5f81df.
Its immediate parent is the complete published Add-layout2077 aggregate. The
own profile is typed_saved2090_v1. The original Python parser verifies 2,090
functions, 22,845 blocks and 90,104 instructions; the unchanged partitioner
generates 36 core units and the unchanged RNG and Owner support units.

SOURCE reconstructs both complete sources, preserves every original signature,
checks all 2,075 unchanged bodies, two full replacements, thirteen full additions
and the entire old command under typed_saved219_previous_command. It also binds
the published Saved source inverse and all four complete source derivations.
The original 2077 policy's older ancestors remain historical evidence; this new
entry admits the exact immediate2077 parent rather than asserting a new numeric
qualification over those older policies.

The two cold stages use different, absent output directories. Each recovers only
the two fixed tools from the original complete archive, compiles 38 fresh objects
and links once. All original resource limits and backend limits remain unchanged:
512 MiB minimum available disk, 1.5 GiB address-space cap, 900 CPU seconds,
64 MiB single-file cap, 8 MiB image/stack limits, 16 parameters, three results.
The original full artifact reader retains every stream, packet, tool, object,
ELF and physical-identity predicate while binding functions=2090 and the new
profile. pair.py verifies formal SOURCE, both complete input inventories, all
78 compiler/linker processes and all120 full artifact byte comparisons.

Build-only steps never execute the candidate or Torch. Actual ELF identity is
discovered from complete output bytes and is not predicted or copied from the
scope agent's local build. Subsequent Saved36 reference/native qualification
requires the exact new SOURCE/cold evidence and its own execution decision.

The push workflow is limited to its exact input paths on
codex/hia-native-20261210-closure. It does not cancel an in-progress run;
GitHub may replace a pending run in the same concurrency group. Every original
failure, process receipt and stream is archived. Only a failed artifact upload
has one declared retry; product/source/cold steps have no retry.

Source preparation and static verification do not authorize workflow dispatch,
H processes, native execution or ref changes. ROOT publishes the complete package.
"""
    own_files[NEW + '/README.md'] = readme.encode()
    write(REPOSITORY / NEW / 'README.md', readme.encode())
    complete_inverse(NEW + '/README.md', old_files[OLD + '/README.md'], readme)
    for name, raw in own_files.items():
        if name.endswith('.py'):
            compile(raw, name, 'exec', dont_inherit=True, optimize=0)
    common = ['need', 'pin', 'signature', 'read', 'canonical_file', 'write_new', 'json_bytes', 'dump_new', 'load_pinned']
    unchanged_helpers = {}
    for label, original, derived, extra in [
        ('build', original_build, build, ['recover_tools', 'bind_process']),
        ('source', source_old, source, []), ('pair', pair_old, pair, [])]:
        unchanged_helpers[label] = {}
        for name in common + extra:
            before_fn, after_fn = block(original, name), block(derived, name)
            need(before_fn == after_fn, ('whole original helper unchanged', label, name))
            unchanged_helpers[label][name] = pin(before_fn.encode())
    artifact_functions = [node.name for node in ast.parse(artifact_old).body if isinstance(node, ast.FunctionDef)]
    unchanged_helpers['artifacts38'] = {}
    for name in artifact_functions:
        need(block(artifact_old, name) == block(artifact_new, name), ('entire original38 artifact helper', name))
        unchanged_helpers['artifacts38'][name] = pin(block(artifact_old, name).encode())
    new_module = module(REPOSITORY / NEW / 'build.py', 'saved2090_generated_policy_actual')
    parsed_again, policy = new_module.verify_source(parser, parent, candidate)
    need(policy['complete_parent_inverse'] and policy['complete_candidate_forward']
         and policy['functions'] == 2090 and len(policy['unchanged_full_functions']) == 2075,
         'actual invocation of complete newly generated SOURCE policy')
    write(BASE / 'source-policy-static.json', jbytes(policy), 0o600)
    module_inverse = dict(schema='heptatorch.saved2090.whole-module-derivation.v1', modules=DERIVATIONS,
        original_parent_package_full_files=old_files, unchanged_helpers=unchanged_helpers,
        original_helper_count=sum(map(len, unchanged_helpers.values())),
        current_own_source_files={name: pin(raw) for name, raw in own_files.items()},
        original2077_numerical_qualification_transferred=False)
    write(BASE / 'complete-module-inverse.json', jbytes(module_inverse), 0o600)
    write(BASE / 'source-input-manifest.json', jbytes(dict(schema='heptatorch.saved2090.complete-source-inputs.v1',
        baseline=bundle['baseline'], inputs=expected, fixed_count=len(fixed),
        source_input_count=source_input_count, cold_input_count=cold_input_count,
        workflow_input_count=len(expected), Python_modules=module_count)), 0o600)
    write(BASE / 'publication-manifest.json', jbytes([
        dict(path=name, mode='100644', **pin(raw)) for name, raw in sorted(own_files.items())]), 0o600)
    result = dict(schema='heptatorch.saved2090.source-generation-result.v1',
        status='PASS_REAL_ORIGINAL_PARSER_PARTITION_AND_SOURCE_POLICY',
        own_publication_files=len(own_files), complete_workflow_inputs=len(expected),
        full_source_policy=pin(jbytes(policy)), complete_module_inverse=pin(jbytes(module_inverse)),
        candidate=candidate_pin, immediate_parent=parent_pin, functions=2090, blocks=22845,
        instructions=90104, unchanged_functions=2075, changes=2, additions=13, units=38,
        original_partition_receipt=original_receipt, full_original_helpers=unchanged_helpers,
        compile_or_link_executed=False, candidate_executed=False, Torch_executed=False,
        own_cold_actual=None, own_ELF_actual=None, native_or_reference_qualification=None)
    write(BASE / 'generation-result.json', jbytes(result), 0o600)
    print(json.dumps({k: v for k, v in result.items() if k not in
                      ('full_original_helpers', 'original_partition_receipt')}, sort_keys=True))

if __name__ == '__main__':
    main()
