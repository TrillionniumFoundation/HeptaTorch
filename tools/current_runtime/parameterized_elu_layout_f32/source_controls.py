#!/usr/bin/env python3
"""Negative controls for exact ELU successor source admission; no native run."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def need(value, message):
    if not value:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load_project():
    path = HERE / "project.py"
    spec = importlib.util.spec_from_file_location("elu_layout_control_project", path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def once(raw, before, after):
    need(raw.count(before) == 1, "unique negative-control location")
    changed = raw.replace(before, after, 1)
    need(changed != raw, "negative control changes bytes")
    return changed


def run(original_source, output):
    need(__debug__ and not sys.flags.optimize and sys.flags.dont_write_bytecode,
         "source-control assertions and bytecode suppression enabled")
    output = Path(output).absolute()
    output.mkdir(parents=True, exist_ok=False)
    sys.pycache_prefix = str(output / "NO_BYTECODE_CACHE")
    project = load_project()
    watched = project.verify_inputs()
    original = project.read(original_source, project.PARENT)
    candidate, proof = project.construct(original)
    need(project.admit(original, candidate) == proof, "valid candidate uses the production admission entry")
    bodies = project.original().bodies(candidate)
    old = project.original().bodies(original)
    helper = project.read(HERE / "incoming_layout.hepta", project.contract()["incoming_layout_sha256"])
    modifications = [
        ("restore-wrong-backward-operand-order", lambda: once(candidate, project.AFTER, project.BEFORE)),
        ("restore-false-contiguous-incoming-description", lambda: once(candidate, bodies[project.DESCRIBE], old[project.DESCRIBE])),
        ("route-wrong-graph-operation", lambda: once(candidate, b'elu_graph_operation:u64 = const() {"value":66}', b'elu_graph_operation:u64 = const() {"value":65}')),
        ("remove-preserve-target-reservation", lambda: once(candidate, bodies[project.RESERVE], old[project.RESERVE])),
        ("reverse-layout-operand-order", lambda: once(candidate, b'call(gs,gp,gg,gi) {"function":"native_gradient_mul_axis_order"}', b'call(gs,gp,gi,gg) {"function":"native_gradient_mul_axis_order"}')),
        ("lose-empty-contiguous-fast-path", lambda: once(candidate, b'keep_c:bool = bool.or(empty,both_c)', b'keep_c:bool = bool.and(empty,both_c)')),
        ("wrong-channels-last-axis-order", lambda: once(candidate, b'channels_order:u64 = const() {"value":131841}', b'channels_order:u64 = const() {"value":66051}')),
        ("ignore-saved-input-channels-last", lambda: once(candidate, b'both_cl:bool = bool.and(incoming_is_cl,input_is_cl)', b'both_cl:bool = bool.or(incoming_is_cl,input_is_cl)')),
        ("reverse-dense-stride-equality", lambda: once(candidate, b'equal_stride:bool = compare.eq(incoming_stride,input_stride)', b'equal_stride:bool = compare.ne(incoming_stride,input_stride)')),
        ("overwrite-singleton-stride-with-index", lambda: once(candidate, b'call(cps,copy_at,cpstride) {"function":"putw"}', b'call(cps,copy_at,cpa) {"function":"putw"}')),
        ("iterate-past-dense-rank", lambda: once(candidate, b'same_more:bool = compare.lt(sla,slr)', b'same_more:bool = compare.le(sla,slr)')),
        ("remove-private-helper", lambda: candidate[:-len(helper)]),
        ("duplicate-private-helper", lambda: candidate + helper),
    ]
    for name in ("native_parameterized_elu_forward_word", "to_as_strided_backward", "to_as_reduced_overlap"):
        body = bodies[name]
        changed = once(body, b"entry(", b"entry( ")
        modifications.append(("change-unrelated-" + name, lambda body=body, changed=changed: once(candidate, body, changed)))
    need(len(modifications) == 16, "complete declared control census")
    rows = []
    for name, alter in modifications:
        mutant = alter()
        refused = False
        try:
            project.admit(original, mutant)
        except ValueError:
            refused = True
        need(refused, "negative source must be rejected: " + name)
        rows.append(dict(name=name, sha256=sha(mutant), rejected=True))
    need(all(project.read(path) == raw for path, raw in watched.items()),
         "original and recovered source inputs unchanged")
    need(not Path(sys.pycache_prefix).exists(), "no imported or written bytecode cache")
    result = dict(schema="heptatorch.parameterized-elu-layout-f32.source-controls.v1",
                  status="PASS_SOURCE_CONTROLS_ONLY", controls=len(rows), results=rows,
                  source_sha256=sha(candidate), source_proof=proof,
                  native_execution_performed=False, Torch_execution_performed=False,
                  numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    (output / "report.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=result["status"], controls=len(rows), source_sha256=sha(candidate)), sort_keys=True))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run(args.original_source, args.output)


if __name__ == "__main__":
    main()
