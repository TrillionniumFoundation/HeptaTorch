"""Bind complete native F32 division sources and exact verified Sub beforeimages."""
import ast
import re


def bind(c, root, native, package, contract, abi, api, spec, modules, inputs, previous, *, square=None, sqrt=None, exp=None):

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
    raw, fact = c.whole(namespace / "div-extension.json",
        contract["division_extension"]["source_extension"])
    inputs[fact["path"]] = fact
    extension = c.decode(raw)
    c.need(extension["schema"] == "heptatorch.public.tensor-div-main3908-source-extension.v1"
           and extension["source"] == abi["source"] == contract["source"]
           and extension["native"] == contract["native"]
           and extension["Owner"] == abi["Owner"] == contract["Owner"]
           and extension["parent_Sub_publication"] == "abbf621eb5a8d0fa10e1902fbfc290340e93a879"
           and extension["domain"] == dict(dtype="F32", ranks=[0, 1, 2, 3, 4],
               public_methods=["div", "__truediv__"], request=[2, 4], created_graph_kind=4,
               first_order_only=True, operands="two same-Runtime Tensor objects",
               native_broadcast_and_shape_refusal=True,
               div_output_becomes_matmul_operand=False,
               div_output_becomes_retain_grad_target=False,
               Python_numerical_or_gradient_fallback=False)
           and extension["actual_values_normalized"] is False
           and all(extension[key] is False for key in
               ("native_executed", "Torch_executed", "CPython_executed",
                "numeric_qualified", "full_frontend_qualified")),
           "source-only native F32 public2/4, kind4 and unchanged runtime domain")
    parent_api = extension["complete_parent_API"]
    parent_profile = extension["complete_parent_profile"]
    current_api = api.decode("utf-8", "strict")
    current_profile, profile_fact = c.whole(
        package / "heptatorch/profiles/tensor_f32_autograd_main3908_v1.json",
        exp["current_profile_identity"] if exp is not None else (
        sqrt["current_profile_identity"] if sqrt is not None else
        (square["current_profile_identity"] if square is not None else
        (extension["current_profile_identity"]))))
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
        c.need(square["schema"] == "heptatorch.public.square-verified-beforeimages.v1"
               and square["source_extension_identity"] == contract["square_extension"]["source_extension"]
               and c.identity(api) == square["current_API_identity"]
               and c.identity(current_profile) == square["current_profile_identity"]
               and c.decode(current_profile) == spec
               and square["parent_API_identity"] == extension["current_API_identity"]
               and square["parent_profile_identity"] == extension["current_profile_identity"],
               "whole actual Square layer precedes the exact complete Div beforeimages")
        api = square["complete_parent_API"].encode("ascii", "strict")
        current_api = api.decode("ascii", "strict")
        current_profile = square["complete_parent_profile"].encode("ascii", "strict")
        spec = c.decode(current_profile)
    c.need(c.identity(api) == extension["current_API_identity"]
           and c.identity(parent_api.encode("ascii", "strict")) == extension["parent_API_identity"]
           and c.identity(parent_profile.encode("ascii", "strict")) == extension["parent_profile_identity"]
           and current_profile == extension["complete_current_profile"].encode("ascii", "strict")
           and c.decode(current_profile) == spec,
           "entire division API/profile and immutable complete Sub beforeimages")
    previous.transform(c, parent_api, current_api, extension["complete_API_edits"])
    previous.transform(c, parent_profile, current_profile.decode("ascii"),
        extension["complete_profile_edits"])
    added = {"Tensor": {("div", 0), ("__truediv__", 0)}, "Runtime": {("_div", 0)},
             "NativeError": set()}
    retained = {}
    for name, names in added.items():
        before = previous.methods(c, parent_api, name)
        after = previous.methods(c, current_api, name)
        c.need(set(after) - set(before) == names and set(before) <= set(after)
               and all(after[key] == value for key, value in before.items()),
               "all original class methods including duplicate grad and NativeError.__init__ retained: " + name)
        retained[name] = len(before)
    c.need(retained == dict(Tensor=32, Runtime=41, NativeError=1),
           "all seventy-four original ClassDef.body methods with explicit class population")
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
        original_class_methods=retained, current_class_methods=dict(Tensor=34, Runtime=42, NativeError=1),
        original_class_method_count=sum(retained.values()), current_class_method_count=77,
        separately_preserved_local_functions=["_decode.pairs"],
        complete_original_decode=decode_sources[0], complete_current_decode=decode_sources[1],
        complete_original_nested_pairs=pairs_sources[0], complete_current_nested_pairs=pairs_sources[1],
        original_indented_definitions_including_local_pairs=75,
        current_indented_definitions_including_local_pairs=78,
        previous_NativeError_2_classification_reproduced_by_source_only=True,
        actual_runtime_or_numeric_qualification=False)
    tensor = previous.methods(c, current_api, "Tensor")
    runtime = previous.methods(c, current_api, "Runtime")
    c.need(tensor[("div", 0)] == "def div(self, other):\n        \"\"\"Divide Tensor operands through the native F32 broadcast operation.\"\"\"\n        return self._live()._div(self, other)"
           and tensor[("__truediv__", 0)] == "def __truediv__(self, other):\n        if not isinstance(other, Tensor):\n            return NotImplemented\n        return self.div(other)",
           "two ordinary Tensor methods preserve Python dispatch and original live boundary")
    expected_method = """def _div(self, left, right):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(left)
            self._require_tensor(right)
            record, = self._exchange_locked([(2, 4, left._handle, right._handle)])
            result = self._adopt_locked(record)
            try:
                self._metadata_locked(result)
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("div metadata failure cleanup: " + type(cleanup).__name__ + ": " + str(cleanup))
                raise"""
    c.need(runtime[("_div", 0)] == expected_method,
           "single native request, both same-Owner checks, adoption, metadata and honest cleanup")
    expected_spec = c.decode(parent_profile.encode("ascii"))
    expected_spec["domain"]["div"] = "public2 operation4; same-Owner F32 Tensor operands with native trailing-dimension broadcasting"
    expected_spec["autograd_contract"]["ordinary_operations"].append("div")
    expected_spec["autograd_contract"]["created_node_operations"].append(4)
    expected_spec["autograd_contract"]["metadata_dtype_origin"] = "F32-closed creation/add/sum/mul/relu/matmul/neg/abs/sub/div/gradient domain, fixed by this source-owned profile; public13 itself has no dtype or graph-kind field"
    expected_extension = c.decode(r'''{
  "schema": "heptatorch.public.tensor-main3908.division-spec.v1",
  "source_only": true,
  "public_methods": [
    "Tensor.div",
    "Tensor.__truediv__"
  ],
  "request": [
    2,
    4
  ],
  "created_graph_kind": 4,
  "operands": "two live Tensor objects in the same Runtime; no scalar, rounding_mode, reverse-scalar or Python numeric fallback",
  "forward_dispatch": "binary -> f64binaryad_previous_binary -> f64inplacead_previous_binary -> halfscalar2975_previous_binary -> public_f64_binary -> half_mul_previous_binary -> f64_previous_binary -> scalar_binary -> divf -> packf / shrjam",
  "backward_dispatch": "partial_apply_node_gradient -> back_binary -> scalar_previous_back_binary -> incoming_gadd_first / incoming_gadd_second",
  "left_gradient": "divf(upstream,right), reduced by the original bindex",
  "right_gradient": "negf(mulf(upstream,divf(divf(left,right),right))), in this exact native operation order, reduced by the original bindex",
  "shape": "native bshape/bindex, ranks zero through four; no host shape or derivative calculation",
  "dtype": "F32",
  "ranks": [
    0,
    1,
    2,
    3,
    4
  ],
  "first_order_only": true,
  "saved_input": "kind4 saves left when right requires grad and right when either input requires grad; original Saved Storage/Version and binary_saved_bind parent node references",
  "release": "original release_backward_saved and dtype_mask_release -> binary_saved_release; public handle release does not replace private Saved ownership",
  "forward_zero_rule": "divf uses operand sign xor for finite zero, underflow, division by signed zero and infinity branches; zero/zero and infinity/infinity produce canonical 0x7fc00000",
  "nonfinite_rule": "original valid_f32 does not reject nonfinite words; divf canonicalizes all NaN operands to 0x7fc00000 and emits signed infinity/zero on its explicit branches",
  "nonfinite_runtime_or_Torch_equivalence_qualified": false,
  "rounding": "original integer quotient with sticky remainder and packf nearest-even; no host arithmetic in production",
  "initial_gradient_zero_rule": "original incoming_gadd stores the first contribution verbatim and adds subsequent contributions with addf",
  "signed_zero_comparison_unchanged": true,
  "existing_methods_unchanged": true,
  "existing_grad_cache_unchanged": true,
  "div_results_not_matmul_operands": true,
  "div_results_not_new_retain_grad_targets": true,
  "new_owner_or_session_implementation": false,
  "Python_gradient_math": false,
  "actual_native_executed": false,
  "actual_reference_executed": false,
  "actual_lifecycle_qualified": false
}'''.encode("ascii"))
    expected_spec["division_extension"] = expected_extension
    c.need(spec == expected_spec and extension["complete_profile_extension"] == expected_extension
           and spec["autograd_contract"]["higher_order_autograd"] is False,
           "only exact native division fields added to the complete Sub profile")
    parent_fixture_raw = extension["complete_parent_fixture"].encode("ascii", "strict")
    parent_fixture = c.decode(parent_fixture_raw)
    fixture_raw, fixture_fact = c.whole(
        root / "tests/public_tensor_autograd_main3908_frontend_v1/autograd-fixtures.json",
        exp["current_fixture_identity"] if exp is not None else (
        sqrt["current_fixture_identity"] if sqrt is not None else
        (square["current_fixture_identity"] if square is not None else
        (extension["current_fixture_identity"]))))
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
               and square["parent_fixture_identity"] == extension["current_fixture_identity"],
               "whole actual72 fixture joined to exact64-case Div beforeimage")
        fixture_raw = square["complete_parent_fixture"].encode("ascii", "strict")
        c.need(c.identity(fixture_raw) == extension["current_fixture_identity"],
               "entire original Div fixture preserves every token and value")
    previous.transform(c, parent_fixture_raw.decode("ascii"), fixture_raw.decode("ascii", "strict"),
        extension["complete_fixture_edits"])
    fixture = c.decode(fixture_raw)
    c.need(c.identity(parent_fixture_raw) == extension["parent_fixture_identity"]
           and len(parent_fixture["cases"]) == 56 and len(parent_fixture["host_rejections"]) == 26
           and fixture["cases"][:56] == parent_fixture["cases"]
           and fixture["host_rejections"][:26] == parent_fixture["host_rejections"]
           and set(fixture) == set(parent_fixture) | {"division_extension"}
           and all(fixture[key] == value for key, value in parent_fixture.items()
                   if key not in ("cases", "host_rejections"))
           and len(fixture["cases"]) == 64 and len(fixture["host_rejections"]) == 32
           and fixture["host_rejections"][26:] == extension["complete_added_host_boundaries"]
           and [item["name"] for item in fixture["cases"][56:]] == extension["complete_added_case_names"],
           "all56 original cases, every zero-sign token and complete old obligations retained")
    baseline_raw, baseline_fact = c.whole(
        root / "tests/public_tensor_autograd_main3908_frontend_v1/baseline-fixtures.json",
        extension["baseline_fixture_identity"])
    inputs[baseline_fact["path"]] = baseline_fact
    actions = [action for case in fixture["cases"] for action in case["actions"]]
    new_actions = [action for case in fixture["cases"][56:] for action in case["actions"]]
    actual_counts = dict(cases=len(fixture["cases"]), actions=len(actions),
        captures=sum(action.get("expected") is not None for action in actions) + 2,
        host_rejections=len(fixture["host_rejections"]),
        native_refusals=sum("native_status" in action for action in actions),
        new_cases=8, new_actions=len(new_actions),
        new_captures=sum(action.get("expected") is not None for action in new_actions),
        grad_actions=sum(action["op"] == "grad" for action in actions))
    c.need(actual_counts == extension["complete_fixture_counts"]
           == dict(cases=64, actions=859, captures=468, host_rejections=32,
                   native_refusals=8, new_cases=8, new_actions=125, new_captures=66, grad_actions=163)
           and len(c.decode(baseline_raw)["cases"]) == 8
           and [action["native_status"] for action in actions if "native_status" in action]
               == [5, 2, 5, 2, 2, 10, 2, 2],
           "entire new population and all original baseline/refusals remain mandatory")
    for action in new_actions:
        if action.get("expected") is not None:
            previous.expected_words(c, action["expected"])
    c.need(all(action["method"] in ("method", "operator")
               for action in new_actions if action["op"] == "div")
           and sum(action["op"] == "div_refusal" for action in new_actions) == 1
           and all(action["native_status"] == 2 and action["complete_Owner_rollback"] is True
                   for action in new_actions if action["op"] == "div_refusal"),
           "explicit native method/operator, binary32 expectations and complete shape rollback")
    hia = extension["complete_current_HIA_source"]
    c.need(hia["source"] == contract["source"] and hia["native_image"] == contract["native"]
           and hia["Owner"] == contract["Owner"] and hia["request"] == [2, 4]
           and hia["created_kind"] == 4
           and hia["source_population"] == dict(functions=3908, objects=64, calls=43583, external_calls=32732)
           and hia["scope"]["HIA_modified"] is False
           and hia["scope"]["whole_transitive_closure_claimed"] is False
           and hia["scope"]["selected_full_functions"] == 219
           and hia["scope"]["whole_source_modules"] == 39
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
    c.need(len(origins) == len({row["path"] for row in origins}) == 39,
           "all39 unique complete native source modules")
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
    c.need(len(bodies) == len(rows) == 219, "all219 complete selected functions without duplicates")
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
               "scalar_binary", "divf"]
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
    required = [["scalar_binary","divf"],["scalar_previous_back_binary","divf"],["scalar_previous_back_binary","mulf"],["scalar_previous_back_binary","negf"],["scalar_previous_back_binary","incoming_gadd_first"],["scalar_previous_back_binary","incoming_gadd_second"],["incoming_gadd_first","incoming_gadd"],["incoming_gadd_second","incoming_gadd"],["divf","packf"],["packf","shrjam"],["record_body","saved_create"],["binary_saved_bind","binary_saved_retain_one"],["binary_saved_retain_one","node_retain"],["release_backward_saved","dtype_mask_release"],["dtype_mask_release","binary_saved_release"],["binary_saved_release","node_release"],["release_backward_saved_body","saved_release"]]
    for caller, callee in required:
        c.need(callee in bodies[caller]["callees"], "complete original Div arithmetic/Saved ownership edge")
    for key in ("division_kernel", "saved_create", "saved_parent", "saved_release", "saved_storage", "backward_controller"):
        for caller, callee in zip(routes[key], routes[key][1:]):
            c.need(caller in bodies and callee in bodies and callee in bodies[caller]["callees"],
                   "complete additional Div source route: " + caller + " -> " + callee)
    c.need('v30:u64 = call(v27,v28) {"function":"divf"}' in bodies["scalar_binary"]["body"]
           and 'v168:u64 = call(v151,v167) {"function":"divf"}' in bodies["scalar_previous_back_binary"]["body"]
           and "  v348:u64 = call(v346,v347) {\"function\":\"divf\"}\n  v349:u64 = call(v348,v347) {\"function\":\"divf\"}\n  v350:u64 = call(v330,v349) {\"function\":\"mulf\"}\n  v351:u64 = call(v350) {\"function\":\"negf\"}" in bodies["scalar_previous_back_binary"]["body"],
           "public2/4 forward and exact two-division right derivative rounding order")
    c.need("block b26(v245:mutbuf,v246:u64,v247:u64,v248:u64,v249:u64,v250:u64,v251:u64,v252:u64,v253:u64,v254:u64,v255:u64)\n  v256:u64 = const() {\"value\":4}\n  v257:bool = compare.eq(v247,v256)\n  branch v257 b27(v245,v246,v247,v248,v249,v250,v251,v252,v255) b29(v245,v246,v247,v248,v249,v250,v251,v252,v253,v254,v255)\nblock b27(v258:mutbuf,v259:u64,v260:u64,v261:u64,v262:u64,v263:u64,v264:u64,v265:u64,v268:u64)\n  v280:u64 = bit.or(v264,v265)\n  jump b29(v258,v259,v260,v261,v262,v263,v264,v265,v265,v280,v268)\n" in bodies["record_body"]["body"]
           and "block b4(v29:mutbuf,v30:u64,v31:u64,v32:u64)\n  v35:u64 = const() {\"value\":0}\n  v36:bool = compare.eq(v31,v35)\n  branch v36 b5(v29,v30) b6(v29,v30,v32)\nblock b5(v37:mutbuf,v38:u64)\n  v45:u64 = const() {\"value\":80}\n  v46:u64 = int.add.wrap(v38,v45)\n  v47:u64 = call(v37,v46) {\"function\":\"getw\"}\n  ret(v47)\nblock b6(v41:mutbuf,v42:u64,v44:u64)\n  v48:u64 = const() {\"value\":4}\n  v49:bool = compare.eq(v44,v48)\n  branch v49 b7(v41,v42) b8(v41,v42)\nblock b7(v50:mutbuf,v51:u64)\n  v58:u64 = const() {\"value\":72}\n  v59:u64 = int.add.wrap(v51,v58)\n  v60:u64 = call(v50,v59) {\"function\":\"getw\"}\n  v61:u64 = const() {\"value\":80}\n  v62:u64 = int.add.wrap(v51,v61)\n  v63:u64 = call(v50,v62) {\"function\":\"getw\"}\n  v64:u64 = bit.or(v60,v63)\n  ret(v64)\nblock b8(v54:mutbuf,v55:u64)\n  v65:u64 = const() {\"value\":72}\n  v66:u64 = int.add.wrap(v55,v65)\n  v67:u64 = call(v54,v66) {\"function\":\"getw\"}\n  ret(v67)\n" in bodies["binary_saved_needed"]["body"],
           "kind4 saves left only for right grad and right for either grad; original Saved metadata")
    c.need('v169:u64 = call(v144,v152,v148) {"function":"put4"}' in bodies["incoming_gadd"]["body"]
           and 'v181:u64 = call(v180,v174) {"function":"addf"}' in bodies["incoming_gadd"]["body"]
           and 'v8:u64 = const() {"value":25}' in bodies["main3692dag_ranknf32dag_selected"]["body"]
           and all(name in bodies for name in ("halfclone2806_selected", "halfmmad2962_selected",
               "unifiedhalf2876_selected", "ranknf64suffix_chain", "ranknf64prefix_previous_ranknf64suffix_chain",
               "ranknf64prefix_chain", "ranknf64suffix_local", "dtype_backward_admit")),
           "verbatim initial gradient words and original complete canonical/selector source boundaries")
    c.need('v5:u64 = bit.xor(v3,v4)' in bodies["divf"]["body"]
           and 'v25:u64 = const() {"value":2143289344}' in bodies["divf"]["body"]
           and 'v59:bool = compare.eq(v54,v57)' in bodies["packf"]["body"]
           and hia["scope"]["nonfinite_runtime_equivalence"] is False
           and extension["nonfinite_runtime_or_Torch_equivalence_qualified"] is False,
           "whole original zero/NaN/nearest-even implementation retained; nonfinite actual equivalence HOLD")
    admission = dict(schema="heptatorch.public.div-complete-source-admission.v1",
        source_extension=c.identity(raw), current_API=extension["current_API_identity"],
        current_profile=extension["current_profile_identity"],
        current_fixture=extension["current_fixture_identity"],
        complete_original_methods_by_class=retained,
        complete_method_population=complete_method_population, appended_public_methods=2,
        appended_Runtime_methods=1, original_cases=56, appended_cases=8,
        complete_fixture_counts=actual_counts, original_baseline_cases=8,
        complete_HIA_bodies=219, complete_module_bindings=39, complete_Owner=owner_fact,
        complete_transitive_closure_reproved=False, native_executed=False,
        Torch_executed=False, numeric_qualified=False, nonfinite_runtime_or_Torch_equivalence_qualified=False,
        original_numeric_assertions_removed=False, actual_zero_values_normalized=False,
        new_matmul_or_retain_grad_qualification=False, higher_order_autograd_claimed=False)
    return dict(schema="heptatorch.public.div-verified-beforeimages.v1",
        complete_parent_API=parent_api, parent_API_identity=extension["parent_API_identity"],
        complete_parent_profile=parent_profile,
        parent_profile_identity=extension["parent_profile_identity"],
        complete_parent_fixture=extension["complete_parent_fixture"],
        parent_fixture_identity=extension["parent_fixture_identity"],
        current_API_identity=extension["current_API_identity"],
        current_profile_identity=extension["current_profile_identity"],
        current_fixture_identity=extension["current_fixture_identity"],
        source_extension_identity=c.identity(raw), admission=admission)
