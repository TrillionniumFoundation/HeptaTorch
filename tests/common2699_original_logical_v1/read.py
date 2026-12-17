#!/usr/bin/env python3
"""Purely replay every original assertion against complete captured bytes."""
import argparse
import json
from pathlib import Path
import sys
import traceback
from types import SimpleNamespace
sys.path.insert(0, str(Path(__file__).resolve().parent))
import binding as b
import capture
import derive


def replay(context_path, execution, manifest_path, output):
    context = b.Context(context_path)
    execution = Path(execution).resolve(strict=True)
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    inputs = b.Inputs()
    before = capture.census(execution)
    manifest = json.loads(inputs.bind(manifest_path))
    b.need(manifest["schema"] == "heptatorch.logical147.complete-execution-census.v1"
           and Path(manifest["root"]).resolve(strict=True) == execution
           and manifest["files"] == before, "every original native artifact, mode, byte and SHA")
    context.admit_build(context.build, inputs.bind)
    qualification = json.loads(inputs.bind(execution / "report.json"))
    native = json.loads(inputs.bind(execution / "native/report.json"))
    reference = json.loads(inputs.bind(execution / "reference.json"))
    for path, pin in qualification["inputs"].items():
        raw = inputs.bind(path, pin["sha256"])
        b.need(len(raw) == pin["bytes"] and Path(path).stat().st_mode & 0o7777 == pin["mode"],
               "every original qualification input and mode remains unchanged")
    for path, expected in native["inputs"].items():
        inputs.bind(path, expected)
    original_final, final_inverse = b.final_qualifier(
        qualification, b.sha(inputs.bind(context.build / "build.json")), execution, inputs)
    decoder = capture.Replay(execution / "native")
    observer, derivation = derive.load_native(context, decoder, replay=True)
    b.need(reference["rows"] and len(reference["rows"]) == len(observer.CASES) == 147
           and [row["spec"] for row in reference["rows"]] == list(observer.CASES),
           "all original literal cases in their complete order")
    wire = observer.load_wire(b.ROOT)
    args = SimpleNamespace(binary=context.build / "heptatorch")
    rows = []
    for i, row in enumerate(reference["rows"]):
        name = "case-%03d" % i
        actual = observer.execute_case(args, wire, row, output / name)
        saved = json.loads(inputs.bind(execution / "native" / name / "report.json"))
        b.need(actual == saved == native["rows"][i] and actual["status"] == "PASS",
               "complete original case report and every numerical/Owner assertion: " + name)
        rows.append(actual)
    control = observer.controls(args, wire, output / "packet-controls")
    b.need(control == native["packet_controls"] and control["status"] == "PASS" and control["controls"] == 18,
           "all original packet/control/complete-Owner rollback predicates")
    allocations = [observer.allocation_control(args, wire, output / ("allocation-%d" % op), op)
                   for op in (118, 119)]
    b.need(allocations == native["allocation_controls"], "both original real-OOM/retry observations and predicates")
    labels = ["case-%03d" % i for i in range(147)] + ["packet-controls", "allocation-118", "allocation-119"]
    b.need(decoder.completed == labels and decoder.counts["sessions"] == 150
           and decoder.counts["frames"] == native["frames"] == qualification["frames"]
           and decoder.counts["resource_calls"] == 6
           and decoder.counts["actual_resource_set_calls_replayed"] == 4,
           "every original frame, session and actual resource query/set/restore consumed")
    for name in labels:
        old = inputs.bind(execution / "native" / name / "observations.json")
        replayed = b.read(output / name / "observations.json")
        b.need(json.loads(old) == json.loads(replayed), "all original checks/journal/EOF observations: " + name)
        b.need(inputs.bind(execution / "native" / name / "raw/transport.json") ==
               b.read(output / name / "raw/transport.json"), "whole original transport ledger retained")
    after = capture.census(execution)
    b.need(after == before, "every original execution file and mode unchanged after replay")
    inputs.recheck()
    result = dict(schema="heptatorch.common2699.logical147.complete-original-replay.v1",
        status="PASS_ALL147_ORIGINAL_PREDICATES_AND_COMPLETE_CAPTURED_OWNERS",
        source_sha256=b.SOURCE, native_sha256=b.IMAGE, cases=147, packet_controls=18,
        allocation_controls=2, original_final_qualifier=original_final,
        final_qualifier_whole_original_source=final_inverse,
        replay_whole_source_inverse=derivation, counts=decoder.counts,
        complete_native_files=len(before), complete_native_file_bytes=sum(p["bytes"] for p in before.values()),
        native_manifest=dict(path=str(Path(manifest_path).resolve()), **b.identity(b.read(manifest_path))),
        every_original_observed_owner_consumed=True, every_native_frame_consumed=True,
        all_original_case_control_and_resource_predicates_reexecuted=True,
        owner_scope="All complete original owner() observations; not two endpoints for every protocol frame.",
        native_executed=False, Torch_executed=False, resource_syscalls_executed=False,
        original_numeric_or_error_expectations_modified=False, inputs=inputs.rows,
        all_inputs_unchanged=True, all35_groups_qualified=False, full_pytorch_rewrite_complete=False)
    b.dump(output / "report.json", result)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("context", "execution", "manifest", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    b.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "isolated original assertions; no bytecode output")
    try:
        value = replay(a.context, a.execution, a.manifest, a.output)
    except BaseException as error:
        a.output.mkdir(parents=True, exist_ok=True)
        failure = dict(schema="heptatorch.common2699.logical147.replay-failure.v1", status="FAIL",
                       type=type(error).__name__, message=str(error), traceback=traceback.format_exc(),
                       native_executed=False, Torch_executed=False)
        b.dump(a.output / "failure.json", failure)
        print(json.dumps(failure))
        return 1
    print(json.dumps({k: value[k] for k in ("status", "cases", "counts", "complete_native_files")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

