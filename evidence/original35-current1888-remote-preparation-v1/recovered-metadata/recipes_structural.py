#!/usr/bin/env python3
"""Declared structural admission changes; original numeric and owner checks remain.

The runtime hooks for command routes prove actual HIA paths.  They must never
return a historical source proof as if it described the executing successor.
"""
import ast


CANONICAL_SOURCE = 'aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c'
CANONICAL_IMAGE = '083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5'
REQUIRED_RUNTIME_HOOKS = ('original_command_route', 'resource_original_domain')


def edit(label, before, after):
    assert before and before != after
    return dict(label=label, before=before, after=after, count=1)


def definition(raw, name):
    nodes = ast.parse(raw).body
    parts = name.split('.')
    node = None
    for part in parts:
        found = [x for x in nodes if isinstance(x, (ast.FunctionDef, ast.ClassDef)) and x.name == part]
        assert len(found) == 1, name
        node = found[0]
        nodes = node.body
    start = min([node.lineno, *[x.lineno for x in node.decorator_list]])
    return b''.join(raw.splitlines(keepends=True)[start - 1:node.end_lineno]).decode()


def function_edit(original, name, changes, label=None):
    before = definition(original, name)
    after = before
    for old, new, count in changes:
        assert old != new and after.count(old) == count, (name, old, after.count(old), count)
        after = after.replace(old, new, count)
    return edit(label or ('explicit current metadata and source relation in ' + name), before, after)


