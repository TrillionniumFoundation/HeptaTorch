#!/usr/bin/env python3
"""Replay every coexistence request/response and complete raw Owner from native evidence."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location("common2671_retained_coexistence_native_source", HERE / "run.py")
native = importlib.util.module_from_spec(spec)
spec.loader.exec_module(native)
engine, support = native.engine, native.support
need = support.need
need(support.sha((ROOT / "tests/rankn_views/controls_replay.py").read_bytes()) ==
     "e2f9001204d992fada37fbb257401c32b0ddeee2fc0b3142d471cf8d7cb033dd", "entire unchanged independent physical wire reader")
wire = support.load(ROOT / "tests/rankn_views/controls_replay.py", "coexistence_complete_independent_wire")
storage = support.s.load("tests/rankn_views/owner_cas.py", "coexistence_pure_complete_cas")


class Position:
    def __init__(self, session):
        self.recorded = session

    @property
    def frames(self):
        return self.recorded.at


class RetainedRun:
    def __init__(self, session):
        self.recorded = session
        self.session = Position(session)
        self.wire = SimpleNamespace(Payload=wire.Payload, reference=wire.ref)

    def call(self, commands, *, label, error=0, readonly=False):
        return self.recorded.call(commands, label, error, readonly)

    def owner(self, label):
        row, raw = self.recorded.owner(label)
        return dict(bytes=raw, pointer=row["pointer"], length=row["length"], live=row["live"])


def no_execution(event, args):
    if event.startswith("subprocess.") or event in ("os.system", "os.fork", "os.forkpty", "os.posix_spawn", "os.exec"):
        raise RuntimeError("pure coexistence replay cannot start a child process: " + event)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("native", "binary", "build-report", "parent-source", "donor-parent-source", "reference", "output", "temporary-root"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__, "isolated pure raw-source replay")
    output = args.output.absolute()
    support.configure(args, output)
    output.mkdir(parents=True, exist_ok=False)
    sys.addaudithook(no_execution)
    counts = dict(cases=0, sessions=0, frames=0, owners=0, bytes=0, rollback_bytes=0, readonly_bytes=0)
    try:
        support.resources(output)
        bound = support.bind(args)
        rows, actual, reference = support.read_reference(args.reference)
        report = json.loads((args.native / "report.json").read_bytes())
        inputs = json.loads((args.native / "inputs.json").read_bytes())
        need(report["status"] == "PASS_COMMON2671_RETAINED_UNARY_COEXISTENCE" and report["cases"] == 8
             and report["binding"] == inputs["binding"] == bound and report["reference"] == inputs["reference"] == reference,
             "entire actual current-image and actual-reference binding")
        paths = support.source_paths()
        pins = {str(p.relative_to(ROOT)): support.identity(p) for p in paths}
        need(inputs["sources"] == pins, "entire fixed current native/pure producer census")
        for relative, pin in pins.items():
            need((args.native / "producer" / relative).read_bytes() == (ROOT / relative).read_bytes(),
                 "entire captured execution source: " + relative)
        saved = [json.loads(line) for line in (args.native / "cases.jsonl").read_text().splitlines()]
        need(len(saved) == len(rows) == len(actual) == len(report["sessions"]) == 8, "entire original eight-session population")
        cas = storage.Reader(args.native / "cas")
        for index, (sample, expected) in enumerate(zip(rows, actual)):
            path = args.native / ("session-%03d" % index)
            session = wire.Session(path, bound, support.owner, cas, dict(report["sessions"][index], name=path.name))
            session.call([], "initialize")
            result = engine.execute(RetainedRun(session), sample, expected, index)
            need(result == saved[index], "every original actual numeric/gradient/graph/lifetime/rollback predicate replayed")
            session.finish()
            counts["cases"] += 1
            counts["sessions"] += 1
            counts["frames"] += session.at
            counts["owners"] += session.owner_at
            counts["bytes"] += session.observed_bytes
            counts["rollback_bytes"] += session.rollback
            counts["readonly_bytes"] += session.readonly
            support.resources(output)
        need({p.stem for p in (args.native / "cas/owners").iterdir()} == cas.used_owners
             and {p.stem for p in (args.native / "cas/blocks").iterdir()} == cas.used_blocks,
             "all retained complete Owner objects and compressed blocks consumed")
        census = report["cas"]
        need(census["unique_owners"] == len(cas.used_owners) and census["unique_blocks"] == len(cas.used_blocks)
             and census["actual_observations"] == counts["owners"] == report["owner_observations"]
             and census["cumulative_raw_bytes"] == counts["bytes"] and counts["frames"] == report["frames"],
             "entire actual raw Owner/frame census and complete logical byte count")
        need(support.bind(args) == bound and support.read_reference(args.reference)[2] == reference
             and pins == {str(p.relative_to(ROOT)): support.identity(p) for p in paths},
             "complete build, reference and all native/pure sources unchanged after full replay")
        result = dict(schema="heptatorch.common2671.retained-unary-coexistence.pure.v1",
                      status="PASS_COMPLETE_COMMON2671_RETAINED_UNARY_PHYSICAL_REPLAY", counts=counts,
                      source_sha256=support.binding.SOURCE_SHA256, native_sha256=support.binding.NATIVE_SHA256,
                      binding=bound, reference=reference, source_files=pins, native_report=support.identity(args.native / "report.json"),
                      all_original_requests_responses_Owner_objects_blocks_and_EOF_consumed=True,
                      independent_wire_decoder=True, original_native_execute_function_reused_unchanged=True,
                      complete_original_retained_Owner_population_unchanged=True, fields_projected=False,
                      native_executed=False, torch_executed=False, previous_qualification_transferred=False,
                      F64_autograd_qualified=False, full_pytorch_rewrite_complete=False)
        support.save(output / "report.json", result)
    except BaseException:
        support.save(output / "failure.json", dict(status="FAIL_RETAINED_COEXISTENCE_PURE_ATTEMPT", counts=counts, traceback=traceback.format_exc()))
        raise
    print(json.dumps(dict(status=result["status"], counts=counts), sort_keys=True))


if __name__ == "__main__":
    main()
