#!/usr/bin/env python3
"""Replay every retained where48 frame and complete Owner without native execution."""
import argparse
import collections
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent


def adapter():
    path = HERE / "adapter.py"
    spec = importlib.util.spec_from_file_location("closure_where_replay_adapter", path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = value
    exec(compile(path.read_bytes(), str(path), "exec"), value.__dict__)
    return value


class Session:
    """One recorded native child's exact ordered transport and Owner stream."""
    def __init__(self, path, admission):
        self.a, self.path = admission, Path(path)
        a = self.a
        self.meta = json.loads((self.path / "transport/transport.json").read_bytes())
        a.need(self.meta["executable_sha256"] == a.NATIVE and self.meta["exit_code"] == 0
               and self.meta["responses_before_stdin_eof"] is True,
               "retained successful child belongs to the bound clone1888 binary")
        self.binary_sha256 = a.NATIVE
        self.events = json.loads((self.path / "events.json").read_bytes())
        self.objects = json.loads((self.path / "owner-objects.json").read_bytes())
        self.requests = self.framed(self.path / "transport/requests.frames.bin", b"HTOWNR01")
        self.responses = self.framed(self.path / "transport/responses.frames.bin", b"HTOWNS01")
        a.need(len(self.requests) == len(self.responses) == self.meta["frames"] == len(self.meta["rows"]),
               "both complete framed streams and all retained process frame receipts")
        for index, row in enumerate(self.meta["rows"]):
            a.need(row == dict(frame=index + 1, pid=self.meta["pid"],
                              response_bytes=len(self.responses[index]), stdin_open=True),
                   "every original response occurred before stdin EOF")
        self.frames = self.at = self.owner_reads = 0
        self.exit_code = None
        self.used_objects = set()
        self.cache = collections.OrderedDict()

    def framed(self, path, magic):
        raw = path.read_bytes()
        result, at = [], 0
        while at < len(raw):
            self.a.need(at + 16 <= len(raw), "whole outer frame header")
            got, size = struct.unpack_from("<8sQ", raw, at)
            self.a.need(got == magic and 32 <= size <= 1048576 and at + 16 + size <= len(raw),
                        "canonical bounded complete native frame")
            result.append(raw[at + 16:at + 16 + size])
            at += 16 + size
        self.a.need(at == len(raw), "both physical streams consumed to exact EOF")
        return result

    def event(self, kind):
        self.a.need(self.at < len(self.events), "no replay operation beyond original event EOF")
        value = self.events[self.at]
        self.a.need(value["kind"] == kind, "original Owner and exchange event order")
        self.at += 1
        return value

    def exchange(self, request):
        event = self.event("exchange")
        self.a.need(self.frames < len(self.requests) and request == self.requests[self.frames],
                    "entire regenerated current wire request equals original actual request")
        response = self.responses[self.frames]
        self.frames += 1
        self.a.need(event == dict(kind="exchange", frame=self.frames, request_bytes=len(request),
                                response_bytes=len(response), request_sha256=self.a.sha(request),
                                response_sha256=self.a.sha(response)),
                    "complete original actual exchange event")
        return response

    def owner(self):
        event = self.event("owner")
        digest = event["sha256"]
        self.a.need(event["frame"] == self.frames and event["live"] == 1 and digest in self.objects,
                    "Owner belongs to this exact retained native frame")
        row = self.objects[digest]
        self.a.need(row["file"] == "owners/" + digest + ".bin.gz" and row["sha256"] == digest,
                    "canonical full-Owner object identity")
        if digest not in self.cache:
            packed = (self.path / row["file"]).read_bytes()
            self.a.need(len(packed) == row["compressed_bytes"] and self.a.sha(packed) == row["compressed_sha256"],
                        "whole retained compressed Owner")
            raw = gzip.decompress(packed)
            self.a.need(len(raw) == row["bytes"] and self.a.sha(raw) == digest,
                        "entire independently decompressed original Owner")
            self.cache[digest] = raw
            if len(self.cache) > 2:
                self.cache.popitem(last=False)
        else:
            self.cache.move_to_end(digest)
        raw = self.cache[digest]
        self.a.need(len(raw) == event["length"] and (event["pointer"] == 0) == (len(raw) == 0),
                    "complete actual Owner pointer/length relation")
        self.used_objects.add(digest)
        self.owner_reads += 1
        return dict(pointer=event["pointer"], length=event["length"], bytes=raw, live=1)

    def finish(self):
        self.a.need(self.frames == len(self.requests) == len(self.responses)
                    and self.at == len(self.events) and self.used_objects == set(self.objects),
                    "every original frame, Owner event and whole object consumed")
        self.exit_code = self.meta["exit_code"]
        self.cache.clear()

    def poll(self):
        return self.exit_code


def verify(execution, build_report, reference=None):
    a = adapter()
    execution = Path(execution).resolve(strict=True)
    report = a.document((execution / "report.json").read_bytes())
    a.need(report["schema"] == "heptatorch.closure-common.where48.native.v1"
           and report["status"] == "PASS_CLONE1888_WHERE48_ORIGINAL_FINITE_POPULATION"
           and report["qualification_profile_sha256"] == a.PROFILE_SHA256
           and report["native_executed"] is True and report["torch_executed"] is False
           and report["historical_native_qualification_transferred"] is False,
           "explicit current whole finite execution")
    source_raw = (execution / "producer-manifest.json").read_bytes()
    a.need(a.sha(source_raw) == report["producer_manifest_sha256"], "entire producer inventory")
    inventory = a.document(source_raw)
    for relative, row in inventory.items():
        original = (execution / "producer" / relative).read_bytes()
        current = (HERE / relative).read_bytes()
        a.need(original == current and len(original) == row["bytes"] and a.sha(original) == row["sha256"],
               "whole immutable qualification source and reference: " + relative)
    records_raw = (execution / "common-records.json").read_bytes()
    a.need(a.sha(records_raw) == report["common_records_sha256"], "whole original record census")
    records = a.document(records_raw)["files"]
    admission = a.Admission(build_report, Path(build_report).parent / "heptatorch",
                            reference or report["reference_path"])
    for key, value in admission.build.items():
        if key != "report_path":
            a.need(value == report["build"][key], "same complete actual original native build")
    for relative, row in records.items():
        path = execution / relative
        actual = admission.file_digest(path, row["sha256"], row["bytes"])
        a.need(actual["mode"] == row["mode"], "whole retained file bytes and permissions")
    actual_paths = {p.relative_to(execution).as_posix() for p in execution.rglob("*") if p.is_file()}
    a.need(actual_paths == set(records) | {"common-records.json", "report.json"},
           "complete original file denominator without omissions or appended records")
    original_raw = (execution / "original-predicate-report.json").read_bytes()
    a.need(a.sha(original_raw) == report["original_predicate_report_sha256"],
           "whole original-predicate result")
    original_report = a.document(original_raw)
    proof, bound = admission.reference_binding(admission.contract, admission.ledger)
    recorded_proof = a.document((execution / "reference-binding.json").read_bytes())
    a.need(proof == recorded_proof, "all historical source, actual reference, 1587 snapshots and 32 controls rebound")
    saved = [a.document(line) for line in (execution / "actual.jsonl").read_bytes().splitlines()]
    a.need(len(saved) == len(bound["original"]) == 48, "entire original case denominator")
    processes = a.document((execution / "native-processes.json").read_bytes())["processes"]
    a.need(len(processes) == 48, "all original forty-eight native children")
    gate = admission.gate
    wire, observe = gate.native.framework()
    totals = gate.counters()
    frames = owners = objects = rollback = readonly = child_index = 0
    final_objects = []

    def finish_run(run, session, name, group_index, final):
        nonlocal frames, owners, objects, rollback, readonly, child_index
        run.finish()
        expected = processes[child_index]
        a.need(expected["name"] == expected["path"] == name
               and expected["group_index"] == group_index and expected["final"] == final
               and expected["frames"] == run.session.frames
               and expected["owner_observations"] == len(run.owners)
               and expected["owner_objects"] == len(run.owner_objects)
               and expected["exit_code"] == 0 and expected["native_sha256"] == admission.NATIVE
               and expected["rollback_bytes"] == run.rollback_bytes
               and expected["readonly_bytes"] == run.readonly_bytes,
               "entire original child result reconstructed from raw frames and Owners")
        observation = dict(frames=run.frames, owners=run.owners, structural=run.structural,
                           rollback_bytes=run.rollback_bytes, readonly_bytes=run.readonly_bytes)
        a.need(observation == a.document((run.path / "observations.json").read_bytes())
               and run.events == session.events and run.owner_objects == session.objects,
               "all retained semantic observations, ordered events and complete Owner objects regenerated")
        for item in run.owner_objects.values():
            final_objects.append(dict(item, path=name + "/" + item["file"]))
        frames += session.frames
        owners += len(run.owners)
        objects += len(run.owner_objects)
        rollback += run.rollback_bytes
        readonly += run.readonly_bytes
        child_index += 1

    for index, (original, projected) in enumerate(zip(bound["original"], bound["projected"])):
        if projected is None:
            a.need(saved[index] == admission.cases.original_only_record(bound, index),
                   "exact original unexecuted constructor boundary")
            continue
        name = "case-%04d" % index
        session = Session(execution / name, admission)
        run = gate.native.CapturedRun(wire, observe, admission.binary, execution / name,
                                      session=session, persist=False)
        state = gate.begin_geometry(run, [projected], totals)
        values = gate.execute_batch(state, run, [projected], totals)
        a.need(len(values) == 1 and values[0]["index"] == index, "one complete original native case")
        result = values[0]
        result.update(process=name, qualification_scope=projected["qualification_scope"],
            original_record_line_sha256=projected["original_record_line_sha256"],
            original_spec_sha256=admission.digest(original["spec"]),
            numerical_parity_qualified=projected["qualification_scope"] in (
                "SAME_DTYPE_NUMERICAL_COMPARISON", "PROMOTION_NUMERICAL_COMPARISON"))
        a.need(result == saved[index], "entire original case result independently replayed")
        final = gate.finish_geometry(state, run, totals)
        finish_run(run, session, name, index, final)
    name = "protocol-controls"
    session = Session(execution / name, admission)
    run = gate.native.CapturedRun(wire, observe, admission.binary, execution / name,
                                  session=session, persist=False)
    final = gate.protocol_controls(run, bound, totals)
    finish_run(run, session, name, None, final)
    a.need(totals == original_report["counts"] == report["counts"],
           "all exact original numerical and protocol counts regenerated")
    a.need(child_index == 48 and totals["cases"] == 47 and totals["success"] == 45
           and totals["rejected"] == 2 and totals["complete_snapshot_comparisons"] == 1953
           and totals["protocol_refusals"] == 82 and totals["protocol_acceptances"] == 1
           and totals["late_failure_transactions"] == 8, "complete finite population with all original gates")
    for key, value in (("frames", frames), ("owner_observations", owners),
                       ("owner_objects", objects), ("rollback_bytes", rollback), ("readonly_bytes", readonly)):
        a.need(value == report[key] == original_report[key], "whole original observed census: " + key)
    a.need(final_objects == a.document((execution / "owner-manifest.json").read_bytes())["objects"],
           "every complete original Owner object accounted")
    admission.finish_inputs(admission.ledger)
    return dict(schema="heptatorch.closure-common.where48.replay.v1",
        status="PASS_CLONE1888_WHERE48_COMPLETE_PHYSICAL_REPLAY",
        reference_cases=48, native_cases=47, numerical_successes=45, operator_refusals=2,
        protocol_refusals=82, protocol_acceptances=1, late_failure_transactions=8,
        native_processes_replayed=48, frames=frames, owner_observations=owners,
        owner_objects=objects, complete_snapshot_comparisons=1953,
        entire_original_gate_inverse=True, all_frames_and_owner_bytes_consumed=True,
        actual_torch_observations_compared=True, numerical_checker_shared_with_native=True,
        second_independent_numerical_oracle=False, native_executed=False, torch_executed=False,
        source_sha256=admission.SOURCE, native_sha256=admission.NATIVE,
        reference_only_constructor_indices=[40], full_thirteen_routes_qualified=False,
        full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("execution", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--reference", type=Path)
    args = parser.parse_args()
    a = adapter()
    a.need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
           and not sys.flags.optimize, "original pure isolated unoptimized observer")
    value = verify(args.execution, args.build_report, args.reference)
    a.save(args.output, value)
    print(json.dumps(value, sort_keys=True))


if __name__ == "__main__":
    main()

