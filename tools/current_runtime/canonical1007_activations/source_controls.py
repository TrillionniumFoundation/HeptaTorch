#!/usr/bin/env python3
"""Admit the full1007 source and reject specific layout/route/body regressions."""
import argparse
import ast
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=lambda x: Path(x).resolve(strict=True), required=True)
    parser.add_argument("--fixed858-source", type=lambda x: Path(x).resolve(strict=True), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location("canonical1007_source_controls", HERE / "project.py")
    p = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(p)
    watched = p.verify_inputs()
    original = p.read(p.RUNTIME / "hard_sigmoid_swish_layout_f32/qualify.py",
                      "11e51f75b546b6c9a39090fe7eb260f360db8ab869bdd01012caacea959bc007")
    derived = p.read(HERE / "qualify_hard1044.py")
    lineage = json.loads(p.read(HERE / "hard1044-derivation.json"))
    p.need(p.sha(original) == lineage["parent_sha256"] and p.sha(derived) == lineage["derived_sha256"],
           "complete original and actual successor qualifier source identities")
    restored = derived.decode()
    for edit in reversed(lineage["edits"]):
        p.need(edit["count"] == 1 and restored.count(edit["after"]) == 1, "one declared qualifier inverse site")
        restored = restored.replace(edit["after"], edit["before"], 1)
    p.need(restored.encode() == original, "every original Hard1044 observer byte recovered")
    assertions = lambda raw: [ast.dump(node, include_attributes=False)
                             for node in ast.walk(ast.parse(raw)) if isinstance(node, ast.Assert)]
    p.need(assertions(original) == assertions(derived) and len(assertions(derived)) == 67,
           "every one of the67 original numerical/lifetime assertion ASTs unchanged")
    parent = p.read(args.parent_source, p.PARENT)
    fixed = p.read(args.fixed858_source, p.FIXED858)
    ancestor = p.parent_module().recover_parent(parent)
    repaired = p.hard_module().apply_extension(ancestor)
    candidate, _ = p._assemble(parent, repaired)
    p.need(p.recover_parent(candidate) == parent, "complete actual1006 byte inverse")
    rows = p.bodies(candidate)
    controls = []

    def refused(name, action):
        try:
            action()
        except (ValueError, KeyError):
            controls.append(dict(name=name, status="REJECTED"))
            return
        raise ValueError("source mutation unexpectedly accepted: " + name)

    def body_change(name, before, after, role):
        body = rows[name]
        p.need(body.count(before) == 1, "one actual mutation site: " + role)
        changed = candidate.replace(body, body.replace(before, after, 1), 1)
        refused(role, lambda: p.recover_parent(changed))

    body_change(p.FORWARD, b'"function":"native_hard_activation_output_layout"',
                b'"function":"native_clamp_empty_layout"', "old-hard978-layout-restored")
    body_change(p.LAYOUT, b'"function":"incoming_contiguous_layout"',
                b'"function":"native_clamp_empty_layout"', "contiguous-singleton-normalization-lost")
    body_change(p.LAYOUT, b'order_a:u64 = const() {"value":131841}',
                b'order_a:u64 = const() {"value":66051}', "channels-last-axis-order-corrupted")
    body_change(p.LAYOUT, b"bool.or(singleton_a,stride_valid_a)",
                b"bool.and(singleton_a,stride_valid_a)", "channels-last-singleton-rule-corrupted")
    body_change(p.LAYOUT, b'"function":"native_gradient_mul_axis_order"',
                b'"function":"is_contiguous"', "gapped-layout-order-lost")
    body_change("command", b'"function":"native_parameterized_elu_unary"',
                b'"function":"native_parameterized_threshold_unary"', "elu-forward-route-bypassed")
    body_change("partial_apply_node", b'"function":"shrink_previous_apply_node"',
                b'"function":"parameterized_elu_previous_apply_node"', "hard-backward-route-bypassed")
    body_change("shrink_previous_apply_node", b'"function":"hard_sigmoid_swish_previous_apply_node"',
                b'"function":"partial_apply_node"', "backward-cycle-introduced")
    for name in ("record_body", "gradient_direct", "to_original_incoming_describe"):
        body_change(name, b"bool.or(hard_activation_or_previous,elu_selected)",
                    b"bool.or(threshold_or_previous,elu_selected)", name + "-hard-graph-domain-lost")
    for name in ("native_f32_hard_sigmoid_swish_word", "native_parameterized_elu_forward_word",
                 "native_f32_shrink_word", "so_tensor_live"):
        body = rows[name]
        p.need(b"block " in body, "actual complete native block to mutate: " + name)
        changed = candidate.replace(body, body.replace(b"block ", b"block  ", 1), 1)
        refused(name + "-body-corrupted", lambda changed=changed: p.recover_parent(changed))
    refused("layout-function-missing", lambda: p.recover_parent(candidate[:-len(rows[p.LAYOUT])]))
    refused("duplicate-layout-function", lambda: p.recover_parent(candidate + rows[p.LAYOUT]))
    reordered = p.ENVELOPE + rows[p.LAYOUT] + b"".join(raw for name, raw in rows.items() if name != p.LAYOUT)
    refused("original-function-order-lost", lambda: p.recover_parent(reordered))
    refused("changed-parent-artifact", lambda: p._assemble(parent + b"\n", repaired))
    refused("changed-hard979-artifact", lambda: p._assemble(parent, repaired + b"\n"))
    p.need(len(controls) == 20, "fixed20 concrete source-regression controls")
    admitted = p.verify_complete(fixed, candidate)
    p.need(all(p.read(path) == raw for path, raw in watched.items()), "complete unchanged original input closure")
    report = dict(schema="heptatorch.canonical1007-activations.source-controls.v1",
        status="PASS_SOURCE_CONTROLS_ONLY", functions=1007, source_sha256=p.sha(candidate),
        controls=controls, control_count=len(controls), full_projection=admitted,
        source_inputs={str(path): p.sha(raw) for path, raw in watched.items()},
        original_hard1044_observer_inverse_exact=True, original_assertion_ASTs_preserved=67,
        all_inputs_unchanged=True, native_execution_performed=False, Torch_executed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=report["status"], functions=1007, control_count=len(controls),
                         source_sha256=p.sha(candidate)), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
