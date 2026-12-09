#!/usr/bin/env python3
"""Repair SiLU owned-contribution layout over the preserved failing1015 source."""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
ROOT = RUNTIME.parents[1]
PARENT = "ee25a2e9fff673068d3446cc9474c2eed06b6b2387ed39665e2b6318a51d2cbe"
FIXED858 = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
BASE_PROJECT = "ae4e4d8b7271ee20692adfcd9e0f34c3207d8375eed1dd8ace40b8548a200f1c"
BASE_CONTRACT = "7dda690c7ab7c3b5b0b3051df3f4a6949e4944adc8d9ab098b28b5a5bf52750f"
FUNCTIONS = 1015
WIRE = 65548
GRAPH = 69
HELPER = "native_parameterized_elu_incoming_layout"
HELPER_SHA256 = "e8c4a0cf223b2d99165a5e734bc9a47fc96ff1f1746a154358e10ded4bc7c88e"
DESCRIBE = "to_original_incoming_describe"
RESERVE = "scalar_previous_incoming_mark_preserve_targets"
CHANGED = {DESCRIBE, RESERVE}
DESCRIBE_BEFORE = b'  branch elu_graph_match elu_layout(v0,v1) elu_passthrough(v0,v1,v2,v3,v8,v11,v33)\n'
DESCRIBE_AFTER = b'''  silu_layout_graph:u64 = const() {"value":69}
  silu_layout_match:bool = compare.eq(v11,silu_layout_graph)
  silu_or_elu_layout:bool = bool.or(elu_graph_match,silu_layout_match)
  branch silu_or_elu_layout elu_layout(v0,v1) elu_passthrough(v0,v1,v2,v3,v8,v11,v33)
'''
RESERVE_BEFORE = b'  v63:bool = bool.or(elu_preserve_previous,elu_preserve_selected)\n'
RESERVE_AFTER = b'''  silu_preserve_previous:bool = bool.or(elu_preserve_previous,elu_preserve_selected)
  silu_preserve_graph:u64 = const() {"value":69}
  silu_preserve_selected:bool = compare.eq(v61,silu_preserve_graph)
  v63:bool = bool.or(silu_preserve_previous,silu_preserve_selected)
'''
SITES = ((DESCRIBE, DESCRIBE_BEFORE, DESCRIBE_AFTER),
         (RESERVE, RESERVE_BEFORE, RESERVE_AFTER))


