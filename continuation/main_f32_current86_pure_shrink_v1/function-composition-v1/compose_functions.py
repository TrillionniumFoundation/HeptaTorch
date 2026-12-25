"""Compose the fixed pure and Shrink function transforms on a fully read parent.

The caller must bind the complete original capsule files/modules and pass the
complete current parsed parent and ownership map. This module writes no files,
does not call either historical 4374 rebuild, and performs no native execution.
"""
import sys
if sys.flags.optimize:
    raise RuntimeError("Python assertions must remain enabled")

HELPER = "capacity_f32_elu_celu_gelu_forward_r46_v1"
SHRINK = "native_f32_shrink"
PURE_OTHER = ("native_gelu_onednn_forward",
              "native_gelu_onednn_minimax_coefficient", "native_rrelu_rng_refresh")
TARGETS = (HELPER, SHRINK, *PURE_OTHER)
BLOCK = "cap_gelu_convert"


def whole_block(module, text, name):
    header, rows = module.split_function(text)
    selected = [row for row in rows if row[0] == name]
    assert len(selected) == 1
    return "\n".join(selected[0][2]) + "\n"


def compose_functions(builder, old, owners, shrink_namespace, shrink_index,
                      shrink_rebuild, shrink_transform, symbolic,
                      pure_namespace, pure_index, pure_rebuild, pure_transform):
    """Return five complete byte bodies and complete SOURCE proof records."""
    S, X, G = shrink_rebuild, shrink_transform, symbolic
    P, T = pure_rebuild, pure_transform
    SV, PV = shrink_index["variants"]["unit16-shrink"], pure_index["variants"]["pure"]
    assert set(SV["changed"]) == {HELPER, SHRINK}
    assert set(PV["changed"]) == {HELPER, *PURE_OTHER}
    assert not SV["added"] and not PV["added"]
    assert not SV["removed_imports"] and not PV["removed_imports"]
    assert X.HELPER == HELPER and X.SHRINK == SHRINK
    assert tuple(X.OLD_KINDS) == (66, 79, 80)
    assert builder.LIMITS == shrink_index["limits"] == pure_index["limits"]
    assert len(builder.LIMITS) == 14
    assert all(name in old["definitions"] and name in owners for name in TARGETS)

    # Both historical scope gates inspect the same whole current pre-state.
    shrink_scope = S.verify_scope(shrink_namespace, SV, old, owners, builder, G, X)
    pure_scope = P.verify_scope(pure_namespace, PV, old, owners, builder)
    originals = {name: old["definitions"][name] for name in TARGETS}
    for name, row in SV["changed"].items():
        assert originals[name] == S.get(shrink_namespace, row["before"])
        assert owners[name] == row["owner"]
    for name, row in PV["changed"].items():
        assert originals[name] == P.get(pure_namespace, row["before"])
        assert owners[name] == row["owner"]
    assert owners[HELPER] == owners[SHRINK] == owners[PURE_OTHER[0]] == owners[PURE_OTHER[1]] == "scan3920v1_16"
    assert owners[PURE_OTHER[2]] == "scan3920v1_20"

    helper_before, shrink_before = originals[HELPER].decode(), originals[SHRINK].decode()
    shrink_helper, shrink_entry, shrink_proof = X.transform(helper_before, shrink_before, G)
    assert shrink_helper.encode() == S.get(shrink_namespace, SV["changed"][HELPER]["after"])
    assert shrink_entry.encode() == S.get(shrink_namespace, SV["changed"][SHRINK]["after"])
    assert S.enc(shrink_proof) == S.get(shrink_namespace, SV["effect_proof"])

    pure_after, pure_delta, pure_proof = {}, {}, {}
    for name, row in PV["changed"].items():
        after, delta, proof = T.transform_function(originals[name].decode())
        assert after.encode() == P.get(pure_namespace, row["after"])
        pure_after[name], pure_delta[name], pure_proof[name] = after, delta, proof
    assert P.enc(pure_proof) == P.get(pure_namespace, PV["effect_proof"])

    # Project only the original pure GELU block through Shrink's extension.
    before_block = whole_block(T, helper_before, BLOCK)
    after_block = whole_block(T, pure_after[HELPER], BLOCK)
    assert helper_before.count(before_block) == 1
    assert helper_before.replace(before_block, after_block, 1) == pure_after[HELPER]
    assert shrink_helper.count(before_block) == 1
    assert before_block.count("  gelu_convert_alpha:u64 = bit.or(gelu_convert_raw,gelu_convert_zero)\n") == 1
    assert after_block == before_block.replace(
        "  gelu_convert_alpha:u64 = bit.or(gelu_convert_raw,gelu_convert_zero)\n", "", 1).replace(
        ",gelu_convert_alpha,gelu_convert_zero)\n", ",gelu_convert_raw,gelu_convert_zero)\n", 1)
    assert len(pure_delta[HELPER]) == 2
    assert all(row["block"] == BLOCK for row in pure_delta[HELPER])
    combined_helper = shrink_helper.replace(before_block, after_block, 1)
    assert combined_helper.count(after_block) == 1
    assert combined_helper.replace(after_block, before_block, 1) == shrink_helper

    composition_effect = T.verify_pair(shrink_helper, combined_helper)
    combined_shrink_proof = X.verify(helper_before, shrink_before,
                                    combined_helper, shrink_entry, G)
    original_projection = dict(combined_shrink_proof)
    original_projection["complete_helper_after"] = shrink_helper
    assert S.enc(original_projection) == S.enc(shrink_proof)
    assert combined_shrink_proof["all_new_helper_blocks_covered"] == shrink_proof["all_new_helper_blocks_covered"]
    assert combined_shrink_proof["new_shrink_private_kinds"] == [67, 68]

    # The other composition order uses the real Shrink transform, not a whole
    # replacement whose preimage was silently changed.
    other_helper, other_entry, other_proof = X.transform(
        pure_after[HELPER], shrink_before, G)
    assert other_helper == combined_helper and other_entry == shrink_entry

    result = {name: pure_after[name].encode() for name in PURE_OTHER}
    result[HELPER], result[SHRINK] = combined_helper.encode(), shrink_entry.encode()
    assert set(result) == set(TARGETS)
    for name, body in result.items():
        assert body.split(b"\n", 1)[0] == originals[name].split(b"\n", 1)[0]
        assert body.startswith(("fn " + name + "(").encode()) and body.endswith(b"end\n")
    after_definitions = dict(old["definitions"])
    after_definitions.update(result)
    before_callers, after_callers = {}, {}
    for mapping, definitions in ((before_callers, old["definitions"]),
                                 (after_callers, after_definitions)):
        for caller, body in definitions.items():
            for target in builder.CALL.findall(body):
                mapping.setdefault(target.decode(), set()).add(caller)
    assert before_callers[HELPER] == set(shrink_scope["complete_helper_callers"])
    assert after_callers[HELPER] == before_callers[HELPER] | {SHRINK}
    assert after_callers[SHRINK] == before_callers[SHRINK]
    for name in PURE_OTHER:
        assert after_callers[name] == before_callers[name]
    changed_caller_edges = {
        name: {"before": sorted(before_callers.get(name, set())),
               "after": sorted(after_callers.get(name, set()))}
        for name in sorted(set(before_callers) | set(after_callers))
        if before_callers.get(name, set()) != after_callers.get(name, set())
    }
    # No other body, owner or global definition is returned for replacement.
    assert set(result) <= set(old["definitions"])
    return result, {
        "schema": "heptatorch.pure-shrink.complete-function-composition.v1",
        "original_shrink_effect": shrink_proof,
        "original_pure_effect": pure_proof,
        "original_pure_deltas": pure_delta,
        "same_current_prestate_shrink_scope": shrink_scope,
        "same_current_prestate_pure_scope": pure_scope,
        "one_complete_gelu_block_before": before_block,
        "one_complete_gelu_block_after": after_block,
        "pure_effect_on_extended_helper": composition_effect,
        "combined_shrink_effect": combined_shrink_proof,
        "pure_then_shrink_effect": other_proof,
        "both_complete_function_composition_orders_equal": True,
        "complete_current_caller_edge_derivation": changed_caller_edges,
        "exact_replacement_names": list(TARGETS),
        "whole_function_ABIs_owners_preserved": True,
        "native_compiler_linker_Torch_executed": False,
        "old_runtime_qualification_inherited": False,
        "historical_image_savings_added": False,
        "current_full_source_build_qualification_granted": False,
    }
