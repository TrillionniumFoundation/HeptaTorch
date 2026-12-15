#!/usr/bin/env python3
"""One original native case or complete pure replay in a short-lived process."""
import argparse
import json
from pathlib import Path
import resource
import struct
import sys
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gate_support import HERE, ORIGINAL, SELECTED, Inputs, dump, frozen, identity, module, need, replay_adapter
from reference_input import read as read_reference
from stream_store import StreamInputs, install_capture, install_census, close_spools


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", choices=("native", "pure"), required=True)
    parser.add_argument("--group", choices=("original16", "schedule5"), required=True)
    parser.add_argument("--index", type=int, required=True)
    for name in ("binary", "reference", "case-directory", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-native-sha", required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "unoptimized isolated native/pure worker")
    # This controller never imports Torch. Bound its own address space without
    # changing the original native child's independent 64 MiB limit.
    observer_limit = 768 << 20
    resource.setrlimit(resource.RLIMIT_AS, (observer_limit, observer_limit))
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    inputs = StreamInputs(args.case_directory, output / "transient-structural")
    manifest, specification = frozen(inputs)
    for name in ("worker.py", "gate_support.py", "reference_input.py", "stream_store.py"):
        inputs.read(HERE / name)
    binary = args.binary.resolve(strict=True)
    need(identity(inputs.read(binary))["sha256"] == args.expected_native_sha, "complete selected current ELF")
    original, schedules, reference = read_reference(inputs, args.reference.resolve(strict=True), manifest, specification)
    capture = module(ORIGINAL / "captured.py", "captured", inputs)
    context = capture.framework()
    install_capture(capture, context, inputs)
    schedule = module(ORIGINAL / "schedule_native.py", "sgd_original_schedule_native", inputs)
    if args.group == "original16":
        need(args.index in SELECTED, "one original selected recipe")
        observed, recipe = original[args.index-1], None
    else:
        need(1 <= args.index <= 5, "one whole original long schedule")
        observed = schedules[args.index-1]
        recipe = specification["independent_groups"]["original_schedule5"]["schedules"][args.index-1]
    directory = args.case_directory.absolute()
    report = dict(status="RUNNING", phase=args.phase, group=args.group, index=args.index,
                  case=observed["case"], selected_new_native_sha256=args.expected_native_sha,
                  observer_address_limit_bytes=observer_limit,
                  process=dict(argv=sys.orig_argv), native_executed=args.phase == "native", Torch_executed=False)
    try:
        replay = None
        if args.phase == "native":
            directory.parent.mkdir(parents=True, exist_ok=True)
        else:
            replay_module, adaptation = replay_adapter(inputs, args.expected_native_sha)
            report["streamed_census"] = install_census(replay_module, inputs)

            class FamilyZeroReplay(replay_module.ReplaySession):
                def __init__(self, *arguments):
                    super().__init__(*arguments)
                    self.family_zero_observations = 0

                def owner(self):
                    state = super().owner()
                    if state["bytes"]:
                        need(len(state["bytes"]) >= 4096 and struct.unpack_from("<Q", state["bytes"], 4088)[0] & 255 == 0,
                             "every actual F32 SGD Owner remains in the base family")
                        self.family_zero_observations += 1
                    return state

            replay = FamilyZeroReplay(directory, inputs)
            report["replay_binding"] = adaptation
        selected_binary = binary if replay is None else None
        if args.group == "original16":
            row, record = capture.run_original(context, selected_binary, directory, args.index, observed, replay_session=replay)
            need(row["status"] == "PASS_REAL_OWNED_SGD_ORIGINAL_RECIPE", "whole exact original dyadic recipe")
        else:
            row, record = schedule.run(context, selected_binary, directory, args.index, recipe, observed, replay_session=replay)
            need(row["status"] == "PASS_OWNED_SGD_STRUCTURE_VERSION_PENDING_OFFICIAL_NUMERIC",
                 "whole original schedule structure, Versions and real private state")
        need(record.session.binary_sha256 == args.expected_native_sha and record.session.poll() == 0,
             "same selected original process completed its EOF and exit checks")
        need(inputs.json(directory / "case-report.json") == row, "complete original case report")
        report.update(frames=row["frames"], full_Owner_captures=row["full_owner_captures"],
            final_eight_table_reclamation=row["reclamation"]["complete_eight_tables_reclaimed"],
            steps=len(row.get("steps", [])), actual_original_pid=record.session.pid,
            case_report=identity(inputs.read(directory / "case-report.json")))
        if replay is None:
            report["status"] = "PASS_COMPLETE_ORIGINAL_NATIVE_CASE_ON_CURRENT_IMAGE"
        else:
            report.update(replay_module.compare_capture(record, replay, row))
            report.update(status="PASS_COMPLETE_ORIGINAL_PREDICATES_ON_CURRENT_CAPTURE",
                          family_zero_observations=replay.family_zero_observations)
        inputs.recheck()
        report["transient_structural_storage"] = close_spools(inputs)
        report["complete_structural_observations_retained"] = True
        report["structural_comparison"] = "Every original structural row compared by Python equality in original order."
    except BaseException as error:
        report.update(status="FAIL", error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        raise
    finally:
        dump(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "phase", "group", "index", "frames")}, sort_keys=True))


if __name__ == "__main__":
    main()
