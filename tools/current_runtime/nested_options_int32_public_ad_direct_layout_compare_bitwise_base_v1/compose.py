#!/usr/bin/env python3
"""Merge complete2465 with the exact acquire2440 bitwise descendant and restore every complete source."""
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
FUNCTIONS = 2468
PARENT_FUNCTIONS = 2465
BITWISE_FUNCTIONS = 2443
COMMON_FUNCTIONS = 2440
COMMON_SHA = "c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"
PREFIX = "hianestedint32publicaddirectlayoutcomparebitwise"
PARENT_PREFIX = "hianestedint32publicaddirectlayoutcompare"
COMMON_PREFIX = "hianestedint32publicadacquire"
ARGUMENTS = ("parent", "parent_admission", "bitwise_parent", "bitwise_admission")
CHANGED = tuple(["rankn_i64_bitwise_command"])
ADDED = tuple(["rankn_int32_bitwise_fill","rankn_int32_bitwise_tensor","rankn_int32_bitwise_dispatch"])
MODULES = {
    "nested_options_int32_public_ad_direct_layout_compare_v1/compose.py": {
        "bytes": 41350,
        "sha256": "64ec59129753a23c31a50044dc596da26794c212dcc3c5502f838e475a7e5f79"
    },
    "nested_options_int32_public_ad_acquire_v1/compose.py": {
        "bytes": 20844,
        "sha256": "e91b5cdd3e4915b5bdfd246296977c72c4b664c81dda9ef672914c1b5b38c303"
    },
    "rankn_int32_bitwise_v1/patch.py": {
        "bytes": 25169,
        "sha256": "d1546572b14aa13d3ac3e3a197f3cf9b89fb9723ee98ed505725e4b13e440784"
    },
    "rankn_int32_bitwise_v1/source-edits.json": {
        "bytes": 13435,
        "sha256": "a5522b763db00cb30c949e84cef750854661722b74454b1b134fe0366d906b6a"
    }
}


def need(ok, reason):
    if not ok:
        raise ValueError("complete2468 direct-layout/comparison/bitwise union: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "ordinary complete single-link source")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and
         all(getattr(before, name) == getattr(after, name) for name in fields),
         "every complete source byte stable throughout reading")
    return raw


