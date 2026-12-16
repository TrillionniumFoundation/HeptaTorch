#!/usr/bin/env python3
"""Join complete clone2413 and typed2435 through their exact capacity2409 source."""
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
FUNCTIONS = 2439
PARENT_FUNCTIONS = 2413
DONOR_FUNCTIONS = 2435
COMMON_FUNCTIONS = 2409
PREFIX = "hianestedint32publicadtypedtriangle"
ARGUMENTS = ("parent", "parent_admission")
PARENT_SHA256 = "74b4dbd2960db22d76bccaff91a7997281e6a7583a41d2905e0d9657012eada9"
COMMON_SHA256 = "fbf366e66cb0f5d40b9dd854b07a1f12e97ef961f99db3c56f8de5a155d14169"
LAYOUT_PARENT_SHA256 = "7bb0d3be92c901e5d0a516a0d46dcffe706d391644424215756fa28ca8a98d09"
MODULES = {
    "nested_options_int32_public_ad_clone_v1/compose.py": "25649c8edbcd559fdf8ec108019d9f6f51ef8d2d563033b9f278cc1a5e7b26ef",
    "typed_triangle60011_v2/compose.py": "d384142785b717fee07654aa81c9bb9d4813968134cd9e9ea0dc250fec424c6f",
    "typed_triangle60011_v2/kernels.hepta": "6fb91b8175bceb14fd15651678d20f1d63d74409c4e95d7d625823d4bd356f7e",
    "typed_triangle60011_v2/gateways.hepta": "f998d173d7f1aa8cacedd9a998bd30c32beb42edf5a684225ac68bdd91a94982",
    "typed_triangle60011_v2/source-edits.json": "2a5f2781c68083a5a1299a4505ad4d6cb1bb75dc78d201fec6676a47af26bb2a",
}
CHANGED = (
    "u1542_rankn_adview_admit", "u1542_rankn_adview_or_original_descriptor_valid",
    "tensor_row_release", "dtype_original_graph_node_release", "command",
)
LAYOUT_ADDED = (
    "rankn_int32_binary_permuted_strides", "rankn_int32_binary_reorder",
    "rankn_int32_binary_layout", "rankn_int32_binary_empty_permuted_strides",
)
RECEIVING_DIFFERENCES = ("storage_capacity", "rankn_int32_binary_tensor")
ADDED = (
    "tt60011_is_triangle", "tt60011_canonical", "tt60011_local", "tt60011_legacy_leaf",
    "tt60011_leaf", "tt60011_source_valid", "tt60011_triangle_valid", "tt60011_identity",
    "tt60011_tensor", "tt60011_admit", "tt60011_vjp", "tt60011_previous_admit",
    "tt60011_previous_descriptor", "tt60011_previous_tensor_row_release",
    "tt60011_previous_graph_node_release", "tt60011_previous_command",
    "tt60011_lookup", "tt60011_drop_tensor", "tt60011_backward",
    "tt60011_command217", "tt60011_command221", "tt60011_emit217", "tt60011_emit221",
    "tt60011_retained_publish", "tt60011_publish", "tt60011_forward_command",
)


def need(ok, reason):
    if not ok:
        raise ValueError("complete2439 typed triangle union: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "ordinary complete single-link input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and
         all(getattr(before, name) == getattr(after, name) for name in fields),
         "every complete input stable throughout reading")
    return raw


