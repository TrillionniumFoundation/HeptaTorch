#!/usr/bin/env python3
"""Add real raw16 triangular VJPs to the exact complete capacity2409 native image."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
CURRENT = HERE.parent
ROOT = HERE.parents[2]
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
PARENT_FUNCTIONS = 2409
FUNCTIONS = 2435
PREFIX = "hiatypedtriangle"
ARGUMENTS = ("parent", "parent_admission")
PARENT_SHA = "fbf366e66cb0f5d40b9dd854b07a1f12e97ef961f99db3c56f8de5a155d14169"
AUTHORED = tuple(["tt60011_is_triangle","tt60011_canonical","tt60011_local","tt60011_legacy_leaf","tt60011_leaf","tt60011_source_valid","tt60011_triangle_valid","tt60011_identity","tt60011_tensor","tt60011_admit","tt60011_vjp"])
CHANGED = tuple(["u1542_rankn_adview_admit","u1542_rankn_adview_or_original_descriptor_valid","tensor_row_release","dtype_original_graph_node_release","command"])
ADDED = tuple(["tt60011_is_triangle","tt60011_canonical","tt60011_local","tt60011_legacy_leaf","tt60011_leaf","tt60011_source_valid","tt60011_triangle_valid","tt60011_identity","tt60011_tensor","tt60011_admit","tt60011_vjp","tt60011_previous_admit","tt60011_previous_descriptor","tt60011_previous_tensor_row_release","tt60011_previous_graph_node_release","tt60011_previous_command","tt60011_lookup","tt60011_drop_tensor","tt60011_backward","tt60011_command217","tt60011_command221","tt60011_emit217","tt60011_emit221","tt60011_retained_publish","tt60011_publish","tt60011_forward_command"])
ALIASES = {
    "u1542_rankn_adview_admit": "tt60011_previous_admit",
    "u1542_rankn_adview_or_original_descriptor_valid": "tt60011_previous_descriptor",
    "tensor_row_release": "tt60011_previous_tensor_row_release",
    "dtype_original_graph_node_release": "tt60011_previous_graph_node_release",
    "command": "tt60011_previous_command"
}
FRAGMENTS = {
    "kernels.hepta": {
        "bytes": 37456,
        "sha256": "6fb91b8175bceb14fd15651678d20f1d63d74409c4e95d7d625823d4bd356f7e"
    },
    "gateways.hepta": {
        "bytes": 4624,
        "sha256": "f998d173d7f1aa8cacedd9a998bd30c32beb42edf5a684225ac68bdd91a94982"
    },
    "source-edits.json": {
        "bytes": 11710,
        "sha256": "2a5f2781c68083a5a1299a4505ad4d6cb1bb75dc78d201fec6676a47af26bb2a"
    }
}
MODULES = {
    "nested_options_int32_public_ad_capacity_v1/compose.py": "1f8da7d25967d7f29ff5389fc2e23c87a42432086db270310010d092b237605e",
    "dual_autograd_v1/compose.py": "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3",
    "typed_owned_sgd_v1/compose.py": "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4",
    "rankn_roll_actual_v1/compose.py": "2d6264f5215be3e798de296d513810ed1d6bfdda10231f8b4e3b310b4dac2d43",
    "integrated_is_set_to1317_v1/rng03.hepta": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
}
PRESERVED = (
    "entry", "state_header", "clone_state", "storage_capacity", "so_state_migrate",
    "so_extent_release", "alloc", "object_size", "private_hold", "record",
    "to_view_root_retain", "to_view_base_release", "to_view_base_node",
    "graph_collect", "graph_collect_since", "graph_release_edge",
    "gradient_binding", "gradient_unbind", "gradient_reference_retain", "gradient_reference_release",
    "typed_autograd217_binding_valid", "typed_autograd217_gradient_valid",
    "tb220_grad_valid", "tb220_get_grad", "tb220_clear_grad", "tb220_drop_gradient",
    "tb220_backward", "tb221_backward", "tb221_graph_node_release_ordered",
    "tb221_leaf_valid", "tb221_chain_leaf", "tb221_source_leaf", "tb221_metadata",
    "cross217220_source_leaf", "cross217220_chain_leaf", "cross217220_view_meta",
    "cross217220_leaf_contract", "tosgd_unbound_layout", "u1542_rankn_adview_base_valid",
    "tad218_chain_leaf", "tad218_chain_current", "tb_ieee_accumulation_pass", "tb_ieee_seed_readable",
    "rankn_triangle60010_mask", "rankn_triangle60010_fill", "rankn_triangle60010_tensor",
    "u1555_rankn_typed_view_vjp_fill", "te_output", "rankn_make_descriptor",
    "typed_autograd217_command", "tad218_command", "tb220_command", "tb221_command",
    "cross217220_command", "triangle60011_command", "triangle60011_tensor",
    "triangle60011_backward", "triangle60011_context_valid", "backward_command",
    "partial_check_node", "partial_apply_node", "gradient_direct", "f32_public_ad_v2_command",
    "rankn_triangle60010_command", "rankn_expand225_command",
)


def need(ok, reason):
    if not ok:
        raise ValueError("typed triangle60011 v2 source: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "ordinary complete single-link source input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and
         all(getattr(before, name) == getattr(after, name) for name in fields),
         "complete source input stable throughout read")
    return raw


def load(path, label):
    path = Path(path).resolve(strict=True)
    raw = read(path)
    spec = importlib.util.spec_from_file_location(label, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(read(path) == raw, "complete imported producer unchanged")
    return module


def capturing():
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "complete fixed source input: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "all repeated complete inputs unchanged")
        return raw
    return inputs, capture


def modules(capture):
    for relative, pin in MODULES.items():
        capture(CURRENT / relative, dict(sha256=pin))
    parent = load(CURRENT / "nested_options_int32_public_ad_capacity_v1/compose.py",
                  "typedtriangle_complete_capacity2409")
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "typedtriangle_full_native_source")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "typedtriangle_full_SSA")
    calls = load(CURRENT / "rankn_roll_actual_v1/compose.py", "typedtriangle_full_call_audit")
    need(parent.FUNCTIONS == parent.PARENT_FUNCTIONS == PARENT_FUNCTIONS
         and parent.ARGUMENTS == ARGUMENTS and parent.PREFIX == "hianestedint32publicadcapacity"
         and parent.HEADER == HEADER,
         "the complete original capacity2409 constructor ABI")
    return parent, primitives, parser, calls


def fragments(capture, primitives, parser):
    need({path.name for path in HERE.glob("*.hepta")} == {"kernels.hepta", "gateways.hepta"},
         "entire native authoring file census")
    raws = {name: capture(HERE / name, fact) for name, fact in FRAGMENTS.items()}
    authored = primitives.functions(raws["kernels.hepta"])
    gateways = primitives.functions(raws["gateways.hepta"])
    ledger = json.loads(raws["source-edits.json"])
    need(tuple(authored) == AUTHORED and tuple(gateways) == CHANGED
         and len(authored) == 11 and len(gateways) == 5
         and not set(authored).intersection(gateways),
         "all eleven complete new native helpers and exactly five gateways")
    need(ledger["schema"] == "heptatorch.typed-triangle60011-v2.source-edits.v1"
         and ledger["parent_functions"] == PARENT_FUNCTIONS and ledger["functions"] == FUNCTIONS
         and ledger["parent_source_sha256"] == PARENT_SHA
         and tuple(ledger["authored_functions"]) == AUTHORED
         and tuple(ledger["changed_functions"]) == CHANGED
         and tuple(ledger["added_functions"]) == ADDED
         and ledger["whole_parent_aliases"] == ALIASES
         and ledger["own_fragments"] == {name: FRAGMENTS[name] for name in ("kernels.hepta", "gateways.hepta")}
         and ledger["runtime_qualified"] is False,
         "entire explicit new scope, old fallback aliases and complete clone ledger")
    clones = ledger["complete_parent_clones"]
    need(len(clones) == 10 and tuple(row["destination"] for row in clones) == ADDED[16:]
         and ADDED == AUTHORED + tuple(ALIASES.values()) + tuple(row["destination"] for row in clones)
         and len(set(ADDED)) == 26 and set(ALIASES) == set(CHANGED),
         "every new function is authored, an original alias or one complete declared clone")
    contract = ledger["native_contract"]
    need(contract["forward_opcode"] == 60011 and contract["forward_version"] == 2
         and contract["backward_opcodes"] == [217, 221] and contract["backward_version"] == 3
         and contract["dtypes"] == [5, 6] and contract["ranks"] == [5, 64]
         and contract["max_nonzero_shape_product"] == 262144 and contract["max_triangle_depth"] == 64
         and contract["retain_graph_true_only"] and contract["old_public_request_versions_unchanged"]
         and contract["old_F32_graph_bodies_unchanged"] and not contract["new_output_view_creation"],
         "new real typed VJP versions preserve every original public version")
    for name, body in {**authored, **gateways}.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "complete authored callable ABI bound")
    required_calls = {
        "tt60011_legacy_leaf": {"tb221_source_leaf", "tb221_metadata", "getw", "tad218_word",
                              "cross217220_source_leaf", "cross217220_leaf_contract",
                              "tad218_chain_leaf", "tad218_chain_current"},
        "tt60011_identity": {"tb221_source_leaf", "tad218_word", "alloc", "getw",
                             "rankn_shape_base", "rankn_stride_base", "rankn_copy_same_buffer_bytes",
                             "rankn_make_descriptor", "to_view_root_retain", "tad218_put",
                             "record", "putw", "tb221_chain_leaf", "terror"},
        "tt60011_vjp": {"tt60011_admit", "tt60011_is_triangle", "tt60011_local",
                       "rankn_triangle60010_tensor", "getw", "tad218_word", "tad218_put",
                       "tt60011_legacy_leaf", "te_output", "u1555_rankn_typed_view_vjp_fill", "terror"},
    }
    for name, targets in required_calls.items():
        need(set(primitives.direct(authored[name])) == targets,
             "every exact native mask/scatter/root/provenance dependency: " + name)
    need(b'{"value":5208766201528987959}' in authored["tt60011_legacy_leaf"]
         and b'{"value":5208766201260552753}' in authored["tt60011_identity"]
         and not any(token in b"".join(authored.values()) for token in
                     (b'"function":"get4"', b'"function":"put4"', b'"function":"gadd"')),
         "real original provenance words and no generic F32 arithmetic in raw16 VJP helpers")
    return authored, gateways, ledger


def adapted(original, row, primitives):
    original_name, destination = row["original"], row["destination"]
    need(identity(original) == row["exact_original"]
         and tuple(primitives.functions(original)) == (original_name,),
         "whole frozen original clone input: " + original_name)
    body = original
    for edit in row["edits"]:
        old, new, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(type(count) is int and count > 0 and old != new and body.count(old) == count
             and new not in body, "exact complete native adaptation: " + destination)
        body = body.replace(old, new)
    body = primitives.rename(body, original_name, destination)
    need(identity(body) == row["exact_derived"]
         and tuple(primitives.functions(body)) == (destination,),
         "complete declared native clone bytes: " + destination)
    inverse = primitives.rename(body, destination, original_name)
    for edit in reversed(row["edits"]):
        old, new, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(inverse.count(new) == count, "complete native inverse count")
        inverse = inverse.replace(new, old)
    need(inverse == original, "all original function bytes recovered: " + original_name)
    return body, dict(original=original_name, destination=destination,
        original_identity=identity(original), current_identity=identity(body),
        complete_function_inverse=True, edits=row["edits"])


def check_sources():
    inputs, capture = capturing()
    parent, primitives, parser, calls = modules(capture)
    parent_static = parent.check_sources()
    need(parent_static["status"] == "PASS_COMPLETE2409_CAPACITY_SOURCE_CONTROLS"
         and parent_static["functions"] == PARENT_FUNCTIONS
         and parent_static["complete_owner_function_count"] == 10
         and parent_static["complete_owner_import_count"] == 19
         and parent_static["original_F32_source_controls"] == 12
         and parent_static["original_Int32_retained_view_source_controls"] == 14
         and parent_static["entire_parent_reconstruction_still_required"]
         and not parent_static["runtime_qualified"], "all complete original2409 source predicates")
    for path, fact in parent_static["inputs"].items():
        capture(path, fact)
    authored, gateways, ledger = fragments(capture, primitives, parser)
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "complete static input custody unchanged")
    return dict(schema="heptatorch.typed-triangle60011-v2.source-controls.v1",
        status="PASS_COMPLETE_TYPED_TRIANGLE_SOURCE_CONTROLS",
        functions=FUNCTIONS, parent_functions=PARENT_FUNCTIONS, authored_functions=len(authored),
        cloned_functions=10, fallback_aliases=len(ALIASES), changed_functions=list(CHANGED),
        complete_original_capacity2409_static_proof=parent_static,
        original_owner_functions=10, original_owner_imports=19,
        exact_mixed_217_provenance_uses_current_cross_contract=True,
        whole_parent_and_all_clone_inverses_still_required=True,
        new_forward_version=2, new_backward_version=3, old_versions_unchanged=True,
        actual_numeric_comparison_executed=False, source_only=True,
        native_built=False, native_executed=False, actual_Torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False, inputs=inputs)


def compose(parent, parent_admission):
    paths = {name: Path(value).resolve(strict=True)
             for name, value in zip(ARGUMENTS, (parent, parent_admission))}
    inputs, capture = capturing()
    predecessor, primitives, parser, calls = modules(capture)
    parent_raw = capture(paths["parent"], dict(sha256=PARENT_SHA))
    parent_admission_raw = capture(paths["parent_admission"])
    prior = json.loads(parent_admission_raw)
    need(prior["schema"] == "heptatorch.nested-options-int32-public-ad-capacity.source.v1"
         and prior["status"] == "PASS_COMPLETE2409_CAPACITY_SOURCE_INVERSES"
         and prior["functions"] == PARENT_FUNCTIONS and prior["prefix"] == predecessor.PREFIX
         and prior["source"] == identity(parent_raw) and prior["source_sha256"] == PARENT_SHA
         and prior["complete_original2409_source_reconstructed"]
         and prior["complete_original2409_admission_reexecuted"]
         and prior["complete_original2405_and_F32_2388_and_common2384_inverses_reexecuted"]
         and prior["complete_parent_inverse"] and prior["changed_parent_functions"] == ["storage_capacity"]
         and prior["added_functions"] == [] and prior["unchanged_parent_functions"] == 2408
         and prior["original_allocation_deallocation_clone_and_Owner_transaction_bodies_unchanged"]
         and prior["original_numerical_VJP_dispatch_root_Storage_Version_and_release_bodies_unchanged"]
         and prior["no_session_family_selector"] and not prior["runtime_qualified"],
         "entire exact original capacity2409 source and every admitted ancestor")
    rebuilt, regenerated = predecessor.compose(
        *(Path(prior["arguments"][name]) for name in predecessor.ARGUMENTS))
    need(rebuilt == parent_raw and canonical(regenerated) == canonical(prior),
         "all2409 source bytes and every original admission field independently reexecuted")
    for path, fact in prior["inputs"].items():
        capture(path, fact)
    static = check_sources()
    for path, fact in static["inputs"].items():
        capture(path, fact)
    authored, gateways, ledger = fragments(capture, primitives, parser)
    before = primitives.functions(parent_raw)
    need(len(before) == PARENT_FUNCTIONS and HEADER + b"".join(before.values()) == parent_raw
         and not set(ADDED).intersection(before)
         and not any(name.startswith("tt60011_") for name in before),
         "entire ordered original source and disjoint new native namespace")
    need(identity(before["tb221_backward"]) == ledger["exact_expected_parent_backward"],
         "entire original first-binding, IEEE accumulation, stride and Version algorithm")
    added, inverses = dict(authored), {}
    for original, alias in ALIASES.items():
        body = primitives.rename(before[original], original, alias)
        need(primitives.rename(body, alias, original) == before[original],
             "entire unchanged old gateway alias: " + original)
        added[alias] = body
    for row in ledger["complete_parent_clones"]:
        body, proof = adapted(before[row["original"]], row, primitives)
        added[row["destination"]] = body
        inverses[row["destination"]] = proof
    need(tuple(added) == ADDED, "all26 complete additions in their exact declared order")
    after = {name: gateways.get(name, body) for name, body in before.items()}
    after.update(added)
    source = HEADER + b"".join(after.values())
    need(primitives.functions(source) == after and len(after) == FUNCTIONS
         and list(after) == list(before) + list(ADDED)
         and {name for name in before if before[name] != after[name]} == set(CHANGED)
         and all(after[name] == before[name] for name in before if name not in CHANGED),
         "exact2435 function population; every2404 untouched complete parent body preserved")
    inverse = HEADER + b"".join(
        primitives.rename(after[ALIASES[name]], ALIASES[name], name) if name in ALIASES
        else after[name] for name in before)
    need(inverse == parent_raw, "entire original capacity2409 source recovered byte for byte")
    for name in CHANGED:
        need(primitives.abi(after[name]) == primitives.abi(before[name]),
             "complete unchanged shared gateway ABI")
    retained = {}
    for name in PRESERVED:
        need(name in before and after[name] == before[name],
             "entire original numerical, gradient, view, protocol or Owner body: " + name)
        retained[name] = identity(after[name])
    owner_imports = prior["complete_Owner_import_body_identities"]
    need(len(owner_imports) == 19
         and all(name in before and before[name] == after[name]
                 and identity(after[name]) == fact for name, fact in owner_imports.items()),
         "all nineteen complete unchanged separately linked production Owner imports")
    need(primitives.external(before) == primitives.external(after),
         "no new native external, F32 emulation or host tensor dependency")
    for name, body in after.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "entire native callable arity limit")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta")
    call_audit = calls.audit(after, calls.functions(rng))
    dependency_names = {callee for name in ADDED for callee in primitives.direct(after[name])
                        if callee in before}
    dependencies = {name: dict(before=identity(before[name]), after=identity(after[name]),
        same_body=before[name] == after[name], same_ABI=primitives.abi(before[name]) == primitives.abi(after[name]))
        for name in sorted(dependency_names)}
    family = {name: sorted(set(primitives.direct(body)) & {"ua_family", "tosgd_family"})
              for name, body in after.items()
              if set(primitives.direct(body)) & {"ua_family", "tosgd_family"}}
    selectors = [name for name, body in after.items()
                 if re.search(rb'const\(\) \{"value":4088\}', body)]
    need(not family and not selectors, "complete current per-node policies without a session family selector")
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete constructor inputs unchanged")
    required = dict(prior["required_same_image_tests"])
    required.update(complete_new_Half_BFloat16_triangle_VJP_matrix=True,
        complete_IEEE_all_patterns_per_dtype=True, both_new_backward_entries_on_same_leaf=True,
        complete_original_currentIEEE221_148=True, complete_original_nested_dual_populations=True,
        complete_original_F32_5436_and_lifecycle720=True,
        full_physical_Owner_replay_and_changed_gradient_control=True,
        original_resource_and_address_limits_unchanged=True)
    report = dict(schema="heptatorch.typed-triangle60011-v2.source.v1",
        status="PASS_COMPLETE_TYPED_TRIANGLE_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(source),
        source_sha256=identity(source)["sha256"], arguments={name: str(path) for name, path in paths.items()},
        parent=identity(parent_raw), parent_functions=PARENT_FUNCTIONS,
        parent_admission=identity(parent_admission_raw),
        complete_parent_inverse=True, complete_parent_inverse_identity=identity(inverse),
        complete_parent_source_and_every_ancestor_admission_reexecuted=True,
        complete_original_capacity2409_source_admission=prior,
        changed_parent_functions=list(CHANGED), added_functions=list(ADDED),
        unchanged_parent_functions=PARENT_FUNCTIONS - len(CHANGED),
        whole_original_gateway_fallbacks={name: dict(alias=alias, body=identity(before[name]))
                                         for name, alias in ALIASES.items()},
        complete_cloned_function_inverses=inverses, complete_static_preflight=static,
        complete_separately_compiled_owner_support=prior["complete_separately_compiled_owner_support"],
        complete_Owner_import_body_identities=owner_imports,
        retained_complete_native_roots=retained, complete_direct_dependencies=dependencies,
        complete_call_audit=call_audit, native_contract=ledger["native_contract"],
        real_native_raw16_mask_scatter_and_IEEE_accumulation=True,
        real_private_identity_view_for_direct_leaf=True,
        full_current_nested217_provenance_and_owned_leaf_contract=True,
        original_public_versions_and_all_original_gradient_bodies_unchanged=True,
        every_original_non_triangle_release_uses_the_entire_original_fallback=True,
        complete_original_Owner_allocation_clone_and_transaction_bodies_unchanged=True,
        no_session_family_selector=True,
        selector_census=dict(functions=FUNCTIONS, family_callees=family, selector_offset_functions=selectors),
        old_numerical_or_resource_qualification_transferred=False,
        new_numeric_or_mixed_graph_qualification_granted=False,
        required_same_image_tests=required, inputs=inputs,
        source_only=True, native_built=False, native_executed=False, actual_Torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    return source, report


def main():
    need(__debug__, "complete source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-sources", action="store_true")
    for name in (*ARGUMENTS, "output"):
        parser.add_argument("--" + name.replace("_", "-"), type=Path)
    args = parser.parse_args()
    if args.check_sources:
        need(all(getattr(args, name) is None for name in (*ARGUMENTS, "output")),
             "source preflight has no runtime inputs")
        proof = check_sources()
        print(json.dumps({key: proof[key] for key in
              ("status", "functions", "authored_functions", "cloned_functions", "fallback_aliases")},
              sort_keys=True))
        return
    need(all(getattr(args, name) is not None for name in (*ARGUMENTS, "output")),
         "all complete parent and output arguments required")
    raw, proof = compose(args.parent, args.parent_admission)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(raw)
    (args.output / "source-admission.json").write_text(
        json.dumps(proof, sort_keys=True, indent=2, allow_nan=False) + "\n")
    need(read(args.output / "aggregate.hepta") == raw, "every emitted native source byte read back")
    print(json.dumps({key: proof[key] for key in ("status", "functions", "source")}, sort_keys=True))


if __name__ == "__main__":
    main()
