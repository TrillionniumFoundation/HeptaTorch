#!/usr/bin/env python3
"""Purely read all triangle graph transport and whole-Owner evidence; execute no native program."""
import argparse
import importlib.util
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


native = load(HERE / "native.py", "triangle_recorded_predicates")
s = native.s
cas = load(HERE.parent / "rankn_views/owner_cas.py", "triangle_owner_cas_reader")


def json_lines(path):
    return [json.loads(line) for line in path.read_bytes().splitlines() if line.strip()]


class Replay:
    def __init__(self, directory, build):
        self.output = directory
        self.frames = json_lines(directory / "frames.jsonl")
        self.witnesses = json_lines(directory / "owner-witnesses.jsonl")
        self.transport = json.loads((directory / "transport/transport.json").read_text())
        self.request_stream = (directory / "transport/requests.frames.bin").open("rb")
        self.response_stream = (directory / "transport/responses.frames.bin").open("rb")
        self.reader = cas.Reader(directory / "owner-cas")
        self.calls = self.owners = self.rollbacks = self.logical_owner_bytes = 0
        s.need(self.transport["exit_code"] == 0
               and self.transport["responses_before_stdin_eof"] is True
               and self.transport["executable_sha256"] == build["native_sha256"],
               "actual completed transport names selected ELF")
        s.need(self.transport["frames"] == len(self.frames)
               == len(self.transport["rows"]), "complete recorded transport population")
        for index, row in enumerate(self.transport["rows"], 1):
            s.need(row["frame"] == index and row["pid"] == self.transport["pid"]
                   and row["stdin_open"] is True, "each response completed before stdin EOF")
        self.call([], "initialize")

    def owner(self, label):
        s.need(self.owners < len(self.witnesses), "required whole Owner observation exists")
        witness = self.witnesses[self.owners]
        s.need(witness["label"] == label and witness["frame"] == self.calls
               and witness["pid"] == self.transport["pid"],
               "whole Owner observation at exact logical boundary")
        raw = self.reader.get(witness["sha256"], witness["length"])
        s.need(s.sha(raw) == witness["sha256"] and len(raw) == witness["length"],
               "every byte of the complete Owner reconstructed")
        self.owners += 1
        self.logical_owner_bytes += len(raw)
        return dict(pointer=witness["pointer"], length=witness["length"], bytes=raw, live=1)

    def memory(self, label):
        return native.observer.Memory(self.owner(label)["bytes"])

    @staticmethod
    def frame(stream, magic):
        head = stream.read(16)
        s.need(len(head) == 16, "complete outer transport header")
        got_magic, length = struct.unpack("<8sQ", head)
        s.need(got_magic == magic and 32 <= length <= 1 << 20,
               "exact outer transport framing")
        body = stream.read(length)
        s.need(len(body) == length, "complete framed transport body")
        return body

    def call(self, commands, label, status=0):
        s.need(self.calls < len(self.frames), "required wire frame exists")
        before = self.owner(label + ":before") if status else None
        requested = s.wire.packet(commands)
        recorded_request = self.frame(self.request_stream, b"HTOWNR01")
        s.need(recorded_request == requested,
               (label, "complete original request equals frozen recipe including raw bytes"))
        response = self.frame(self.response_stream, b"HTOWNS01")
        actual, replies = s.wire.parse(response)
        self.calls += 1
        expected_record = dict(label=label, frame=self.calls, expected_status=status,
                               actual_status=actual, request_sha256=s.sha(requested),
                               response_sha256=s.sha(response))
        s.need(self.transport["rows"][self.calls - 1]["response_bytes"] == len(response),
               "recorded response length is complete")
        if status:
            after = self.owner(label + ":after")
            s.need(before == after, "complete original failed transaction preserved Owner and pointer")
            self.rollbacks += 1
            expected_record["owner_unchanged"] = True
        s.need(self.frames[self.calls - 1] == expected_record,
               (label, "exact original frame receipt"))
        s.need(actual == status, (label, "actual recorded transaction status", actual, status))
        if status:
            s.need(replies == [], "failed transaction exported no partial responses")
        else:
            s.need(len(replies) == len(commands)
                   and [r["opcode"] for r in replies] == [c[0] for c in commands],
                   "complete successful ordered response population")
        return replies

    def finish(self, expected):
        s.need(self.calls == len(self.frames) == expected["frames"]
               and self.owners == len(self.witnesses) == expected["owner_observations"]
               and self.rollbacks == expected["rollback_frames"],
               "all original frames and all original Owner observations consumed exactly")
        s.need(self.request_stream.read() == self.response_stream.read() == b"",
               "no unconsumed transport suffix")
        self.request_stream.close()
        self.response_stream.close()
        owner_names = {path.stem for path in (self.output / "owner-cas/owners").glob("*.json")}
        block_names = {path.stem for path in (self.output / "owner-cas/blocks").glob("*.gz")}
        s.need(self.reader.used_owners == owner_names
               and self.reader.used_blocks == block_names,
               "every complete retained Owner manifest and block was actually read")
        storage = expected["owner_storage"]
        s.need(storage["actual_observations"] == self.owners
               and storage["cumulative_raw_bytes"] == self.logical_owner_bytes
               and storage["unique_owners"] == len(owner_names)
               and storage["unique_blocks"] == len(block_names)
               and storage["full_raw_owner_bytes_retained"] is True,
               "exact original lossless storage population")
        return dict(directory=self.output.name, frames=self.calls,
                    owner_observations=self.owners, rollback_frames=self.rollbacks,
                    complete_owner_bytes_read=self.logical_owner_bytes,
                    unique_owners=len(owner_names), unique_blocks=len(block_names))


