#!/usr/bin/env python3
"""Compose the complete binary2375 and triangular-AD2380 siblings over their identical2371 source."""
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
FUNCTIONS = 2384
COMMON_FUNCTIONS = 2371
PREFIX = "hianestedbinarytrianglead"
ARGUMENTS = ("binary_parent", "binary_admission", "ad_parent", "ad_admission")
BINARY_ADDED = ("rankn_int32_binary_combine", "rankn_int32_binary_fill",
                "rankn_int32_binary_tensor", "rankn_int32_binary_dispatch")
BINARY_CHANGED = ("rankn_i64_default_command",)
AD_KERNELS = tuple("triangle60011_" + name for name in
                   ("tensor", "backward", "context_valid", "command", "emit_response"))
AD_WRAPPED = ("command", "partial_apply_node", "gradient_direct", "partial_check_node")
AD_ALIASES = tuple("triangle60011_previous_" + name for name in AD_WRAPPED)
AD_CHANGED = (*AD_WRAPPED, "scalar_previous_incoming_mark_preserve_targets",
              "expm1_previous_incoming_describe")
MODULES = {
    "nested_options_int32_binary_v1/compose.py": "be480bdd21eb11c04a131c1d08b5796968f632eabbeaf32b36ca3a0f17cbca60",
    "nested_options_triangle_ad_v1/compose.py": "714828743ddfd7fc1822f1ff7ee75a1cfa25ed1a4e5d022c4f124bcc7f83c506",
    "rankn_int32_binary_v1/patch.py": "68f7847b6407f3e3e5e3a53536956fb50afbaaae40a072d8e6725d23dde3a225",
    "dual_autograd_v1/compose.py": "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3",
    "typed_owned_sgd_v1/compose.py": "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4",
    "rankn_roll_actual_v1/compose.py": "2d6264f5215be3e798de296d513810ed1d6bfdda10231f8b4e3b310b4dac2d43",
    "integrated_is_set_to1317_v1/rng03.hepta": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
}


def need(ok, reason):
    if not ok:
        raise ValueError("complete binary and triangular AD composition: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary complete single-link source")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and
         all(getattr(before, name) == getattr(after, name) for name in fields),
         "complete stable source input")
    return raw


def load(path, label):
    raw = read(path)
    spec = importlib.util.spec_from_file_location(label, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(read(path) == raw, "whole imported source remains unchanged")
    return value


def capturing():
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "complete fixed source " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "all repeated complete inputs unchanged")
        return raw
    return inputs, capture


def modules(capture):
    for relative, pin in MODULES.items():
        capture(CURRENT / relative, dict(sha256=pin))
    binary = load(CURRENT / "nested_options_int32_binary_v1/compose.py", "union2384_complete_binary2375")
    ad = load(CURRENT / "nested_options_triangle_ad_v1/compose.py", "union2384_complete_triangleAD2380")
    patch = load(CURRENT / "rankn_int32_binary_v1/patch.py", "union2384_frozen_binary_native_patch")
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "union2384_complete_native_functions")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "union2384_complete_ssa_validation")
    calls = load(CURRENT / "rankn_roll_actual_v1/compose.py", "union2384_complete_call_audit")
    need(binary.FUNCTIONS == 2375 and binary.PARENT_FUNCTIONS == 2371
         and ad.FUNCTIONS == 2380 and ad.PARENT_FUNCTIONS == 2371
         and patch.PARENTS == (2371,) and patch.ADDED == BINARY_ADDED
         and patch.CHANGED == BINARY_CHANGED
         and ad.NAMES == AD_KERNELS and ad.WRAPPED == AD_WRAPPED,
         "both unmodified complete sibling contracts retain their original2371 admission")
    return binary, ad, patch, primitives, parser, calls


