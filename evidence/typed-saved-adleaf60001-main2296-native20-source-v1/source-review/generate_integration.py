#!/usr/bin/env python3
"""Derive a new main2296 SOURCE/dual42/original20 integration without executing the product."""
from pathlib import Path
import argparse, ast, difflib, hashlib, json, re

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    if isinstance(raw, str):
        raw = raw.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())

def jt(value):
    return json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n'

def put(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = text.encode() if isinstance(text, str) else text
    with path.open('xb') as stream:
        stream.write(raw)
    need(path.read_bytes() == raw, 'whole fresh generated body')
    return pin(raw)

def one(text, before, after, label):
    need(before != after and text.count(before) == 1, (label, 'one complete source occurrence'))
    result = text.replace(before, after)
    need(result.count(after) == 1 and result.replace(after, before) == text, (label, 'complete inverse'))
    return result

def literal_line(text, name):
    rows = [line for line in text.splitlines() if line.startswith(name + '=')]
    need(len(rows) == 1, ('one assignment', name))
    return rows[0]

def module_inverse(name, before, after):
    a, b = before.splitlines(keepends=True), after.splitlines(keepends=True)
    edits = []
    for tag, i, j, k, l in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if tag != 'equal':
            edits.append(dict(before_start=i, before_end=j, after_start=k, after_end=l,
                              before=''.join(a[i:j]), after=''.join(b[k:l])))
    forward, reverse = a[:], b[:]
    for e in reversed(edits):
        forward[e['before_start']:e['before_end']] = e['after'].splitlines(keepends=True)
        reverse[e['after_start']:e['after_end']] = e['before'].splitlines(keepends=True)
    need(''.join(forward) == after and ''.join(reverse) == before, (name, 'whole bidirectional inverse'))
    return dict(path=name, before=before, after=after, before_pin=pin(before), after_pin=pin(after),
                line_edits=edits, whole_forward_inverse=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--inputs', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    data = json.loads(args.inputs.read_bytes())
    old, native, pure, official, formal = (data[k] for k in ('parent_modules', 'native', 'pure', 'official', 'formal'))
    base = 'tools/ci/typed_saved_adleaf60001_main2296_native_v1'
    formal_base = 'tools/ci/typed_saved_adleaf60001_main2296_cold_v1'
    reference = 'tools/ci/typed_saved_adleaf228_reference_v1'
    workflow_path = '.github/workflows/typed-saved-adleaf60001-main2296-native20.yml'
    formal_workflow = '.github/workflows/typed-saved-adleaf60001-main2296-source-cold.yml'
    source = data['fixed_product']
    namespace = 'saved_adleaf60001_main2296'
    files, inverses = {}, {}
    pair = formal[formal_base + '/pair.py']
    rebind = pair
    rebind = one(rebind, rebind.splitlines()[1],
                 '"""Reproduce the complete main2296 SOURCE and dual42 pair without a new execution."""', 'read-only description')
    start, end = pair.index('def main():\n'), pair.index('    need(__debug__', pair.index('def main():\n'))
    rebind = one(rebind, pair[start:end],
        'def inspect(repository, formal_source, first, second, pair_path):\n'
        '    args = types.SimpleNamespace(repository=Path(repository), formal_source=Path(formal_source),\n'
        '                                 first=Path(first), second=Path(second), output=Path(pair_path))\n', 'read-only arguments')
    rebind = one(rebind,
        "    need(repository.resolve(strict=True) == repository and repository == HERE.parents[2],\n"
        "         'complete canonical source checkout')\n",
        '    original_pair = repository / ' + repr(formal_base + '/pair.py') + '\n'
        '    need(repository.resolve(strict=True) == repository\n'
        '         and original_pair.resolve(strict=True) == original_pair\n'
        '         and original_pair.parent.parents[2] == repository,\n'
        "         'complete canonical original source checkout')\n"
        '    original_pair_raw, _ = read(original_pair, ' + repr(pin(pair)) + ')\n', 'original pair source')
    rebind = one(rebind,
        "    need(not output.exists() and not output.is_symlink()\n"
        "         and output.parent.resolve(strict=True) == output.parent\n"
        "         and not output.is_relative_to(repository)\n"
        "         and all(not output.is_relative_to(p) for p in roots), 'fresh independent pair output')\n",
        "    need(output.resolve(strict=True) == output and not output.is_symlink()\n"
        "         and output.parent.resolve(strict=True) == output.parent\n"
        "         and not output.is_relative_to(repository)\n"
        "         and all(not output.is_relative_to(p) for p in roots), 'existing independent original pair output')\n"
        '    recorded_pair_raw, recorded_pair_identity = read(output)\n'
        '    recorded_pair = json.loads(recorded_pair_raw)\n', 'existing whole physical pair')
    rebind = one(rebind, '        observe(Path(__file__).resolve())', '        observe(original_pair)', 'same tracked pair')
    tail = pair[pair.index('        dump_new(output, result)'):]
    rebind = one(rebind, tail,
        "        need(result == recorded_pair, 'whole original formal SOURCE/dual-cold pair reproduced')\n"
        '        need(read(output) == (recorded_pair_raw, recorded_pair_identity)\n'
        '             and read(original_pair)[0] == original_pair_raw,\n'
        "             'original complete pair and original pair source remain physically unchanged')\n"
        '        return result\n'
        '    except BaseException:\n'
        '        raise\n', 'return exact original result without writing')
    files['formal_rebind.py'] = rebind
    inverses['formal_rebind-from-new-pair'] = module_inverse('formal_rebind.py', pair, rebind)

    admission = old['admission.py'].replace('saved_adleaf60001', namespace)
    admission = one(admission, literal_line(admission, 'SOURCE'), 'SOURCE=' + repr(source), 'main source identity')
    admission = one(admission, literal_line(admission, 'REBIND'), 'REBIND=' + repr(pin(rebind)), 'complete new rebinder identity')
    for before, after in (("result['functions']==2136", "result['functions']==2296"),
                          ("result['units_per_build']==39", "result['units_per_build']==42"),
                          ("result['compile_link_processes']==80", "result['compile_link_processes']==86"),
                          ("result['equal_complete_artifacts']==123", "result['equal_complete_artifacts']==132"),
                          ('formal_functions=2136,units=39', 'formal_functions=2296,units=42'),
                          ('dual_compile_link_processes=80,complete_artifacts=123', 'dual_compile_link_processes=86,complete_artifacts=132')):
        admission = one(admission, before, after, 'exact actual main profile')
    files['admission.py'] = admission

    comparison = one(data['comparison'], literal_line(data['comparison'], 'ELF_SHA'),
                     'ELF_SHA=None', 'strict comparator unbound template')
    inverses['comparison-template-from-current-main'] = module_inverse('comparison-template.py', data['comparison'], comparison)
    records = dict(schema='heptatorch.main2296.saved-adleaf60001.original20-record-sources.v1',
                   native_files=native, pure_replay=pure['replay.py'], reader_support=pure['reader_support.py'],
                   comparison=comparison, original_pure_whole_inverse=pure['whole-inverse.json'],
                   original_comparison_whole_inverse=data['comparison_inverse'],
                   original20_14316_plan_unchanged=True, all620_controls_unchanged=True,
                   current_main_protocol_body_preserved=True,
                   source_lineage=dict(native_complete_review=data['native_review'],
                       original_official9='ecc5ddcb62689a766512b398158872809d544a60',
                       exact_plan=pin(native['fixed-inputs.json']), core=pin(native['native/adleaf_core.py']),
                       protocol_proof=pin(native['current-main-protocol-proof.json']),
                       old_integration_review=data['old_integration_review'],
                       original_local_outer137_is_not_native_qualification=True,
                       no_cross_run_credit_transferred=True))
    files['original-record-sources.json'] = jt(records)
    config = dict(schema='heptatorch.' + namespace + '.original20.static-derivation-config.v1',
        source=source, original_records=pin(files['original-record-sources.json']), admission=pin(admission),
        rebind=pin(rebind), original_formal_source_root=formal_base, original_reference_root=reference,
        original_plan=pin(native['fixed-inputs.json']), original_native_core=pin(native['native/adleaf_core.py']),
        reader_support=pin(pure['reader_support.py']),
        reference_reader={k:official['reader/reference_records.py'][k] for k in ('bytes','sha256','git_blob_sha1')},
        original20_unchanged=True, all620_controls_unchanged=True,
        current_main_protocol_proof=pin(native['current-main-protocol-proof.json']),
        old228_or_noAD16_or_detached219_qualification_transferred=False,
        original2136_or_local2296_result_transferred=False)
    files['derivation-config.json'] = jt(config)
    derive = old['derive.py'].replace('saved_adleaf60001', namespace)
    derive = one(derive, literal_line(derive, 'CONFIG'), 'CONFIG=' + repr(pin(files['derivation-config.json'])), 'static config')
    parent_records = json.loads(old['original-record-sources.json'])
    for field in ('ELF','COLD'):
        derive = one(derive, literal_line(parent_records['native_files']['native/qualify.py'], field),
                     literal_line(native['native/qualify.py'], field), 'current-main original ' + field)
    for field in ('MANIFEST_SHA','ELF_SHA'):
        derive = one(derive, literal_line(parent_records['pure_replay'], field), literal_line(pure['replay.py'], field), 'current-main pure ' + field)
    derive = one(derive, literal_line(parent_records['comparison'], 'NATIVE_READER'),
                 literal_line(comparison, 'NATIVE_READER'), 'current-main native replay identity')
    derive = one(derive, 'len(files)==31', 'len(files)==34', 'complete34 sources')
    derive = one(derive, 'complete31 derived sources', 'complete34 derived sources', 'complete34 description')
    files['derive.py'] = derive

    integrated = old['integrated.py'].replace('saved_adleaf60001', namespace)
    integrated = one(integrated, literal_line(integrated, 'DERIVE'), 'DERIVE=' + repr(pin(derive)), 'actual stage generator')
    for before, after in (('functions=2136,wire=60001,units=39,compile_link_processes=80',
                           'functions=2296,wire=60001,units=42,compile_link_processes=86'),
                          ('equal_complete_artifacts=123', 'equal_complete_artifacts=132'),
                          ('whole_123_current_binding_rechecked=True', 'whole_132_current_binding_rechecked=True')):
        integrated = one(integrated, before, after, 'independent main2296 complete scope')
    files['integrated.py'] = integrated
    files['verify_sources.py'] = old['verify_sources.py'].replace('saved_adleaf60001', namespace)
    files['README.md'] = '''# Main2296 same-run SavedADleaf60001 original20 qualification

This is an independent execution entry for the complete fixed-main7fbd weight-decay2275 plus SavedADleaf60001 candidate: 2296 functions, 24620 blocks and 99869 instructions. Formal SOURCE uses the full frozen Python parser and composition. Two fresh 42-object compilations and two links run in distinct directories; the pair compares all132 artifacts as complete bytes and rechecks all86 original tool processes. The compiler, main16MiB linker, 8MiB stack, sixteen-parameter/three-result gates and all resource limits remain those of the separate formal package. The product aggregate and all original20 recipes are unchanged.

Only that run's actual complete pair activates the derived capture and readers. Read-only admission reproduces the full formal pair, including every original input and physical record, then independently reads the actual executable through EOF. The pair's native identity has exactly bytes/SHA256; the separate complete executable identity also includes Git SHA1. The stage has34 complete sources: the current-main27 bodies, the full admission and pair adapter, an external execution binding, and four pure/comparison support files. Before actual admission the ELF and cold-report slots are null. The local fa18 image and the prior outer137 record are retained only as source ancestors, never as new execution evidence.

The current-main native27 preserve the exact20 input plan,1320 frames,4220 Owner records,2670 snapshots,45390 fields,5165 directed relations and620 controls. The six old-protocol expectations remain the explicit current-main proof: old219 returns4 and old220 returns1. No protocol condition is rewritten during actual binding. Only native admission and the complete source manifest change in the execution stage. Pure changes only its actual manifest and ELF constants; all pure and strict-comparison functions retain the current-main parent bodies.

The original nine official files under tools/ci/typed_saved_adleaf228_reference_v1 remain byte-identical. Fixed official Torch and its hash-locked dependencies are installed into a complete private interpreter. All12567 installed-member checks and the original four900-second supervised custody processes remain. System Python runs SOURCE, cold builds, native supervision and all readers; only private reference Python imports Torch. The independent reference still saves and reads the raw original AD leaf, with both Saved-only phases, both release orders, actual weak-liveness observations and raw within-run identities.

The comparator checks all670 common checkpoints,2670 times17 snapshot fields,5165 directed relations times4 values,200 Saved events,80 raw public unpacks and80 original stale-Version errors. Actual leaf gradients,70 backward calls and70 public gradient accesses retain their Version, layout, data and simultaneous nodeUID/TensorImpl/Storage relations. Runtime addresses never compare numerically across implementations. No Version, stride, alias direction or identity normalization is introduced. All reference public and holder weak roles must be gone at final cleanup.

The full archive retains complete source, compiler/linker processes, cold products, native frames/Owner records, private installation and comparison bodies. A separate compact archive keeps complete original records and custody receipts while excluding only the installed bodies and tools already retained in the primary. Original --root/--include selection and upload-only retries remain. After execution, the entire source/interpreter census, private installation and full132-artifact pair are rebound again.

This source package contains no actual SOURCE/cold/native/reference/comparison success for this workflow. The independent formal SOURCE development check is distinct from future CI. Earlier2136 results, independent2296 local captures and all old228/noAD220/detached219 qualifications are not transferred. The bounded Float32 nonview rank0..4 AD-leaf domain is unchanged; general SavedVariable/autograd, nonleaf restoration, hooks, and forward AD remain outside it.
'''
    for name in ('admission.py','derive.py','integrated.py','verify_sources.py','formal_rebind.py'):
        inverses[name + '-from-original2136'] = module_inverse(name, old[name], files[name])
    files['whole-inverse.json'] = jt(dict(schema='heptatorch.main2296.original20.whole-module-inverses.v1',
        source=source, functions=2296, native_original27={k:pin(v) for k,v in native.items()},
        pure_original3={k:pin(v) for k,v in pure.items()},
        official_original9={k:{x:r[x] for x in ('bytes','sha256','git_blob_sha1')} for k,r in official.items()},
        module_inverses=inverses, original20_plan_unchanged=True,
        numerical_Owner_pure_and_comparison_bodies_preserved=True, actual_ELF=None))

    expected = dict(data['formal_inputs'])
    old_lock = json.loads(old['source-lock.json'])
    for path, row in old_lock['files'].items():
        if path.startswith(('compatibility/','tests/','tools/strict_private_reference_v1/')) or '/upstream/' in path:
            if path in expected:
                need(expected[path] == row, ('same frozen shared input', path))
            expected[path] = row
    for path, text in formal.items():
        if path in expected:
            need(expected[path] == pin(text), ('formal body identity', path))
        expected[path] = pin(text)
    for name, row in official.items():
        path = '.github/workflows/typed-saved-adleaf228-reference.yml' if name == 'workflow.yml' else reference + '/' + name
        expected[path] = {k:row[k] for k in ('bytes','sha256','git_blob_sha1')}
    for name, text in files.items():
        expected[base + '/' + name] = pin(text)
    files['source-lock.json'] = jt(dict(schema='heptatorch.' + namespace + '.native20.source-lock.v1',
        files=dict(sorted(expected.items())), files_count=len(expected), source=source,
        functions=2296, wire=60001, units=42, dual_compile_link_processes=86, full_artifacts=132,
        original_cases=20, original_plan=pin(native['fixed-inputs.json']),
        original_formal_source_master=data['formal_master'], original_native27=data['native_review'],
        original_official_master='ecc5ddcb62689a766512b398158872809d544a60',
        frozen_source_baseline=data['fixed_branch_source'], selected_main_source=data['fixed_main'],
        current_main_product_frozen=True, current_main_numerical_qualified=False,
        self_identity_bound_externally_in_workflow=True, actual_SOURCE=None, actual_first_cold=None,
        actual_second_cold=None, actual_pair=None, actual_ELF=None, actual_native20=None,
        actual_pure20=None, actual_reference20=None, actual_comparison=None))

    workflow = data['parent_workflow']
    replacements = (
        ('Typed SavedADleaf60001 original20 complete independent integration', 'Typed main2296 SavedADleaf60001 original20 complete independent integration'),
        ('typed-saved-adleaf60001-native20', 'typed-saved-adleaf60001-main2296-native20'),
        ('typed_saved_adleaf60001_native_v1', base.rsplit('/',1)[-1]),
        ('typed_saved_adleaf60001_cold_v1', formal_base.rsplit('/',1)[-1]),
        ('typed-saved-adleaf60001-source-cold.yml', formal_workflow.rsplit('/',1)[-1]),
        ('tools/current_runtime/typed_saved_adleaf60001_v1/aggregate.hepta', 'tools/current_runtime/typed_saved_adleaf60001_main7fbd_v1/aggregate.hepta'),
        ('7cbe60a7d6accecfd80b0fdd49b6c1ed0b73078a7403cf518cb3cc061f50fb25', source['sha256']),
        ('--source-bytes 6749142', '--source-bytes ' + str(source['bytes'])),
        (pin(old['source-lock.json'])['sha256'], pin(files['source-lock.json'])['sha256']),
        ('complete39-unit SOURCE', 'complete42-unit SOURCE'),
        ('First39 fresh objects', 'First42 fresh objects'),
        ('Second39 fresh objects', 'Second42 fresh objects'),
        ('complete2136 Saved source', 'complete2296 Saved source'),
        ('all123 complete physical artifacts', 'all132 complete physical artifacts'),
        ('two fresh39-object builds and complete123 comparison', 'two fresh42-object builds and complete132 comparison'),
        ('actual own60001 SOURCE', 'actual main2296 SOURCE'))
    workflow_edits = []
    for before, after in replacements:
        count = workflow.count(before)
        need(count > 0 and before != after, ('exact inherited workflow replacement', before))
        workflow = workflow.replace(before, after)
        workflow_edits.append(dict(before=before, after=after, count=count))
    complete_paths = sorted(set(expected) | {base + '/source-lock.json', workflow_path})
    start, end = workflow.index('    paths:\n'), workflow.index('\npermissions:')
    workflow = workflow[:start] + '    paths:\n' + ''.join('      - ' + p + '\n' for p in complete_paths) + workflow[end:]
    def archive_step(title, output, selected):
        return ('      - name: ' + title + '\n        if: always()\n        shell: bash\n        run: |\n'
                '          python3.12 -I -S -B tools/archive_evidence.py \\\n'
                '            --root "runner-temp=$RUNNER_TEMP" --root "workspace=$GITHUB_WORKSPACE" \\\n'
                '            --output "$RUNNER_TEMP/' + output + '" \\\n' +
                ''.join('            --include "' + name + '"' + (' \\' if i+1 < len(selected) else '') + '\n' for i,name in enumerate(selected)))
    runroot = 'typed-saved-adleaf60001-main2296-native20-ci'
    full = ['runner-temp/' + runroot, 'runner-temp/combined-ci/stage-processes'] + ['workspace/' + p for p in complete_paths]
    compact_items = ['derived','native20','pure20','comparison20','saved-reference','reference-summary',
        'sources-before.json','sources-after.json','private-copy-manifest.json','private-preparation.json',
        'support-install.json','torch-install.json','installation-after-integration.json','integrated.json',
        'source/report.json','source/source-policy.json','first/report.json','second/report.json','pair.json','capture-controls']
    compact = ['runner-temp/' + runroot + '/' + p for p in compact_items] + ['runner-temp/combined-ci/stage-processes'] + ['workspace/' + p for p in complete_paths]
    a = workflow.index('      - name: Preserve all original records and all complete source cold and private bodies\n')
    b = workflow.index('      - name: Upload complete raw evidence\n', a)
    workflow = workflow[:a] + archive_step('Preserve all original records and all complete source cold and private bodies',
        'typed-saved-adleaf60001-main2296-native20-evidence', full) + archive_step(
        'Preserve compact complete original records and exact custody without copying installed member bodies',
        'typed-saved-adleaf60001-main2296-native20-compact', compact) + workflow[b:]
    need(' --path ' not in workflow and '--include ' in workflow, 'unchanged valid archive interface')
    production = {base + '/' + name:text for name,text in files.items()}
    production[workflow_path] = workflow
    need(len(production) == 11, 'independent complete11 source package')
    for name, text in production.items():
        if name.endswith('.py'):
            compile(text, name, 'exec', dont_inherit=True, optimize=0)
        elif name.endswith('.json'):
            json.loads(text)
    all_inverses = {name:module_inverse(name, old[name], text) for name,text in files.items()}
    all_inverses['workflow'] = module_inverse(workflow_path, data['parent_workflow'], workflow)
    need(not args.output.exists(), 'fresh independent generated package')
    args.output.mkdir()
    for path, text in production.items():
        put(args.output / 'files' / path, text)
    result = dict(schema='runtime.main2296.saved-adleaf60001.original20.source-generation.v1',
        status='PASS_GENERATED_COMPLETE_SOURCES_ONLY', production={k:pin(v) for k,v in production.items()},
        source_lock_files=len(expected), exact_trigger_paths=len(complete_paths),
        formal_inputs=len(data['formal_inputs']), native_original_sources=27, pure_original_sources=3,
        official_original_sources=9, derived_sources=34, original20_plan=pin(native['fixed-inputs.json']),
        source=source, functions=2296, units=42, compile_link_processes=86, equal_artifacts=132,
        source_lock_hash_binding_cycle=False, actual_new_ELF=None, actual_formal_pair=None,
        actual_native20=None, actual_reference20=None, actual_comparison=None,
        product_executed=False, Torch_executed=False)
    put(args.output / 'generation-result.json', jt(result))
    put(args.output / 'complete-module-inverse.json', jt(all_inverses))
    put(args.output / 'workflow-selections.json', jt(dict(full=full, compact=compact, trigger_paths=complete_paths)))
    put(args.output / 'workflow-replacement-plan.json', jt(workflow_edits))
    put(args.output / 'complete-source-files.json', jt(production))
    print(jt(result), end='')

if __name__ == '__main__':
    main()
