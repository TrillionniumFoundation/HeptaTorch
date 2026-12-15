#!/usr/bin/env python3
"""Add explicit F32 public AD version2 to the fully reconstructed binary/triangle2384 image."""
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
PARENT_FUNCTIONS = 2384
FUNCTIONS = 2388
PREFIX = "hianestedf32publicad"
ARGUMENTS = ("parent", "parent_admission")
ADDED = ("f32_public_ad_v2_select", "f32_public_ad_v2_command",
         "f32_public_ad_v2_emit_response", "f32_public_ad_v2_previous_command")
CHANGED = ("command",)
FRAGMENTS = {
    "kernels.hepta": dict(bytes=15393, sha256="5cfc7d308901dc8994b9ffd868c2a310af779657e33fd91f164ef94a4ba1f42b"),
    "dispatch.hepta": dict(bytes=1762, sha256="01c42dc37e5f230f452b76cea3ba8a5c0df2b2d734cb165ab3c6ec94d0217687"),
    "source-edits.json": dict(bytes=3991, sha256="8f0e24556bf1f82a49e9fa3bfd0cd20cb09df96f18d57d5cb3fb6b9bf05e193e"),
}
MODULES = {
    "nested_options_binary_triangle_ad_v1/compose.py": "4d6474b3c7bc90f4e124b3d39c3493bd641cb2be837d913c04004f6c16e00456",
    "dual_autograd_v1/compose.py": "556423f7d28ef7beb458bb9f30d80c647f7fcbd4f112f357c4008182b170c5b3",
    "typed_owned_sgd_v1/compose.py": "2b50371656b50df83e5010e1368ed1470f38b18f41ec590fe8b3aea84f942fb4",
    "rankn_roll_actual_v1/compose.py": "2d6264f5215be3e798de296d513810ed1d6bfdda10231f8b4e3b310b4dac2d43",
    "rankn_triangle_autograd_v1/kernels.hepta": "c6fa37fedb8e31a370a4927452f9c0cce90f96a9c8669c62a071313c194a83d0",
    "integrated_is_set_to1317_v1/rng03.hepta": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865",
}
PRESERVED_ENTRIES = ("typed_autograd217_command", "tad218_command", "tb220_command", "tb221_command",
    "backward_command", "backward_execute", "gradient_binding", "gradient_get_public",
    "gradient_assign", "gradient_reference_retain", "gradient_reference_release",
    "partial_check_node", "partial_apply_node", "gradient_direct",
    "to_strided_view", "to_view_root_retain", "record", "drop_tensor", "graph_collect",
    "triangle60011_tensor", "triangle60011_backward", "triangle60011_context_valid",
    "triangle60011_command", "triangle60011_emit_response")


def need(ok, reason):
    if not ok:
        raise ValueError("complete F32 public AD v2 composition: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "ordinary complete single-link source: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    names = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, name) == getattr(after, name) for name in names),
         "complete stable source: " + str(path))
    return raw


def once(raw, before, after):
    need(raw.count(before) == 1, "unique complete source replacement")
    return raw.replace(before, after, 1)


def rename(raw, old, new):
    return once(raw, ("fn " + old + "(").encode(), ("fn " + new + "(").encode())


def load(path, name):
    raw = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(read(path) == raw, "complete imported source unchanged")
    return module


def capturing():
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).absolute()
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "complete pinned source: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "repeated complete source unchanged")
        return raw
    return inputs, capture


def modules(capture):
    for name, pin in MODULES.items():
        capture(CURRENT / name, dict(sha256=pin))
    parent = load(CURRENT / "nested_options_binary_triangle_ad_v1/compose.py", "f32v2_complete_parent2384")
    primitives = load(CURRENT / "dual_autograd_v1/compose.py", "f32v2_complete_native_functions")
    parser = load(CURRENT / "typed_owned_sgd_v1/compose.py", "f32v2_complete_ssa_validation")
    calls = load(CURRENT / "rankn_roll_actual_v1/compose.py", "f32v2_complete_call_audit")
    need(parent.FUNCTIONS == 2384 and parent.COMMON_FUNCTIONS == 2371
         and tuple(parent.ARGUMENTS) == ("binary_parent", "binary_admission", "ad_parent", "ad_admission"),
         "exact full2384 constructor ABI, including both sibling admissions")
    return parent, primitives, parser, calls


