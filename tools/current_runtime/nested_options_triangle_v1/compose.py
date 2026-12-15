#!/usr/bin/env python3
"""Add the complete frozen no-gradient triangular entry to exact nested Int32-2360."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = ROOT / "tools/current_runtime"
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTIONS = 2366
PARENT_FUNCTIONS = 2360
PREFIX = "hianestedtriangle"
ARGUMENTS = ("parent", "parent_admission")
OPCODE = 60010
NAMES = tuple("rankn_triangle60010_" + name for name in
              ("mask", "fill", "tensor", "command", "emit_response"))
FALLBACK = "rankn_triangle60010_previous_command"
MODULES = {
    "nested_options_int32_v1/compose.py": "03fa81c17018a678b9f4b744b2a52c9fbeeb91911ab9c3bf106356e815985a50",
    "rankn_triangle_v1/compose.py": "db4c729d9cfd9056f189e9a136797ad77358d73c611b6246c5fa27f8acbe0325",
    "rankn_triangle_v1/kernels.hepta": "29fa8513795710ce3c2b01157a861e3bfff40a53b923b280c1feafd4099735a0",
    "dual_autograd_v1/compose.py": "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3",
    "typed_owned_sgd_v1/compose.py": "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4",
    "rankn_roll_actual_v1/compose.py": "2d6264f5215be3e798de296d513810ed1d6bfdda10231f8b4e3b310b4dac2d43",
    "integrated_is_set_to1317_v1/rng03.hepta": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
}
FROZEN_FORWARD = dict(bytes=7102498,
    sha256="b7e8290af670f764eadc12eb4359f164e88edb7b1e4eedce4bd90d1809e3f611")
DIRECT_HELPERS = {
    "alloc", "dptr", "dtype_width", "getr", "getw", "putw",
    "rankn_checked_broadcast_shape", "rankn_checked_linear_offset",
    "rankn_clone_common_available", "rankn_created_result", "rankn_descriptor_valid",
    "rankn_flip_rawbool_store", "rankn_i64_binary_count", "rankn_i64_binary_strides",
    "rankn_make_descriptor", "rankn_repeat226_lookup", "rankn_shape_base", "rankn_stride_base",
    "tensor_dtype", "terror", "typed_load",
}
POLICY_ROOTS = (
    "rankn_repeat226_lookup", "rankn_views_admit", "tmv_previous_views_admit",
    "rankn_descriptor_valid", "tosgd_previous_descriptor_valid",
    "u1542_rankn_adview_base_valid", "u1542_rankn_adview_public_state_valid",
)


def need(ok, reason):
    if not ok:
        raise ValueError("nested triangular complete source: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "ordinary complete single-link source")
    raw = path.read_bytes()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    after = path.lstat()
    need(all(getattr(before, key) == getattr(after, key) for key in fields)
         and len(raw) == before.st_size, "complete stable source input")
    return raw


def load(path, label):
    spec = importlib.util.spec_from_file_location(label, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def compose(parent, parent_admission):
    paths = {name: Path(path).resolve(strict=True)
             for name, path in zip(ARGUMENTS, (parent, parent_admission))}
    inputs = {}

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == expected[key] for key in expected),
             "whole fixed input " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "whole input identity remains stable")
        return raw

    for relative, pin in MODULES.items():
        capture(CURRENT / relative, dict(sha256=pin))
    recipient = load(CURRENT / "nested_options_int32_v1/compose.py", "triangle_complete2360_receiver")
    frozen = load(CURRENT / "rankn_triangle_v1/compose.py", "triangle_complete_frozen_forward")
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "triangle_complete_hia_primitives")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "triangle_complete_ssa_checker")
    calls = load(CURRENT / "rankn_roll_actual_v1/compose.py", "triangle_complete_native_call_audit")
    parent_raw = capture(paths["parent"])
    parent_proof = json.loads(capture(paths["parent_admission"]))
    need(parent_proof["schema"] == "heptatorch.nested-options-int32.source.v1"
         and parent_proof["status"] == "PASS_COMPLETE_NESTED_OPTIONS_INT32_SOURCE_INVERSES"
         and parent_proof["functions"] == PARENT_FUNCTIONS and parent_proof["prefix"] == "hianestedint32"
         and parent_proof["source"] == identity(parent_raw),
         "one exact complete final2360 receiver")
    reproduced, reproduced_proof = recipient.compose(
        *(Path(parent_proof["arguments"][name]) for name in recipient.ARGUMENTS))
    need(reproduced == parent_raw and reproduced_proof == parent_proof
         and parent_proof["complete_final_fill_parent_inverse"]
         and parent_proof["complete_final_fill_to_original2345_source_inverse"]
         and parent_proof["all_complete_receiving_and_donor_admissions_reexecuted"],
         "every complete final fill/dataflow/factory/dual/training ancestor inverse reexecuted")
    for path, fact in parent_proof["inputs"].items():
        capture(path, fact)

    source_arguments = parent_proof["arguments"]
    owned = capture(source_arguments["owned"], parent_proof["owned"])
    donor = capture(source_arguments["donor"], parent_proof["isolated_int32_donor"])
    common_triangle = capture(source_arguments["triangle_base"], parent_proof["triangle_base"])
    integrated_triangle = capture(source_arguments["triangle"], parent_proof["independent_triangle_donor"])
    common_proof = json.loads(capture(source_arguments["triangle_base_admission"]))
    need(common_proof["source"] == identity(common_triangle)
         and common_proof["complete_parent_inverse"] and common_proof["complete_original_triangle_inverse"]
         and common_proof["triangle_transitive_dependencies_count"] == 202
         and len(common_proof["triangle_transitive_dependencies"]) == 202,
         "complete original2269-to2275-to2305 source and full202 helper population")
    frozen_source, frozen_proof = frozen.compose(Path(source_arguments["owned"]))
    need(identity(frozen_source) == FROZEN_FORWARD and frozen_proof["functions"] == 2275
         and frozen_proof["complete_parent_inverse"] and frozen_proof["parent"] == identity(owned),
         "complete actual original forward source and its exact original2269 inverse")
    for path, fact in frozen_proof["inputs"].items():
        capture(path, fact)

    before = primitives.functions(parent_raw)
    isolated = primitives.functions(donor)
    original_owned = primitives.functions(owned)
    original_forward = primitives.functions(frozen_source)
    common = primitives.functions(common_triangle)
    integrated = primitives.functions(integrated_triangle)
    need(tuple(map(len, (before, isolated, original_owned, original_forward, common, integrated))) ==
         (2360, 2323, 2269, 2275, 2305, 2322), "all complete independent source populations")
    kernels = capture(CURRENT / "rankn_triangle_v1/kernels.hepta")
    added = primitives.functions(kernels)
    need(tuple(added) == NAMES == tuple(frozen.NAMES)
         and b"".join(added.values()) == kernels and frozen.FALLBACK == FALLBACK
         and frozen.OPCODE == OPCODE, "entire five-function native donor without hidden source")
    need(not (set(NAMES) | {FALLBACK}) & set(before), "all six added function names are vacant")
    for name, body in added.items():
        need(body == original_forward[name] == common[name] == isolated[name] == integrated[name],
             "whole original triangular implementation retained across every admitted donor")
    dispatch = {name: body for name, body in before.items()
                if "command" in name or "dispatch" in name or name == "entry"}
    collisions = [name for name, body in dispatch.items()
                  if re.search(rb'"value"\s*:\s*60010\b', body)]
    need(not collisions, "60010 is vacant in the entire receiving dispatcher census")

    previous = primitives.rename(before["command"], "command", FALLBACK)
    suffix = kernels + previous
    candidate = primitives.once(parent_raw, before["command"], frozen.DISPATCH) + suffix
    after = primitives.functions(candidate)
    need(len(after) == FUNCTIONS and set(after) == set(before) | set(NAMES) | {FALLBACK},
         "exact2366 function census with only five original bodies and one whole fallback")
    need({name for name in before if before[name] != after[name]} == {"command"}
         and all(after[name] == body for name, body in added.items()),
         "all2359 inherited non-router functions and all five donated kernels remain byte-identical")
    need(after[FALLBACK] == previous and
         primitives.rename(after[FALLBACK], FALLBACK, "command") == before["command"],
         "whole actual2360 dispatcher retained as the new fallthrough")
    need(candidate.endswith(suffix), "exact full appended source extent")
    recovered = primitives.once(candidate[:-len(suffix)], frozen.DISPATCH,
        primitives.rename(after[FALLBACK], FALLBACK, "command"))
    need(recovered == parent_raw, "every emitted2366 source byte inverses to the exact2360 parent")
    original_alias = primitives.rename(original_owned["command"], "command", FALLBACK)
    reconstructed_donor = primitives.once(owned, original_owned["command"], frozen.DISPATCH)
    reconstructed_donor += b"".join(after[name] for name in NAMES) + original_alias
    need(reconstructed_donor == frozen_source,
         "the final image's complete numerical contribution reconstructs the entire original2275 donor")
    donor_inverse = primitives.once(reconstructed_donor[:-len(kernels + original_alias)],
        frozen.DISPATCH, original_owned["command"])
    need(donor_inverse == owned, "entire original donor inverse remains independently reproduced")

    direct = {name for body in added.values() for name in primitives.direct(body)} - set(added)
    need(direct == DIRECT_HELPERS and len(direct) == 21,
         "all twenty-one exact native direct dependencies enumerated")
    direct_proofs = {}
    for name in sorted(direct):
        need(name in before and name in isolated and
             before[name] == isolated[name] == after[name],
             "whole current direct helper equals the complete admitted Int32 donor: " + name)
        need(primitives.abi(before[name]) == primitives.abi(original_owned[name]),
             "every original forward direct callable ABI remains exact")
        direct_proofs[name] = dict(receiving=identity(before[name]), original2323=identity(isolated[name]),
            original2269=identity(original_owned[name]), abi=primitives.abi(before[name]),
            whole_current_and2323_body_identical=True,
            original2269_body_identical=before[name] == original_owned[name])
    closures, differences, inherited = {}, {}, set()
    for root in NAMES:
        closure = primitives.closure(after, root)
        shared = [name for name in closure["functions"] if name in before]
        inherited.update(shared)
        closures[root] = dict(functions=closure["functions"], external=closure["external"],
            receiving_bodies={name: identity(before[name]) for name in shared})
    for name in sorted(inherited):
        current = before[name]
        proof = dict(receiving=identity(current), abi=primitives.abi(current),
            receiving_body_unchanged=after[name] == current,
            full_receiving_source_and_all_ancestor_inverses_reexecuted=True)
        for label, bodies in (("original2269", original_owned), ("original2323", isolated)):
            if name in bodies:
                need(primitives.abi(bodies[name]) == primitives.abi(current),
                     "complete transitive same-name callable ABI: " + name)
                proof[label] = identity(bodies[name])
                proof[label + "_body_identical"] = bodies[name] == current
        if any(proof.get(label + "_body_identical") is not True
               for label in ("original2269", "original2323")):
            differences[name] = proof
    policy = {}
    for name in POLICY_ROOTS:
        need(name in before and name in isolated and after[name] == before[name],
             "whole current admission and ownership policy retained: " + name)
        policy[name] = dict(receiving=identity(before[name]), original2323=identity(isolated[name]),
            receiving_callees=primitives.direct(before[name]),
            donor_callees=primitives.direct(isolated[name]),
            body_identical=before[name] == isolated[name])
    original_dependencies = common_proof["triangle_transitive_dependencies"]
    for name, fact in original_dependencies.items():
        need(name in original_owned and identity(original_owned[name]) == fact,
             "every whole original202 dependency remains bound to its actual ancestor")
    families = {name: sorted(set(primitives.direct(body)) & {"ua_family", "tosgd_family"})
                for name, body in after.items()
                if set(primitives.direct(body)) & {"ua_family", "tosgd_family"}}
    offsets = [name for name, body in after.items()
               if re.search(rb'const\(\) \{"value":4088\}', body)]
    need(not families and not offsets and
         not any(name.startswith(("ua_", "ua2019_", "ua2071_", "ua2077_")) for name in after),
         "complete successor retains current per-node dispatch without a session selector")
    need(not any(name.startswith("triangle60011_") for name in after)
         and {name for name in after if name.startswith("rankn_triidx60012_")} ==
             {"rankn_triidx60012_lower_count", "rankn_triidx60012_count"},
         "no unimplemented public I64 index or triangular-autograd entry is imported")
    need(primitives.external(after) == primitives.external(before), "no added external native dependency")
    for name, body in after.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "complete native function argument bound")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta")
    call_audit = calls.audit(after, calls.functions(rng))
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every complete source and constructor unchanged")

    report = dict(schema="heptatorch.nested-options-triangle.source.v1",
        status="PASS_COMPLETE_NESTED_OPTIONS_TRIANGLE_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(candidate),
        source_sha256=identity(candidate)["sha256"], arguments={name: str(path) for name, path in paths.items()},
        parent=identity(parent_raw), parent_functions=PARENT_FUNCTIONS,
        complete_parent_inverse=True, complete_original_forward2275_inverse=True,
        complete_current_and_original_donor_sources_reexecuted=True,
        entire_original2360_admission=identity(read(paths["parent_admission"])),
        original2269=identity(owned), original2275=identity(frozen_source),
        original2305=identity(common_triangle), original2323=identity(donor),
        original_integrated2322=identity(integrated_triangle),
        added_functions=[*NAMES, FALLBACK], changed_parent_functions=["command"],
        unchanged_parent_functions=2359, unchanged_complete_triangular_kernels=list(NAMES),
        complete_current_dispatch_fallthrough_retained=True,
        all_existing_training_nested_AD_logical_Int32_fill_owner_release_bodies_unchanged=True,
        complete_direct_helper_identities=direct_proofs,
        complete_transitive_helper_closures=closures,
        explicit_receiving_dependency_differences=differences,
        complete_original202_dependency_inventory=original_dependencies,
        original202_dependencies_claimed_unchanged_in_current_image=False,
        exact_receiving_policy_roots=policy,
        receiver_differences_bound_by_entire_exact_parent_recomposition=True,
        no_session_family_selector=True,
        selector_census=dict(functions=FUNCTIONS, family_callees=families, selector_offset_functions=offsets),
        inherited_dispatch_bodies_scanned=len(dispatch), inherited_opcode_collisions=collisions,
        opcode=60010, protocol_version=1, actions={"1": "tril", "2": "triu"},
        dtype_ids=[0, 1, 2, 4, 5, 6], rank_bounds=[2, 64],
        signed_diagonal_bits=64, no_gradient_only=True,
        triangular_autograd_imported=False, public_I64_indices_imported=False,
        native_triangle_imported_functions=5, native_triangle_router_aliases=1,
        native_triangle_changed_existing_functions=1,
        complete_call_audit=call_audit, inputs=inputs,
        required_same_image_tests=dict(original_forward_cases=4944, original_forward_physical_replay=True,
            original_allocation_sessions=12, original_allocation_physical_replay=True,
            original_forward_autograd_refusals=24, original_full_parent_regressions=True),
        source_only=True, native_built=False, native_executed=False, actual_Torch_executed=False,
        finite_forward_populations_executed_on_this_image=False,
        old_image_evidence_transferred=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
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
    need(read(args.output / "aggregate.hepta") == source, "entire emitted HIA source readback")
    print(json.dumps({name: report[name] for name in ("status", "functions", "source")}, sort_keys=True))


if __name__ == "__main__":
    main()
