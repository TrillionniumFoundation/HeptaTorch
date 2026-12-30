def template():
    F = helper()
    before = (O / 'CURRENT_MACHINE_READBACK.py').read_bytes()
    original = (O / 'ORIGINAL_MACHINE_READBACK.py').read_bytes()
    adaptation = F.parse((O / 'MACHINE_ADAPTATION.json').read_bytes())
    need(pin(before) == dict(bytes=57701, sha256='0657420361a5cb3efca52c86d73458dea899f7c10ae191c70070206c4d1d1755'),
         'complete genuinely executed unified machine parent')
    need(len(adaptation['replacements']) == 102, 'all102 complete earlier machine adaptations')
    F.replay_adaptation(original, before, adaptation)
    cold_raw = (C / 'REQUEST.ready.json').read_bytes()
    cold_launch_raw = (C / 'LAUNCH.ready.json').read_bytes()
    cold, cold_launch = F.parse(cold_raw), F.parse(cold_launch_raw)
    need(pin(cold_raw) == dict(bytes=9663, sha256='1880a5e289a622ac6f4d7c1a4801e9c756842a98c2c23ff083b75b3f8f559a9b')
         and cold_launch['stdin'].encode() == cold_raw,
         'whole frozen logical_not cold request and exact launch')
    need(cold['schema'] == 'r54.logical-not.complete110.supervised-original65-request.v1'
         and cold['resource'] == dict(timeout_seconds=600, memory_max_bytes=4294967296)
         and cold['expected_source_counts'] == dict(functions=4470, blocks=44363, instructions=211338,
                                                   external_calls=26479, unit_count=64)
         and not ({'prior_build', 'prior_native', 'previous_page_stack'} & set(cold)),
         'new complete HIA source has its own actual65 and no inherited old-object equality')
    current, steps = before, []

    def change(a, b, label):
        nonlocal current
        a = a.encode() if isinstance(a, str) else a
        b = b.encode() if isinstance(b, str) else b
        current, edit = F.replacement(current, a, b, label)
        steps.append(edit)

    def line(prefix, new, label):
        rows = [r for r in current.splitlines(keepends=True) if r.startswith(prefix.encode())]
        need(len(rows) == 1, 'one whole fixed line: ' + prefix)
        change(rows[0], new, label)

    change('Read genuine unified110 source/object bytes and decode every original64 machine frame.',
           'Read fresh logical_not110 source/object bytes and decode every original64 machine frame.',
           'explicit new HIA candidate requires genuine fresh65 and full64 machine replay')
    line('CURRENT_NATIVE = ', 'CURRENT_NATIVE = None\n', 'new logical_not native remains unbound')
    line('SMALLINT_COLD_REQUEST = ',
         'SMALLINT_COLD_REQUEST = parse(' + repr(json.dumps(cold, separators=(',', ':'))) + ')\n',
         'entire frozen new-source original65 request')
    line('SMALLINT_COLD_REQUEST_PIN = ', 'SMALLINT_COLD_REQUEST_PIN = ' + repr(pin(cold_raw)) + '\n',
         'whole exact new-source cold request identity')
    authority_start = current.index(b'def verify_page_stack_authority(Q, CR, J, I):\n')
    authority_end = current.index(b'def verify_unified_page_stack_bytes(Q, CR, J, objects, link, image):\n')
    old_authority = current[authority_start:authority_end]
    authority_prefix = old_authority[:old_authority.index(b'    previous_build = parse(read(request["prior_build"]))\n')]
    authority_prefix = authority_prefix.replace(
        b"{'bytes': 27481, 'sha256': 'eed5e48eea3d8bb5e6ebfb7c0457190186f4338eab0c32a783ef84adce11d84a'}",
        repr(F.ident(cold['tool_authority_module'])).encode(), 1)
    fresh_authority = authority_prefix + b'''    image = read(Q["native"])
    image_relation = TB.fresh_image_stack(read, request, image,
                                         J["stack"]["maximum_path_bytes"], J["stack"]["required_stack_bytes"])
    expected_image_relation = {"path": request["output"] + "/COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json",
                               **pin(encode(image_relation))}
    need(CR["complete_current_image_startup_stack"] == expected_image_relation
         and read(expected_image_relation) == encode(image_relation)
         and CR["actual_reserved_usable_stack_bytes"] == image_relation["reserved_usable_bytes"]
         and CR["original_24MiB_test_unchanged"] is True
         and CR["old_object_equality_required"] is False
         and CR["old_native_equality_required"] is False
         and CR["prior_native_execution_qualification_inherited"] is False
         and CR["complete64_machine_replay_required"] is True,
         "whole fresh image startup matches the actual HIA linker; full64 decoding remains required")
    return {"schema": "r54.logical-not.machine-complete-tool-builder-image-authority.v1",
            "actual_linker_authority": expected_authority, "actual_builder_relation": expected_relation,
            "whole_image_relation": expected_image_relation, "whole_image": image_relation,
            "old_object_equality_required": False, "old_native_equality_required": False,
            "all_original_builder_algorithms_unchanged": True,
            "complete64_machine_replay_required": True,
            "original24MiB_resource_test_qualification": None, "native_executed": False}


'''
    change(old_authority, fresh_authority,
           'retain whole actual tool and builder authority; re-execute full current header instead of old-image equality')
    a = current.index(b'def verify_unified_page_stack_bytes(Q, CR, J, objects, link, image):\n')
    z = current.index(b'def verify_h_cold(Q, CR, J, I, M):\n')
    change(current[a:z], (W / 'CURRENT_IMAGE_RELATION.py').read_bytes(),
           'new HIA objects bind genuine current products and full current header after original64 decoder')
    change('CR["schema"] == "r54.unified-page-stack.supervised-original65-build.v1"',
           'CR["schema"] == "r54.logical-not.supervised-original65-build.v1"', 'new genuine cold schema')
    change('"all6_source_changes_and104_unchanged_checked", "all2_function_changes_replayed",\n'
           '                "original65_child_argv_cwd_env_runtime_observed", "new_native_identity_observed",\n'
           '                "all82_physical_members_byte_identical", "unified_matching_client_changed_and109_unchanged",\n'
           '                "fresh64_objects_all_byte_equal", "whole_prior_native_byte_equal"):',
           '"all3_source_changes_and107_unchanged_checked", "all2_logical_not_function_changes_replayed",\n'
           '                "original65_child_argv_cwd_env_runtime_observed", "new_native_identity_observed",\n'
           '                "all28_client_members_byte_identical", "complete64_machine_replay_required"):',
           'full new two-function three-file scope with original65 observations, never old object equality')
    change('CR["changed_client_files"] == 2 and CR["unchanged_client_files"] == 26\n'
           '         and CR["all64_imported_call_occurrences"] == 26477',
           'CR["changed_client_files"] == 0 and CR["unchanged_client_files"] == 28\n'
           '         and CR["all64_imported_call_occurrences"] == 26479',
           'all28 clients unchanged and exact new complete imported-call census')
    change("{'bytes': 13782, 'sha256': '9acc460256f681b1eb27676928c5a643a40b2542192addb9fdddaf9d77a52cf2'}",
           repr(F.ident(cold['controller'])), 'whole current original65 controller')
    change("'r54-unified-page-stack-supervised-original65-v1'", repr(cold_launch['idempotency_key']),
           'one exact new logical_not cold job')
    change('request["schema"] == "r54.unified-page-stack.complete110.supervised-original65-request.v1"',
           'request["schema"] == "r54.logical-not.complete110.supervised-original65-request.v1"',
           'complete new cold request schema')
    change('len(adaptation["edits"]) == 36, "entire original supervised65 and thirty-six exact adaptations"',
           'len(adaptation["edits"]) == 50, "entire original supervised65 and fifty exact adaptations"',
           'all36 previous and14 new full controller edits')
    change("{'bytes': 22110, 'sha256': 'd568377db8819a2225306d528ffcf8e9d6bffbf7d3c1d80a21f88069ac12877f'}",
           repr(F.ident(cold['source_binding'])), 'whole original two layers plus full current logical_not source relation')
    change('schema="r54.unified-page-stack.supervised65.complete-input-binding.v1"',
           'schema="r54.logical-not.supervised65.complete-input-binding.v1"', 'new complete current input-binding scope')
    change('"all366 whole inputs and1316 ordered binding reads equal original65 actual bytes"',
           '"all493 whole inputs and2168 ordered binding reads equal original65 actual bytes"',
           'retain all three source endpoints and all actual read roles')
    change('len(prepared["watched_inputs"]) == 366 and len(prepared["ordered_readback"]) == 1316',
           'len(prepared["watched_inputs"]) == 493 and len(prepared["ordered_readback"]) == 2168',
           'exact independently tested full three-layer source population')
    change('    unified_relation = prepared["source_relation"]\n',
           '    unified_preparation = {"path": str(source_root / "COMPLETE_UNIFIED_PARENT_PREPARATION.json"),\n'
           '                           **pin(encode(prepared["unified_parent_actual_preparation"]))}\n'
           '    need(CR["complete_unified_parent_actual_preparation"] == unified_preparation\n'
           '         and read(unified_preparation) == encode(prepared["unified_parent_actual_preparation"]),\n'
           '         "entire actual unified parent preparation remains independently present")\n'
           '    logical_relation = prepared["source_relation"]\n'
           '    need(logical_relation["current_summary"] == checked_summary\n'
           '         and logical_relation["all107_unchanged"] is True\n'
           '         and logical_relation["all28_client_bytes_identical"] is True\n'
           '         and logical_relation["changed_source_files"] == 3\n'
           '         and logical_relation["changed_functions"] == 2\n'
           '         and len(logical_relation["complete110_relations"]) == 110\n'
           '         and logical_relation["prior_object_equality_required"] is False\n'
           '         and logical_relation["prior_native_qualification_inherited"] is False,\n'
           '         "entire new logical_not source relation and no prior object or native admission")\n'
           '    unified_relation = logical_relation["parent_source_relation"]\n',
           'independently retain actual unified parent and complete new three-file HIA relation')
    change('unified_relation["numeric_parent_source_relation"]["current_summary"] == checked_summary',
           'unified_relation["numeric_parent_source_relation"]["current_summary"]\n'
           '             == logical_relation["logical_not_source_relation"]["original_summary"]',
           'old parent count relation remains explicit and distinct from changed current HIA counts')
    change('    page_stack_authority = verify_page_stack_authority(Q, CR, J, I)\n',
           '    source_inverse["historical_population_fields_describe_numeric_parent"] = True\n'
           '    source_inverse["complete_logical_not110_relation"] = {\n'
           '        "unified_parent_actual_preparation": unified_preparation,\n'
           '        "all115_actual_preparation_inputs_rechecked": True,\n'
           '        "all345_actual_preparation_reads_rechecked": True,\n'
           '        "all121_current_derived_outputs_rechecked": True,\n'
           '        "all110_current_and_parent_bytes_checked": True,\n'
           '        "three_HIA_files_changed_and107_unchanged": True,\n'
           '        "two_complete_function_edits_replayed": True,\n'
           '        "all28_clients_unchanged": True,\n'
           '        "prior_SOURCE_or_native_qualification_inherited": False}\n'
           '    page_stack_authority = verify_page_stack_authority(Q, CR, J, I)\n',
           'retain complete historical fields and explicitly add the current HIA source facts')
    change('"changed_files": 6, "unchanged_files": 104, "changed_client_files": 2,\n'
           '            "unchanged_client_files": 26, "full_source_inverse": source_inverse,',
           '"changed_files": 3, "unchanged_files": 107, "changed_client_files": 0,\n'
           '            "unchanged_client_files": 28, "full_source_inverse": source_inverse,',
           'current fresh-source report counts, with both old layers independently retained')
    change('    proof["unified_fresh65_byte_relation"] = verify_unified_page_stack_bytes(\n',
           '    proof["logical_not_fresh65_product_relation"] = verify_logical_not_complete_products(\n',
           'whole current product/startup relation after unchanged complete64 decoder')
    change('unified_fresh65_byte_relation=proof["unified_fresh65_byte_relation"],',
           'logical_not_fresh65_product_relation=proof["logical_not_fresh65_product_relation"],',
           'publish actual current relation without an old-byte equality claim')
    for suffix in ('all64-diagnostic-machine-readback', 'all64-diagnostic-machine-request',
                   'complete64-decoded-machine-stack'):
        change('r54.unified-page-stack.h-original65-' + suffix + '.v1',
               'r54.logical-not.h-original65-' + suffix + '.v1', 'explicit current ' + suffix)
    ast.parse(current)
    compile(current, 'LOGICAL_NOT_MACHINE_TEMPLATE.unbound.py', 'exec', dont_inherit=True, optimize=0)
    direct = F.source_inverse(before, current, steps, 'r54.logical-not.machine-current-target-whole-inverse.v1')
    cumulative = copy.deepcopy(adaptation)
    cumulative['after'] = pin(current)
    cumulative['replacements'] += [{k: e[k] for k in ('before_utf8', 'after_utf8')} for e in steps]
    F.replay_adaptation(original, current, cumulative)
    need(b'previous_build = parse(read(request["prior_build"]))' not in current
         and b'TB.identical_page_stack_products(' not in current
         and b'TB.image_transition(' not in current,
         'no incompatible old-object or old-image equality route in the new machine controller')
    return dict(original=original, before=before, template=current, direct=direct,
                adaptation=cumulative, cold=cold, cold_raw=cold_raw,
                cold_launch=cold_launch, cold_launch_raw=cold_launch_raw)
