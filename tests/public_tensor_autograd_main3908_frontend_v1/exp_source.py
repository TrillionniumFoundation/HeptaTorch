"""Bind the new Exp source to explicit historical API layers without execution."""
import ast
import re


def header_abi(c, header, expected_name, external=False):
    suffix = r"external\(\)" if external else r"entry\([A-Za-z_][A-Za-z_0-9]*\)"
    match = re.fullmatch(
        r"fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) "
        + suffix + r"\n", header)
    c.need(match is not None and match.group(1) == expected_name,
           "complete typed HIA header: " + expected_name)
    params = [] if not match.group(2) else [v.split(":")[1] for v in match.group(2).split(",")]
    results = [] if not match.group(3) else match.group(3).split(",")
    effects = [] if not match.group(4) else sorted(match.group(4).split(","))
    c.need(len(params) <= 16 and len(results) <= 3,
           "unchanged typed HIA parameter/result limits: " + expected_name)
    return [params, results, effects]


def complete_unit(c, raw, row):
    text = raw.decode("ascii", "strict")
    first = re.match(r"hia-asm\.v1 hepta\.hia\.program\.v8 ([A-Za-z_][A-Za-z_0-9]*)\nexports\(([^\n]*)\)\n", text)
    c.need(first is not None and first.group(1) == row["source_module_name"],
           "complete original module header; logical support names remain separate")
    exports = first.group(2).split(",")
    cursor = first.end()
    definitions, imports, signatures = {}, {}, {}
    while cursor < len(text):
        header = re.match(
            r"fn ([A-Za-z_][A-Za-z_0-9]*)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) "
            r"(external\(\)|entry\([A-Za-z_][A-Za-z_0-9]*\))\n", text[cursor:])
        c.need(header is not None, "no unparsed HIA bytes: " + row["path"])
        name = header.group(1)
        is_external = header.group(5) == "external()"
        c.need(name not in signatures, "unique declaration or definition in whole unit: " + name)
        interface = header_abi(c, header.group(0), name, is_external)
        signatures[name] = interface
        if is_external:
            imports[name] = interface
            cursor += header.end()
            continue
        end = text.find("\nend\n", cursor + header.end())
        c.need(end >= 0, "complete function terminator: " + name)
        body = text[cursor:end + 5]
        calls = re.findall(r'\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}', body)
        definitions[name] = dict(name=name, offset=cursor, body=body, ABI=interface,
            calls=calls, blocks=len(re.findall(r"^block ", body, re.M)),
            instructions=body.count(" = "))
        cursor = end + 5
    c.need(cursor == len(text) and list(definitions) == row["complete_definition_order"]
           and len(exports) == len(set(exports))
           and all(name in definitions for name in exports),
           "entire definition order and exported bodies: " + row["path"])
    return dict(definitions=definitions, imports=imports, exports=exports, signatures=signatures)