def load(path, label):
    path = Path(path).resolve(strict=True)
    raw = read(path)
    spec = importlib.util.spec_from_file_location(label, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(read(path) == raw, "entire imported source producer unchanged")
    return module


def capturing():
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "complete fixed source input: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "unchanged repeated complete input")
        return raw
    return inputs, capture


def modules(capture):
    for relative, pin in MODULES.items():
        capture(CURRENT / relative, dict(sha256=pin))
    recipient = load(CURRENT / "nested_options_int32_public_ad_clone_v1/compose.py",
                     "typedtriangle2439_complete_clone2413")
    donor = load(CURRENT / "typed_triangle60011_v2/compose.py",
                 "typedtriangle2439_complete_typed2435")
    layout, owner_constructor, clone_patch, primitives, parser, calls = recipient.modules(capture)
    typed_common, typed_primitives, typed_parser, typed_calls = donor.modules(capture)
    need(recipient.FUNCTIONS == recipient.PARENT_FUNCTIONS == PARENT_FUNCTIONS
         and recipient.PREFIX == "hianestedint32publicadclone"
         and recipient.ARGUMENTS == ARGUMENTS
         and recipient.PARENT_SHA256 == LAYOUT_PARENT_SHA256
         and layout.FUNCTIONS == PARENT_FUNCTIONS and layout.PARENT_FUNCTIONS == COMMON_FUNCTIONS
         and layout.ARGUMENTS == ("parent", "parent_admission", "layout_parent", "layout_admission")
         and tuple(layout.ADDED) == LAYOUT_ADDED
         and tuple(layout.CHANGED) == ("rankn_int32_binary_tensor",),
         "complete exact clone2413 and its capacity/layout ancestor interfaces")
    need(donor.FUNCTIONS == DONOR_FUNCTIONS and donor.PARENT_FUNCTIONS == COMMON_FUNCTIONS
         and donor.PARENT_SHA == COMMON_SHA256 and donor.PREFIX == "hiatypedtriangle"
         and donor.ARGUMENTS == ARGUMENTS and donor.HEADER == HEADER
         and tuple(donor.CHANGED) == CHANGED and tuple(donor.ADDED) == ADDED
         and tuple(donor.AUTHORED) == ADDED[:11]
         and len(donor.ALIASES) == 5 and tuple(donor.ALIASES) == CHANGED
         and typed_common.FUNCTIONS == COMMON_FUNCTIONS
         and typed_common.PREFIX == "hianestedint32publicadcapacity",
         "complete original typed2435 source without a second independent cold build")
    for left, right in ((primitives, typed_primitives), (parser, typed_parser), (calls, typed_calls)):
        need(Path(left.__file__).resolve() == Path(right.__file__).resolve(),
             "both whole sources use the identical actual native parsers and call validators")
    need(not set(CHANGED) & set(RECEIVING_DIFFERENCES)
         and not set(ADDED) & set(LAYOUT_ADDED)
         and len(ADDED) == 26 and len(set(ADDED)) == 26,
         "explicit disjoint native deltas rather than wildcard admission")
    return recipient, donor, layout, owner_constructor, clone_patch, primitives, parser, calls


def check_sources():
    inputs, capture = capturing()
    recipient, donor, layout, owner_constructor, clone_patch, primitives, parser, calls = modules(capture)
    parent_static = recipient.check_sources()
    need(parent_static["schema"] == "heptatorch.nested-options-int32-public-ad-clone.source-controls.v1"
         and parent_static["status"] == "PASS_COMPLETE2413_CLONE_SOURCE_CONTROLS"
         and parent_static["functions"] == PARENT_FUNCTIONS
         and parent_static["changed_function"] == "storage_capacity"
         and parent_static["functions_added"] == 0
         and parent_static["complete_pool_policy_count"] == 12
         and parent_static["complete_owner_function_count"] == 10
         and parent_static["complete_owner_import_count"] == 19
         and parent_static["all_original2413_static_controls_required"]
         and parent_static["all_original_resource_limits_unchanged"]
         and not parent_static["runtime_qualified"],
         "all original clone reserve, layout, source and Owner controls")
    donor_static = donor.check_sources()
    need(donor_static["schema"] == "heptatorch.typed-triangle60011-v2.source-controls.v1"
         and donor_static["status"] == "PASS_COMPLETE_TYPED_TRIANGLE_SOURCE_CONTROLS"
         and donor_static["functions"] == DONOR_FUNCTIONS
         and donor_static["parent_functions"] == COMMON_FUNCTIONS
         and donor_static["authored_functions"] == 11
         and donor_static["cloned_functions"] == 10 and donor_static["fallback_aliases"] == 5
         and tuple(donor_static["changed_functions"]) == CHANGED
         and donor_static["exact_mixed_217_provenance_uses_current_cross_contract"]
         and donor_static["whole_parent_and_all_clone_inverses_still_required"]
         and donor_static["new_forward_version"] == 2 and donor_static["new_backward_version"] == 3
         and donor_static["old_versions_unchanged"] and not donor_static["runtime_qualified"],
         "entire unchanged typed forward, VJP, protocol and original source controls")
    for proof in (parent_static, donor_static):
        for path, fact in proof["inputs"].items():
            capture(path, fact)
    authored, gateways, ledger = donor.fragments(capture, primitives, parser)
    need(len(authored) == 11 and len(gateways) == 5
         and len(ledger["complete_parent_clones"]) == 10
         and tuple(ledger["added_functions"]) == ADDED,
         "every whole typed helper, original clone and fallback retained")
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every complete static source remains unchanged")
    return dict(schema="heptatorch.nested-options-int32-public-ad-typed-triangle.source-controls.v1",
        status="PASS_COMPLETE2439_TYPED_TRIANGLE_SOURCE_CONTROLS",
        functions=FUNCTIONS, parent_functions=PARENT_FUNCTIONS,
        donor_functions=DONOR_FUNCTIONS, common_functions=COMMON_FUNCTIONS,
        complete_clone2413_source_controls=parent_static,
        complete_typed2435_source_controls=donor_static,
        complete_source_inverses_still_required=True,
        added_functions=list(ADDED), changed_parent_functions=list(CHANGED),
        retained_private_binary_layout_functions=list(LAYOUT_ADDED),
        receiving_common_function_differences=list(RECEIVING_DIFFERENCES),
        complete_original_clone_planner_and_Owner10_19_preserved=True,
        complete_original_typed11_helpers10_clones5_fallbacks_preserved=True,
        all_original_resource_limits_and_numerical_populations_required=True,
        inputs=inputs, source_only=True, native_built=False, native_executed=False,
        actual_Torch_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)


def compose(parent, parent_admission):
    paths = {name: Path(value).resolve(strict=True)
             for name, value in zip(ARGUMENTS, (parent, parent_admission))}
    inputs, capture = capturing()
    recipient, donor, layout, owner_constructor, clone_patch, primitives, parser, calls = modules(capture)
    parent_raw = capture(paths["parent"], dict(sha256=PARENT_SHA256))
    parent_admission_raw = capture(paths["parent_admission"])
    parent_proof = json.loads(parent_admission_raw)
    need(parent_proof["schema"] == "heptatorch.nested-options-int32-public-ad-clone.source.v1"
         and parent_proof["status"] == "PASS_COMPLETE2413_CLONE_SOURCE_INVERSES"
         and parent_proof["functions"] == PARENT_FUNCTIONS
         and parent_proof["prefix"] == recipient.PREFIX
         and parent_proof["source"] == identity(parent_raw)
         and parent_proof["source_sha256"] == PARENT_SHA256
         and parent_proof["parent"]["sha256"] == LAYOUT_PARENT_SHA256
         and parent_proof["complete_original2413_source_and_admission_reexecuted"]
         and parent_proof["complete_parent_inverse"]
         and parent_proof["changed_parent_functions"] == ["storage_capacity"]
         and parent_proof["added_functions"] == []
         and parent_proof["unchanged_parent_functions"] == 2412
         and parent_proof["complete_clone_patch"]["complete_receiving_source_inverse"]
         and parent_proof["complete_clone_static_proof"]["complete_function_inverse"]
         and parent_proof["complete_clone_static_proof"]["literal_source_edits"] == 1
         and parent_proof["complete_clone_static_proof"]["arithmetic_source_checks"]["complete_scalar_cases"] == 21561
         and len(parent_proof["complete_clone_static_proof"]["all12_preserved_policy_functions"]) == 12
         and parent_proof["complete_original_alloc_clone_migrate_release_bodies_unchanged"]
         and parent_proof["original_initial_pool_and_slot_growth_unchanged"]
         and parent_proof["original_tail_discount_and1GiB_bound_unchanged"]
         and parent_proof["original_resource_limits_bytes"] == [20 << 20, 128 << 20]
         and parent_proof["original_resource_comparisons_unchanged"]
         and parent_proof["no_session_family_selector"]
         and not parent_proof["old_image_evidence_transferred"]
         and not parent_proof["runtime_qualified"],
         "one complete clone2413 constructor result and every original native/resource predicate")
    rebuilt, regenerated = recipient.compose(
        *(Path(parent_proof["arguments"][name]) for name in recipient.ARGUMENTS))
    need(rebuilt == parent_raw and canonical(regenerated) == canonical(parent_proof),
         "entire clone2413 source and all ancestor admissions independently reexecuted")
    for path, fact in parent_proof["inputs"].items():
        capture(path, fact)
    layout_proof = parent_proof["complete_original2413_source_admission"]
    layout_raw = capture(Path(parent_proof["arguments"]["parent"]), dict(sha256=LAYOUT_PARENT_SHA256))
    retained_layout_admission = json.loads(capture(Path(parent_proof["arguments"]["parent_admission"])))
    need(canonical(layout_proof) == canonical(retained_layout_admission)
         and layout_proof["source"] == identity(layout_raw)
         and layout_proof["functions"] == PARENT_FUNCTIONS
         and layout_proof["prefix"] == layout.PREFIX
         and layout_proof["complete_parent_inverse"]
         and layout_proof["complete_donor2379_and_original2378_and2375_inverses"],
         "all fields of the retained intermediate2413 source and admission")
    common_path = Path(layout_proof["arguments"]["parent"]).resolve(strict=True)
    common_admission_path = Path(layout_proof["arguments"]["parent_admission"]).resolve(strict=True)
    common_raw = capture(common_path, dict(sha256=COMMON_SHA256))
    common_proof = json.loads(capture(common_admission_path))
    need(common_proof["schema"] == "heptatorch.nested-options-int32-public-ad-capacity.source.v1"
         and common_proof["status"] == "PASS_COMPLETE2409_CAPACITY_SOURCE_INVERSES"
         and common_proof["functions"] == COMMON_FUNCTIONS
         and common_proof["source"] == identity(common_raw)
         and layout_proof["parent"] == identity(common_raw),
         "actual full shared capacity2409 source, not a same-count substitute")
    donor_raw, donor_proof = donor.compose(common_path, common_admission_path)
    need(donor_proof["schema"] == "heptatorch.typed-triangle60011-v2.source.v1"
         and donor_proof["status"] == "PASS_COMPLETE_TYPED_TRIANGLE_SOURCE_INVERSES"
         and donor_proof["functions"] == DONOR_FUNCTIONS
         and donor_proof["parent"] == identity(common_raw)
         and donor_proof["source"] == identity(donor_raw)
         and donor_proof["complete_parent_inverse"]
         and donor_proof["complete_parent_source_and_every_ancestor_admission_reexecuted"]
         and canonical(donor_proof["complete_original_capacity2409_source_admission"]) == canonical(common_proof)
         and donor_proof["changed_parent_functions"] == list(CHANGED)
         and donor_proof["added_functions"] == list(ADDED)
         and len(donor_proof["complete_cloned_function_inverses"]) == 10
         and donor_proof["real_native_raw16_mask_scatter_and_IEEE_accumulation"]
         and donor_proof["real_private_identity_view_for_direct_leaf"]
         and donor_proof["full_current_nested217_provenance_and_owned_leaf_contract"]
         and donor_proof["original_public_versions_and_all_original_gradient_bodies_unchanged"]
         and not donor_proof["runtime_qualified"],
         "entire original typed2435 donor constructed with every original predicate")
    for path, fact in donor_proof["inputs"].items():
        capture(path, fact)
    static = check_sources()
    for path, fact in static["inputs"].items():
        capture(path, fact)
    p, d, c = (primitives.functions(raw) for raw in (parent_raw, donor_raw, common_raw))
    need((len(p), len(d), len(c)) == (PARENT_FUNCTIONS, DONOR_FUNCTIONS, COMMON_FUNCTIONS)
         and all(HEADER + b"".join(fs.values()) == raw for fs, raw in
                 ((p, parent_raw), (d, donor_raw), (c, common_raw)))
         and list(p) == list(c) + list(LAYOUT_ADDED)
         and list(d) == list(c) + list(ADDED)
         and not set(ADDED).intersection(p),
         "three complete ordered native sources and disjoint whole tails")
    need({name for name in c if p[name] != c[name]} == set(RECEIVING_DIFFERENCES)
         and {name for name in c if d[name] != c[name]} == set(CHANGED)
         and all(p[name] == c[name] for name in CHANGED),
         "only planner/layout receiving differences; all five old gateways identical")
    authored, gateways, ledger = donor.fragments(capture, primitives, parser)
    clone_proofs = {}
    for row in ledger["complete_parent_clones"]:
        need(p[row["original"]] == c[row["original"]], "whole receiving clone mother equals donor mother")
        body, proof = donor.adapted(p[row["original"]], row, primitives)
        need(body == d[row["destination"]]
             and canonical(proof) == canonical(donor_proof["complete_cloned_function_inverses"][row["destination"]]),
             "all ten clone bodies and whole inverses repeated on actual receiving source")
        clone_proofs[row["destination"]] = proof
    for name, alias in donor.ALIASES.items():
        need(d[alias] == primitives.rename(p[name], name, alias)
             and primitives.rename(d[alias], alias, name) == p[name],
             "each whole actual receiving fallback including its complete dispatcher is identical")
    merged = {name: d[name] if name in CHANGED else body for name, body in p.items()}
    merged.update({name: d[name] for name in ADDED})
    candidate = HEADER + b"".join(merged.values())
    need(primitives.functions(candidate) == merged and len(merged) == FUNCTIONS
         and list(merged) == list(p) + list(ADDED)
         and {name for name in p if merged[name] != p[name]} == set(CHANGED)
         and all(merged[name] == d[name] for name in (*CHANGED, *ADDED)),
         "complete2439 source and all original typed native bodies")
    parent_inverse = HEADER + b"".join(
        primitives.rename(merged[donor.ALIASES[name]], donor.ALIASES[name], name)
        if name in CHANGED else merged[name] for name in p)
    need(parent_inverse == parent_raw, "every clone2413 source byte recovered from final source")
    donor_inverse = HEADER + b"".join(
        c[name] if name in RECEIVING_DIFFERENCES else merged[name] for name in d)
    need(donor_inverse == donor_raw,
         "every typed2435 source byte recovered, restoring only two receiving contexts")
    common_inverse = HEADER + b"".join(
        primitives.rename(merged[donor.ALIASES[name]], donor.ALIASES[name], name)
        if name in CHANGED else c[name] if name in RECEIVING_DIFFERENCES else merged[name]
        for name in c)
    need(common_inverse == common_raw, "entire shared capacity2409 source recovered")
    retained = {}
    for name in (*LAYOUT_ADDED, *RECEIVING_DIFFERENCES, *donor.PRESERVED):
        if name in CHANGED:
            continue
        need(name in p and merged[name] == p[name],
             "complete receiving layout, clone, numeric, graph and ownership body retained: " + name)
        retained[name] = identity(merged[name])
    for name in CHANGED:
        need(primitives.abi(merged[name]) == primitives.abi(p[name]),
             "all five current public gateway ABIs retained exactly")
    owner_raw, owners, owner_proof, portable = owner_constructor.owner_support(capture)
    need(owner_proof == parent_proof["complete_separately_compiled_owner_support"]
         and owner_proof == donor_proof["complete_separately_compiled_owner_support"]
         and len(owners["definitions"]) == 10 and len(owners["imports"]) == 19
         and not set(owners["definitions"]).intersection(merged),
         "same entire separately linked Owner unit on both source branches")
    before_signatures, after_signatures = (portable.parse_source(raw)["signatures"]
                                          for raw in (parent_raw, candidate))
    imported = {}
    for name, signature in owners["imports"].items():
        need(name in p and name in merged and p[name] == merged[name]
             and before_signatures[name] == signature == after_signatures[name],
             "entire original production Owner import body and ABI: " + name)
        imported[name] = identity(merged[name])
    need(imported == parent_proof["complete_Owner_import_body_identities"]
         and imported == donor_proof["complete_Owner_import_body_identities"],
         "all nineteen Owner imports match both complete source proofs")
    need(primitives.external(p) == primitives.external(merged),
         "no new external runtime or host tensor dependency")
    for name, body in merged.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "entire native callable ABI bounds")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta",
                  dict(sha256="7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"))
    call_audit = calls.audit(merged, calls.functions(rng))
    dependencies = {}
    for name in ADDED:
        for callee in primitives.direct(merged[name]):
            if callee in p:
                need(primitives.abi(merged[callee]) == primitives.abi(p[callee]),
                     "every direct receiving dependency retains its complete ABI")
                dependencies[callee] = dict(
                    common=identity(c[callee]) if callee in c else None,
                    receiving=identity(p[callee]), final=identity(merged[callee]),
                    original_body_unchanged=merged[callee] == p[callee],
                    whole_old_body_alias=donor.ALIASES.get(callee))
    family = {name: sorted(set(primitives.direct(body)) & {"ua_family", "tosgd_family"})
              for name, body in merged.items()
              if set(primitives.direct(body)) & {"ua_family", "tosgd_family"}}
    selectors = [name for name, body in merged.items()
                 if re.search(rb'const\(\) \{"value":4088\}', body)]
    need(not family and not selectors, "all per-node policies without a session family selector")
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every complete source and admission input unchanged")
    required = dict(parent_proof["required_same_image_tests"])
    for name, value in donor_proof["required_same_image_tests"].items():
        need(name not in required or canonical(required[name]) == canonical(value),
             "both original numerical obligations agree without weakening")
        required[name] = value
    required.update(complete2439_same_image_required=True,
        complete_typed60011v2_forward_and217_221v3_VJP=True,
        complete_original_clone2413_and_typed2435_populations_required=True,
        no_independent2435_cold_or_numeric_qualification_transferred=True)
    report = dict(schema="heptatorch.nested-options-int32-public-ad-typed-triangle.source.v1",
        status="PASS_COMPLETE2439_TYPED_TRIANGLE_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(candidate),
        source_sha256=identity(candidate)["sha256"],
        arguments={name: str(path) for name, path in paths.items()},
        parent=identity(parent_raw), parent_functions=PARENT_FUNCTIONS,
        parent_admission=identity(parent_admission_raw),
        donor=identity(donor_raw), donor_functions=DONOR_FUNCTIONS,
        common=identity(common_raw), common_functions=COMMON_FUNCTIONS,
        complete_original_clone2413_source_admission=parent_proof,
        complete_original_typed2435_source_admission=donor_proof,
        complete_original_capacity2409_source_admission=common_proof,
        complete_both_sources_and_all_ancestor_admissions_reexecuted=True,
        complete_parent_inverse=True, complete_parent_inverse_identity=identity(parent_inverse),
        complete_donor_inverse=True, complete_donor_inverse_identity=identity(donor_inverse),
        complete_common_inverse=True, complete_common_inverse_identity=identity(common_inverse),
        changed_parent_functions=list(CHANGED), added_functions=list(ADDED),
        unchanged_parent_functions=PARENT_FUNCTIONS - len(CHANGED),
        whole_typed_native_functions_unchanged=[*CHANGED, *ADDED],
        repeated_complete_clone_function_inverses=clone_proofs,
        whole_original_gateway_fallbacks=donor_proof["whole_original_gateway_fallbacks"],
        receiving_common_function_differences={
            name: dict(common=identity(c[name]), receiving=identity(p[name]), final=identity(merged[name]),
                       receiving_body_unchanged=True) for name in RECEIVING_DIFFERENCES},
        retained_private_binary_layout_functions={name: identity(merged[name]) for name in LAYOUT_ADDED},
        complete_original_clone_planner_and_all_four_private_binary_helpers_preserved=True,
        complete_separately_compiled_owner_support=owner_proof,
        complete_Owner_import_body_identities=imported,
        retained_complete_native_roots=retained, complete_direct_dependencies=dependencies,
        complete_call_audit=call_audit, complete_static_preflight=static,
        complete_original_typed11_helpers10_clones5_fallbacks_preserved=True,
        original_public_versions_and_original_F32_bodies_preserved=True,
        new_forward_version=2, new_backward_version=3,
        native_contract=donor_proof["native_contract"],
        all_original_resource_limits_and_numerical_populations_required=True,
        original_resource_limits_bytes=parent_proof["original_resource_limits_bytes"],
        no_session_family_selector=True,
        selector_census=dict(functions=FUNCTIONS, family_callees=family,
                            selector_offset_functions=selectors),
        required_same_image_tests=required, inputs=inputs,
        source_only=True, native_built=False, native_executed=False, actual_Torch_executed=False,
        old_image_evidence_transferred=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
    return candidate, report


def main():
    need(__debug__, "complete source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-sources", action="store_true")
    for name in (*ARGUMENTS, "output"):
        parser.add_argument("--" + name.replace("_", "-"), type=Path)
    args = parser.parse_args()
    if args.check_sources:
        need(all(getattr(args, name) is None for name in (*ARGUMENTS, "output")),
             "static preflight has no runtime input")
        proof = check_sources()
        print(json.dumps({key: proof[key] for key in
              ("status", "functions", "parent_functions", "donor_functions", "common_functions")},
              sort_keys=True))
        return
    need(all(getattr(args, name) is not None for name in (*ARGUMENTS, "output")),
         "complete receiving source, admission and output required")
    source, proof = compose(args.parent, args.parent_admission)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(
        json.dumps(proof, sort_keys=True, indent=2, allow_nan=False) + "\n")
    need(read(args.output / "aggregate.hepta") == source, "every emitted native source byte read back")
    print(json.dumps({key: proof[key] for key in ("status", "functions", "source")}, sort_keys=True))


if __name__ == "__main__":
    main()
