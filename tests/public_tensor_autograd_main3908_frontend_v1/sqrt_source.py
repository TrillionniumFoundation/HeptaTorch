"""Bind complete native F32 sqrt sources and exact verified Square beforeimages."""
import ast
import re


def bind(c, root, native, package, contract, abi, api, spec, modules, inputs, previous, *, exp=None):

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
    raw, fact = c.whole(namespace / "sqrt-extension.json",
        contract["sqrt_extension"]["source_extension"])
    inputs[fact["path"]] = fact
    extension = c.decode(raw)
    c.need(extension["schema"] == "heptatorch.public.tensor-sqrt-main3908-source-extension.v1"
           and extension["source"] == abi["source"] == contract["source"]
           and extension["native"] == contract["native"]
           and extension["Owner"] == abi["Owner"] == contract["Owner"]
           and extension["parent_Square_publication"] == "60f9b939a655307a00fe84bac2ac17e4fd583602"
           and extension["domain"] == dict(dtype="F32", ranks=[0, 1, 2, 3, 4],
               public_methods=["sqrt"], request=[3, 11], created_graph_kind=11,
               first_order_only=True, operands="one live same-Runtime Tensor object",
               native_shape_and_layout=True,
               sqrt_output_becomes_matmul_operand=False,
               sqrt_output_becomes_retain_grad_target=False,
               Python_numerical_or_gradient_fallback=False)
           and extension["actual_values_normalized"] is False
           and all(extension[key] is False for key in
               ("native_executed", "Torch_executed", "CPython_executed",
                "numeric_qualified", "full_frontend_qualified")),
           "source-only native F32 public3/11, kind11 and unchanged runtime domain")
    parent_api = extension["complete_parent_API"]
    parent_profile = extension["complete_parent_profile"]
    current_api = api.decode("utf-8", "strict")
    current_profile, profile_fact = c.whole(
        package / "heptatorch/profiles/tensor_f32_autograd_main3908_v1.json",
        exp["current_profile_identity"] if exp is not None else (
        extension["current_profile_identity"]))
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
    c.need(c.identity(api) == extension["current_API_identity"]
           and c.identity(parent_api.encode("ascii", "strict")) == extension["parent_API_identity"]
           and c.identity(parent_profile.encode("ascii", "strict")) == extension["parent_profile_identity"]
           and current_profile == extension["complete_current_profile"].encode("ascii", "strict")
           and c.decode(current_profile) == spec,
           "entire sqrt API/profile and immutable complete Square beforeimages")
    previous.transform(c, parent_api, current_api, extension["complete_API_edits"])
    previous.transform(c, parent_profile, current_profile.decode("ascii"),
        extension["complete_profile_edits"])
    added = {"Tensor": {("sqrt", 0)}, "Runtime": {("_sqrt", 0)},
             "NativeError": set()}
    retained = {}
    for name, names in added.items():
        before = previous.methods(c, parent_api, name)
        after = previous.methods(c, current_api, name)
        c.need(set(after) - set(before) == names and set(before) <= set(after)
               and all(after[key] == value for key, value in before.items()),
               "all original class methods including duplicate grad and NativeError.__init__ retained: " + name)
        retained[name] = len(before)
    c.need(retained == dict(Tensor=35, Runtime=43, NativeError=1),
           "all seventy-nine original ClassDef.body methods with explicit class population")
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
        original_class_methods=retained, current_class_methods=dict(Tensor=36, Runtime=44, NativeError=1),
        original_class_method_count=sum(retained.values()), current_class_method_count=81,
        separately_preserved_local_functions=["_decode.pairs"],
        complete_original_decode=decode_sources[0], complete_current_decode=decode_sources[1],
        complete_original_nested_pairs=pairs_sources[0], complete_current_nested_pairs=pairs_sources[1],
        original_indented_definitions_including_local_pairs=80,
        current_indented_definitions_including_local_pairs=82,
        previous_NativeError_2_classification_reproduced_by_source_only=True,
        actual_runtime_or_numeric_qualification=False)
    tensor = previous.methods(c, current_api, "Tensor")
    runtime = previous.methods(c, current_api, "Runtime")
    c.need(tensor[("sqrt", 0)] == "def sqrt(self):\n        \"\"\"Compute the square root through the native F32 unary operation.\"\"\"\n        return self._live()._sqrt(self)",
           "one native Sqrt Tensor method and original live boundary")
    expected_method = "def _sqrt(self, value):\n        with self._lock:\n            self._check_open()\n            self._drain_locked()\n            self._require_tensor(value)\n            record, = self._exchange_locked([(3, 11, value._handle)])\n            result = self._adopt_locked(record)\n            try:\n                self._metadata_locked(result)\n                return result\n            except BaseException as primary:\n                try:\n                    result.close()\n                except BaseException as cleanup:\n                    primary.add_note(\"sqrt metadata failure cleanup: \" + type(cleanup).__name__ + \": \" + str(cleanup))\n                raise"
    c.need(runtime[("_sqrt", 0)] == expected_method,
           "single native request, same-Owner input, adoption, metadata and honest cleanup")
    expected_spec = c.decode(parent_profile.encode("ascii"))
    expected_spec["domain"]["sqrt"] = "public3 operation11; shape-preserving native F32 square root"
    expected_spec["autograd_contract"]["ordinary_operations"].append("sqrt")
    expected_spec["autograd_contract"]["created_node_operations"].append(11)
    expected_spec["autograd_contract"]["metadata_dtype_origin"] = "F32-closed creation/add/sum/mul/relu/matmul/neg/abs/sub/div/square/sqrt/gradient domain, fixed by this source-owned profile; public13 itself has no dtype or graph-kind field"
    expected_extension = c.decode(r'''{
  "schema": "heptatorch.public.tensor-main3908.sqrt-spec.v1",
  "source_only": true,
  "public_methods": [
    "Tensor.sqrt"
  ],
  "runtime_method": "Runtime._sqrt",
  "request": [
    3,
    11
  ],
  "created_graph_kind": 11,
  "operands": "one live same-Runtime F32 Tensor; no arguments, out keyword, in-place update, host positivity filter, or Python arithmetic fallback",
  "forward_dispatch": "public3 -> native_parameterized_elu_unary -> original unary wrappers -> half_sign_previous_unary -> wide_neg_previous_unary -> half_neg_previous_unary -> unary_value -> sqrtf",
  "backward_dispatch": "partial_apply_node -> original apply-node wrappers -> partial_apply_node_gradient -> back_unary -> divf(upstream,mulf(0x40000000,outputword)) -> gadd",
  "finite_forward": "sqrtf(input) uses the original isqrt64 integer root and packf round-to-nearest-even pipeline",
  "finite_backward": "divf(upstream,mulf(0x40000000,output)); output is already rounded by the forward operation and both arithmetic calls keep their original order",
  "shape": "unchanged native rank and shape; existing tnew/tget layout; no new public stride or view operation",
  "dtype": "F32",
  "ranks": [
    0,
    1,
    2,
    3,
    4
  ],
  "first_order_only": true,
  "saved_output": "record_body kind11 saves output Storage/Version at descriptor+296; original parent node_retain and Saved references remain unchanged",
  "saved_preflight": "mark_graph -> history_preflight_saved -> history_original_partial_check_node -> graph_saved_check -> so_saved_check; released Saved and version errors are not intercepted or normalized",
  "release": "unchanged release_backward_saved_body, saved_release, node_release and public41",
  "forward_zero_rule": "sqrtf returns the original positive or negative zero word before sign rejection",
  "forward_nonfinite_source_rule": "all NaN input words and every negative nonzero input including negative infinity return 0x7fc00000; positive infinity returns itself",
  "gradient_zero_rule": "unchanged mulf/divf sign and zero-denominator branches, followed by incoming_gadd first-write word preservation; zero-input backward is not qualified by the new finite fixture",
  "source_word_model": "bounded NON_NATIVE arithmetic evidence only, never imported by the public API",
  "nonfinite_runtime_or_Torch_equivalence_qualified": false,
  "zero_input_backward_qualified": false,
  "existing_methods_unchanged": true,
  "existing_grad_cache_unchanged": true,
  "sqrt_results_not_matmul_operands": true,
  "sqrt_results_not_new_retain_grad_targets": true,
  "new_owner_or_session_implementation": false,
  "Python_gradient_math": false,
  "actual_native_executed": false,
  "actual_reference_executed": false,
  "actual_lifecycle_qualified": false
}'''.encode("ascii"))
    expected_spec["sqrt_extension"] = expected_extension
    c.need(spec == expected_spec and extension["complete_profile_extension"] == expected_extension
           and spec["autograd_contract"]["higher_order_autograd"] is False,
           "only exact native sqrt fields added to the complete Square profile")
    parent_fixture_raw = extension["complete_parent_fixture"].encode("ascii", "strict")
    parent_fixture = c.decode(parent_fixture_raw)
    fixture_raw, fixture_fact = c.whole(
        root / "tests/public_tensor_autograd_main3908_frontend_v1/autograd-fixtures.json",
        exp["current_fixture_identity"] if exp is not None else (
        extension["current_fixture_identity"]))
    inputs[fixture_fact["path"]] = fixture_fact

    if exp is not None:
        c.need(c.identity(fixture_raw) == exp["current_fixture_identity"],
               "entire physical88-case Exp fixture before any historical projection")
        fixture_raw = exp["complete_parent_fixture"].encode("ascii", "strict")
        c.need(c.identity(fixture_raw) == exp["parent_fixture_identity"],
               "complete80-case Sqrt fixture and every original token")
    previous.transform(c, parent_fixture_raw.decode("ascii"), fixture_raw.decode("ascii", "strict"),
        extension["complete_fixture_edits"])
    fixture = c.decode(fixture_raw)
    c.need(c.identity(parent_fixture_raw) == extension["parent_fixture_identity"]
           and len(parent_fixture["cases"]) == 72 and len(parent_fixture["host_rejections"]) == 35
           and fixture["cases"][:72] == parent_fixture["cases"]
           and fixture["host_rejections"][:35] == parent_fixture["host_rejections"]
           and set(fixture) == set(parent_fixture) | {"sqrt_extension"}
           and all(fixture[key] == value for key, value in parent_fixture.items()
                   if key not in ("cases", "host_rejections"))
           and len(fixture["cases"]) == 80 and len(fixture["host_rejections"]) == 38
           and fixture["host_rejections"][35:] == extension["complete_added_host_boundaries"]
           and [item["name"] for item in fixture["cases"][72:]] == extension["complete_added_case_names"],
           "all72 original cases, every zero-sign token and complete old obligations retained")
    baseline_raw, baseline_fact = c.whole(
        root / "tests/public_tensor_autograd_main3908_frontend_v1/baseline-fixtures.json",
        extension["baseline_fixture_identity"])
    inputs[baseline_fact["path"]] = baseline_fact
    actions = [action for case in fixture["cases"] for action in case["actions"]]
    new_actions = [action for case in fixture["cases"][72:] for action in case["actions"]]
    actual_counts = dict(cases=len(fixture["cases"]), actions=len(actions),
        captures=sum(action.get("expected") is not None for action in actions) + 2,
        host_rejections=len(fixture["host_rejections"]),
        native_refusals=sum("native_status" in action for action in actions),
        new_cases=8, new_actions=len(new_actions),
        new_captures=sum(action.get("expected") is not None for action in new_actions),
        grad_actions=sum(action["op"] == "grad" for action in actions))
    c.need(actual_counts == extension["complete_fixture_counts"]
           == dict(cases=80, actions=1036, captures=558, host_rejections=38,
                   native_refusals=8, new_cases=8, new_actions=91, new_captures=46, grad_actions=191)
           and len(c.decode(baseline_raw)["cases"]) == 8
           and [action["native_status"] for action in actions if "native_status" in action]
               == [5, 2, 5, 2, 2, 10, 2, 2],
           "entire new population and all original baseline/refusals remain mandatory")
    for action in new_actions:
        if action.get("expected") is not None:
            previous.expected_words(c, action["expected"])
    sqrt_actions = [action for action in new_actions if action["op"] == "sqrt"]
    c.need(len(sqrt_actions) == 9
               and all(set(action) == {"op", "id", "input", "expected"} for action in sqrt_actions)
               and not any("native_status" in action for action in new_actions),
           "nine explicit method-only native Sqrt requests and no invented new native refusal")
    hia = extension["complete_current_HIA_source"]
    c.need(hia["source"] == contract["source"] and hia["native_image"] == contract["native"]
           and hia["Owner"] == contract["Owner"] and hia["request"] == [3, 11]
           and hia["created_kind"] == 11
           and hia["source_population"] == dict(functions=3908, objects=64, calls=43583, external_calls=32732)
           and hia["scope"]["HIA_modified"] is False
           and hia["scope"]["whole_transitive_closure_claimed"] is False
           and hia["scope"]["selected_full_functions"] == 279
           and hia["scope"]["whole_source_modules"] == 42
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
    c.need(len(origins) == len({row["path"] for row in origins}) == 42,
           "all42 unique complete native source modules")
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
    c.need(len(bodies) == len(rows) == 279, "all279 complete selected functions without duplicates")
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
    expected_routes = c.decode(r'''{
  "outer": [
    "command",
    "mse3602_previous_command",
    "l1loss3595_previous_command",
    "default_scalar_previous_command",
    "classnll3410_previous_command",
    "scalartype3294_previous_command",
    "rankn_inplace_not_previous_command",
    "rankn_i64_gcd_lcm_previous_command",
    "rankn_typed_classify_previous_command",
    "rankn_logical_not_previous_command",
    "rankn_logical_binary_previous_command",
    "stridedretain60025_previous_command",
    "rankn_mixed_compare_previous_command",
    "rankn_minmax_previous_command",
    "rankn_clone_ad_previous_command",
    "stridedlayout60021_previous_command",
    "rankn_logical_reduce_previous_command",
    "rankn_to_copy_previous_command",
    "rankn_arg_reduce_previous_command",
    "stridedchain2409_previous_command",
    "strided60015_previous_command",
    "rankn_strided60014_previous_command",
    "rankn_triwrite60013_overlap_previous_command",
    "rankn_triwrite60013_previous_command",
    "rankn_triidx60012_previous_command",
    "triangle60011_previous_command",
    "rankn_triangle60010_previous_command",
    "tsgd229_previous_command",
    "rankn_unfold227_previous_command",
    "rankn_repeat226_previous_command",
    "rankn_expand225_previous_command"
  ],
  "UA": {
    "ua2071_command": [
      "ua2071_command",
      "tb221_previous_command",
      "tb220_previous_command",
      "tvjp216_previous_command",
      "typed_view_vjp_common_previous_command",
      "rankn_adview_common_previous_command",
      "rankn_as_strided_vjp_base_previous_command",
      "rankn_vjp_geometry_previous_command",
      "rankn_as_strided_vjp_overlap_previous_command",
      "rankn_as_strided_vjp_previous_command",
      "rankn_flip_rawbool_previous_command",
      "scalar_float_fill_previous_command",
      "rankn_flip_previous_command",
      "scalar_i64_decimal_previous_command",
      "rankn_clone_common_previous_command",
      "rankn_relu_previous_command",
      "rankn_half_arithmetic_previous_command",
      "unified_float_previous_command",
      "rankn_half_unary_previous_command",
      "rankn_half_classify_previous_command",
      "rankn_half_compare_previous_command",
      "rankn_float_copysign_previous_command",
      "rankn_float_classify_previous_command",
      "rankn_float_compare_previous_command",
      "rankn_f64_unary_previous_command",
      "rankn_f32_unary_previous_command",
      "rankn_f32_division_previous_command",
      "rankn_f64_division_previous_command",
      "rankn_f64_binary_previous_command",
      "rankn_f32_binary_previous_command",
      "rankn_fill_previous_command",
      "rankn_gather_previous_command",
      "rankn_shape_views_previous_command",
      "rankn_index_views_previous_command",
      "rankn_views_previous_command",
      "rankn_i64_bitwise_previous_command",
      "rankn_i64_unary_previous_command",
      "rankn_join_previous_command",
      "rankn_index_select_previous_command",
      "rankn_i64_compare_previous_command",
      "rankn_i64_multi_previous_command",
      "rankn_i64_dim_previous_command",
      "rankn_i64_default_previous_command",
      "rankn_i64_binary_previous_command",
      "rankn_i64_reduce_previous_command",
      "rankn_previous_command",
      "is_set_to_previous_command",
      "memory_formats_previous_command",
      "targeted_grad_previous_command",
      "softmin_protocol_previous_command"
    ],
    "ua2077_command": [
      "ua2077_command",
      "tad218_previous_command",
      "rankn_transpose_copy_previous_command",
      "typed_autograd217_previous_command",
      "tvjp216_previous_command",
      "typed_view_vjp_common_previous_command",
      "rankn_adview_common_previous_command",
      "rankn_as_strided_vjp_base_previous_command",
      "rankn_vjp_geometry_previous_command",
      "rankn_as_strided_vjp_overlap_previous_command",
      "rankn_as_strided_vjp_previous_command",
      "rankn_flip_rawbool_previous_command",
      "scalar_float_fill_previous_command",
      "rankn_flip_previous_command",
      "scalar_i64_decimal_previous_command",
      "rankn_clone_common_previous_command",
      "rankn_relu_previous_command",
      "rankn_half_arithmetic_previous_command",
      "unified_float_previous_command",
      "rankn_half_unary_previous_command",
      "rankn_half_classify_previous_command",
      "rankn_half_compare_previous_command",
      "rankn_float_copysign_previous_command",
      "rankn_float_classify_previous_command",
      "rankn_float_compare_previous_command",
      "rankn_f64_unary_previous_command",
      "rankn_f32_unary_previous_command",
      "rankn_f32_division_previous_command",
      "rankn_f64_division_previous_command",
      "rankn_f64_binary_previous_command",
      "rankn_f32_binary_previous_command",
      "rankn_fill_previous_command",
      "rankn_gather_previous_command",
      "rankn_shape_views_previous_command",
      "rankn_index_views_previous_command",
      "rankn_views_previous_command",
      "rankn_i64_bitwise_previous_command",
      "rankn_i64_unary_previous_command",
      "rankn_join_previous_command",
      "rankn_index_select_previous_command",
      "rankn_i64_compare_previous_command",
      "rankn_i64_multi_previous_command",
      "rankn_i64_dim_previous_command",
      "rankn_i64_default_previous_command",
      "rankn_i64_binary_previous_command",
      "rankn_i64_reduce_previous_command",
      "rankn_previous_command",
      "is_set_to_previous_command",
      "memory_formats_previous_command",
      "targeted_grad_previous_command",
      "softmin_protocol_previous_command"
    ],
    "ua2019_command": [
      "ua2019_command",
      "tvjp216_previous_command",
      "typed_view_vjp_common_previous_command",
      "rankn_adview_common_previous_command",
      "rankn_as_strided_vjp_base_previous_command",
      "rankn_vjp_geometry_previous_command",
      "rankn_as_strided_vjp_overlap_previous_command",
      "rankn_as_strided_vjp_previous_command",
      "rankn_flip_rawbool_previous_command",
      "scalar_float_fill_previous_command",
      "rankn_flip_previous_command",
      "scalar_i64_decimal_previous_command",
      "rankn_clone_common_previous_command",
      "rankn_relu_previous_command",
      "rankn_half_arithmetic_previous_command",
      "unified_float_previous_command",
      "rankn_half_unary_previous_command",
      "rankn_half_classify_previous_command",
      "rankn_half_compare_previous_command",
      "rankn_float_copysign_previous_command",
      "rankn_float_classify_previous_command",
      "rankn_float_compare_previous_command",
      "rankn_f64_unary_previous_command",
      "rankn_f32_unary_previous_command",
      "rankn_f32_division_previous_command",
      "rankn_f64_division_previous_command",
      "rankn_f64_binary_previous_command",
      "rankn_f32_binary_previous_command",
      "rankn_fill_previous_command",
      "rankn_gather_previous_command",
      "rankn_shape_views_previous_command",
      "rankn_index_views_previous_command",
      "rankn_views_previous_command",
      "rankn_i64_bitwise_previous_command",
      "rankn_i64_unary_previous_command",
      "rankn_join_previous_command",
      "rankn_index_select_previous_command",
      "rankn_i64_compare_previous_command",
      "rankn_i64_multi_previous_command",
      "rankn_i64_dim_previous_command",
      "rankn_i64_default_previous_command",
      "rankn_i64_binary_previous_command",
      "rankn_i64_reduce_previous_command",
      "rankn_previous_command",
      "is_set_to_previous_command",
      "memory_formats_previous_command",
      "targeted_grad_previous_command",
      "softmin_protocol_previous_command"
    ]
  },
  "arguments": [
    "command_argument",
    "mainsaved6_previous_command_argument",
    "ranknf64legacy3_previous_command_argument",
    "rankndetach3227_previous_command_argument",
    "ranknmmad3128_previous_command_argument",
    "f64zero3143_previous_argument",
    "f64clonejoin_previous_argument",
    "f64sgd2971_previous_command_argument",
    "ranknmm_restore_v1_previous_argument",
    "int64mm_v1_previous_argument",
    "halfmmad2962_previous_command_argument",
    "trainingf64_previous_command_argument",
    "unifiedhalf2876_previous_command_argument",
    "scalar_previous_command_argument"
  ],
  "parameterized": [
    "native_parameterized_elu_unary",
    "softmin_previous_parameterized_unary",
    "rrelu_previous_parameterized_unary",
    "gelu_previous_parameterized_unary",
    "celu_previous_parameterized_unary",
    "nan_to_num_previous_parameterized_unary",
    "prelu_previous_parameterized_unary",
    "glu_previous_parameterized_unary",
    "logsigmoid_previous_parameterized_unary",
    "softplus_previous_parameterized_unary",
    "native_parameterized_threshold_unary",
    "shrink_previous_parameterized_unary",
    "native_parameterized_leaky_unary",
    "native_parameterized_hardtanh_unary",
    "unary"
  ],
  "unary": [
    "unary",
    "ranknf64legacy3_previous_unary",
    "f64inplacead_previous_unary",
    "halfgraph2914_previous_unary",
    "f64ad_previous_unary",
    "trans64_2448_previous_unary",
    "negative_layout_previous_unary",
    "rsqrt_previous_unary",
    "expm1_previous_unary",
    "selu_previous_unary",
    "mish_previous_unary",
    "tanhshrink_previous_unary",
    "softsign_previous_unary",
    "silu_previous_unary",
    "hard_sigmoid_swish_previous_unary",
    "f64_sqrt_previous_unary",
    "clamp_activation_previous_unary",
    "leaky_relu_previous_unary",
    "half_log_previous_unary",
    "half_exp_previous_unary",
    "half_tanh_previous_unary",
    "half_sigmoid_previous_unary",
    "half_view_abs_previous_unary",
    "half_sqrt_previous_unary",
    "half_reciprocal_previous_unary",
    "half_square_previous_unary",
    "half_sign_previous_unary",
    "wide_neg_previous_unary",
    "half_neg_previous_unary",
    "unary_value",
    "sqrtf"
  ],
  "backward": [
    "partial_apply_node",
    "mse3608_previous_partial_apply_node",
    "classnll3410_previous_partial_apply_node",
    "triangle60011_previous_partial_apply_node",
    "rsqrt_previous_apply_node",
    "expm1_previous_apply_node",
    "rrelu_previous_apply_node",
    "gelu_previous_apply_node",
    "celu_previous_apply_node",
    "nan_to_num_previous_apply_node",
    "prelu_previous_apply_node",
    "selu_previous_apply_node",
    "glu_previous_apply_node",
    "mish_previous_apply_node",
    "tanhshrink_previous_apply_node",
    "softsign_previous_apply_node",
    "logsigmoid_previous_apply_node",
    "silu_previous_apply_node",
    "softplus_previous_apply_node",
    "shrink_previous_apply_node",
    "hard_sigmoid_swish_previous_apply_node",
    "parameterized_elu_previous_apply_node",
    "parameterized_threshold_previous_apply_node",
    "parameterized_leaky_previous_apply_node",
    "parameterized_hardtanh_previous_apply_node",
    "clamp_activation_previous_apply_node",
    "leaky_relu_previous_apply_node",
    "sd_previous_partial_apply_node",
    "shape_previous_partial_apply_node",
    "view_previous_partial_apply_node",
    "to_original_partial_apply_node",
    "dtype_original_partial_apply_node",
    "partial_apply_node_gradient",
    "back_unary"
  ],
  "record": [
    "record",
    "view_previous_record",
    "mixed_original_record",
    "history_original_record",
    "record_body"
  ],
  "saved_create": [
    "record_body",
    "saved_create"
  ],
  "saved_storage": [
    "release_backward_saved",
    "dtype_original_release_backward_saved",
    "release_backward_saved_body",
    "saved_release"
  ],
  "saved_release": [
    "release_backward_saved",
    "dtype_mask_release",
    "binary_saved_release",
    "node_release"
  ],
  "backward_controller": [
    "backward_command",
    "main3692compat_previous_backward_command",
    "ranknf64suffix_previous_backward_command",
    "ranknmmad3128_previous_backward_command",
    "view_previous_backward_command",
    "backward_execute",
    "halfmmad2962_previous_backward_execute",
    "unifiedhalf2876_previous_backward_execute",
    "f64ad_previous_backward_execute",
    "dtype_original_backward_execute",
    "release_backward_saved"
  ],
  "apply": [
    "backward_command",
    "main3692compat_previous_backward_command",
    "ranknf64suffix_previous_backward_command",
    "ranknmmad3128_previous_backward_command",
    "view_previous_backward_command",
    "backward_execute",
    "halfmmad2962_previous_backward_execute",
    "unifiedhalf2876_previous_backward_execute",
    "f64ad_previous_backward_execute",
    "dtype_original_backward_execute",
    "gradient_apply",
    "partial_apply_node"
  ],
  "preflight": [
    "backward_command",
    "main3692compat_previous_backward_command",
    "ranknf64suffix_previous_backward_command",
    "ranknmmad3128_previous_backward_command",
    "view_previous_backward_command",
    "backward_execute",
    "halfmmad2962_previous_backward_execute",
    "unifiedhalf2876_previous_backward_execute",
    "f64ad_previous_backward_execute",
    "dtype_original_backward_execute",
    "mark_graph",
    "history_preflight_saved",
    "history_original_partial_check_node",
    "graph_saved_check",
    "so_saved_check"
  ],
  "mark": [
    "mark_graph",
    "partial_mark"
  ],
  "sqrt_math": [
    "sqrtf",
    "isqrt64"
  ],
  "sqrt_pack": [
    "sqrtf",
    "packf",
    "shrjam"
  ],
  "accumulation": [
    "back_unary",
    "gadd",
    "incoming_gadd"
  ],
  "merge": [
    "gradient_apply",
    "gradient_finish",
    "incoming_merge_edge"
  ],
  "prepare": [
    "gradient_apply",
    "gradient_prepare",
    "gradient_direct"
  ],
  "public_saved": [
    "saved_public_check",
    "public_saved"
  ],
  "canonical": [
    "gradient_get_public",
    "ranknmmad3128_previous_gradient_get_public",
    "main3722retain_selected",
    "ranknmmad3128_selected",
    "main3692dag_ranknf32dag_selected",
    "main3692dag_ranknf32dag_graph",
    "publish_tensor",
    "gradient_binding",
    "gradient_assign",
    "node_retain",
    "node_release",
    "graph_parent_at",
    "gradient_parent_count",
    "history_route_new_edges",
    "binary_saved_bind"
  ],
  "arithmetic": [
    "valid",
    "valid_f32",
    "tensor_dtype",
    "dptr",
    "tnew",
    "tget",
    "taddr",
    "integer_pointwise_layout",
    "mulf",
    "packf",
    "shrjam",
    "addf",
    "gradient_accumulate",
    "incoming_adopt_gradient",
    "scalar_add_preserving_bits",
    "history_accumulator_target",
    "ua_family",
    "command_argument",
    "mse3608_selected",
    "sqrtf",
    "isqrt64",
    "divf",
    "backward_getw"
  ],
  "lifetime": [
    "record_body",
    "saved_create",
    "so_slot_new",
    "so_slot_lookup",
    "so_storage_live",
    "so_storage_retain",
    "so_version_live",
    "so_version_retain",
    "node_retain",
    "node_release",
    "release_backward_saved_body",
    "saved_release",
    "so_saved_live",
    "so_storage_release",
    "so_version_release",
    "so_slot_drop",
    "hold_release"
  ]
}'''.encode("ascii"))
    c.need(routes == expected_routes,
           "every fixed original dispatcher, legacy unary, Saved, preflight and canonical route")
    edges = hia["complete_direct_call_edges"]
    c.need(len(edges) == 343 and len({(edge["role"], edge["from"], edge["to"]) for edge in edges}) == 343,
           "all343 original direct edges including explicitly named route families")
    for edge in edges:
        caller, callee = edge["from"], edge["to"]
        c.need(caller in bodies and callee in bodies and callee in bodies[caller]["callees"],
               "whole original native call edge: " + caller + " -> " + callee)
    expected_branches = c.decode(r'''[
  [
    "public3",
    "softmin_protocol_previous_command",
    "v465:u64 = const() {\"value\":3}\n  v466:bool = compare.eq(v458,v465)",
    "\"function\":\"native_parameterized_elu_unary\""
  ],
  [
    "F32admission",
    "half_neg_previous_unary",
    "\"function\":\"valid_f32\"",
    "v24:u64 = const() {\"value\":11}",
    "v26:u64 = const() {\"value\":15}",
    "v47:u64 = call(v37,v41,v43,v46) {\"function\":\"tnew\"}",
    "v98:u64 = call(v79,v94) {\"function\":\"unary_value\"}",
    "v103:u64 = call(v86,v90,v87,v88,v102) {\"function\":\"record\"}"
  ],
  [
    "specificOperation",
    "unary_value",
    "v19:u64 = const() {\"value\":11}\n  v20:bool = compare.eq(v16,v19)\n  branch v20 b5(v17)",
    "v25:u64 = call(v22) {\"function\":\"sqrtf\"}"
  ],
  [
    "sqrtSpecials",
    "sqrtf",
    "v6:bool = compare.gt(v4,v5)\n  branch v6 b1() b2(v2,v4)",
    "v11:u64 = const() {\"value\":2143289344}",
    "v13:bool = compare.eq(v10,v12)\n  branch v13 b3(v9) b4(v9,v10)",
    "block b3(v14:u64)\n  ret(v14)",
    "v21:bool = compare.ne(v19,v20)\n  branch v21 b5() b6(v16,v17)",
    "v28:bool = compare.eq(v25,v27)\n  branch v28 b7(v24) b8(v24)"
  ],
  [
    "sqrtRoundedInteger",
    "sqrtf",
    "v100:u64 = const() {\"value\":29}",
    "v102:u64 = call(v101) {\"function\":\"isqrt64\"}",
    "v107:u64 = select(v104,v106,v102)",
    "v112:u64 = call(v108,v111,v107) {\"function\":\"packf\"}"
  ],
  [
    "sqrtIntegerBound",
    "isqrt64",
    "v2:u64 = const() {\"value\":4611686018427387904}",
    "v45:u64 = int.shr.checked(v43,v44)"
  ],
  [
    "legacyKind11",
    "partial_apply_node_gradient",
    "v43:u64 = const() {\"value\":11}",
    "v45:u64 = const() {\"value\":17}",
    "v57:u64 = call(v49,v50) {\"function\":\"back_unary\"}"
  ],
  [
    "orderedBackward",
    "back_unary",
    "v101:u64 = const() {\"value\":11}\n  v102:bool = compare.eq(v93,v101)",
    "v119:u64 = const() {\"value\":1073741824}\n  v120:u64 = call(v103,v104,v109) {\"function\":\"tget\"}\n  v121:u64 = call(v119,v120) {\"function\":\"mulf\"}\n  v122:u64 = call(v110,v121) {\"function\":\"divf\"}",
    "v279:u64 = call(v270,v273,v278,v277) {\"function\":\"gadd\"}"
  ],
  [
    "savedOutputKind",
    "record_body",
    "v384:u64 = const() {\"value\":11}\n  v385:bool = compare.eq(v357,v384)\n  v386:bool = bool.or(v383,v385)",
    "v681:u64 = const() {\"value\":296}",
    "v684:u64 = call(v659,v660,v683) {\"function\":\"saved_create\"}\n  v685:u64 = call(v659,v682,v684) {\"function\":\"putw\"}"
  ],
  [
    "saveVersion",
    "saved_create",
    "v66:u64 = call(v47,v48) {\"function\":\"tversion\"}\n  v67:u64 = call(v47,v65,v66) {\"function\":\"so_uput\"}"
  ],
  [
    "legacyFreed",
    "history_original_partial_check_node",
    "v15:u64 = const() {\"value\":328}",
    "v26:u64 = const() {\"value\":10}\n  v27:u64 = call(v20,v26) {\"function\":\"terror\"}",
    "v54:u64 = const() {\"value\":296}",
    "v57:u64 = call(v50,v56) {\"function\":\"graph_saved_check\"}"
  ],
  [
    "versionComparison",
    "so_saved_check",
    "v16:u64 = const() {\"value\":32}",
    "v19:u64 = const() {\"value\":16}",
    "v22:bool = compare.ne(v18,v21)\n  v23:u64 = const() {\"value\":5}"
  ],
  [
    "versionRefusalMapping",
    "graph_saved_check",
    "v10:u64 = const() {\"value\":5}",
    "v18:u64 = const() {\"value\":6}\n  v19:u64 = call(v12,v18) {\"function\":\"terror\"}"
  ],
  [
    "freedFlag",
    "release_backward_saved_body",
    "v9:u64 = const() {\"value\":296}",
    "v265:u64 = const() {\"value\":328}",
    "v267:u64 = const() {\"value\":1}\n  v268:u64 = call(v249,v266,v267) {\"function\":\"putw\"}"
  ],
  [
    "firstGradientWord",
    "incoming_gadd",
    "v169:u64 = call(v144,v152,v148) {\"function\":\"put4\"}",
    "v181:u64 = call(v180,v174) {\"function\":\"addf\"}"
  ],
  [
    "DAGSelectorExcludes11",
    "main3692dag_ranknf32dag_selected",
    "v8:u64 = const() {\"value\":25}\n  v9:bool = compare.eq(v7,v8)"
  ],
  [
    "lowRankGetter",
    "gradient_get_public",
    "v6:u64 = const() {\"value\":4}",
    "\"function\":\"ranknmmad3128_previous_gradient_get_public\""
  ]
]'''.encode("ascii"))
    c.need(hia["complete_branch_evidence"] == expected_branches,
           "all complete original operation-specific branch facts")
    for label, name, *fragments in expected_branches:
        c.need(name in bodies and all(fragment in bodies[name]["body"] for fragment in fragments),
               "exact original complete body contains each ordered source branch: " + label)
    c.need(hia["finite_forward"] == "sqrtf(x) via exact original isqrt64 and packf"
           and hia["finite_backward"] == "divf(g,mulf(1073741824,rounded_output_word))"
           and hia["Saved"] == "output at descriptor+296; original retained parent node and separate Storage/Version snapshot"
           and hia["original_errors"] == c.decode(r'''{"released_legacy_graph":10,"version_mismatch":6,"invalid_Saved":9}'''.encode("ascii")),
           "rounded forward output, original ordered mul/div derivative and exact refusal statuses")
    c.need('"function":"node_retain"' in bodies["record_body"]["body"]
           and '"function":"so_storage_retain"' in bodies["saved_create"]["body"]
           and '"function":"so_version_retain"' in bodies["saved_create"]["body"]
           and '"function":"saved_release"' in bodies["release_backward_saved_body"]["body"]
           and '"function":"node_release"' in bodies["binary_saved_release"]["body"]
           and '"function":"so_storage_release"' in bodies["saved_release"]["body"]
           and '"function":"so_version_release"' in bodies["saved_release"]["body"],
           "original Saved output and parent node use separate complete ownership paths")
    c.need(hia["scope"]["nonfinite_runtime_equivalence"] is False
           and hia["scope"]["zero_input_backward_qualified"] is False
           and extension["nonfinite_runtime_or_Torch_equivalence_qualified"] is False
           and extension["zero_input_backward_qualified"] is False,
           "signed-zero and nonfinite branches bound as source only; no zero-input backward qualification")
    admission = dict(schema="heptatorch.public.sqrt-complete-source-admission.v1",
        source_extension=c.identity(raw), current_API=extension["current_API_identity"],
        current_profile=extension["current_profile_identity"],
        current_fixture=extension["current_fixture_identity"],
        complete_original_methods_by_class=retained,
        complete_method_population=complete_method_population, appended_public_methods=1,
        appended_Runtime_methods=1, original_cases=72, appended_cases=8,
        complete_fixture_counts=actual_counts, original_baseline_cases=8,
        complete_HIA_bodies=279, complete_module_bindings=42, complete_Owner=owner_fact,
        complete_transitive_closure_reproved=False, native_executed=False,
        Torch_executed=False, numeric_qualified=False, nonfinite_runtime_or_Torch_equivalence_qualified=False,
        zero_input_backward_qualified=False,
        original_numeric_assertions_removed=False, actual_zero_values_normalized=False,
        new_matmul_or_retain_grad_qualification=False, higher_order_autograd_claimed=False)
    return dict(schema="heptatorch.public.sqrt-verified-beforeimages.v1",
        complete_parent_API=parent_api, parent_API_identity=extension["parent_API_identity"],
        complete_parent_profile=parent_profile,
        parent_profile_identity=extension["parent_profile_identity"],
        complete_parent_fixture=extension["complete_parent_fixture"],
        parent_fixture_identity=extension["parent_fixture_identity"],
        current_API_identity=extension["current_API_identity"],
        current_profile_identity=extension["current_profile_identity"],
        current_fixture_identity=extension["current_fixture_identity"],
        source_extension_identity=c.identity(raw), admission=admission)
