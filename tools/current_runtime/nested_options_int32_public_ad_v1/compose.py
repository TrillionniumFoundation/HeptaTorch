#!/usr/bin/env python3
"""Combine complete2405 Int32 kernels/views with the original explicit F32 public ADv2 donor."""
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
FUNCTIONS = 2409
PARENT_FUNCTIONS = 2405
DONOR_FUNCTIONS = 2388
COMMON_FUNCTIONS = 2384
PREFIX = "hianestedint32publicad"
ARGUMENTS = ("parent", "parent_admission", "ad_parent", "ad_admission")
ADDED = ("f32_public_ad_v2_select", "f32_public_ad_v2_command",
         "f32_public_ad_v2_emit_response", "f32_public_ad_v2_previous_command")
PARENT_CHANGED = {"command"}
DONOR_CHANGED = {"rankn_triangle60010_command", "rankn_expand225_command",
                 "f32_public_ad_v2_previous_command"}
COMMON_CHANGED = {"command", "rankn_triangle60010_command", "rankn_expand225_command"}
MODULES = {
    "nested_options_int32_expand_v1/compose.py": "f52c346c37f70bef1602e00c263f5db32d83be8e83682cf3e18fffec8b4ccda0",
    "f32_public_autograd_v2/compose.py": "fdfb37ed4e2df68f020c1d5ccb99ebc2d6386b5ad9df7776e1536ac6676b6985",
    "rankn_int32_expand_v1/patch.py": "cf012b17e90012abc888716ef2c69f7eec429e49dee2efaf8914797a9e6bb5f0",
    "dual_autograd_v1/compose.py": "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3",
    "typed_owned_sgd_v1/compose.py": "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4",
    "rankn_roll_actual_v1/compose.py": "2d6264f5215be3e798de296d513810ed1d6bfdda10231f8b4e3b310b4dac2d43",
    "integrated_is_set_to1317_v1/rng03.hepta": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
}


def need(ok, reason):
    if not ok:
        raise ValueError("complete Int32 and F32 public AD2409: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary complete single-link input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and
         all(getattr(before, name) == getattr(after, name) for name in fields),
         "complete input stable throughout read")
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
             "whole fixed source or admission: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "whole repeated source unchanged")
        return raw
    return inputs, capture


def modules(capture):
    for relative, pin in MODULES.items():
        capture(CURRENT / relative, dict(sha256=pin))
    parent = load(CURRENT / "nested_options_int32_expand_v1/compose.py", "publicad2409_complete2405")
    donor = load(CURRENT / "f32_public_autograd_v2/compose.py", "publicad2409_original_F32v2")
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "publicad2409_complete_function_reader")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "publicad2409_complete_SSA_reader")
    calls = load(CURRENT / "rankn_roll_actual_v1/compose.py", "publicad2409_complete_native_call_reader")
    patch = load(CURRENT / "rankn_int32_expand_v1/patch.py", "publicad2409_complete_true_view_patch")
    need(parent.FUNCTIONS == PARENT_FUNCTIONS and parent.PARENT_FUNCTIONS == 2400
         and parent.ARGUMENTS == ("parent", "parent_admission")
         and donor.FUNCTIONS == DONOR_FUNCTIONS and donor.PARENT_FUNCTIONS == COMMON_FUNCTIONS
         and donor.ARGUMENTS == ("parent", "parent_admission")
         and tuple(donor.ADDED) == ADDED and tuple(donor.CHANGED) == ("command",),
         "all complete frozen constructor ABIs and declared native bodies")
    return parent, donor, primitives, parser, calls, patch


