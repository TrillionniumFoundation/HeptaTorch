#!/usr/bin/env python3
"""Preserve the complete frozen2439 image and give direct typed leaves their real first-gradient path."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
CURRENT = HERE.parent
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
PARENT_FUNCTIONS = 2439
FUNCTIONS = 2440
CHANGED = ("tt60011_local", "tt60011_tensor", "tt60011_vjp", "tt60011_backward")
ADDED = ("tt60011_direct_leaf",)
FRAGMENTS = {
    "changes.hepta": dict(bytes=34762, sha256="9c21f609e57f2f2384db0c3ea285927ac342dab2bb2939199fa72d4f9b0548a4"),
    "source-edits.json": dict(bytes=10865, sha256="1210d86b42dbee195a64441e14db3b4059f29ef7a4e69070197e64be0e0e1a8b"),
}
MODULES = {
    "nested_options_int32_public_ad_typed_triangle_base_v1/compose.py":
        "964a11280479cc2fdeb0b21d6ac43343102276a7949e0e5623c2c903663a74a5",
    "typed_triangle60011_v2/compose.py":
        "d384142785b717fee07654aa81c9bb9d4813968134cd9e9ea0dc250fec424c6f",
    "typed_triangle60011_v2/kernels.hepta":
        "6fb91b8175bceb14fd15651678d20f1d63d74409c4e95d7d625823d4bd356f7e",
    "typed_triangle60011_v2/source-edits.json":
        "2a5f2781c68083a5a1299a4505ad4d6cb1bb75dc78d201fec6676a47af26bb2a",
    "dual_autograd_v1/compose.py":
        "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3",
    "typed_owned_sgd_v1/compose.py":
        "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4",
    "rankn_roll_actual_v1/compose.py":
        "2d6264f5215be3e798de296d513810ed1d6bfdda10231f8b4e3b310b4dac2d43",
    "integrated_is_set_to1317_v1/rng03.hepta":
        "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
}
PRESERVED = (
    "storage_capacity", "alloc", "clone_state", "so_state_migrate", "so_extent_release",
    "record", "to_view_root_retain", "to_view_base_release", "graph_release_edge",
    "graph_collect", "graph_collect_since", "tensor_row_release", "dtype_original_graph_node_release",
    "u1542_rankn_adview_base_valid", "tosgd_unbound_layout", "tb220_bound_base_layout",
    "tb220_bound_base_valid", "tb220_grad_valid", "tb220_shape_matches",
    "gradient_binding", "gradient_unbind", "gradient_reference_retain", "gradient_reference_release",
    "tb220_get_grad", "tb220_clear_grad", "tb220_drop_gradient",
    "tb220_backward", "tb221_backward", "tb221_leaf_valid", "tb221_contiguous",
    "tb221_source_leaf", "tb221_chain_leaf", "tb221_metadata", "tb221_graph_node_release_ordered",
    "cross217220_leaf_contract", "cross217220_source_leaf", "cross217220_chain_leaf",
    "tad218_chain_leaf", "tad218_chain_current", "u1555_rankn_typed_view_vjp_fill",
    "tb_ieee_accumulation_pass", "tb_ieee_seed_readable", "te_output", "bump_version",
    "rankn_triangle60010_tensor", "rankn_triangle60010_fill", "rankn_triangle60010_mask",
    "tt60011_identity", "tt60011_leaf", "tt60011_legacy_leaf", "tt60011_admit",
    "tt60011_command217", "tt60011_command221", "tt60011_forward_command",
    "tt60011_lookup", "tt60011_drop_tensor", "tt60011_publish", "tt60011_retained_publish",
    "tb221_command", "typed_autograd217_command", "tad218_command", "tb220_command",
    "cross217220_command", "triangle60011_command", "f32_public_ad_v2_command", "command",
)


def need(ok, reason):
    if not ok:
        raise ValueError("typed triangle direct-first source: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "complete ordinary single-link source input")
    raw = path.read_bytes()
    after = path.lstat()
    keys = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and
         all(getattr(before, key) == getattr(after, key) for key in keys),
         "all source bytes and file identity remain stable throughout read")
    return raw


def once(raw, before, after):
    need(before and after and before != after and raw.count(before) == 1,
         "one explicit complete function source edit")
    return raw.replace(before, after, 1)


def capturing():
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "complete pinned input: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact,
             "every repeated complete input has the same identity")
        return raw
    return inputs, capture


def load(path, label, capture):
    path = Path(path).resolve(strict=True)
    raw = capture(path)
    spec = importlib.util.spec_from_file_location(label, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(read(path) == raw, "entire imported producer remains unchanged")
    return value


def prepare():
    inputs, capture = capturing()
    for relative, pin in MODULES.items():
        capture(CURRENT / relative, dict(sha256=pin))
    parser = load(CURRENT / "dual_autograd_v1/compose.py", "typed_direct_full_source_parser", capture)
    ssa = load(CURRENT / "typed_owned_sgd_v1/compose.py", "typed_direct_complete_ssa", capture)
    call_audit = load(CURRENT / "rankn_roll_actual_v1/compose.py", "typed_direct_complete_calls", capture)
    need({path.name for path in HERE.glob("*.hepta")} == {"changes.hepta"},
         "entire new HIA authoring file census")
    raw = capture(HERE / "changes.hepta", FRAGMENTS["changes.hepta"])
    ledger = json.loads(capture(HERE / "source-edits.json", FRAGMENTS["source-edits.json"]))
    functions = parser.functions(raw)
    need(raw == b"".join(functions.values()) and tuple(functions) == CHANGED + ADDED,
         "all four complete replacements and one complete addition, with no omitted source bytes")
    need(ledger["schema"] == "heptatorch.typed-triangle60011-direct-first.source-edits.v1"
         and ledger["parent_functions"] == PARENT_FUNCTIONS and ledger["functions"] == FUNCTIONS
         and ledger["changed_functions"] == list(CHANGED) and ledger["added_functions"] == list(ADDED)
         and ledger["native_source"] == identity(raw)
         and ledger["required_whole_parent_identity_argument"] is True,
         "entire explicit direct-first edit ledger and fixed complete populations")
    parent_constructor = ledger["required_complete_parent_constructor"]
    need(parent_constructor == dict(
             path="tools/current_runtime/nested_options_int32_public_ad_typed_triangle_base_v1/compose.py",
             bytes=28149,
             sha256="964a11280479cc2fdeb0b21d6ac43343102276a7949e0e5623c2c903663a74a5")
         and identity(capture(CURRENT / "nested_options_int32_public_ad_typed_triangle_base_v1/compose.py")) ==
             {key: parent_constructor[key] for key in ("bytes", "sha256")},
         "entire frozen receiving predecessor constructor source is pinned, not only its function count")
    original_authored = parser.functions(capture(CURRENT / "typed_triangle60011_v2/kernels.hepta"))
    original_ledger = json.loads(capture(CURRENT / "typed_triangle60011_v2/source-edits.json"))
    old_backward = [row for row in original_ledger["complete_parent_clones"]
                    if row["destination"] == "tt60011_backward"]
    need(len(old_backward) == 1, "one whole frozen original backward derivation")
    original = {}
    proofs = {}
    need([row["function"] for row in ledger["complete_function_inverses"]] == list(CHANGED),
         "every changed complete body has exactly one ordered inverse entry")
    for row in ledger["complete_function_inverses"]:
        name = row["function"]
        inverse = functions[name]
        need(identity(inverse) == row["after"] and row["whole_function_inverse"] is True,
             "entire actual replacement body identity")
        for edit in reversed(row["edits"]):
            need(set(edit) == {"before", "after", "count"} and type(edit["count"]) is int
                 and edit["count"] == 1, "one full inverse for each explicit source edit")
            inverse = once(inverse, edit["after"].encode(), edit["before"].encode())
        need(identity(inverse) == row["before"], "every original complete function byte recovered")
        if name == "tt60011_backward":
            need(identity(inverse) == old_backward[0]["exact_derived"],
                 "complete original backward is the fixed full2435 donor derivation")
        else:
            need(inverse == original_authored[name], "complete original authored body recovered")
        derived = inverse
        for edit in row["edits"]:
            derived = once(derived, edit["before"].encode(), edit["after"].encode())
        need(derived == functions[name], "complete forward derivation equals all actual replacement bytes")
        need(parser.abi(derived) == parser.abi(inverse), "complete original function ABI unchanged")
        original[name] = inverse
        proofs[name] = dict(before=identity(inverse), after=identity(derived),
                            explicit_edits=len(row["edits"]), complete_function_inverse=True)
    need(identity(functions[ADDED[0]]) == ledger["added_body"],
         "entire one additional direct-origin validator body")
    for name, body in functions.items():
        ssa.check_ssa(name, body)
        need(len(parser.abi(body)["parameters"]) <= 16, "complete native callable arity")
    backward = functions["tt60011_backward"]
    old = original["tt60011_backward"]
    regions = (
        old[old.index(b"block first("):old.index(b"block ok68(")],
        old[old.index(b"block ok68("):old.index(b"block accumulate(")],
        old[old.index(b"block accumulate("):old.index(b"block error7(")],
    )
    need(len(ledger["preserved_complete_original_backward_regions"]) == 3,
         "entire old view-first, common-binding and IEEE-accumulation regions")
    for region, expected in zip(regions, ledger["preserved_complete_original_backward_regions"]):
        need(backward.count(region) == 1 and identity(region) ==
             {key: expected[key] for key in ("bytes", "sha256")},
             "every complete inherited arithmetic, layout, binding and Version region is unchanged")
    original_scatter = original["tt60011_vjp"][original["tt60011_vjp"].index(b"block scatter("):]
    need(functions["tt60011_vjp"].count(original_scatter) == 1
         and identity(original_scatter) == ledger["complete_original_vjp_scatter_tail"],
         "all original user-view scatter, temporary release and error-tail bytes unchanged")
    capture(HERE / "patch.py")
    return inputs, capture, parser, ssa, call_audit, functions, original, ledger, proofs


def check_sources():
    inputs, capture, parser, ssa, calls, functions, original, ledger, proofs = prepare()
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every complete source preflight input remains unchanged")
    return dict(status="PASS_COMPLETE_TYPED_DIRECT_FIRST_SOURCE_INVERSES",
                functions=FUNCTIONS, parent_functions=PARENT_FUNCTIONS,
                changed_functions=list(CHANGED), added_functions=list(ADDED),
                complete_function_inverses=proofs, complete_original_backward_regions_preserved=True,
                complete_inputs=inputs, source_only=True, native_executed=False,
                actual_Torch_executed=False, runtime_qualified=False)


def apply(parent, whole_parent_identity):
    """The receiving composer must first execute the full pinned2439 constructor and pass its complete identity."""
    need(type(parent) is bytes and type(whole_parent_identity) is dict
         and set(whole_parent_identity) == {"bytes", "sha256"}
         and type(whole_parent_identity["bytes"]) is int
         and whole_parent_identity["bytes"] > 0
         and type(whole_parent_identity["sha256"]) is str
         and re.fullmatch(r"[0-9a-f]{64}", whole_parent_identity["sha256"]) is not None
         and identity(parent) == whole_parent_identity,
         "the complete independently constructed2439 parent identity is mandatory")
    inputs, capture, parser, ssa, calls, replacements, originals, ledger, inverses = prepare()
    before = parser.functions(parent)
    need(len(before) == PARENT_FUNCTIONS and HEADER + b"".join(before.values()) == parent
         and set(CHANGED).issubset(before) and not set(ADDED).intersection(before)
         and all(before[name] == originals[name] for name in CHANGED),
         "all ordered complete2439 source bytes and exact four full predecessor bodies")
    after = {name: replacements.get(name, body) for name, body in before.items()}
    after.update({name: replacements[name] for name in ADDED})
    candidate = HEADER + b"".join(after.values())
    need(parser.functions(candidate) == after and len(after) == FUNCTIONS
         and list(after) == list(before) + list(ADDED)
         and {name for name in before if before[name] != after[name]} == set(CHANGED)
         and all(before[name] == after[name] for name in before if name not in CHANGED),
         "exact four changed bodies, one new body and every2435 other predecessor body unchanged")
    restored = dict(after)
    for row in ledger["complete_function_inverses"]:
        name = row["function"]
        body = after[name]
        for edit in reversed(row["edits"]):
            body = once(body, edit["after"].encode(), edit["before"].encode())
        need(body == before[name], "each actual candidate body restores the whole actual predecessor body")
        restored[name] = body
    for name in ADDED:
        del restored[name]
    inverse = HEADER + b"".join(restored.values())
    need(inverse == parent and identity(inverse) == whole_parent_identity,
         "all original2439 aggregate bytes recovered in their original order")
    retained = {}
    for name in PRESERVED:
        need(name in before and before[name] == after[name],
             "entire unchanged original public domain, release, gradient, layout, arithmetic or Owner body: " + name)
        retained[name] = identity(after[name])
    need(parser.external(before) == parser.external(after),
         "no extra native external, host arithmetic or runtime dependency")
    for name, body in after.items():
        ssa.check_ssa(name, body)
        need(len(parser.abi(body)["parameters"]) <= 16, "full candidate native callable arity limit")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta")
    audit = calls.audit(after, calls.functions(rng))
    dependencies = {name: dict(before=identity(before[name]), after=identity(after[name]),
                    same_body=before[name] == after[name],
                    same_ABI=parser.abi(before[name]) == parser.abi(after[name]))
                    for name in sorted({callee for function in CHANGED + ADDED
                                        for callee in parser.direct(after[function]) if callee in before})}
    need(not any(set(parser.direct(body)) & {"ua_family", "tosgd_family"} for body in after.values())
         and not any(re.search(rb'const\(\) \{"value":4088\}', body) for body in after.values()),
         "complete per-node source remains free of a session family selector")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every complete native patch input unchanged")
    proof = dict(schema="heptatorch.typed-triangle60011-direct-first.source.v1",
        status="PASS_COMPLETE_TYPED_DIRECT_FIRST_PARENT_AND_FUNCTION_INVERSES",
        functions=FUNCTIONS, parent_functions=PARENT_FUNCTIONS,
        source=identity(candidate), source_sha256=identity(candidate)["sha256"],
        parent=whole_parent_identity, complete_parent_identity_bound=True,
        required_complete_parent_constructor=ledger["required_complete_parent_constructor"],
        complete_parent_generation_is_receiving_constructor_responsibility=True,
        complete_parent_inverse=True, complete_parent_inverse_identity=identity(inverse),
        changed_parent_functions=list(CHANGED), added_functions=list(ADDED),
        unchanged_parent_functions=PARENT_FUNCTIONS - len(CHANGED),
        complete_function_inverses=inverses,
        complete_original_backward_regions=ledger["preserved_complete_original_backward_regions"],
        complete_original_vjp_scatter_tail=ledger["complete_original_vjp_scatter_tail"],
        retained_complete_native_policies=retained, complete_direct_dependencies=dependencies,
        complete_native_call_audit=audit, complete_inputs=inputs,
        native_contract=ledger["contract"],
        actual_reference_observation=ledger["actual_reference"],
        required_same_image_tests=dict(
            complete_fresh_typed_math_and_gradient_matrix=True,
            complete_direct_and_user_view_first_binding_versions=True,
            accepted_positive_singleton_noncanonical_C_strides=True,
            atomic_unsupported_noncontiguous_direct_leaf_refusal=True,
            same_leaf_direct_first_then_view_first_and_clear_swapped_order=True,
            complete_original_existing_gradient_IEEE_accumulation=True,
            retained_old_gradient_clear_rebind_and_all_release_orders=True,
            full_physical_Owner_replay_and_corruption_controls=True,
            complete_original_resource_limits_unchanged=True,
            complete_original_F32_and_typed_version_domains_unchanged=True),
        direct_noncontiguous_leaf_implementation_still_missing=True,
        source_only=True, native_built=False, native_executed=False, actual_Torch_executed=False,
        old_numerical_or_resource_qualification_transferred=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
    return candidate, proof


def main():
    need(__debug__, "complete native source assertions are enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-sources", action="store_true", required=True)
    parser.parse_args()
    proof = check_sources()
    print(json.dumps({key: proof[key] for key in
                      ("status", "functions", "parent_functions", "changed_functions", "added_functions",
                       "source_only", "native_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