def base():
    path = RUNTIME / "silu_f32/project.py"
    import hashlib
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != BASE_PROJECT:
        raise ValueError("complete preserved original SiLU projector")
    spec = importlib.util.spec_from_file_location("silu_layout_original1015", path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    value.read(path, BASE_PROJECT)
    value.read(path.with_name("source-contract.json"), BASE_CONTRACT)
    return value


def sha(raw):
    import hashlib
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def read(path, expected=None):
    return base().read(path, expected)


def bodies(raw):
    return base().bodies(raw)


def contract():
    need(__debug__ and not sys.flags.optimize, "all source assertions enabled")
    c = json.loads(read(HERE / "source-contract.json"))
    need(c["schema"] == "heptatorch.silu-layout-f32.source-contract.v1"
         and c["parent_source_sha256"] == PARENT and c["functions"] == FUNCTIONS
         and c["changed_functions"] == sorted(CHANGED) and c["added_functions"] == [],
         "exact two-hook successor contract")
    return c


def verify_inputs(repository=ROOT):
    need(repository == ROOT, "one physical repository")
    original = base()
    watched = original.verify_inputs()
    watched[RUNTIME / "silu_f32/project.py"] = original.read(RUNTIME / "silu_f32/project.py", BASE_PROJECT)
    watched[RUNTIME / "silu_f32/source-contract.json"] = original.read(
        RUNTIME / "silu_f32/source-contract.json", BASE_CONTRACT)
    for name, digest in contract()["local_inputs"].items():
        need(name in ("project.py", "source_controls.py", "build_pair.py", "seal.py", "README.md",
                      "oracle-contract.json"), "fixed source-only successor local roles")
        watched[HERE / name] = original.read(HERE / name, digest)
    need(set(contract()["local_inputs"]) == {"project.py", "source_controls.py", "build_pair.py",
         "seal.py", "README.md", "oracle-contract.json"}, "all declared local roles required")
    watched[HERE / "source-contract.json"] = original.read(HERE / "source-contract.json")
    return watched


def construct(parent):
    original = base()
    need(sha(parent) == PARENT, "entire preserved failing1015 native source")
    old = original.bodies(parent)
    need(len(old) == FUNCTIONS and sha(old[HELPER]) == HELPER_SHA256,
         "original complete SiLU functions and unchanged grad-first layout helper")
    candidate = parent
    for name, before, after in SITES:
        replacement = original.replace(old[name], before, after)
        candidate = original.replace(candidate, old[name], replacement)
    actual = original.bodies(candidate)
    need(list(actual) == list(old) and {name for name in old if actual[name] != old[name]} == CHANGED,
         "exactly two function bodies change without adding or reordering functions")
    need(original.calls(candidate) == original.calls(parent), "unchanged complete call domain")
    restored = candidate
    for name, before, after in reversed(SITES):
        restored = original.replace(restored, actual[name], original.replace(actual[name], after, before))
    need(restored == parent, "complete old1015 byte inverse")
    return candidate


def recover_parent(candidate):
    original = base()
    rows = original.bodies(candidate)
    need(len(rows) == FUNCTIONS, "all1015 complete candidate functions")
    parent = candidate
    for name, before, after in reversed(SITES):
        parent = original.replace(parent, rows[name], original.replace(rows[name], after, before))
    need(sha(parent) == PARENT and construct(parent) == candidate,
         "entire parent identity and independent complete successor reconstruction")
    return parent


def apply_extension(parent):
    candidate = construct(parent)
    need(sha(candidate) == contract()["source_sha256"], "sealed full layout successor source")
    return candidate


def verify_parent(parent, candidate):
    need(apply_extension(parent) == candidate and recover_parent(candidate) == parent,
         "both whole-source directions")
    old, actual = bodies(parent), bodies(candidate)
    return dict(schema="heptatorch.silu-layout-f32.source-proof.v1", status="PASS_SOURCE_ONLY",
        parent_source_sha256=PARENT, source_sha256=sha(candidate), functions=FUNCTIONS,
        changed_functions=sorted(CHANGED), added_functions=[], original_functions_unchanged=1013,
        changed_original_function_sha256={name:sha(old[name]) for name in sorted(CHANGED)},
        complete_parent_byte_inverse=True, complete_original_function_order_preserved=True,
        contribution_layout_operand_order=["incoming_gradient", "saved_input"],
        graph_operation=GRAPH, private_layout_helper_sha256=sha(actual[HELPER]),
        layout_target_reserved_before_backward=True, forward_and_word_kernels_unchanged=True,
        original_failed_matrix_reclassified=False, numerical_qualification_transferred=False,
        native_execution_performed=False, full_pytorch_rewrite_complete=False)


def project(fixed858):
    need(sha(fixed858) == FIXED858, "complete fixed858 source")
    return apply_extension(base().project(fixed858))


def verify_complete(fixed858, candidate):
    parent = recover_parent(candidate)
    inherited = base().verify_complete(fixed858, parent)
    need(inherited["complete_source_inverse_chain_verified"], "whole858-to1009-to-old1015 source chain")
    result = verify_parent(parent, candidate)
    result.update(inherited_silu_source_proof=inherited, complete_source_inverse_chain_verified=True)
    return result


def verify_source(candidate, bind):
    watched = verify_inputs()
    for path, raw in watched.items():
        need(bind(path, sha(raw)) == raw, "complete physically bound source closure")
    parent = recover_parent(candidate)
    proof = verify_parent(parent, candidate)
    canonical800, inherited = base().verify_source(parent, bind)
    need(inherited["whole_actual_to_original800_source_chain_verified"]
         and inherited["source_sha256"] == PARENT, "whole old1015-to-original800 source chain")
    for path, raw in watched.items():
        need(read(path) == bind(path, sha(raw)) == raw, "all full source inputs reread unchanged")
    proof.update(inherited_silu_source_proof=inherited,
        whole_actual_to_original800_source_chain_verified=True,
        canonical800_source_sha256=sha(canonical800), historical_native_PASS_transferred=False)
    return canonical800, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source", "fixed858-source", "output"):
        parser.add_argument("--"+name, type=Path, required=True)
    args = parser.parse_args()
    watched = verify_inputs()
    parent = read(args.parent_source.resolve(strict=True), PARENT)
    fixed = read(args.fixed858_source.resolve(strict=True), FIXED858)
    candidate = apply_extension(parent)
    proof = verify_complete(fixed, candidate)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output/"aggregate.hepta").write_bytes(candidate)
    (args.output/"projection.json").write_text(json.dumps(proof, sort_keys=True, indent=2)+"\n")
    subprocess.run([sys.executable, "-I", "-S", "-B", str(RUNTIME/"partition.py"),
        "--runtime", str(args.output/"aggregate.hepta"), "--name", "native-silu-layout-f32",
        "--prefix", "silulayout1015", "--output", str(args.output/"source")], check=True)
    need(all(read(path) == raw for path, raw in watched.items()), "all projection inputs unchanged")
    print(json.dumps(dict(status=proof["status"], source_sha256=sha(candidate), functions=FUNCTIONS)), flush=True)


if __name__ == "__main__":
    main()
