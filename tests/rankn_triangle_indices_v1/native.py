#!/usr/bin/env python3
"""Execute the complete bounded native triangular-index population."""
import argparse
import importlib.util
import json
from pathlib import Path
import traceback
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("indices_fixed_verifier",HERE/"verify.py")
verify=importlib.util.module_from_spec(spec)
spec.loader.exec_module(verify)
ROOT,s,cases,reader=verify.ROOT,verify.s,verify.cases,verify.reader
bind,execute,controls,prepare=verify.bind,verify.execute,verify.controls,verify.prepare

def producer_paths():
    return sorted(set(verify.producer_paths()) | {HERE/"native.py",HERE/"replay.py"})

def population(reference_path):
    actual=cases.cases()
    boundary=cases.boundaries()
    if reference_path is None:
        return actual+boundary,[None]*(len(actual)+len(boundary)),None
    observed,reference=reader.read(reference_path.resolve(strict=True),actual)
    return actual+boundary,observed+[None]*len(boundary),reference

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("runtime", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--reference", type=Path)
    args = parser.parse_args()
    s.need(__debug__, "verification assertions enabled")
    binary, build_report = args.runtime.resolve(strict=True), args.build_report.resolve(strict=True)
    build = bind(binary, build_report)
    recipes, observed, reference = population(args.reference)
    s.need(len(observed) == len(recipes), "one complete actual reference per frozen case")
    args.output.mkdir(parents=True, exist_ok=False)
    sources = {}
    for path in producer_paths():
        raw = path.read_bytes()
        relative = str(path.relative_to(ROOT))
        sources[relative] = s.sha(raw)
        target = args.output / "producer" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    active = None
    completed, sessions = [], []

    def finish():
        nonlocal active
        active.finish()
        sessions.append(dict(directory=active.output.name, frames=active.calls,
                             owner_observations=active.owners,
                             rollback_frames=active.rollbacks,
                             exit_code=active.session.exit_code, stdout_EOF=True,
                             stderr_EOF=True, owner_storage=active.cas.report()))
        active = None

    try:
        with (args.output / "cases.jsonl").open("x") as records:
            for row, expected in zip(recipes, observed):
                if active is None:
                    output = args.output / f"batch-{len(sessions):04d}"
                    output.mkdir()
                    active = s.Runner(binary, output, owner_cas=True)
                    prepare(active)
                result = execute(active, row, expected)
                result["session"] = active.output.name
                records.write(json.dumps(result, sort_keys=True) + "\n")
                records.flush()
                completed.append(result)
                if len(completed) % 32 == 0 or len(completed) == len(recipes):
                    finish()
        output = args.output / "controls"
        output.mkdir()
        active = s.Runner(binary, output, owner_cas=True)
        prepare(active)
        control_result = controls(active)
        finish()
        s.need(bind(binary, build_report) == build, "selected source/ELF unchanged after all execution")
        s.need(all(s.sha((ROOT / path).read_bytes()) == digest
                   for path, digest in sources.items()), "complete comparison producers unchanged")
        report = dict(schema="heptatorch.rankn-triangle-indices.native.v1",
                      status="PASS_NATIVE_TRIANGLE_INDICES_DECLARED_POPULATION",
                      build=build, sources=sources, reference=reference,
                      cases=len(completed),
                      successes=sum(r["outcome"] == "success" for r in completed),
                      argument_refusals=sum(r["outcome"] == "error" for r in completed),
                      population_sha256=cases.digest(recipes),
                      controls=control_result, sessions=sessions,
                      frames=sum(x["frames"] for x in sessions),
                      owner_observations=sum(x["owner_observations"] for x in sessions),
                      rollback_frames=sum(x["rollback_frames"] for x in sessions),
                      native_executed=True, actual_torch_comparison=reference is not None,
                      actual_reference_cases=len(cases.cases()) if reference is not None else 0,
                      mathematical_boundary_cases=len(cases.boundaries()),
                      full_original_regression_executed=False, native_oom_recovery_executed=False,
                      full_pytorch_rewrite_complete=False, runtime_qualified=False)
        (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        print(json.dumps({k: v for k, v in report.items() if k not in ("sources", "sessions")},
                         sort_keys=True))
    except BaseException:
        if active is not None:
            active.session.close_input()
            active.frames.close()
            active.witnesses.close()
        (args.output / "failure.json").write_text(json.dumps(
            dict(completed=len(completed), traceback=traceback.format_exc()), indent=2) + "\n")
        raise


if __name__ == "__main__":
    main()
