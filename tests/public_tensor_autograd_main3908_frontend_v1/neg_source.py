"""Bind the finite native neg extension without executing Tensor or HIA."""
import ast
import re
import struct


def transform(c, parent, current, edits):
    result = parent
    for row in edits:
        at, before, after = row["offset"], row["before"], row["after"]
        c.need(type(at) is int and at >= 0 and result[at:at + len(before)] == before,
               "neg complete forward edit coordinate")
        result = result[:at] + after + result[at + len(before):]
    inverse = current
    for row in reversed(edits):
        at, before, after = row["offset"], row["before"], row["after"]
        c.need(inverse[at:at + len(after)] == after, "neg complete inverse edit coordinate")
        inverse = inverse[:at] + before + inverse[at + len(after):]
    c.need(result == current and inverse == parent, "whole neg API forward and inverse")


def methods(c, source, name):
    tree = ast.parse(source)
    matches = [node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == name]
    c.need(len(matches) == 1, "unique neg API class: " + name)
    counts, result = {}, {}
    for node in matches[0].body:
        if isinstance(node, ast.FunctionDef):
            ordinal = counts.get(node.name, 0)
            counts[node.name] = ordinal + 1
            result[(node.name, ordinal)] = ast.get_source_segment(source, node)
    return result


def signature(c, name, body):
    match = re.match(r"^fn ([A-Za-z0-9_]+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\([A-Za-z0-9_]+\)\n", body)
    c.need(match is not None and match.group(1) == name, "complete exact neg typed header")
    parameters = [] if not match.group(2) else [item.rsplit(":", 1)[1] for item in match.group(2).split(",")]
    results = [] if not match.group(3) else match.group(3).split(",")
    effects = [] if not match.group(4) else sorted(match.group(4).split(","))
    return [parameters, results, effects]


def expected_words(c, expected):
    values = expected["values"]
    raw = struct.pack("<" + "f" * len(values), *values)
    if "values_binary32_hex" not in expected:
        return list(struct.unpack("<" + "I" * len(values), raw))
    encoded = expected["values_binary32_hex"]
    c.need(type(encoded) is str, "complete neg expected hex string")
    explicit = bytes.fromhex(encoded)
    c.need(explicit.hex() == encoded and len(explicit) == len(raw), "complete canonical neg binary32 fixture")
    for at in range(0, len(raw), 4):
        a, = struct.unpack_from("<I", raw, at)
        b, = struct.unpack_from("<I", explicit, at)
        c.need(a == b or (a & 0x7fffffff == 0 and b & 0x7fffffff == 0),
               "explicit expected bits may distinguish only a numeric zero sign")
    return list(struct.unpack("<" + "I" * len(values), explicit))


