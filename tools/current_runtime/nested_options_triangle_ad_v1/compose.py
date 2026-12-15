#!/usr/bin/env python3
"""Graft the complete original60011 graph operator onto the exact nested/unary2371 source."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = HERE.parent
FUNCTIONS = 2380
PARENT_FUNCTIONS = 2371
PREFIX = "hianestedtrianglead"
ARGUMENTS = ("parent", "parent_admission")
OPCODE = GRAPH_CODE = 60011
NAMES = tuple("triangle60011_" + name for name in
              ("tensor", "backward", "context_valid", "command", "emit_response"))
WRAPPED = ("command", "partial_apply_node", "gradient_direct", "partial_check_node")
HOOK_NAMES = ("scalar_previous_incoming_mark_preserve_targets", "expm1_previous_incoming_describe")
GRAPH_HOOKS = (*WRAPPED[1:], *HOOK_NAMES)
DIRECT_HELPERS = {
    "dptr", "gadd", "get4", "getr", "getw", "public_node", "publish_tensor", "put4", "putw",
    "rankn_created_result", "rankn_i64_binary_strides", "rankn_previous_valid",
    "rankn_triangle60010_mask", "record", "taddr", "tensor_dtype", "terror",
    "tget", "tnew", "to_view_refresh",
}
POLICY_ROOTS = (
    "tensor_row_release", "private_tensor", "gradient_shape_matches", "gradient_binding",
    "gradient_reference_retain", "gradient_reference_release", "dtype_original_graph_node_release",
    "dtype_original_gradient_audit", "rankn_descriptor_valid", "u1542_rankn_adview_base_valid",
    "u1542_rankn_adview_descriptor_valid", "u1542_rankn_adview_public_state_valid",
)
MODULES = {
    "nested_options_int32_unary_v1/compose.py": "3d2f3bb984f2afd0db97092b58e470c94d9bfb46ae496cb1a327703a57ac466b",
    "rankn_triangle_autograd_v1/compose.py": "8bd814701321017246e6c0d220c694d74b88ad4534bc3069ebf5ff91af466dde",
    "rankn_triangle_autograd_v1/kernels.hepta": "c6fa37fedb8e31a370a4927452f9c0cce90f96a9c8669c62a071313c194a83d0",
    "triangle_integrated_v1/compose.py": "4e4ab498b5854ea51460e286e755be688d085c29e0658e96874dd741382cab64",
    "dual_autograd_v1/compose.py": "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3",
    "typed_owned_sgd_v1/compose.py": "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4",
    "rankn_roll_actual_v1/compose.py": "2d6264f5215be3e798de296d513810ed1d6bfdda10231f8b4e3b310b4dac2d43",
    "integrated_is_set_to1317_v1/rng03.hepta": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
}
ORIGINAL_COMMON_SHA = "9a2cee7868fa343d04dfdccde0afa72ddfad2bf6d2984d1d35f589031ea45572"
ORIGINAL_AD_SHA = "5b06e2ed1aaee991b194fd4c8ae0556ecd73105956cee06545ce96c27698c52b"
ORIGINAL_INTEGRATED_SHA = "c557f392d5e0c56e37fe03296dc1d8cbe579f54ab4a15e1106dafd7283fea60e"
CALL = re.compile(rb'call\(([^)]*)\) \{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}')


def need(ok, reason):
    if not ok:
        raise ValueError("nested triangular AD complete source: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary independent complete source")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key) for key in fields),
         "complete stable source read")
    return raw


def load(path, label):
    raw = read(path)
    spec = importlib.util.spec_from_file_location(label, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(read(path) == raw, "whole imported source unchanged")
    return module


def capturing():
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "complete fixed input " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "every repeated input is unchanged")
        return raw
    return inputs, capture


def native_templates(capture):
    for relative, pin in MODULES.items():
        capture(CURRENT / relative, dict(sha256=pin))
    frozen = load(CURRENT / "rankn_triangle_autograd_v1/compose.py", "nested_ad_complete_original_composer")
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "nested_ad_complete_source_primitives")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "nested_ad_complete_ssa_checker")
    calls = load(CURRENT / "rankn_roll_actual_v1/compose.py", "nested_ad_complete_call_audit")
    need(frozen.NAMES == NAMES and frozen.WRAPPED == WRAPPED
         and frozen.OPCODE == frozen.GRAPH_CODE == OPCODE,
         "complete original native graph operator inventory")
    frozen_raw = capture(CURRENT / "rankn_triangle_autograd_v1/compose.py")
    tree = ast.parse(frozen_raw)
    function = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "compose")
    selected = {}
    wanted = {"old", "new", "ownership_name", "ownership_old", "ownership_new"}
    for node in ast.walk(function):
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name in wanted:
                need(name not in selected, "unique complete original graph-hook literal")
                selected[name] = ast.literal_eval(node.value)
    need(set(selected) == wanted and frozen.PRESERVE == HOOK_NAMES[0]
         and selected["ownership_name"] == HOOK_NAMES[1],
         "both literal graph extensions extracted from the entire frozen original composer")
    hooks = {
        HOOK_NAMES[0]: (selected["old"], selected["new"]),
        HOOK_NAMES[1]: (selected["ownership_old"], selected["ownership_new"]),
    }
    kernels = capture(CURRENT / "rankn_triangle_autograd_v1/kernels.hepta")
    dispatchers = {name: frozen.dispatcher(name) for name in WRAPPED}
    return frozen, primitives, parser, calls, kernels, dispatchers, hooks


def validate_templates(kernels, dispatchers, hooks, templates):
    frozen, primitives, parser, _, original_kernels, original_dispatchers, original_hooks = templates
    authored = primitives.functions(kernels)
    need(tuple(authored) == NAMES and b"".join(authored.values()) == kernels,
         "five complete original HIA functions without duplicate or unparsed bytes")
    need(set(dispatchers) == set(WRAPPED) and set(hooks) == set(HOOK_NAMES),
         "four entire dispatch wrappers and both whole literal graph extensions")
    combined = dict(authored)
    for name, body in dispatchers.items():
        parsed = primitives.functions(body)
        need(list(parsed) == [name] and parsed[name] == body, "one complete dispatch body")
        combined[name] = body
    local_calls = 0
    for name, body in combined.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "whole native callable argument bound")
        for match in CALL.finditer(body):
            callee = match[2].decode()
            if callee in combined:
                arguments = match[1].split(b",") if match[1] else []
                need(len(arguments) == len(primitives.abi(combined[callee])["parameters"]),
                     "every complete local native call has its actual declared arity")
                local_calls += 1
    need(kernels == original_kernels
         and identity(kernels)["sha256"] == MODULES["rankn_triangle_autograd_v1/kernels.hepta"],
         "every original numerical HIA kernel byte")
    need(dispatchers == original_dispatchers
         and all(dispatchers[name] == frozen.dispatcher(name) for name in WRAPPED),
         "every complete original graph dispatch body")
    need(hooks == original_hooks and all(type(a) is type(b) is bytes and a and b and a != b
                                        for a, b in hooks.values()),
         "both exact original preserve/ownership extensions")
    direct = {name for body in authored.values() for name in primitives.direct(body)} - set(authored)
    need(direct == DIRECT_HELPERS and len(direct) == 20, "all twenty original direct native helpers")
    return dict(frozen_native_functions=len(authored), frozen_dispatchers=len(dispatchers),
        literal_graph_hooks=len(hooks), frozen_direct_helpers=len(direct),
        complete_local_native_calls_checked=local_calls,
        kernels=identity(kernels), dispatchers={name: identity(body) for name, body in dispatchers.items()},
        hooks={name: dict(before=identity(a), after=identity(b)) for name, (a, b) in hooks.items()})


def check_sources():
    inputs, capture = capturing()
    templates = native_templates(capture)
    frozen, primitives, parser, calls, kernels, dispatchers, hooks = templates
    proof = validate_templates(kernels, dispatchers, hooks, templates)
    rejected = []
    def reject(label, k=kernels, d=None, h=None):
        try:
            validate_templates(k, dispatchers if d is None else d, hooks if h is None else h, templates)
        except (ValueError, AssertionError) as error:
            rejected.append(dict(label=label, exception=type(error).__name__, message=str(error)))
        else:
            raise ValueError("required exact original source rejection accepted: " + label)
    reject("truncated-native-source", kernels[:-1])
    first = primitives.functions(kernels)[NAMES[0]]
    reject("duplicate-complete-native-function", kernels + first)
    reject("unparsed-native-source-suffix", kernels + b"invalid-top-level-suffix\n")
    declaration = b'  dtype:u64 = call(s,source) {"function":"tensor_dtype"}\n'
    need(kernels.count(declaration) == 1, "original first native SSA declaration")
    reject("duplicate-native-SSA", kernels.replace(declaration, declaration + declaration, 1))
    call = b'call(te_s,te_source,te_action,diagonal) {"function":"triangle60011_tensor"}'
    need(kernels.count(call) == 1, "whole original local constructor call")
    reject("wrong-local-native-call-arity", kernels.replace(call,
        b'call(te_s,te_source,te_action) {"function":"triangle60011_tensor"}', 1))
    maximum = b'maximum:u64 = const() {"value":4}'
    need(kernels.count(maximum) == 1, "original fixed rank bound")
    reject("changed-original-numerical-kernel", kernels.replace(maximum,
        b'maximum:u64 = const() {"value":8}', 1))
    changed_dispatch = dict(dispatchers)
    changed_dispatch["partial_apply_node"] = changed_dispatch["partial_apply_node"].replace(
        b'"triangle60011_backward"', b'"triangle60011_context_valid"')
    reject("changed-original-backward-dispatch", d=changed_dispatch)
    changed_hooks = dict(hooks)
    changed_hooks[HOOK_NAMES[0]] = (hooks[HOOK_NAMES[0]][0], hooks[HOOK_NAMES[0]][0])
    reject("removed-original-first-contribution-preserve-hook", h=changed_hooks)
    need(len(rejected) == 8, "all eight actual native-source corruption controls")
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete native-source inputs remain unchanged")
    return dict(schema="heptatorch.nested-triangle-ad.native-source-preflight.v1",
        status="PASS_COMPLETE_ORIGINAL_TRIANGLE_AD_SOURCE_CONTROLS", **proof,
        rejected_source_control_count=len(rejected), rejected_source_controls=rejected,
        original_functions_and_dispatchers_byte_identical=True,
        complete_receiving_parent_reconstruction_required=True,
        inputs=inputs, native_executed=False, actual_Torch_executed=False,
        numerical_qualification_transferred=False)


def compose(parent, parent_admission):
    paths = {name: Path(value).resolve(strict=True)
             for name, value in zip(ARGUMENTS, (parent, parent_admission))}
    inputs, capture = capturing()
    templates = native_templates(capture)
    frozen, primitives, parser, calls, kernels, dispatchers, hooks = templates
    static = validate_templates(kernels, dispatchers, hooks, templates)
    parent_raw = capture(paths["parent"])
    parent_proof = json.loads(capture(paths["parent_admission"]))
    need(parent_proof["schema"] == "heptatorch.nested-options-int32-unary.source.v1"
         and parent_proof["status"] == "PASS_COMPLETE_NESTED_OPTIONS_INT32_UNARY_SOURCE_INVERSES"
         and parent_proof["functions"] == PARENT_FUNCTIONS
         and parent_proof["prefix"] == "hianestedint32unary"
         and parent_proof["source"] == identity(parent_raw),
         "one exact complete2371 nested/forward/Int32-unary parent")
    previous = load(CURRENT / "nested_options_int32_unary_v1/compose.py", "triangle_ad_entire2371_parent")
    reproduced, reproduced_proof = previous.compose(
        *(Path(parent_proof["arguments"][name]) for name in previous.ARGUMENTS))
    need(reproduced == parent_raw and reproduced_proof == parent_proof
         and parent_proof["complete_parent_inverse"]
         and parent_proof["entire_original2366_and_all_ancestor_admissions_reexecuted"]
         and parent_proof["original_triangle_training_nested_AD_logical_factory_fill_lifetime_bodies_unchanged"],
         "complete2371 source and every receiving/unary/triangle/Int32/nested/training ancestor reexecuted")
    for path, fact in parent_proof["inputs"].items():
        capture(path, fact)
    triangle_proof = json.loads(capture(parent_proof["arguments"]["parent_admission"]))
    need(triangle_proof["functions"] == 2366
         and triangle_proof["status"] == "PASS_COMPLETE_NESTED_OPTIONS_TRIANGLE_SOURCE_INVERSES",
         "actual full2366 donor-selection ancestry")
    int32_proof = json.loads(capture(triangle_proof["arguments"]["parent_admission"]))
    need(int32_proof["functions"] == 2360
         and int32_proof["status"] == "PASS_COMPLETE_NESTED_OPTIONS_INT32_SOURCE_INVERSES",
         "actual full2360 source and original donor ancestry")
    original_arguments = int32_proof["arguments"]
    common_path = Path(original_arguments["triangle_base"])
    common_raw = capture(common_path, int32_proof["triangle_base"])
    integrated_raw = capture(original_arguments["triangle"], int32_proof["independent_triangle_donor"])
    isolated_raw = capture(original_arguments["donor"], int32_proof["isolated_int32_donor"])
    need(identity(common_raw)["sha256"] == ORIGINAL_COMMON_SHA
         and identity(integrated_raw)["sha256"] == ORIGINAL_INTEGRATED_SHA,
         "entire original2305 and original integrated2322 sources")
    original_ad, original_ad_proof = frozen.compose(common_path)
    integrated_module = load(CURRENT / "triangle_integrated_v1/compose.py", "triangle_ad_full_original2322")
    reproduced_integrated, integrated_proof = integrated_module.compose(common_path)
    need(identity(original_ad)["sha256"] == ORIGINAL_AD_SHA
         and original_ad_proof["complete_parent_inverse"]
         and reproduced_integrated == integrated_raw,
         "entire independent original2314 and2322 source construction and inverses")
    for proof in (original_ad_proof, integrated_proof):
        for path, fact in proof["inputs"].items():
            capture(path, fact)

    before, common, original, integrated, isolated = map(primitives.functions,
        (parent_raw, common_raw, original_ad, integrated_raw, isolated_raw))
    need(tuple(map(len, (before, common, original, integrated, isolated))) ==
         (2371, 2305, 2314, 2322, 2323), "every complete actual and historical source population")
    aliases = {"triangle60011_previous_" + name: name for name in WRAPPED}
    need(not (set(NAMES) | set(aliases)) & set(before)
         and not re.search(rb'"value"\s*:\s*60011\b', parent_raw),
         "60011 graph code, public opcode and all nine native names are unassigned in the entire current source")
    authored = primitives.functions(kernels)
    need(not set(NAMES) & set(isolated),
         "the complete isolated2323 Int32 donor has no original60011 AD kernels")
    for name, body in authored.items():
        need(body == original[name] == integrated[name],
             "entire original native AD kernel in both complete2314 and2322 AD donors: " + name)
    need(all(before[name] == common[name] for name in GRAPH_HOOKS),
         "all five existing generic graph hooks are byte-identical to the original2305 hooks; no nested-dual conflict")

    replacements, alias_bodies = {}, {}
    for alias, name in aliases.items():
        need(dispatchers[name] == original[name], "complete frozen original graph wrapper: " + name)
        alias_bodies[alias] = primitives.rename(before[name], name, alias)
        need(primitives.rename(alias_bodies[alias], alias, name) == before[name],
             "whole exact current graph/command fallback inverse: " + name)
        replacements[name] = dispatchers[name]
    hook_proofs = {}
    for name, (old, new) in hooks.items():
        replacements[name] = primitives.once(before[name], old, new)
        need(primitives.once(replacements[name], new, old) == before[name]
             and replacements[name] == original[name],
             "complete original graph preserve/ownership extension and whole current-function inverse")
        hook_proofs[name] = dict(before=identity(before[name]), after=identity(replacements[name]),
            original2305=identity(common[name]), original2314=identity(original[name]),
            entire_current_before_and_after_equal_original_graph_hooks=True,
            complete_function_inverse=True, only_original60011_classifier_added=True)
    candidate = parent_raw
    for name, replacement in replacements.items():
        candidate = primitives.once(candidate, before[name], replacement)
    suffix = kernels + b"".join(alias_bodies.values())
    candidate += suffix
    after = primitives.functions(candidate)
    need(len(after) == FUNCTIONS and set(after) == set(before) | set(NAMES) | set(aliases)
         and {name for name in before if before[name] != after[name]} == set(replacements)
         and len(replacements) == 6
         and all(after[name] == body for name, body in before.items() if name not in replacements),
         "exact2380 source: nine additions, six explicit graph hooks, all2365 other parent bodies unchanged")
    need(candidate.endswith(suffix), "entire exact appended source extent")
    recovered = candidate[:-len(suffix)]
    for name in reversed(tuple(replacements)):
        recovered = primitives.once(recovered, replacements[name], before[name])
    need(recovered == parent_raw, "every final2380 byte inverses to the complete2371 parent")

    old_aliases = {alias: primitives.rename(common[name], name, alias) for alias, name in aliases.items()}
    reconstructed_original = common_raw
    for name in replacements:
        reconstructed_original = primitives.once(reconstructed_original, common[name], after[name])
    old_suffix = b"".join(after[name] for name in NAMES) + b"".join(old_aliases.values())
    reconstructed_original += old_suffix
    need(reconstructed_original == original_ad,
         "final image's complete nine original functions and six hooks reconstruct the entire original2314 source")
    original_inverse = reconstructed_original[:-len(old_suffix)]
    for name in reversed(tuple(replacements)):
        original_inverse = primitives.once(original_inverse, after[name], common[name])
    need(original_inverse == common_raw, "complete independent original2314-to2305 inverse")
    direct_proofs = {}
    for name in sorted(DIRECT_HELPERS):
        need(before[name] == isolated[name] == after[name]
             and primitives.abi(before[name]) == primitives.abi(original[name]),
             "entire current direct helper equals the independently admitted2323 donor: " + name)
        direct_proofs[name] = dict(receiving=identity(before[name]), original2323=identity(isolated[name]),
            original2314=identity(original[name]), abi=primitives.abi(before[name]),
            whole_current_and2323_body_identical=True,
            original2314_body_identical=before[name] == original[name])
    closures, inherited, differences = {}, set(), {}
    for root in NAMES:
        closure = primitives.closure(after, root)
        shared = [name for name in closure["functions"] if name in before]
        inherited.update(shared)
        closures[root] = dict(functions=closure["functions"], external=closure["external"],
            receiving_bodies={name: identity(before[name]) for name in shared},
            changed_current_graph_hooks=[name for name in shared if name in replacements])
    for name in sorted(inherited):
        row = dict(receiving_before=identity(before[name]), receiving_after=identity(after[name]),
            abi=primitives.abi(after[name]), receiving_body_unchanged=before[name] == after[name],
            explicitly_changed_graph_hook=name in replacements,
            complete_current_source_and_all_ancestor_inverses_reexecuted=True)
        for label, source in (("original2314", original), ("original2323", isolated)):
            if name in source:
                need(primitives.abi(source[name]) == primitives.abi(after[name]),
                     "entire transitive same-name native callable ABI: " + name)
                row[label] = identity(source[name])
                row[label + "_body_identical"] = source[name] == after[name]
        if any(row.get(label + "_body_identical") is not True for label in ("original2314", "original2323")):
            differences[name] = row
    policy = {}
    for name in POLICY_ROOTS:
        need(name in before and after[name] == before[name],
             "whole current dual/shared-gradient/lifetime admission policy retained: " + name)
        policy[name] = dict(current=identity(after[name]), callees=primitives.direct(after[name]),
            whole_current_body_unchanged=True)
    forward_names = tuple("rankn_triangle60010_" + name for name in
                          ("mask", "fill", "tensor", "command", "emit_response"))
    need(all(after[name] == before[name] == common[name] for name in forward_names),
         "entire original60010 no-gradient feature remains unchanged")
    need(all(after[name] == before[name] for name in parent_proof["added_functions"])
         and after["rankn_i64_unary_command"] == before["rankn_i64_unary_command"],
         "entire current Int32/I64 unary implementation remains unchanged")
    families = {name: sorted(set(primitives.direct(body)) & {"ua_family", "tosgd_family"})
                for name, body in after.items()
                if set(primitives.direct(body)) & {"ua_family", "tosgd_family"}}
    offsets = [name for name, body in after.items()
               if re.search(rb'const\(\) \{"value":4088\}', body)]
    need(not families and not offsets
         and not any(name.startswith(("ua_", "ua2019_", "ua2071_", "ua2077_")) for name in after),
         "entire current source keeps per-node dispatch without a session-family selector")
    need(primitives.external(after) == primitives.external(before), "no added external native dependency")
    for name, body in after.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "whole native ABI argument bound")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta")
    call_audit = calls.audit(after, calls.functions(rng))
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every complete source and constructor unchanged")
    report = dict(schema="heptatorch.nested-options-triangle-ad.source.v1",
        status="PASS_COMPLETE_NESTED_OPTIONS_TRIANGLE_AD_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(candidate),
        source_sha256=identity(candidate)["sha256"], parent=identity(parent_raw),
        parent_functions=PARENT_FUNCTIONS, arguments={name: str(path) for name, path in paths.items()},
        parent_admission=identity(read(paths["parent_admission"])), complete_parent_inverse=True,
        entire_original2371_and_all_ancestor_admissions_reexecuted=True,
        complete_original2314_reconstruction_from_final_functions=True,
        complete_original2314_to2305_inverse=True,
        complete_original2322_integrated_donor_reexecuted=True,
        original2305=identity(common_raw), original2314=identity(original_ad),
        original2322=identity(integrated_raw), original2323=identity(isolated_raw),
        complete_native_kernel_donors={label: {name: identity(source[name]) for name in NAMES}
                                     for label, source in (("original2314", original), ("integrated2322", integrated))},
        isolated2323_contains_no_original60011_kernels=True,
        added_functions=[*NAMES, *aliases], changed_parent_functions=list(replacements),
        unchanged_parent_functions=2365, original_generic_graph_hooks_before_identical=list(GRAPH_HOOKS),
        whole_current_fallbacks={alias: dict(original_name=name, before=identity(before[name]),
            alias=identity(after[alias]), complete_function_inverse=True) for alias, name in aliases.items()},
        original_literal_graph_hooks=hook_proofs, complete_native_template_admission=static,
        complete_direct_helper_identities=direct_proofs,
        complete_transitive_helper_closures=closures, explicit_receiving_dependency_differences=differences,
        exact_current_dual_and_lifetime_policy_roots=policy,
        all_other_training_nested_dual_logical_Int32_factory_fill_unary_bodies_unchanged=True,
        entire_original60010_forward_unchanged=True, no_session_family_selector=True,
        selector_census=dict(functions=FUNCTIONS, family_callees=families, selector_offset_functions=offsets),
        native_triangle_ad_imported_functions=5, native_triangle_ad_fallback_aliases=4,
        native_triangle_ad_changed_existing_functions=6,
        opcode=60011, graph_code=60011, protocol_version=1, actions={"1": "tril", "2": "triu"},
        dtype_id=0, dtype="float32", rank_bounds=[2, 4], signed_diagonal_bits=64,
        backward=dict(existing_generic_graph_dispatch=True, original_gradient_entry=57,
            saved_input_value=False, saved_output_value=False, first_contribution_bits_preserved=True,
            original_graph_release=True, higher_order_graph=False),
        required_same_image_tests=dict(original_AD_cases=906, original_AD_complete_physical_replay=True,
            original_AD_resource_and_recovery_gate=True, original_AD_saved_gradient_corruption_control=True,
            original_forward4944_and_resource12=True, original_backward_driven_training48=True,
            all_parent_regressions=True, mixed_generic_and_typed_graphs_require_independent_tests=True),
        complete_call_audit=call_audit, inputs=inputs,
        source_only=True, native_built=False, native_executed=False, actual_Torch_executed=False,
        finite_original_AD_populations_executed_on_this_image=False,
        mixed_generic57_and_typed217_221_graphs_qualified=False,
        public_I64_indices60012_qualified=False, old_image_evidence_transferred=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    return candidate, report


def main():
    need(__debug__, "all source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in (*ARGUMENTS, "output"):
        parser.add_argument("--" + name.replace("_", "-"), type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent, args.parent_admission)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(
        json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    need(read(args.output / "aggregate.hepta") == source, "entire emitted native source readback")
    print(json.dumps({key: report[key] for key in ("status", "functions", "source")}, sort_keys=True))


if __name__ == "__main__":
    main()
