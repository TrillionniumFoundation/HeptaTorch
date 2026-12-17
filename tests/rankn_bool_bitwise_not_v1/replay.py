#!/usr/bin/env python3
"""Reexecute every numerical and control assertion using complete raw native records."""
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location("bool_not_full_native_gate_for_replay", HERE / "run.py")
gate = importlib.util.module_from_spec(spec); spec.loader.exec_module(gate)


def main():
    p = gate.parser(__doc__); p.add_argument("--native", type=Path, required=True)
    args = p.parse_args()
    gate.need(__debug__, "all original assertions enabled during independent raw replay")
    native, reference, control, binder = gate.setup(); binder.configure(args)
    pure = gate.load(ROOT / "tests/rankn_views/controls_replay.py", "bool_not_complete_independent_wire_owner_reader")
    native_before, reference_before = gate.inventory(args.native), gate.inventory(args.reference)
    inputs = pure.document(args.native / "inputs.json"); report = pure.document(args.native / "report.json")
    gate.need(report["schema"] == "heptatorch.bool-bitwise-not2778.native.v1"
        and report["status"] == "PASS_ALL311_NATIVE_ACTUAL_TORCH_BOOL_BITWISE_NOT"
        and report["native_executed"] is report["actual_torch_comparison"] is True, "complete original successful native population")
    samples, references, reference_report = reference.read(args.reference)
    paths = gate.source_paths(args, native, reference_report, binder)
    gate.verify_sources(inputs["sources"], args.native, paths)
    source_before = {str(path): gate.file_identity(path) for path in paths}
    bound = binder.bind(args)
    gate.need(bound == report["build"] == inputs["build"], "complete original native and seven ancestor cold bindings")
    gate.need(inputs["reference_report_sha256"] == gate.sha((args.reference / "report.json").read_bytes())
        and inputs["reference_observations_sha256"] == reference_report["outputs"]["observations.jsonl.gz"]["sha256"],
        "exact complete original actual reference")
    observer = native.s.load("tests/rankn_views/observer.py", "bool_not_complete_pure_owner")
    storage = native.s.load("tests/rankn_views/owner_cas.py", "bool_not_complete_pure_cas")
    cas = storage.Reader(args.native / "owner-cas")
    sessions = {row["name"]: row for row in report["sessions"]}
    gate.need(len(sessions) == len(report["sessions"]), "all unique original sessions")
    used, observations, logical_bytes, refusals, readonly_bytes = [], 0, 0, 0, 0

    def no_process(*unused, **kwargs):
        raise AssertionError("independent raw replay cannot execute native or Torch")

    wire = types.SimpleNamespace(Payload=pure.Payload, reference=pure.ref, packet=pure.packet, parse=pure.decode,
        bits=lambda value: struct.unpack("<I", struct.pack("<f", value))[0], Session=no_process)

    class Run:
        def __init__(self, binary, path, ignored_cas, ignored_wire, ignored_observer):
            gate.need(Path(binary).resolve() == args.binary.resolve() and path.parent == args.native
                and path.name in sessions and path.name not in used, "each complete captured session consumed once")
            used.append(path.name)
            self.path, self.wire, self.observer = path, wire, observer
            self.inner = pure.Session(path, bound, observer, cas, sessions[path.name])
            self.session = types.SimpleNamespace(pid=self.inner.pid, frames=0)

        def call(self, commands, *, label, error=0, readonly=False):
            result = self.inner.call(commands, label, error, readonly)
            self.session.frames = self.inner.at
            return result

        def owner(self, label):
            row, raw = self.inner.owner(label)
            return dict(pointer=row["pointer"], length=row["length"], live=row["live"], bytes=raw)

        def finish(self):
            nonlocal observations, logical_bytes, refusals, readonly_bytes
            self.inner.finish()
            observations += self.inner.owner_at; logical_bytes += self.inner.observed_bytes
            refusals += self.inner.refusals; readonly_bytes += self.inner.readonly
            return self.inner.terminal

        def failure(self):
            pass

    original_rows = pure.lines(args.native / "cases.jsonl")
    gate.need(len(original_rows) == 311, "all original numerical case records")
    args.output.mkdir(parents=True, exist_ok=False)
    def compare(row, index):
        gate.need(row == original_rows[index], "every original numerical, physical and lifetime assertion")
    rows, reobserved_sessions = gate.numerical_sessions(args.binary, args.native, cas, wire, observer,
        native, samples, references, Run, compare)
    controlled = next(row for row in samples if row["id"] == "d1-scalar255-word255")
    active = Run(args.binary, args.native / "controls", cas, wire, observer); active.call([], label="initialize")
    controls = control.controls(active, native, controlled, references[controlled["id"]])
    reobserved_sessions.append(dict(active.finish(), name=active.path.name))
    session, resources = control.resources(args.binary, args.native / "resources", cas, wire, observer,
        native, controlled, references[controlled["id"]], Run, replay=True)
    reobserved_sessions.append(session)
    totals = gate.total_fields(rows, controls, resources)
    gate.need(all(report[key] == value for key, value in totals.items()), "all complete original numerical and control results")
    gate.need(reobserved_sessions == report["sessions"] and used == [row["name"] for row in report["sessions"]]
        and sum(row["frames"] for row in reobserved_sessions) == report["frames"]
        and observations == report["owner_observations"] == report["owner_cas"]["actual_observations"]
        and logical_bytes == report["owner_cas"]["cumulative_raw_bytes"], "every raw frame and complete Owner endpoint consumed")
    owners = {p.stem for p in (args.native / "owner-cas/owners").glob("*.json")}
    blocks = {p.stem for p in (args.native / "owner-cas/blocks").glob("*.gz")}
    gate.need(cas.used_owners == owners and cas.used_blocks == blocks
        and len(owners) == report["owner_cas"]["unique_owners"] and len(blocks) == report["owner_cas"]["unique_blocks"]
        and sum(p.stat().st_size for p in (args.native / "owner-cas/blocks").glob("*.gz"))
        == report["owner_cas"]["stored_compressed_block_bytes"], "all CAS objects, whole gzip CRC, raw SHA and exact census")
    gate.need(binder.bind(args) == bound, "whole actual cold bindings unchanged after pure replay")
    gate.verify_sources(inputs["sources"], args.native, gate.source_paths(args, native, reference_report, binder))
    gate.need(source_before == {str(path): gate.file_identity(path) for path in paths}
        and native_before == gate.inventory(args.native) and reference_before == gate.inventory(args.reference),
        "all complete source, native and reference bytes and modes unchanged")
    native.s.save(args.output / "native-files.json", native_before)
    native.s.save(args.output / "reference-files.json", reference_before)
    result = dict(schema="heptatorch.bool-bitwise-not2778.pure-replay.v1",
        status="PASS_ALL311_COMPLETE_ORIGINAL_NUMERICAL_AND_RAW_OWNER_REPLAY", **totals,
        frames=report["frames"], owner_observations=observations, logical_owner_bytes=logical_bytes,
        all_frames_and_Owners_consumed=True, complete_refusal_frames=refusals, complete_readonly_bytes=readonly_bytes,
        build=bound, native_report_sha256=gate.sha((args.native / "report.json").read_bytes()),
        reference_report_sha256=inputs["reference_report_sha256"], source_files=source_before,
        native_derivation=native.DERIVATION, original_pure_reader_sha256=gate.PINS["tests/rankn_views/controls_replay.py"],
        native_executed=False, torch_executed=False, full_pytorch_rewrite_complete=False)
    native.s.save(args.output / "report.json", result)
    print(json.dumps({key: result[key] for key in ("status", "cases", "calls", "frames", "owner_observations", "allocation_refusals")}, sort_keys=True))


if __name__ == "__main__":
    main()
