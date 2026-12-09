#!/usr/bin/env python3
"""Complete native source inverse and corruption controls; no numerical execution."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source", "fixed858-source", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize):
        raise ValueError("isolated unoptimized source controls")
    path = HERE / "project.py"
    spec = importlib.util.spec_from_file_location("silu_complete_source_controls", path)
    project = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), project.__dict__)
    watched = project.verify_inputs()
    parent = project.read(args.parent_source.resolve(strict=True), project.PARENT)
    fixed = project.read(args.fixed858_source.resolve(strict=True), project.FIXED858)
    candidate = project.apply_extension(parent)
    proof = project.verify_complete(fixed, candidate)
    project.need(project.recover_parent(candidate) == parent, "entire1009 inverse")
    variants = [
        ("truncated-candidate", candidate[:-1]),
        ("extra-candidate-byte", candidate + b"\n"),
        ("changed-envelope", candidate.replace(b"heptatorch_runtime", b"heptatorch_runtime_changed", 1)),
        ("wrong-new-wire", candidate.replace(b'{"value":65548}', b'{"value":65549}', 1)),
        ("wrong-new-graph", candidate.replace(b'  silu_graph:u64 = const() {"value":69}',
                                             b'  silu_graph:u64 = const() {"value":70}', 1)),
        ("missing-forward-helper", candidate.replace(project.bodies(candidate)["native_f32_silu_word"], b"", 1)),
        ("missing-backward-helper", candidate.replace(project.bodies(candidate)["native_f32_silu_backward_word"], b"", 1)),
        ("changed-old-exp", candidate.replace(project.bodies(parent)["expf"],
                                              project.bodies(parent)["expf"].replace(b'{"value":90}', b'{"value":91}', 1)
                                              if b'{"value":90}' in project.bodies(parent)["expf"] else
                                              project.bodies(parent)["expf"].replace(b'{"value":1119092736}', b'{"value":1119092737}', 1), 1)),
        ("retargeted-forward", candidate.replace(b'{"function":"native_f32_silu_word"}',
                                                b'{"function":"sigmoidf"}', 1)),
        ("retargeted-backward", candidate.replace(b'{"function":"native_f32_silu_backward_word"}',
                                                 b'{"function":"sigmoidf"}', 1)),
        ("wrong-backward-multiply-order", candidate.replace(
            b'call(incoming,sigmoid) {"function":"mulf"}',
            b'call(sigmoid,incoming) {"function":"mulf"}', 1)),
        ("deleted-original-wrapper", candidate.replace(
            project.bodies(candidate)["silu_previous_unary"], b"", 1)),
    ]
    for name, before, operation, ending in project.HOOKS:
        variants.append(("removed-" + name + "-hook", candidate.replace(project.addition(operation, ending), before, 1)))
    rows = []
    for name, damaged in variants:
        project.need(damaged != candidate, "every control must damage actual complete source: " + name)
        try:
            project.recover_parent(damaged)
        except (ValueError, KeyError):
            rows.append(dict(control=name, rejected=True, candidate_sha256=project.sha(damaged)))
        else:
            raise AssertionError("complete corrupted candidate accepted: " + name)
    project.need(len(rows) == 15, "all declared complete candidate corruptions")
    project.need(all(project.read(path) == raw for path, raw in watched.items()), "every source reread unchanged")
    result = dict(schema="heptatorch.silu-f32.source-controls.v1", status="PASS_SOURCE_CONTROLS_ONLY",
        source_proof=proof, rejected=rows, corrupted_candidates_rejected=len(rows),
        original1009_functions_unchanged=1004, complete_1009_byte_inverse=True,
        all_inputs_unchanged=True, native_runtime_executed=False, Torch_executed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(json.dumps(dict(status=result["status"], functions=project.FUNCTIONS, rejected=len(rows))), flush=True)


if __name__ == "__main__":
    main()
