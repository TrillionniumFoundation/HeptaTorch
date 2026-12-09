#!/usr/bin/env python3
"""Require the complete1009 inverse and reject19 concrete source corruptions.

These source controls grant no numerical qualification.
"""
import argparse
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=lambda v: Path(v).resolve(strict=True), required=True)
    parser.add_argument("--fixed858-source", type=lambda v: Path(v).resolve(strict=True), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location("complete1009_source_controls", HERE / "project.py")
    p = importlib.util.module_from_spec(spec)
    exec(compile((HERE / "project.py").read_bytes(), str(HERE / "project.py"), "exec",
                 dont_inherit=True, optimize=0), p.__dict__)
    watched = p.verify_inputs()
    parent = p.read(args.parent_source, p.PARENT)
    fixed = p.read(args.fixed858_source, p.FIXED858)
    candidate = p.apply_extension(parent)
    full = p.verify_complete(fixed, candidate)
    canonical, ancestry = p.verify_source(candidate, lambda path, digest: p.read(path, digest))
    p.need(p.sha(canonical) == "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c",
           "complete immutable800 ancestry")
    rows, old = p.bodies(candidate), p.bodies(parent)
    controls = []

    def refused(name, action):
        try:
            action()
        except (ValueError, KeyError):
            controls.append(dict(name=name, status="REJECTED"))
            return
        raise ValueError("source mutation unexpectedly accepted: " + name)

    refused("trailing-source-byte", lambda: p.recover_parent(candidate + b"\n"))
    refused("truncated-source", lambda: p.recover_parent(candidate[:-1]))
    refused("mutable-source-buffer", lambda: p.recover_parent(bytearray(candidate)))
    refused("original1007-not-successor", lambda: p.recover_parent(parent))
    for name in p.ADDED:
        missing = p.ENVELOPE + b"".join(body for key, body in rows.items() if key != name)
        refused(name + "-missing", lambda raw=missing: p.recover_parent(raw))
        refused(name + "-duplicated", lambda body=rows[name]: p.recover_parent(candidate + body))
    for name in p.CHANGED:
        changed = candidate.replace(rows[name], old[name], 1)
        refused(name + "-old-body-restored", lambda raw=changed: p.recover_parent(raw))
    swapped = (p.ENVELOPE + b"".join(body for name, body in rows.items() if name not in p.ADDED)
               + rows[p.ADDED[1]] + rows[p.ADDED[0]])
    refused("helper-order-swapped", lambda: p.recover_parent(swapped))
    refused("changed-parent-artifact", lambda: p.apply_extension(parent + b"\n"))
    refused("changed-fixed858-artifact", lambda: p.verify_complete(fixed + b"\n", candidate))
    for relative in (
        "canonical1007_activations/project.py",
        "parameterized_elu_layout_f32/incoming_layout.hepta",
        "shrink_layout_f32/layout.hepta",
        "portable_ancestry/runtime.py",
    ):
        target = p.RUNTIME / relative

        def poison(path, digest, target=target):
            raw = p.read(path, digest)
            return raw + b"\n" if path == target else raw

        refused("binder-" + relative, lambda poison=poison: p.verify_source(candidate, poison))
    p.need(len(controls) == 19, "fixed19 source corruption controls")
    p.need(all(p.read(path) == raw for path, raw in watched.items()),
           "all complete original source inputs unchanged")
    report = dict(
        schema="heptatorch.canonical1009-activations.source-controls.v1",
        status="PASS_SOURCE_CONTROLS_ONLY", functions=1009, source_sha256=p.sha(candidate),
        control_count=len(controls), controls=controls, full_projection=full,
        complete800_ancestry=ancestry, source_inputs={str(path): p.sha(raw) for path, raw in watched.items()},
        all_inputs_unchanged=True, native_execution_performed=False, Torch_executed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=report["status"], functions=1009,
                          control_count=len(controls), source_sha256=p.sha(candidate)),
                     sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
