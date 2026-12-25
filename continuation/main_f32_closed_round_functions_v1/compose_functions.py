"""Compose the fixed four closed-CFG and three round aliases on one read parent.

The caller binds the complete immutable original modules, indices, proof files
and physical parent. This module writes no files and invokes no historical
whole-parent restore, prepare, compiler, linker, native, or numerical workload.
BatchNorm is a distinct physical substage with its unchanged strict scope API.
"""
import sys
if sys.flags.optimize:
    raise RuntimeError("Python assertions must remain enabled")

CLOSED_TARGETS = (
    "mish_inplace_execute32_r46_v1",
    "native_f32_nan_to_num",
    "native_f32_nan_to_num_word",
    "native_f32_prelu",
)
ALIASES = {
    "opt_in_rounding_f32_backward": "opt_in_round_f32_backward",
    "opt_in_sign_f32_backward": "opt_in_round_f32_backward",
    "rankn_rounding_f32_word": "opt_in_round_f32_word",
}
TARGETS = (*CLOSED_TARGETS, *ALIASES)
OWNERS = {
    "mish_inplace_execute32_r46_v1": "hardsigmoid_inplace_r46_v1",
    "native_f32_nan_to_num": "scan3920v1_16",
    "native_f32_nan_to_num_word": "scan3920v1_16",
    "native_f32_prelu": "scan3920v1_16",
    "opt_in_rounding_f32_backward": "scan3920v1_15",
    "opt_in_sign_f32_backward": "scan3920v1_15",
    "rankn_rounding_f32_word": "scan3920v1_11",
    "opt_in_round_f32_backward": "scan3920v1_15",
    "opt_in_round_f32_word": "silu_inplace_f32_forward_v1",
}
IMPORT_UNIT = "scan3920v1_11"
CANONICAL_WORD = "opt_in_round_f32_word"
IMPORT_DECLARATION = (
    'fn opt_in_round_f32_word(word:u64,operation:u64) -> (u64) '
    'effects(read,write,trap) external()\n'
)
DEPENDENCY_WITNESS = "rankn_checked_linear_offset"


def callers(M, definitions):
    result = {}
    for caller, body in definitions.items():
        for target in M.CALL.findall(body):
            result.setdefault(target.decode(), set()).add(caller)
    return result


