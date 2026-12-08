#!/usr/bin/env python3
"""Declared source-admission edits around unchanged numerical observations."""


def edit(label, before, after):
    return dict(label=label, before=before, after=after, count=1)


def recipes(originals, profile):
    result = {}
    functions, units = profile['functions'], profile['units']
    assert units == 17

    def add(path, changed, rows):
        assert path in originals and path not in result
        result[path] = dict(replacements=rows, changed_definitions=changed)

    # These profile routines already execute the complete actual cold-build
    # reader. Their original800 source proofs are now explicitly preceded by
    # the complete actual-to800 inverse, with the historical subject labelled.
    for folder, variable, proof in (
        ('numeric_predicates', 'current', 'combined_proof'),
        ('signbit', 'source', 'combined_proof'),
        ('typed_index_select', 'source', 'proof'),
        ('indexed_f32', 'source', 'view_proof'),
        ('forward_nograd', 'source', 'view_proof'),
        ('join_forward', 'source', 'view_proof'),
    ):
        before = "    " + variable + "=inputs.bind(repository/'tools/current_runtime/source/runtime.hepta')\n"
        after = (
            "    " + variable + ",actual_current_inverse=current_admission.canonical_source(inputs.bind)\n"
            "    require(actual_current_inverse['source_sha256']==built['source_sha256'],\n"
            "        'actual cold-build source precedes the separately labelled canonical800 proof')\n"
        )
        condition = proof + "['source_sha256']==built['source_sha256'] and " + proof + "['functions']==800"
        add('tests/' + folder + '/run.py', ['profile'], [
            edit('complete current-to800 source admission', before, after),
            edit('historical800 proof names its historical subject', condition,
                 proof + "['source_sha256']==actual_current_inverse['canonical_source_sha256'] and "
                 + proof + "['functions']==800"),
        ])

    for folder in ('public_f64_arithmetic', 'same_f64_arithmetic'):
        before = "    current,combined_proof=combined.restore_source(inputs.bind(ROOT/'tools/current_runtime/source/runtime.hepta'),inputs.bind)\n"
        after = (
            "    canonical,actual_current_inverse=current_admission.canonical_source(inputs.bind)\n"
            "    require(actual_current_inverse['source_sha256']==built['source_sha256'],\n"
            "        'the actual arithmetic image has its own complete source admission')\n"
            "    current,combined_proof=combined.restore_source(canonical,inputs.bind)\n"
        )
        add('tests/' + folder + '/run.py', ['source_inverse'], [
            edit('complete current source before historical arithmetic proofs', before, after),
            edit('historical indexing proof subject',
                 "combined_proof['source_sha256']==built['source_sha256'] and combined_proof['functions']==800",
                 "combined_proof['source_sha256']==actual_current_inverse['canonical_source_sha256'] and combined_proof['functions']==800"),
            edit('retain both current and historical source proofs',
                 '    return dict(combined_proof,typed_relu_predecessor_source_inverse=',
                 '    return dict(combined_proof,actual_current_source_inverse=actual_current_inverse,typed_relu_predecessor_source_inverse='),
        ])

    add('tests/f64_view/run.py', ['profile'], [
        edit('actual complete source and object census',
             "and built['functions'] == 800 and len(built['units']) == 15,",
             "and built['functions'] == " + str(functions) + " and len(built['units']) == " + str(units) + ","),
        edit('actual-to800 relation before historical view source proof',
             "    source = inputs.bind(ROOT / 'tools/current_runtime/source/runtime.hepta', SOURCE)\n",
             "    source, actual_current_inverse = current_admission.canonical_source(inputs.bind)\n"
             "    require(actual_current_inverse['source_sha256'] == SOURCE, 'the actual view build has a complete source inverse')\n"),
        edit('historical view proof explicitly retains800 identity',
             "proof['source_sha256'] == SOURCE and proof['functions'] == 800",
             "proof['source_sha256'] == actual_current_inverse['canonical_source_sha256'] and proof['functions'] == 800"),
        edit('retain actual and historical view proofs separately',
             '    return built, dict(complete_source_inverse=proof, original_domain_source_paths=route,',
             '    return built, dict(actual_current_source_inverse=actual_current_inverse, complete_source_inverse=proof, original_domain_source_paths=route,'),
    ])

    add('tests/current_runtime_f64_arithmetic_successor.py', ['Successor', 'Successor.__init__'], [
        edit('actual source admission precedes the historical F64 source chain',
             "        parent775,index_inverse=indexing.restore_source(\n"
             "            inputs.bind(self.repository/'tools/current_runtime/source/runtime.hepta'),inputs.bind)\n",
             "        canonical,current_inverse=current_admission.canonical_source(inputs.bind)\n"
             "        parent775,index_inverse=indexing.restore_source(canonical,inputs.bind)\n"),
    ])

    add('tests/current_runtime_half_addsub_successor.py', ['Successor', 'Successor.__init__'], [
        edit('the complete actual source is restored before historical FE source contracts',
             "        source = inputs.bind(self.repository / 'tools/current_runtime/source/runtime.hepta',\n                             contract['source_sha256'])\n",
             "        source, actual_current_inverse = current_admission.canonical_source(inputs.bind)\n"
             "        require(sha(source) == contract['source_sha256'], 'historical FE contract names the exactly restored800 source')\n"),
        edit('actual linked rounding support must equal the historical checked leaves',
             "        require(len(support) == unit['bytes'], 'complete actual linked HIA support unit')\n",
             "        require(len(support) == unit['bytes'], 'complete actual linked HIA support unit')\n"
             "        require(inputs.bind(Path(current_admission.profile(inputs.bind)['build_directory']) / 'rng03.hepta', unit['sha256']) == support,\n"
             "                'the actual17-object build links those exact original HIA rounding leaves')\n"),
        edit('old FE predicate pin is checked through the exact actual identity derivation',
             '        owner_raw = inputs.bind(owner_path, FE_OWNER_READER)\n',
             '        actual_owner_raw = inputs.bind(owner_path)\n'
             "        owner_raw, owner_identity_inverse = current_admission.restore_observer('tests/current_runtime_half_fe_owner.py', actual_owner_raw, inputs.bind)\n"
             "        require(sha(owner_raw) == FE_OWNER_READER, 'all original FE owner predicates are retained')\n"),
        edit('all FE owner paths bind the actual aggregate and linked rounding support',
             "        spec = importlib.util.spec_from_file_location('current_half_fe_owner', owner_path)\n",
             "        current_FE_paths = current_admission.actual_fe_owner_paths(\n"
             "            [*contract['function_identities'], *tombstone['functions'], 'half_mul_cast',\n"
             "             *[name for names in contract['pure_subtrees_without_descriptor_constructors'].values() for name in names]], inputs.bind)\n"
             "        spec = importlib.util.spec_from_file_location('current_half_fe_owner', owner_path)\n"),
        edit('the executed complete FE reader names the actual native image',
             "        require(self.fe_owner.SOURCE == sha(source)\n                and self.fe_owner.IMAGE == tombstone['native_sha256'],",
             "        require(self.fe_owner.SOURCE == actual_current_inverse['source_sha256']\n                and self.fe_owner.IMAGE == current_admission.profile(inputs.bind)['native_sha256'],"),
        edit('record actual owner-path equality and observer identity inverse',
             "            schema='heptatorch.half47.addsub42-successor.v1',\n",
             "            schema='heptatorch.half47.addsub42-successor.v1',\n"
             "            actual_current_source_inverse=actual_current_inverse, actual_FE_native_paths=current_FE_paths,\n"
             "            actual_owner_reader_inverse=owner_identity_inverse,\n"),
    ])

    add('tests/current_runtime_historical/run.py', ['qualify_bool', 'qualify_integral'], [
        edit('actual Bool cold object census', "report['cold_units']==15,", "report['cold_units']==" + str(units) + ','),
        edit('actual integral cold object census', "report['native_units']==15 and", "report['native_units']==" + str(units) + ' and'),
    ])
    return result
