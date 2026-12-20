"""Bind complete native F32 subtraction sources and exact verified Abs beforeimages."""
import ast
import re


def bind(c, root, native, package, contract, abi, api, spec, modules, inputs, previous, *, division=None, square=None, sqrt=None, exp=None):

    if exp is not None:
        c.need(exp["schema"] == "heptatorch.public.exp-verified-beforeimages.v1"
               and exp["source_extension_identity"] == contract["exp_extension"]["source_extension"]
               and exp["current_source"] == contract["source"]
               and exp["current_native"] == contract["native"] is None
               and exp["native_variant"] == contract["native_variant"] == "main3908-exp"
               and exp["native_execution_enabled"] is contract["native_execution_enabled"] is False
               and exp["historical_source"] == abi["source"]
               and exp["admission"]["complete_public221_bodies_unchanged"] is True
               and exp["admission"]["old_image_qualification_transferred"] is False,
               "complete new Exp binding precedes this historical source layer")
        contract = dict(contract, source=exp["historical_source"], native=exp["historical_native"])
    namespace = root / "tools/public_tensor_autograd_main3908_frontend_v1"
    raw, fact = c.whole(namespace / "sub-extension.json",
        contract["subtraction_extension"]["source_extension"])
    inputs[fact["path"]] = fact
    extension = c.decode(raw)
    c.need(extension["schema"] == "heptatorch.public.tensor-sub-main3908-source-extension.v1"
           and extension["source"] == abi["source"] == contract["source"]
           and extension["native"] == contract["native"]
           and extension["Owner"] == abi["Owner"] == contract["Owner"]
           and extension["parent_abs_publication"] == "083f40522eb8d0913e22e1f9e035ec594739596e"
           and extension["domain"] == dict(dtype="F32", ranks=[0, 1, 2, 3, 4],
               public_methods=["sub", "__sub__"], request=[2, 2], created_graph_kind=2,
               first_order_only=True, operands="two same-Runtime Tensor objects",
               native_broadcast_and_shape_refusal=True,
               sub_output_becomes_matmul_operand=False,
               sub_output_becomes_retain_grad_target=False,
               Python_numerical_or_gradient_fallback=False)
           and extension["actual_values_normalized"] is False
           and all(extension[key] is False for key in
               ("native_executed", "Torch_executed", "CPython_executed",
                "numeric_qualified", "full_frontend_qualified")),
           "source-only native F32 public2/2, kind2 and unchanged runtime domain")
    parent_api = extension["complete_parent_API"]
    parent_profile = extension["complete_parent_profile"]
    current_api = api.decode("utf-8", "strict")
    current_profile, profile_fact = c.whole(
        package / "heptatorch/profiles/tensor_f32_autograd_main3908_v1.json",
        exp["current_profile_identity"] if exp is not None else (
        sqrt["current_profile_identity"] if sqrt is not None else
        (square["current_profile_identity"] if square is not None else
        (division["current_profile_identity"] if division is not None else
        (extension["current_profile_identity"])))))
    inputs[profile_fact["path"]] = profile_fact

    if exp is not None:
        c.need(c.identity(api) == exp["current_API_identity"]
               and current_api == api.decode("ascii", "strict")
               and c.identity(current_profile) == exp["current_profile_identity"]
               and c.decode(current_profile) == spec,
               "entire physical Exp API/profile are bound before historical projection")
        api = exp["complete_parent_API"].encode("ascii", "strict")
        current_api = api.decode("ascii")
        current_profile = exp["complete_parent_profile"].encode("ascii", "strict")
        c.need(c.identity(api) == exp["parent_API_identity"]
               and c.identity(current_profile) == exp["parent_profile_identity"],
               "entire Sqrt API/profile beforeimages from the verified Exp source layer")
        spec = c.decode(current_profile)
    if sqrt is not None:
        c.need(square is not None
               and sqrt["schema"] == "heptatorch.public.sqrt-verified-beforeimages.v1"
               and sqrt["source_extension_identity"] == contract["sqrt_extension"]["source_extension"]
               and c.identity(api) == sqrt["current_API_identity"]
               and c.identity(current_profile) == sqrt["current_profile_identity"]
               and c.decode(current_profile) == spec
               and sqrt["parent_API_identity"] == square["current_API_identity"]
               and sqrt["parent_profile_identity"] == square["current_profile_identity"],
               "whole actual Sqrt layer precedes the exact complete Square beforeimages")
        api = sqrt["complete_parent_API"].encode("ascii", "strict")
        current_api = api.decode("ascii", "strict")
        current_profile = sqrt["complete_parent_profile"].encode("ascii", "strict")
        spec = c.decode(current_profile)
    if square is not None:
        c.need(division is not None
               and square["schema"] == "heptatorch.public.square-verified-beforeimages.v1"
               and square["source_extension_identity"] == contract["square_extension"]["source_extension"]
               and c.identity(api) == square["current_API_identity"]
               and c.identity(current_profile) == square["current_profile_identity"]
               and c.decode(current_profile) == spec
               and square["parent_API_identity"] == division["current_API_identity"]
               and square["parent_profile_identity"] == division["current_profile_identity"],
               "whole actual Square layer precedes the exact complete Div beforeimages")
        api = square["complete_parent_API"].encode("ascii", "strict")
        current_api = api.decode("ascii", "strict")
        current_profile = square["complete_parent_profile"].encode("ascii", "strict")
        spec = c.decode(current_profile)
    if division is not None:
        c.need(division["schema"] == "heptatorch.public.div-verified-beforeimages.v1"
               and division["source_extension_identity"] == contract["division_extension"]["source_extension"]
               and c.identity(api) == division["current_API_identity"]
               and c.identity(current_profile) == division["current_profile_identity"]
               and c.decode(current_profile) == spec
               and division["parent_API_identity"] == extension["current_API_identity"]
               and division["parent_profile_identity"] == extension["current_profile_identity"],
               "whole actual Div layer precedes the complete verified Sub beforeimages")
        api = division["complete_parent_API"].encode("ascii", "strict")
        current_api = api.decode("ascii", "strict")
        current_profile = division["complete_parent_profile"].encode("ascii", "strict")
        spec = c.decode(current_profile)
    c.need(c.identity(api) == extension["current_API_identity"]
           and c.identity(parent_api.encode("ascii", "strict")) == extension["parent_API_identity"]
           and c.identity(parent_profile.encode("ascii", "strict")) == extension["parent_profile_identity"]
           and current_profile == extension["complete_current_profile"].encode("ascii", "strict")
           and c.decode(current_profile) == spec,
           "entire subtraction API/profile and immutable complete Abs beforeimages")
    previous.transform(c, parent_api, current_api, extension["complete_API_edits"])
    previous.transform(c, parent_profile, current_profile.decode("ascii"),
        extension["complete_profile_edits"])
    added = {"Tensor": {("sub", 0), ("__sub__", 0)}, "Runtime": {("_sub", 0)},
             "NativeError": set()}
    retained = {}
    for name, names in added.items():
        before = previous.methods(c, parent_api, name)
        after = previous.methods(c, current_api, name)
        c.need(set(after) - set(before) == names and set(before) <= set(after)
               and all(after[key] == value for key, value in before.items()),
               "all original class methods including duplicate grad and NativeError.__init__ retained: " + name)
        retained[name] = len(before)
    c.need(retained == dict(Tensor=30, Runtime=40, NativeError=1),
           "all seventy-one original ClassDef.body methods with explicit class population")
    decode_sources, pairs_sources = [], []
    for source_text in (parent_api, current_api):
        module_tree = ast.parse(source_text)
        decode = [node for node in module_tree.body
                  if isinstance(node, ast.FunctionDef) and node.name == "_decode"]
        c.need(len(decode) == 1, "one original top-level JSON decoder")
        nested = [node for node in decode[0].body if isinstance(node, ast.FunctionDef)]
        c.need(len(nested) == 1 and nested[0].name == "pairs",
               "pairs is the sole original local decoder function, not a class method")
        decode_sources.append(ast.get_source_segment(source_text, decode[0]))
        pairs_sources.append(ast.get_source_segment(source_text, nested[0]))
    c.need(all(type(text) is str for text in decode_sources + pairs_sources)
           and decode_sources[0] == decode_sources[1]
           and pairs_sources[0] == pairs_sources[1],
           "whole original _decode and its nested pairs function remain byte exact")
    complete_method_population = dict(
        original_class_methods=retained, current_class_methods=dict(Tensor=32, Runtime=41, NativeError=1),
        original_class_method_count=sum(retained.values()), current_class_method_count=74,
        separately_preserved_local_functions=["_decode.pairs"],
        complete_original_decode=decode_sources[0], complete_current_decode=decode_sources[1],
        complete_original_nested_pairs=pairs_sources[0], complete_current_nested_pairs=pairs_sources[1],
        original_indented_definitions_including_local_pairs=72,
        current_indented_definitions_including_local_pairs=75,
        previous_NativeError_2_classification_reproduced_by_source_only=True,
        actual_runtime_or_numeric_qualification=False)
    tensor = previous.methods(c, current_api, "Tensor")
    runtime = previous.methods(c, current_api, "Runtime")
    c.need(tensor[("sub", 0)] ==
               'def sub(self, other):\n        """Subtract Tensor operands through the native F32 broadcast operation."""\n        return self._live()._sub(self, other)'
           and tensor[("__sub__", 0)] ==
               "def __sub__(self, other):\n        if not isinstance(other, Tensor):\n            return NotImplemented\n        return self.sub(other)",
           "two ordinary Tensor methods preserve Python dispatch and original live boundary")
    expected_method = """def _sub(self, left, right):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(left)
            self._require_tensor(right)
            record, = self._exchange_locked([(2, 2, left._handle, right._handle)])
            result = self._adopt_locked(record)
            try:
                self._metadata_locked(result)
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("sub metadata failure cleanup: " + type(cleanup).__name__ + ": " + str(cleanup))
                raise"""
    c.need(runtime[("_sub", 0)] == expected_method,
           "single native request, both same-Owner checks, adoption, metadata and honest cleanup")
    expected_spec = c.decode(parent_profile.encode("ascii"))
    expected_spec["domain"]["sub"] = \
        "public2 operation2; same-Owner F32 Tensor operands with native trailing-dimension broadcasting"
    expected_spec["autograd_contract"]["ordinary_operations"].append("sub")
    expected_spec["autograd_contract"]["created_node_operations"].append(2)
    expected_spec["autograd_contract"]["metadata_dtype_origin"] = \
        "F32-closed creation/add/sum/mul/relu/matmul/neg/abs/sub/gradient domain, fixed by this source-owned profile; public13 itself has no dtype or graph-kind field"
    expected_extension = c.decode(r'''{
  "schema": "heptatorch.public.tensor-main3908.subtraction-spec.v1",
  "source_only": true,
  "public_methods": [
    "Tensor.sub",
    "Tensor.__sub__"
  ],
  "request": [
    2,
    2
  ],
  "created_graph_kind": 2,
  "operands": "two live Tensor objects in the same Runtime; no Python scalar, alpha, reverse-scalar, or numeric fallback",
  "forward_dispatch": "binary -> f64binaryad_previous_binary -> f64inplacead_previous_binary -> halfscalar2975_previous_binary -> public_f64_binary -> half_mul_previous_binary -> f64_previous_binary -> scalar_binary -> subf",
  "backward_dispatch": "partial_apply_node_gradient -> back_binary -> scalar_previous_back_binary -> incoming_gadd_first / incoming_gadd_second",
  "left_gradient": "unchanged upstream contribution, reduced by original trailing broadcast indices",
  "right_gradient": "negf sign-bit inversion of upstream contribution, reduced by original trailing broadcast indices",
  "shape": "native bshape/bindex with ranks zero through four; no host shape or derivative calculation",
  "dtype": "F32",
  "ranks": [
    0,
    1,
    2,
    3,
    4
  ],
  "first_order_only": true,
  "forward_zero_rule": "subf(a,b) calls addf(a,b xor 0x80000000); native addf determines both-zero and exact-cancellation signs",
  "initial_gradient_zero_rule": "original incoming_gadd writes the first contribution directly when its presence byte is zero; no forced addition to positive zero",
  "signed_zero_comparison_unchanged": true,
  "existing_methods_unchanged": true,
  "existing_grad_cache_unchanged": true,
  "sub_results_not_matmul_operands": true,
  "sub_results_not_new_retain_grad_targets": true,
  "new_owner_or_session_implementation": false,
  "Python_gradient_math": false,
  "actual_native_executed": false,
  "actual_reference_executed": false,
  "actual_lifecycle_qualified": false
}'''.encode("ascii"))
    expected_spec["subtraction_extension"] = expected_extension
    c.need(spec == expected_spec and extension["complete_profile_extension"] == expected_extension
           and spec["autograd_contract"]["higher_order_autograd"] is False,
           "only exact native subtraction fields added to the complete Abs profile")
    parent_fixture_raw = extension["complete_parent_fixture"].encode("ascii", "strict")
    parent_fixture = c.decode(parent_fixture_raw)
    fixture_raw, fixture_fact = c.whole(
        root / "tests/public_tensor_autograd_main3908_frontend_v1/autograd-fixtures.json",
        exp["current_fixture_identity"] if exp is not None else (
        sqrt["current_fixture_identity"] if sqrt is not None else
        (square["current_fixture_identity"] if square is not None else
        (division["current_fixture_identity"] if division is not None else
        (extension["current_fixture_identity"])))))
    inputs[fixture_fact["path"]] = fixture_fact

    if exp is not None:
        c.need(c.identity(fixture_raw) == exp["current_fixture_identity"],
               "entire physical88-case Exp fixture before any historical projection")
        fixture_raw = exp["complete_parent_fixture"].encode("ascii", "strict")
        c.need(c.identity(fixture_raw) == exp["parent_fixture_identity"],
               "complete80-case Sqrt fixture and every original token")
    if sqrt is not None:
        c.need(c.identity(fixture_raw) == sqrt["current_fixture_identity"]
               and sqrt["parent_fixture_identity"] == square["current_fixture_identity"],
               "whole actual80 fixture joined to exact72-case Square beforeimage")
        fixture_raw = sqrt["complete_parent_fixture"].encode("ascii", "strict")
        c.need(c.identity(fixture_raw) == square["current_fixture_identity"],
               "entire original Square fixture preserves every token and value")
    if square is not None:
        c.need(c.identity(fixture_raw) == square["current_fixture_identity"]
               and square["parent_fixture_identity"] == division["current_fixture_identity"],
               "whole actual72 fixture joined to exact64-case Div beforeimage")
        fixture_raw = square["complete_parent_fixture"].encode("ascii", "strict")
        c.need(c.identity(fixture_raw) == division["current_fixture_identity"],
               "entire original Div fixture preserves every token and value")
    if division is not None:
        c.need(c.identity(fixture_raw) == division["current_fixture_identity"]
               and division["parent_fixture_identity"] == extension["current_fixture_identity"],
               "whole actual64 fixture joined to exact56-case Sub beforeimage")
        fixture_raw = division["complete_parent_fixture"].encode("ascii", "strict")
        c.need(c.identity(fixture_raw) == extension["current_fixture_identity"],
               "entire verified original Sub fixture retains every token and value")
    previous.transform(c, parent_fixture_raw.decode("ascii"), fixture_raw.decode("ascii", "strict"),
        extension["complete_fixture_edits"])
    fixture = c.decode(fixture_raw)
    c.need(c.identity(parent_fixture_raw) == extension["parent_fixture_identity"]
           and len(parent_fixture["cases"]) == 48 and len(parent_fixture["host_rejections"]) == 20
           and fixture["cases"][:48] == parent_fixture["cases"]
           and fixture["host_rejections"][:20] == parent_fixture["host_rejections"]
           and set(fixture) == set(parent_fixture) | {"subtraction_extension"}
           and all(fixture[key] == value for key, value in parent_fixture.items()
                   if key not in ("cases", "host_rejections"))
           and len(fixture["cases"]) == 56 and len(fixture["host_rejections"]) == 26
           and fixture["host_rejections"][20:] == extension["complete_added_host_boundaries"]
           and [item["name"] for item in fixture["cases"][48:]] == extension["complete_added_case_names"],
           "all48 original cases, every zero-sign token and complete old obligations retained")
    baseline_raw, baseline_fact = c.whole(
        root / "tests/public_tensor_autograd_main3908_frontend_v1/baseline-fixtures.json",
        extension["baseline_fixture_identity"])
    inputs[baseline_fact["path"]] = baseline_fact
    actions = [action for case in fixture["cases"] for action in case["actions"]]
    new_actions = [action for case in fixture["cases"][48:] for action in case["actions"]]
    actual_counts = dict(cases=len(fixture["cases"]), actions=len(actions),
        captures=sum(action.get("expected") is not None for action in actions) + 2,
        host_rejections=len(fixture["host_rejections"]),
        native_refusals=sum("native_status" in action for action in actions),
        new_cases=8, new_actions=len(new_actions),
        new_captures=sum(action.get("expected") is not None for action in new_actions),
        grad_actions=sum(action["op"] == "grad" for action in actions))
    c.need(actual_counts == extension["complete_fixture_counts"]
           == dict(cases=56, actions=734, captures=402, host_rejections=26,
                   native_refusals=7, new_cases=8, new_actions=126, new_captures=68, grad_actions=138)
           and len(c.decode(baseline_raw)["cases"]) == 8
           and [action["native_status"] for action in actions if "native_status" in action]
               == [5, 2, 5, 2, 2, 10, 2],
           "entire new population and all original baseline/refusals remain mandatory")
    for action in new_actions:
        if action.get("expected") is not None:
            previous.expected_words(c, action["expected"])
    c.need(all(action["method"] in ("method", "operator")
               for action in new_actions if action["op"] == "sub")
           and sum(action["op"] == "sub_refusal" for action in new_actions) == 1
           and all(action["native_status"] == 2 and action["complete_Owner_rollback"] is True
                   for action in new_actions if action["op"] == "sub_refusal"),
           "explicit native method/operator, binary32 expectations and complete shape rollback")
    hia = extension["complete_current_HIA_source"]
    c.need(hia["source"] == contract["source"] and hia["native_image"] == contract["native"]
           and hia["Owner"] == contract["Owner"] and hia["request"] == [2, 2]
           and hia["created_kind"] == 2
           and hia["source_population"] == dict(functions=3908, objects=64, calls=43583, external_calls=32732)
           and hia["scope"]["HIA_modified"] is False
           and hia["scope"]["whole_transitive_closure_claimed"] is False
           and hia["scope"]["selected_full_functions"] == 180
           and hia["scope"]["whole_source_modules"] == 34
           and all(hia["scope"][key] is False for key in
               ("actual_native_executed", "actual_Torch_executed", "full_frontend_qualified")),
           "explicit complete original source evidence with unchanged native and limited closure")
    plan_item = spec["helper_sources"]["source_plan"]
    plan_raw, plan_fact = c.whole(package / "heptatorch" / plan_item["path"], hia["original_fixed_plan"])
    inputs[plan_fact["path"]] = plan_fact
    plan = c.decode(plan_raw)
    c.need(hia["original_fixed_plan"] == plan_item["identity"]
           and hia["original_current_ABI"] ==
               contract["production_files"]["tools/public_tensor_autograd_main3908_frontend_v1/current-ABI.json"]
           and plan["source"] == contract["source"] and plan["units_planned"] == 64
           and len(plan["unit_roster"]) == len(plan["unit_storage_receipts"]) == 64
           and plan["total_call_sites"] == 43583 and plan["predicted_external_call_sites"] == 32732
           and plan["predicted_external_call_sites"] < 32768
           and plan["unchanged_original_builder_limits"] == hia["original_builder_limits"]
           and plan["unchanged_original_packing_limits"] == hia["original_packing_limits"],
           "whole native64 plan, original limits and strict external call bound")
    source_namespace = "tools/current_runtime/main3884_call_forwarders_source_v1/"
    origins = hia["complete_module_origins"]
    c.need(len(origins) == len({row["path"] for row in origins}) == 34,
           "all34 unique complete native source modules")
    origin_map = {}
    for origin in origins:
        pin = {key: origin[key] for key in ("bytes", "sha256")}
        ordinal = origin["ordinal"]
        c.need(type(ordinal) is int and 0 <= ordinal < 64, "original source unit ordinal")
        planned = plan["unit_roster"][ordinal]
        storage = plan["unit_storage_receipts"][ordinal]
        c.need(planned["path"] == origin["path"] == storage["path"]
               and planned["name"] == origin["name"] == storage["name"]
               and planned["source"] == pin == {key: storage[key] for key in ("bytes", "sha256")}
               and storage["blob_sha"] == origin["blob_sha"] and storage["ordinal"] == ordinal
               and origin["whole_readback"] is True and storage["whole_readback"] is True,
               "whole current source module joins its original plan and storage")
        path = source_namespace + origin["path"]
        origin_map[path] = origin
        if path not in modules:
            whole, whole_fact = c.whole(native / path, pin)
            modules[path] = whole
            inputs[whole_fact["path"]] = whole_fact
        c.need(c.identity(modules[path]) == pin, "complete selected module including earlier reads")
    support = plan["unit_roster"][63]
    c.need(support["name"] == "owners" and support["path"] == "units/owners.hepta"
           and support["source"] == hia["Owner"] and support["functions"] == 10,
           "original whole ten-definition Owner source")
    owner_path = source_namespace + support["path"]
    owner_raw, owner_fact = c.whole(native / owner_path, hia["Owner"])
    inputs[owner_fact["path"]] = owner_fact
    c.need(owner_raw == hia["complete_support_module"].encode("ascii", "strict"),
           "whole original persistent Owner source is unchanged")
    rows = hia["complete_selected_functions"]
    bodies = {row["name"]: row for row in rows}
    original = {row["name"]: row for row in abi["complete_selected_functions"]}
    c.need(len(bodies) == len(rows) == 180, "all180 complete selected functions without duplicates")
    for row in rows:
        body = row["body"].encode("ascii", "strict")
        whole = modules[row["module"]]
        origin = origin_map[row["module"]]
        c.need(type(row["offset"]) is int and row["offset"] >= 0
               and row["name"] in origin["complete_selected_definitions"]
               and whole[row["offset"]:row["offset"] + len(body)] == body
               and body.endswith(b"end\n")
               and c.identity(body) == {key: row[key] for key in ("bytes", "sha256")}
               and previous.signature(c, row["name"], row["body"]) == row["ABI"],
               "whole original typed body at its exact source byte span: " + row["name"])
        names = [name.decode("ascii") for name in re.findall(rb'\{"function":"([A-Za-z0-9_]+)"\}', body)]
        c.need(sorted(set(names)) == row["callees"]
               and [[name, names.count(name)] for name in sorted(set(names))]
                    == row["complete_callee_multiplicities"],
               "every original direct call with exact multiplicity: " + row["name"])
        if row["name"] in original:
            old = original[row["name"]]
            c.need(all(row[key] == old[key] for key in
                       ("name", "module", "offset", "body", "bytes", "sha256", "ABI"))
                   and row["callees"] == sorted(set(old["callees"])),
                   "existing selected221 body/typed interface unchanged; explicit callee ordering")
    for path, origin in origin_map.items():
        c.need(sorted(row["name"] for row in rows if row["module"] == path)
               == sorted(origin["complete_selected_definitions"]),
               "whole module's complete declared selected-body population")
    outside = sorted({name for row in rows for name in row["callees"] if name not in bodies})
    c.need(outside == hia["unexpanded_unchanged_callees"],
           "all unexpanded successors explicit; no invented transitive closure")
    routes = hia["complete_explicit_routes"]
    c.need(len(routes["outer"]) == 31 and routes["outer"][0] == "command"
           and routes["outer"][-1] == "rankn_expand225_previous_command"
           and set(routes["UA"]) == {"ua2071_command", "ua2077_command", "ua2019_command"}
           and routes["forward"] == ["binary", "f64binaryad_previous_binary",
               "f64inplacead_previous_binary", "halfscalar2975_previous_binary",
               "public_f64_binary", "half_mul_previous_binary", "f64_previous_binary",
               "scalar_binary", "subf"]
           and routes["backward"][0] == "partial_apply_node"
           and routes["backward"][-3:] ==
               ["partial_apply_node_gradient", "back_binary", "scalar_previous_back_binary"]
           and len(routes["arguments"]) == 14
           and routes["arguments"][0] == "command_argument"
           and routes["arguments"][-1] == "scalar_previous_command_argument",
           "complete fixed dispatcher, forward, backward and argument routes")
    sequences = [routes[key] for key in ("outer", "partial", "forward", "backward", "record", "arguments")]
    sequences.extend(routes["UA"].values())
    for sequence in sequences:
        for caller, callee in zip(sequence, sequence[1:]):
            c.need(caller in bodies and callee in bodies and callee in bodies[caller]["callees"],
                   "complete actual native call edge: " + caller + " -> " + callee)
    for entry, sequence in routes["UA"].items():
        c.need(sequence[0] == entry and sequence[-1] == "softmin_protocol_previous_command",
               "all actual dispatch families reach the original binary command boundary")
    required = [
        ("softmin_protocol_previous_command", "binary"),
        ("scalar_previous_back_binary", "incoming_gadd_first"),
        ("scalar_previous_back_binary", "incoming_gadd_second"),
        ("scalar_previous_back_binary", "negf"),
        ("incoming_gadd_first", "incoming_gadd"),
        ("incoming_gadd_second", "incoming_gadd"),
        ("subf", "addf"), ("record_body", "node_retain"),
        ("record_body", "saved_create"), ("node_release", "gradient_gc_enqueue")]
    for caller, callee in required:
        c.need(callee in bodies[caller]["callees"], "native arithmetic or ownership edge")
    c.need('v12:u64 = const() {"value":2}' in bodies["scalar_binary"]["body"]
           and 'v20:u64 = call(v15,v16) {"function":"subf"}' in bodies["scalar_binary"]["body"]
           and 'v3:u64 = bit.xor(v1,v2)' in bodies["subf"]["body"]
           and 'v2:u64 = const() {"value":2147483648}' in bodies["subf"]["body"]
           and 'v225:u64 = const() {"value":2}' in bodies["scalar_previous_back_binary"]["body"]
           and 'v255:u64 = call(v239) {"function":"negf"}' in bodies["scalar_previous_back_binary"]["body"]
           and 'v169:u64 = call(v144,v152,v148) {"function":"put4"}' in bodies["incoming_gadd"]["body"]
           and 'v181:u64 = call(v180,v174) {"function":"addf"}' in bodies["incoming_gadd"]["body"],
           "operation2 is subtraction; right gradient flips sign and first incoming write keeps bits")
    admission = dict(schema="heptatorch.public.sub-complete-source-admission.v1",
        source_extension=c.identity(raw), current_API=extension["current_API_identity"],
        current_profile=extension["current_profile_identity"],
        current_fixture=extension["current_fixture_identity"],
        complete_original_methods_by_class=retained,
        complete_method_population=complete_method_population, appended_public_methods=2,
        appended_Runtime_methods=1, original_cases=48, appended_cases=8,
        complete_fixture_counts=actual_counts, original_baseline_cases=8,
        complete_HIA_bodies=180, complete_module_bindings=34, complete_Owner=owner_fact,
        complete_transitive_closure_reproved=False, native_executed=False,
        Torch_executed=False, numeric_qualified=False,
        original_numeric_assertions_removed=False, actual_zero_values_normalized=False,
        new_matmul_or_retain_grad_qualification=False, higher_order_autograd_claimed=False)
    return dict(schema="heptatorch.public.sub-verified-beforeimages.v1",
        complete_parent_API=parent_api, parent_API_identity=extension["parent_API_identity"],
        complete_parent_profile=parent_profile,
        parent_profile_identity=extension["parent_profile_identity"],
        complete_parent_fixture=extension["complete_parent_fixture"],
        parent_fixture_identity=extension["parent_fixture_identity"],
        current_API_identity=extension["current_API_identity"],
        current_profile_identity=extension["current_profile_identity"],
        current_fixture_identity=extension["current_fixture_identity"],
        source_extension_identity=c.identity(raw), admission=admission)
