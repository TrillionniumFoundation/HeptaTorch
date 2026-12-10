#!/usr/bin/env python3
"""Run all frozen parent source controls and reject unsafe ownership transfers."""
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
    spec = importlib.util.spec_from_file_location("ownership_source_controls", HERE / "project.py")
    p = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = p
    exec(compile((HERE / "project.py").read_bytes(), str(HERE / "project.py"), "exec",
                 dont_inherit=True, optimize=0), p.__dict__)
    watched = p.verify_inputs()
    parent = p.read(args.parent_source.resolve(strict=True), p.PARENT)
    fixed = p.read(args.fixed858_source.resolve(strict=True), p.FIXED858)
    candidate = p.apply_extension(parent)
    positive = p.verify_complete(fixed, candidate)
    p.need(positive["complete_source_inverse_chain_verified"], "complete ownership ancestry")
    inherited = args.output.parent / "inherited-source-controls"
    inherited.mkdir(parents=True, exist_ok=False)
    old_parent = p.parent_module().recover_parent(parent)
    parent_input = inherited / "original1027.hepta"
    parent_input.write_bytes(old_parent)
    inherited_report = inherited / "report.json"
    argv = [sys.executable, "-I", "-S", "-B",
            str(p.RUNTIME / "integrated_activation1052/source_controls.py"),
            "--parent-source", str(parent_input), "--fixed858-source", str(args.fixed858_source),
            "--output", str(inherited_report)]
    started = time.monotonic()
    with (inherited / "stdout").open("xb") as out, (inherited / "stderr").open("xb") as err:
        child = subprocess.run(argv, cwd=p.ROOT, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                               timeout=1800, check=False)
    process = dict(argv=argv, cwd=str(p.ROOT), exit_code=child.returncode,
                   seconds=time.monotonic()-started, stdout_EOF=True, stderr_EOF=True,
                   stdout_sha256=p.sha((inherited / "stdout").read_bytes()),
                   stderr_sha256=p.sha((inherited / "stderr").read_bytes()))
    (inherited / "process.json").write_text(json.dumps(process, sort_keys=True, indent=2)+"\n")
    p.need(child.returncode == 0, "all unchanged frozen parent source controls")
    original = json.loads(p.read(inherited_report.resolve(strict=True)))
    p.need(original["status"] == "PASS_SOURCE_CONTROLS_ONLY"
           and original["source_sha256"] == p.PARENT and original["functions"] == 1052
           and original["corrupted_candidates"] == 50 and original["production_refusals"] == 100
           and original["all_inputs_unchanged"] is True
           and parent_input.read_bytes() == old_parent, "complete original50 production refusals")
    mutants = [
        ("missing-consumed-incoming-release", parent),
        ("releases-cache-instead-of-consumed-value", p.once(candidate,
             b'{"function":"incoming_drop_value"}\n  ownership_zero',
             b'{"function":"incoming_drop_cache"}\n  ownership_zero')),
        ("releases-target-instead-of-consumed-parent", p.once(candidate,
             b"call(ors,orp)", b"call(ors,ort)")),
        ("ignores-release-failure", p.once(candidate,
             b"branch ownership_failed b1(ors) b2(ors,ort,orw,ord)",
             b"branch ownership_failed b2(ors,ort,orw,ord) b2(ors,ort,orw,ord)")),
        ("release-on-wrong-outgoing-edge", p.once(candidate,
             b'second_edge:u64 = const() {"value":1}', b'second_edge:u64 = const() {"value":0}')),
        ("release-on-wrong-graph", p.once(candidate,
             b'tanh_operation:u64 = const() {"value":73}', b'tanh_operation:u64 = const() {"value":72}')),
    ]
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
                raise AssertionError("production reader accepted ownership corruption: " + label)
        controls.append(dict(name=label, source_sha256=p.sha(damaged), production_refusals=errors))
    p.need(all(p.read(path) == raw for path, raw in watched.items()), "all frozen source inputs unchanged")
    report = dict(schema="heptatorch.integrated-activation1052-ownership.source-controls.v1",
        status="PASS_SOURCE_CONTROLS_ONLY", source_sha256=p.sha(candidate), functions=1052,
        positive=positive, inherited_controls=original, inherited_process=process,
        inherited_corrupted_candidates=50, ownership_corrupted_candidates=len(controls),
        corrupted_candidates=50+len(controls), production_refusals=100+2*len(controls),
        controls=controls, all_inputs_unchanged=True, native_runtime_executed=False,
        Torch_executed=False, numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    with args.output.open("x") as stream:
        json.dump(report, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(json.dumps({key:report[key] for key in ("status","source_sha256","functions",
                     "corrupted_candidates","production_refusals")}), flush=True)


if __name__ == "__main__":
    main()
