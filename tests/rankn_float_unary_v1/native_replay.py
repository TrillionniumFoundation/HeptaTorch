#!/usr/bin/env python3
"""Pure retained-byte replay with an independent wire decoder.

The Cartesian semantic checker is shared with the native controller. This file
does not claim an independent second numerical oracle; actual Torch comparison
is a separate gate. No compiler, native executable or Torch is run here.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def document(path):
    return json.loads(path.read_bytes())


def lines(path):
    return [json.loads(row) for row in path.read_text().splitlines()]


class FramePosition:
    def __init__(self, session):
        self.value = session

    @property
    def frames(self):
        return self.value.at


class RetainedRun:
    """Supply actual archived traffic to the unchanged ordinary-case checker."""
    def __init__(self, session, wire, observer):
        self.recorded = session
        self.session = FramePosition(session)
        self.wire = SimpleNamespace(Payload=wire.Payload, reference=wire.ref)
        self.observer = observer

    def call(self, commands, *, label):
        return self.recorded.call(commands, label)

    def owner(self, label):
        record, raw = self.recorded.owner(label)
        return dict(bytes=raw, pointer=record["pointer"], length=record["length"], live=record["live"])


def verify(execution, build_report):
    report, inputs = document(execution / "report.json"), document(execution / "inputs.json")
    need(report["schema"] == "heptatorch.rankn-float-unary-native.v1" and report["native_executed"] is True
         and report["torch_executed"] is False and report["actual_torch_comparison"] is False
         and report["mixed_dtype_promotion_supported"] is False and report["full_pytorch_rewrite_complete"] is False
         and report["operations"] == ["neg", "abs", "sign"],
         "bounded ordinary native qualification claims")
    support = module(HERE.parent / "rankn_index_views/support.py", "f64_replay_inventory")
    expected_sources = set(support.PINS) | {"tests/rankn_index_views/support.py", "tests/rankn_shape_views/native_replay.py"}
    expected_sources |= {"tests/rankn_float_unary_v1/" + name for name in ("cases.py", "native.py", "native_replay.py", "build_binding.py", "scope.py")}
    need(set(inputs["sources"]) == expected_sources, "complete executed producer and replay inventory")
    for relative, digest in inputs["sources"].items():
        need(sha((execution / "producer" / relative).read_bytes()) == digest == sha((REPO / relative).read_bytes()),
             "complete exact source: " + relative)
    support.pin_helpers()
    binder = module(HERE / "build_binding.py", "f64_replay_cold_binding")
    bound = binder.bind_build(build_report, build_report.parent / "heptatorch")
    need(inputs["build"] == report["build"], "execution selected build")
    for key in bound:
        if key != "report_path":
            need(bound[key] == inputs["build"][key], "same full cold build: " + key)
    wire = module(HERE.parent / "rankn_shape_views/native_replay.py", "f64_replay_independent_wire")
    fixtures = module(HERE / "cases.py", "f64_replay_cartesian_cases")
    checker = module(HERE / "native.py", "f64_replay_shared_case_checker")
    observer = module(HERE.parent / "rankn_views/observer.py", "f64_replay_physical_decoder")
    storage = module(HERE.parent / "rankn_views/owner_cas.py", "f64_replay_owner_cas")
    samples = fixtures.cases()
    scope = module(HERE / "scope.py", "unary_declared_input_domain")
    need(inputs["fixed_inputs_sha256"] == fixtures.digest(samples) and inputs["batch_cases"] == 16,
         "whole fixed input population and process partition")
    selection = inputs["selected_case_ids"]
    need(inputs["open_constructor_boundaries"] == report["open_constructor_boundaries"] == list(scope.CONSTRUCTION_BOUNDARIES)
         and report["original_reference_cases"] == 570, "all six open constructor boundaries remain explicit")
    cas = storage.Reader(execution / "owner-cas")
    saved = lines(execution / "cases.jsonl")
    session, completed, count, frames, owners = None, 0, 0, 0, 0
    for number, sample in enumerate(samples):
        if sample["id"] in scope.CONSTRUCTION_BOUNDARIES:
            continue
        if selection and sample["id"] not in selection:
            continue
        if session is None:
            session = wire.Session(execution / f"batch-{count:04d}", bound, cas, observer, report["sessions"][count])
            session.call([], "initialize")
        need(completed < len(saved), "missing original case record")
        reconstructed = checker.execute(RetainedRun(session, wire, observer), sample, number)
        reconstructed["session"] = session.path.name
        need(saved[completed] == reconstructed, "whole case reconstructed from original traffic and physical bytes")
        completed += 1
        if completed % 16 == 0:
            session.finish()
            frames += session.at
            owners += session.owner_at
            count += 1
            session = None
    if session is not None:
        session.finish()
        frames += session.at
        owners += session.owner_at
        count += 1
    complete = not selection
    need(completed == (564 if complete else len(set(selection))) == len(saved), "every selected input consumed exactly once")
    need(count == len(report["sessions"]) and frames == report["frames"] == 7 * completed + count
         and owners == report["owner_observations"] == 7 * completed, "all frames, native child records and Owners consumed")
    need(report["cases"] == report["lifetime_cases"] == completed and report["unary_calls"] == completed * 3
         and report["logical_reads"] == completed * 7
         and report["complete_admitted_population"] is complete, "finite qualification census")
    need(report["status"] == ("PASS_DIRECT_RANKN_FLOAT_UNARY_ADMITTED_NATIVE" if complete else "PASS_DIRECT_RANKN_FLOAT_UNARY_NATIVE_SMOKE"),
         "complete or selected execution status")
    owner_paths = list((execution / "owner-cas/owners").iterdir())
    block_paths = list((execution / "owner-cas/blocks").iterdir())
    need({path.stem for path in owner_paths} == cas.used_owners and {path.stem for path in block_paths} == cas.used_blocks,
         "every retained whole Owner and compressed block consumed")
    store = report["owner_cas"]
    cumulative = sum(row["length"] for i in range(count) for row in lines(execution / f"batch-{i:04d}/owners.jsonl"))
    need(store["schema"] == "heptatorch.whole-owner-cas.v1" and store["block_bytes"] == 65536
         and store["unique_owners"] == len(owner_paths) and store["unique_blocks"] == len(block_paths)
         and store["actual_observations"] == owners and store["full_raw_owner_bytes_retained"] is True
         and store["stored_compressed_block_bytes"] == sum(path.stat().st_size for path in block_paths)
         and store["cumulative_raw_bytes"] == cumulative, "complete physical evidence store census")
    return dict(status="PASS_DIRECT_RANKN_FLOAT_UNARY_ADMITTED_PURE_REPLAY" if complete else "PASS_DIRECT_RANKN_FLOAT_UNARY_SMOKE_PURE_REPLAY",
                cases=completed, unary_calls=3 * completed, native_children=count,
                open_constructor_boundaries=list(scope.CONSTRUCTION_BOUNDARIES), original_reference_cases=570,
                frames=frames, owner_observations=owners, cumulative_owner_bytes=cumulative,
                all_physical_owner_bytes_verified=True, independent_wire_reconstruction=True,
                semantic_checker_shared_with_native_controller=True, second_independent_numerical_oracle=False,
                source_sha256=bound["source_sha256"], native_sha256=bound["native_sha256"],
                execution_report_sha256=sha((execution / "report.json").read_bytes()), reader_sha256=sha(Path(__file__).read_bytes()),
                native_executed=False, torch_executed=False, actual_torch_comparison=False,
                full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("execution", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and not args.output.exists(), "assertions enabled and fresh output")
    result = verify(args.execution.resolve(), args.build_report.resolve())
    args.output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
