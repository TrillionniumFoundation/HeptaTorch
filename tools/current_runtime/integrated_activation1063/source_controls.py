#!/usr/bin/env python3
"""Retain all77 parent controls and reject all34 Mish/early-refresh corruptions."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import subprocess
import time

HERE = Path(__file__).resolve().parent

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source", "fixed858-source", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize):
        raise ValueError("isolated unoptimized source controls")
    path = HERE / "project.py"
    spec = importlib.util.spec_from_file_location("integrated1063_source_controls", path)
    p = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), p.__dict__)
    watched = p.verify_inputs()
    parent = p.read(args.parent_source.resolve(strict=True), p.PARENT)
    fixed = p.read(args.fixed858_source.resolve(strict=True), p.FIXED858)
    candidate = p.apply_extension(parent)
    proof = p.verify_complete(fixed, candidate)
    p.need(p.recover_parent(candidate) == parent, "complete1056 byte inverse")
    inherited = args.output.parent / "inherited-source-controls"
    inherited.mkdir(parents=True, exist_ok=False)
    old_parent = p.base().recover_parent(parent)
    parent_input = inherited / "ownership1052.hepta"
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
    p.need(child.returncode == 0, "all unchanged frozen1056 ownership and layout source controls")
    original = json.loads(p.read(inherited_report.resolve(strict=True)))
    p.need(original["status"] == "PASS_SOURCE_CONTROLS_ONLY"
           and original["source_sha256"] == p.PARENT and original["functions"] == 1056
           and original["corrupted_candidates"] == 77 and original["production_refusals"] == 154
           and original["all_inputs_unchanged"] is True
           and parent_input.read_bytes() == old_parent, "complete original77 production refusals")
    rows = p.bodies(candidate)
    def changed(function,before,after):
        body=rows[function]
        damaged=p.replace(body,before,after)
        return p.replace(candidate,body,damaged)
    variants = [
        ("truncated-source",candidate[:-1]),
        ("extra-source-byte",candidate+b"\n"),
        ("changed-envelope",candidate.replace(b"heptatorch_runtime",b"invalid_runtime",1)),
        ("wrong-wire",changed("unary",b'{"value":65553}',b'{"value":65554}')),
        ("wrong-graph",changed("native_f32_mish",b'{"value":74}',b'{"value":75}')),
        ("wrong-forward-operation",changed("native_f32_mish_word",
            b'call(input,tanh_softplus) {"function":"mulf"}',
            b'call(input,tanh_softplus) {"function":"divf"}')),
        ("wrong-backward-accumulation",changed("native_f32_mish_backward_word",
            b'call(weighted,complement,tanh_softplus) {"function":"fmaf"}',
            b'call(weighted,one,tanh_softplus) {"function":"fmaf"}')),
        ("wrong-vector-exp-phase",changed("native_f32_mish_word",
            b'call(input,phase) {"function":"native_softplus_phase_exp"}',
            b'call(input,input) {"function":"native_softplus_phase_exp"}')),
        ("wrong-small-tanh-limit",changed("native_f32_mish_tanh_word",
            b'  small_limit:u64 = const() {"value":1040187392}',
            b'  small_limit:u64 = const() {"value":0}')),
        ("missing-early-view-refresh",changed("native_f32_mish",
            b'call(s0,x0) {"function":"to_view_refresh"}',b'const() {"value":1}')),
        ("missing-input-parent",changed("native_f32_mish",
            b'call(sr,yr2,graph_operation,xr,zr) {"function":"record"}',
            b'call(sr,yr2,graph_operation,zr,zr) {"function":"record"}')),
        ("spurious-second-parent",changed("native_f32_mish",
            b'call(sr,yr2,graph_operation,xr,zr) {"function":"record"}',
            b'call(sr,yr2,graph_operation,xr,xr) {"function":"record"}')),
        ("wrong-saved-input",changed("native_f32_mish_backward",
            b'call(se,xe,ie) {"function":"tget"}',
            b'call(se,ye,ie) {"function":"tget"}')),
    ]
    for name in sorted(p.ADDED):
        variants.append(("missing-" + name, candidate.replace(rows[name], b"", 1)))
    for name, before, operation, previous, ending in p.HOOKS:
        variants.append(("removed-" + name, candidate.replace(p.addition(operation, previous, ending), before, 1)))
    for name, before, after in p.EXTRA_HOOKS:
        variants.append(("removed-layout-" + name, candidate.replace(after, before, 1)))
    for function in p.REFRESH_FUNCTIONS:
        body = rows[function]
        variants.extend([
            ("missing-early-refresh-" + function,
             p.replace(candidate, body, p.unrefresh_body(function, body))),
            ("skips-real-refresh-" + function, changed(function,
             b'call(early_s,early_x) {"function":"to_view_refresh"}',
             b'const() {"value":1}')),
            ("reverses-refresh-error-branch-" + function, changed(function,
             b'compare.eq(early_result,early_zero)',
             b'compare.ne(early_result,early_zero)')),
        ])
    results = []
    for name, damaged in variants:
        p.need(damaged != candidate, "actual source corruption: " + name)
        rejected = 0
        for reader in (lambda: p.recover_parent(damaged), lambda: p.verify_parent(parent, damaged)):
            try:
                reader()
            except (ValueError, KeyError):
                rejected += 1
            else:
                raise AssertionError("corrupted source admitted: " + name)
        results.append(dict(name=name, rejected_by_production_readers=rejected, sha256=p.sha(damaged)))
    p.need(len(results) == 34 and all(row["rejected_by_production_readers"] == 2 for row in results),
           "all34 integration corruptions and68 actual production refusals")
    p.need(all(p.read(path) == raw for path, raw in watched.items()), "all source inputs unchanged")
    report = dict(schema="heptatorch.integrated-activation1063.source-controls.v1", status="PASS_SOURCE_CONTROLS_ONLY",
        functions=p.FUNCTIONS, source_sha256=p.sha(candidate), source_proof=proof,
        inherited_controls=original, inherited_process=process,
        inherited_corrupted_candidates=77, integration_corrupted_candidates=34,
        corrupted_candidates=111, production_refusals=222,
        controls=results, all_inputs_unchanged=True, native_runtime_executed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(report, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps(dict(status=report["status"], functions=p.FUNCTIONS, controls=len(results))), flush=True)

if __name__ == "__main__":
    main()
