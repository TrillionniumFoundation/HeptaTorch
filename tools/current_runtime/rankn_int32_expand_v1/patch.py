#!/usr/bin/env python3
"""Add genuine retained Int32 expand views to the complete2400 native source."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = HERE.parent
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
LEDGER_SHA = "3b05ee56b66c4bc524700665c60a44da7818eb67c28051c9c486e9a134189fc2"
MOMENTUM_COMPOSER_SHA = "e0c251a2d943e44f3ba5c1cd4437fa33bbca6987665502ca4862ae9e96fd385f"
DUAL_COMPOSER_SHA = "8736e9b1974ef0285fd13afe9b57cdf9b7c01e07e400c09924e1bf02ddffdcfe"
TRIANGLE_PATCH_SHA = "5d93c2fdb8ee3c43c8ab6320492070af9a056caba3fcaa134ce34088a58af58c"
PARENTS = (2400,)
ADDED = ("rankn_int32_expand225_finish", "rankn_int32_expand225_descriptor",
         "rankn_int32_expand225_make", "rankn_int32_expand225_tensor",
         "rankn_int32_expand225_dispatch")
CHANGED = ("rankn_expand225_command",)
POLICIES = ("to_view_root_retain", "bind_alias", "tversion", "node_retain",
            "tensor_dtype", "to_view_audit", "rankn_previous_public_node",
            "rankn_previous_private_tensor", "rankn_views_base_private",
            "to_view_base_node", "to_view_base_release",
            "rankn_adview_common_private_base", "rankn_views_geometry_valid")
TOOLS = {
    "tools/current_runtime/dual_autograd_v1/compose.py":
        "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3",
    "tools/current_runtime/typed_owned_sgd_v1/compose.py":
        "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4",
    "tools/current_runtime/rankn_roll_actual_v1/compose.py":
        "2d6264f5215be3e798de296d513810ed1d6bfdda10231f8b4e3b310b4dac2d43",
}


def need(ok, reason):
    if not ok:
        raise ValueError("complete retained Int32 expand: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "ordinary complete single-link source")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink",
              "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and
         all(getattr(before, name) == getattr(after, name) for name in fields),
         "every byte of a stable source input")
    return raw


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def edit(original, edits):
    body, positions = original, []
    for row in edits:
        a, b, count = row["before"].encode(), row["after"].encode(), row["count"]
        need(a != b and type(count) is int and count > 0 and body.count(a) == count,
             "every exact complete source substitution")
        cursor = 0
        for _ in range(count):
            at = body.index(a, cursor)
            body = body[:at] + b + body[at+len(a):]
            positions.append((at, a, b))
            cursor = at + len(b)
    inverse = body
    for at, a, b in reversed(positions):
        need(inverse[at:at+len(b)] == b, "every complete original inverse offset")
        inverse = inverse[:at] + a + inverse[at+len(b):]
    need(inverse == original, "whole original function recovered byte for byte")
    return body


def selected(raw, name):
    pattern = (rb"^fn " + re.escape(name.encode()) +
               rb"\([^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n")
    matches = list(re.finditer(pattern, raw, re.M))
    need(len(matches) == 1, "one complete selected definition: " + name)
    return matches[0][0]


def static_sources():
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "complete fixed input " + str(path))
        need(inputs.setdefault(str(path), fact) == fact,
             "all repeated complete source inputs unchanged")
        return raw

    ledger = json.loads(capture(HERE / "source-edits.json", dict(sha256=LEDGER_SHA)))
    need(ledger["schema"] == "heptatorch.int32-expand.complete-source-derivations.v1"
         and ledger["parent_functions"] == list(PARENTS) and ledger["result_functions"] == 2405
         and ledger["added_functions"] == list(ADDED)
         and ledger["changed_functions"] == list(CHANGED)
         and ledger["new_opcodes"] == [] and ledger["opcode"] == 225 and ledger["version"] == 1
         and ledger["actions"] == {"1":"expand", "2":"expand_as"}
         and ledger["dtype_id"] == 7 and ledger["dtype_width"] == 4
         and ledger["geometry_width"] == 8 and ledger["rank_bounds"] == [0,64]
         and ledger["no_gradient_only"] and ledger["source_and_target_dtype_dispatch"]
         and ledger["original_source_and_target_path_preserved"],
         "existing225 protocol and both mixed dtype directions without a gradient extension")
    need(set(ledger["complete_source_tools"]) == set(TOOLS), "all three complete source tools")
    for path, pin in TOOLS.items():
        raw = capture(ROOT / path, ledger["complete_source_tools"][path])
        need(identity(raw)["sha256"] == pin, "whole source tool fixed independently")
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "int32_expand_full_primitives")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "int32_expand_full_ssa")
    dependency = ledger["complete_prior_triangle"]
    need(dependency["patch_path"] == "tools/current_runtime/rankn_int32_triangle_v1/patch.py"
         and dependency["patch"]["sha256"] == TRIANGLE_PATCH_SHA,
         "exact complete existing Int32 triangle source dependency")
    triangle_path = ROOT / dependency["patch_path"]
    capture(triangle_path, dependency["patch"])
    triangle = load(triangle_path, "int32_expand_complete_prior_triangle")
    tri_ledger, tri_bodies, tri_inputs = triangle.static_sources()
    capture(ROOT / dependency["source_ledger_path"], dependency["source_ledger"])
    need(dependency["source_ledger_path"] ==
         "tools/current_runtime/rankn_int32_triangle_v1/source-edits.json"
         and dependency["added_functions"] == list(triangle.ADDED)
         and dependency["changed_functions"] == list(triangle.CHANGED)
         and dependency["kernels"] == tri_ledger["kernels"]
         and dependency["command"] == tri_ledger["command"],
         "all existing triangle functions and complete original source derivations")
    for path, fact in tri_inputs.items():
        capture(path, fact)

    row = ledger["complete_original_expand"]
    raw = capture(ROOT / row["path"], row["source"])
    original_expand = primitives.functions(raw)
    need(tuple(original_expand) == tuple("rankn_expand225_" + name for name in
         ("lookup","target","extent","stride","store","fill","make","tensor","command","emit_response"))
         and b"".join(original_expand.values()) == raw
         and {name:identity(body) for name,body in original_expand.items()} == row["functions"],
         "all ten complete original225 bodies and all their bytes")
    derivations = ledger["whole_original_derivations"]
    need(tuple(derivations) == (*ADDED[:4], *CHANGED),
         "exactly four complete copied helpers and one two-callee command inverse")
    originals, derived = dict(original_expand), {}
    for name, row in derivations.items():
        raw = capture(ROOT / row["original_path"], row["original_source"])
        functions = primitives.functions(raw)
        need(b"".join(functions.values()) == raw and row["original_name"] in functions,
             "entire original HIA container without omitted source")
        original = functions[row["original_name"]]
        need(identity(original) == row["original"], "whole selected original function identity")
        originals[row["original_name"]] = original
        body = edit(original, row["edits"])
        need(identity(body) == row["derived"] and tuple(primitives.functions(body)) == (name,),
             "complete new body and full original inverse: " + name)
        derived[name] = body

    policies = {}
    need(tuple(ledger["complete_retention_and_public_policies"]) == POLICIES,
         "all thirteen complete root, release, public and geometry policies")
    for index, (name, row) in enumerate(ledger["complete_retention_and_public_policies"].items()):
        path = ROOT / row["path"]
        raw = capture(path, row["source"])
        if row["kind"] == "hia_function":
            original = selected(raw, row["original_name"])
        else:
            need(row["kind"] == "python_bytes_constant"
                 and name == "rankn_adview_common_private_base"
                 and row["constant"] == "PRIVATE_BODY",
                 "one complete fixed common-base literal")
            producer = load(path, "int32_expand_complete_policy_" + str(index))
            original = getattr(producer, row["constant"])
            need(type(original) is bytes, "entire admitted native policy literal")
        need(identity(original) == row["original"]
             and tuple(primitives.functions(original)) == (row["original_name"],),
             "full original policy and its complete definition")
        current = edit(original, row["edits"])
        need(identity(current) == row["current"]
             and tuple(primitives.functions(current)) == (name,),
             "complete existing root policy and exact original inverse")
        policies[name] = current
    momentum_row = ledger["complete_existing_momentum_base_gateway"]
    need(momentum_row["composer_path"] ==
             "tools/current_runtime/typed_owned_momentum_view_v1/compose.py"
         and momentum_row["composer"]["sha256"] == MOMENTUM_COMPOSER_SHA
         and momentum_row["current_name"] == momentum_row["original_name"]
             == "rankn_views_base_private"
         and momentum_row["alias_name"] == "tmv_previous_views_base_private",
         "the complete current momentum gateway and its retained original root policy")
    momentum_path = ROOT / momentum_row["composer_path"]
    capture(momentum_path, momentum_row["composer"])
    momentum = load(momentum_path, "int32_expand_complete_momentum_gateway_origin")
    need(momentum.ALIASES == {
             "rankn_views_base_private":"tmv_previous_views_base_private",
             "rankn_views_admit":"tmv_previous_views_admit"},
         "complete original momentum gateway alias map")
    need(momentum_row["dual_composer_path"] ==
             "tools/current_runtime/dual_options_training_v1/compose.py"
         and momentum_row["dual_composer"]["sha256"] == DUAL_COMPOSER_SHA
         and momentum_row["dual_admission_path"] ==
             "tools/current_runtime/dual_options_training_v1/admission-edits.json"
         and momentum_row["dual_changes_path"] ==
             "tools/current_runtime/dual_options_training_v1/changes.hepta",
         "exact previously integrated whole dual-training source producers")
    dual_path = ROOT / momentum_row["dual_composer_path"]
    capture(dual_path, momentum_row["dual_composer"])
    dual = load(dual_path, "int32_expand_existing_dual_training_policy_origin")
    need(dual.EDITS_SHA == momentum_row["dual_admission"]["sha256"]
         and dual.CHANGES_SHA == momentum_row["dual_changes"]["sha256"]
         and dual.LOCAL_BASE_CHANGES == {"rankn_views_base_private", "rankn_views_admit"},
         "whole existing dual composer declares both complete per-node base gateway inverses")
    dual_ledger = json.loads(capture(ROOT / momentum_row["dual_admission_path"],
                                    momentum_row["dual_admission"]))
    dual_record = dual_ledger["functions"][momentum_row["current_name"]]
    current_record = ledger["complete_retention_and_public_policies"][momentum_row["current_name"]]
    need(dual_record == momentum_row["dual_admission_record"]
         and current_record["original"] == dual_record["before"]
         and current_record["current"] == dual_record["after"]
         and current_record["edits"] == dual_record["edits"]
         and dual_record["complete_literal_inverse"] is True,
         "the entire existing1492-to1364 local-admission inverse is reused unchanged")
    dual_changes = capture(ROOT / momentum_row["dual_changes_path"], momentum_row["dual_changes"])
    need(selected(dual_changes, momentum_row["current_name"]) ==
             policies[momentum_row["current_name"]],
         "the complete current policy is the exact already-integrated dual HIA body")
    original_base_source = capture(ROOT / momentum_row["original_path"],
                                   momentum_row["original_source"])
    original_base = selected(original_base_source, momentum_row["original_name"])
    need(original_base == original_base_source
         and identity(original_base) == momentum_row["original"],
         "every byte of the original3117 root policy")
    base_alias = edit(original_base, momentum_row["alias_edits"])
    need(identity(base_alias) == momentum_row["alias"]
         and tuple(primitives.functions(base_alias)) == (momentum_row["alias_name"],)
         and primitives.abi(base_alias) == primitives.abi(original_base)
         and identity(policies[momentum_row["current_name"]]) == momentum_row["current"]
         and momentum_row["original_gateway_alias_source_identical"] is True
         and momentum_row["current_dual_momentum_wrapper_unchanged"] is True
         and momentum_row["session_family_guard_removed_by_existing_dual_composer"] is True,
         "full original root-body alias inverse and entire existing momentum wrapper")
    need(set(primitives.direct(policies[momentum_row["current_name"]])) ==
         {"tmv_previous_views_base_private", "rankn_previous_private_tensor",
          "tosgd_typed_node", "tosgd_momentum_valid", "getw"},
         "complete original-first and momentum-owned fallback dependency census")
    need(momentum_row["alias_name"] not in originals, "distinct complete preserved root alias")
    originals[momentum_row["alias_name"]] = base_alias
    foundation = ledger["existing_int32_geometry_foundation"]
    current_foundation = json.loads(capture(ROOT / foundation["path"], foundation["source"]))
    geometry = ledger["complete_retention_and_public_policies"]["rankn_views_geometry_valid"]
    need(foundation["path"] == "tools/current_runtime/rankn_triidx32_v1/source-edits.json"
         and foundation["name"] == "rankn_views_geometry_valid"
         and current_foundation["files"][foundation["name"]] == foundation["record"]
         and geometry["original"] == foundation["record"]["original"]
         and geometry["current"] == foundation["record"]["derived"]
         and geometry["edits"] == foundation["record"]["edits"],
         "existing Int32 root geometry is the exact previously admitted full-body extension")

    kernels = capture(HERE / "kernels.hepta", ledger["kernels"])
    command = capture(HERE / "command.hepta", ledger["command"])
    added = primitives.functions(kernels)
    need(tuple(added) == ADDED and b"".join(added.values()) == kernels,
         "exactly five complete new private functions, without unparsed bytes")
    need(command == derived[CHANGED[0]], "original225 command changes exactly two callees")
    for name in ADDED[:4]:
        need(added[name] == derived[name], "every copied function equals its full original inverse")
    need(set(ledger["authored_functions"]) == {ADDED[4]}
         and identity(added[ADDED[4]]) == ledger["authored_functions"][ADDED[4]],
         "one complete source-and-target dtype dispatcher")
    need(primitives.abi(command) == primitives.abi(originals[CHANGED[0]])
         and all(primitives.abi(added[name]) ==
                 primitives.abi(originals[derivations[name]["original_name"]]) for name in ADDED[:4])
         and primitives.abi(added[ADDED[4]]) == primitives.abi(originals["rankn_expand225_tensor"]),
         "all original complete callable signatures retained")
    need(set(primitives.direct(added[ADDED[4]])) == {
         "tensor_dtype", "rankn_previous_public_node", "rankn_int32_expand225_tensor",
         "rankn_expand225_tensor"},
         "dtype selection uses the complete public handle reader and exact old tensor fallback")
    need(added[ADDED[0]].count(b'"function":"to_view_root_retain"') == 1
         and added[ADDED[0]].count(b'"function":"rankn_triidx32_make_descriptor"') == 1
         and added[ADDED[0]].count(b'"function":"rankn_descriptor_valid"') == 1,
         "private construction is followed by the entire real root-retain and descriptor check")
    need(added[ADDED[3]].count(b'"function":"rankn_int32_triangle_lookup"') == 1
         and command.count(b'"function":"rankn_int32_triangle_lookup"') == 1
         and added[ADDED[2]].count(b'"function":"rankn_expand225_fill"') == 2,
         "both source and target use the complete scoped admission; original shape validation remains")
    need(b'"function":"node_retain"' in policies["to_view_root_retain"]
         and b'"function":"node_release"' in policies["to_view_base_release"]
         and b'"function":"bind_alias"' in tri_bodies["unary_bodies"]["constructor"],
         "unchanged root Tensor, Storage and Version retention and release")
    need(ledger["preserved_root_semantics"] == dict(real_retained_view=True,
         storage_and_version_alias=True, root_tensor_reference=True, root_hold_counter=True,
         incarnation_order=True, version_snapshot=True, root_release=True, audit=True,
         no_storage_alias_substitution=True),
         "the new225 result is a real retained view")
    for name, body in {**originals, **policies, **added, CHANGED[0]:command}.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "all whole callable signatures bounded")
    capture(Path(__file__).resolve())
    capture(HERE / "README.md")
    capture(HERE / "PROTOCOL.md")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete static inputs unchanged")
    return ledger, dict(originals=originals, original_expand=original_expand, derived=derived,
        policies=policies, added=added, kernels=kernels, command=command,
        triangle=triangle, tri_ledger=tri_ledger, tri_bodies=tri_bodies), inputs


def check_sources():
    ledger, bodies, inputs = static_sources()
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "int32_expand_control_parser")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "int32_expand_control_ssa")
    rejected = []
    def reject(label, action):
        try:
            action()
        except (AssertionError, ValueError, KeyError):
            rejected.append(label)
        else:
            raise AssertionError("accepted changed complete retained-view source: " + label)
    reject("truncated-complete-function", lambda: primitives.functions(bodies["kernels"][:-4]))
    reject("duplicate-complete-function", lambda: primitives.functions(
        bodies["kernels"] + bodies["added"][ADDED[0]]))
    reject("unparsed-source-suffix", lambda: primitives.functions(bodies["kernels"] + b"# extra\n"))
    dispatch = bodies["added"][ADDED[4]]
    duplicate = edit(dispatch, [dict(before="  int32_dtype:u64 = const()",
                                    after="  source_dtype:u64 = const()", count=1)])
    reject("duplicate-SSA", lambda: parser.check_ssa(ADDED[4], duplicate))
    wrong_arity = edit(dispatch, [dict(before="ta_floor,target_node) failed()",
                                     after="ta_floor,target_node) failed(ta_s)", count=1)])
    reject("wrong-block-arity", lambda: parser.check_ssa(ADDED[4], wrong_arity))
    def changed_body(label, raw, before, after, expected):
        mutated = edit(raw, [dict(before=before, after=after, count=1)])
        reject(label, lambda: need(identity(mutated) == expected, "complete exact function identity"))
    dispatch_identity = ledger["authored_functions"][ADDED[4]]
    changed_body("wrong-source-dtype", dispatch,
        'int32_dtype:u64 = const() {"value":7}', 'int32_dtype:u64 = const() {"value":2}',
        dispatch_identity)
    changed_body("wrong-target-dtype", dispatch,
        'other_int32:u64 = const() {"value":7}', 'other_int32:u64 = const() {"value":2}',
        dispatch_identity)
    changed_body("lost-mixed-target-route", dispatch,
        "branch int32_target extended(", "branch int32_target original(", dispatch_identity)
    changed_body("target-bypasses-public-handle-check", dispatch,
        '"function":"rankn_previous_public_node"', '"function":"rankn_lookup"', dispatch_identity)
    changed_body("old-dtypes-bypass-original-tensor", dispatch,
        '"function":"rankn_expand225_tensor"', '"function":"rankn_int32_expand225_tensor"',
        dispatch_identity)
    finish = bodies["added"][ADDED[0]]
    finish_identity = ledger["whole_original_derivations"][ADDED[0]]["derived"]
    changed_body("wrong-constructor", finish,
        '"function":"rankn_triidx32_make_descriptor"', '"function":"rankn_make_descriptor"',
        finish_identity)
    changed_body("lost-real-root-retain", finish,
        '"function":"to_view_root_retain"', '"function":"bind_alias"', finish_identity)
    changed_body("lost-int32-source-admission", bodies["command"],
        '"function":"rankn_int32_triangle_lookup"', '"function":"rankn_expand225_lookup"',
        ledger["command"])
    changed_body("changed-root-reference-policy", bodies["policies"]["to_view_root_retain"],
        '"function":"node_retain"', '"function":"node_release"',
        ledger["complete_retention_and_public_policies"]["to_view_root_retain"]["current"])
    need(len(rejected) == 14, "all fourteen full source and true-view controls rejected")
    prior = bodies["triangle"].check_sources()
    need(prior["status"] == "PASS_COMPLETE_INT32_TRIANGLE_SOURCE_INVERSES"
         and prior["rejected_source_control_count"] == 8,
         "complete prior triangle and unary source controls remain required")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every complete source input unchanged after controls")
    return dict(schema="heptatorch.int32-expand.static-source.v1",
        status="PASS_COMPLETE_INT32_EXPAND_SOURCE_INVERSES",
        added_functions=list(ADDED), changed_functions=list(CHANGED),
        whole_original_function_inverses=5, whole_original_expand_functions=10,
        complete_root_public_release_policies=len(POLICIES),
        complete_existing_momentum_base_gateway=ledger["complete_existing_momentum_base_gateway"],
        rejected_source_controls=rejected, rejected_source_control_count=14,
        complete_prior_triangle_source=prior, prior_triangle_source_control_count=8,
        source_and_target_int32_dispatch=True, true_root_retained_view=True,
        original_non_int32_source_and_target_tensor_unchanged=True,
        original_shape_storage_version_and_root_predicates_unchanged=True,
        parent_reconstructed_by_this_patch=False, complete_parent_reconstruction_required=True,
        inputs=inputs, source_only=True, native_executed=False, actual_Torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)


def apply(parent, parent_functions):
    need(parent_functions in PARENTS, "the explicit complete2400 source parent")
    ledger, bodies, inputs = static_sources()
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "int32_expand_parent_functions")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "int32_expand_parent_ssa")
    calls = load(CURRENT / "rankn_roll_actual_v1/compose.py", "int32_expand_parent_call_audit")
    before = primitives.functions(parent)
    need(len(before) == parent_functions and HEADER + b"".join(before.values()) == parent,
         "entire ordered receiving native source without omitted bytes")
    need(not set(ADDED) & set(before), "all five private225 names vacant")
    for name, raw in bodies["originals"].items():
        need(before[name] == raw, "whole original expand or view constructor: " + name)
    for name, raw in bodies["policies"].items():
        need(before[name] == raw, "entire existing root, release or public policy: " + name)

    triangle, tri = bodies["triangle"], bodies["tri_bodies"]
    for name, raw in tri["originals"].items():
        expected = tri["command"] if name == triangle.CHANGED[0] else raw
        need(before[name] == expected, "whole original or current triangle body: " + name)
    for name, raw in tri["added"].items():
        need(before[name] == raw, "entire existing private Int32 triangle body: " + name)
    for name, fact in bodies["tri_ledger"]["original_fixed_helpers"].items():
        need(identity(before[name]) == fact, "complete unchanged checked helper: " + name)
    need(before["rankn_flip_rawbool_store"] == tri["raw_store"],
         "whole current raw store retained")
    unary, unary_bodies = tri["unary"], tri["unary_bodies"]
    for name, raw in unary_bodies["added"].items():
        need(before[name] == raw, "all complete prior unary bodies retained")
    need(before[unary.CHANGED[0]] == unary_bodies["command"]
         and before["rankn_triidx32_make_descriptor"] == unary_bodies["constructor"],
         "complete existing unary command and private constructor retained")
    full_original_views = before["rankn_views_admit"]
    full_private_views = unary_bodies["fill"].edit(full_original_views,
        unary_bodies["fill_ledger"]["dynamic_current_views"]["edits"])
    view_name = bodies["tri_ledger"]["current_private_view_admission"]["name"]
    need(before[view_name] == full_private_views,
         "whole private view admission reverses to the actual complete old policy")
    fill_inputs = unary_bodies["fill"].static_sources()
    for path, fact in fill_inputs[2].items():
        need(path in inputs and inputs[path] == fact, "complete repeated admission inputs retained")
    for name, key in (("rankn_int32_fill_index_admit", "derived_index"),
                      ("rankn_int32_fill_legacy_views_admit", "derived_legacy")):
        need(before[name] == fill_inputs[1][key], "whole existing scoped Int32 admission retained")

    command_name = CHANGED[0]
    candidate = primitives.once(parent, before[command_name], bodies["command"]) + bodies["kernels"]
    after = primitives.functions(candidate)
    need(len(after) == parent_functions + 5 and tuple(after) == (*before, *ADDED)
         and set(after) == set(before) | set(ADDED)
         and {name for name in before if before[name] != after[name]} == set(CHANGED),
         "one two-callee command change and exactly five complete private additions")
    need(candidate.endswith(bodies["kernels"]) and HEADER + b"".join(after.values()) == candidate,
         "all successor source bytes admitted")
    inverse = primitives.once(candidate[:-len(bodies["kernels"])],
                              bodies["command"], before[command_name])
    need(inverse == parent, "whole candidate reverses to the exact complete2400 parent")
    for name, raw in bodies["added"].items():
        need(after[name] == raw, "all five new complete bodies emitted unchanged")
    need(primitives.external(after) == primitives.external(before),
         "no added external runtime dependency")
    for name, body in after.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "all complete callable signatures bounded")
    rng_path = CURRENT / "integrated_is_set_to1317_v1/rng03.hepta"
    rng = read(rng_path)
    need(identity(rng)["sha256"] == unary.RNG_SHA, "whole fixed native dependency source")
    inputs[str(rng_path.resolve(strict=True))] = identity(rng)
    call_audit = calls.audit(after, calls.functions(rng))
    closures = {name:primitives.closure(after, name) for name in (*ADDED, *CHANGED)}
    dependencies = {name for closure in closures.values() for name in closure["functions"]
                    if name in before and name not in CHANGED}
    preserved = {name:dict(identity=identity(before[name]), abi=primitives.abi(before[name]),
        complete_receiving_body_unchanged=after[name] == before[name]) for name in sorted(dependencies)}
    for name in POLICIES:
        need(after[name] == before[name], "every complete root/Owner/release policy unchanged")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete source inputs unchanged after composition")
    return candidate, dict(schema="heptatorch.int32-expand.complete-source.v1",
        status="PASS_COMPLETE_INT32_EXPAND_PARENT_AND_FUNCTION_INVERSES",
        parent=identity(parent), source=identity(candidate), parent_functions=parent_functions,
        functions=len(after), added_functions=list(ADDED), changed_functions=list(CHANGED),
        new_opcodes=[], opcode=225, version=1, actions=ledger["actions"],
        complete_parent_inverse=True, unchanged_parent_functions=parent_functions-1,
        whole_original_function_inverses=ledger["whole_original_derivations"],
        complete_original_expand=ledger["complete_original_expand"],
        complete_prior_triangle_dependency=ledger["complete_prior_triangle"],
        complete_root_public_release_policies=ledger["complete_retention_and_public_policies"],
        existing_int32_geometry_foundation=ledger["existing_int32_geometry_foundation"],
        complete_existing_momentum_base_gateway=ledger["complete_existing_momentum_base_gateway"],
        exact_private_constructor=bodies["tri_ledger"]["complete_private_constructor"],
        entire_private_views_inverse=dict(original=identity(full_original_views),
            derived=identity(full_private_views),
            edits=unary_bodies["fill_ledger"]["dynamic_current_views"]["edits"],
            complete_original_function_inverse=True),
        complete_receiving_dependency_bodies=preserved, complete_call_closures=closures,
        complete_call_audit=call_audit, dtype_id=7, dtype_width=4,
        geometry_width=8, rank_bounds=[0,64], source_and_target_int32_dispatch=True,
        real_root_retained_view=True, no_storage_alias_substitution=True,
        storage_version_root_incarnation_and_release_policies_unchanged=True,
        original_non_int32_source_and_target_tensor_unchanged=True,
        all_prior_triangle_unary_and_parent_numerical_bodies_unchanged=True,
        original_header_handle_publication_and_error_predicates_retained=True,
        no_gradient_only=True, full_parent_reconstruction_required_by_caller=True,
        parent_reconstructed_by_this_patch=False, source_only=True,
        native_executed=False, actual_Torch_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False, inputs=inputs)


def main():
    need(__debug__, "all complete source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path)
    parser.add_argument("--parent-functions", type=int, choices=PARENTS)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.parent is None:
        need(args.parent_functions is None, "static checks do not claim a complete native parent")
        report = check_sources()
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("x") as stream:
            stream.write(json.dumps(report, sort_keys=True, indent=2) + "\n")
    else:
        need(args.parent_functions is not None, "explicit complete parent profile")
        source, report = apply(read(args.parent), args.parent_functions)
        args.output.mkdir(parents=True, exist_ok=False)
        (args.output / "aggregate.hepta").write_bytes(source)
        (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        need(read(args.output / "aggregate.hepta") == source, "whole emitted native source readback")
    print(json.dumps({key:report[key] for key in ("status", "native_executed", "runtime_qualified")},
                     sort_keys=True))


if __name__ == "__main__":
    main()
