#!/usr/bin/env python3
"""Construct the whole2439 union, preserve its complete inverses, and apply direct-first typed gradients."""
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
FUNCTIONS = 2440
INTERMEDIATE_FUNCTIONS = 2439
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
    "nested_options_int32_public_ad_typed_triangle_base_v1/compose.py": "964a11280479cc2fdeb0b21d6ac43343102276a7949e0e5623c2c903663a74a5",
    "typed_triangle60011_direct_v1/patch.py": "f90459b793fb3c97d4a6616b39e136e81c7ae0dcd446bd44a8a68ec3a1551d5a",
    "typed_triangle60011_direct_v1/changes.hepta": "9c21f609e57f2f2384db0c3ea285927ac342dab2bb2939199fa72d4f9b0548a4",
    "typed_triangle60011_direct_v1/source-edits.json": "1210d86b42dbee195a64441e14db3b4059f29ef7a4e69070197e64be0e0e1a8b",
    "typed_triangle60011_direct_v1/README.md": "1e7e3d0a074eb6ff2d3aef943b01d393d3d540d4fbf6ce1bd55e48625320aeb4",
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
    "tt60011_direct_leaf",
)
DIRECT_CHANGED = ("tt60011_local", "tt60011_tensor", "tt60011_vjp", "tt60011_backward")
DIRECT_ADDED = ("tt60011_direct_leaf",)


def need(ok, reason):
    if not ok:
        raise ValueError("complete2440 typed triangle union: " + reason)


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


def layers(capture):
    for relative, pin in MODULES.items():
        capture(CURRENT / relative, dict(sha256=pin))
    base = load(CURRENT / "nested_options_int32_public_ad_typed_triangle_base_v1/compose.py",
                "typedtriangle2440_complete_frozen2439")
    patch = load(CURRENT / "typed_triangle60011_direct_v1/patch.py",
                 "typedtriangle2440_complete_direct_first")
    need(base.FUNCTIONS == INTERMEDIATE_FUNCTIONS and base.PARENT_FUNCTIONS == PARENT_FUNCTIONS
         and base.DONOR_FUNCTIONS == DONOR_FUNCTIONS and base.COMMON_FUNCTIONS == COMMON_FUNCTIONS
         and base.PREFIX == PREFIX and base.ARGUMENTS == ARGUMENTS and base.HEADER == HEADER
         and base.PARENT_SHA256 == PARENT_SHA256 and base.COMMON_SHA256 == COMMON_SHA256
         and base.LAYOUT_PARENT_SHA256 == LAYOUT_PARENT_SHA256
         and tuple(base.CHANGED) == CHANGED and tuple(base.ADDED) == ADDED[:-1]
         and tuple(base.LAYOUT_ADDED) == LAYOUT_ADDED
         and tuple(base.RECEIVING_DIFFERENCES) == RECEIVING_DIFFERENCES,
         "entire frozen2439 constructor, source parents, native delta and exact source APIs")
    need(patch.PARENT_FUNCTIONS == INTERMEDIATE_FUNCTIONS and patch.FUNCTIONS == FUNCTIONS
         and patch.HEADER == HEADER and tuple(patch.CHANGED) == DIRECT_CHANGED
         and tuple(patch.ADDED) == DIRECT_ADDED
         and patch.MODULES["nested_options_int32_public_ad_typed_triangle_base_v1/compose.py"] ==
             MODULES["nested_options_int32_public_ad_typed_triangle_base_v1/compose.py"],
         "one exact direct-first successor with mandatory whole2439 identity")
    return base, patch


def modules(capture):
    base, patch = layers(capture)
    return base.modules(capture)