def bind(c, root, native, package, contract, abi, api, spec, modules, inputs, previous):
    namespace = root / "tools/public_tensor_autograd_main3908_frontend_v1"
    raw, fact = c.whole(namespace / "exp-extension.json",
        contract["exp_extension"]["source_extension"])
    inputs[fact["path"]] = fact
    extension = c.decode(raw)
    c.need(extension["schema"] == "heptatorch.public.tensor-exp-main3908-source-extension.v1"
           and extension["parent_current_publication"] == "1202144d735dd3f2cabfb1aea8bd8403ce3352ae"
           and extension["source"] == contract["source"]
           and extension["native"] == contract["native"] is None
           and extension["native_variant"] == contract["native_variant"] == "main3908-exp"
           and extension["native_execution_enabled"] is contract["native_execution_enabled"] is False
           and extension["historical_source"] == abi["source"]
           and extension["Owner"] == abi["Owner"] == contract["Owner"]
           and extension["old_image_qualification_transferred"] is False
           and all(extension[key] is False for key in
               ("native_executed", "Torch_executed", "CPython_executed", "numeric_qualified",
                "full_frontend_qualified", "actual_values_normalized")),
           "new Exp source candidate is separate from historical native qualification")
    c.need(extension["domain"] == dict(dtype="F32", ranks=[0, 1, 2, 3, 4],
        public_methods=["exp"], request=[3, 12], created_graph_kind=12, first_order_only=True,
        operands="one live same-Runtime Tensor object", native_shape_and_layout=True,
        exp_output_becomes_matmul_operand=False, exp_output_becomes_retain_grad_target=False,
        Python_numerical_or_gradient_fallback=False),
        "native public3/op12/kind12 without new geometry, retention or Python arithmetic")
    current_profile, profile_fact = c.whole(
        package / "heptatorch/profiles/tensor_f32_autograd_main3908_v1.json",
        extension["current_profile_identity"])
    inputs[profile_fact["path"]] = profile_fact
    current_api = api.decode("ascii", "strict")
    parent_api, parent_profile = extension["complete_parent_API"], extension["complete_parent_profile"]
    c.need(c.identity(api) == extension["current_API_identity"]
           and current_api == extension["complete_current_API"]
           and current_profile == extension["complete_current_profile"].encode("ascii")
           and c.decode(current_profile) == spec
           and c.identity(parent_api.encode("ascii")) == extension["parent_API_identity"]
           and c.identity(parent_profile.encode("ascii")) == extension["parent_profile_identity"],
           "whole new API/profile and complete real Sqrt beforeimages")
    previous.transform(c, parent_api, current_api, extension["complete_API_edits"])
    previous.transform(c, parent_profile, current_profile.decode("ascii"),
                       extension["complete_profile_edits"])
    before_counts, after_counts = {}, {}
    component_api = extension["complete_component_API"]
    c.need(c.identity(component_api.encode("ascii")) == extension["component_API_identity"],
           "complete previously reviewed mathematical API candidate")
    for name, added in (("Tensor", {("exp", 0)}), ("Runtime", {("_exp", 0)}),
                        ("NativeError", set())):
        before = previous.methods(c, parent_api, name)
        after = previous.methods(c, current_api, name)
        component = previous.methods(c, component_api, name)
        allowed_changes = {("_load", 0), ("_save", 0)} if name == "Runtime" else set()
        c.need(set(after) - set(before) == added and set(before) <= set(after)
               and {key for key in before if before[key] != after[key]} == allowed_changes
               and all(after[key] == component[key] for key in added),
               "all original mathematical and lifetime methods; explicit admission changes only: " + name)
        before_counts[name], after_counts[name] = len(before), len(after)
    c.need(before_counts == dict(Tensor=36, Runtime=44, NativeError=1)
           and after_counts == dict(Tensor=37, Runtime=45, NativeError=1),
           "81 original and83 current direct ClassDef.body methods")
    decode_bodies, pairs_bodies = [], []
    for source in (parent_api, current_api):
        tree = ast.parse(source)
        decoders = [node for node in tree.body if isinstance(node, ast.FunctionDef)
                    and node.name == "_decode"]
        c.need(len(decoders) == 1, "one complete top-level decoder")
        local = [node for node in decoders[0].body if isinstance(node, ast.FunctionDef)]
        c.need(len(local) == 1 and local[0].name == "pairs",
               "nested duplicate-key checker is separate from direct class methods")
        decode_bodies.append(ast.get_source_segment(source, decoders[0]))
        pairs_bodies.append(ast.get_source_segment(source, local[0]))
    c.need(decode_bodies[0] == decode_bodies[1] and pairs_bodies[0] == pairs_bodies[1],
           "complete old decoder and nested pairs retain their exact source")
    methods = previous.methods(c, current_api, "Runtime")
    c.need('record, = self._exchange_locked([(3, 12, value._handle)])' in methods[("_exp", 0)]
           and "self._require_tensor(value)" in methods[("_exp", 0)]
           and "self._metadata_locked(result)" in methods[("_exp", 0)]
           and "result.close()" in methods[("_exp", 0)]
           and 'spec["native_execution_enabled"] is True' in methods[("_load", 0)]
           and 'current.catalog()["profiles"]["main3908-exp"]' in methods[("_load", 0)]
           and 'self._proof["actual_ELF_relocation_rows_per_cold"] == 32729' in methods[("_load", 0)]
           and 'self._proof["all_source_call_sites"] == 43561' in methods[("_load", 0)]
           and "original_HIA_source_unchanged=False" in methods[("_save", 0)],
           "real native request, original cleanup and honest distinct-image admission")
    c.need(spec["source"] == extension["source"] and spec["native"] is None
           and spec["native_execution_enabled"] is False
           and spec["native_variant"] == "main3908-exp"
           and spec["old_image_qualification_transferred"] is False
           and spec["native_evidence_publication"] is None and spec["native_evidence_run"] is None
           and spec["native_evidence_job"] is None and spec["actual_native_source_receipt"] is None,
           "no historical native evidence activates the new runtime")

    historical = extension["complete_historical_HIA_source"]
    c.need(historical["source"] == extension["historical_source"]
           and historical["native_image"] == extension["historical_native"]
           and historical["Owner"] == extension["Owner"]
           and historical["complete_support_module"] == abi["complete_support_module"],
           "complete historical operation sources retain their own old image identity")
    for origin in historical["complete_module_origins"]:
        historical_path = "tools/current_runtime/main3884_call_forwarders_source_v1/" + origin["path"]
        module_raw, module_fact = c.whole(native / historical_path,
            {key: origin[key] for key in ("bytes", "sha256")})
        inputs[module_fact["path"]] = module_fact
        if historical_path in modules:
            c.need(modules[historical_path] == module_raw, "same entire historical unit in both source tables")
        modules[historical_path] = module_raw
    original = {}
    for row in historical["complete_selected_functions"]:
        body = row["body"].encode("ascii")
        c.need(row["name"] not in original
               and c.identity(body) == {key: row[key] for key in ("bytes", "sha256")}
               and modules[row["module"]][row["offset"]:row["offset"] + len(body)] == body
               and previous.signature(c, row["name"], row["body"]) == row["ABI"],
               "whole historical operation body/offset/typed ABI: " + row["name"])
        original[row["name"]] = row
    abi_raw, abi_fact = c.whole(namespace / "current-ABI.json",
        extension["complete_original_public221_identity"])
    inputs[abi_fact["path"]] = abi_fact
    c.need(c.decode(abi_raw) == abi and len(original) == 286
           and len(abi["complete_selected_functions"]) == 221,
           "entire original286 operation cut and221 public interface table")
    for row in abi["complete_selected_functions"]:
        if row["name"] in original:
            c.need(original[row["name"]]["body"] == row["body"]
                   and original[row["name"]]["ABI"] == row["ABI"],
                   "whole original source-cut intersection: " + row["name"])
        else:
            original[row["name"]] = row
    c.need(len(original) == extension["historical_selected_union_count"] == 428,
           "complete original union does not omit the142 separate public/Owner rows")
    plan_item = spec["helper_sources"]["exp_source_plan"]
    plan_raw, plan_fact = c.whole(package / "heptatorch" / plan_item["path"],
        extension["complete_new_source_plan_identity"])
    inputs[plan_fact["path"]] = plan_fact
    plan = c.decode(plan_raw)
    native_item = spec["helper_sources"]["exp_native_contract"]
    native_raw, native_fact = c.whole(package / "heptatorch" / native_item["path"],
        extension["complete_native_contract_identity"])
    inputs[native_fact["path"]] = native_fact
    native_contract = c.decode(native_raw)
    c.need(plan_item["identity"] == c.identity(plan_raw)
           and native_item["identity"] == c.identity(native_raw)
           and native_contract["namespace"] == "tools/current_runtime/main3908_exp_native_v1"
           and native_contract["partition_name"] == "main3908-exp-native-source-v1"
           and native_contract["candidate"] == plan["source"] == contract["source"]
           and native_contract["native_execution_enabled"] is False
           and native_contract["actual_native_identity"] is None
           and native_contract["current_runtime_image"] is None
           and native_contract["current_runtime_ELF"] is None
           and native_contract["current_runtime_stack"] is None
           and native_contract["repository_inputs"][extension["complete_new_source_plan_path"]]
               == c.identity(plan_raw),
           "complete new native source contract and plan, without an executed image")
    rows = extension["complete_current_unit_bindings"]
    c.need(len(rows) == len(plan["unit_roster"]) == plan["units_planned"] == 64,
           "all64 exact new source units")
    current_modules, parsed, providers = {}, {}, {}
    function_count = core_count = import_count = 0
    for ordinal, (row, planned) in enumerate(zip(rows, plan["unit_roster"])):
        source_raw, source_fact = c.whole(native / row["path"], row["identity"])
        inputs[source_fact["path"]] = source_fact
        current_modules[row["path"]] = source_raw
        c.need(row["ordinal"] == ordinal
               and row["path"] == "tools/current_runtime/main3908_exp_source_v1/" + planned["path"]
               and row["name"] == planned["name"]
               and row["identity"] == planned["source"]
               and row["complete_definition_order"] == planned["complete_defined_function_order"]
               and len(source_raw) <= native_contract["limits"]["source_bytes"],
               "exact new unit identity, ordinal and unchanged source cap")
        unit = complete_unit(c, source_raw, row)
        definitions = unit["definitions"]
        c.need(unit["imports"] == planned["imports"] and unit["exports"] == planned["exports"]
               and len(definitions) == planned["functions"]
               and len(unit["signatures"]) == planned["signatures"]
               and sum(f["blocks"] for f in definitions.values()) == planned["blocks"]
               and sum(f["instructions"] for f in definitions.values()) == planned["instructions"]
               and len(unit["signatures"]) <= native_contract["limits"]["functions"]
               and planned["blocks"] <= native_contract["limits"]["blocks"]
               and planned["instructions"] <= native_contract["limits"]["instructions"]
               and all(f["blocks"] <= native_contract["limits"]["blocks_per_function"]
                       for f in definitions.values()),
               "complete actual declaration counts and original compiler caps")
        if row["name"].startswith("main_callforward_3908_v1_"):
            c.need(planned["functions"] <= 65 and planned["blocks"] <= 1000
                   and planned["instructions"] <= 3600,
                   "unchanged original core packing caps")
            core_count += len(definitions)
        function_count += len(definitions)
        import_count += len(unit["imports"])
        parsed[row["path"]] = unit
        for name in unit["exports"]:
            c.need(name not in providers, "one exported provider: " + name)
            providers[name] = (ordinal, row, definitions[name])
    c.need(core_count == plan["complete_function_count"] == 3908
           and function_count == plan["total_native_defined_functions"] == 3936
           and import_count == 6085 and len(providers) == plan["global_exports"] == 3919,
           "whole3908 core,28 support,6085 imports and3919 exported provider population")
    all_calls = external_calls = 0
    for row in rows:
        unit = parsed[row["path"]]
        dependencies = set()
        for name, interface in unit["imports"].items():
            c.need(name in providers, "all imported functions have original exported providers")
            ordinal, provider, function = providers[name]
            c.need(function["ABI"] == interface and ordinal < row["ordinal"],
                   "complete typed import and strict existing forward unit dependency: " + name)
            dependencies.add(provider["name"])
        c.need(sorted(dependencies) == plan["module_dependencies"][row["name"]],
               "complete acyclic module dependency set: " + row["name"])
        for function in unit["definitions"].values():
            for callee in function["calls"]:
                c.need(callee in unit["signatures"], "declared direct call: " + callee)
                all_calls += 1
                external_calls += int(callee not in unit["definitions"])
    c.need(all_calls == plan["total_call_sites"] == 43561
           and external_calls == plan["predicted_external_call_sites"] == 32729
           and external_calls < 32768
           and native_contract["original_global_source_prediction"] ==
               dict(accepted=True, external_calls=32729,
                    predicate="external_calls < 32768", threshold=32768),
           "entire original strict call gate remains32768")
    expected_bodies = {name: row["body"] for name, row in original.items()}
    expected_bodies["expf"] = extension["complete_new_expf"]
    for row in extension["complete_additional_helper_bodies"]:
        c.need(row["name"] not in expected_bodies
               and c.identity(row["body"].encode("ascii")) ==
                   {key: row[key] for key in ("bytes", "sha256")}
               and previous.signature(c, row["name"], row["body"]) == row["ABI"],
               "complete additional existing helper body: " + row["name"])
        expected_bodies[row["name"]] = row["body"]
    selected = {}
    for row in extension["complete_current_selected_rebindings"]:
        item = row["current"]
        body = expected_bodies[row["name"]]
        function = parsed[item["module"]]["definitions"][row["name"]]
        calls = function["calls"]
        counts = [[name, calls.count(name)] for name in sorted(set(calls))]
        c.need(row["name"] not in selected
               and function["offset"] == item["offset"]
               and function["body"] == body
               and c.identity(body.encode("ascii")) == item["identity"]
               and function["ABI"] == row["ABI"]
               and list(dict.fromkeys(calls)) == row["callees_first_occurrence"]
               and counts == row["complete_callee_multiplicities"]
               and rows[item["unit_ordinal"]]["path"] == item["module"],
               "complete current body/provider/offset/ABI/call sequence: " + row["name"])
        if row["name"] in original:
            old = original[row["name"]]
            c.need(row["historical"] == dict(module=old["module"], offset=old["offset"],
                       identity={key: old[key] for key in ("bytes", "sha256")})
                   and row["complete_body_unchanged_from_historical"] is (row["name"] != "expf")
                   and (row["name"] == "expf" or old["body"] == body),
                   "explicit complete historical to current binding: " + row["name"])
        selected[row["name"]] = function
    c.need(len(selected) == extension["current_selected_union_count"] == 442
           and extension["current_public_selected221_names"] ==
               [row["name"] for row in abi["complete_selected_functions"]]
           and all(selected[row["name"]]["body"] == row["body"]
                   for row in abi["complete_selected_functions"]),
           "all221 public/Owner bodies and all selected operation sources retain complete bindings")
    c.need(extension["complete_old_expf"] == original["expf"]["body"]
           and extension["complete_old_expf"][:870] == extension["complete_new_expf"][:870]
           and extension["original_special_guard_bytes"] == 870
           and extension["complete_new_expf"][870:] ==
               'block b6(v27:u64)\n'
               '  v30:u64 = call(v27) {"function":"widen32"}\n'
               '  v31:u64 = call(v30) {"function":"trans64_2448_exp"}\n'
               '  v32:u64 = call(v31) {"function":"narrow64"}\n'
               '  ret(v32)\nend\n',
           "original870-byte special-value guard and exact new ordered finite forward body")
    closure = []
    def visit(name):
        if name in closure:
            return
        c.need(name in selected, "complete repaired-exp helper closure: " + name)
        closure.append(name)
        for callee in selected[name]["calls"]:
            visit(callee)
    visit("expf")
    c.need(closure[1:] == extension["complete_repaired_expf_helper_closure"]
           and len(closure) == 18,
           "complete expf plus seventeen existing helper definitions; no omitted callee")
    caller_sites = 0
    for row in extension["complete_existing_expf_callers"]:
        function = parsed[row["current_module"]]["definitions"][row["name"]]
        c.need(function["body"] == row["body"] and function["ABI"] == row["ABI"]
               and function["offset"] == row["current_offset"]
               and c.identity(row["body"].encode("ascii")) == row["identity"]
               and function["calls"].count("expf") == row["expf_calls"],
               "whole unchanged affected caller: " + row["name"])
        caller_sites += row["expf_calls"]
    c.need(len(extension["complete_existing_expf_callers"]) == 16 and caller_sites == 17,
           "sixteen affected functions and seventeen exact direct calls; execution remains separate")

    owner_raw, owner_fact = c.whole(
        native / "tools/current_runtime/main3908_exp_source_v1/units/owners.hepta", contract["Owner"])
    inputs[owner_fact["path"]] = owner_fact
    c.need(owner_raw == historical["complete_support_module"].encode("ascii")
           and owner_raw == abi["complete_support_module"].encode("ascii"),
           "complete unchanged Owner source in the new64-unit image")
    parent_fixture_raw = extension["complete_parent_fixture"].encode("ascii", "strict")
    fixture_raw, fixture_fact = c.whole(
        root / "tests/public_tensor_autograd_main3908_frontend_v1/autograd-fixtures.json",
        extension["current_fixture_identity"])
    inputs[fixture_fact["path"]] = fixture_fact
    previous.transform(c, parent_fixture_raw.decode("ascii"), fixture_raw.decode("ascii"),
                       extension["complete_fixture_edits"])
    parent_fixture, fixture = c.decode(parent_fixture_raw), c.decode(fixture_raw)
    c.need(c.identity(parent_fixture_raw) == extension["parent_fixture_identity"]
           and len(parent_fixture["cases"]) == 80 and len(parent_fixture["host_rejections"]) == 38
           and fixture["cases"][:80] == parent_fixture["cases"]
           and fixture["host_rejections"][:38] == parent_fixture["host_rejections"]
           and set(fixture) == set(parent_fixture) | {"exp_extension"}
           and all(fixture[key] == value for key, value in parent_fixture.items()
                   if key not in ("cases", "host_rejections"))
           and fixture["cases"][80:] == extension["complete_added_cases"]
           and fixture["host_rejections"][38:] == extension["complete_added_host_boundaries"],
           "entire80-case fixture including every original negative-zero token, lifetime and refusals")
    baseline_raw, baseline_fact = c.whole(
        root / "tests/public_tensor_autograd_main3908_frontend_v1/baseline-fixtures.json",
        extension["baseline_fixture_identity"])
    inputs[baseline_fact["path"]] = baseline_fact
    actions = [action for case in fixture["cases"] for action in case["actions"]]
    new_actions = [action for case in fixture["cases"][80:] for action in case["actions"]]
    population = dict(cases=len(fixture["cases"]), actions=len(actions),
        captures=sum(action.get("expected") is not None for action in actions) + 2,
        grad_actions=sum(action["op"] == "grad" for action in actions),
        same_grad_actions=sum(action["op"] == "same_grad" for action in actions),
        backward_actions=sum(action["op"] == "backward" for action in actions),
        native_refusals=sum("native_status" in action for action in actions),
        host_refusals=len(fixture["host_rejections"]))
    c.need(population == extension["complete_population"]
           == dict(cases=88, actions=1127, captures=604, grad_actions=206,
                   same_grad_actions=91, backward_actions=100, native_refusals=8, host_refusals=41)
           and len(c.decode(baseline_raw)["cases"]) == 8
           and [action["native_status"] for action in actions if "native_status" in action]
               == [5, 2, 5, 2, 2, 10, 2, 2]
           and len(new_actions) == 91
           and sum(action.get("expected") is not None for action in new_actions) == 46
           and sum(action["op"] == "exp" for action in new_actions) == 8
           and not any("native_status" in action for action in new_actions),
           "88 complete cases,604 captures including two original lifetime captures and exact eight refusals")
    for action in new_actions:
        if action.get("expected") is not None:
            previous.expected_words(c, action["expected"])
    c.need([item["name"] for item in fixture["host_rejections"][38:]]
               == ["closed_exp_method", "exp_extra_argument", "exp_out_keyword"]
           and all(set(action) == {"op", "id", "input", "expected"}
                   for action in new_actions if action["op"] == "exp")
           and fixture["exp_extension"]["nonfinite_cases_executed"] is False
           and fixture["exp_extension"]["actual_reference_word_equivalence_verified"] is False
           and extension["fixture_historical_source_descriptions_preserved"] is True
           and extension["current_fixture_arithmetic_source_binding"]["source"] == contract["source"]
           and extension["current_fixture_arithmetic_source_binding"]["actual_native_reference_equivalence"] is False,
           "three host boundaries and explicit repaired-source binding; historical fixture labels are not new qualification")
    for label, name, *fragments in historical["complete_branch_evidence"]:
        c.need(all(fragment in original[name]["body"] for fragment in fragments),
               "entire historical operation branch evidence retained: " + label)
        if name != "expf":
            c.need(all(fragment in selected[name]["body"] for fragment in fragments),
                   "entire unchanged current operation branch: " + label)
    c.need('v26:u64 = const() {"value":12}' in selected["unary_value"]["body"]
           and 'v32:u64 = call(v29) {"function":"expf"}' in selected["unary_value"]["body"]
           and 'v387:u64 = const() {"value":12}' in selected["record_body"]["body"]
           and 'v681:u64 = const() {"value":296}' in selected["record_body"]["body"]
           and 'v684:u64 = call(v659,v660,v683) {"function":"saved_create"}' in selected["record_body"]["body"]
           and 'v149:u64 = call(v133,v134,v139) {"function":"tget"}\n  v150:u64 = call(v140,v149) {"function":"mulf"}'
               in selected["back_unary"]["body"],
           "actual kind12 saves rounded output and keeps the single ordered upstream multiplication")
    c.need('"function":"node_retain"' in selected["record_body"]["body"]
           and '"function":"so_storage_retain"' in selected["saved_create"]["body"]
           and '"function":"so_version_retain"' in selected["saved_create"]["body"]
           and '"function":"saved_release"' in selected["release_backward_saved_body"]["body"]
           and '"function":"node_release"' in selected["binary_saved_release"]["body"]
           and '"function":"so_storage_release"' in selected["saved_release"]["body"]
           and '"function":"so_version_release"' in selected["saved_release"]["body"]
           and 'v169:u64 = call(v144,v152,v148) {"function":"put4"}' in selected["incoming_gadd"]["body"],
           "whole original Saved/Version/Owner releases and first-contribution sign preservation")
    admission = dict(schema="heptatorch.public.exp-complete-source-admission.v1",
        source_extension=c.identity(raw), current_API=extension["current_API_identity"],
        current_profile=extension["current_profile_identity"], current_fixture=extension["current_fixture_identity"],
        complete_original_methods_by_class=before_counts, complete_current_methods_by_class=after_counts,
        changed_existing_admission_methods=["Runtime._load", "Runtime._save"],
        added_mathematical_methods=["Tensor.exp", "Runtime._exp"],
        complete_original_cases=80, appended_cases=8, complete_fixture_counts=population,
        original_baseline_cases=8, complete_new_source_units=64, complete_core_functions=3908,
        complete_native_defined_functions=3936, complete_public221_bodies_unchanged=True,
        complete_old_operation_body_count=286, complete_selected_new_bodies=442,
        complete_repaired_expf_helper_count=17, complete_unchanged_callers=16, complete_expf_call_sites=17,
        entire_source_calls=43561, external_calls=32729, strict_external_call_limit=32768,
        complete_Owner=owner_fact, native_executed=False, Torch_executed=False,
        numeric_qualified=False, nonfinite_runtime_or_Torch_equivalence_qualified=False,
        lifecycle_execution_qualified=False, all_affected_caller_regressions_executed=False,
        old_image_qualification_transferred=False, original_numeric_assertions_removed=False,
        actual_zero_values_normalized=False, new_matmul_or_retain_grad_qualification=False,
        higher_order_autograd_claimed=False)
    return dict(schema="heptatorch.public.exp-verified-beforeimages.v1",
        complete_parent_API=parent_api, parent_API_identity=extension["parent_API_identity"],
        complete_parent_profile=parent_profile, parent_profile_identity=extension["parent_profile_identity"],
        complete_parent_fixture=extension["complete_parent_fixture"],
        parent_fixture_identity=extension["parent_fixture_identity"],
        current_API_identity=extension["current_API_identity"],
        current_profile_identity=extension["current_profile_identity"],
        current_fixture_identity=extension["current_fixture_identity"],
        historical_source=extension["historical_source"], historical_native=extension["historical_native"],
        current_source=extension["source"], current_native=None,
        native_variant="main3908-exp", native_execution_enabled=False,
        source_extension_identity=c.identity(raw), admission=admission)
