#!/usr/bin/env python3
"""Reexecute every original assertion from complete captured frames and Owners."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import struct
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
READER = ROOT / "tests/rankn_views/controls_replay.py"
READER_SHA256 = "e2f9001204d992fada37fbb257401c32b0ddeee2fc0b3142d471cf8d7cb033dd"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec); spec.loader.exec_module(result)
    return result


def need(value, message):
    if not value: raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def inventory(root):
    rows = {}
    for path in sorted(root.rglob("*")):
        need(not path.is_symlink(), "no evidence inventory escape")
        if path.is_file():
            before = path.stat()
            with path.open("rb") as stream: digest = hashlib.file_digest(stream, "sha256").hexdigest()
            after = path.stat()
            fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
            need(all(getattr(before, name) == getattr(after, name) for name in fields)
                 and stat.S_ISREG(after.st_mode), "whole stable ordinary evidence file")
            rows[str(path.relative_to(root))] = dict(bytes=after.st_size, sha256=digest, mode=stat.S_IMODE(after.st_mode))
    return rows


def resource_source(adapter):
    raw, original = adapter.derive("controls")
    edits = [
        ('limits = Path(f"/proc/{run.session.pid}/limits").read_bytes()',
         'limits = (path / "child-limits.txt").read_bytes()'),
        ('(path / "child-limits.txt").write_bytes(limits)',
         's.need((path / "child-limits.txt").read_bytes() == limits, "entire actual child limits retained")'),
        ('s.save(path.parent / "resource-recoveries.json", recoveries)',
         's.need(json.loads((path.parent / "resource-recoveries.json").read_bytes()) == recoveries, "complete original recovery records")'),
    ]
    body = raw.decode()
    for before, after in edits:
        need(body.count(before) == 1 and after not in body, "one pure resource-I/O substitution")
        body = body.replace(before, after)
    inverse = body
    for before, after in reversed(edits):
        need(inverse.count(after) == 1, "one pure resource-I/O inverse")
        inverse = inverse.replace(after, before)
    need(inverse.encode() == raw, "entire resource control restores; all allocation/recovery predicates retained")
    module = types.ModuleType("bool_bitwise_full_resource_readback")
    module.__file__ = str(HERE / "controls.py"); module.json = json
    exec(compile(body, str(HERE / "controls.py") + ":pure-only-IO", "exec", dont_inherit=True), module.__dict__)
    return module, dict(complete_native_controls_inverse=True, original=original,
        effective_sha256=sha(body.encode()), edits=[dict(before=a, after=b) for a, b in edits],
        allocation_status_limit_and_recovery_predicates_unchanged=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("native", "binary", "build-report", "parent-source", "reference", "output",
                 "parent-build-report", "base-build-report", "common-build-report", "donor-parent-source"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    need(__debug__, "all original assertions enabled")
    gate = load(HERE / "run.py", "bool_bitwise_entire_numerical_gate_for_pure_replay")
    adapter = load(HERE / "derive.py", "bool_bitwise_pure_full_control_derivation")
    need(sha(READER.read_bytes()) == READER_SHA256, "entire independent original wire and Owner reader")
    pure = load(READER, "bool_bitwise_original_complete_wire_replay")
    s, binder = gate.s, gate.binder
    s.pin_helpers()
    binder.configure({name: getattr(a, name) for name in ("parent_build_report", "base_build_report", "common_build_report", "donor_parent_source")})
    native_before, reference_before = inventory(a.native), inventory(a.reference)
    inputs = pure.document(a.native / "inputs.json"); report = pure.document(a.native / "report.json")
    need(report["schema"] == "heptatorch.rankn-bool-bitwise.native.v1"
         and report["status"] == "PASS_NATIVE_ACTUAL_TORCH_BOOL_BITWISE"
         and report["native_executed"] is report["actual_torch_comparison"] is True,
         "original complete numerical native success")
    bound = binder.bind(a.build_report, a.binary, binder.SOURCE_SHA256, a.parent_source)
    need(bound == report["build"] == inputs["build"], "whole actual child and all three ancestor build admissions")
    for name, expected in inputs["sources"].items():
        need(sha(pure.read(ROOT / name)) == sha(pure.read(a.native / "producer" / name)) == expected,
             "every original/current complete native producer")
    expected_source_paths = set(inputs["sources"]) | {str(path.relative_to(ROOT)) for path in binder.source_paths()}
    need(expected_source_paths == set(inputs["sources"]), "pure reader and every inherited source were captured before native execution")
    source_before = {name: sha(pure.read(ROOT / name)) for name in sorted(expected_source_paths)}
    samples, references, reference_report = gate.read_reference(a.reference)
    need(inputs["reference_report_sha256"] == sha(pure.read(a.reference / "report.json"))
         and inputs["reference_observations_sha256"] == reference_report["observations_sha256"], "same full actual Torch reference")
    observer = s.load("tests/rankn_views/observer.py", "bool_bitwise_complete_pure_owner")
    storage = s.load("tests/rankn_views/owner_cas.py", "bool_bitwise_complete_pure_cas")
    cas = storage.Reader(a.native / "owner-cas")
    sessions = {row["name"]: row for row in report["sessions"]}
    need(len(sessions) == len(report["sessions"]), "all unique native sessions")
    used, observations, logical_bytes, refusals, readonly_bytes = [], 0, 0, 0, 0

    def no_native(*unused, **keywords):
        raise AssertionError("archive-only readback cannot start a process")

    wire = types.SimpleNamespace(Payload=pure.Payload, reference=pure.ref, packet=pure.packet, parse=pure.decode,
        bits=lambda value: struct.unpack("<I", struct.pack("<f", value))[0], Session=no_native)

    class Run:
        def __init__(self, binary, path, ignored_cas, ignored_wire, ignored_observer):
            need(Path(binary).resolve() == a.binary.resolve() and path.parent == a.native
                 and path.name in sessions and path.name not in used, "each original session consumed exactly once")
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

    a.output.mkdir(parents=True, exist_ok=False)
    original_rows = pure.lines(a.native / "cases.jsonl")
    need(len(original_rows) == len(samples) == 465, "entire fixed native case corpus")
    rows, active, batch = [], None, 0
    for index, sample in enumerate(samples):
        if active is None:
            active = Run(a.binary, a.native / f"batch-{batch:04d}", cas, wire, observer)
            active.call([], label="initialize")
        row = gate.native.execute(active, sample, references[sample["id"]], index)
        row["session"] = active.path.name
        need(row == original_rows[index], "every complete numerical/geometry/Owner/lifetime case report")
        rows.append(row)
        if len(rows) % 16 == 0:
            active.finish(); active = None; batch += 1
    if active is not None: active.finish()
    controlled = next(sample for sample in samples if sample["id"] == "promotion-d1-d2-scalar00")
    active = Run(a.binary, a.native / "controls", cas, wire, observer)
    active.call([], label="initialize")
    controls = gate.control.controls(active, controlled, references[controlled["id"]])
    controls.update(gate.domain.controls(active)); active.finish()
    resource, resource_proof = resource_source(adapter)
    resource.s = types.SimpleNamespace(**{name: getattr(resource.s, name) for name in dir(resource.s) if not name.startswith("__")})
    resource.s.Run = Run
    resource_session, resources = resource.resources(a.binary, a.native / "resources", cas, wire, observer,
                                                    controlled, references[controlled["id"]])
    need(resource_session == sessions["resources"], "entire original limited-child termination")
    expected = dict(cases=len(rows), calls=sum(row["calls"] for row in rows),
        success_calls=sum(row["success_calls"] for row in rows), error_calls=sum(row["error_calls"] for row in rows),
        compared_elements=sum(row["compared_elements"] for row in rows),
        retained_views=sum(row["retained_views"] for row in rows), same_input_cases=sum(row["same_input"] for row in rows),
        converted_operands=sum(row["converted_operands"] for row in rows), **controls,
        allocation_refusals=len(resources["failures"]), resource_failures=resources["failures"],
        stale_input_rollbacks=len(rows) + len(resources["recoveries"]),
        smaller_recovery_calls=resources["smaller_recovery_calls"], identical_request_recovery=False)
    need(all(report[name] == value for name, value in expected.items()), "all original numerical and control report fields")
    need(used == [row["name"] for row in report["sessions"]]
         and sum(row["frames"] for row in report["sessions"]) == report["frames"]
         and observations == report["owner_observations"] == report["owner_cas"]["actual_observations"]
         and logical_bytes == report["owner_cas"]["cumulative_raw_bytes"], "every frame and complete Owner endpoint consumed")
    owners = {p.stem for p in (a.native / "owner-cas/owners").glob("*.json")}
    blocks = {p.stem for p in (a.native / "owner-cas/blocks").glob("*.gz")}
    need(cas.used_owners == owners and cas.used_blocks == blocks
         and len(owners) == report["owner_cas"]["unique_owners"] and len(blocks) == report["owner_cas"]["unique_blocks"]
         and sum(p.stat().st_size for p in (a.native / "owner-cas/blocks").glob("*.gz"))
         == report["owner_cas"]["stored_compressed_block_bytes"], "whole original CAS file census, every gzip CRC and complete raw SHA")
    need(binder.bind(a.build_report, a.binary, binder.SOURCE_SHA256, a.parent_source) == bound,
         "complete actual build admissions unchanged after pure replay")
    need(source_before == {name: sha(pure.read(ROOT / name)) for name in source_before}
         and native_before == inventory(a.native) and reference_before == inventory(a.reference),
         "every complete original source/native/reference byte and mode unchanged")
    (a.output / "native-files.json").write_text(json.dumps(native_before, sort_keys=True, indent=2) + "\n")
    (a.output / "reference-files.json").write_text(json.dumps(reference_before, sort_keys=True, indent=2) + "\n")
    result = dict(schema="heptatorch.rankn-bool-bitwise.pure-replay.v1", status="PASS_ALL465_COMPLETE_ORIGINAL_NUMERICAL_AND_RAW_OWNER_REPLAY",
        **expected, frames=report["frames"], owner_observations=observations, logical_owner_bytes=logical_bytes,
        all_frame_and_Owner_records_consumed=True, all_complete_original_assertions_reexecuted=True,
        complete_refusal_frames=refusals, complete_readonly_bytes=readonly_bytes,
        build=bound, native_report_sha256=sha(pure.read(a.native / "report.json")),
        reference_report_sha256=sha(pure.read(a.reference / "report.json")),
        source_files=source_before, coordinator_derivation=gate.DERIVATION,
        original_pure_reader_sha256=READER_SHA256, resource_io_derivation=resource_proof,
        native_files=len(native_before), native_bytes=sum(row["bytes"] for row in native_before.values()),
        native_executed=False, torch_executed=False, source_native_reference_unchanged=True,
        full_pytorch_rewrite_complete=False)
    (a.output / "report.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({name: result[name] for name in ("status", "cases", "calls", "frames", "owner_observations", "allocation_refusals")}, sort_keys=True))


if __name__ == "__main__":
    main()
