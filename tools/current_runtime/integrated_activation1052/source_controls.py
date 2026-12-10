#!/usr/bin/env python3
"""Reject omitted or cross-wired component functions and shared integration routes."""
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
    spec = importlib.util.spec_from_file_location("integrated1052_source_controls", HERE / "project.py")
    p = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = p
    exec(compile((HERE / "project.py").read_bytes(), str(HERE / "project.py"), "exec",
                 dont_inherit=True, optimize=0), p.__dict__)
    watched = p.verify_inputs()
    parent = p.read(args.parent_source.resolve(strict=True), p.PARENT)
    fixed = p.read(args.fixed858_source.resolve(strict=True), p.FIXED858)
    candidate = p.apply_extension(parent)
    positive = p.verify_complete(fixed, candidate)
    p.need(positive["complete_source_inverse_chain_verified"], "all fixed component ancestry chains")
    rows, old, parts = p.bodies(candidate), p.bodies(parent), p.components(parent)
    mutants = []

    def body(name, changed):
        return p.once(candidate, rows[name], changed)

    def integer(raw):
        found = re.search(rb'"value":(-?[0-9]+)', raw)
        p.need(found is not None, "actual native integer constant to corrupt")
        return raw[:found.start(1)] + str(int(found[1]) + 1).encode() + raw[found.end(1):]

    for key in p.OPERATIONS:
        for name in p.helper_names(key):
            mutants.append(("changed-complete-helper-" + name, body(name, integer(rows[name]))))
        for name in sorted(p.aliases(key).values()):
            mutants.append(("changed-complete-fallback-" + name, body(name, integer(rows[name]))))
    for label, name, before, after in p.shared_sites():
        mutants.append(("omitted-" + label, body(name, p.once(rows[name], after, before))))

    leaf = p.bodies(parts["logsigmoid"])["logsigmoid_previous_apply_node"]
    mutants.append(("lost-inherited-SiLU-apply-route", body("logsigmoid_previous_apply_node", leaf)))
    for name in ("softsign_previous_apply_node", "tanhshrink_previous_apply_node"):
        mutants.append(("lost-component-apply-chain-" + name,
                        body(name, p.rename(old["partial_apply_node"], "partial_apply_node", name))))
    mutants.append(("lost-Softsign-unary-route", body("tanhshrink_previous_unary",
        p.rename(old["unary"], "unary", "tanhshrink_previous_unary"))))
    mutants.append(("lost-Tanhshrink-second-edge-merge", body("incoming_merge_edge", old["incoming_merge_edge"])))

    incoming = rows["to_original_incoming_describe"]
    mutants.append(("Tanhshrink-first-edge-no-longer-an-alias", body("to_original_incoming_describe",
        p.once(incoming, b"bool.and(tanhshrink_alias_selected,v22)",
               b"bool.or(tanhshrink_alias_selected,v22)"))))
    mutants.append(("Tanhshrink-first-edge-incorrect-owned-layout", body("to_original_incoming_describe",
        p.once(incoming, b"bool.and(tanhshrink_layout_match,tanhshrink_secondary)",
               b"bool.or(tanhshrink_layout_match,tanhshrink_secondary)"))))
    mutants.append(("LogSigmoid-Saved-buffer-uses-wrong-node", body("record_body",
        p.once(rows["record_body"], b"select(logsigmoid_selected,v377,logsigmoid_previous_save_b)",
               b"select(logsigmoid_selected,v364,logsigmoid_previous_save_b)"))))
    mutants.append(("fallback-edge-zero-parameter-misrouted", body("to_original_incoming_describe",
        p.once(incoming, b"logsigmoid_prior_route(v0,v1,v2,v3,v6,v8,v11,v33)",
               b"logsigmoid_prior_route(v0,v1,v2,v3,v19,v8,v11,v33)"))))
    for name in ("native_f32_silu_backward_word", "native_f32_softplus_backward_word",
                 "native_parameterized_leaky_incoming_layout"):
        mutants.append(("changed-inherited-helper-" + name, body(name, integer(rows[name]))))
    missing = "native_logsigmoid_buffer_word"
    mutants.append(("missing-complete-native-helper", candidate.replace(rows[missing], b"", 1)))
    names = list(rows)
    names[-1], names[-2] = names[-2], names[-1]
    mutants.append(("reordered-component-functions", p.ENVELOPE + b"".join(rows[name] for name in names)))
    mutants.append(("duplicate-native-function", candidate + rows[missing]))
    mutants.append(("undeclared-native-function", candidate + p.rename(rows[missing], missing, "unplanned_helper")))
    mutants.append(("truncated-complete-source", candidate[:-1]))
    mutants.append(("wrong-native-envelope", b"corrupt\n" + candidate))
    p.need(len(mutants) == 50 and len({name for name, _ in mutants}) == 50,
           "all50 distinct complete source corruptions")
    controls = []
    for label, damaged in mutants:
        p.need(damaged != candidate, "actual full source mutation: " + label)
        errors = {}
        for name, reader in (("recover_parent", lambda: p.recover_parent(damaged)),
                             ("verify_parent", lambda: p.verify_parent(parent, damaged))):
            try:
                reader()
            except (ValueError, KeyError, IndexError) as exc:
                errors[name] = type(exc).__name__ + ": " + str(exc)
            else:
                raise AssertionError("production reader accepted source corruption: " + label + "/" + name)
        controls.append(dict(name=label, source_sha256=p.sha(damaged), production_refusals=errors))
    p.need(all(p.read(path) == raw for path, raw in watched.items()), "all complete original and new inputs unchanged")
    report = dict(schema="heptatorch.integrated-activation1052.source-controls.v1",
        status="PASS_SOURCE_CONTROLS_ONLY", source_sha256=p.sha(candidate), functions=len(rows),
        positive=positive, corrupted_candidates=len(controls), production_refusals=2 * len(controls),
        controls=controls, all_inputs_unchanged=True, native_runtime_executed=False,
        Torch_executed=False, numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(report, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "functions",
                     "corrupted_candidates", "production_refusals")}), flush=True)


if __name__ == "__main__":
    main()