def load(path, label):
    path = Path(path).resolve(strict=True)
    raw = read(path)
    spec = importlib.util.spec_from_file_location(label, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(read(path) == raw, "whole imported producer remains unchanged")
    return value


def capturing():
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "whole fixed input: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "consistent whole repeated source input")
        return raw
    return inputs, capture


def layers(capture):
    for relative, fact in MODULES.items():
        capture(CURRENT / relative, fact)
    parent = load(CURRENT / "nested_options_int32_public_ad_direct_layout_compare_v1/compose.py",
                  "bitwise2468_complete_original2465_constructor")
    common = load(CURRENT / "nested_options_int32_public_ad_acquire_v1/compose.py",
                  "bitwise2468_complete_original_common2440_constructor")
    patch = load(CURRENT / "rankn_int32_bitwise_v1/patch.py",
                 "bitwise2468_unchanged_fixed2440_bitwise_constructor")
    left, right, inherited_common, left_patch, right_patch = parent.layers(capture)
    need(parent.FUNCTIONS == PARENT_FUNCTIONS and parent.PREFIX == PARENT_PREFIX
         and parent.COMMON_FUNCTIONS == COMMON_FUNCTIONS and parent.COMMON_SHA == COMMON_SHA
         and parent.ARGUMENTS == ("parent", "parent_admission", "comparison_parent", "comparison_admission")
         and parent.HEADER == HEADER and common.HEADER == inherited_common.HEADER == HEADER
         and common.FUNCTIONS == inherited_common.FUNCTIONS == COMMON_FUNCTIONS
         and common.PREFIX == inherited_common.PREFIX == COMMON_PREFIX
         and common.ARGUMENTS == inherited_common.ARGUMENTS == ("parent", "parent_admission"),
         "whole2465 union and identical complete fixed2440 constructor without flexible parent admission")
    need(left.FUNCTIONS == 2461 and right.FUNCTIONS == 2444
         and len(parent.PARENT_CHANGED) == 9 and len(parent.CHANGED) == 1
         and len(parent.PARENT_ADDED) == 21 and len(parent.ADDED) == 4
         and patch.PARENT_FUNCTIONS == COMMON_FUNCTIONS and patch.FUNCTIONS == BITWISE_FUNCTIONS
         and patch.PARENT_SHA == COMMON_SHA and patch.HEADER == HEADER
         and tuple(patch.CHANGED) == CHANGED and tuple(patch.ADDED) == ADDED
         and len(CHANGED) == 1 and len(ADDED) == 3
         and not set(CHANGED).intersection(parent.PARENT_CHANGED + parent.CHANGED)
         and not set(ADDED).intersection(parent.PARENT_ADDED + parent.ADDED)
         and not set(ADDED).intersection(parent.PARENT_CHANGED + parent.CHANGED),
         "unmodified strict2440 patch and disjoint9+1+1 changes with21+4+3 additions")
    return parent, common, patch


def modules(capture):
    parent, common, patch = layers(capture)
    return common.modules(capture)


def closure(functions, roots, primitives):
    reached, external, pending = set(), set(), list(roots)
    while pending:
        name = pending.pop()
        if name in reached or name in external:
            continue
        if name not in functions:
            external.add(name)
            continue
        reached.add(name)
        pending.extend(primitives.direct(functions[name]))
    return dict(functions=sorted(reached), external=sorted(external))


def check_sources():
    inputs, capture = capturing()
    parent, common, patch = layers(capture)
    previous = parent.check_sources()
    bitwise = patch.check_sources()
    base = common.check_sources()
    need(previous["schema"] == "heptatorch.nested-options-int32-public-ad-direct-layout-compare.source-controls.v1"
         and previous["status"] == "PASS_COMPLETE2465_DIRECT_LAYOUT_COMPARE_SOURCE_CONTROLS"
         and previous["functions"] == PARENT_FUNCTIONS and previous["common_functions"] == COMMON_FUNCTIONS
         and previous["disjoint_nine_plus_one_changes_and_twenty_one_plus_four_additions"]
         and previous["both_original_strict2440_patch_contracts_unmodified"]
         and previous["complete_both_parent_and_common_source_inverses_still_required"]
         and previous["direct_only_noncontiguous_raw16_leaf_scope_preserved"]
         and previous["new_public_noncontiguous_view_domain_not_enabled"]
         and previous["complete_original_Owner_clone_and_all_resource_limits_preserved"]
         and previous["every_original_unaffected_population_and_explicit_four_case_domain_migration_required"]
         and previous["all_comparison_2566_15396_24MiB_and_new_Int32_populations_required"],
         "complete unchanged2465 source preflight with all direct-layout and comparison boundaries")
    need(base["schema"] == "heptatorch.nested-options-int32-public-ad-acquire.source-controls.v1"
         and base["status"] == "PASS_COMPLETE2440_PUBLIC_ACQUIRE_SOURCE_CONTROLS"
         and base["functions"] == COMMON_FUNCTIONS
         and canonical(previous["complete_common_acquire2440_source_controls"]) == canonical(base),
         "every field of the complete original common2440 source controls retained")
    need(bitwise["schema"] == "heptatorch.int32-bitwise.static-source.v1"
         and bitwise["status"] == "PASS_COMPLETE_INT32_BITWISE_SOURCE_INVERSES"
         and bitwise["functions"] == BITWISE_FUNCTIONS and bitwise["parent_functions"] == COMMON_FUNCTIONS
         and bitwise["parent_source_sha256"] == COMMON_SHA
         and bitwise["parent_profile"] == "nestedint32publicadacquire_2440"
         and bitwise["added_functions"] == list(ADDED) and bitwise["changed_functions"] == list(CHANGED)
         and len(bitwise["whole_original_function_inverses"]) == 4
         and bitwise["rejected_source_control_count"] == 11
         and bitwise["complete_previous_source_check"]["rejected_source_control_count"] == 12
         and bitwise["complete_previous_source_check"]["complete_previous_source_check"]["rejected_source_control_count"] == 12
         and bitwise["complete_previous_source_check"]["complete_previous_source_check"]["complete_prior_binary_source"]["rejected_source_control_count"] == 7
         and bitwise["complete_previous_source_check"]["complete_previous_source_check"]["complete_prior_binary_source"]["prior_unary_source_control_count"] == 7
         and bitwise["current_corrected_Int32_binary_and_empty_layout_reused"]
         and bitwise["original_owner_allocation_release_and_transaction_paths_unchanged"],
         "complete bitwise11, empty12, layout12, binary7 and unary7 controls retained")
    for item in (previous, bitwise, base):
        need(item["source_only"] and not any(item[key] for key in
             ("native_built", "native_executed", "actual_Torch_executed", "runtime_qualified")),
             "all three source proofs retain unexecuted numerical scope")
        for path, fact in item["inputs"].items():
            capture(path, fact)
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every input remains unchanged after all complete controls")
    return dict(schema="heptatorch.nested-options-int32-public-ad-direct-layout-compare-bitwise.source-controls.v1",
        status="PASS_COMPLETE2468_DIRECT_LAYOUT_COMPARE_BITWISE_SOURCE_CONTROLS",
        functions=FUNCTIONS, parent_functions=PARENT_FUNCTIONS, bitwise_functions=BITWISE_FUNCTIONS,
        common_functions=COMMON_FUNCTIONS, complete_original2465_source_controls=previous,
        complete_original2443_bitwise_source_controls=bitwise,
        complete_common_acquire2440_source_controls=base,
        changed_parent_functions=list(CHANGED), added_functions=list(ADDED),
        disjoint_nine_plus_one_plus_one_changes_and_twenty_one_plus_four_plus_three_additions=True,
        strict_fixed2440_bitwise_patch_unmodified=True,
        complete_parent_bitwise_and_common_inverses_still_required=True,
        direct_only_noncontiguous_raw16_leaf_scope_preserved=True,
        new_public_noncontiguous_view_domain_not_enabled=True,
        complete_original_comparison_Bool_and_I64_bitwise_bodies_preserved=True,
        complete_original_clone_and_Owner10_19_policies_preserved=True,
        original20MiB_128MiB_24MiB_and_bitwise56MiB_limits_preserved=True,
        all_original_and_new_same_image_populations_required=True,
        inputs=inputs, source_only=True, native_built=False, native_executed=False,
        actual_Torch_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)


def compose(parent, parent_admission, bitwise_parent, bitwise_admission):
    paths = {name: Path(value).resolve(strict=True)
             for name, value in zip(ARGUMENTS, (parent, parent_admission, bitwise_parent, bitwise_admission))}
    inputs, capture = capturing()
    producer, common_producer, patch = layers(capture)
    parent_raw, bitwise_raw = capture(paths["parent"]), capture(paths["bitwise_parent"])
    previous = json.loads(capture(paths["parent_admission"]))
    bitwise = json.loads(capture(paths["bitwise_admission"]))
    parent_changes = producer.PARENT_CHANGED + producer.CHANGED
    parent_additions = producer.PARENT_ADDED + producer.ADDED
    need(previous["schema"] == "heptatorch.nested-options-int32-public-ad-direct-layout-compare.source.v1"
         and previous["status"] == "PASS_COMPLETE2465_DIRECT_LAYOUT_COMPARE_SOURCE_INVERSES"
         and previous["functions"] == PARENT_FUNCTIONS and previous["prefix"] == PARENT_PREFIX
         and previous["source"] == identity(parent_raw)
         and previous["source_sha256"] == identity(parent_raw)["sha256"]
         and previous["common_functions"] == COMMON_FUNCTIONS
         and previous["common_parent"]["sha256"] == COMMON_SHA
         and previous["complete_parent_inverse"] and previous["complete_comparison_parent_inverse"]
         and previous["complete_common_parent_inverse"] and previous["complete_common_inverse_through_each_parent"]
         and previous["complete_parent_inverse_identity"] == previous["parent"]
         and previous["complete_comparison_parent_inverse_identity"] == previous["comparison_parent"]
         and previous["complete_common_parent_inverse_identity"] == previous["common_parent"]
         and previous["complete_original_both_parents_and_every_ancestor_constructor_reexecuted"]
         and previous["complete_original_admissions_equal_without_omitting_fields"]
         and previous["both_original_strict2440_patch_contracts_unmodified"]
         and previous["disjoint_nine_plus_one_changes_and_twenty_one_plus_four_additions"]
         and previous["changed_common_functions"] == list(parent_changes)
         and previous["added_common_functions"] == list(parent_additions)
         and previous["unchanged_common_functions"] == 2430
         and previous["new_noncontiguous_direct_leaf_source_present"]
         and previous["new_noncontiguous_public_user_view_source_present"] is False,
         "whole original2465 source, all three full inverses and precise direct-only domain")
    need(bitwise["schema"] == "heptatorch.int32-bitwise.complete-source.v1"
         and bitwise["status"] == "PASS_COMPLETE_INT32_BITWISE_PARENT_AND_FUNCTION_INVERSES"
         and bitwise["functions"] == BITWISE_FUNCTIONS and bitwise["parent_functions"] == COMMON_FUNCTIONS
         and bitwise["parent_profile"] == "nestedint32publicadacquire_2440"
         and bitwise["source"] == identity(bitwise_raw)
         and bitwise["source_sha256"] == identity(bitwise_raw)["sha256"]
         and bitwise["parent"] == previous["common_parent"]
         and bitwise["parent"]["sha256"] == COMMON_SHA
         and bitwise["complete_parent_inverse"] and bitwise["complete_parent_inverse_identity"] == bitwise["parent"]
         and bitwise["added_functions"] == list(ADDED) and bitwise["changed_functions"] == list(CHANGED)
         and bitwise["unchanged_parent_functions"] == 2439
         and bitwise["full_parent_reconstruction_required_by_caller"]
         and bitwise["parent_reconstructed_by_this_patch"] is False
         and bitwise["current_corrected_Int32_binary_and_empty_layout_reused"],
         "strict bitwise2443 source delta requires the complete fixed common source to be reconstructed here")
    for proof in (previous, bitwise):
        need(proof["source_only"] and not any(proof[key] for key in
             ("native_built", "native_executed", "actual_Torch_executed", "old_image_evidence_transferred",
              "runtime_qualified")),
             "both source-only descendants retain unexecuted numerical qualification")
        for path, fact in proof["inputs"].items():
            capture(path, fact)
    repeated_parent, repeated_parent_proof = producer.compose(
        *(Path(previous["arguments"][name]) for name in producer.ARGUMENTS))
    need(repeated_parent == parent_raw and canonical(repeated_parent_proof) == canonical(previous),
         "entire original2465 constructor and every source admission field reexecuted without projection")
    common = previous["complete_original_acquire2440_source_admission"]
    need(common["schema"] == "heptatorch.nested-options-int32-public-ad-acquire.source.v1"
         and common["status"] == "PASS_COMPLETE2440_PUBLIC_ACQUIRE_SOURCE_INVERSES"
         and common["functions"] == COMMON_FUNCTIONS and common["prefix"] == COMMON_PREFIX
         and common["source"] == bitwise["parent"] == previous["common_parent"],
         "exact complete common2440 source and admission")
    common_raw, common_proof = common_producer.compose(
        *(Path(common["arguments"][name]) for name in common_producer.ARGUMENTS))
    need(identity(common_raw) == common["source"] and identity(common_raw)["sha256"] == COMMON_SHA
         and canonical(common_proof) == canonical(common),
         "all common2440 source bytes and complete ancestor admission rebuilt independently")
    for path, fact in common["inputs"].items():
        capture(path, fact)
    repeated_bitwise, repeated_bitwise_proof = patch.apply(common_raw, identity(common_raw))
    need(repeated_bitwise == bitwise_raw and canonical(repeated_bitwise_proof) == canonical(bitwise),
         "apply the unchanged fixed2440 patch only to the actual complete reconstructed common source")
    for path, fact in repeated_bitwise_proof["inputs"].items():
        capture(path, fact)
    *_, primitives, ssa, calls = common_producer.modules(capture)
    base, before, side = (primitives.functions(raw) for raw in (common_raw, parent_raw, bitwise_raw))
    need(len(base) == COMMON_FUNCTIONS and len(before) == PARENT_FUNCTIONS and len(side) == BITWISE_FUNCTIONS
         and HEADER + b"".join(base.values()) == common_raw
         and HEADER + b"".join(before.values()) == parent_raw
         and HEADER + b"".join(side.values()) == bitwise_raw
         and list(before) == list(base) + list(parent_additions)
         and list(side) == list(base) + list(ADDED)
         and {name for name in base if base[name] != before[name]} == set(parent_changes)
         and {name for name in base if base[name] != side[name]} == set(CHANGED)
         and not set(CHANGED).intersection(parent_changes)
         and not set(ADDED).intersection(before)
         and not set(parent_additions).intersection(side),
         "every ordered complete source and exact disjoint10+1 changed bodies with25+3 additions")
    for name in parent_changes + CHANGED:
        need(primitives.abi(base[name]) == primitives.abi(before[name]) == primitives.abi(side[name]),
             "unchanged complete callable ABI across both source sides: " + name)
    after = {name:side[name] if name in CHANGED else body for name, body in before.items()}
    after.update({name:side[name] for name in ADDED})
    candidate = HEADER + b"".join(after.values())
    need(len(after) == FUNCTIONS and primitives.functions(candidate) == after
         and list(after) == list(base) + list(parent_additions) + list(ADDED)
         and {name for name in before if before[name] != after[name]} == set(CHANGED)
         and all(after[name] == before[name] for name in before if name not in CHANGED)
         and all(after[name] == before[name] for name in parent_changes + parent_additions)
         and all(after[name] == side[name] for name in CHANGED + ADDED)
         and {name for name in base if base[name] != after[name]} == set(parent_changes + CHANGED),
         "one complete2468 image retains all2464 other2465 bodies and all existing direct-layout/comparison deltas")

    parent_inverse = dict(after)
    for name in CHANGED:
        parent_inverse[name] = before[name]
    for name in ADDED:
        del parent_inverse[name]
    parent_inverse_raw = HEADER + b"".join(parent_inverse.values())
    need(parent_inverse_raw == parent_raw, "every original2465 byte restored in its complete original order")
    bitwise_inverse = dict(after)
    for name in parent_changes:
        bitwise_inverse[name] = side[name]
    for name in parent_additions:
        del bitwise_inverse[name]
    bitwise_inverse_raw = HEADER + b"".join(bitwise_inverse.values())
    need(bitwise_inverse_raw == bitwise_raw, "every exact2443 bitwise source byte recovered through the union")
    common_inverse = dict(after)
    for name in parent_changes + CHANGED:
        common_inverse[name] = base[name]
    for name in parent_additions + ADDED:
        del common_inverse[name]
    common_inverse_raw = HEADER + b"".join(common_inverse.values())
    need(common_inverse_raw == common_raw and identity(common_inverse_raw)["sha256"] == COMMON_SHA,
         "all exact fixed2440 bytes recovered through the complete combined source")
    for recovered, changed_names, added_names in (
        (parent_inverse, parent_changes, parent_additions), (bitwise_inverse, CHANGED, ADDED)):
        recovered_common = dict(recovered)
        for name in changed_names:
            recovered_common[name] = base[name]
        for name in added_names:
            del recovered_common[name]
        need(HEADER + b"".join(recovered_common.values()) == common_raw,
             "each whole parent inverse independently recovers the same complete common source")
    ledger = json.loads(capture(CURRENT / "rankn_int32_bitwise_v1/source-edits.json"))
    rows = ledger["whole_original_derivations"]
    need(len(rows) == 4 and [row["new_name"] for row in rows] == list(ADDED + CHANGED)
         and len(rows[-1]["edits"]) == 1 and rows[-1]["edits"][0]["count"] == 1
         and rows[-1]["original_name"] == CHANGED[0],
         "three complete original private-function derivations plus one full original dispatcher callee edit")
    command_row = rows[-1]
    need(identity(base[CHANGED[0]]) == command_row["original_function"]
         and patch.edit(base[CHANGED[0]], command_row["edits"]) == after[CHANGED[0]]
         and before[CHANGED[0]] == base[CHANGED[0]],
         "the actual union dispatcher still has the exact one-callee original body inverse")
    old_call = command_row["edits"][0]["before"].encode()
    new_call = command_row["edits"][0]["after"].encode()
    need(after[CHANGED[0]].count(new_call) == 1
         and after[CHANGED[0]].replace(new_call, old_call) == base[CHANGED[0]],
         "direct full-byte dispatcher reverse restores the unchanged original common and2465 command")
    retained, disposition = {}, {}
    for name, fact in previous["retained_complete_native_roots"].items():
        need(identity(before[name]) == fact, "each entire recorded2465 policy body")
        if name in CHANGED:
            disposition[name] = dict(original=fact, current=identity(after[name]),
                                     complete_original_body_inverse=command_row)
        else:
            need(after[name] == before[name], "whole2465 policy remains identical: " + name)
            retained[name] = fact
    preserved_bitwise, bitwise_changed_policy = {}, {}
    for name, fact in bitwise["complete_current_parent_function_identities"].items():
        need(identity(base[name]) == fact, "all complete fixed bitwise common-parent bodies")
        if name in CHANGED:
            bitwise_changed_policy[name] = dict(original=fact, current=identity(after[name]),
                                                complete_original_body_inverse=command_row)
        else:
            need(after[name] == base[name], "whole current bitwise storage/layout/math dependency retained: " + name)
            preserved_bitwise[name] = fact
            retained[name] = fact
    for name, fact in bitwise["original_fixed_helper_identities"].items():
        need(identity(base[name]) == fact and after[name] == base[name],
             "whole original bitwise checked geometry, storage, publication and Owner helper")
        retained[name] = fact
    old_i64 = {}
    for name in ("rankn_i64_bitwise_combine", "rankn_i64_bitwise_fill", "rankn_i64_bitwise_tensor",
                 "rankn_i64_bitwise_emit_response", "rankn_i64_bitwise_previous_command"):
        need(after[name] == before[name] == base[name] == side[name],
             "all five whole original I64 mathematical/layout/response/fallback bodies")
        old_i64[name] = identity(after[name])
    for name, fact in previous["complete_original_I64_comparison_math_and_layout"].items():
        need(identity(after[name]) == fact and after[name] == before[name],
             "all eleven complete original I64 comparison bodies retained")
    for name in producer.CHANGED + producer.ADDED:
        need(after[name] == before[name], "every full Bool comparison dispatcher and private mathematical body")
    imported = {}
    for name, fact in previous["complete_Owner_import_body_identities"].items():
        need(after[name] == before[name] == base[name]
             and identity(after[name]) == fact
             and common["complete_Owner_import_body_identities"][name] == fact,
             "every whole original Owner aggregate import unchanged")
        imported[name] = fact
    need(len(imported) == 19 and primitives.external(after) == primitives.external(before) ==
         primitives.external(side) == primitives.external(base),
         "all nineteen actual Owner imports and the complete original external dependency set")
    left, right, _, direct_patch, comparison_patch = producer.layers(capture)
    owners = capture(CURRENT / "integrated_is_set_to1317_v1/owners.hepta",
                     dict(sha256="eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"))
    owner_proof = direct_patch.owner_support(base, after, owners, primitives)
    need(len(owner_proof["definitions"]) == 10
         and owner_proof["aggregate_imports"] == imported and owner_proof["whole_transaction_unit_unchanged"]
         and canonical(owner_proof) == canonical(previous["complete_Owner_support"]),
         "whole original transaction unit and all ten complete definitions preserve exact framing and ABI")
    for name, body in after.items():
        ssa.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "all2468 callable SSA and full ABI checks")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta",
                  dict(sha256="7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"))
    audit = calls.audit(after, calls.functions(rng))
    roots = parent_changes + parent_additions + CHANGED + ADDED
    outer = closure(after, ("command",), primitives)
    need(len(roots) == 39 and set(roots) <= set(outer["functions"])
         and "rankn_i64_bitwise_tensor" in outer["functions"],
         "all39 changed/new complete roots and the original I64 fallback remain reachable from the actual command")
    current_closures = {name:closure(after, (name,), primitives) for name in roots}
    dependencies = {}
    for label, original, original_roots, permitted in (
        ("union2465", before, parent_changes + parent_additions, set(CHANGED)),
        ("bitwise2443", side, CHANGED + ADDED, set(parent_changes))):
        old_closure = closure(original, original_roots, primitives)
        current_closure = closure(after, original_roots, primitives)
        identical, changed_dependencies = {}, {}
        for name in old_closure["functions"]:
            need(name in after and primitives.abi(original[name]) == primitives.abi(after[name]),
                 "each actual original dependency keeps its full callable ABI")
            if original[name] == after[name]:
                identical[name] = identity(after[name])
            else:
                need(name in permitted, "every changed dependency belongs to the complete explicitly merged other delta")
                changed_dependencies[name] = dict(original=identity(original[name]), current=identity(after[name]),
                    abi=primitives.abi(after[name]), complete_other_parent_inverse_required=True)
        dependencies[label] = dict(original_closure=old_closure, current_closure=current_closure,
            unchanged_complete_dependencies=identical, explicit_other_parent_changes=changed_dependencies)
    family = {name:sorted(set(primitives.direct(body)) & {"ua_family", "tosgd_family"})
              for name, body in after.items()
              if set(primitives.direct(body)) & {"ua_family", "tosgd_family"}}
    selectors = [name for name, body in after.items()
                 if re.search(rb'const\(\) \{"value":4088\}', body)]
    need(not family and not selectors, "no global session-family selector introduced")
    static = check_sources()
    need(canonical(static["complete_original2465_source_controls"]) ==
             canonical(previous["complete_static_preflight"])
         and canonical(static["complete_original2443_bitwise_source_controls"]) ==
             canonical(bitwise["complete_static_source_check"]),
         "all original complete source-control results agree through both native derivations")
    for path, fact in static["inputs"].items():
        capture(path, fact)

    required = dict(previous["required_same_image_tests"])
    bitwise_requirement = bitwise["all_original_and_new_same_image_populations_required"]
    need(bitwise_requirement == ledger["original_I64_same_image_requirement"]
         and bitwise_requirement["pairs"] == 2559 and bitwise_requirement["action_calls"] == 7677
         and bitwise_requirement["successful_outputs"] == 7485 and bitwise_requirement["broadcast_refusals"] == 192
         and bitwise_requirement["lifecycle_cases"] == 12 and bitwise_requirement["same_frame_successes"] == 3
         and bitwise_requirement["late_failure_cases"] == 8 and bitwise_requirement["allocation_limit_bytes"] == 56 << 20
         and bitwise_requirement["actual_allocation_failures"] == bitwise_requirement["same_child_recovered_outputs"] == 3
         and bitwise_requirement["complete_original_population_and_controls_required"]
         and bitwise_requirement["complete_new_Int32_adaptation_required"]
         and bitwise_requirement["full_new_actual_private_reference_and_raw_Owner_replay_required"],
         "entire original2559 I64 matrix and all real56MiB resource, lifetime and rollback obligations")
    required.update(
        complete_original2465_and_new_Int32_bitwise_populations_on_one2468_image_required=True,
        original_I64_bitwise2559_pairs7677_calls7485_outputs192_broadcast_refusals_required=True,
        original_I64_bitwise12_lifetimes3_same_frame_successes8_late_failures_required=True,
        original_bitwise56MiB3_allocation_failures3_same_child_recoveries_required=True,
        complete_new_Int32_bitwise_full_population_and_actual_private_Torch_required=True,
        complete_original_and_new_bitwise_physical_Owner_raw_replay_required=True,
        actual_same_Owner_direct_layout_AD_Int32_comparison_and_bitwise_both_orders_required=True,
        both_source_parents_and_all_prior_numerical_qualifications_not_transferred=True)
    need(previous["original_resource_limits_bytes"] == [20 << 20, 128 << 20]
         and previous["original_comparison_resource_limit_bytes"] == 24 << 20
         and previous["new_noncontiguous_public_user_view_source_present"] is False
         and previous["no_gradient_Version_reset_or_synthetic_Tensor_identity"]
         and previous["original_optimizer_noncontiguous_parameter_domain_not_extended"],
         "all original actual memory boundaries and precise direct-only lifetime/optimizer domains unchanged")
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete inputs stable after every merged-source audit")
    return candidate, dict(
        schema="heptatorch.nested-options-int32-public-ad-direct-layout-compare-bitwise.source.v1",
        status="PASS_COMPLETE2468_DIRECT_LAYOUT_COMPARE_BITWISE_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(candidate), source_sha256=identity(candidate)["sha256"],
        arguments={name:str(path) for name, path in paths.items()},
        parent_functions=PARENT_FUNCTIONS, parent=identity(parent_raw),
        bitwise_functions=BITWISE_FUNCTIONS, bitwise_parent=identity(bitwise_raw),
        common_functions=COMMON_FUNCTIONS, common_parent=identity(common_raw),
        complete_original2465_source_admission=previous,
        complete_original2443_bitwise_source_admission=bitwise,
        complete_original_acquire2440_source_admission=common,
        complete_original2465_and_all_ancestor_constructors_reexecuted=True,
        complete_original_admissions_equal_without_omitting_fields=True,
        strict_fixed2440_bitwise_patch_unmodified=True,
        complete_parent_inverse=True, complete_parent_inverse_identity=identity(parent_inverse_raw),
        complete_bitwise_parent_inverse=True, complete_bitwise_parent_inverse_identity=identity(bitwise_inverse_raw),
        complete_common_parent_inverse=True, complete_common_parent_inverse_identity=identity(common_inverse_raw),
        complete_common_inverse_through_each_parent=True,
        changed_parent_functions=list(CHANGED), added_functions=list(ADDED),
        unchanged_parent_functions=PARENT_FUNCTIONS - len(CHANGED),
        changed_bitwise_parent_functions=list(parent_changes), added_bitwise_parent_functions=list(parent_additions),
        unchanged_bitwise_parent_functions=BITWISE_FUNCTIONS - len(parent_changes),
        changed_common_functions=list(parent_changes + CHANGED), added_common_functions=list(parent_additions + ADDED),
        unchanged_common_functions=COMMON_FUNCTIONS - len(parent_changes + CHANGED),
        disjoint_nine_plus_one_plus_one_changes_and_twenty_one_plus_four_plus_three_additions=True,
        complete_bitwise_function_inverses=bitwise["whole_original_function_inverses"],
        complete_original_bitwise_dispatcher_inverse=command_row,
        complete_original_bitwise_fixed_helpers=bitwise["original_fixed_helper_identities"],
        complete_original_bitwise_current_dependencies=preserved_bitwise,
        complete_original_I64_bitwise_math_layout_response_and_fallback=old_i64,
        explicit_bitwise_recorded_root_disposition=bitwise_changed_policy,
        complete_original2465_recorded_root_disposition=disposition,
        retained_complete_native_roots=retained,
        complete_Owner_support=owner_proof, complete_Owner_import_body_identities=imported,
        complete_native_call_audit=audit, complete_static_preflight=static,
        complete_current_call_closures=current_closures, complete_actual_outer_dispatch_closure=outer,
        complete_both_parent_dependency_comparison=dependencies,
        complete_original_clone_planner_and_Owner10_19_preserved=True,
        complete_original_user_view_constructor_scatter_and_IEEE_regions_preserved=True,
        complete_original_I64_comparison_math_and_layout=previous["complete_original_I64_comparison_math_and_layout"],
        complete_original_comparison_fixed_helpers_and_raw_layout=previous["complete_original_comparison_fixed_helpers_and_raw_layout"],
        original_I64_comparison_math_and_Bool_layout_bodies_unchanged=True,
        complete_original_direct_layout_function_inverses=previous["complete_direct_layout_function_inverses"],
        complete_original_direct_layout_parent_clones=previous["complete_direct_layout_parent_clones"],
        complete_original_comparison_function_inverses=previous["complete_comparison_function_inverses"],
        complete_original_backward_regions=previous["complete_original_backward_regions"],
        complete_frozen_HIA_source_framing=previous["complete_frozen_HIA_source_framing"],
        complete_original_F32_Int32_I64_and_explicit_acquire_domains_preserved=True,
        new_noncontiguous_direct_leaf_source_present=True, new_noncontiguous_public_user_view_source_present=False,
        original_optimizer_noncontiguous_parameter_domain_not_extended=True,
        no_gradient_Version_reset_or_synthetic_Tensor_identity=True,
        current_first_gradient_Version_depends_on_actual_leaf_layout=True,
        original_resource_limits_bytes=[20 << 20, 128 << 20],
        original_comparison_resource_limit_bytes=24 << 20, original_bitwise_resource_limit_bytes=56 << 20,
        complete_historical2465_requirements=previous["required_same_image_tests"],
        complete_historical_common_requirements=previous["complete_historical_common_requirements"],
        complete_historical_comparison_requirements=previous["complete_historical_comparison_requirements"],
        explicit_current_domain_migration=previous["explicit_current_domain_migration"],
        native_contract=previous["native_contract"], native_comparison_contract=previous["native_comparison_contract"],
        actual_private_Torch_probe=previous["actual_private_Torch_probe"],
        native_bitwise_contract=dict(opcode=158, version=1, actions=ledger["actions"],
            input_dtype_id=7, output_dtype_id=7, input_dtype_width=4, output_dtype_width=4,
            geometry_width=8, same_dtype_no_gradient_only=True, new_opcodes=[],
            maximum_rank=64, maximum_nonempty_output_elements=262144,
            current_corrected_Int32_binary_and_empty_layout_reused=True),
        complete_original_bitwise_same_image_requirement=bitwise_requirement,
        required_same_image_tests=required, no_session_family_selector=True,
        selector_census=dict(functions=FUNCTIONS, family_callees=family, selector_offset_functions=selectors),
        inputs=inputs, source_only=True, native_built=False, native_executed=False,
        actual_Torch_executed=False, old_image_evidence_transferred=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)


def main():
    need(__debug__, "all complete source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-sources", action="store_true")
    for name in (*ARGUMENTS, "output"):
        parser.add_argument("--"+name.replace("_", "-"), type=Path)
    args = parser.parse_args()
    if args.check_sources:
        need(all(getattr(args, name) is None for name in (*ARGUMENTS, "output")),
             "static preflight has no native artifact input")
        proof = check_sources()
        print(json.dumps({key:proof[key] for key in
            ("status", "functions", "parent_functions", "bitwise_functions", "common_functions")}, sort_keys=True))
        return
    need(all(getattr(args, name) is not None for name in (*ARGUMENTS, "output")),
         "complete union2465 and bitwise2443 sources, both admissions and fresh output required")
    source, proof = compose(*(getattr(args, name) for name in ARGUMENTS))
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(
        json.dumps(proof, sort_keys=True, indent=2, allow_nan=False)+"\n")
    need(read(args.output / "aggregate.hepta") == source, "whole final source read back")
    print(json.dumps({key:proof[key] for key in ("status", "functions", "source")}, sort_keys=True))


if __name__ == "__main__":
    main()
