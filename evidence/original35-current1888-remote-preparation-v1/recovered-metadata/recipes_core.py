#!/usr/bin/env python3
"""Exact actual-build metadata and separately retained historical source proofs."""
import ast
import json


def edit(label, before, after):
    return dict(label=label, before=before, after=after, count=1)


def function(raw, name):
    rows = [node for node in ast.parse(raw).body if isinstance(node, ast.FunctionDef) and node.name == name]
    assert len(rows) == 1
    node = rows[0]
    return b''.join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno]).decode()


def qualification(original, profile):
    assert profile['units'] == len(profile['object_sha256']) == 28
    return dict(changed_definitions=['admit_build'], injection=False, replacements=[
        edit('actual portable builder location with complete two-edit inverse',
             'builder_path = ROOT / \"tools/current_runtime/build.py\"',
             'builder_path = ROOT / \"tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py\"'),
        edit('actual original builder producer basename',
             'Path(path).name == \"build.py\"',
             'Path(path).name == \"build_portable.py\"'),
        edit('explicit actual source partition manifest',
             'PROFILE_PATH = ROOT / "tools/current_runtime/source/manifest.json"',
             'PROFILE_PATH = Path(' + repr(profile['source_manifest']) + ')'),
        edit('explicit actual cold executable identity',
             'IMAGE = PROFILE["expected_native_sha256"]',
             'IMAGE = ' + repr(profile['native_sha256'])),
        edit('every actual object has its independently bound cold-build identity',
             'unit["object_sha256"] == entry["expected_object_sha256"]',
             'unit["object_sha256"] == ' + repr(dict(sorted(profile['object_sha256'].items()))) + '[name]'),
    ])