def validate_fragments(raws, primitives, parser):
    need(set(raws) == set(FRAGMENTS), "whole native authoring file census")
    for name, fact in FRAGMENTS.items():
        need(identity(raws[name]) == fact, "all bytes of fixed native authoring: " + name)
    kernels = primitives.functions(raws["kernels.hepta"])
    dispatch = primitives.functions(raws["dispatch.hepta"])
    need(tuple(kernels) == ADDED[:2] and tuple(dispatch) == CHANGED,
         "two entire new gateways and one complete command wrapper")
    ledger = json.loads(raws["source-edits.json"])
    need(ledger["schema"] == "heptatorch.f32-public-autograd-v2.source-edits.v1"
         and ledger["frozen_parent_functions"] == PARENT_FUNCTIONS
         and ledger["candidate_functions"] == FUNCTIONS
         and tuple(ledger["added_functions"]) == ADDED and tuple(ledger["changed_functions"]) == CHANGED
         and ledger["own_fragments"] == {name: FRAGMENTS[name] for name in ("kernels.hepta", "dispatch.hepta")}
         and ledger["public_extension"] == dict(request_version=2, dtype_id=0, rank_bounds=[2, 4],
             opcodes=[217, 221], version1_changed=False, half_typed_VJP_extended=False,
             same_F32_generic_native_engine=True, read_only_current_public_selector=True,
             created_view_rank_bounds=[2, 4])
         and ledger["runtime_qualified"] is False, "complete explicit extension scope")
    row = ledger["derived_emitter"]
    before, after = row["before"].encode(), row["after"].encode()
    need(identity(before) == row["original"] and identity(after) == row["current"]
         and row["complete_original_inverse"] is True
         and row["original_name"] == "triangle60011_emit_response"
         and row["current_name"] == ADDED[2] and len(row["edits"]) == 3, "whole response derivation")
    candidate = before
    for edit in row["edits"]:
        candidate = once(candidate, edit["before"].encode(), edit["after"].encode())
    need(candidate == after, "complete response forward derivation")
    inverse = after
    for edit in reversed(row["edits"]):
        inverse = once(inverse, edit["after"].encode(), edit["before"].encode())
    need(inverse == before and tuple(primitives.functions(after)) == (ADDED[2],),
         "entire original response inverse")
    for name, body in {**kernels, **dispatch, ADDED[2]: after}.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "complete bounded callable ABI")
    selector_calls = set(primitives.direct(kernels[ADDED[0]]))
    need(selector_calls == {"scalar_peek_public", "dptr", "getw"}
         and not any(word in kernels[ADDED[0]] for word in (b'"function":"putw"', b'"function":"terror"')),
         "new selection uses only original non-mutating public peek and descriptor reads")
    return kernels, dispatch["command"], after, ledger


def controls(raws, primitives, parser):
    def changed(name, before, after):
        result = dict(raws)
        need(before in result[name], "actual source control anchor")
        result[name] = result[name].replace(before, after, 1)
        return result
    attempts = {
        "truncated-native": dict(raws, **{"kernels.hepta": raws["kernels.hepta"][:-1]}),
        "appended-native": dict(raws, **{"kernels.hepta": raws["kernels.hepta"] + b"\n"}),
        "version1-interception": changed("dispatch.hepta", b'x9:u64 = const() {"value":2}',
                                        b'x9:u64 = const() {"value":1}'),
        "different-public-opcode": changed("dispatch.hepta", b'{"value":217}', b'{"value":218}'),
        "bypass-original-fallback": changed("dispatch.hepta", b'"function":"f32_public_ad_v2_previous_command"',
                                            b'"function":"f32_public_ad_v2_command"'),
        "half-domain-interception": changed("kernels.hepta", b'x8:u64 = const() {"value":0}',
                                             b'x8:u64 = const() {"value":5}'),
        "lower-rank-domain": changed("kernels.hepta", b'x10:u64 = const() {"value":2}',
                                      b'x10:u64 = const() {"value":1}'),
        "high-rank-domain": changed("kernels.hepta", b'x12:u64 = const() {"value":4}',
                                     b'x12:u64 = const() {"value":64}'),
        "different-backward-engine": changed("kernels.hepta", b'"function":"backward_command"',
                                              b'"function":"typed_autograd217_backward"'),
        "different-gradient-publication": changed("kernels.hepta", b'"function":"gradient_get_public"',
                                                   b'"function":"typed_autograd217_grad_get"'),
        "missing-finish-lifecycle": changed("kernels.hepta", b'"function":"finish_command"',
                                           b'"function":"getw"'),
        "corrupt-complete-emitter-proof": changed("source-edits.json", b'"complete_original_inverse": true',
                                                  b'"complete_original_inverse": false'),
    }
    rejected = []
    for label, inputs in attempts.items():
        try:
            validate_fragments(inputs, primitives, parser)
        except (ValueError, AssertionError, KeyError):
            rejected.append(label)
        else:
            raise ValueError("corrupted full source was accepted: " + label)
    need(len(rejected) == 12, "all twelve complete source corruption controls refused")
    return rejected


