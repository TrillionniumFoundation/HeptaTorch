"""Reversible full-file integration of actual dispatch and original R3 source joins."""
import ast
import hashlib

ADAPTER = "tests/current_runtime_resources/adapter.py"
QUALIFIER = "tests/current_runtime_resources/qualify.py"
COORDINATOR = "tests/qualify_current_runtime.py"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError("complete original resource source entries: " + message)


def definition(raw, name):
    text = raw.decode()
    nodes = [node for node in ast.walk(ast.parse(text)) if isinstance(node, ast.FunctionDef) and node.name == name]
    need(len(nodes) == 1, "one whole original definition: " + name)
    return ast.get_source_segment(text, nodes[0])


def edits(raw, changes, rewrite):
    current, rows = raw, []
    for label, before, after, count in changes:
        need(before and before != after and current.count(before.encode()) == count
             and after.encode() not in current, "complete unique source anchors: " + label)
        current = current.replace(before.encode(), after.encode(), count)
        rows.append(dict(label=label, before=before, after=after, count=count))
    old, new = rewrite.definitions(raw), rewrite.definitions(current)
    need(old.keys() == new.keys(), "every complete original definition remains")
    changed = sorted(name for name in old if old[name] != new[name])
    result, proof = rewrite.derive(raw, rows, changed)
    need(result == current and proof["whole_file_inverse_exact"], "entire original source inverse")
    return current, proof


def command_routes(raw, rewrite):
    need(sha(raw) == "75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9",
         "the complete original command reader remains the derivation subject")
    replacements = {
        "prove_routes": '''def prove_routes(source, canonical, group):
    path = HERE.parent / 'successor_image16_v1/command_route_domain.py'
    raw = path.read_bytes()
    domain = types.ModuleType('actual2831_complete_original_command_domain')
    domain.__file__ = str(path)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), domain.__dict__)
    result = domain.prove_routes(source, canonical, group)
    need(path.read_bytes() == raw, 'whole actual source-domain reader unchanged')
    return result''',
        "original_command_route": '''def original_command_route(bind, group):
    rt = runtime(bind)
    path = HERE.parent / 'successor_image16_v1/command_route_domain.py'
    raw = rt.read(path, bind=bind)
    domain = types.ModuleType('actual2831_bound_original_command_domain')
    domain.__file__ = str(path)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), domain.__dict__)
    domain.dependencies(bind)
    source = rt.actual_source(bind)
    canonical, inverse = rt.restore_canonical(source, bind)
    result = domain.prove_routes(source, canonical, group)
    result['actual_current_source_inverse'] = inverse
    return result''',
        "resource_half_audit_path": '''def resource_half_audit_path(actual, canonical, rt, bind):
    path = HERE.parent / 'successor_image16_v1/command_route_domain.py'
    raw = rt.read(path, bind=bind)
    domain = types.ModuleType('actual2831_bound_complete_resource_audit')
    domain.__file__ = str(path)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), domain.__dict__)
    return domain.resource_half_audit_path(actual, canonical, rt, bind)''',
        "resource_original_domain": '''def resource_original_domain(bind):
    rt = runtime(bind)
    path = HERE.parent / 'successor_image16_v1/command_route_domain.py'
    raw = rt.read(path, bind=bind)
    domain = types.ModuleType('actual2831_bound_complete_resource_original_domain')
    domain.__file__ = str(path)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), domain.__dict__)
    return domain.resource_original_domain(rt, bind)''',
    }
    return edits(raw, [("explicit actual complete source domain: " + name,
                        definition(raw, name), after, 1) for name,after in replacements.items()], rewrite)


def adapter(raw, rewrite):
    original_driver = definition(raw, "r3_driver")
    old_call = 'resource7_budget_proof(functions,budget,c,state,nodes)'
    new_call = 'resource7_budget_proof(functions,budget,c,state,nodes,snap)'
    need(original_driver.count(old_call) == 2 and new_call not in original_driver,
         "the sole recipe hook and its independent full recipe inverse")
    current_driver = original_driver.replace(old_call, new_call, 2)
    old = definition(raw, "r3_budget_proof")
    new = '''def r3_budget_proof(self, parsed, budget, case, state, nodes, snapshot):
        require(sha(state.raw) == snapshot['full_sha256'] and len(state.raw) == snapshot['length'],
                'the complete original bounded-OOM mark and source-loop state are identical')
        actual = self.bind(self.build / 'runtime.hepta', SOURCE)
        require(functions(actual) == parsed, 'all complete actual source-loop HIA bodies')
        canonical, inverse = current_admission.restore_canonical(actual, self.bind)
        budget_raw = self.bind(self.repo / R3 / 'oom-budget.json')
        require(json.loads(budget_raw) == budget, 'the entire unchanged original allocation budget')
        fixture_raw = self.bind(self.repo / R3 / 'test_preserve_resources.py')
        owner_rows = [row for row in self.edits if row['derived_path'] == 'owner_view05.py'
                      and Path(row['original_path']) == self.repo / R3 / 'owner_view05.py']
        require(len(owner_rows) == 1, 'one complete original R3 Owner derivation')
        path = self.repo / 'tools/current_runtime/successor_image16_v1/resource_allocation_binding.py'
        reader = self.plain(path, 'actual_original_R3_complete_allocation_binding')
        for dependency in reader.source_paths():
            self.bind(dependency)
        proof = reader.capture(self.repo, case.out / 'actual-allocation-source-proof', actual, canonical,
            budget_raw, fixture_raw, state.raw, nodes, snapshot, case.out, case.row, self.bind,
            original_owner_derivation=owner_rows[0], owner_directory=self.out)
        require(proof['function_count'] == 10 and proof['original_numeric_budget_unchanged'] is True
                and proof['actual_reachable_nodes'] == sorted(nodes),
                'all original ten source obligations and the complete actual bounded graph')
        case.row['current_allocation_path_proof'] = proof
        self.obligations.extend(proof['functions'])'''
    return edits(raw, [
        ("same full original marked snapshot supplied at the sole source-only loop",
         original_driver, current_driver, 1),
        ("complete actual allocator and observed-marker source proof with full Owner custody", old, new, 1),
        ("conditional dispatcher source proof keeps final family observation mandatory",
         "                    and route['all_declared_guards_and_delegations_verified'] is True\n",
         "                    and route['all_declared_guards_and_delegations_verified'] is False\n"
         "                    and route['conditional_source_verified'] is True\n"
         "                    and route['family_trace_required'] is True\n"
         "                    and route['family_trace_status'] == 'PENDING_FULL_EXECUTION_TRACE'\n"
         "                    and route['required_observed_family_words'] == [0,217,220]\n"
         "                    and route['universal_family_word_noninterference_proved'] is False\n", 1),
    ], rewrite)