def compose_functions(M, old, owners, closed_namespace, closed_index,
                      closed_rebuild, closed_transform, original_all11_bytes,
                      round_namespace, round_index, round_rebuild,
                      round_transform):
    """Derive exactly seven whole replacements and their original full proofs.

    old and owners must come from the actual parent physical source reader.
    original_all11_bytes is the complete original 1,175,802-byte proof, read
    from its two pinned carriers and checked against its original whole Git
    identity by the caller. No indexed or partial proof is accepted here.
    """
    C, G, R, T = (closed_rebuild, closed_transform, round_rebuild,
                  round_transform)
    V = closed_index["variants"]["closed-f32-cfg"]
    assert M.LIMITS == closed_index["limits"] == round_index["limits"]
    assert len(M.LIMITS) == 14
    assert set(V["changed"]) == set(CLOSED_TARGETS)
    assert not V["added"] and not V["removed_imports"]
    assert T.ALIASES == ALIASES
    assert len(set(TARGETS)) == 7
    assert all(name in old["definitions"] for name in OWNERS)
    assert all(owners[name] == owner for name, owner in OWNERS.items())
    assert owners[DEPENDENCY_WITNESS] == OWNERS[CANONICAL_WORD]
    assert type(original_all11_bytes) is bytes
    assert C.pin(original_all11_bytes) == {
        k: V["all11_effect_proofs"][k] for k in ("bytes", "sha256")
    }

    # This is the original complete caller/owner/F32 scope, on the actual
    # current prestate. All eleven functions and all three guard bodies are
    # admitted by the original verifier before any replacement is composed.
    scope = C.verify_scope(closed_namespace, V, old, owners, M, G)
    assert len(scope["functions"]) == 11
    assert set(CLOSED_TARGETS) <= set(scope["functions"])
    required_round = set(ALIASES) | set(ALIASES.values())
    assert not (set(scope["functions"]) & required_round)
    assert not (set(scope["validation_functions"]) & set(ALIASES))

    closed_changes, closed_effect, all11 = {}, {}, {}
    for name in scope["functions"]:
        before = old["definitions"][name]
        after_text, proof = G.full_local_cfg_projection(before.decode())
        after = after_text.encode()
        all11[name] = proof
        assert M.CALL.findall(after) == M.CALL.findall(before)
        if after == before:
            assert name not in V["changed"]
            continue
        assert name in V["changed"]
        row = V["changed"][name]
        assert before == C.get(closed_namespace, row["before"])
        assert after == C.get(closed_namespace, row["after"])
        assert owners[name] == row["owner"]
        closed_changes[name], closed_effect[name] = after, proof
    assert set(closed_changes) == set(CLOSED_TARGETS)
    assert C.enc(all11) == original_all11_bytes
    assert C.enc(closed_effect) == C.get(closed_namespace, V["effect_proof"])

    round_definitions = {name: old["definitions"][name]
                         for name in required_round}
    round_changes, added, round_proof = T.alias_transform(round_definitions)
    assert not added and set(round_changes) == set(ALIASES)
    assert R.enc(round_proof) == R.read(round_namespace / "PROOF.json")
    for name, after in round_changes.items():
        assert old["definitions"][name] == R.read(
            round_namespace / "functions" / "before" / (name + ".hepta"))
        assert after == R.read(
            round_namespace / "functions" / "after" / (name + ".hepta"))
    for name in set(ALIASES.values()):
        assert round_definitions[name] == R.read(
            round_namespace / "functions" / "canonical" / (name + ".hepta"))

    replacements = dict(closed_changes)
    assert not (set(replacements) & set(round_changes))
    replacements.update(round_changes)
    assert set(replacements) == set(TARGETS)
    for name, after in replacements.items():
        before = old["definitions"][name]
        assert after.split(b"\n", 1)[0] == before.split(b"\n", 1)[0]
        assert after.startswith(("fn " + name + "(").encode())
        assert after.endswith(b"end\n")

    # Both local orders produce the same complete mapping. The round
    # rewrites cannot change any incoming edge inspected by the closed scope:
    # their complete old and new callees are outside its eleven functions.
    protected = set(scope["functions"])
    for name in ALIASES:
        for body in (old["definitions"][name], round_changes[name]):
            assert not ({x.decode() for x in M.CALL.findall(body)} & protected)
    left = dict(old["definitions"])
    left.update(closed_changes)
    left.update(round_changes)
    right = dict(old["definitions"])
    right.update(round_changes)
    right.update(closed_changes)
    assert left == right
    assert all(left[name] == old["definitions"][name] for name in required_round
               if name not in ALIASES)
    before_callers, after_callers = callers(M, old["definitions"]), callers(M, left)
    for name in protected:
        assert after_callers.get(name, set()) == before_callers.get(name, set())
    edges = {
        name: {"before": sorted(before_callers.get(name, set())),
               "after": sorted(after_callers.get(name, set()))}
        for name in sorted(set(before_callers) | set(after_callers))
        if before_callers.get(name, set()) != after_callers.get(name, set())
    }
    return replacements, {
        "schema": "heptatorch.closed-round.seven-function-composition.v1",
        "status": "PASS_LOCAL_FUNCTION_DERIVATION_FULL_PHYSICAL_ADMISSION_PENDING",
        "original_closed_scope": scope,
        "original_closed_all11_effect": all11,
        "original_closed_four_effect": closed_effect,
        "original_three_round_alias_effect": round_proof,
        "same_actual_parent_prestate": True,
        "original14_limits": M.LIMITS,
        "both_complete_function_map_orders_equal": True,
        "complete_current_caller_edge_changes": edges,
        "exact_replacement_names": list(TARGETS),
        "complete_function_ABIs_and_owners_preserved": True,
        "canonical_functions_unchanged": sorted(set(ALIASES.values())),
        "import_plan": {
            "unit": IMPORT_UNIT,
            "declaration": IMPORT_DECLARATION,
            "canonical_owner": OWNERS[CANONICAL_WORD],
            "existing_dependency_witness": DEPENDENCY_WITNESS,
        },
        "BatchNorm_scope_invoked_on_combined_map": False,
        "physical_before_after_source_gates_pending": True,
        "compiler_linker_native_Torch_executed": False,
        "historical_native_qualification_transferred": False,
        "historical_image_savings_added": False,
    }