def bind(c, root, native, package, contract, abi, api, spec, modules, inputs, *, absolute=None, subtraction=None, division=None, square=None, sqrt=None, exp=None):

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
    raw, fact = c.whole(namespace / "neg-extension.json", contract["negation_extension"]["source_extension"])
    inputs[fact["path"]] = fact
    extension = c.decode(raw)
    c.need(extension["schema"] == "heptatorch.public.tensor-neg-main3908-source-extension.v1"
           and extension["source"] == abi["source"] == contract["source"]
           and extension["native"] == contract["native"] and extension["Owner"] == abi["Owner"] == contract["Owner"]
           and extension["domain"] == dict(dtype="F32", ranks=[0, 1, 2, 3, 4], first_order_only=True,
               public_methods=["neg", "__neg__"], operation6_output_becomes_matmul_operand=False,
               operation6_output_becomes_retain_grad_target=False, old_matmul_retained_output_may_feed_neg=True,
               Python_numerical_or_gradient_fallback=False)
           and extension["actual_values_normalized"] is False
           and all(extension[key] is False for key in
               ("native_executed", "Torch_executed", "CPython_executed", "numeric_qualified", "full_frontend_qualified")),
           "finite source-only F32 neg domain and unchanged actual image")
    parent_api = extension["complete_parent_API"]
    current_api = api.decode("utf-8", "strict")
    parent_profile = extension["complete_parent_profile"]
    current_profile, profile_fact = c.whole(
        package / "heptatorch/profiles/tensor_f32_autograd_main3908_v1.json",
        exp["current_profile_identity"] if exp is not None else (
        sqrt["current_profile_identity"] if sqrt is not None else
        (square["current_profile_identity"] if square is not None else
        (division["current_profile_identity"] if division is not None else
        (subtraction["current_profile_identity"] if subtraction is not None else
        (extension["current_profile_identity"] if absolute is None else absolute["current_profile_identity"]))))))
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
    if subtraction is not None:
        c.need(absolute is not None
               and subtraction["schema"] == "heptatorch.public.sub-verified-beforeimages.v1"
               and subtraction["source_extension_identity"] == contract["subtraction_extension"]["source_extension"]
               and c.identity(api) == subtraction["current_API_identity"]
               and c.identity(current_profile) == subtraction["current_profile_identity"]
               and c.decode(current_profile) == spec
               and subtraction["parent_API_identity"] == absolute["current_API_identity"]
               and subtraction["parent_profile_identity"] == absolute["current_profile_identity"],
               "whole actual Sub layer precedes the complete verified Abs and Neg layers")
        api = subtraction["complete_parent_API"].encode("ascii", "strict")
        current_api = api.decode("ascii")
        current_profile = subtraction["complete_parent_profile"].encode("ascii", "strict")
        spec = c.decode(current_profile)
    if absolute is not None:
        c.need(absolute["schema"] == "heptatorch.public.abs-verified-beforeimages.v1"
               and absolute["source_extension_identity"] == contract["absolute_value_extension"]["source_extension"]
               and c.identity(api) == absolute["current_API_identity"]
               and c.identity(current_profile) == absolute["current_profile_identity"]
               and c.decode(current_profile) == spec
               and absolute["parent_API_identity"] == extension["current_API_identity"]
               and absolute["parent_profile_identity"] == extension["current_profile_identity"],
               "abs source layer proves exact current bytes and the complete Neg beforeimages")
        api = absolute["complete_parent_API"].encode("utf-8")
        current_api = api.decode("utf-8", "strict")
        current_profile = absolute["complete_parent_profile"].encode("utf-8")
        spec = c.decode(current_profile)
    c.need(c.identity(api) == extension["current_API_identity"]
           and c.identity(parent_api.encode("utf-8")) == extension["parent_API_identity"]
           and c.identity(parent_profile.encode("utf-8")) == extension["parent_profile_identity"]
           and current_profile == extension["complete_current_profile"].encode("utf-8")
           and c.decode(current_profile) == spec, "whole old and current neg API/profile")
    transform(c, parent_api, current_api, extension["complete_API_edits"])
    added = {"Tensor": {("neg", 0), ("__neg__", 0)}, "Runtime": {("_neg", 0)}}
    method_count = 0
    for name, names in added.items():
        before, after = methods(c, parent_api, name), methods(c, current_api, name)
        c.need(set(after) - set(before) == names and set(before) <= set(after)
               and all(after[key] == value for key, value in before.items()),
               "every original method stays byte-identical: " + name)
        method_count += len(before)
    tensor_methods, runtime_methods = methods(c, current_api, "Tensor"), methods(c, current_api, "Runtime")
    c.need(tensor_methods[("neg", 0)] ==
               'def neg(self):\n        """Negate through native F32 operation6, preserving shape and zero signs."""\n        return self._live()._neg(self)'
           and tensor_methods[("__neg__", 0)] == "def __neg__(self):\n        return self.neg()",
           "method and operator use the same existing Runtime and live-handle check")
    expected_method = """def _neg(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            record, = self._exchange_locked([(3, 6, value._handle)])
            result = self._adopt_locked(record)
            try:
                self._metadata_locked(result)
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("neg metadata failure cleanup: " + type(cleanup).__name__ + ": " + str(cleanup))
                raise"""
    c.need(runtime_methods[("_neg", 0)] == expected_method,
           "exact lock, Owner validation, single public3/6, adoption, metadata and exception cleanup")
    parent_spec = c.decode(parent_profile.encode("utf-8"))
    expected_spec = c.decode(parent_profile.encode("utf-8"))
    expected_spec["domain"]["neg"] = "public3 operation6; native F32 sign-bit negation with unchanged shape"
    expected_spec["autograd_contract"]["ordinary_operations"].append("neg")
    expected_spec["autograd_contract"]["created_node_operations"].append(6)
    expected_spec["autograd_contract"]["metadata_dtype_origin"] = \
        "F32-closed creation/add/sum/mul/relu/matmul/neg/gradient domain, fixed by this source-owned profile; public13 itself has no dtype or graph-kind field"
    expected_spec["negation_extension"] = dict(
        schema="heptatorch.public.tensor-main3908.neg-spec.v1", source_only=True,
        public_methods=["Tensor.neg", "Tensor.__neg__"], request=[3, 6],
        forward_dispatch="trans64_2448_previous_unary -> native_f32_negative_preserve",
        backward_dispatch="partial_apply_node_gradient -> back_unary -> negf -> gadd",
        dtype="F32", ranks=[0, 1, 2, 3, 4], signed_zero_bits_preserved=True,
        first_order_only=True, existing_methods_unchanged=True, existing_grad_cache_unchanged=True,
        neg_results_not_matmul_operands=True, neg_results_not_new_retain_grad_targets=True,
        actual_native_executed=False, actual_reference_executed=False)
    c.need(spec == expected_spec and spec["autograd_contract"]["higher_order_autograd"] is False,
           "only explicit neg profile additions; old matmul/retain/clear/cache scope unchanged")
    parent_fixture_raw = extension["complete_parent_fixture"].encode("utf-8")
    parent_fixture = c.decode(parent_fixture_raw)
    fixture_raw, fixture_fact = c.whole(
        root / "tests/public_tensor_autograd_main3908_frontend_v1/autograd-fixtures.json",
        exp["current_fixture_identity"] if exp is not None else (
        sqrt["current_fixture_identity"] if sqrt is not None else
        (square["current_fixture_identity"] if square is not None else
        (division["current_fixture_identity"] if division is not None else
        (subtraction["current_fixture_identity"] if subtraction is not None else
        (extension["current_fixture_identity"] if absolute is None else absolute["current_fixture_identity"]))))))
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
               and subtraction["parent_fixture_identity"] == absolute["current_fixture_identity"],
               "whole physical Sub fixture joined to exact Abs beforeimage")
        fixture_raw = subtraction["complete_parent_fixture"].encode("ascii", "strict")
        c.need(c.identity(fixture_raw) == absolute["current_fixture_identity"],
               "entire independently verified48-case beforeimage")
    if absolute is not None:
        c.need(absolute["parent_fixture_identity"] == extension["current_fixture_identity"]
               and c.identity(fixture_raw) == absolute["current_fixture_identity"],
               "actual complete abs fixture bound before original forty-case Neg replay")
        fixture_raw = absolute["complete_parent_fixture"].encode("utf-8")
        c.need(c.identity(fixture_raw) == extension["current_fixture_identity"],
               "complete verified Neg fixture beforeimage identity")
    fixture = c.decode(fixture_raw)
    c.need(c.identity(parent_fixture_raw) == extension["parent_fixture_identity"]
           and len(parent_fixture["cases"]) == 32 and len(parent_fixture["host_rejections"]) == 16
           and fixture["cases"][:32] == parent_fixture["cases"]
           and fixture["host_rejections"][:16] == parent_fixture["host_rejections"]
           and all(fixture[key] == value for key, value in parent_fixture.items()
                   if key not in ("cases", "host_rejections"))
           and len(fixture["cases"]) == 40 and len(fixture["host_rejections"]) == 18
           and fixture["host_rejections"][16:] == extension["complete_added_host_boundaries"]
           and [item["name"] for item in fixture["cases"][32:]] == extension["complete_added_case_names"],
           "all thirty-two entire original cases and all existing fixture metadata unchanged")
    baseline_raw, baseline_fact = c.whole(
        root / "tests/public_tensor_autograd_main3908_frontend_v1/baseline-fixtures.json",
        extension["baseline_fixture_identity"])
    inputs[baseline_fact["path"]] = baseline_fact
    c.need(len(c.decode(baseline_raw)["cases"]) == 8
           and sum(len(case["actions"]) for case in fixture["cases"]) == 508
           and sum(action.get("expected") is not None for case in fixture["cases"]
                   for action in case["actions"]) + 2 == 277
           and [action["native_status"] for case in fixture["cases"] for action in case["actions"]
                if "native_status" in action] == [5, 2, 5, 2, 2, 10],
           "same eight baseline cases, all full captures and every original native refusal")
    count, ranks, signs = 0, set(), set()
    for case in fixture["cases"][32:]:
        values = {}
        for action in case["actions"]:
            if action["op"] == "neg":
                old, new = values[action["input"]], action["expected"]
                before_words, after_words = expected_words(c, old), expected_words(c, new)
                c.need(action["method"] in ("method", "operator")
                       and old["shape"] == new["shape"]
                       and old["requires_grad"] == new["requires_grad"]
                       and [word ^ 0x80000000 for word in before_words] == after_words,
                       "each neg fixture is exact sign-bit negation of its own complete input")
                count += 1
                ranks.add(len(new["shape"]))
                signs.update(word for word in before_words + after_words if word & 0x7fffffff == 0)
            if action.get("expected") is not None and "id" in action:
                values[action["id"]] = action["expected"]
    c.need(count == 12 and ranks == {0, 1, 2, 3, 4} and signs == {0, 0x80000000},
           "twelve actual neg calls cover ranks0..4 and both zero signs without normalization")
    hia = extension["complete_current_HIA_source"]
    c.need(hia["source"] == contract["source"] and hia["native"] == contract["native"]
           and hia["Owner"] == contract["Owner"] and hia["public_request"] == [3, 6]
           and hia["created_graph_kind"] == 6 and hia["element_sign_mask"] == 2147483648
           and hia["complete_transitive_closure_reproved"] is False
           and hia["original_HIA_modified"] is False, "explicit limited original HIA source evidence")
    plan_item = spec["helper_sources"]["source_plan"]
    plan_raw, plan_fact = c.whole(package / "heptatorch" / plan_item["path"], hia["source_plan"])
    inputs[plan_fact["path"]] = plan_fact
    plan = c.decode(plan_raw)
    c.need(hia["source_plan"] == plan_item["identity"] and plan["source"] == contract["source"]
           and plan["units_planned"] == 64 and plan["total_call_sites"] == 43583
           and plan["predicted_external_call_sites"] == 32732,
           "unchanged full original64 source plan and exact source call counts")
    plan_rows = {"tools/current_runtime/main3884_call_forwarders_source_v1/" + row["path"]: row
                 for row in plan["unit_roster"]}
    origins = hia["complete_module_origins"]
    c.need(len(origins) == len({row["path"] for row in origins}) == 12, "all12 unique source modules")
    for origin in origins:
        pin = {key: origin[key] for key in ("bytes", "sha256")}
        c.need(plan_rows[origin["path"]]["source"] == pin, "whole neg module belongs to original64 plan")
        if origin["path"] not in modules:
            body_raw, body_fact = c.whole(native / origin["path"], pin)
            modules[origin["path"]] = body_raw
            inputs[body_fact["path"]] = body_fact
        c.need(c.identity(modules[origin["path"]]) == pin, "whole module identity even when already read")
    old = {row["name"]: row for row in abi["complete_selected_functions"]}
    rows = hia["complete_selected_route_bodies"] + hia["complete_additional_bodies"]
    bodies = {row["name"]: row for row in rows}
    c.need(len(bodies) == len(rows) == hia["selected_body_count"] == 35
           and len(hia["complete_additional_bodies"]) == 9, "all35 unique complete neg evidence bodies")
    for row in rows:
        whole = modules[row["module"]]
        body = row["body"].encode("ascii", "strict")
        c.need(type(row["offset"]) is int and row["offset"] >= 0
               and whole[row["offset"]:row["offset"] + len(body)] == body
               and c.identity(body) == {key: row[key] for key in ("bytes", "sha256")}
               and body.endswith(b"end\n"), "whole neg HIA source and original offset: " + row["name"])
        calls = list(dict.fromkeys(re.findall(rb'\{"function":"([A-Za-z0-9_]+)"\}', body)))
        c.need([item.decode("ascii") for item in calls] == row["callees"], "every exact direct neg callee")
        interface = signature(c, row["name"], row["body"])
        if row["name"] in old:
            c.need(old[row["name"]] == row and interface == row["ABI"], "existing whole221 evidence retained")
    for caller, callee in hia["complete_direct_edges"]:
        c.need(caller in bodies and callee in bodies and callee in bodies[caller]["callees"],
               "actual complete neg route edge: " + caller + " -> " + callee)
    outside = sorted({name for row in rows for name in row["callees"] if name not in bodies})
    c.need(outside == hia["direct_successors_not_expanded"],
           "all unexpanded successors explicit; no whole closure claim")
    forward = hia["complete_forward_route"]
    c.need(len(forward) == 22 and forward[0] == "softmin_protocol_previous_command"
           and forward[-2:] == ["trans64_2448_previous_unary", "native_f32_negative_preserve"]
           and all((a, b) in [tuple(edge) for edge in hia["complete_direct_edges"]]
                   for a, b in zip(forward, forward[1:])), "entire actual operation6 forward route")
    c.need('value:u64 = bit.xor(word,negative_sign_mask)\n' in bodies["native_f32_negative_preserve"]["body"]
           and 'branch no_grad result(yc) record_node(sc,xc,yc,zero_c)' in bodies["native_f32_negative_preserve"]["body"]
           and 'graph_operation:u64 = const() {"value":6}' in bodies["native_f32_negative_preserve"]["body"]
           and 'v99:u64 = call(v96) {"function":"negf"}' in bodies["back_unary"]["body"]
           and 'v100:u64 = select(v98,v99,v96)' in bodies["back_unary"]["body"],
           "native forward sign-bit operation and original op6 backward negation")
    admission = dict(schema="heptatorch.public.neg-complete-source-admission.v1",
        source_extension=c.identity(raw), current_API=extension["current_API_identity"],
        current_profile=extension["current_profile_identity"], current_fixture=extension["current_fixture_identity"],
        entire_original_methods_retained=method_count, appended_public_methods=2, appended_Runtime_methods=1,
        original_cases=32, appended_cases=8, cases=40, actions=508, captures=277, original_baseline_cases=8,
        complete_HIA_bodies=35, complete_module_bindings=12, direct_edges=len(hia["complete_direct_edges"]),
        complete_transitive_closure_reproved=False, native_executed=False, Torch_executed=False,
        original_numeric_assertions_removed=False, actual_zero_values_normalized=False,
        higher_order_autograd_claimed=False, numeric_qualified=False)
    return dict(schema="heptatorch.public.neg-verified-beforeimages.v1",
        complete_parent_API=parent_api, complete_parent_profile=parent_profile,
        complete_parent_fixture=extension["complete_parent_fixture"],
        current_API_identity=extension["current_API_identity"],
        current_profile_identity=extension["current_profile_identity"],
        source_extension_identity=c.identity(raw), admission=admission)
