#!/usr/bin/env python3
"""Semantic rejection checks for coherently rehashed native evidence.

The successful execution is immutable. A hardlink clone is modified only by
atomic replacement, retaining every mutant byte and the actual rejection.
"""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import shutil
import struct
import traceback

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("views_negative_pure_reader", HERE / "native_replay.py")
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)
need, sha = reader.need, reader.sha


def dump(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def lines(rows):
    return ("\n".join(json.dumps(row, sort_keys=True, separators=(",", ":")) for row in rows) + "\n").encode()


class Mutation:
    def __init__(self, original, clone, archive):
        self.original, self.clone, self.archive = original, clone, archive
        self.before = {}
        archive.mkdir()

    def write(self, relative, raw):
        relative = Path(relative)
        path = self.clone / relative
        if relative not in self.before:
            self.before[relative] = path.read_bytes()
            need((self.original / relative).read_bytes() == self.before[relative], "pristine mutation source")
        temporary = path.with_name(path.name + ".mutation-tmp")
        temporary.write_bytes(raw)
        os.replace(temporary, path)
        target = self.archive / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)

    def restore(self):
        result = []
        for relative, before in self.before.items():
            path = self.clone / relative
            after = path.read_bytes()
            need((self.original / relative).read_bytes() == before, "original evidence was not modified")
            result.append(dict(path=str(relative), before_sha256=sha(before), after_sha256=sha(after), bytes=len(after)))
            temporary = path.with_name(path.name + ".restore-tmp")
            temporary.write_bytes(before)
            os.replace(temporary, path)
        return result


def wrong_base(mutation):
    case = reader.json_lines(mutation.clone / "cases.jsonl")[0]
    batch = Path(case["session"])
    frames = reader.json_lines(mutation.clone / batch / "frames.jsonl")
    index = next(i for i, row in enumerate(frames) if row["label"] == case["id"] + "-views")
    bodies = reader.records(mutation.clone / batch / "transport/responses.frames.bin", b"HTOWNS01")
    status, records = reader.response(bodies[index])
    need(status == 0 and records[1]["opcode"] == 147, "actual view/query pair")
    payload = bytearray(records[1]["payload"])
    # Another real live Tensor handle is still not the original root identity.
    struct.pack_into("<Q", payload, 11 * 8, case["outputs"][1])
    records[1]["payload"] = bytes(payload)
    body = bytearray(b"HTORSP03" + struct.pack("<3Q", 3, len(records), 0))
    for row in records:
        body.extend(struct.pack("<4Q", row["opcode"], 0, row["value"], len(row["payload"])))
        body.extend(row["payload"])
    bodies[index] = bytes(body)
    frames[index]["response_sha256"] = sha(body)
    frames[index]["response_bytes"] = len(body)
    mutation.write(batch / "frames.jsonl", lines(frames))
    mutation.write(batch / "transport/responses.frames.bin",
                   b"".join(b"HTOWNS01" + struct.pack("<Q", len(body)) + body for body in bodies))


def missing_source(mutation):
    value = reader.json_file(mutation.clone / "inputs.json")
    del value["sources"]["tests/rankn_views/observer.py"]
    mutation.write("inputs.json", dump(value))


def wrong_pid(mutation):
    report = reader.json_file(mutation.clone / "report.json")
    batch = Path(report["sessions"][0]["name"])
    frames = reader.json_lines(mutation.clone / batch / "frames.jsonl")
    transport = reader.json_file(mutation.clone / batch / "transport/transport.json")
    terminal = reader.json_file(mutation.clone / batch / "termination.json")
    frames[0]["pid"] += 1
    transport["rows"][0]["pid"] += 1
    transport_raw = dump(transport)
    terminal["transport_sha256"] = sha(transport_raw)
    report["sessions"][0]["transport_sha256"] = sha(transport_raw)
    mutation.write(batch / "frames.jsonl", lines(frames))
    mutation.write(batch / "transport/transport.json", transport_raw)
    mutation.write(batch / "termination.json", dump(terminal))
    mutation.write("report.json", dump(report))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("execution", "reference", "build-report", "positive-replay", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    execution, output = args.execution.resolve(), args.output.resolve()
    positive = reader.json_file(args.positive_replay)
    need(positive["status"] == "PASS_RANKN_VIEWS_NATIVE_PURE_REPLAY"
         and positive["complete_reference_matrix"] is True
         and positive["reader_sha256"] == sha((HERE / "native_replay.py").read_bytes())
         and positive["execution_report_sha256"] == sha((execution / "report.json").read_bytes()),
         "completed exact-reader positive replay is required first")
    output.mkdir(parents=True, exist_ok=False)
    clone = output / "mutant-execution"
    shutil.copytree(execution, clone, copy_function=os.link)
    cases = [("wrong-live-root-handle", wrong_base, "all metadata binds physical identities"),
             ("omitted-executed-observer", missing_source, "complete executed source inventory"),
             ("rehashed-per-frame-pid", wrong_pid, "frame/child binding")]
    records = []
    try:
        for name, mutate, expected in cases:
            change = Mutation(execution, clone, output / name)
            failure, trace = None, None
            try:
                mutate(change)
                try:
                    reader.verify(clone, args.reference.resolve(), args.build_report.resolve())
                except AssertionError as exc:
                    failure, trace = str(exc), traceback.format_exc()
                need(failure is not None and expected in failure, (name, "expected independent semantic rejection", failure))
            finally:
                changed = change.restore()
            record = dict(name=name, status="REJECTED", expected_predicate=expected,
                          actual_exception=failure, traceback=trace, changed_files=changed,
                          original_evidence_unchanged=True, native_executed=False)
            (output / name / "rejection.json").write_bytes(dump(record))
            records.append(record)
            print(json.dumps(dict(name=name, status="REJECTED", actual_exception=failure)), flush=True)
        report = dict(status="PASS_RANKN_VIEWS_NATIVE_READER_REJECTIONS", cases=len(records),
                      mutations=records, exact_successful_execution_sha256=positive["execution_report_sha256"],
                      positive_replay_sha256=sha(args.positive_replay.read_bytes()),
                      reader_sha256=sha((HERE / "native_replay.py").read_bytes()),
                      checks_source_sha256=sha(Path(__file__).read_bytes()), native_executed=False,
                      torch_executed=False, original_evidence_unchanged=True, full_pytorch_rewrite_complete=False)
        (output / "report.json").write_bytes(dump(report))
    finally:
        shutil.rmtree(clone)


if __name__ == "__main__":
    main()
