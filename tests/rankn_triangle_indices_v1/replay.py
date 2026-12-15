#!/usr/bin/env python3
"""Purely read all triangular transport and whole-Owner evidence; execute no native program."""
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
        return s.observer.Memory(self.owner(label)["bytes"])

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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("native", "runtime", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--reference", type=Path)
    args = parser.parse_args()
    root = args.native.resolve(strict=True)
    report_bytes = (root / "report.json").read_bytes()
    report = json.loads(report_bytes)
    s.need(report["schema"] == "heptatorch.rankn-triangle-indices.native.v1"
           and report["status"] == "PASS_NATIVE_TRIANGLE_INDICES_DECLARED_POPULATION"
           and report["native_executed"] is True
           and report["actual_torch_comparison"] == (args.reference is not None),
           "complete original actual-native qualification required")
    build = native.bind(args.runtime.resolve(strict=True), args.build_report.resolve(strict=True))
    s.need(build == report["build"], "same complete actual native source and ELF")
    recipes, observed, reference = native.population(args.reference)
    s.need(report["actual_reference_cases"] == (len(native.cases.cases()) if reference is not None else 0)
           and report["mathematical_boundary_cases"] == len(native.cases.boundaries()),
           "recomputed actual-reference and mathematical-boundary populations")
    s.need(reference == report["reference"]
           and native.cases.digest(recipes) == report["population_sha256"]
           and len(recipes) == len(observed) == report["cases"],
           "same entire frozen population and independently observed Torch reference")
    required_sources = {str(path.relative_to(native.ROOT)) for path in native.producer_paths()}
    s.need(set(report["sources"]) == required_sources, "complete exact producer inventory")
    for relative, digest in report["sources"].items():
        archived = (root / "producer" / relative).read_bytes()
        s.need(s.sha(archived) == digest
               and (native.ROOT / relative).read_bytes() == archived,
               ("unchanged full producer bytes", relative))
    original_results = json_lines(root / "cases.jsonl")
    s.need(len(original_results) == len(recipes), "complete original result population")
    session_rows = report["sessions"]
    expected_names = [f"batch-{i:04d}" for i in range((len(recipes) + 31) // 32)] + ["controls"]
    s.need([row["directory"] for row in session_rows] == expected_names,
           "exact original batching and controls")
    completed, replayed = [], []
    cursor = 0
    for session in session_rows[:-1]:
        run = Replay(root / session["directory"], build)
        native.prepare(run)
        count = min(32, len(recipes) - cursor)
        for _ in range(count):
            result = native.execute(run, recipes[cursor], observed[cursor])
            result["session"] = session["directory"]
            s.need(result == original_results[cursor],
                   "all original numerical, ownership and lifecycle predicates replay")
            completed.append(result)
            cursor += 1
        replayed.append(run.finish(session))
    control_run = Replay(root / "controls", build)
    native.prepare(control_run)
    s.need(native.controls(control_run) == report["controls"],
           "complete protocol, AD-refusal and transaction controls replay")
    replayed.append(control_run.finish(session_rows[-1]))
    s.need(cursor == len(recipes)
           and sum(row["frames"] for row in replayed) == report["frames"]
           and sum(row["owner_observations"] for row in replayed) == report["owner_observations"]
           and sum(row["rollback_frames"] for row in replayed) == report["rollback_frames"]
           and sum(row["outcome"] == "success" for row in completed) == report["successes"]
           and sum(row["outcome"] == "error" for row in completed) == report["argument_refusals"],
           "complete original numerical and physical observation counts")
    inventory = []
    for path in sorted(root.rglob("*")):
        s.need(not path.is_symlink(), "original evidence has no symlink redirection")
        if path.is_file():
            raw = path.read_bytes()
            inventory.append(dict(path=str(path.relative_to(root)),
                                  bytes=len(raw), sha256=s.sha(raw)))
    s.need((root / "report.json").read_bytes() == report_bytes,
           "original report unchanged during pure readback")
    args.output.mkdir(parents=True, exist_ok=False)
    inventory_raw = (json.dumps(inventory, sort_keys=True, separators=(",", ":")) + "\n").encode()
    (args.output / "input-inventory.json").write_bytes(inventory_raw)
    result = dict(schema="heptatorch.rankn-triangle-indices.pure-replay.v1",
                  status="PASS_COMPLETE_TRIANGLE_INDICES_RAW_REPLAY",
                  original_report_sha256=s.sha(report_bytes), build=build,
                  population_sha256=report["population_sha256"],
                  cases=len(completed), actual_reference_cases=report["actual_reference_cases"],
                  mathematical_boundary_cases=report["mathematical_boundary_cases"],
                  frames=report["frames"],
                  owner_observations=report["owner_observations"],
                  rollback_frames=report["rollback_frames"], sessions=replayed,
                  complete_owner_bytes_read=sum(r["complete_owner_bytes_read"] for r in replayed),
                  complete_files_read=len(inventory), input_inventory_sha256=s.sha(inventory_raw),
                  actual_native_execution_in_this_reader=False, torch_execution_in_this_reader=False,
                  full_pytorch_rewrite_complete=False)
    (args.output / "report.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key != "sessions"}, sort_keys=True))


if __name__ == "__main__":
    main()
