#!/usr/bin/env python3
"""Retain all 56 parent corruptions and reject native layout/preflight corruptions."""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source", "fixed858-source", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location("ownership_layout_source_controls", HERE / "project.py")
    p = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = p
    exec(compile((HERE / "project.py").read_bytes(), str(HERE / "project.py"), "exec",
                 dont_inherit=True, optimize=0), p.__dict__)
    watched = p.verify_inputs()
    parent = p.read(args.parent_source.resolve(strict=True), p.PARENT)
    fixed = p.read(args.fixed858_source.resolve(strict=True), p.FIXED858)
    candidate = p.apply_extension(parent)
    positive = p.verify_complete(fixed, candidate)
    p.need(positive["complete_source_inverse_chain_verified"], "complete layout ancestry")
    inherited = args.output.parent / "inherited-source-controls"
    inherited.mkdir(parents=True, exist_ok=False)
    old_parent = p.parent_module().recover_parent(parent)
    parent_input = inherited / "original1052.hepta"
    parent_input.write_bytes(old_parent)
    inherited_report = inherited / "report.json"
    argv = [sys.executable, "-I", "-S", "-B",
            str(p.RUNTIME / p.PARENT_DIRECTORY / "source_controls.py"),
            "--parent-source", str(parent_input), "--fixed858-source", str(args.fixed858_source),
            "--output", str(inherited_report)]
    started = time.monotonic()
    with (inherited / "stdout").open("xb") as out, (inherited / "stderr").open("xb") as err:
        child = subprocess.run(argv, cwd=p.ROOT, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                               timeout=7200, check=False)
    process = dict(argv=argv, cwd=str(p.ROOT), exit_code=child.returncode,
                   seconds=time.monotonic()-started, stdout_EOF=True, stderr_EOF=True,
                   stdout_sha256=p.sha((inherited / "stdout").read_bytes()),
                   stderr_sha256=p.sha((inherited / "stderr").read_bytes()))
    (inherited / "process.json").write_text(json.dumps(process, sort_keys=True, indent=2)+"\n")
    p.need(child.returncode == 0, "all unchanged frozen ownership source controls")
    original = json.loads(p.read(inherited_report.resolve(strict=True)))
    p.need(original["status"] == "PASS_SOURCE_CONTROLS_ONLY"
           and original["source_sha256"] == p.PARENT and original["functions"] == 1052
           and original["corrupted_candidates"] == 56 and original["production_refusals"] == 112
           and original["all_inputs_unchanged"] is True
           and parent_input.read_bytes() == old_parent, "complete original56 production refusals")
    actual = p.bodies(candidate)
    def body_change(name, before, after):
        raw = actual[name]
        return p.once(candidate, raw, p.once(raw, before, after))
    mutants = [("missing-layout-extension", parent)]
    for name, before, after in p.splices():
        mutants.append(("missing-route-"+name, body_change(name, after, before)))
    mutants.extend([
        ("allows-active-source-cache-reuse", body_change("incoming_can_accumulate",
             b'compare.eq(source_incoming,source_zero)', b'compare.ne(source_incoming,source_zero)')),
        ("counts-same-source-cache-twice", body_change("incoming_can_accumulate",
             b'compare.eq(source_descriptor,source_target_descriptor)',
             b'compare.ne(source_descriptor,source_target_descriptor)')),
        ("counts-missing-source-cache-hold", body_change("incoming_can_accumulate",
             b'bool.and(source_has_hold,source_canonical_matches)',
             b'bool.or(source_has_hold,source_canonical_matches)')),
        ("ignores-extra-physical-storage-refs", body_change("incoming_can_accumulate",
             b'compare.eq(source_actual_refs,screxpected)',
             b'compare.ge(source_actual_refs,screxpected)')),
        ("fresh-sum-retains-offset-alias-word", body_change("tanhshrink_previous_incoming_merge_edge",
             b'fresh_sum_alias_bytes:u64 = const() {"value":32}',
             b'fresh_sum_alias_bytes:u64 = const() {"value":24}')),
        ("fresh-sum-keeps-contribution-version-mode", body_change("tanhshrink_previous_incoming_merge_edge",
             b'call(fss,fresh_sum_version_at,fresh_sum_empty)',
             b'call(fss,fresh_sum_version_at,fresh_sum_owned)')),
        ("wrong-mul-graph-domain", body_change("native_f32_mul_same_shape_operand",
             b'multiply:u64 = const() {"value":3}', b'multiply:u64 = const() {"value":4}')),
        ("wrong-mul-opposite-operand", body_change("native_f32_mul_same_shape_operand",
             b'select(first,right,left)', b'select(first,left,right)')),
        ("omits-target-shape-admission", body_change("native_f32_mul_same_shape_operand",
             b'call(tss,tsn,tst)', b'call(tss,tsn,tso)')),
        ("mul-layout-reads-target-instead-of-other", body_change("native_f32_mul_same_shape_layout",
             b'call(s,saved) {"function":"dptr"}', b'call(s,parent) {"function":"dptr"}')),
        ("missing-new-preflight", body_change("incoming_mark_preserve_targets",
             b'{"function":"native_incoming_mark_merge_preserve_targets"}',
             b'{"function":"layout_previous_incoming_mark_preserve_targets"}')),
        ("temporary-marker-becomes-unallocated-pointer", body_change("native_incoming_mark_merge_preserve_targets",
             b'temporary_mark:u64 = const() {"value":2}', b'temporary_mark:u64 = const() {"value":3}')),
        ("cleanup-clears-real-preserve-mark", body_change("native_incoming_mark_merge_preserve_targets",
             b'two_cleanup:u64 = const() {"value":2}', b'two_cleanup:u64 = const() {"value":1}')),
        ("accepts-unknown-marker-state", body_change("native_incoming_mark_merge_preserve_targets",
             b'compare.le(old_mark,maximum_mark)', b'compare.ge(old_mark,maximum_mark)')),
        ("target-epoch-admission-reversed", body_change("native_incoming_mark_merge_preserve_targets",
             b'compare.eq(target_actual_epoch,te_epoch)', b'compare.ne(target_actual_epoch,te_epoch)')),
        ("empty-target-filter-reversed", body_change("native_incoming_mark_merge_preserve_targets",
             b'compare.eq(target_numel,zero_numel)', b'compare.ne(target_numel,zero_numel)')),
        ("cleanup-clears-unrelated-epoch", body_change("native_incoming_mark_merge_preserve_targets",
             b'compare.eq(cleanup_actual_epoch,ce_epoch)', b'compare.ne(cleanup_actual_epoch,ce_epoch)')),
    ])
    controls = []
    for label, damaged in mutants:
        p.need(damaged != candidate, "actual complete source corruption: " + label)
        errors = {}
        for name, check in (("recover_parent", lambda: p.recover_parent(damaged)),
                            ("verify_parent", lambda: p.verify_parent(parent, damaged))):
            try:
                check()
            except (ValueError, KeyError, IndexError) as exc:
                errors[name] = type(exc).__name__ + ": " + str(exc)
            else:
                raise AssertionError("production reader accepted native layout corruption: " + label)
        controls.append(dict(name=label, source_sha256=p.sha(damaged), production_refusals=errors))
    p.need(len(controls) == 21 and all(p.read(path) == raw for path, raw in watched.items()),
           "all 21 layout controls and unchanged complete source inputs")
    report = dict(schema="heptatorch.integrated-activation1052-ownership-layout.source-controls.v1",
        status="PASS_SOURCE_CONTROLS_ONLY", source_sha256=p.sha(candidate), functions=p.function_count(),
        positive=positive, inherited_controls=original, inherited_process=process,
        inherited_corrupted_candidates=56, layout_corrupted_candidates=len(controls),
        corrupted_candidates=56+len(controls), production_refusals=112+2*len(controls),
        controls=controls, all_inputs_unchanged=True, native_runtime_executed=False,
        Torch_executed=False, numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    with args.output.open("x") as stream:
        json.dump(report, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(json.dumps({key:report[key] for key in ("status","source_sha256","functions",
                     "corrupted_candidates","production_refusals")}), flush=True)


if __name__ == "__main__":
    main()