def inventory(root):
    result = {}
    for path in sorted(root.rglob("*")):
        s.need(not path.is_symlink(), "complete original evidence has no symlink redirection")
        if path.is_file():
            result[path.relative_to(root).as_posix()] = native.reader.identity(path)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("native", "runtime", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--reference", type=Path)
    mode.add_argument("--capture-only", action="store_true")
    args = parser.parse_args()
    root = args.native.resolve(strict=True)
    originals = inventory(root)
    report = json.loads((root / "report.json").read_bytes())
    expected_status = "PASS_NATIVE_TRIANGLE_AUTOGRAD_CAPTURE_ONLY" if args.capture_only else \
                      "PASS_NATIVE_TRIANGLE_AUTOGRAD_ACTUAL_DIFFERENTIAL"
    s.need(report["schema"] == "heptatorch.rankn-triangle-autograd.native.v1"
           and report["status"] == expected_status and report["native_executed"] is True
           and report["actual_torch_comparison"] is (not args.capture_only),
           "complete original native capture or actual differential, explicitly distinguished")
    binary, build_report = args.runtime.resolve(strict=True), args.build_report.resolve(strict=True)
    build = native.bind(binary, build_report)
    s.need(build == report["build"] == report["post_execution_build"], "same complete source, ELF and paired products")
    recipes = native.cases.cases()
    observations, reference = (None, None) if args.capture_only else native.reader.read(args.reference, recipes)
    s.need(reference == report["reference"] and len(recipes) == report["cases"] == report["planned_cases"] == 906
           and native.cases.digest(recipes) == report["population_sha256"], "same entire fixed906 population")
    required = {path.relative_to(native.ROOT).as_posix() for path in native.producer_paths()}
    s.need(set(report["sources"]) == required, "complete original producer census")
    for relative, sha in report["sources"].items():
        raw = (root / "producer" / relative).read_bytes()
        s.need(s.sha(raw) == sha and raw == (native.ROOT / relative).read_bytes(),
               "all original producer bytes remain identical")
    results = json_lines(root / "cases.jsonl")
    s.need(len(results) == len(recipes), "every original result retained")
    expected_names = [f"batch-{i:04d}" for i in range((len(recipes) + 31) // 32)] + ["controls"]
    s.need([row["directory"] for row in report["sessions"]] == expected_names, "exact original sessions")
    cursor, replayed = 0, []
    for session in report["sessions"][:-1]:
        run = Replay(root / session["directory"], build)
        count = min(32, len(recipes) - cursor)
        for _ in range(count):
            row = native.execute(run, recipes[cursor], None if observations is None else observations[cursor])
            row["session"] = session["directory"]
            s.need(row == results[cursor], "all raw-owner, graph, gradient and numerical observations replay exactly")
            cursor += 1
        replayed.append(run.finish(session))
        print(native.reader.canonical(dict(completed=cursor, planned=len(recipes))), flush=True)
    run = Replay(root / "controls", build)
    s.need(native.controls(run) == report["controls"], "all original protocol and rollback controls replay")
    replayed.append(run.finish(report["sessions"][-1]))
    s.need(cursor == len(recipes) and report["backward_successes"] == 4 * len(recipes),
           "complete fixed graph and backward denominators")
    for field in ("frames", "owner_observations", "rollback_frames"):
        s.need(sum(item[field] for item in replayed) == report[field], "complete original " + field)
    s.need(native.bind(binary, build_report) == build, "all complete build artifacts remain unchanged after replay")
    if observations is not None:
        s.need(native.reader.read(args.reference, recipes)[1] == reference, "all actual reference original bytes unchanged")
    s.need(inventory(root) == originals, "every complete original file, exact census and hash unchanged during readback")
    result = dict(schema="heptatorch.rankn-triangle-autograd.replay.v1",
        status="PASS_COMPLETE_TRIANGLE_AUTOGRAD_CAPTURE_READBACK" if args.capture_only else
               "PASS_COMPLETE_TRIANGLE_AUTOGRAD_ACTUAL_DIFFERENTIAL_READBACK",
        cases=cursor, backward_successes=4 * cursor, build=build, reference=reference,
        complete_owner_bytes_read=sum(row["complete_owner_bytes_read"] for row in replayed),
        frames=sum(row["frames"] for row in replayed),
        owner_observations=sum(row["owner_observations"] for row in replayed),
        rollback_frames=sum(row["rollback_frames"] for row in replayed),
        complete_original_files=len(originals), complete_original_bytes=sum(row["bytes"] for row in originals.values()),
        original_inventory=originals, sessions=replayed, original_report=native.reader.identity(root / "report.json"),
        actual_torch_comparison=not args.capture_only, native_executed_by_reader=False,
        torch_executed_by_reader=False, original_evidence_modified=False, full_pytorch_rewrite_complete=False)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "report.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(native.reader.canonical({k:v for k,v in result.items() if k not in
                                  ("original_inventory", "sessions", "build", "reference")}))


if __name__ == "__main__":
    main()
