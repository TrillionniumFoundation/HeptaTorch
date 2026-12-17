"""Explicit bounded gate phases around the unchanged exact-PID process supervisor."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location("inplace_resource_common", HERE / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
ORIGINAL = ROOT / "tools/ci/common2699_original_groups_v1/resource.py"
ORIGINAL_SHA = "20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"
KINDS = {"native": ("run.py", "native"), "pure": ("replay.py", "report.json"),
         "build-admission": ("observe_build.py", "binding")}


def original_resource():
    c.need(c.identity(ORIGINAL)["sha256"] == ORIGINAL_SHA, "whole fixed original resource reader")
    result = c.load(ORIGINAL, "inplace_original_complete_resource")
    result.derived_process()
    return result


def limits(kind):
    c.need(kind in KINDS, "one explicit complete phase")
    return dict(schema="heptatorch.inplace-not.full-gate-resource.v1", kind=kind,
        startup_disk_bytes=900000000, disk_reserve_bytes=512 << 20,
        startup_memory_bytes=2 << 30, memory_reserve_bytes=512 << 20,
        group_output_cap_bytes=256 << 20, stop_before_group_bytes=224 << 20,
        sample_interval_seconds=0.25, timeout_seconds=3600,
        full_original_reference_and_native_and_Owner_predicates_modified=False,
        original_exact_PID_cleanup_and_stream_logic_modified=False,
        original_other_execution_profiles_modified=False,
        budget_scope="one complete 630-case native phase, complete raw replay, or whole nine-cold admission")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--kind", choices=tuple(KINDS), required=True)
    parser.add_argument("--scope", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan", action="store_true")
    mode.add_argument("--execute", action="store_true")
    parser.add_argument("argv", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    c.need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__, "isolated process observer with all assertions")
    original = original_resource()
    command = args.argv[1:] if args.argv[:1] == ["--"] else args.argv
    scope = args.scope.absolute()
    script, output_name = KINDS[args.kind]
    c.need(len(command) > 5 and Path(command[0]).resolve() == Path(sys.executable).resolve()
           and command[1:4] == ["-I", "-S", "-B"] and Path(command[4]).absolute() == HERE / script,
           "exact complete original phase entry and actual interpreter, no alternate producer")
    c.need(command.count("--output") == 1 and
           Path(command[command.index("--output") + 1]).absolute() == scope / output_name,
           "all newly generated output lives inside the measured fresh scope")
    c.need(not scope.exists() and scope.parent.is_dir(), "fresh phase scope under an existing real filesystem")
    profile = limits(args.kind)
    initial = original.observation(scope.parent, scope)
    request = dict(schema="heptatorch.inplace-not.full-gate-process-request.v1", kind=args.kind,
        argv=command, scope=str(scope), actual_output=str(scope / output_name), profile=profile,
        initial=initial, original_resource=dict(path=str(ORIGINAL), **c.identity(ORIGINAL)),
        wrapper=dict(path=str(Path(__file__)), **c.identity(Path(__file__))),
        complete_original_process_inverse=original.derived_process()[1],
        source_only_plan=args.plan)
    if args.plan:
        print(json.dumps(request, sort_keys=True, indent=2))
        return
    scope.mkdir(parents=False, exist_ok=False)
    control = scope / "control"
    control.mkdir()
    c.save(control / "request.json", request)
    c.need(original.violation(initial, profile, startup=True) is None, "unchanged explicit native startup budget")
    receipt = original.execute(command, control / "process", profile["timeout_seconds"],
                               scope.parent, scope, profile)
    c.save(control / "process.json", receipt)
    c.need(receipt["started"] is receipt["stdout_EOF"] is receipt["stderr_EOF"] is True
           and receipt["exit_code"] == receipt["stderr_bytes"] == 0
           and not receipt.get("resource_violation") and not receipt.get("timed_out")
           and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors")
           and receipt["running_descendants_after_cleanup"] == [],
           "complete actual process, original cleanup, both EOF streams and all resource boundaries")
    resources = c.read(control / "process/resource-report.json")
    c.need(resources["final_resource_violation"] is resources["actual_process_resource_violation"] is None,
           "complete phase remained inside the exact declared resource profile")
    terminal = dict(status="PASS_BOUNDED_COMPLETE_INPLACE_GATE_PHASE", kind=args.kind,
        process=dict(path=str(control / "process.json"), **c.identity(control / "process.json")),
        resource=dict(path=str(control / "process/resource-report.json"),
                      **c.identity(control / "process/resource-report.json")),
        actual_output=str(scope / output_name), numerical_qualification_granted_by_resource_wrapper=False,
        phase_qualification_requires_complete_original_report=True)
    c.save(control / "terminal.json", terminal)
    print(json.dumps(terminal, sort_keys=True))


if __name__ == "__main__":
    main()