def qualifier(raw, rewrite):
    return edits(raw, [
        ("explicit complete OOM-source readback population", '                    transports=[]\n',
         '                    transports=[]\n                    allocation_readbacks={}\n', 1),
        ("independent complete original marked Owner and all allocation source proofs",
         "                        transport_dir=directory/'actual'/case['name']/'transport'\n",
         "                        require(('current_allocation_path_proof' in case) ==\n"
         "                                (case['name']=='preserve_capacity_oom_recovery'),\n"
         "                                'only the unchanged OOM recipe carries this complete source hook')\n"
         "                        if case['name']=='preserve_capacity_oom_recovery':\n"
         "                            allocation_path=repo/'tools/current_runtime/successor_image16_v1/resource_allocation_binding.py'\n"
         "                            bind(allocation_path)\n"
         "                            allocation=module(allocation_path,'parent_original_R3_allocation_readback')\n"
         "                            actual_case=directory/'actual'/case['name']\n"
         "                            allocation_proof=allocation.readback(actual_case/'actual-allocation-source-proof',\n"
         "                                bind,case_directory=actual_case,case_row=case)\n"
         "                            require(allocation_proof==case['current_allocation_path_proof'],\n"
         "                                'all allocation source and original marked Owner fields independently reproduce')\n"
         "                            allocation_readbacks[case['name']]=allocation_proof\n"
         "                        transport_dir=directory/'actual'/case['name']/'transport'\n", 1),
        ("the parent records the full independently recomputed source proofs",
         "                        native_transports=transports)\n",
         "                        native_transports=transports,actual_allocation_source_readbacks=allocation_readbacks)\n", 1),
    ], rewrite)


def coordinator(raw, rewrite):
    old = definition(raw, "qualify_resource7")
    begin = "        transports = row['native_transports']\n"
    first = "        expected_allocation_cases = {'preserve_capacity_oom_recovery'} if name == 'r3' else set()\n" \
            "        require(set(row['actual_allocation_source_readbacks']) == expected_allocation_cases,\n" \
            "                'complete original bounded-OOM source-hook population')\n" + begin
    point = "            child = folder / 'actual' / case['name'] / 'transport'\n"
    added = '''            require(('current_allocation_path_proof' in case) ==
                    (case['name'] == 'preserve_capacity_oom_recovery'),
                    'no other original recipe inherits the OOM graph-source domain')
            if case['name'] == 'preserve_capacity_oom_recovery':
                allocation_path = ROOT / 'tools/current_runtime/successor_image16_v1/resource_allocation_binding.py'
                inputs.bind(allocation_path)
                allocation_spec = importlib.util.spec_from_file_location('final_original_R3_allocation_readback', allocation_path)
                allocation = importlib.util.module_from_spec(allocation_spec)
                allocation_spec.loader.exec_module(allocation)
                actual_case = folder / 'actual' / case['name']
                allocation_proof = allocation.readback(actual_case / 'actual-allocation-source-proof',
                    inputs.bind, case_directory=actual_case, case_row=case)
                require(allocation_proof == case['current_allocation_path_proof']
                        and allocation_proof == row['actual_allocation_source_readbacks'][case['name']],
                        'final original35 reader recomputes every OOM source and observed graph field')
''' + point
    need(old.count(begin) == old.count(point) == 1, "unique complete original resource readback joins")
    new = old.replace(begin, first, 1).replace(point, added, 1)
    return edits(raw, [("complete original35 final R3 source and raw Owner replay", old, new, 1)], rewrite)


def apply(derived, records, rewrite):
    proofs = {}
    for name, method in ((ADAPTER, adapter), (QUALIFIER, qualifier), (COORDINATOR, coordinator)):
        before = derived[name]
        need(records["files"][name]["derived_sha256"] == sha(before), "complete preceding original206 derivation")
        after, proof = method(before, rewrite)
        records["files"][name]["stages"].append(proof)
        records["files"][name]["derived_sha256"] = sha(after)
        derived[name], proofs[name] = after, proof
    return dict(schema="heptatorch.actual2831.original7-allocation-source-entry-derivations.v1",
        source_derivations=proofs, original_recipes=7, original_suites=3, original_allocation_bodies=10,
        complete_original_recipe_and_assertion_inverses=True,
        complete_observed_mark_and_source_state_join_added=True,
        original_bounds_and_numeric_assertions_modified=False,
        actual_original7_executed=False, family_trace_pending=True, full_original35_qualified=False)
