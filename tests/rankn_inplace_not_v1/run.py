"""Full native opcode60028 population with literal reference and complete custody."""
import argparse
import json
from pathlib import Path
import sys
import traceback
import importlib.util

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("inplace_run_common", HERE / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


def arguments(parser):
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--reference-control", type=Path, required=True)
    parser.add_argument("--reference-lock", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    binding = c.load(HERE / "binding.py", "inplace_cli_complete_binding")
    binding.arguments(parser)
    return binding


def normalized(value):
    return json.loads(json.dumps(value, sort_keys=True))


def execute(args, binding):
    c.need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__, "isolated native test reader with all assertions")
    args.output = args.output.absolute()
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "sessions").mkdir()
    current = None
    results, sessions = [], []
    completed_controls = {}
    try:
        binding.configure(args)
        sources = sorted(set(c.source_paths()) | set(binding.source_paths(args)) | {args.reference_lock.absolute()})
        captured = c.capture(sources, args.output / "producer")
        c.save(args.output / "input-files.json", captured)
        before = binding.bind(args)
        c.save(args.output / "complete-build-before.json", before)
        reference = c.load(HERE / "reference.py", "inplace_run_complete_actual_reference")
        rows, reference_before = reference.read(args.reference, args.reference_control, args.reference_lock)
        c.save(args.output / "complete-reference-before.json", reference_before)
        for name, directory in (("reference-original", args.reference), ("reference-control-original", args.reference_control)):
            originals = [p for p in Path(directory).rglob("*") if p.is_file()]
            c.save(args.output / (name + "-map.json"), c.capture(originals, args.output / name))
        modules = c.helpers()
        native = c.load(HERE / "native.py", "inplace_run_native_predicates")
        controls = c.load(HERE / "controls.py", "inplace_run_complete_controls")
        allocator = controls.allocator_domain(Path(args.build_report).parent.parent / "aggregate.hepta")
        c.save(args.output / "allocator-domain.json", allocator)
        planned = native.population(rows)
        c.save(args.output / "cases.json", [dict(id=row["id"], operator=row["operator"], source_kind=kind,
            complete_reference_sha256=c.sha(json.dumps(row, sort_keys=True, separators=(",", ":")).encode())) for row, kind in planned])
        cas = modules["cas"].Writer(args.output / "owner-cas")

        def new_session(name):
            return modules["support"].Run(args.binary, args.output / "sessions" / name, cas, modules["wire"], modules["observer"])

        def finish(run):
            terminal = run.finish()
            sessions.append(dict(terminal, name=run.path.name))
            return terminal

        with (args.output / "cases.jsonl").open("x") as stream:
            for index, (row, kind) in enumerate(planned):
                current = new_session(f"case-{index:04d}")
                result = native.execute(current, row, source_kind=kind)
                finish(current)
                result = normalized(dict(result, session=current.path.name))
                stream.write(json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n")
                stream.flush()
                results.append(result)
                current = None
                if (index + 1) % 40 == 0:
                    print(json.dumps(dict(completed_cases=index + 1, planned_cases=len(planned)), sort_keys=True), flush=True)
        current = new_session("protocol")
        completed_controls["protocol"] = normalized(controls.protocol(current, rows))
        finish(current)
        c.save(current.path / "result.json", completed_controls["protocol"])
        current = None
        for action in (1, 2):
            current = new_session(f"oom-action-{action}")
            result = normalized(controls.resource_case(current, rows, action, modules["pure"]))
            finish(current)
            c.save(current.path / "result.json", result)
            completed_controls[f"oom_action_{action}"] = result
            current = None
        c.save(args.output / "owner-cas-report.json", cas.report())
        c.save(args.output / "sessions.json", sessions)
        c.save(args.output / "controls.json", completed_controls)
        _, reference_after = reference.read(args.reference, args.reference_control, args.reference_lock)
        c.save(args.output / "complete-reference-after.json", reference_after)
        c.need(reference_before == reference_after, "complete actual reference and loaded physical libraries unchanged across native execution")
        after = binding.bind(args)
        c.save(args.output / "complete-build-after.json", after)
        c.need(before == after, "complete ninth build plus unchanged original eight-build admission before and after")
        c.recheck(captured, args.output / "producer")
        for name in ("reference-original", "reference-control-original"):
            c.recheck(c.read(args.output / (name + "-map.json")), args.output / name)
        calls = sum(len(result["events"]) for result in results)
        successes = sum(event["expected_status"] == 0 for result in results for event in result["events"])
        failures = calls - successes
        c.need(len(results) == 630 and len(sessions) == 633 and calls == 1260 and successes == 1228 and failures == 32,
               "entire fixed root/view/actual success and error population; no skipped session")
        files = c.inventory(args.output)
        c.save(args.output / "native-files.json", files)
        report = dict(schema="heptatorch.inplace-not.full-native.v1",
            status="PASS_ALL289_ACTUAL_RECIPES_INPLACE_ALIASES_AND_COMPLETE_OWNER_CONTROLS",
            original_reference_recipes=289, original_reference_records=578, original_actual_Torch_calls=1156,
            native_cases=630, main_root_cases=578, added_real_view_cases=52,
            native_literal_matching_calls=calls, successful_literal_calls=successes, expected_zero_stride_refusals=failures,
            complete_sessions=len(sessions), complete_frames=sum(s["frames"] for s in sessions),
            complete_owner_observations=sum(s["owner_observations"] for s in sessions),
            complete_rollback_bytes=sum(s["rollback_bytes"] for s in sessions),
            complete_readonly_bytes=sum(s["readonly_bytes"] for s in sessions),
            literal_results=results, sessions=sessions, controls=completed_controls, owner_cas=cas.report(),
            complete_build=before, source_sha256=before["source_sha256"], native_sha256=before["native_sha256"],
            complete_reference=reference_before, complete_allocator_domain=allocator, source_files=captured,
            complete_native_files=len(files), complete_native_bytes=sum(row["bytes"] for row in files.values()),
            native_file_inventory=c.identity(args.output / "native-files.json"),
            complete_build_before=c.identity(args.output / "complete-build-before.json"),
            complete_build_after=c.identity(args.output / "complete-build-after.json"),
            complete_reference_before=c.identity(args.output / "complete-reference-before.json"),
            complete_reference_after=c.identity(args.output / "complete-reference-after.json"),
            all_original_inputs_unchanged=True, actual_Torch_executed_this_run=False,
            pure_owner_replay_completed=False, full_pytorch_rewrite_complete=False)
        c.save(args.output / "report.json", report)
        return report
    except BaseException:
        error = traceback.format_exc()
        cleanup = None
        if current is not None:
            try:
                current.failure()
            except BaseException:
                cleanup = traceback.format_exc()
        c.save(args.output / "failure.json", dict(status="FAIL_NATIVE_ATTEMPT_RETAINED", completed_cases=len(results),
            completed_sessions=sessions, completed_controls=completed_controls, traceback=error, cleanup_traceback=cleanup))
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    binding = arguments(parser)
    args = parser.parse_args()
    report = execute(args, binding)
    print(json.dumps({key: report[key] for key in ("status", "native_cases", "native_literal_matching_calls", "complete_sessions", "complete_frames", "complete_owner_observations")}, sort_keys=True))


if __name__ == "__main__":
    main()