def check_sources():
    inputs, capture = capturing()
    parent, primitives, parser, calls = modules(capture)
    raws = {name: capture(HERE / name, fact) for name, fact in FRAGMENTS.items()}
    kernels, dispatch, emitter, ledger = validate_fragments(raws, primitives, parser)
    original = primitives.functions(capture(CURRENT / "rankn_triangle_autograd_v1/kernels.hepta"))
    need(original["triangle60011_emit_response"] == ledger["derived_emitter"]["before"].encode(),
         "actual complete original60011 response source")
    rejected = controls(raws, primitives, parser)
    parent_static = parent.check_sources()
    need(parent_static["status"] == "PASS_COMPLETE_BINARY_AND_TRIANGLE_AD_SOURCE_CONTROLS"
         and parent_static["runtime_qualified"] is False,
         "unchanged complete two-sibling source controls")
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "whole source-control input unchanged")
    return dict(schema="heptatorch.f32-public-autograd-v2.source-controls.v1",
        status="PASS_COMPLETE_F32_PUBLIC_AD_V2_SOURCE_CONTROLS",
        functions=FUNCTIONS, parent_functions=PARENT_FUNCTIONS,
        native_gateway_functions=2, complete_dispatchers=1, whole_emitter_inverses=1,
        rejected_source_control_count=len(rejected), rejected_source_controls=rejected,
        explicit_version2_only=True, original_version1_numeric_and_refusal_bodies_unchanged=True,
        same_F32_generic_native_engine=True, half_typed_VJP_extended=False,
        complete_parent_source_controls=parent_static, inputs=inputs,
        Python_native_source_only=True, actual_Torch_executed=False, native_executed=False,
        mixed_operation_graphs_qualified=False, runtime_qualified=False)


