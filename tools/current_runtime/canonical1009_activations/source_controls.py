#!/usr/bin/env python3
"""Require the complete1009 inverse and reject19 concrete source corruptions.

These source controls grant no numerical qualification.
"""
import argparse
import ast
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def observer_lineage(p):
    original = p.read(p.RUNTIME / "hard_sigmoid_swish_layout_f32/qualify.py",
                      "11e51f75b546b6c9a39090fe7eb260f360db8ab869bdd01012caacea959bc007")
    intermediate = p.read(p.RUNTIME / "canonical1007_activations/qualify_hard1044.py",
                          "458da7d58c206c36495e00c34a724db5ce817ebc0064035bb7649327524d4504")
    derived = p.read(HERE / "qualify_hard1044.py",
                     "b655c9ab22e4a8828b2248346bd4fe08256ba1cf98fd027f78649ab65291e48d")
    lineage = json.loads(p.read(p.RUNTIME / "canonical1007_activations/hard1044-derivation.json"))
    restored = intermediate.decode()
    for edit in reversed(lineage["edits"]):
        p.need(edit["count"] == 1 and restored.count(edit["after"]) == 1,
               "unique original Hard observer inverse")
        restored = restored.replace(edit["after"], edit["before"], 1)
    p.need(restored.encode() == original and intermediate.count(b"1007") == 1
           and derived == intermediate.replace(b"1007", b"1009", 1),
           "complete original Hard1044 observer recovered through1007")
    assertions = lambda raw: [ast.dump(node, include_attributes=False)
                             for node in ast.walk(ast.parse(raw)) if isinstance(node, ast.Assert)]
    p.need(assertions(original) == assertions(intermediate) == assertions(derived)
           and len(assertions(derived)) == 67, "every original67 assertion AST unchanged")
    previous = p.read(p.RUNTIME / "canonical1007_activations/qualify_composition.py",
                      "6e924fe53a04cce30247d1c6a453e8297055e4910ed2aa91114aea118a3e7a6f")
    composition = p.read(HERE / "qualify_composition.py",
                        "07d641acf697b2210969d37ad4000fadb9ed7793b1a3f0b708ed5ea1064d7fea")
    before = b"project.verify(args.parent_source.read_bytes(), source)"
    after = b"project.verify_parent(args.parent_source.read_bytes(), source)"
    p.need(previous.count(before) == composition.count(after) == 1
           and b"1009" not in previous
           and composition == previous.replace(b"1007", b"1009").replace(before, after, 1)
           and composition.replace(after, before, 1).replace(b"1009", b"1007") == previous,
           "complete composition observer inverse; only image/admission adapter changes")
    return dict(original_hard_sha256=p.sha(original), intermediate1007_hard_sha256=p.sha(intermediate),
                actual1009_hard_sha256=p.sha(derived), original_assertion_ASTs_preserved=67,
                entire_original_hard_observer_inverse_verified=True,
                previous_composition_sha256=p.sha(previous), actual_composition_sha256=p.sha(composition),
                entire_original_composition_observer_inverse_verified=True,
                numerical_qualification_transferred=False)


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
    observers = observer_lineage(p)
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
        original_observer_lineage=observers,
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