def recipes(originals, profile):
    result = {}
    n, u = profile['functions'], profile['units']
    assert u == 28

    def add(path, changed, rows):
        assert path in originals and path not in result
        result[path] = dict(replacements=rows, changed_definitions=changed)

    add('tests/qualify_current_runtime.py', ['cat_source_binding', 'same_f64_arithmetic_observer_binding',
        'half_mul_observer_binding', 'typed_relu_observer_binding', 'half_addsub_observer_binding',
        'qualify_resource7', 'runner_command'], [
        edit('actual resource path proof precedes the unchanged outer physical replay',
             "    expected_source_paths = helper.prove(inputs.bind(ROOT / 'tools/current_runtime/source/runtime.hepta', SOURCE), inputs.bind)\n",
             "    canonical, actual_current_inverse = current_admission.canonical_source(inputs.bind)\n"
             "    historical_source_paths = helper.prove(canonical, inputs.bind)\n"
             "    expected_source_paths = current_admission.resource_original_domain(inputs.bind)\n"
             "    require(expected_source_paths['canonical800_source_paths'] == historical_source_paths\n"
             "            and actual_current_inverse == report['actual_current_source_inverse'],\n"
             "            'actual successor resource paths and complete canonical800 inverse agree with the executed report')\n"),
        edit('public192 launch pins retain the complete original source subject',
             "        for filename, expected in {**public_f64_logical192.READER_FILES, **public_f64_logical192.WRAPPER_FILES}.items():\n"
             "            inputs.bind(script.parent / filename, expected)\n",
             "        for filename, expected in {**public_f64_logical192.READER_FILES, **public_f64_logical192.WRAPPER_FILES}.items():\n"
             "            current_admission.historical_bind(inputs.bind)(script.parent / filename, expected)\n"),
        edit('actual source inverse before original cat source chain',
             "    historical700, outer_proof = outer.restore_source(inputs.bind(directory / 'runtime.hepta', SOURCE), inputs.bind)\n",
             "    canonical, actual_current_inverse = current_admission.restore_canonical(inputs.bind(directory / 'runtime.hepta', SOURCE), inputs.bind)\n"
             "    historical700, outer_proof = outer.restore_source(canonical, inputs.bind)\n"),
        edit('actual complete current census with historical700 retained',
             'and FUNCTIONS == 800 and UNITS == 15 and sha(restored) == module.PARENT_SOURCE,',
             f'and FUNCTIONS == {n} and UNITS == {u} and sha(restored) == module.PARENT_SOURCE,'),
        edit('record current and historical source relations separately',
             '        functions=800, historical_functions=700, outer_source_inverse=outer_proof,',
             f'        functions={n}, historical_functions=700, actual_current_source_inverse=actual_current_inverse, outer_source_inverse=outer_proof,'),
        edit('historical mixed arithmetic observer proof reads fully restored Python source',
             '    original, proof = observer.restore_observers(inputs.bind)\n',
             '    original, proof = observer.restore_observers(current_admission.historical_bind(inputs.bind))\n'
             "    proof = dict(proof, explicit_subject='original canonical800 observer source only', current_derivation_inputs_bound=True)\n"),
        edit('historical multiplication observer proof retains its exact old bytes',
             '    original, proof = module.restore_mul_runner(inputs.bind(ROOT / module.PATH), inputs.bind)\n',
             '    original, proof = module.restore_mul_runner(current_admission.historical_bind(inputs.bind)(ROOT / module.PATH), current_admission.historical_bind(inputs.bind))\n'
             "    proof = dict(proof, explicit_subject='original canonical800 observer source only', current_derivation_inputs_bound=True)\n"),
        edit('historical typed-ReLU observer proof has an explicit original subject',
             '    parents, proof = observer.restore_observers(inputs.bind)\n',
             '    parents, proof = observer.restore_observers(current_admission.historical_bind(inputs.bind))\n'
             "    proof = dict(proof, explicit_subject='original canonical800 observer source only', current_derivation_inputs_bound=True)\n"),
        edit('historical FE observer proof retains all old inputs as a separate subject',
             '    parents, proof = module.restore_observers(inputs.bind)\n',
             '    parents, proof = module.restore_observers(current_admission.historical_bind(inputs.bind))\n'
             "    proof = dict(proof, explicit_subject='original canonical800 observer source only', current_derivation_inputs_bound=True)\n"),
    ])

    add('tests/sum_f32_review/fusion_support.py', ['source_inverse'], [
        edit('actual profile source and all native objects',
             'sha(source) == profile.SOURCE and profile.FUNCTIONS == 800 and profile.UNITS == 15,',
             f'sha(source) == profile.SOURCE and profile.FUNCTIONS == {n} and profile.UNITS == {u},'),
        edit('current-to800 inverse before historical logical fusion',
             '    historical700, outer_proof = outer.restore_source(source, inputs.bind)\n',
             '    canonical, actual_current_inverse = current_admission.restore_canonical(source, inputs.bind)\n'
             '    historical700, outer_proof = outer.restore_source(canonical, inputs.bind)\n'),
        edit('actual source count and explicit canonical inverse in result',
             '        actual_functions=800, historical_functions=700, historical_count_binding_separated=True,',
             f'        actual_functions={n}, historical_functions=700, actual_current_source_inverse=actual_current_inverse, historical_count_binding_separated=True,'),
    ])

    add('tests/current_runtime_admission.py', ['qualify_f32'], [
        edit('current-to800 relation before historical physical F32 proof',
             "    historical700, outer_proof = outer.restore_source(inputs.bind(Path(build) / 'runtime.hepta', SOURCE), inputs.bind)\n",
             "    canonical, actual_current_inverse = current_admission.restore_canonical(inputs.bind(Path(build) / 'runtime.hepta', SOURCE), inputs.bind)\n"
             "    historical700, outer_proof = outer.restore_source(canonical, inputs.bind)\n"),
        edit('actual source census distinct from historical700',
             '    require(FUNCTIONS == 800 and UNITS == 15 and sha(historical700) == cat.SOURCE == outer.PARENT_SOURCE,',
             f'    require(FUNCTIONS == {n} and UNITS == {u} and sha(historical700) == cat.SOURCE == outer.PARENT_SOURCE,'),
        edit('read back the exact actual-to800 relation and current count',
             "            and cat_transition['actual_functions'] == 800 and cat_transition['historical_functions'] == 700\n",
             f"            and cat_transition['actual_functions'] == {n} and cat_transition['historical_functions'] == 700\n"
             "            and cat_transition['actual_current_source_inverse'] == actual_current_inverse\n"),
    ])

    path = 'tests/current_runtime_f64_fixtures.py'
    before = function(originals[path], 'bind_shared_admission')
    after = '''def bind_shared_admission(repository, inputs, predecessor):
    require(predecessor == FROZEN_SHARED_ADMISSION,
            'original bridge must name the exact frozen qualification helper')
    path = repository / 'tools/current_runtime/qualification.py'
    raw = inputs.bind(path, CURRENT_SHARED_ADMISSION)
    canonical, metadata_inverse = current_admission.restore_observer(
        'tools/current_runtime/qualification.py', raw, inputs.bind)
    require(sha(canonical) == 'f4be6d41c29659c3132f1f64014ad9d8ebcf612db3a9cb556ee5ddd178a540b6'
            and canonical.count(_ADMITTED_CURRENT_LOAD) == 1 and _ADMITTED_OLD_LOAD not in canonical,
            'the original canonical800 shared reader is restored before its older loader proof')
    restored = canonical.replace(_ADMITTED_CURRENT_LOAD, _ADMITTED_OLD_LOAD, 1)
    require(sha(restored) == predecessor and restored.count(_ADMITTED_OLD_LOAD) == 1
            and restored.replace(_ADMITTED_OLD_LOAD, _ADMITTED_CURRENT_LOAD, 1) == canonical,
            'the entire original builder-loading inverse remains exact')
    return path, raw, dict(frozen_sha256=predecessor, executed_sha256=CURRENT_SHARED_ADMISSION,
        exact_round_trip=True, altered_only_builder_loading=False,
        actual_profile_metadata_inverse=metadata_inverse,
        canonical800_loader_inverse=dict(executed_sha256=sha(canonical),
            frozen_sha256=predecessor, exact_round_trip=True, altered_only_builder_loading=True))'''
    rows = [
        edit('actual shared reader metadata inverse precedes unchanged loader proof', before, after),
        edit('actual partition manifest identity',
             "CURRENT_PARTITION = 'a5cf09f191db4887b4452001e0b72e75fffb2147f2476544cc3be49d8ffa2c85'",
             'CURRENT_PARTITION = ' + repr(profile['manifest_sha256'])),
        edit('derived actual strict build reader identity',
             "CURRENT_SHARED_ADMISSION = 'f4be6d41c29659c3132f1f64014ad9d8ebcf612db3a9cb556ee5ddd178a540b6'",
             'CURRENT_SHARED_ADMISSION = ' + repr(profile['derived_qualification_sha256'])),
        edit('actual manifest physical input',
             "            manifest_raw = inputs.bind(repository / 'tools/current_runtime/source/manifest.json', CURRENT_PARTITION)\n",
             "            manifest_raw = inputs.bind(Path(current_admission.profile(inputs.bind)['source_manifest']), CURRENT_PARTITION)\n"),
        edit('actual manifest function inventory', "and planned['runtime']['functions'] == 800", f"and planned['runtime']['functions'] == {n}"),
        edit('actual image independently bound to build rather than absent manifest expectation',
             "and planned['expected_native_sha256'] == CURRENT_IMAGE", "and current_admission.profile(inputs.bind)['native_sha256'] == CURRENT_IMAGE"),
        edit('actual manifest unit inventory', "and len(planned['units']) == 15,", f"and len(planned['units']) == {u},"),
        edit('complete current source inverse before original Half/F64 chain',
             "            source = inputs.bind(repository / 'tools/current_runtime/source/runtime.hepta', CURRENT_SOURCE)\n",
             "            source, actual_current_inverse = current_admission.canonical_source(inputs.bind)\n"
             "            require(actual_current_inverse['source_sha256'] == CURRENT_SOURCE, 'the complete actual source precedes historical736 proofs')\n"),
        edit('actual admitted shared profile census',
             'and profile.FUNCTIONS == 800 and profile.UNITS == 15,',
             f'and profile.FUNCTIONS == {n} and profile.UNITS == {u},'),
        edit('actual Half/F64 source-admission report',
             '                source_sha256=CURRENT_SOURCE, native_sha256=CURRENT_IMAGE, functions=800, units=15,\n                predicate_source_inverse=predicate_proof,',
             f'                source_sha256=CURRENT_SOURCE, native_sha256=CURRENT_IMAGE, functions={n}, units={u},\n                actual_current_source_inverse=actual_current_inverse,\n                predicate_source_inverse=predicate_proof,'),
        edit('actual owner function inventory', 'original_function_count=736, current_function_count=800,', f'original_function_count=736, current_function_count={n},'),
        edit('actual F64 wrapper source-admission report',
             '                    source_sha256=CURRENT_SOURCE, native_sha256=CURRENT_IMAGE, functions=800, units=15,',
             f'                    source_sha256=CURRENT_SOURCE, native_sha256=CURRENT_IMAGE, functions={n}, units={u},'),
        edit('every actual cold input, compiler and linker is required',
             "            require(len(physical) == 73 and built['functions'] == 800\n                    and len(built['units']) == 15 and len(built['processes']) == 16,",
             f"            require(len(physical) == {4*u+13} and built['functions'] == {n}\n                    and len(built['units']) == {u} and len(built['processes']) == {u+1},"),
        edit('actual physical cold-input description', "'all73 current physical inputs,15 fresh compilers and1 linker'", f"'all{4*u+13} current physical inputs,{u} fresh compilers and1 linker'"),
        edit('actual cold-admission counts in result',
             'build_sha256=report_sha, functions=800, units=15, physical_inputs=73, files=physical,\n                compiler_processes=15, linker_processes=1,',
             f'build_sha256=report_sha, functions={n}, units={u}, physical_inputs={4*u+13}, files=physical,\n                compiler_processes={u}, linker_processes=1,'),
        edit('original owner has no successor count literal', "and b'functions == 800' not in original_owner,", f"and b'functions == {n}' not in original_owner,"),
        edit('derive exact two owner profile guards for actual image',
             "after_guard = before_guard.replace(b'functions == 736', b'functions == 800')",
             f"after_guard = before_guard.replace(b'functions == 736', b'functions == {n}')"),
        edit('bind actual image and complete owner function inventory',
             'owner.bind_profile(CURRENT_SOURCE, CURRENT_IMAGE, 800)', f'owner.bind_profile(CURRENT_SOURCE, CURRENT_IMAGE, {n})'),
    ]
    prefix = 'current_adapter_type.CurrentAdapter'
    add(path, ['bind_shared_admission', 'current_adapter_type', prefix,
               prefix + '.candidate_admission', prefix + '.cold_admission', prefix + '.make_owner'], rows)
    return result