def verify_physical_after(M, old, new, old_units, new_units, old_owners,
                          new_owners, old_summary, new_summary, replacements,
                          *, original_limits):
    """Check complete physical-reader outputs after the seven replacements.

    The surrounding producer must already have run both M.check_sources calls
    at the actual immutable before and after roots and must retain all their
    source bytes. This subcheck performs no file materialization.
    """
    assert M.LIMITS == original_limits and len(original_limits) == 14
    assert set(replacements) == set(TARGETS)
    assert old["functions"] == new["functions"] == 4396
    assert set(old["definitions"]) == set(new["definitions"])
    assert old["signatures"] == new["signatures"]
    assert old_owners == new_owners
    for name, owner in OWNERS.items():
        assert old_owners[name] == owner
    for name, before in old["definitions"].items():
        assert new["definitions"][name] == replacements.get(name, before)
    assert len(old_units) == len(new_units) == 64
    assert [u["name"] for u, raw, p in old_units] == [
        u["name"] for u, raw, p in new_units]
    before_units = {u["name"]: (u, raw, p) for u, raw, p in old_units}
    assert len(before_units) == 64
    for units, parsed_runtime, supplied_owners in (
            (old_units, old, old_owners), (new_units, new, new_owners)):
        core, actual_owners = {}, {}
        for entry, raw, parsed in units:
            if entry["name"] in M.SUPPORT:
                continue
            for name, body in parsed["definitions"].items():
                assert name not in core
                core[name], actual_owners[name] = body, entry["name"]
        assert core == parsed_runtime["definitions"]
        assert actual_owners == supplied_owners
    changed_units = {old_owners[name] for name in TARGETS}
    assert changed_units == {"hardsigmoid_inplace_r46_v1", "scan3920v1_16",
                             "scan3920v1_15", "scan3920v1_11"}
    source_calls = 0
    for entry, raw, parsed in new_units:
        name = entry["name"]
        old_entry, old_raw, prior = before_units[name]
        assert parsed["exports"] == prior["exports"]
        assert all(parsed["signatures"][n] == sig
                   for n, sig in prior["signatures"].items())
        extra = {CANONICAL_WORD} if name == IMPORT_UNIT else set()
        assert not (extra & set(prior["signatures"]))
        assert set(parsed["signatures"]) == set(prior["signatures"]) | extra
        assert set(parsed["imports"]) == set(prior["imports"]) | extra
        if extra:
            assert DEPENDENCY_WITNESS in prior["imports"]
            assert old_owners[DEPENDENCY_WITNESS] == OWNERS[CANONICAL_WORD]
            assert parsed["imports"][CANONICAL_WORD] == new["signatures"][CANONICAL_WORD]
            assert raw.count(IMPORT_DECLARATION.encode()) == 1
        if name not in changed_units:
            assert raw == old_raw
        for target, body in parsed["definitions"].items():
            assert body == replacements.get(target, prior["definitions"][target])
        assert set(parsed["definitions"]) == set(prior["definitions"])
        source_calls += sum(
            target.decode() in parsed["imports"]
            for body in parsed["definitions"].values()
            for target in M.CALL.findall(body))
    assert new_summary["module_dependencies"] == old_summary["module_dependencies"]
    assert old_summary["functions"] == new_summary["functions"] == 4396
    assert old_summary["units_planned"] == new_summary["units_planned"] == 64
    return {
        "schema": "heptatorch.closed-round.complete-physical-subcheck.v1",
        "status": "PASS_COMPLETE_SUPPLIED_SOURCE_GATES_SEVEN_FUNCTIONS",
        "functions": 4396,
        "units": 64,
        "changed_units": sorted(changed_units),
        "unchanged_units": 60,
        "actual_external_call_sites": source_calls,
        "all_other_complete_function_bodies_unchanged": True,
        "complete_ABIs_owners_exports_preserved": True,
        "only_one_exact_import_added": True,
        "complete_module_dependency_graph_unchanged": True,
        "whole_source82_inverse_and_client14_gate_required_by_producer": True,
        "compiler_linker_native_Torch_executed": False,
    }