def check_sources():
    inputs, capture = capturing()
    binary, ad, patch, primitives, parser, calls = modules(capture)
    binary_static = patch.check_sources()
    ad_static = ad.check_sources()
    need(binary_static["status"] == "PASS_COMPLETE_INT32_BINARY_SOURCE_INVERSES"
         and binary_static["whole_original_function_inverses"] == 4
         and binary_static["existing_four_byte_helper_inverses"] == 3
         and binary_static["fixed_parent_helpers"] == 33
         and binary_static["rejected_source_control_count"] == 7
         and binary_static["prior_unary_source_control_count"] == 7,
         "every original binary and unary source inverse and corruption control")
    need(ad_static["status"] == "PASS_COMPLETE_ORIGINAL_TRIANGLE_AD_SOURCE_CONTROLS"
         and ad_static["frozen_native_functions"] == 5
         and ad_static["frozen_dispatchers"] == 4 and ad_static["literal_graph_hooks"] == 2
         and ad_static["frozen_direct_helpers"] == 20
         and ad_static["rejected_source_control_count"] == 8
         and ad_static["original_functions_and_dispatchers_byte_identical"],
         "every original triangular graph kernel, wrapper, hook and corruption control")
    need(not set(BINARY_ADDED) & set((*AD_KERNELS, *AD_ALIASES))
         and not set(BINARY_CHANGED) & set(AD_CHANGED)
         and len(set((*BINARY_ADDED, *AD_KERNELS, *AD_ALIASES))) == 13
         and len(set((*BINARY_CHANGED, *AD_CHANGED))) == 7,
         "all thirteen new names and seven changed common names are explicitly disjoint")
    for proof in (binary_static, ad_static):
        need(not proof["native_executed"] and not proof["actual_Torch_executed"],
             "static parent source checks do not execute a native image or reference")
        for path, fact in proof["inputs"].items():
            capture(path, fact)
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete source checks preserve inputs")
    return dict(schema="heptatorch.nested-binary-triangle-ad.static-source.v1",
        status="PASS_COMPLETE_BINARY_AND_TRIANGLE_AD_SOURCE_CONTROLS",
        binary_static=binary_static, triangle_ad_static=ad_static,
        binary_added_functions=4, triangle_ad_added_functions=9,
        total_added_functions=13, total_changed_common_functions=7,
        declared_function_names_disjoint=True, original_binary_parent_admission_unchanged=True,
        original_triangle_AD_parent_admission_unchanged=True,
        complete_actual_parent_reconstruction_required=True, inputs=inputs,
        source_only=True, native_executed=False, actual_Torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)


def merge_sources(common_raw, binary_raw, ad_raw, primitives):
    common, binary, ad = map(primitives.functions, (common_raw, binary_raw, ad_raw))
    need(tuple(map(len, (common, binary, ad))) == (2371, 2375, 2380)
         and all(HEADER + b"".join(parsed.values()) == raw
                 for parsed, raw in ((common, common_raw), (binary, binary_raw), (ad, ad_raw))),
         "three complete ordered sources with no unparsed or omitted bytes")
    need(tuple(binary) == (*common, *BINARY_ADDED)
         and tuple(ad) == (*common, *AD_KERNELS, *AD_ALIASES),
         "the exact complete function order of both independently admitted siblings")
    binary_changed = {name for name in common if binary[name] != common[name]}
    ad_changed = {name for name in common if ad[name] != common[name]}
    need(binary_changed == set(BINARY_CHANGED) and ad_changed == set(AD_CHANGED)
         and not binary_changed & ad_changed,
         "all actual common-body changes equal the seven disjoint declared changes")
    for name in (*BINARY_CHANGED, *AD_CHANGED):
        need(primitives.abi(common[name]) == primitives.abi(binary[name]) == primitives.abi(ad[name]),
             "all complete shared callable ABIs remain unchanged")
    candidate = ad_raw
    for name in BINARY_CHANGED:
        need(ad[name] == common[name], "complete AD sibling retains the original binary command")
        candidate = primitives.once(candidate, ad[name], binary[name])
    binary_suffix = b"".join(binary[name] for name in BINARY_ADDED)
    candidate += binary_suffix
    after = primitives.functions(candidate)
    need(tuple(after) == (*ad, *BINARY_ADDED) and len(after) == FUNCTIONS
         and HEADER + b"".join(after.values()) == candidate,
         "the complete2384 ordered source retains every byte of every chosen body")
    selected = {}
    for name in after:
        origin = "binary2375" if name in (*BINARY_ADDED, *BINARY_CHANGED) else "triangleAD2380"
        expected = binary[name] if origin == "binary2375" else ad[name]
        need(after[name] == expected, "whole selected original sibling function: " + name)
        selected[name] = dict(origin=origin, **identity(expected))
    need(candidate.endswith(binary_suffix), "all four exact original binary functions appended")
    recovered_ad = candidate[:-len(binary_suffix)]
    for name in reversed(BINARY_CHANGED):
        recovered_ad = primitives.once(recovered_ad, binary[name], common[name])
    need(recovered_ad == ad_raw, "entire2384 source restores every byte of the complete2380 sibling")
    recovered_binary = HEADER + b"".join(
        common[name] if name in AD_CHANGED else after[name] for name in binary)
    need(recovered_binary == binary_raw,
         "final bodies and six original graph-hook inverses restore the whole2375 sibling")
    recovered_common = HEADER + b"".join(
        common[name] if name in (*BINARY_CHANGED, *AD_CHANGED) else after[name] for name in common)
    need(recovered_common == common_raw,
         "all seven whole-function inverses restore every byte of the identical2371 ancestor")
    unchanged = {name for name in common if after[name] == common[name]}
    need(len(unchanged) == 2364
         and set(common) - unchanged == set((*BINARY_CHANGED, *AD_CHANGED)),
         "exactly2364 entire common functions remain unchanged")
    return candidate, dict(common=identity(common_raw), binary2375=identity(binary_raw),
        triangleAD2380=identity(ad_raw), source=identity(candidate),
        common_functions=2371, binary_parent_functions=2375, ad_parent_functions=2380,
        functions=FUNCTIONS, added_functions=[*AD_KERNELS, *AD_ALIASES, *BINARY_ADDED],
        changed_common_functions=[*AD_CHANGED, *BINARY_CHANGED],
        unchanged_common_functions=2364, complete_selected_function_bodies=selected,
        complete_binary2375_inverse=True, complete_triangleAD2380_inverse=True,
        complete_common2371_inverse=True, complete_both_sibling_function_orders_preserved_in_inverses=True)


