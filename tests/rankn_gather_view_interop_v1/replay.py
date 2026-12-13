#!/usr/bin/env python3
"""Pure entire-frame/Owner replay with the frozen independent wire decoder.

The event checker is shared with the native controller. The independently
executed fixed-Torch reference supplies the numerical oracle; this replay is
not a second independent numerical oracle.
"""
import argparse
import importlib.util
import itertools
import json
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gather_view_replay_common", HERE / "common.py")
c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)


class FramePosition:
    def __init__(self, session):
        self.value = session

    @property
    def frames(self):
        return self.value.at


class RetainedRun:
    def __init__(self, session, wire, observer):
        self.recorded = session
        self.session = FramePosition(session)
        self.wire = SimpleNamespace(Payload=wire.Payload, reference=wire.ref)
        self.observer = observer

    def call(self, commands, *, label, error=0):
        return self.recorded.call(commands, label, error)

    def owner(self, label):
        row, raw = self.recorded.owner(label)
        return dict(bytes=raw, pointer=row["pointer"], length=row["length"], live=row["live"])


def document(path):
    return json.loads(c.read(path))


def records(path):
    return [json.loads(line) for line in c.read(path).splitlines()]


def verify(execution, build_report, reference):
    inputs, report = document(execution / "inputs.json"), document(execution / "report.json")
    c.verify_retained(execution / "producer", inputs["sources"])
    bound = c.bind(build_report, build_report.parent / "heptatorch")
    c.need(inputs["build"] == report["build"] == bound and inputs["reference"] == str(reference), "same exact native/reference inputs")
    c.need(report["schema"] == "heptatorch.gather-view-native.v1" and report["status"] == "PASS_GENUINE_VIEW_GATHER_NATIVE1660"
           and report["native_executed"] is True and report["torch_executed"] is False
           and report["actual_torch_reference_compared"] is True and report["runtime_fallback_used"] is False
           and report["sharing_only_no_autograd"] is True and report["full_pytorch_rewrite_complete"] is False,
           "honest bounded native/reference qualification")
    reader = c.load_path(HERE / "reader.py", "gather_view_replay_reference")
    fixtures = c.load_path(HERE / "cases.py", "gather_view_replay_cases")
    checker = c.load_path(HERE / "native.py", "gather_view_replay_shared_semantics")
    wire = c.external("tests/rankn_shape_views/native_replay.py", "gather_view_independent_wire")
    observer = c.external("tests/rankn_views/observer.py", "gather_view_replay_owner")
    storage = c.external("tests/rankn_views/owner_cas.py", "gather_view_replay_cas")
    audit = reader.verify(reference)
    samples = fixtures.population()
    census = fixtures.census(samples)
    c.need(inputs["census"] == report["census"] == census and inputs["batch_cases"] == 16
           and inputs["reference_audit"] == report["reference_audit"] == audit, "whole input and actual reference census")
    cas = storage.Reader(execution / "owner-cas")
    saved = records(execution / "cases.jsonl")
    session, completed, count, frames, owners, snapshots, rollbacks = None, 0, 0, 0, 0, 0, 0
    outputs = []

    for number, pair in enumerate(itertools.zip_longest(samples, reader.rows(reference))):
        sample, actual = pair
        c.need(sample is not None and actual is not None, "all selected cases and reference records")
        if session is None:
            session = wire.Session(execution / f"batch-{count:04d}", bound, cas, observer, report["sessions"][count])
            session.call([], "initialize")
        reconstructed = checker.execute(RetainedRun(session, wire, observer), sample, actual, number)
        reconstructed["session"] = session.path.name
        c.need(completed < len(saved) and saved[completed] == reconstructed, "whole event result reconstructed from physical traffic")
        snapshots += reconstructed["snapshots"]; outputs.extend(reconstructed["output_population"]); completed += 1
        if completed % 16 == 0:
            session.finish()
            frames += session.at; owners += session.owner_at; rollbacks += session.rollback_bytes
            count += 1; session = None
    c.need(session is None and completed == len(saved) == report["cases"] == 1312
           and count == len(report["sessions"]) == report["native_children"] == 82, "entire fixed process partition")
    c.need(frames == report["frames"] == census["frames_without_initialization"] + count
           and owners == report["owner_observations"] == census["owner_observations"]
           and rollbacks == report["rollback_bytes"], "every frame, rollback and Owner observation consumed")
    c.need(report["gather_calls"] == 5248 and report["fill_calls"] == 7872
           and snapshots == report["snapshots"] == audit["snapshots"] and report["snapshot_field_checks"] == snapshots * 11
           and report["stale_public_refusals"] == census["operations"]["release"], "complete actual operation/metadata census")
    c.need(fixtures.digest(outputs) == report["output_population_sha256"] == audit["output_population_sha256"],
           "literal actual reference joined to all native gathered outputs")
    owner_paths = list((execution / "owner-cas/owners").iterdir())
    block_paths = list((execution / "owner-cas/blocks").iterdir())
    c.need({path.stem for path in owner_paths} == cas.used_owners
           and {path.stem for path in block_paths} == cas.used_blocks, "every retained Owner and compressed block consumed")
    cumulative = sum(row["length"] for i in range(count) for row in records(execution / f"batch-{i:04d}/owners.jsonl"))
    archived = report["owner_cas"]
    c.need(archived["schema"] == "heptatorch.whole-owner-cas.v1" and archived["block_bytes"] == 65536
           and archived["unique_owners"] == len(owner_paths) and archived["unique_blocks"] == len(block_paths)
           and archived["actual_observations"] == owners and archived["full_raw_owner_bytes_retained"] is True
           and archived["stored_compressed_block_bytes"] == sum(p.stat().st_size for p in block_paths)
           and archived["cumulative_raw_bytes"] == cumulative, "entire physical evidence-store census")
    c.need(c.inventory() == inputs["sources"], "all reader and producer source bytes unchanged")
    return dict(status="PASS_GENUINE_VIEW_GATHER_COMPLETE_PHYSICAL_REPLAY1660", cases=completed,
                gather_calls=5248, fill_calls=7872, native_children=count, frames=frames, owner_observations=owners,
                snapshots=snapshots, snapshot_field_checks=11*snapshots, stale_public_refusals=census["operations"]["release"],
                rollback_bytes=rollbacks, cumulative_owner_bytes=cumulative,
                all_physical_owner_bytes_verified=True, independent_wire_reconstruction=True,
                semantic_checker_shared_with_native_controller=True, second_independent_numerical_oracle=False,
                actual_torch_reference_compared=True, output_population_sha256=fixtures.digest(outputs),
                source_sha256=bound["source_sha256"], native_sha256=bound["native_sha256"],
                execution_report=c.file_identity(execution / "report.json"), reader=c.file_identity(Path(__file__)),
                native_executed=False, torch_executed=False, sharing_only_no_autograd=True,
                full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("execution", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.execution, args.build_report, args.reference)
    c.save(args.output, result)
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
