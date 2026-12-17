#!/usr/bin/env python3
"""Independently retain the old127 expected4 failure, including every physical observation."""
import argparse
import json
from pathlib import Path
import sys
import traceback
sys.path.insert(0, str(Path(__file__).resolve().parent))
import binding as b
import derive
import retained
from read import census


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("context", "reference-execution", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--replay", type=Path)
    parser.add_argument("--manifest", type=Path)
    a = parser.parse_args()
    b.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "unaltered complete original protocol predicates")
    out = a.output.resolve();out.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.common2699.signbit97.original127.v1", status="FAIL",
                  native_executed=False, Torch_executed=False)
    try:
        inputs = b.Inputs();context = b.Context(a.context)
        gate, proof = derive.load(context, "original127")
        base_inputs = gate.Inputs()
        gate.profile(b.ROOT, context.build, b.sha(inputs.bind(context.build / "build.json")), base_inputs)
        root = a.reference_execution.resolve(strict=True)
        fixed = gate.evidence.read(b.ROOT, root / "reference", root / "reference-execution", base_inputs.bind, False)
        wire = gate.native.load_wire(b.ROOT, base_inputs.bind)
        rows = [r for r in fixed["report"]["rows"] if r["spec"]["name"].endswith("/special-bits")]
        b.need(len(rows) == 6, "the same complete six-dtype original input population")
        before = b.source_census()
        if a.replay:
            execution = a.replay.resolve(strict=True)
            old = json.loads(inputs.bind(execution / "report.json"))
            recorded = json.loads(inputs.bind(a.manifest))
            b.need(recorded["root"] == str(execution) and recorded["files"] == census(execution),
                   "all original127 raw evidence before pure replay")
            session = gate.native.Replay(context.build / "heptatorch", wire, execution / "original127", inputs.bind)
        else:
            session = gate.native.Live(context.build / "heptatorch", wire, out / "original127", inputs.bind)
            report["native_executed"] = True
        observer = gate.native.Observer(session, wire, fixed)
        caught = None
        try:
            gate.native.packet_controls(observer, rows[0])
        except ValueError as error:
            caught = error
            report["original_failure"] = dict(**retained.error_record(error), traceback=traceback.format_exc())
        finally:
            report["finish"] = session.finish()
        b.need(caught is not None and retained.error_record(caught) ==
               dict(type="ValueError", message="unassigned opcode remains rejected"),
               "the unchanged old expected4 assertion is the actual failure")
        if a.replay:
            actual = retained.exact_failure(session, wire, caught, 127)
            b.need(old["status"] == "PASS_COMPLETE_ORIGINAL127_EXPECTED4_FAILURE_RETAINED"
                   and old["original_failure"]["type"] == type(caught).__name__
                   and old["original_failure"]["message"] == str(caught)
                   and old["finish"] == report["finish"] and old["checks"] == observer.checks
                   and old["source_sha256"] == b.SOURCE and old["native_sha256"] == b.IMAGE,
                   "the whole actual old failure and all original predicates match")
            b.need(recorded["files"] == census(execution), "every old failure file unchanged after pure replay")
        else:
            # Read the physical recorded transport without executing a second child.
            raw = gate.native.Replay(context.build / "heptatorch", wire, out / "original127", inputs.bind)
            b.need(raw.requests and len(raw.requests) == len(raw.responses), "complete original request/response population")
            actual = retained.exact_refusal(raw.requests[-1], raw.responses[-1], wire, caught, 127)
        base_inputs.recheck();inputs.recheck()
        b.need(b.source_census() == before, "all actual protocol producers unchanged")
        report.update(status="PASS_COMPLETE_ORIGINAL127_EXPECTED4_FAILURE_RETAINED",
            source_sha256=b.SOURCE, native_sha256=b.IMAGE, actual_protocol=actual,
            checks=observer.checks, original_classification="FAIL", historical_expected_status=4,
            actual_current_status=10, complete_original_packet_function_inverse=proof,
            complete_reference_custody=fixed["custody"], inputs=inputs.rows, original_inputs=base_inputs.records,
            pure_replay=a.replay is not None, original_assertion_not_modified=True)
    except BaseException as error:
        report["error"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    b.dump(out / "report.json", report)
    print(json.dumps({key: report.get(key) for key in ("status", "native_executed", "pure_replay", "error")}))
    return 0 if report["status"].startswith("PASS_") else 1


if __name__ == "__main__":
    raise SystemExit(main())
