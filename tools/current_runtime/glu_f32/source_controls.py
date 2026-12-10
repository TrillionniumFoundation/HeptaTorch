#!/usr/bin/env python3
"""Run every frozen1063 source refusal and GLU-specific source corruptions."""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent


def corruptions(p, candidate):
    rows = p.bodies(candidate)
    def changed(function, before, after):
        body = rows[function]
        return p.replace(candidate, body, p.replace(body, before, after))
    variants = [
        ("truncated-source", candidate[:-1]),
        ("extra-source-byte", candidate + b"\n"),
        ("changed-envelope", candidate.replace(b"heptatorch_runtime", b"invalid_runtime", 1)),
        ("wrong-wire", changed("native_parameterized_elu_unary", b'{"value":65554}', b'{"value":65555}')),
        ("wrong-graph", changed("native_f32_glu", b'{"value":75}', b'{"value":76}')),
        ("wrong-dtype-admission", changed("native_parameterized_elu_unary", b'"function":"valid_f32"', b'"function":"valid"')),
        ("wrong-dim-payload", changed("native_parameterized_elu_unary", b'dim_offset:u64 = const() {"value":24}', b'dim_offset:u64 = const() {"value":32}')),
        ("missing-early-refresh", changed("native_f32_glu", b'call(sr,xr) {"function":"to_view_refresh"}', b'const() {"value":1}')),
        ("reversed-scalar-refusal", changed("native_f32_glu", b'compare.eq(rank,zero)', b'compare.ne(rank,zero)')),
        ("negative-axis-wrong-rank", changed("native_f32_glu", b'int.add.wrap(dn,rn)', b'int.sub.wrap(dn,rn)')),
        ("reversed-odd-refusal", changed("native_f32_glu", b'compare.ne(remainder,zero_e)', b'compare.eq(remainder,zero_e)')),
        ("wrong-halving", changed("native_f32_glu", b'int.div.checked(size,two)', b'int.mul.wrap(size,two)')),
        ("wrong-half-axis-shape", changed("native_f32_glu", b'select(selected,hd,original)', b'select(selected,original,hd)')),
        ("missing-saved-parent", changed("native_f32_glu", b'call(sg,yg,graph,xg,zg)', b'call(sg,yg,graph,zg,zg)')),
        ("wrong-forward-right-half", changed("native_f32_glu", b'int.add.wrap(left_index,hf)', b'int.add.wrap(left_index,left_index)')),
        ("wrong-backward-c-strides", changed("native_f32_glu_full_c_stride", b'compare.gt(size,one_d)', b'compare.lt(size,one_d)')),
        ("overwrites-owner-slot-identity", changed("native_f32_glu", b'axis_offset:u64 = const() {"value":176}', b'axis_offset:u64 = const() {"value":192}')),
        ("wrong-sigmoid-coalescing", changed("native_f32_glu_backward_phase", b'int.mul.wrap(nc,rsc)', b'int.add.wrap(nc,rsc)')),
        ("wrong-forward-operation", changed("native_f32_glu_word", b'"function":"mulf"', b'"function":"divf"')),
        ("wrong-sigmoid-denominator", changed("native_f32_glu_sigmoid_word", b'"function":"addf"', b'"function":"subf"')),
        ("wrong-right-derivative", changed("native_f32_glu_backward_right_word", b'"function":"subf"', b'"function":"addf"')),
        ("wrong-left-derivative", changed("native_f32_glu_backward_left_word", b'"function":"mulf"', b'"function":"divf"')),
        ("wrong-backward-saved-input", changed("native_f32_glu_backward", b'input_offset:u64 = const() {"value":48}', b'input_offset:u64 = const() {"value":56}')),
        ("wrong-backward-right-index", changed("native_f32_glu_backward", b'int.add.wrap(left_index,he)', b'int.add.wrap(left_index,left_index)')),
        ("lost-right-gradient", changed("native_f32_glu_backward", b'call(se,xe,right_index,right_grad)', b'call(se,xe,left_index,right_grad)')),
        ("wrong-backward-sigmoid-phase", changed("native_f32_glu_backward", b'call(se,pe,qe,ie)', b'call(se,qe,pe,ie)')),
        ("full-shape-contiguous-shortcut", changed("native_f32_glu_output_layout", b'call(s,y,strides)', b'call(s,x,strides)')),
        ("wrong-layout-axis-order", changed("native_f32_glu_output_layout", b'call(si,pi,sti,sti)', b'call(si,sti,pi,pi)')),
        ("wrong-half-block-product", changed("native_f32_glu_half_block", b'int.mul.wrap(prod,extent)', b'int.add.wrap(prod,extent)')),
        ("wrong-input-index-block", changed("native_f32_glu_left_index", b'int.mul.wrap(half_block,two)', b'int.add.wrap(half_block,two)')),
        ("wrong-backward-dispatch", changed("partial_apply_node", b'{"value":75}', b'{"value":76}')),
    ]
    for name in sorted(p.ADDED):
        variants.append(("missing-" + name, p.replace(candidate, rows[name], b"")))
    for name, before, operation, ending in p.HOOKS:
        variants.append(("missing-hook-" + name, p.replace(candidate, p.addition(operation, ending), before)))
    for name, before, after in p.EXTRA_HOOKS:
        variants.append(("missing-preserve-" + name, p.replace(candidate, after, before)))
    p.need(len(variants) == 49 and len({name for name, _ in variants}) == 49,
           "all49 distinct GLU source corruptions")
    return variants


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source", "fixed858-source", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize):
        raise ValueError("isolated unoptimized source controls")
    path = HERE / "project.py"
    spec = importlib.util.spec_from_file_location("glu_source_controls", path)
    p = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), p.__dict__)
    watched = p.verify_inputs()
    parent = p.read(args.parent_source.resolve(strict=True), p.PARENT)
    fixed = p.read(args.fixed858_source.resolve(strict=True), p.FIXED858)
    candidate = p.apply_extension(parent)
    proof = p.verify_complete(fixed, candidate)
    p.need(p.recover_parent(candidate) == parent, "complete1063 byte inverse")
    inherited = args.output.parent / "inherited-source-controls"
    inherited.mkdir(parents=True, exist_ok=False)
    old_parent = p.base().recover_parent(parent)
    parent_input = inherited / "ownership-layout1056.hepta"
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
    p.need(child.returncode == 0, "all unchanged frozen1063 source controls")
    original = json.loads(p.read(inherited_report.resolve(strict=True)))
    p.need(original["status"] == "PASS_SOURCE_CONTROLS_ONLY"
           and original["source_sha256"] == p.PARENT and original["functions"] == 1063
           and original["corrupted_candidates"] == 111 and original["production_refusals"] == 222
           and original["all_inputs_unchanged"] is True
           and parent_input.read_bytes() == old_parent, "complete original111 production refusals")
    results = []
    for name, damaged in corruptions(p, candidate):
        p.need(damaged != candidate, "actual corruption: " + name)
        rejected = 0
        for reader in (lambda: p.recover_parent(damaged), lambda: p.verify_parent(parent, damaged)):
            try:
                reader()
            except (ValueError, KeyError):
                rejected += 1
            else:
                raise AssertionError("corrupt source admitted: " + name)
        results.append(dict(name=name, rejected_by_production_readers=rejected, sha256=p.sha(damaged)))
    p.need(len(results) == 49 and all(r["rejected_by_production_readers"] == 2 for r in results),
           "all49 GLU corruptions and98 actual production refusals")
    p.need(all(p.read(path) == raw for path,raw in watched.items()), "all complete inputs unchanged")
    report = dict(schema="heptatorch.glu-f32.source-controls.v1", status="PASS_SOURCE_CONTROLS_ONLY",
        functions=p.FUNCTIONS, source_sha256=p.sha(candidate), source_proof=proof,
        inherited_controls=original, inherited_process=process,
        inherited_corrupted_candidates=111, glu_corrupted_candidates=49,
        corrupted_candidates=160, production_refusals=320, controls=results,
        all_inputs_unchanged=True, native_runtime_executed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(report, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps(dict(status=report["status"], functions=p.FUNCTIONS, controls=len(results))), flush=True)


if __name__ == "__main__":
    main()
