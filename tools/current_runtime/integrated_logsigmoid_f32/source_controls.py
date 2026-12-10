#!/usr/bin/env python3
"""Exercise production inverse/admission with lost routes and changed native bodies."""
import argparse
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source", "fixed858-source", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location("integrated_logsigmoid_source_controls", HERE / "project.py")
    p = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = p
    exec(compile((HERE / "project.py").read_bytes(), str(HERE / "project.py"), "exec",
                 dont_inherit=True, optimize=0), p.__dict__)
    p.need(sys.flags.isolated and not sys.flags.optimize, "isolated enabled source controls")
    watched = p.verify_inputs()
    parent = p.read(args.parent_source.resolve(strict=True), p.PARENT)
    fixed = p.read(args.fixed858_source.resolve(strict=True), p.FIXED858)
    candidate = p.apply_extension(parent)
    positive = p.verify_complete(fixed, candidate)
    rows = p.bodies(candidate)
    mutants = []

    def body(name, replacement):
        return p.once(candidate, rows[name], replacement)

    def integer(raw):
        match = re.search(rb'"value":(-?[0-9]+)', raw)
        p.need(match is not None, "actual native constant to corrupt")
        return raw[:match.start(1)] + str(int(match[1]) + 1).encode() + raw[match.end(1):]

    for name in p.ADDED[2:]:
        mutants.append(("changed-logsigmoid-body-" + name, body(name, integer(rows[name]))))
    for name in ("native_f32_softplus_word", "native_f32_softplus_backward_word",
                 "native_f32_silu_word", "native_f32_silu_backward_word"):
        mutants.append(("changed-parent-math-" + name, body(name, integer(rows[name]))))
    for index, (name, before, after) in enumerate(p.shared_sites()):
        mutants.append(("lost-shared-graph-hook-" + str(index), body(name, p.once(rows[name], after, before))))
    _, component = p.components(parent)
    supplied = p.bodies(component)
    name = "logsigmoid_previous_apply_node"
    mutants.append(("lost-SiLU-backward-wrapper", body(name, supplied[name])))
    name = "gradient_direct"
    mutants.append(("lost-existing-direct-gradient-routes", body(name, supplied[name])))
    name = "native_parameterized_leaky_incoming_layout"
    mutants.append(("reversed-Leaky-contribution-layout", body(name,
                    p.once(rows[name], b"call(gs,gp,gi,gg)", b"call(gs,gp,gg,gi)"))))
    mutants.append(("missing-private-buffer-helper", candidate.replace(rows["native_logsigmoid_buffer_word"], b"", 1)))
    names = list(rows)
    names[-1], names[-2] = names[-2], names[-1]
    mutants.append(("reordered-private-functions", p.ENVELOPE + b"".join(rows[name] for name in names)))
    mutants.append(("duplicate-complete-function", candidate + rows["native_logsigmoid_output_word"]))
    mutants.append(("truncated-source", candidate[:-1]))
    mutants.append(("changed-source-envelope", b"corrupt\n" + candidate))
    name = "native_f32_logsigmoid"
    mutants.append(("undeclared-external-call", body(name,
                    p.once(rows[name], b'"function":"native_logsigmoid_buffer_word"',
                           b'"function":"unplanned_external_fallback"'))))
    p.need(len(mutants) == 25 and len({name for name, raw in mutants}) == 25,
           "all25 complete independent source corruptions")
    outcomes = []
    for name, raw in mutants:
        p.need(raw != candidate, "each complete mutation changes real source bytes")
        errors = {}
        for label, check in (("inverse", lambda: p.recover_parent(raw)),
                             ("admission", lambda: p.verify_parent(parent, raw))):
            try:
                check()
            except (ValueError, KeyError, IndexError, AssertionError) as exc:
                errors[label] = type(exc).__name__ + ": " + str(exc)
            else:
                raise AssertionError(label + " accepted " + name)
        outcomes.append(dict(name=name, source_sha256=p.sha(raw), rejected=True, entrypoints=errors))
    p.need(all(p.read(path) == raw for path, raw in watched.items()), "all source inputs unchanged")
    report = dict(schema="heptatorch.integrated-logsigmoid-f32.source-controls.v1",
        status="PASS_SOURCE_CONTROLS_ONLY", functions=p.FUNCTIONS, source_sha256=p.sha(candidate),
        positive=positive, rejected=outcomes, source_corruptions=25, production_refusals=50,
        native_executed=False, Torch_executed=False, numerical_qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    with args.output.open("x") as stream:
        json.dump(report, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(json.dumps(dict(status=report["status"], source_corruptions=25, production_refusals=50)), flush=True)


if __name__ == "__main__":
    main()