def compose(binary_parent, binary_admission, ad_parent, ad_admission):
    paths = {name: Path(value).resolve(strict=True) for name, value in
             zip(ARGUMENTS, (binary_parent, binary_admission, ad_parent, ad_admission))}
    inputs, capture = capturing()
    binary_module, ad_module, patch, primitives, parser, calls = modules(capture)
    parent_records = {}
    for label, module, source_arg, proof_arg, count, schema, status, prefix in (
        ("binary2375", binary_module, "binary_parent", "binary_admission", 2375,
         "heptatorch.nested-options-int32-binary.source.v1",
         "PASS_COMPLETE_NESTED_OPTIONS_INT32_BINARY_SOURCE_INVERSES", "hianestedint32binary"),
        ("triangleAD2380", ad_module, "ad_parent", "ad_admission", 2380,
         "heptatorch.nested-options-triangle-ad.source.v1",
         "PASS_COMPLETE_NESTED_OPTIONS_TRIANGLE_AD_SOURCE_INVERSES", "hianestedtrianglead"),
    ):
        raw = capture(paths[source_arg])
        proof_raw = capture(paths[proof_arg])
        proof = json.loads(proof_raw)
        need(proof["schema"] == schema and proof["status"] == status
             and proof["functions"] == count and proof["prefix"] == prefix
             and proof["parent_functions"] == 2371 and proof["source"] == identity(raw)
             and proof["complete_parent_inverse"]
             and proof["entire_original2371_and_all_ancestor_admissions_reexecuted"]
             and proof["source_only"] and not proof["native_built"] and not proof["native_executed"]
             and not proof["actual_Torch_executed"] and not proof["runtime_qualified"],
             "one complete independently admitted unqualified sibling: " + label)
        reproduced, repeated = module.compose(*(Path(proof["arguments"][name]) for name in module.ARGUMENTS))
        need(reproduced == raw and repeated == proof,
             "entire sibling source and all complete original ancestry reexecuted: " + label)
        common_source = capture(proof["arguments"]["parent"], proof["parent"])
        common_proof = capture(proof["arguments"]["parent_admission"], proof["parent_admission"])
        for path, fact in proof["inputs"].items():
            capture(path, fact)
        parent_records[label] = dict(raw=raw, proof=proof, proof_identity=identity(proof_raw),
                                    common_raw=common_source, common_proof=common_proof)
    binary_record, ad_record = parent_records["binary2375"], parent_records["triangleAD2380"]
    need(binary_record["common_raw"] == ad_record["common_raw"]
         and binary_record["common_proof"] == ad_record["common_proof"],
         "both complete siblings derive from the exact same source and full2371 admission")
    common_raw = binary_record["common_raw"]
    candidate, inverse = merge_sources(common_raw, binary_record["raw"], ad_record["raw"], primitives)
    common, after = primitives.functions(common_raw), primitives.functions(candidate)
    binary_proof, ad_proof = binary_record["proof"], ad_record["proof"]
    need(binary_proof["old_I64_binary_implementation_unchanged"]
         and binary_proof["all_prior_unary_bodies_and_command_unchanged"]
         and ad_proof["complete_original2314_reconstruction_from_final_functions"]
         and ad_proof["complete_original2314_to2305_inverse"]
         and ad_proof["complete_original2322_integrated_donor_reexecuted"]
         and ad_proof["entire_original60010_forward_unchanged"]
         and ad_proof["no_session_family_selector"],
         "all complete original binary, original2314/2322 and current graph ancestry predicates retained")
    for name in (*AD_KERNELS, *AD_ALIASES, *AD_CHANGED):
        need(after[name] == primitives.functions(ad_record["raw"])[name],
             "every complete original AD kernel, saved current fallback and graph hook retained")
    for name, row in ad_proof["exact_current_dual_and_lifetime_policy_roots"].items():
        need(identity(after[name]) == row["current"] and after[name] == common[name],
             "whole current dual, shared-gradient and lifetime policy unchanged")
    need(primitives.external(after) == primitives.external(common),
         "no new external runtime dependency after sibling composition")
    for name, body in after.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "every complete emitted callable ABI bounded")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta")
    call_audit = calls.audit(after, calls.functions(rng))
    closures = {}
    changed = set((*BINARY_CHANGED, *AD_CHANGED))
    for root in (*BINARY_ADDED, *AD_KERNELS, *BINARY_CHANGED, *AD_CHANGED):
        closure = primitives.closure(after, root)
        closures[root] = dict(functions=closure["functions"], external=closure["external"],
            complete_body_identities={name: identity(after[name]) for name in closure["functions"]},
            changed_common_functions=sorted(changed & set(closure["functions"])),
            common_body_differences={name: dict(common=identity(common[name]), current=identity(after[name]),
                                                abi=primitives.abi(after[name]))
                                     for name in closure["functions"]
                                     if name in common and common[name] != after[name]})
    families = {name: sorted(set(primitives.direct(body)) & {"ua_family", "tosgd_family"})
                for name, body in after.items()
                if set(primitives.direct(body)) & {"ua_family", "tosgd_family"}}
    offsets = [name for name, body in after.items()
               if re.search(rb'const\(\) \{"value":4088\}', body)]
    need(not families and not offsets
         and not any(name.startswith(("ua_", "ua2019_", "ua2071_", "ua2077_")) for name in after),
         "the complete combined image retains per-node dispatch without a session-family selector")
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every entire parent, constructor and original dependency unchanged")
    report = dict(schema="heptatorch.nested-options-binary-triangle-ad.source.v1",
        status="PASS_COMPLETE_NESTED_OPTIONS_BINARY_TRIANGLE_AD_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(candidate),
        source_sha256=identity(candidate)["sha256"],
        arguments={name: str(path) for name, path in paths.items()},
        common=identity(common_raw), common_functions=2371,
        binary_parent=identity(binary_record["raw"]), binary_parent_functions=2375,
        ad_parent=identity(ad_record["raw"]), ad_parent_functions=2380,
        binary_admission=binary_record["proof_identity"], ad_admission=ad_record["proof_identity"],
        complete_binary_parent_admission=binary_proof, complete_ad_parent_admission=ad_proof,
        complete_sibling_source_inverses=inverse,
        complete_binary2375_inverse=True, complete_triangleAD2380_inverse=True,
        complete_common2371_inverse=True, complete_both_sibling_ancestries_reexecuted=True,
        common_source_and_admission_byte_identical=True,
        added_functions=inverse["added_functions"], changed_common_functions=inverse["changed_common_functions"],
        unchanged_common_functions=2364, complete_selected_function_bodies=inverse["complete_selected_function_bodies"],
        complete_call_audit=call_audit, complete_interacting_call_closures=closures,
        no_session_family_selector=True, selector_census=dict(functions=FUNCTIONS, family_callees=families,
                                                             selector_offset_functions=offsets),
        binary=dict(opcode=150, version=1, actions={"1":"add", "2":"sub", "3":"mul"},
                    dtype_id=7, dtype_width=4, geometry_width=8, rank_bounds=[0,64],
                    same_dtype_no_gradient_only=True, imported_functions=4, changed_existing_functions=1),
        triangle_AD=dict(opcode=60011, graph_code=60011, version=1, dtype_id=0, dtype="float32",
                         rank_bounds=[2,4], signed_diagonal_bits=64, original_gradient_entry=57,
                         imported_kernels=5, fallback_aliases=4, changed_existing_functions=6,
                         higher_order_graph=False),
        required_same_image_tests=dict(binary_Int32_input_pairs=2559, binary_original_I64_input_pairs=2559,
            binary_total_matrix_calls=15354, complete_binary_physical_replays=True,
            original_binary_geometry_and56MiB_resource_gates=True,
            original_triangular_AD906_and_complete_physical_replay=True,
            original_AD_resource_recovery_and_saved_gradient_corruption=True,
            original_forward4944_and_resource12=True, original_backward_driven_training48=True,
            original_all86_parent_stages=True, mixed_generic57_and_typed217_221_requires_independent_tests=True),
        inputs=inputs, source_only=True, native_built=False, native_executed=False,
        actual_Torch_executed=False, finite_populations_executed_on_this_image=False,
        mixed_operation_graphs_qualified=False, Int32_autograd_qualified=False,
        old_image_evidence_transferred=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
    return candidate, report


def main():
    need(__debug__, "all complete source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in (*ARGUMENTS, "output"):
        parser.add_argument("--" + name.replace("_", "-"), type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(*(getattr(args, name) for name in ARGUMENTS))
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    need(read(args.output / "aggregate.hepta") == source, "complete emitted source readback")
    print(json.dumps({key: report[key] for key in ("status", "functions", "source")}, sort_keys=True))


if __name__ == "__main__":
    main()