def recipes(originals, profile):
    result = {}
    n, u = profile['functions'], profile['units']
    assert type(n) is int and n == 1466 and u == 28

    def add(path, changed, rows, injection=True):
        assert path in originals and path not in result
        result[path] = dict(replacements=rows, changed_definitions=changed, injection=injection)

    # Live32 derives its own frozen old runner.  Only the actual census on the
    # right side changes; all original guard expressions remain inverse inputs.
    path = 'tests/current_runtime_live32.py'
    add(path, ['inventory_edits'], [function_edit(originals[path], 'inventory_edits', [
        ("require(FUNCTIONS==800 and UNITS==15,'this reviewed owner requires canonical current800/15')",
         f"require(FUNCTIONS=={n} and UNITS=={u},'the explicit actual current profile is required')", 1),
        ('"built[\'units_planned\'] == 15"', f'"built[\'units_planned\'] == {u}"', 1),
        ('"len(units) == len(manifest[\'units\']) == 15"', f'"len(units) == len(manifest[\'units\']) == {u}"', 1),
        ("'len(processes) == 16'", f"'len(processes) == {u + 1}'", 1),
        ('"len({u[\'name\'] for u in units}) == 15"', f'"len({{u[\'name\'] for u in units}}) == {u}"', 1),
        ('"struct.pack(\'<3Q\', 15, 4, 0)"', f'"struct.pack(\'<3Q\', {u}, 4, 0)"', 1),
        ('"\'units\': 15,"', f'"\'units\': {u},"', 1),
        ('"\'compiler_processes\': 15"', f'"\'compiler_processes\': {u}"', 1),
    ])], injection=False)

    # Generator source fixtures retain the complete712 and736 reconstruction.
    # The current manifest is a separate explicitly bound physical input.
    path = 'tests/current_runtime_generator_binding.py'
    current = function_edit(originals[path], 'current_source', [
        ("    source = repository / 'tools/current_runtime/source'\n"
         "    manifest_raw = read(source / 'manifest.json', inputs, MANIFEST)\n",
         "    bind = lambda path, expected=None: read(path, inputs, expected)\n"
         "    actual = current_admission.profile(bind)\n"
         "    source = Path(actual['source_manifest']).parent\n"
         "    manifest_raw = read(Path(actual['source_manifest']), inputs, actual['manifest_sha256'])\n", 1),
        ("manifest['runtime']['functions'] == 800", f"manifest['runtime']['functions'] == {n}", 1),
        ("manifest['expected_native_sha256'] == IMAGE", "actual['native_sha256'] == IMAGE", 1),
        ("len(names) == len(set(names)) == 15", f"len(names) == len(set(names)) == {u}", 1),
        ("summary['functions'] == 800", f"summary['functions'] == {n}", 1),
        ("summary['complete_core_bodies_matched'] == 800 and summary['units_planned'] == 15",
         f"summary['complete_core_bodies_matched'] == {n} and summary['units_planned'] == {u}", 1),
        ("'exact physical775/15 source and executable profile'", "'explicit actual complete source and executable profile'", 1),
        ("'every physical775 body and all fifteen source partitions'", "'every actual body and all explicitly bound source partitions'", 1),
    ])
    parent = function_edit(originals[path], 'parent_source_files', [
        ("    runtime, units, summary, manifest_raw = current_source(repository, inputs)\n",
         "    runtime, units, summary, manifest_raw = current_source(repository, inputs)\n"
         "    actual_runtime = runtime\n"
         "    runtime, actual_current_inverse = current_admission.restore_canonical(\n"
         "        runtime, lambda path, expected=None: read(path, inputs, expected))\n", 1),
        ("index_inverse['source_sha256'] == SOURCE and index_inverse['functions'] == 800",
         "index_inverse['source_sha256'] == actual_current_inverse['canonical_source_sha256'] and index_inverse['functions'] == 800", 1),
        ("    cg = witness['generator_functions']\n",
         "    cg = witness['generator_functions']\n"
         "    actual_generator_bodies = current_admission.unchanged_native_functions(\n"
         "        cg, lambda path, expected=None: read(path, inputs, expected))\n", 1),
        ("        physical_functions=800, physical_units=15, parent_source_sha256=PARENT_SOURCE,",
         f"        physical_functions={n}, physical_units={u}, parent_source_sha256=PARENT_SOURCE,\n"
         "        actual_current_source_inverse=actual_current_inverse,\n"
         "        unchanged_actual_generator_bodies=actual_generator_bodies,\n"
         "        historical_source_proof_subject='canonical800 and its earlier source ancestors',", 1),
    ])
    binding = function_edit(originals[path], 'bind_current', [
        ("    qualification = loaded(path, read(path, inputs, QUALIFICATION), 'generator131_current736_qualification')\n",
         "    qualification_raw = read(path, inputs)\n"
         "    historical_reader, reader_inverse = current_admission.restore_observer(\n"
         "        'tools/current_runtime/qualification.py', qualification_raw, inputs.bind)\n"
         "    need(sha(historical_reader) == QUALIFICATION, 'exact historical build reader inverse')\n"
         "    qualification = loaded(path, qualification_raw, 'generator131_actual_current_qualification')\n", 1),
        ("== (SOURCE, IMAGE, 800, 15), 'shared admission has the exact physical775 profile'",
         f"== (SOURCE, IMAGE, {n}, {u}), 'shared admission has the exact actual current profile'", 1),
    ])
    add(path, ['current_source', 'parent_source_files', 'bind_current'], [current, parent, binding])

    # The frozen740 portable Generator package is fully reconstructed and its
    # existing source inverse checks remain.  Only actual profile metadata and
    # object inventory on the successor side differ.
    path = 'tests/current_runtime_generator_fixtures.py'
    changes = [
        ("    changes = {}\n    identities = (\n",
         "    changes = {}\n"
         "    bind = lambda path, expected=None: read(path, expected, inputs)\n"
         "    actual_profile = current_admission.profile(bind)\n"
         "    binding_path = Path(__file__).resolve().with_name('current_runtime_generator_binding.py')\n"
         "    binding_raw = bind(binding_path)\n"
         "    historical_binding, binding_inverse = current_admission.restore_observer(\n"
         "        'tests/current_runtime_generator_binding.py', binding_raw, bind)\n"
         "    require(sha(historical_binding) == CURRENT_BINDING, 'complete original Generator binding restored')\n"
         "    actual_binding_sha = sha(binding_raw)\n"
         "    identities = (\n", 1),
        ("('e6eca58702d42be6dedae69a402d829c60444f2f4d4283b33cf4fc0ccfe34961', CURRENT_MANIFEST)",
         "('e6eca58702d42be6dedae69a402d829c60444f2f4d4283b33cf4fc0ccfe34961', actual_profile['manifest_sha256'])", 1),
        ("('ecaf51bfb23dcd69ae03b62a2f3976fe9f5ac8b526a42ced14b566e46b2b021f', CURRENT_BINDING)",
         "('ecaf51bfb23dcd69ae03b62a2f3976fe9f5ac8b526a42ced14b566e46b2b021f', actual_binding_sha)", 1),
        ("sum(chunk.count('800') for chunk in profile_chunks[::2])", f"sum(chunk.count('{n}') for chunk in profile_chunks[::2])", 1),
        ("current.replace('740', '800')", f"current.replace('740', '{n}')", 1),
        ("dict(before='740', after='800', count=count)", f"dict(before='740', after='{n}', count=count)", 1),
        ("'current15'", f"'current{u}'", 3),
        ('after = "need(len(self.objects)==15,\'full15 actual objects required by original entry qualification\')"',
         f'after = "need(len(self.objects)=={u},\'full{u} actual objects required by original entry qualification\')"', 1),
        ('"receipt[\'units_planned\']==15"', f'"receipt[\'units_planned\']=={u}"', 1),
        ('"len(receipt[\'units\'])==15"', f'"len(receipt[\'units\'])=={u}"', 1),
        ('"struct.pack(\'<3Q\',15,4,0)"', f'"struct.pack(\'<3Q\',{u},4,0)"', 1),
        ('"\'core_functions\':800,\'units\':14,\'actual_cold_processes\':15"',
         f'"\'core_functions\':{n},\'units\':14,\'actual_cold_processes\':15"', 1),
        ('"\'core_functions\':800,\'units\':15,\'actual_cold_processes\':16"',
         f'"\'core_functions\':{n},\'units\':{u},\'actual_cold_processes\':{u+1}"', 1),
        ("schema='heptatorch.generator800-original-qualification-source.v1'",
         f"schema='heptatorch.generator{n}-original-qualification-source.v1'", 1),
        ("current_source_manifest_sha256=CURRENT_MANIFEST, current_binding_sha256=CURRENT_BINDING,",
         "current_source_manifest_sha256=actual_profile['manifest_sha256'], current_binding_sha256=actual_binding_sha,\n"
         "        canonical800_binding_source_inverse=binding_inverse,", 1),
    ]
    add(path, ['successor_qualifier'], [function_edit(originals[path], 'successor_qualifier', changes)])

    path = 'tests/current_runtime_generator131.py'
    owner = function_edit(originals[path], 'tensor_owner', [
        ("'functions == 800'", f"'functions == {n}'", 1),
        ("'generator800-dispatch-UNBOUND'", f"'generator{n}-dispatch-UNBOUND'", 1),
        ("'heptatorch.generator800-dispatch-tensor-owner.v1'", f"'heptatorch.generator{n}-dispatch-tensor-owner.v1'", 1),
        ("module.bind_profile(SOURCE, IMAGE, 800)", f"module.bind_profile(SOURCE, IMAGE, {n})", 1),
    ])
    audit = function_edit(originals[path], 'audit_generator_reports', [
        ("'heptatorch.generator800-current-native-qualification.v1'", f"'heptatorch.generator{n}-current-native-qualification.v1'", 1),
        ("'PASS_CURRENT800_GENERATOR131'", f"'PASS_CURRENT{n}_GENERATOR131'", 1),
        ("actual_current15_probe_sha256", f"actual_current{u}_probe_sha256", 2),
        ("actual_current15_reordered_image_sha256", f"actual_current{u}_reordered_image_sha256", 1),
    ])
    links_before = definition(originals[path], 'verify_current_object_links')
    links = function_edit(originals[path], 'verify_current_object_links', [
        ("len(objects) == 15, 'all fifteen actual cold objects'", f"len(objects) == {u}, 'all actual cold objects'", 1),
        ('current15', f'current{u}', links_before.count('current15')),
    ])
    add(path, ['tensor_owner', 'audit_generator_reports', 'verify_current_object_links'], [owner, audit, links], injection=False)

    # The original16 request/owner readers remain unchanged.  The current HIA
    # image is parsed before the separately labelled canonical800 source proof.
    path = 'tests/current_runtime_asstrided/common.py'
    changes = [
        ("pins['target']==dict(source_sha256=SOURCE,native_sha256=IMAGE,functions=800,units=15)",
         "pins['target']==dict(source_sha256=" + repr(CANONICAL_SOURCE) + ",native_sha256=" + repr(CANONICAL_IMAGE) + ",functions=800,units=15)", 1),
        ("        raw = inputs.bind(path, row['sha256'])\n",
         "        raw = current_admission.historical_bind(inputs.bind)(path, row['sha256'])\n", 1),
        ("(SOURCE,IMAGE,800,15)", f"(SOURCE,IMAGE,{n},{u})", 1),
        ("    view_route = view.prove_original_domain(raw, inputs.bind)\n",
         "    canonical, actual_current_inverse = current_admission.restore_canonical(raw, inputs.bind)\n"
         "    view_route = view.prove_original_domain(canonical, inputs.bind)\n"
         "    canonical_functions = {m[1].decode():m[0] for m in re.finditer(\n"
         "        rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\\(.*?^end\\n',canonical,re.M|re.S)}\n"
         "    actual_command_route = current_admission.original_command_route(inputs.bind, 'asstrided16')\n", 1),
        ("len(found)==len(functions)==800", f"len(found)==len(functions)=={n}", 1),
        ("indexing.restore_source(raw, inputs.bind)", "indexing.restore_source(canonical, inputs.bind)", 1),
        ("view_route['source_sha256'] == SOURCE", "view_route['source_sha256'] == actual_current_inverse['canonical_source_sha256']", 1),
        ("sha(functions['to_command'])", "sha(canonical_functions['to_command'])", 1),
        ("    reference_pin = pins['references'][suite]\n",
         "    unchanged_names = set(pins['original_observer_layout_functions'])\n"
         "    for rows in pins['current_owner_tag_functions'].values(): unchanged_names.update(rows)\n"
         "    unchanged_actual_bodies = current_admission.unchanged_native_functions(unchanged_names, inputs.bind)\n"
         "    reference_pin = pins['references'][suite]\n", 1),
        ("        functions=800,units=15,original_layout_functions=layout,current_tag_functions=tags,",
         f"        functions={n},units={u},original_layout_functions=layout,current_tag_functions=tags,\n"
         "        actual_current_source_inverse=actual_current_inverse,\n"
         "        unchanged_actual_body_proof=unchanged_actual_bodies, actual_original_command_route=actual_command_route,\n"
         "        historical_source_proof_subject='canonical800 and its earlier source ancestors',", 1),
    ]
    add(path, ['admit'], [function_edit(originals[path], 'admit', changes)])
    path = 'tests/current_runtime_asstrided/qualify.py'
    add(path, ['qualify_asstrided16', 'main'], [
        function_edit(originals[path], 'qualify_asstrided16', [
            ("report['functions']==800 and report['units']==15", f"report['functions']=={n} and report['units']=={u}", 1),
        ]),
        function_edit(originals[path], 'main', [
            ('functions=800,units=15,required_suites=', f'functions={n},units={u},required_suites=', 1),
        ]),
    ], injection=False)
    # This worker already delegates strict source/build admission to common.admit.
    add('tests/current_runtime_asstrided/worker.py', [], [], injection=False)

    path = 'tests/current_runtime_resources/adapter.py'
    init = function_edit(originals[path], 'Adapter.__init__', [
        ('dict(source_sha256=SOURCE, native_sha256=IMAGE,\n                functions=800, units=15)',
         'dict(source_sha256=' + repr(CANONICAL_SOURCE) + ', native_sha256=' + repr(CANONICAL_IMAGE) + ',\n                functions=800, units=15)', 1),
        ("            raw = self.bind(path, row['sha256'])\n", "            raw = current_admission.historical_bind(self.bind)(path, row['sha256'])\n", 1),
        ('== (SOURCE, IMAGE, 800, 15)', f'== (SOURCE, IMAGE, {n}, {u})', 1),
        ("len(self.hia) == 800", f"len(self.hia) == {n}", 1),
        ("        self.fusion_source_path_proof = source_helper.prove(\n            self.bind(self.build / 'runtime.hepta', SOURCE), self.bind)",
         "        canonical, self.actual_current_inverse = current_admission.restore_canonical(\n"
         "            self.bind(self.build / 'runtime.hepta', SOURCE), self.bind)\n"
         "        historical_source_paths = source_helper.prove(canonical, self.bind)\n"
         "        self.fusion_source_path_proof = current_admission.resource_original_domain(self.bind)\n"
         "        require(self.fusion_source_path_proof['canonical800_source_paths'] == historical_source_paths,\n"
         "                'the original canonical800 resource proof remains an explicit historical subject')", 1),
    ])
    admit = function_edit(originals[path], 'Adapter.admit', [("len(parsed) == 800", f"len(parsed) == {n}", 1)])
    before = definition(originals[path], 'Adapter.r4_obligation')
    begin = before.index("            if name == 'to_command':\n")
    end = before.index('            self.obligations.append(row)', begin)
    replacement = (
        "            if name == 'to_command':\n"
        "                route = self.fusion_source_path_proof['actual_original_command_route']\n"
        "                require(route['source_sha256'] == SOURCE\n"
        "                    and route['actual_entry_sha256'] == sha(parsed['entry'])\n"
        "                    and route['actual_to_command_sha256'] == sha(parsed['to_command'])\n"
        "                    and route['domain'] == 'resource7'\n"
        "                    and route['all_declared_guards_and_delegations_verified'] is True\n"
        "                    and route['historical_body_substituted_for_actual_body'] is False,\n"
        "                    'actual entry and original resource request routes require their own source proof')\n"
    )
    obligation = function_edit(originals[path], 'Adapter.r4_obligation', [
        (before[begin:end], replacement, 1),
        ("'exact actual800 body and unchanged original owner domain: '", "'exact actual body and unchanged original owner domain: '", 1),
    ])
    finish = function_edit(originals[path], 'Adapter.finish', [
        ('backing_format=\'HTOSIN02\', functions=800, units=15,', f'backing_format=\'HTOSIN02\', functions={n}, units={u},', 1),
        ('            fusion_source_path_proof=self.fusion_source_path_proof,',
         '            fusion_source_path_proof=self.fusion_source_path_proof,\n            actual_current_source_inverse=self.actual_current_inverse,', 1),
    ])
    add(path, ['Adapter', 'Adapter.__init__', 'Adapter.admit', 'Adapter.r4_obligation', 'Adapter.finish'], [init, admit, obligation, finish])

    path = 'tests/current_runtime_resources/qualify.py'
    add(path, ['main'], [function_edit(originals[path], 'main', [
        ('functions=800,units=15,required_cases=', f'functions={n},units={u},required_cases=', 1),
        ("            bind(repo/relative,row['sha256'])\n", "            current_admission.historical_bind(bind)(repo/relative,row['sha256'])\n", 1),
        ("        expected_source_paths = source_helper.prove(bind(build/'runtime.hepta',SOURCE),bind)\n",
         "        canonical, actual_current_inverse = current_admission.restore_canonical(bind(build/'runtime.hepta',SOURCE),bind)\n"
         "        historical_source_paths = source_helper.prove(canonical,bind)\n"
         "        expected_source_paths = current_admission.resource_original_domain(bind)\n"
         "        require(expected_source_paths['canonical800_source_paths'] == historical_source_paths,\n"
         "                'the complete original canonical800 source obligation is independently retained')\n"
         "        report['actual_current_source_inverse'] = actual_current_inverse\n", 1),
        ("'independent complete actual800 source path proof differs'", "'independent complete actual source path proof differs'", 1),
    ])])

    # Generate only a labelled historical source proof, then require every
    # current wrapper byte to invert to the original complete generated output.
    path = 'tests/public_f64_logical/derive736.py'
    before = definition(originals[path], 'derive')
    after = '''def derive(original, author_raw):
    require(set(original) == set(ORIGINAL_FILES), 'all six original source entities are required')
    for name, pin in ORIGINAL_FILES.items():
        require(sha(original[name]) == pin, 'complete original file changed: ' + name)
    common = current_admission.historical_module(
        'tests/public_f64_logical/common.py', 'public192_original_source_custody', current_admission.read)
    inputs = common.Inputs()
    bind = inputs.bind
    bind(Path(common.__file__), ORIGINAL_FILES['common.py'])
    canonical_author, author_inverse = current_admission.restore_observer(
        'tests/public_f64_logical/derive736.py', author_raw, bind)
    historical = current_admission.historical_module(
        'tests/public_f64_logical/derive736.py', 'public192_original_exact_source_derivation', bind)
    original_outputs, historical_proof = historical.derive(original, canonical_author)
    require(set(original_outputs) == {'run736.py', 'qualify736.py'}, 'the original complete two-wrapper output set')
    outputs, inverses = {}, {}
    for name, expected in original_outputs.items():
        actual = bind(Path(__file__).resolve().parent / name)
        restored, inverse = current_admission.restore_observer('tests/public_f64_logical/' + name, actual, bind)
        require(restored == expected, 'every original generated wrapper byte is recovered: ' + name)
        outputs[name], inverses[name] = actual, inverse
    actual = current_admission.profile(bind)
    require(actual['source_sha256'] == SOURCE and actual['native_sha256'] == IMAGE,
            'the source-only current wrapper derivation names the explicit actual profile')
    require(inputs.recheck() == [], 'all actual and historical source inputs remain unchanged')
    return outputs, dict(schema='heptatorch.public-f64-logical192.actual-wrapper-source-derivation.v1',
        source_sha256=SOURCE, native_sha256=IMAGE, functions=actual['functions'], units=actual['units'],
        historical_canonical800_source_proof=historical_proof, author_source_inverse=author_inverse,
        actual_wrapper_source_inverses=inverses, source_admission_inputs=inputs.records,
        original_six_sources_unchanged=True, original_numeric_and_owner_comparisons_unchanged=True,
        native_executed=False, Torch_executed=False, runtime_PASS_transferred=False)'''
    add(path, ['derive'], [
        edit('module-level Path for the explicitly bound admission loader', 'import hashlib\n', 'import hashlib\nfrom pathlib import Path\n'),
        edit('original source generation plus complete actual-wrapper inverses', before, after),
    ])

    path = 'tests/public_f64_logical/run736.py'
    physical = 4 * u + 13
    rows = [
        edit('actual public192 source identity', 'SOURCE_SHA = ' + repr(CANONICAL_SOURCE), 'SOURCE_SHA = ' + repr(profile['source_sha256'])),
        edit('actual public192 executable identity', 'IMAGE_SHA = ' + repr(CANONICAL_IMAGE), 'IMAGE_SHA = ' + repr(profile['native_sha256'])),
        function_edit(originals[path], 'admit', [
            ('        inputs.bind(HERE / name, expected)\n', '        current_admission.historical_bind(inputs.bind)(HERE / name, expected)\n', 1),
            ("    admission = inputs.bind(ROOT / 'tools/current_runtime/qualification.py',\n                            'f4be6d41c29659c3132f1f64014ad9d8ebcf612db3a9cb556ee5ddd178a540b6')\n",
             "    actual_admission = inputs.bind(ROOT / 'tools/current_runtime/qualification.py')\n"
             "    admission, admission_metadata_inverse = current_admission.restore_observer(\n"
             "        'tools/current_runtime/qualification.py', actual_admission, inputs.bind)\n"
             "    require(sha(admission) == 'f4be6d41c29659c3132f1f64014ad9d8ebcf612db3a9cb556ee5ddd178a540b6',\n"
             "            'complete canonical800 reader precedes its unchanged historical loader proof')\n", 1),
            ("len(cold_inputs.records) == 73, 'all 73 physical cold-build inputs are required'",
             f"len(cold_inputs.records) == {physical}, 'all {physical} physical cold-build inputs are required'", 1),
            ("built['functions'] == len(bodies) == 800 and built['units_planned'] == 15", f"built['functions'] == len(bodies) == {n} and built['units_planned'] == {u}", 1),
            ("'this reader requires the exact integrated 800-function source and image'", "'this reader requires the explicit actual complete source and image'", 1),
            ('    reference, execution = admit_reference(args, inputs)\n',
             "    canonical, actual_source_inverse = current_admission.restore_canonical(\n"
             "        inputs.bind(args.build_directory / 'runtime.hepta', SOURCE_SHA), inputs.bind)\n"
             '    reference, execution = admit_reference(args, inputs)\n', 1),
        ]),
    ]
    add(path, ['admit'], rows)
    path = 'tests/public_f64_logical/qualify736.py'
    add(path, ['read_back'], [function_edit(originals[path], 'read_back', [
        ("len(result['cold_admission_inputs']) == 73", f"len(result['cold_admission_inputs']) == {physical}", 1),
        ('native observer omitted one of the 73 physical cold-admission inputs', f'native observer omitted one of the {physical} physical cold-admission inputs', 1),
    ])], injection=False)
    # These original transforms execute only at their real original path via
    # historical_module above. Their full input and output proofs stay exact.
    add('tests/f64_view/legacy_integration.py', [], [], injection=False)

    return result