def check_sources():
    inputs, capture = capturing()
    base, patch = layers(capture)
    previous = base.check_sources()
    direct = patch.check_sources()
    need(previous["schema"] == "heptatorch.nested-options-int32-public-ad-typed-triangle.source-controls.v1"
         and previous["status"] == "PASS_COMPLETE2439_TYPED_TRIANGLE_SOURCE_CONTROLS"
         and previous["functions"] == INTERMEDIATE_FUNCTIONS
         and previous["parent_functions"] == PARENT_FUNCTIONS
         and previous["donor_functions"] == DONOR_FUNCTIONS
         and previous["common_functions"] == COMMON_FUNCTIONS
         and previous["added_functions"] == list(ADDED[:-1])
         and previous["changed_parent_functions"] == list(CHANGED)
         and previous["complete_source_inverses_still_required"]
         and previous["complete_original_clone_planner_and_Owner10_19_preserved"]
         and previous["complete_original_typed11_helpers10_clones5_fallbacks_preserved"]
         and previous["all_original_resource_limits_and_numerical_populations_required"]
         and not previous["native_built"] and not previous["native_executed"]
         and not previous["actual_Torch_executed"] and not previous["runtime_qualified"],
         "all original2439, clone2413 and typed2435 static source predicates")
    need(direct["status"] == "PASS_COMPLETE_TYPED_DIRECT_FIRST_SOURCE_INVERSES"
         and direct["functions"] == FUNCTIONS and direct["parent_functions"] == INTERMEDIATE_FUNCTIONS
         and direct["changed_functions"] == list(DIRECT_CHANGED)
         and direct["added_functions"] == list(DIRECT_ADDED)
         and set(direct["complete_function_inverses"]) == set(DIRECT_CHANGED)
         and all(row["complete_function_inverse"] for row in direct["complete_function_inverses"].values())
         and direct["complete_original_backward_regions_preserved"]
         and direct["source_only"] and not direct["native_executed"]
         and not direct["actual_Torch_executed"] and not direct["runtime_qualified"],
         "all four complete direct-first inverses and old view/IEEE source regions")
    for path, fact in previous["inputs"].items():
        capture(path, fact)
    for path, fact in direct["complete_inputs"].items():
        capture(path, fact)
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every complete current and frozen source input unchanged")
    return dict(schema="heptatorch.nested-options-int32-public-ad-typed-triangle.source-controls.v2",
        status="PASS_COMPLETE2440_TYPED_TRIANGLE_SOURCE_CONTROLS",
        functions=FUNCTIONS, parent_functions=PARENT_FUNCTIONS,
        intermediate_functions=INTERMEDIATE_FUNCTIONS, donor_functions=DONOR_FUNCTIONS,
        common_functions=COMMON_FUNCTIONS,
        complete_intermediate2439_source_controls=previous,
        complete_direct_first_source_controls=direct,
        complete_clone2413_source_controls=previous["complete_clone2413_source_controls"],
        complete_typed2435_source_controls=previous["complete_typed2435_source_controls"],
        complete_source_inverses_still_required=True,
        added_functions=list(ADDED), changed_parent_functions=list(CHANGED),
        changed_intermediate2439_functions=list(DIRECT_CHANGED),
        added_to_intermediate2439_functions=list(DIRECT_ADDED),
        retained_private_binary_layout_functions=list(LAYOUT_ADDED),
        receiving_common_function_differences=list(RECEIVING_DIFFERENCES),
        complete_original_clone_planner_and_Owner10_19_preserved=True,
        intermediate2439_original_typed11_helpers10_clones5_fallbacks_preserved=True,
        complete_original_view_first_binding_scatter_and_IEEE_regions_preserved=True,
        all_original_resource_limits_and_numerical_populations_required=True,
        no_separate2439_cold_build_required=True,
        direct_noncontiguous_leaf_implementation_still_missing=True,
        inputs=inputs, source_only=True, native_built=False, native_executed=False,
        actual_Torch_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)


