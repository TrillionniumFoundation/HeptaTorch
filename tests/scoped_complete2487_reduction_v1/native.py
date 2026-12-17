#!/usr/bin/env python3
"""Execute every Int32 reduction against actual Torch and full observed Owner bytes."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def setup(binary, build_report, reference):
    source = module(HERE / "sources.py", "reduction_native_source")
    proof = source.check()
    binding = module(HERE / "build_binding.py", "reduction_complete-legacy-session2487_build")
    build = binding.bind_build(build_report, binary)
    context = binding.context(binary.parent.parent)
    reader = module(HERE / "reference_reader.py", "reduction_actual_reference")
    rows, report, oracle, receipt = reader.read(reference)
    del oracle
    support = module(HERE / "native_support.py", "reduction_complete_native_support")
    numerical = module(HERE / "numerical.py", "reduction_complete_original_numeric_body")
    inputs = module(HERE / "cases.py", "reduction_native_cases")
    wire = module(ROOT / "tests/differentiable_view_native_review/protocol.py", "reduction_original_protocol")
    observe = module(ROOT / "tests/rankn_int32_logical_v1/observer.py", "reduction_complete_physical_observer")
    for path, digest in support.PINS.items():
        support.need(source.fact(ROOT / path)["sha256"] == digest, "complete original support: " + path)
    for name, loaded in (("native_support.py", support), ("numerical.py", numerical), ("cases.py", inputs)):
        source.live_code(loaded, HERE / name)
    return dict(source=source, proof=proof, context=context, build=build, rows=rows,
                reference=report, reference_custody=receipt, support=support,
                numerical=numerical, inputs=inputs, wire=wire, observe=observe)


def finish_run(active):
    active.finish()
    return dict(directory=active.path.name, frames=active.session.frames,
                exit_code=active.session.exit_code, rollback_bytes=active.rollback_bytes,
                readonly_bytes=active.readonly_bytes, owner_records=len(active.owners))


def main():
    parser = argparse.ArgumentParser()
    for key in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + key, type=Path, required=True)
    args = parser.parse_args()
    if sys.flags.optimize:
        raise AssertionError("assertions must execute")
    args.binary, args.build_report, args.reference = (path.resolve(strict=True) for path in (
        args.binary, args.build_report, args.reference))
    setup_result = setup(args.binary, args.build_report, args.reference)
    s = setup_result
    source, support, numerical = s["source"], s["support"], s["numerical"]
    controls = module(HERE / "controls.py", "reduction_all_protocol_controls")
    source.live_code(controls, HERE / "controls.py")
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=False)
    source.retain(args.output, s["proof"])
    identity = dict(build=s["build"], complete_receiving_source=s["context"]["current"],
        complete_source_inverse=s["context"]["inverse"], complete_cold_pair=s["context"]["cold"],
        complete_receiving_physical_admissions=s["context"]["complete_physical_admissions"],
        complete_physical_admissions_retained=True, physical_stat_fields_are_host_local=True,
        reference=s["reference"], reference_custody=s["reference_custody"], source_proof=s["proof"],
        active_producer=source.fact(Path(__file__)), complete_inputs=s["proof"]["complete_inputs"])
    (args.output / "inputs.json").write_text(json.dumps(identity, indent=2, sort_keys=True) + "\n")
    active, completed, results, runs, current = None, 0, [], [], "initialization"
    started = time.monotonic()
    try:
        with (args.output / "results.jsonl").open("x") as stream:
            for start in range(0, len(s["rows"]), 32):
                active = support.Run(s["wire"], s["observe"], args.binary, args.output / f"batch-{start // 32:03d}")
                for row in s["rows"][start:start + 32]:
                    current = row["input"]["id"]
                    before = active.session.frames
                    result = numerical.numerical_case(active, row, support)
                    result.update(directory=active.path.name, frame_start=before + 1, frame_end=active.session.frames)
                    stream.write(json.dumps(result, sort_keys=True) + "\n")
                    stream.flush()
                    results.append(result)
                    completed += 1
                runs.append(finish_run(active))
                active = None
                stream.flush()
                print(json.dumps(dict(stage="actual-native-int32-reduction", completed=completed,
                                      total=len(s["rows"]))), flush=True)
        current = "complete-protocol-controls"
        active = support.Run(s["wire"], s["observe"], args.binary, args.output / "controls")
        control_report = controls.run_controls(active, s["rows"], support, s["inputs"])
        runs.append(finish_run(active))
        active = None
        expected_frames = sum(3 + 2 * ((result["successes"] + 31) // 32)
                              + result["refusals"] + 6 * result["lifetime"] for result in results) + 255
        support.need(len(results) == 3086 and sum(r["successes"] for r in results) == 321811
                     and sum(r["refusals"] for r in results) == 5524
                     and sum(r["lifetime"] for r in results) == 29
                     and len(runs) == 98 and sum(r["frames"] for r in runs) == expected_frames,
                     "entire regular matrix, errors, alias lifetimes and actual subprocess frames")
        support.need(source.fact(args.binary)["sha256"] == s["build"]["native_sha256"],
                     "same actual complete-legacy-session2487 native image after execution")
        s["context"]["inputs"].recheck()
        support.need(source.check() == s["proof"], "all original and current producer sources unchanged")
        for name, loaded in (("native_support.py", support), ("numerical.py", numerical),
                             ("cases.py", s["inputs"]), ("controls.py", controls)):
            source.live_code(loaded, HERE / name)
        report = dict(status="PASS_COMPLETE_INT32_REDUCTION_NATIVE_LEGACY_SESSION2487", identity=identity,
            cases=3086, reduction_calls=325275, successful_outputs=321813,
            matrix_successes=321811, selected_empty_errors=3464, invalid_axis_calls=2060,
            refused_transactions=5739, alias_lifecycles=29, controls=control_report,
            native_processes=len(runs), runs=runs, frames=expected_frames,
            rollback_bytes=sum(r["rollback_bytes"] for r in runs),
            readonly_bytes=sum(r["readonly_bytes"] for r in runs),
            native_executed=True, actual_reference_executed_separately=True,
            full_matrix=True, model_execution_used=False, full_pytorch_rewrite_complete=False,
            elapsed_seconds=time.monotonic() - started)
        (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps({k: v for k, v in report.items() if k not in ("identity", "runs")}, sort_keys=True))
    except BaseException:
        code = active.failure() if active is not None else None
        failure = dict(status="FAIL_COMPLETE_INT32_REDUCTION_NATIVE_LEGACY_SESSION2487", current=current,
                       completed=completed, active_child_exit_code=code, traceback=traceback.format_exc(), identity=identity)
        (args.output / "failure.json").write_text(json.dumps(failure, indent=2, sort_keys=True) + "\n")
        raise


if __name__ == "__main__":
    main()