def check_sources():
    inputs, capture = capturing()
    parent, donor, primitives, parser, calls, patch = modules(capture)
    public = donor.check_sources()
    retained = patch.check_sources()
    need(public["status"] == "PASS_COMPLETE_F32_PUBLIC_AD_V2_SOURCE_CONTROLS"
         and public["functions"] == DONOR_FUNCTIONS and public["parent_functions"] == COMMON_FUNCTIONS
         and public["rejected_source_control_count"] == 12
         and public["explicit_version2_only"] and public["same_F32_generic_native_engine"]
         and not public["native_executed"] and not public["runtime_qualified"],
         "all original complete F32 native gateway/emitter inverses and controls")
    need(retained["status"] == "PASS_COMPLETE_INT32_EXPAND_SOURCE_INVERSES"
         and retained["whole_original_function_inverses"] == 5
         and retained["complete_root_public_release_policies"] == 13
         and retained["rejected_source_control_count"] == 14
         and retained["source_and_target_int32_dispatch"] and retained["true_root_retained_view"]
         and not retained["native_executed"] and not retained["runtime_qualified"],
         "all complete true Int32 view and original root/Storage/Version policies")
    for proof in (public, retained):
        for path, fact in proof["inputs"].items():
            capture(path, fact)
    raws = {name: capture(donor.HERE / name, fact) for name, fact in donor.FRAGMENTS.items()}
    kernels, dispatch, emitter, ledger = donor.validate_fragments(raws, primitives, parser)
    need(tuple(kernels) == ADDED[:2]
         and tuple(primitives.functions(emitter)) == (ADDED[2],),
         "only the actual original three F32 gateway/emitter bodies are reused")
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete source-control inputs unchanged")
    return dict(schema="heptatorch.nested-options-int32-public-ad.source-controls.v1",
        status="PASS_COMPLETE_INT32_AND_F32_PUBLIC_AD_SOURCE_CONTROLS",
        functions=FUNCTIONS, parent_functions=PARENT_FUNCTIONS, donor_functions=DONOR_FUNCTIONS,
        common_functions=COMMON_FUNCTIONS, complete_F32_source_controls=public,
        complete_Int32_retained_view_source_controls=retained,
        original_F32_source_controls=12, original_Int32_retained_view_source_controls=14,
        original_F32_native_fragments_unchanged=True, original_Int32_native_fragments_unchanged=True,
        full_both_parent_reconstruction_required=True, inputs=inputs,
        source_only=True, native_executed=False, actual_Torch_executed=False, runtime_qualified=False)