def compose(parent, parent_admission):
    inputs, capture = capturing()
    constructor, primitives, parser, calls = modules(capture)
    paths = {"parent": Path(parent).absolute(), "parent_admission": Path(parent_admission).absolute()}
    raw = capture(paths["parent"])
    proof_raw = capture(paths["parent_admission"])
    proof = json.loads(proof_raw)
    need(proof["schema"] == "heptatorch.nested-options-binary-triangle-ad.source.v1"
         and proof["status"] == "PASS_COMPLETE_NESTED_OPTIONS_BINARY_TRIANGLE_AD_SOURCE_INVERSES"
         and proof["functions"] == PARENT_FUNCTIONS and proof["source"] == identity(raw)
         and proof["source_sha256"] == identity(raw)["sha256"]
         and proof["complete_binary2375_inverse"] and proof["complete_triangleAD2380_inverse"]
         and proof["complete_common2371_inverse"] and proof["complete_both_sibling_ancestries_reexecuted"]
         and proof["common_source_and_admission_byte_identical"] and proof["no_session_family_selector"]
         and proof["runtime_qualified"] is False, "entire actual2384 source and complete sibling admissions")
    rebuilt, regenerated = constructor.compose(*(Path(proof["arguments"][name]) for name in constructor.ARGUMENTS))
    need(rebuilt == raw and canonical(regenerated) == canonical(proof),
         "every complete2384 source byte and every complete original ancestry predicate reexecuted")
    for path, fact in proof["inputs"].items():
        capture(path, fact)
    static = check_sources()
    for path, fact in static["inputs"].items():
        capture(path, fact)
    raws = {name: capture(HERE / name, fact) for name, fact in FRAGMENTS.items()}
    kernels, dispatch, emitter, ledger = validate_fragments(raws, primitives, parser)
    before = primitives.functions(raw)
    need(len(before) == PARENT_FUNCTIONS and not set(ADDED).intersection(before),
         "complete reconstructed parent and disjoint new names")
    need(before["triangle60011_emit_response"] == ledger["derived_emitter"]["before"].encode(),
         "current original60011 response is byte-identical to the complete donor")
    fallback = rename(before["command"], "command", ADDED[3])
    added = {**kernels, ADDED[2]: emitter, ADDED[3]: fallback}
    need(tuple(added) == ADDED, "entire ordered new function population")
    tail = b"".join(added.values())
    candidate = once(raw, before["command"], dispatch) + tail
    after = primitives.functions(candidate)
    need(len(after) == FUNCTIONS and set(after) == set(before) | set(ADDED),
         "whole candidate function census")
    need({name for name in before if after[name] != before[name]} == set(CHANGED)
         and rename(after[ADDED[3]], ADDED[3], "command") == before["command"],
         "only outer dispatcher changed; complete legacy dispatch body retained")
    inverse = candidate[:-len(tail)]
    inverse = once(inverse, dispatch, before["command"])
    need(inverse == raw, "whole byte-for-byte2388 to2384 inverse")
    for name in PRESERVED_ENTRIES:
        need(name in before and after[name] == before[name],
             "entire original numeric/Owner/graph/lifetime body unchanged: " + name)
    need(primitives.external(after) == primitives.external(before),
         "no new external operation or host numerical implementation")
    for name, body in after.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "all complete function ABIs bounded")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta")
    audit = calls.audit(after, calls.functions(rng))
    closures = {}
    for name in (*ADDED[:3], "command"):
        closure = primitives.closure(after, name)
        closures[name] = dict(functions=closure["functions"], external=closure["external"],
            complete_body_identities={item: identity(after[item]) for item in closure["functions"]})
    selector = closures[ADDED[0]]
    need(all(b'"function":"putw"' not in after[name] and b'"function":"so_uput"' not in after[name]
             and b'"function":"terror"' not in after[name]
             for name in selector["functions"]),
         "the entire type-selector call closure is non-mutating and never sets an error")
    families = [name for name, body in after.items()
                if set(primitives.direct(body)) & {"ua_family", "tosgd_family"}
                or re.search(rb'const\(\) \{"value":4088\}', body)]
    need(not families, "no session-family selector in the entire current image")
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every complete source and ancestry dependency unchanged")
    report = dict(schema="heptatorch.f32-public-autograd-v2.source.v1",
        status="PASS_COMPLETE_F32_PUBLIC_AD_V2_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(candidate),
        source_sha256=identity(candidate)["sha256"],
        arguments={name: str(path) for name, path in paths.items()},
        parent=identity(raw), parent_functions=PARENT_FUNCTIONS, parent_admission=identity(proof_raw),
        complete_parent_admission=proof, complete_parent_inverse=True,
        complete_parent_source_and_admission_reexecuted=True,
        complete_parent_inverse_identity=identity(inverse),
        added_functions=list(ADDED), changed_parent_functions=list(CHANGED),
        unchanged_parent_functions=PARENT_FUNCTIONS - 1,
        complete_outer_dispatch_inverse=dict(before=before["command"].decode(), after=dispatch.decode(),
            fallback=fallback.decode(), before_identity=identity(before["command"]),
            after_identity=identity(dispatch), fallback_identity=identity(fallback)),
        complete_new_bodies={name: dict(body=body.decode(), **identity(body)) for name, body in added.items()},
        whole_original_response_inverse=ledger["derived_emitter"],
        complete_original_entry_identities={name: identity(after[name]) for name in PRESERVED_ENTRIES},
        complete_unchanged_parent_population={name: identity(body) for name, body in before.items() if name != "command"},
        complete_call_audit=audit, complete_interacting_call_closures=closures,
        no_session_family_selector=True, complete_read_only_selector_closure=True,
        source_controls=static, inputs=inputs,
        public_extension=dict(opcodes=[217, 221], request_version=2, dtype_id=0, dtype="float32",
            rank_bounds=[2, 4], generic_backward_entry=57, triangular_graph_code=60011,
            original_version1_forward_backward_and_refusal_bodies_unchanged=True,
            original_Half_BFloat16_rank5_64_numeric_kernels_unchanged=True,
            generic_F32_native_graph_shared_across_public_entries=True,
            Half_typed_VJP_traversal_of_triangle_graphs=False,
            native_view_geometry_bytes=80, native_view_geometry_format="rank-shape4-strides4-element-offset",
            created_view_rank_bounds=[2, 4], created_view_rank_checked_before_constructor=True,
            public_queries_use_original_rankN_metadata_format=True,
            original_public_gradient_reference_counting_and_handle_rotation=True,
            original_graph_release_and_transaction_rollback=True),
        required_same_image_tests=dict(complete_new_F32_same_graph_matrix=True,
            original906_graphs_and_original_resource12=True,
            original_version1_full_finite_and_all_refusal_matrices=True,
            whole_physical_replay_and_saved_gradient_corruption=True,
            original_all86_parent_stages=True),
        source_only=True, native_built=False, native_executed=False, actual_Torch_executed=False,
        finite_populations_executed_on_this_image=False, mixed_operation_graphs_qualified=False,
        old_image_evidence_transferred=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
    return candidate, report


def main():
    need(__debug__, "all complete source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in (*ARGUMENTS, "output"):
        parser.add_argument("--" + name.replace("_", "-"), type=Path, required=True)
    args = parser.parse_args()
    source, proof = compose(args.parent, args.parent_admission)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(proof, sort_keys=True, indent=2, allow_nan=False) + "\n")
    need(read(args.output / "aggregate.hepta") == source, "entire emitted native source readback")
    print(json.dumps({key: proof[key] for key in ("status", "functions", "source")}, sort_keys=True))


if __name__ == "__main__":
    main()