def compose(parent, parent_admission):
    paths = {name: Path(value).resolve(strict=True)
             for name, value in zip(ARGUMENTS, (parent, parent_admission))}
    inputs, capture = capturing()
    base, patch = layers(capture)
    recipient, donor, layout, owner_constructor, clone_patch, primitives, parser, calls = base.modules(capture)
    intermediate, original = base.compose(paths["parent"], paths["parent_admission"])
    need(original["schema"] == "heptatorch.nested-options-int32-public-ad-typed-triangle.source.v1"
         and original["status"] == "PASS_COMPLETE2439_TYPED_TRIANGLE_SOURCE_INVERSES"
         and original["functions"] == INTERMEDIATE_FUNCTIONS and original["prefix"] == PREFIX
         and original["source"] == identity(intermediate)
         and original["source_sha256"] == identity(intermediate)["sha256"]
         and original["parent_functions"] == PARENT_FUNCTIONS
         and original["parent"]["sha256"] == PARENT_SHA256
         and original["donor_functions"] == DONOR_FUNCTIONS
         and original["common_functions"] == COMMON_FUNCTIONS
         and original["common"]["sha256"] == COMMON_SHA256
         and original["complete_both_sources_and_all_ancestor_admissions_reexecuted"]
         and original["complete_parent_inverse"] and original["complete_donor_inverse"]
         and original["complete_common_inverse"]
         and original["changed_parent_functions"] == list(CHANGED)
         and original["added_functions"] == list(ADDED[:-1])
         and original["unchanged_parent_functions"] == 2408
         and original["whole_typed_native_functions_unchanged"] == [*CHANGED, *ADDED[:-1]]
         and len(original["repeated_complete_clone_function_inverses"]) == 10
         and original["complete_original_clone_planner_and_all_four_private_binary_helpers_preserved"]
         and original["complete_original_typed11_helpers10_clones5_fallbacks_preserved"]
         and original["original_public_versions_and_original_F32_bodies_preserved"]
         and original["original_resource_limits_bytes"] == [20 << 20, 128 << 20]
         and original["all_original_resource_limits_and_numerical_populations_required"]
         and not original["native_built"] and not original["native_executed"]
         and not original["actual_Torch_executed"] and not original["old_image_evidence_transferred"]
         and not original["runtime_qualified"],
         "the whole frozen2439 constructor and every original source/Owner/resource obligation")
    for path, fact in original["inputs"].items():
        capture(path, fact)
    candidate, direct = patch.apply(intermediate, identity(intermediate))
    need(direct["schema"] == "heptatorch.typed-triangle60011-direct-first.source.v1"
         and direct["status"] == "PASS_COMPLETE_TYPED_DIRECT_FIRST_PARENT_AND_FUNCTION_INVERSES"
         and direct["functions"] == FUNCTIONS and direct["parent_functions"] == INTERMEDIATE_FUNCTIONS
         and direct["source"] == identity(candidate)
         and direct["source_sha256"] == identity(candidate)["sha256"]
         and direct["parent"] == identity(intermediate)
         and direct["complete_parent_identity_bound"]
         and direct["complete_parent_generation_is_receiving_constructor_responsibility"]
         and direct["complete_parent_inverse"]
         and direct["complete_parent_inverse_identity"] == identity(intermediate)
         and direct["changed_parent_functions"] == list(DIRECT_CHANGED)
         and direct["added_functions"] == list(DIRECT_ADDED)
         and direct["unchanged_parent_functions"] == 2435
         and set(direct["complete_function_inverses"]) == set(DIRECT_CHANGED)
         and direct["direct_noncontiguous_leaf_implementation_still_missing"]
         and not direct["native_built"] and not direct["native_executed"]
         and not direct["actual_Torch_executed"]
         and not direct["old_numerical_or_resource_qualification_transferred"]
         and not direct["runtime_qualified"],
         "the exact direct-first whole2439 source successor, without transferred numerical evidence")
    for path, fact in direct["complete_inputs"].items():
        capture(path, fact)
    ledger = json.loads(capture(CURRENT / "typed_triangle60011_direct_v1/source-edits.json"))
    need(direct["required_complete_parent_constructor"] == ledger["required_complete_parent_constructor"]
         and direct["native_contract"] == ledger["contract"]
         and direct["actual_reference_observation"] == ledger["actual_reference"],
         "complete explicit origin/Version contract and actual48 reference provenance")
    before, after = (primitives.functions(raw) for raw in (intermediate, candidate))
    need(len(before) == INTERMEDIATE_FUNCTIONS and len(after) == FUNCTIONS
         and HEADER + b"".join(before.values()) == intermediate
         and HEADER + b"".join(after.values()) == candidate
         and list(after) == list(before) + list(DIRECT_ADDED)
         and {name for name in before if before[name] != after[name]} == set(DIRECT_CHANGED),
         "every whole final source byte, exact four changed intermediate bodies and one new helper")
    restored = dict(after)
    for row in ledger["complete_function_inverses"]:
        body = after[row["function"]]
        need(identity(body) == row["after"], "entire final direct-first function identity")
        for edit in reversed(row["edits"]):
            old, new = edit["before"].encode(), edit["after"].encode()
            need(type(edit["count"]) is int and edit["count"] == 1 and body.count(new) == 1,
                 "one explicit complete direct-first inverse")
            body = body.replace(new, old, 1)
        need(body == before[row["function"]] and identity(body) == row["before"],
             "every byte of each actual intermediate function recovered")
        restored[row["function"]] = body
    for name in DIRECT_ADDED:
        del restored[name]
    restored_raw = HEADER + b"".join(restored.values())
    need(restored_raw == intermediate, "all2439 intermediate source bytes recovered in original order")
    parent_raw = capture(paths["parent"], dict(sha256=PARENT_SHA256))
    p = primitives.functions(parent_raw)
    need(list(after) == list(p) + list(ADDED)
         and {name for name in p if after[name] != p[name]} == set(CHANGED),
         "relative to clone2413: five changed gateways, twenty-seven additions, 2408 unchanged bodies")
    parent_inverse = HEADER + b"".join(
        primitives.rename(after[donor.ALIASES[name]], donor.ALIASES[name], name)
        if name in CHANGED else after[name] for name in p)
    need(parent_inverse == parent_raw
         and identity(parent_inverse) == original["complete_parent_inverse_identity"],
         "every complete clone2413 source byte recovered directly from final2440")
    layout_proof = original["complete_original_clone2413_source_admission"]["complete_original2413_source_admission"]
    common_raw = capture(Path(layout_proof["arguments"]["parent"]), dict(sha256=COMMON_SHA256))
    c = primitives.functions(common_raw)
    donor_inverse = HEADER + b"".join(c[name] if name in RECEIVING_DIFFERENCES else restored[name]
        for name in restored if name not in LAYOUT_ADDED)
    common_inverse = HEADER + b"".join(
        primitives.rename(restored[donor.ALIASES[name]], donor.ALIASES[name], name)
        if name in CHANGED else c[name] if name in RECEIVING_DIFFERENCES else restored[name]
        for name in c)
    need(identity(donor_inverse) == original["donor"]
         and identity(donor_inverse) == original["complete_donor_inverse_identity"]
         and len(primitives.functions(donor_inverse)) == DONOR_FUNCTIONS
         and common_inverse == common_raw
         and identity(common_inverse) == original["complete_common_inverse_identity"],
         "the entire original typed2435 donor and shared capacity2409 source recovered through the full2439 inverse")
    unchanged_typed = [name for name in original["whole_typed_native_functions_unchanged"]
                       if name not in DIRECT_CHANGED]
    need(len(unchanged_typed) == 27 and all(after[name] == before[name] for name in unchanged_typed),
         "all twenty-seven other original typed bodies remain whole-byte identical")
    unchanged_clones = {name: row for name, row in original["repeated_complete_clone_function_inverses"].items()
                        if name not in DIRECT_CHANGED}
    need(len(unchanged_clones) == 9 and all(after[name] == before[name] for name in unchanged_clones),
         "all nine unchanged original whole clones; changed backward remains fully reversible")
    retained = {}
    for name in (*LAYOUT_ADDED, *RECEIVING_DIFFERENCES, *original["retained_complete_native_roots"]):
        need(after[name] == before[name] == p[name],
             "entire receiving clone, layout, public ABI, numeric and ownership body: " + name)
        retained[name] = identity(after[name])
    imported = {}
    for name, fact in original["complete_Owner_import_body_identities"].items():
        need(after[name] == before[name] == p[name] and identity(after[name]) == fact,
             "all nineteen original Owner import bodies remain identical")
        imported[name] = fact
    need(len(imported) == 19 and primitives.external(before) == primitives.external(after),
         "same complete separately compiled Owner unit and no extra external dependency")
    for name, body in after.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "all final native callable ABI bounds")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta",
                  dict(sha256="7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"))
    call_audit = calls.audit(after, calls.functions(rng))
    need(canonical(call_audit) == canonical(direct["complete_native_call_audit"]),
         "all final native calls match the independent complete patch audit")
    family = {name: sorted(set(primitives.direct(body)) & {"ua_family", "tosgd_family"})
              for name, body in after.items()
              if set(primitives.direct(body)) & {"ua_family", "tosgd_family"}}
    selectors = [name for name, body in after.items()
                 if re.search(rb'const\(\) \{"value":4088\}', body)]
    need(not family and not selectors, "stable per-node origin with no session-family selector")
    static = check_sources()
    for path, fact in static["inputs"].items():
        capture(path, fact)
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every complete final and historical source input unchanged")
    required = dict(original["required_same_image_tests"])
    need(required.pop("complete2439_same_image_required") is True,
         "the old intermediate-image requirement is explicitly replaced by final2440")
    for name, value in direct["required_same_image_tests"].items():
        need(name not in required or canonical(required[name]) == canonical(value),
             "every original and new numerical/Owner obligation retained without conflict")
        required[name] = value
    required.update(complete2440_same_image_required=True,
        complete_original2439_populations_required_on_final2440=True,
        complete_direct_first_Version0_and_user_view_first_Version1=True,
        no_intermediate2439_numerical_or_resource_qualification_transferred=True)
    report = dict(original)
    for name in ("whole_typed_native_functions_unchanged", "repeated_complete_clone_function_inverses",
                 "complete_original_typed11_helpers10_clones5_fallbacks_preserved",
                 "complete_direct_dependencies", "native_contract"):
        report["intermediate2439_" + name] = report.pop(name)
    report.update(schema="heptatorch.nested-options-int32-public-ad-typed-triangle.source.v2",
        status="PASS_COMPLETE2440_TYPED_TRIANGLE_SOURCE_INVERSES",
        functions=FUNCTIONS, source=identity(candidate), source_sha256=identity(candidate)["sha256"],
        arguments={name: str(path) for name, path in paths.items()},
        intermediate=identity(intermediate), intermediate_functions=INTERMEDIATE_FUNCTIONS,
        complete_intermediate2439_source_admission=original,
        complete_direct_first_source_admission=direct,
        complete_intermediate2439_constructor_reexecuted=True,
        complete_intermediate2439_inverse=True, complete_intermediate2439_inverse_identity=identity(restored_raw),
        complete_parent_inverse=True, complete_parent_inverse_identity=identity(parent_inverse),
        complete_donor_inverse=True, complete_donor_inverse_identity=identity(donor_inverse),
        complete_common_inverse=True, complete_common_inverse_identity=identity(common_inverse),
        changed_parent_functions=list(CHANGED), added_functions=list(ADDED), unchanged_parent_functions=2408,
        changed_intermediate2439_functions=list(DIRECT_CHANGED),
        added_to_intermediate2439_functions=list(DIRECT_ADDED), unchanged_intermediate2439_functions=2435,
        final_unchanged_original_typed_native_functions=unchanged_typed,
        final_unchanged_original_complete_clone_inverses=unchanged_clones,
        complete_direct_first_function_inverses=direct["complete_function_inverses"],
        complete_original_backward_regions=direct["complete_original_backward_regions"],
        complete_original_vjp_scatter_tail=direct["complete_original_vjp_scatter_tail"],
        complete_original_view_first_binding_scatter_and_IEEE_regions_preserved=True,
        retained_complete_native_roots=retained, complete_Owner_import_body_identities=imported,
        complete_final_direct_first_dependencies=direct["complete_direct_dependencies"],
        complete_call_audit=call_audit, complete_static_preflight=static,
        native_contract=direct["native_contract"],
        direct_noncontiguous_leaf_implementation_still_missing=True,
        no_separate2439_cold_build_required=True,
        selector_census=dict(functions=FUNCTIONS, family_callees=family, selector_offset_functions=selectors),
        required_same_image_tests=required, inputs=inputs,
        source_only=True, native_built=False, native_executed=False, actual_Torch_executed=False,
        old_image_evidence_transferred=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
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