def compose(parent, parent_admission, ad_parent, ad_admission):
    paths = {name: Path(value).resolve(strict=True) for name, value in
             zip(ARGUMENTS, (parent, parent_admission, ad_parent, ad_admission))}
    inputs, capture = capturing()
    constructor, donor, primitives, parser, calls, patch = modules(capture)
    parent_raw = capture(paths["parent"])
    parent_proof_raw = capture(paths["parent_admission"])
    parent_proof = json.loads(parent_proof_raw)
    donor_raw = capture(paths["ad_parent"])
    donor_proof_raw = capture(paths["ad_admission"])
    donor_proof = json.loads(donor_proof_raw)
    need(parent_proof["schema"] == "heptatorch.nested-options-int32-expand.source.v1"
         and parent_proof["status"] == "PASS_COMPLETE_NESTED_OPTIONS_INT32_EXPAND_SOURCE_INVERSES"
         and parent_proof["functions"] == PARENT_FUNCTIONS
         and parent_proof["prefix"] == "hianestedint32expand"
         and parent_proof["source"] == identity(parent_raw)
         and parent_proof["source_sha256"] == identity(parent_raw)["sha256"]
         and parent_proof["complete_parent_inverse"]
         and parent_proof["entire_original2400_and_all_ancestor_admissions_reexecuted"]
         and parent_proof["complete_triangle2388_reduction2396_and_common2384_inverses_reexecuted"]
         and parent_proof["retained_int32_expand_real_root"]
         and parent_proof["int32_expand_source_and_target_mixed_dispatch"]
         and parent_proof["original_outer_dispatcher_unchanged"]
         and parent_proof["no_session_family_selector"] and not parent_proof["runtime_qualified"],
         "complete2405 numeric, graph, true-view and source ancestry admission")
    need(donor_proof["schema"] == "heptatorch.f32-public-autograd-v2.source.v1"
         and donor_proof["status"] == "PASS_COMPLETE_F32_PUBLIC_AD_V2_SOURCE_INVERSES"
         and donor_proof["functions"] == DONOR_FUNCTIONS
         and donor_proof["prefix"] == "hianestedf32publicad"
         and donor_proof["source"] == identity(donor_raw)
         and donor_proof["source_sha256"] == identity(donor_raw)["sha256"]
         and donor_proof["parent_functions"] == COMMON_FUNCTIONS
         and donor_proof["complete_parent_inverse"]
         and donor_proof["complete_parent_source_and_admission_reexecuted"]
         and donor_proof["complete_read_only_selector_closure"]
         and donor_proof["no_session_family_selector"] and not donor_proof["runtime_qualified"],
         "complete original F32 public version2 donor and all2384 ancestry")
    for raw, proof, module in ((parent_raw, parent_proof, constructor),
                               (donor_raw, donor_proof, donor)):
        rebuilt, regenerated = module.compose(
            *(Path(proof["arguments"][name]) for name in module.ARGUMENTS))
        need(rebuilt == raw and canonical(regenerated) == canonical(proof),
             "every complete parent source byte and every admission field reexecuted")
        for path, fact in proof["inputs"].items():
            capture(path, fact)

    reduction_path = Path(parent_proof["arguments"]["parent_admission"]).resolve(strict=True)
    reduction = json.loads(capture(reduction_path, parent_proof["parent_admission"]))
    need(canonical(reduction) == canonical(parent_proof["complete_original2400_source_admission"])
         and reduction["functions"] == 2400 and reduction["common_functions"] == COMMON_FUNCTIONS,
         "entire actual2400 parent record equals the embedded complete admission")
    triangle_path = Path(reduction["arguments"]["parent_admission"]).resolve(strict=True)
    triangle_raw = capture(triangle_path, reduction["parent_admission"])
    triangle = json.loads(triangle_raw)
    need(triangle["schema"] == "heptatorch.nested-options-int32-triangle.source.v1"
         and triangle["functions"] == 2388 and triangle["parent_functions"] == COMMON_FUNCTIONS
         and triangle["prefix"] == "hianestedint32triangle",
         "the exact Int32 triangle sibling ancestry, distinct from F32 donor2388")
    common_path = Path(triangle["arguments"]["parent"]).resolve(strict=True)
    common_admission_path = Path(triangle["arguments"]["parent_admission"]).resolve(strict=True)
    common_raw = capture(common_path, reduction["common"])
    common_proof_raw = capture(common_admission_path, triangle["parent_admission"])
    common_proof = json.loads(common_proof_raw)
    need(common_proof["functions"] == COMMON_FUNCTIONS
         and common_proof["source"] == identity(common_raw)
         and common_proof["schema"] == "heptatorch.nested-options-binary-triangle-ad.source.v1"
         and Path(donor_proof["arguments"]["parent"]).resolve(strict=True) == common_path
         and Path(donor_proof["arguments"]["parent_admission"]).resolve(strict=True) == common_admission_path
         and donor_proof["parent"] == identity(common_raw)
         and donor_proof["parent_admission"] == identity(common_proof_raw)
         and canonical(donor_proof["complete_parent_admission"]) == canonical(common_proof),
         "both complete sibling reconstructions share the exact same2384 source and full admission bytes")

    static = check_sources()
    for path, fact in static["inputs"].items():
        capture(path, fact)
    raws = {name: capture(donor.HERE / name, fact) for name, fact in donor.FRAGMENTS.items()}
    kernels, dispatch, emitter, ledger = donor.validate_fragments(raws, primitives, parser)
    before, donor_before, common = map(primitives.functions, (parent_raw, donor_raw, common_raw))
    need(len(before) == PARENT_FUNCTIONS and len(donor_before) == DONOR_FUNCTIONS
         and len(common) == COMMON_FUNCTIONS
         and all(HEADER + b"".join(functions.values()) == raw for functions, raw in
                 ((before, parent_raw), (donor_before, donor_raw), (common, common_raw)))
         and not set(ADDED).intersection(before)
         and set(donor_before) == set(common) | set(ADDED)
         and set(common) <= set(before)
         and {name for name in common if before[name] != common[name]} == COMMON_CHANGED,
         "whole exact sibling function populations and all three explicit Int32 changes")
    need(before["triangle60011_emit_response"] == ledger["derived_emitter"]["before"].encode()
         and all(donor_before[name] == kernels[name] for name in ADDED[:2])
         and donor_before[ADDED[2]] == emitter and donor_before["command"] == dispatch
         and donor.rename(donor_before[ADDED[3]], ADDED[3], "command") == common["command"],
         "every complete original F32 donor native body and original2384 fallback")
    fallback = donor.rename(before["command"], "command", ADDED[3])
    additions = {**kernels, ADDED[2]: emitter, ADDED[3]: fallback}
    tail = b"".join(additions.values())
    candidate = donor.once(parent_raw, before["command"], dispatch) + tail
    after = primitives.functions(candidate)
    need(tuple(additions) == ADDED and len(after) == FUNCTIONS
         and tuple(after) == (*before, *ADDED)
         and {name for name in before if after[name] != before[name]} == PARENT_CHANGED
         and donor.rename(after[ADDED[3]], ADDED[3], "command") == before["command"],
         "all2404 previous bodies remain exact and the actual60016 dispatcher is retained in full")
    parent_inverse = donor.once(candidate[:-len(tail)], dispatch, before["command"])
    need(parent_inverse == parent_raw, "complete2409-to2405 source inverse")
    inherited_extra = set(before) - set(common)
    donor_changes = {name for name in donor_before if after[name] != donor_before[name]}
    need(len(inherited_extra) == 21 and set(after) - set(donor_before) == inherited_extra
         and donor_changes == DONOR_CHANGED,
         "all original21 Int32 additions retained; precisely three donor-context bodies differ")
    donor_inverse = HEADER + b"".join(
        donor_before[name] if name in donor_changes else body
        for name, body in after.items() if name in donor_before)
    need(donor_inverse == donor_raw, "complete2409-to-original-F32-2388 source inverse")
    need(all(after[name] == before[name] for name in (*donor.PRESERVED_ENTRIES, *patch.POLICIES))
         and all(after[name] == before[name] for name in
                 reduction["complete_original_I64_reduction_functions"]),
         "all original F32 graph/lifetime, true-view root and I64 reduction functions remain byte-identical")
    need(primitives.external(after) == primitives.external(before) == primitives.external(donor_before),
         "no new external numerical or host implementation")
    for name, body in after.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "whole native callable ABI bounds")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta",
                  dict(sha256=MODULES["integrated_is_set_to1317_v1/rng03.hepta"]))
    call_audit = calls.audit(after, calls.functions(rng))
    closures = {}
    for name in (*ADDED, "command"):
        closure = primitives.closure(after, name)
        closures[name] = dict(functions=closure["functions"], external=closure["external"],
            complete_body_identities={item: identity(after[item]) for item in closure["functions"]})
    need(all(not any(word in after[name] for word in
                     (b'"function":"putw"', b'"function":"so_uput"', b'"function":"terror"'))
             for name in closures[ADDED[0]]["functions"]),
         "the complete original F32 selector closure remains read-only")
    selectors = [name for name, body in after.items()
                 if set(primitives.direct(body)) & {"ua_family", "tosgd_family"}
                 or re.search(rb'const\(\) \{"value":4088\}', body)]
    need(not selectors, "all2409 functions use per-node routes without a session-family selector")
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every complete input remains unchanged")
    required = dict(parent_proof["required_same_image_tests"])
    required.update(original_F32_public_same_graph_inputs=5436,
        original_F32_public_same_graph_backward_calls=21744,
        original906_generic_F32_graphs_and_resource12=True,
        original_public_version1_all_finite_and_refusal_populations=True,
        F32_v2_clear_view_and_retained_gradient_lifetimes=True,
        full_mixed_new_public_F32_and_Int32_same_session_controls=True,
        complete_physical_Owner_request_response_and_private_reference_custody=True)
    report = dict(schema="heptatorch.nested-options-int32-public-ad.source.v1",
        status="PASS_COMPLETE_INT32_AND_F32_PUBLIC_AD_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(candidate),
        source_sha256=identity(candidate)["sha256"],
        arguments={name: str(path) for name, path in paths.items()},
        parent=identity(parent_raw), parent_functions=PARENT_FUNCTIONS,
        parent_admission=identity(parent_proof_raw),
        donor=identity(donor_raw), donor_functions=DONOR_FUNCTIONS,
        donor_admission=identity(donor_proof_raw),
        common=identity(common_raw), common_functions=COMMON_FUNCTIONS,
        common_admission=identity(common_proof_raw),
        complete_parent_inverse=True, complete_original_F32_donor_inverse=True,
        complete_common_source_and_admission_bytes_equal=True,
        complete_both_parent_sources_and_all_ancestor_admissions_reexecuted=True,
        complete_original2405_source_admission=parent_proof,
        complete_original_F32_2388_source_admission=donor_proof,
        complete_parent_inverse_identity=identity(parent_inverse),
        complete_donor_inverse_identity=identity(donor_inverse),
        added_functions=list(ADDED), changed_parent_functions=sorted(PARENT_CHANGED),
        unchanged_parent_functions=2404, donor_context_changed_functions=sorted(donor_changes),
        original_Int32_extra_functions=sorted(inherited_extra),
        complete_outer_dispatch_inverse=dict(
            original=identity(before["command"]), dispatch=identity(dispatch), fallback=identity(fallback),
            before=before["command"].decode(), after=dispatch.decode(), retained_fallback=fallback.decode()),
        complete_donor_context_inverses={name: dict(
            original=identity(donor_before[name]), current=identity(after[name]),
            before=donor_before[name].decode(), after=after[name].decode()) for name in sorted(donor_changes)},
        original_three_F32_gateway_and_emitter_bodies_unchanged=True,
        complete_60016_and_all_prior_dispatch_routes_retained=True,
        complete_true_Int32_expand_and_mixed_target_source_routes_retained=True,
        complete_original_F32_graph_root_Storage_Version_release_and_I64_bodies_unchanged=True,
        original_native_fragments_modified=False, complete_call_audit=call_audit,
        complete_interacting_call_closures=closures, source_controls=static,
        no_session_family_selector=True, complete_read_only_selector_closure=True,
        public_extension=donor_proof["public_extension"], inputs=inputs,
        required_same_image_tests=required, source_only=True, native_built=False,
        native_executed=False, actual_Torch_executed=False,
        old_image_numerical_qualification_transferred=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
    return candidate, report


def main():
    need(__debug__, "all whole-source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in (*ARGUMENTS, "output"):
        parser.add_argument("--" + name.replace("_", "-"), type=Path, required=True)
    args = parser.parse_args()
    source, proof = compose(*(getattr(args, name) for name in ARGUMENTS))
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(
        json.dumps(proof, sort_keys=True, indent=2, allow_nan=False) + "\n")
    need(read(args.output / "aggregate.hepta") == source, "whole emitted native source readback")
    print(json.dumps({key: proof[key] for key in ("status", "functions", "source")}, sort_keys=True))


if __name__ == "__main__":
    main()
