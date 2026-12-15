def verify_source(parser, parent, candidate):
    contract_raw, _ = read(HERE / 'source-contract.json', FIXED[SOURCE_CONTRACT])
    inverse_raw, _ = read(HERE / 'whole-inverse.json', FIXED[SOURCE_INVERSE])
    scope_inverse_raw, _ = read(HERE.parents[2] / SAVED_INVERSE, FIXED[SAVED_INVERSE])
    contract = json.loads(contract_raw, object_pairs_hook=parser.unique_object)
    inverse = json.loads(inverse_raw, object_pairs_hook=parser.unique_object)
    scope_inverse = json.loads(scope_inverse_raw, object_pairs_hook=parser.unique_object)
    need(contract['schema'] == 'heptatorch.typed-saved-adleaf60001.source-contract.v1'
         and contract['parent'] == PARENT_PIN and contract['candidate'] == CANDIDATE_PIN
         and contract['parent_functions'] == 2115 and contract['functions'] == 2136
         and contract['changes'] == 4 and contract['added_functions'] == 21
         and contract['unchanged_functions'] == 2111 and contract['wire'] == 60001
         and contract['exact_header_rebindings'] == HEADER_REBINDING
         and all(value is None for value in contract['actual'].values()),
         'exact SavedADleaf60001 source-only contract, with all future qualification slots unfilled')
    need(pin(parent) == PARENT_PIN and pin(candidate) == CANDIDATE_PIN
         and len(parent) <= 8 << 20 and len(candidate) <= 8 << 20,
         'complete fixed immediate2115 parent and complete SavedADleaf60001 candidate bytes')
    old = parser.parse_source(parent)
    new = parser.parse_source(candidate)
    before, after = old['definitions'], new['definitions']
    old_order, new_order = list(before), list(after)
    declared = contract['changed_function_names']
    added = contract['added_function_names']
    need(len(declared) == len(set(declared)) == 4 and all(name in before for name in declared)
         and len(added) == len(set(added)) == 21
         and set(added).isdisjoint(before), 'all declared changed and added names are unique and correctly scoped')
    changed = [name for name in old_order if before[name] != after.get(name)]
    expected_changed = [name for name in old_order if name in set(declared)]
    need(changed == expected_changed == CHANGED
         and [name for name in new_order if name in before] == old_order
         and [name for name in new_order if name not in before] == added
         and new_order == [child for name in old_order
                           for child in (added + [name] if name == 'command' else [name])],
         'physical parent order, four exact replacements and twenty-one helpers inserted before command')
    need(old['functions'] == len(before) == 2115 and old['blocks'] == 23137
         and old['instructions'] == 91728 and new['functions'] == len(after) == 2136
         and new['blocks'] == contract['blocks'] == 23371
         and new['instructions'] == contract['instructions'] == 92811,
         'actual independent complete original Python parser counts for both fixed sources')
    header = parent[:parent.index(b'fn ')]
    need(header == candidate[:candidate.index(b'fn ')]
         and header + b''.join(before[name] for name in old_order) == parent
         and header + b''.join(after[name] for name in new_order) == candidate,
         'complete source coverage, original header and exact ordered function bodies')
    need(inverse['schema'] == 'heptatorch.typed-saved-adleaf60001.complete-immediate-parent-inverse.v1'
         and inverse['parent'] == PARENT_PIN and inverse['candidate'] == CANDIDATE_PIN
         and inverse['header'].encode() == header
         and inverse['original_order'] == old_order and inverse['candidate_order'] == new_order
         and [row['name'] for row in inverse['replacements']] == changed
         and [row['name'] for row in inverse['additions']] == added,
         'entire own immediate-parent inverse and complete ordered populations')
    replacements = []
    for row in inverse['replacements']:
        name = row['name']
        need(set(row) == {'name', 'before', 'after'}
             and row['before'].encode() == before[name]
             and row['after'].encode() == after[name]
             and old['signatures'][name] == new['signatures'][name],
             ('complete replaced body with unchanged public signature', name))
        replacements.append(dict(name=name, before=pin(before[name]), after=pin(after[name])))
    additions = []
    for row in inverse['additions']:
        name = row['name']
        need(set(row) == {'name', 'body'} and row['body'].encode() == after[name],
             ('complete added function body', name))
        additions.append(dict(name=name, **pin(after[name])))
    unchanged = [dict(name=name, **pin(before[name])) for name in old_order if name not in changed]
    need(len(unchanged) == 2111 and inverse['unchanged_full_functions'] == unchanged,
         'all2111 retained original functions have their full original identity')
    actual_header_changes = {}
    for name in old_order:
        need(old['signatures'][name] == new['signatures'][name]
             and before[name].split(b'\n', 1)[0] == after[name].split(b'\n', 1)[0],
             ('every complete original declaration, parameter/order, return and effects unchanged', name))
        if name not in changed:
            need(before[name] == after[name], ('every complete unchanged parent function', name))
    need({name: pin(after[name]) for name in changed + added}
         == contract['functions_full_identity'], 'all twenty-five complete changed/added function pins')
    protected = []
    for expected in contract['protected']:
        name = expected['name']
        need(name not in changed and before[name] == after[name]
             and dict(name=name, **pin(after[name])) == expected,
             ('entire retained AD, layout, Bool and historical Saved function', name))
        protected.append(expected)
    inverse_parent = header + b''.join(
        next(row['before'].encode() for row in inverse['replacements'] if row['name'] == name)
        if name in changed else after[name] for name in old_order)
    forward = header + b''.join(
        next(row['body'].encode() for row in inverse['additions'] if row['name'] == name)
        if name in added else
        next(row['after'].encode() for row in inverse['replacements'] if row['name'] == name)
        if name in changed else before[name] for name in new_order)
    need(inverse_parent == parent and forward == candidate,
         'full candidate-to-parent inverse and full parent-to-candidate forward byte equality')
    need(scope_inverse['parent'] == PARENT_PIN and scope_inverse['candidate'] == CANDIDATE_PIN
         and scope_inverse['original_order'] == old_order
         and [row['name'] for row in scope_inverse['replaced']] == PUBLISHED_REPLACEMENT_ORDER
         and set(PUBLISHED_REPLACEMENT_ORDER) == set(CHANGED)
         and [row['name'] for row in scope_inverse['added']] == added,
         'complete published60001 parent/inverse and all four replacements and21 additions')
    for row in scope_inverse['replaced']:
        need(row['before'].encode() == before[row['name']]
             and row['after'].encode() == after[row['name']], 'published complete replacement bodies')
    for row in scope_inverse['added']:
        need(row['body'].encode() == after[row['name']], 'published complete added bodies')
    retained_functions = []
    for name, retained_name in [('saved_release', 'saved_adleaf60001_previous_saved_release'),
                                ('command', 'saved_adleaf60001_previous_command')]:
        retained = after[retained_name]
        need(retained_name in added and retained.startswith(('fn '+retained_name+'(').encode())
             and retained.replace(('fn '+retained_name+'(').encode(), ('fn '+name+'(').encode(), 1) == before[name],
             ('entire original function retained under declaration-only delegate', name))
        retained_functions.append(dict(name=name, retained_as=retained_name, body=pin(retained)))
    repository = HERE.parents[2]
    registered_path = 'tools/current_runtime/typed_saved_adleaf60001_v1/compose-registered.py'
    registered = load_pinned(repository / registered_path, FIXED[registered_path],
                             'saved60001_formal_registered_source')
    registered_candidate, registered_inverse, registered_report_raw = registered.generate(repository)
    registered_report = json.loads(registered_report_raw, object_pairs_hook=parser.unique_object)
    wire_inverse_path = 'tools/current_runtime/typed_saved_adleaf60001_v1/generated-v1/whole-inverse.json'
    wire_inverse_raw, _ = read(repository / wire_inverse_path, FIXED[wire_inverse_path])
    need(registered_candidate == candidate and registered_inverse == wire_inverse_raw,
         'complete original228-to60001 inverse and generated candidate reproduced')
    need(registered_report['main'] == contract['registered_main'] == 'fa111912acc9165225b956e16284feefad056a53'
         and registered_report['source'] == CANDIDATE_PIN
         and registered_report['exact_registration']['present_opcodes'] == [60001]
         and registered_report['exact_registration']['registered_dispatcher_aliases'] == {'60001':['command']}
         and registered_report['current_main_numerical_qualification'] is False
         and registered_report['qualification_transferred_from_saved228'] is False
         and all(registered_report[k] is None for k in ('formal_parser','formal_cold_first','formal_cold_second','formal_native','formal_official_reference')),
         'complete fixed-main census/registration, exclusive wire and no transferred actual qualification')
    wire_inverse = json.loads(wire_inverse_raw, object_pairs_hook=parser.unique_object)
    old228_path = 'tools/current_runtime/typed_saved_adleaf228_v1/aggregate.hepta'
    old228_raw, _ = read(repository / old228_path, FIXED[old228_path])
    parsed228 = parser.parse_source(old228_raw);bodies228=parsed228['definitions']
    need(wire_inverse['parent'] == pin(old228_raw) and wire_inverse['candidate'] == CANDIDATE_PIN
         and wire_inverse['old_order'] == list(bodies228) and wire_inverse['new_order'] == new_order
         and len(wire_inverse['whole_functions']) == 25, 'complete same-size function-population wire inverse')
    restored=dict(after)
    for row in wire_inverse['whole_functions']:
        need(row['before'].encode() == bodies228[row['before_name']]
             and row['after'].encode() == after[row['after_name']], 'complete25 wire/namespace function inverse')
        del restored[row['after_name']]
    for row in wire_inverse['whole_functions']: restored[row['before_name']]=row['before'].encode()
    need(header + b''.join(restored[name] for name in wire_inverse['old_order']) == old228_raw,
         'whole exact original228 source recovered without inheriting its execution')
    need(contract['source_format'] == SAVED_FORMAT
         and inverse['scope_inverse'] == FIXED[SAVED_INVERSE]
         and contract['published_scope_inverse'] == FIXED[SAVED_INVERSE],
         'exact frozen SavedOriginal wire60001 source protocol and full original inverse identity')
    external_before = sorted({name.decode() for body in before.values()
                              for name in parser.CALL.findall(body)} - set(before))
    external_after = sorted({name.decode() for body in after.values()
                             for name in parser.CALL.findall(body)} - set(after))
    need(external_before == external_after == EXTERNALS,
         'the complete immediate-parent and Saved candidate share only the same nine external definitions')
    return new, dict(schema='heptatorch.typed-saved-adleaf60001.complete-source-policy.v1',
        parent=PARENT_PIN, candidate=CANDIDATE_PIN, source_contract=pin(contract_raw),
        whole_inverse=pin(inverse_raw), published_scope_inverse=pin(scope_inverse_raw),
        parent_functions=2115, functions=2136, ordered_functions=new_order,
        changed_functions=changed, added_functions=added,
        replacements=replacements, additions=additions,
        unchanged_full_functions=unchanged, protected_full_functions=protected,
        all_original_signatures_preserved=2115, unchanged_original_declaration_lines=2115,
        exact_header_rebindings=actual_header_changes, complete_parent_inverse=True,
        complete_candidate_forward=True, published_wire_whole_derivations=25, retained_original_functions=retained_functions,
        fixed_main_registration=registered_report, wire_inverse=pin(wire_inverse_raw),
        complete_previous_command_preserved=True, source_format=SAVED_FORMAT,
        external_bindings=EXTERNALS, parsed_blocks=new['blocks'],
        parsed_instructions=new['instructions'], parser_only=True,
        compiler_or_native_qualification=False)
