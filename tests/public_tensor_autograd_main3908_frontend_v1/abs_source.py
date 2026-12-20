"""Bind the finite native abs layer and the complete verified Neg beforeimages."""
import re


def bind(c, root, native, package, contract, abi, api, spec, modules, inputs, previous, *, subtraction=None, division=None, square=None, sqrt=None, exp=None):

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
    raw, fact = c.whole(namespace / "abs-extension.json",
        contract["absolute_value_extension"]["source_extension"])
    inputs[fact["path"]] = fact
    extension = c.decode(raw)
    c.need(extension["schema"] == "heptatorch.public.tensor-abs-main3908-source-extension.v1"
           and extension["source"] == abi["source"] == contract["source"]
           and extension["native"] == contract["native"]
           and extension["Owner"] == abi["Owner"] == contract["Owner"]
           and extension["domain"] == dict(dtype="F32", ranks=[0, 1, 2, 3, 4],
               public_methods=["abs", "__abs__"], request=[3, 26], created_graph_kind=54,
               first_order_only=True, contiguous=True, storage_offset=0,
               geometry_enforced_by_unchanged_HIA=True,
               abs_output_becomes_matmul_operand=False,
               abs_output_becomes_retain_grad_target=False,
               existing_retained_matmul_output_may_feed_abs=True,
               Python_numerical_or_gradient_fallback=False)
           and extension["actual_values_normalized"] is False
           and all(extension[key] is False for key in
               ("native_executed", "Torch_executed", "CPython_executed",
                "numeric_qualified", "full_frontend_qualified")),
           "exact finite source-only F32 public3/26 and graph-kind54 domain")
    parent_api = extension["complete_parent_API"]
    parent_profile = extension["complete_parent_profile"]
    current_profile, profile_fact = c.whole(
        package / "heptatorch/profiles/tensor_f32_autograd_main3908_v1.json",
        exp["current_profile_identity"] if exp is not None else (
        sqrt["current_profile_identity"] if sqrt is not None else
        (square["current_profile_identity"] if square is not None else
        (division["current_profile_identity"] if division is not None else
        (extension["current_profile_identity"] if subtraction is None else subtraction["current_profile_identity"])))))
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
        c.need(subtraction is not None
               and division["schema"] == "heptatorch.public.div-verified-beforeimages.v1"
               and division["source_extension_identity"] == contract["division_extension"]["source_extension"]
               and c.identity(api) == division["current_API_identity"]
               and c.identity(current_profile) == division["current_profile_identity"]
               and c.decode(current_profile) == spec
               and division["parent_API_identity"] == subtraction["current_API_identity"]
               and division["parent_profile_identity"] == subtraction["current_profile_identity"],
               "whole actual Div layer precedes the complete verified Sub beforeimages")
        api = division["complete_parent_API"].encode("ascii", "strict")
        current_api = api.decode("ascii", "strict")
        current_profile = division["complete_parent_profile"].encode("ascii", "strict")
        spec = c.decode(current_profile)
    current_api = api.decode("utf-8", "strict")
    if subtraction is not None:
        c.need(subtraction["schema"] == "heptatorch.public.sub-verified-beforeimages.v1"
               and subtraction["source_extension_identity"] == contract["subtraction_extension"]["source_extension"]
               and c.identity(api) == subtraction["current_API_identity"]
               and c.identity(current_profile) == subtraction["current_profile_identity"]
               and c.decode(current_profile) == spec
               and subtraction["parent_API_identity"] == extension["current_API_identity"]
               and subtraction["parent_profile_identity"] == extension["current_profile_identity"],
               "subtraction layer binds actual bytes and exact complete Abs API/profile beforeimages")
        api = subtraction["complete_parent_API"].encode("ascii", "strict")
        current_api = api.decode("ascii")
        current_profile = subtraction["complete_parent_profile"].encode("ascii", "strict")
        spec = c.decode(current_profile)
    c.need(c.identity(api) == extension["current_API_identity"]
           and c.identity(parent_api.encode("utf-8")) == extension["parent_API_identity"]
           and c.identity(parent_profile.encode("utf-8")) == extension["parent_profile_identity"]
           and current_profile == extension["complete_current_profile"].encode("utf-8")
           and c.decode(current_profile) == spec,
           "whole absolute-value API/profile and complete original Neg beforeimages")
    previous.transform(c, parent_api, current_api, extension["complete_API_edits"])
    added = {"Tensor": {("abs", 0), ("__abs__", 0)}, "Runtime": {("_abs", 0)}}
    retained_methods = 0
    for name, names in added.items():
        before = previous.methods(c, parent_api, name)
        after = previous.methods(c, current_api, name)
        c.need(set(after) - set(before) == names and set(before) <= set(after)
               and all(after[key] == value for key, value in before.items()),
               "all original methods retained, including Neg and gradient ownership: " + name)
        retained_methods += len(before)
    tensor = previous.methods(c, current_api, "Tensor")
    runtime = previous.methods(c, current_api, "Runtime")
    c.need(tensor[("abs", 0)] ==
               'def abs(self):\n        """Apply native F32 absolute value to a contiguous, zero-offset Tensor."""\n        return self._live()._abs(self)'
           and tensor[("__abs__", 0)] == "def __abs__(self):\n        return self.abs()",
           "ordinary method/operator share the original live-Tensor boundary")
    expected_method = """def _abs(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            record, = self._exchange_locked([(3, 26, value._handle)])
            result = self._adopt_locked(record)
            try:
                self._metadata_locked(result)
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("abs metadata failure cleanup: " + type(cleanup).__name__ + ": " + str(cleanup))
                raise"""
    c.need(runtime[("_abs", 0)] == expected_method,
           "one native request retains lock, Owner validation, adoption and exact cleanup")
    expected_spec = c.decode(parent_profile.encode("utf-8"))
    expected_spec["domain"]["abs"] = \
        "public3 operation26; native F32 absolute value with unchanged shape; contiguous, zero storage offset enforced by HIA"
    expected_spec["autograd_contract"]["ordinary_operations"].append("abs")
    expected_spec["autograd_contract"]["created_node_operations"].append(54)
    expected_spec["autograd_contract"]["metadata_dtype_origin"] = \
        "F32-closed creation/add/sum/mul/relu/matmul/neg/abs/gradient domain, fixed by this source-owned profile; public13 itself has no dtype or graph-kind field"
    expected_extension = dict(
        schema="heptatorch.public.tensor-main3908.abs-spec.v1", source_only=True,
        public_methods=["Tensor.abs", "Tensor.__abs__"], request=[3, 26], created_graph_kind=54,
        forward_dispatch="half_sign_previous_unary -> opt_in_abs_f32 -> opt_in_word_abs_f32",
        backward_dispatch="partial_apply_node -> leaky_relu_previous_apply_node -> opt_in_abs_f32_backward -> opt_in_abs_f32_gradient_word -> gadd",
        saved_input="record_body kind54 -> saved_create; original parent node retain and Saved Storage/Version release remain unchanged",
        dtype="F32", ranks=[0, 1, 2, 3, 4],
        geometry=dict(contiguous=True, storage_offset=0, enforcement="unchanged HIA", refusal_status=7),
        forward_zero_rule="both input zero signs produce positive zero",
        finite_backward_rule="nonzero input contributes upstream with input sign; zero input contributes zero with upstream sign",
        signed_zero_comparison_unchanged=True, first_order_only=True,
        existing_methods_unchanged=True, existing_grad_cache_unchanged=True,
        abs_results_not_matmul_operands=True, abs_results_not_new_retain_grad_targets=True,
        Python_gradient_math=False, actual_native_executed=False, actual_reference_executed=False,
        actual_zero_point_reference_and_native_still_required=True)
    expected_spec["absolute_value_extension"] = expected_extension
    c.need(spec == expected_spec and extension["complete_profile_extension"] == expected_extension
           and spec["autograd_contract"]["higher_order_autograd"] is False,
           "only explicit finite abs additions; graph kind54 never confused with operation26")
    parent_fixture_raw = extension["complete_parent_fixture"].encode("utf-8")
    parent_fixture = c.decode(parent_fixture_raw)
    fixture_raw, fixture_fact = c.whole(
        root / "tests/public_tensor_autograd_main3908_frontend_v1/autograd-fixtures.json",
        exp["current_fixture_identity"] if exp is not None else (
        sqrt["current_fixture_identity"] if sqrt is not None else
        (square["current_fixture_identity"] if square is not None else
        (division["current_fixture_identity"] if division is not None else
        (extension["current_fixture_identity"] if subtraction is None else subtraction["current_fixture_identity"])))))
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
               and division["parent_fixture_identity"] == subtraction["current_fixture_identity"],
               "whole actual64 fixture joined to exact56-case Sub beforeimage")
        fixture_raw = division["complete_parent_fixture"].encode("ascii", "strict")
        c.need(c.identity(fixture_raw) == subtraction["current_fixture_identity"],
               "entire verified original Sub fixture retains every token and value")
    if subtraction is not None:
        c.need(c.identity(fixture_raw) == subtraction["current_fixture_identity"]
               and subtraction["parent_fixture_identity"] == extension["current_fixture_identity"],
               "actual subtraction fixture and original complete Abs fixture identity")
        fixture_raw = subtraction["complete_parent_fixture"].encode("ascii", "strict")
        c.need(c.identity(fixture_raw) == extension["current_fixture_identity"],
               "whole verified48-case fixture without normalizing signed zero")
    fixture = c.decode(fixture_raw)
    c.need(c.identity(parent_fixture_raw) == extension["parent_fixture_identity"]
           and len(parent_fixture["cases"]) == 40 and len(parent_fixture["host_rejections"]) == 18
           and fixture["cases"][:40] == parent_fixture["cases"]
           and fixture["host_rejections"][:18] == parent_fixture["host_rejections"]
           and set(fixture) == set(parent_fixture) | {"absolute_value_extension"}
           and all(fixture[key] == value for key, value in parent_fixture.items()
                   if key not in ("cases", "host_rejections"))
           and len(fixture["cases"]) == 48 and len(fixture["host_rejections"]) == 20
           and fixture["host_rejections"][18:] == extension["complete_added_host_boundaries"]
           and [item["name"] for item in fixture["cases"][40:]] == extension["complete_added_case_names"],
           "all forty whole previous cases and every original fixture obligation retained")
    baseline_raw, baseline_fact = c.whole(
        root / "tests/public_tensor_autograd_main3908_frontend_v1/baseline-fixtures.json",
        extension["baseline_fixture_identity"])
    inputs[baseline_fact["path"]] = baseline_fact
    actions = [action for case in fixture["cases"] for action in case["actions"]]
    new_actions = [action for case in fixture["cases"][40:] for action in case["actions"]]
    actual_counts = dict(cases=len(fixture["cases"]), actions=len(actions),
        captures=sum(action.get("expected") is not None for action in actions) + 2,
        host_rejections=len(fixture["host_rejections"]),
        native_refusals=sum("native_status" in action for action in actions),
        new_cases=len(fixture["cases"][40:]), new_actions=len(new_actions),
        new_captures=sum(action.get("expected") is not None for action in new_actions))
    c.need(actual_counts == extension["complete_fixture_counts"]
           == dict(cases=48, actions=608, captures=334, host_rejections=20,
                   native_refusals=6, new_cases=8, new_actions=100, new_captures=57)
           and len(c.decode(baseline_raw)["cases"]) == 8
           and [action["native_status"] for action in actions if "native_status" in action]
               == [5, 2, 5, 2, 2, 10],
           "complete derived population and unchanged original eight baseline/six native refusals")
    count, ranks, input_signs, output_zeros = 0, set(), set(), set()
    for case in fixture["cases"][40:]:
        values = {}
        for action in case["actions"]:
            if action["op"] == "abs":
                old, new = values[action["input"]], action["expected"]
                before = previous.expected_words(c, old)
                after = previous.expected_words(c, new)
                c.need(action["method"] in ("method", "operator")
                       and old["shape"] == new["shape"]
                       and old["requires_grad"] == new["requires_grad"]
                       and [word & 0x7fffffff for word in before] == after,
                       "exact source fixture abs sign removal; no observed value normalization")
                count += 1
                ranks.add(len(new["shape"]))
                input_signs.update(word for word in before if word & 0x7fffffff == 0)
                output_zeros.update(word for word in after if word & 0x7fffffff == 0)
            if action.get("expected") is not None and "id" in action:
                values[action["id"]] = action["expected"]
    c.need(count == 11 and ranks == {0, 1, 2, 3, 4}
           and input_signs == {0, 0x80000000} and output_zeros == {0},
           "eleven full abs actions, all ranks and exact signed-zero forward fixtures")
    hia = extension["complete_current_HIA_source"]
    c.need(hia["source"] == contract["source"] and hia["native"] == contract["native"]
           and hia["Owner"] == contract["Owner"]
           and hia["scope"]["public_request"] == [3, 26]
           and hia["scope"]["created_graph_kind"] == 54
           and hia["scope"]["forward_geometry"] ==
               dict(zero_offset=True, contiguous=True, native_failure_status=7)
           and hia["scope"]["whole_HIA_source_changed"] is False
           and hia["scope"]["complete_dependency_closure_claimed"] is False,
           "same current3908 image and bounded complete original HIA evidence")
    plan_item = spec["helper_sources"]["source_plan"]
    plan_identity = {key: hia["complete_original_plan"][key] for key in ("bytes", "sha256")}
    plan_raw, plan_fact = c.whole(package / "heptatorch" / plan_item["path"], plan_identity)
    inputs[plan_fact["path"]] = plan_fact
    plan = c.decode(plan_raw)
    c.need(plan_identity == plan_item["identity"] and plan["source"] == contract["source"]
           and plan["units_planned"] == 64 and plan["total_call_sites"] == 43583
           and plan["predicted_external_call_sites"] == 32732,
           "unchanged complete native64 plan and original strict relocation bounds")
    plan_rows = {"tools/current_runtime/main3884_call_forwarders_source_v1/" + row["path"]: row
                 for row in plan["unit_roster"]}
    origins = hia["complete_selected_module_origins"]
    c.need(len(origins) == len({row["path"] for row in origins}) == 21,
           "all twenty-one unique complete selected source modules")
    for origin in origins:
        pin = {key: origin[key] for key in ("bytes", "sha256")}
        c.need(plan_rows[origin["path"]]["source"] == pin, "abs original module belongs to native64 plan")
        if origin["path"] not in modules:
            whole, whole_fact = c.whole(native / origin["path"], pin)
            modules[origin["path"]] = whole
            inputs[whole_fact["path"]] = whole_fact
        c.need(c.identity(modules[origin["path"]]) == pin, "whole selected module, including any earlier read")
    rows = hia["complete_selected_functions"]
    bodies = {row["name"]: row for row in rows}
    original = {row["name"]: row for row in abi["complete_selected_functions"]}
    c.need(len(bodies) == len(rows) == 92, "all92 complete selected bodies without duplicate names")
    for row in rows:
        body = row["body"].encode("ascii", "strict")
        whole = modules[row["module"]]
        c.need(type(row["offset"]) is int and row["offset"] >= 0
               and whole[row["offset"]:row["offset"] + len(body)] == body
               and body.endswith(b"end\n")
               and c.identity(body) == {key: row[key] for key in ("bytes", "sha256")}
               and c.identity(whole) == {key: row["module_pin"][key] for key in ("bytes", "sha256")}
               and row["original_body_unchanged"] is True,
               "complete original abs source span and whole unit: " + row["name"])
        calls = re.findall(rb'\{"function":"([A-Za-z0-9_]+)"\}', body)
        names = [name.decode("ascii") for name in calls]
        c.need(sorted(set(names)) == row["callees"]
               and {name: names.count(name) for name in set(names)} == dict(row["complete_callee_multiplicities"])
               and len(row["complete_callee_multiplicities"]) == len(set(names))
               and previous.signature(c, row["name"], row["body"]) == row["ABI"],
               "all direct calls, multiplicities and complete typed signature: " + row["name"])
        if row["name"] in original:
            c.need(all(row[key] == original[row["name"]][key]
                       for key in ("name", "module", "offset", "body", "bytes", "sha256", "ABI"))
                   and original[row["name"]]["callees"] == list(dict.fromkeys(names))
                   and row["callees"] == sorted(original[row["name"]]["callees"]),
                   "existing selected221 evidence unchanged: " + row["name"])
    outside = sorted({name for row in rows for name in row["callees"] if name not in bodies})
    c.need(outside == hia["complete_unexpanded_callee_boundary"],
           "unexpanded successors remain explicit; this is not a whole transitive closure")
    routes = hia["complete_routes"]
    c.need(len(routes["forward"]) == 43
           and routes["forward"][0] == "softmin_protocol_previous_command"
           and routes["forward"][-2:] == ["half_sign_previous_unary", "opt_in_abs_f32"]
           and len(routes["backward"]) == 27 and routes["backward"][0] == "partial_apply_node"
           and routes["backward"][-1] == "leaky_relu_previous_apply_node"
           and routes["record"] == ["record", "view_previous_record",
               "mixed_original_record", "history_original_record", "record_body"],
           "exact public forward, kind54 backward and original recording routes")
    for route in routes.values():
        for caller, callee in zip(route, route[1:]):
            c.need(caller in bodies and callee in bodies and callee in bodies[caller]["callees"],
                   "complete retained route edge: " + caller + " -> " + callee)
    required_edges = [
        ("opt_in_abs_f32", "opt_in_word_abs_f32"),
        ("opt_in_abs_f32", "record"),
        ("leaky_relu_previous_apply_node", "opt_in_abs_f32_backward"),
        ("opt_in_abs_f32_backward", "opt_in_abs_f32_gradient_word"),
        ("opt_in_abs_f32_backward", "gadd"),
        ("gadd", "incoming_gadd"),
        ("record_body", "node_retain"),
        ("record_body", "saved_create")]
    for caller, callee in required_edges:
        c.need(callee in bodies[caller]["callees"], "complete current abs data/lifecycle edge")
    predicates = {
        "half_sign_previous_unary": [
            'absc_code:u64 = const() {"value":26}',
            'absc_is32:bool = compare.eq(absc_dtype,absc_zero)',
            'call(absc_s32,absc_x32,absc_o32) {"function":"opt_in_abs_f32"}'],
        "opt_in_abs_f32": [
            'offset_at:u64 = const() {"value":232}',
            'admitted:bool = bool.and(offset_ok,contiguous)',
            'codeu:u64 = const() {"value":7}',
            'branch ngd plain(yd) record_abs(sd,xd,yd,zd)',
            'graph_op:u64 = const() {"value":54}'],
        "opt_in_word_abs_f32": ['signless:u64 = const() {"value":2147483647}',
            'out:u64 = bit.and(wm,signless)'],
        "leaky_relu_previous_apply_node": ['abs_graph_op:u64 = const() {"value":54}',
            'branch aas abs_backward(sas,yas) abs_previous(sas,yas,oas,vas,qas,ras)'],
        "opt_in_abs_f32_backward": ['parentoff:u64 = const() {"value":48}',
            'contribution:u64 = call(g,x) {"function":"opt_in_abs_f32_gradient_word"}',
            'updated:u64 = call(se,xe,ie,contribution) {"function":"gadd"}'],
        "opt_in_abs_f32_gradient_word": ['signed_zero_word:u64 = bit.and(gs,zero_sign_mask)',
            'product_word:u64 = bit.xor(gp,product_sign)'],
        "record_body": ['abs_graph_op:u64 = const() {"value":54}',
            'abs_saves_input:bool = compare.eq(v357,abs_graph_op)',
            'v505:u64 = call(v482,v485,v504) {"function":"saved_create"}'],
        "incoming_gadd": ['v169:u64 = call(v144,v152,v148) {"function":"put4"}',
            'v181:u64 = call(v180,v174) {"function":"addf"}']}
    for name, fragments in predicates.items():
        c.need(all(fragment in bodies[name]["body"] for fragment in fragments),
               "source-bound abs geometry, zero rule or lifetime: " + name)
    admission = dict(schema="heptatorch.public.abs-complete-source-admission.v1",
        source_extension=c.identity(raw), current_API=extension["current_API_identity"],
        current_profile=extension["current_profile_identity"],
        current_fixture=extension["current_fixture_identity"],
        entire_original_methods_retained=retained_methods, appended_public_methods=2,
        appended_Runtime_methods=1, original_cases=40, appended_cases=8,
        complete_fixture_counts=actual_counts, original_baseline_cases=8,
        complete_HIA_bodies=92, complete_module_bindings=21,
        complete_transitive_closure_reproved=False,
        native_executed=False, Torch_executed=False, numeric_qualified=False,
        original_numeric_assertions_removed=False, actual_zero_values_normalized=False,
        higher_order_autograd_claimed=False)
    return dict(schema="heptatorch.public.abs-verified-beforeimages.v1",
        complete_parent_API=parent_api, parent_API_identity=extension["parent_API_identity"],
        complete_parent_profile=parent_profile,
        parent_profile_identity=extension["parent_profile_identity"],
        complete_parent_fixture=extension["complete_parent_fixture"],
        parent_fixture_identity=extension["parent_fixture_identity"],
        current_API_identity=extension["current_API_identity"],
        current_profile_identity=extension["current_profile_identity"],
        current_fixture_identity=extension["current_fixture_identity"],
        source_extension_identity=c.identity(raw), admission=admission)
