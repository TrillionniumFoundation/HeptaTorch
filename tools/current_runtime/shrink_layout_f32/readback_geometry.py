#!/usr/bin/env python3
"""Purely replay every Shrink geometry request and complete physical Owner.

No HIA executable or Torch process runs here. Numerical predicates are reused
from the captured qualifier, against its independently recorded Torch answers.
Transport framing, every compressed Owner and the complete file identities are
checked again before replaying the predicates.
"""
import argparse
from functools import lru_cache
import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), "regular recorded file: " + str(path))
    before = path.stat(); raw = path.read_bytes(); after = path.stat()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(identity(before) == identity(after) and (expected is None or sha(raw) == expected),
         "complete stable bytes: " + str(path))
    return raw


def frames(raw, magic):
    result, offset = [], 0
    while offset < len(raw):
        need(len(raw) - offset >= 16, "complete transport header")
        actual, size = struct.unpack_from("<8sQ", raw, offset)
        need(actual == magic and 32 <= size <= 1 << 20 and offset + 16 + size <= len(raw),
             "bounded complete transport frame")
        result.append(raw[offset + 16:offset + 16 + size])
        offset += 16 + size
    need(offset == len(raw), "whole original transport consumed")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--expected-report-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    directory = args.directory.resolve(strict=True)
    report = json.loads(read(directory / "report.json", args.expected_report_sha256))
    values = {name: json.loads(read(directory / name, digest)) for name, digest in report["files"].items()}
    need(report["schema"] == "heptatorch.shrink-geometry384.v1" and report["cases"] == 384,
         "complete declared geometry gate")
    for path, record in values["source-inputs.json"].items():
        recorded = read(directory / record["snapshot"], record["sha256"])
        need(len(recorded) == record["bytes"] and read(Path(path), record["sha256"]) == recorded,
             "every recorded executed source remains identical")
    script = HERE / "qualify_geometry.py"
    need(str(script) in values["source-inputs.json"], "recorded qualifier identity")
    spec = importlib.util.spec_from_file_location("shrink_geometry_frozen_replay", script)
    qualifier = importlib.util.module_from_spec(spec); sys.modules[spec.name] = qualifier
    exec(compile(read(script, values["source-inputs.json"][str(script)]["sha256"]), str(script), "exec"), qualifier.__dict__)
    _, ctx = qualifier.helpers()
    fixture = qualifier.load(HERE / "fixtures.py", "shrink_geometry_replayed_fixtures")
    cases, references, expected_results = (values[n] for n in ("cases.json", "reference.json", "results.json"))
    need(cases == fixture.cases() and len(cases) == len(references) == len(expected_results) == 384,
         "all immutable cases and strict reference answers")
    provenance = values["oracle-provenance.json"]
    need(provenance["status"] == "PASS" and len(provenance["checks"]) == 11
         and all(provenance["checks"].values()), "recorded original eleven provenance checks")
    owners = values["owner-manifest.json"]
    used = set()

    @lru_cache(maxsize=8)
    def owner_bytes(digest):
        row = owners[digest]
        need(row["sha256"] == digest and row["path"] == "owners/" + digest + ".owner.xz"
             and 0 <= row["bytes"] <= 64 * (1 << 20), "bounded content-addressed Owner")
        packed = read(directory / row["path"], row["compressed_sha256"])
        need(len(packed) == row["compressed_bytes"], "complete compressed Owner")
        decoder = lzma.LZMADecompressor(memlimit=128 * (1 << 20))
        raw = decoder.decompress(packed, max_length=row["bytes"] + 1)
        need(decoder.eof and not decoder.unused_data and len(raw) == row["bytes"] and sha(raw) == digest,
             "one complete XZ stream and all original physical Owner bytes")
        return raw

    def physical(row):
        base = owners[row["sha256"]]
        need(all(row[k] == v for k, v in base.items()) and row["length"] == row["bytes"]
             and row["live"] == 1 and (row["pointer"] == 0) == (row["length"] == 0), "actual Owner event identity")
        used.add(row["sha256"])
        return dict(pointer=row["pointer"], length=row["length"], live=row["live"], bytes=owner_bytes(row["sha256"]))

    class Replay:
        run = ctx["wire"].Session.run
        error = ctx["wire"].Session.error
        def __init__(self, process):
            self.process = process
            root = directory / process["directory"]
            bound = {name: read(root / name, digest) for name, digest in process["files"].items()}
            self.requests = frames(bound["requests.frames.bin"], b"HTOWNR01")
            self.responses = frames(bound["responses.frames.bin"], b"HTOWNS01")
            self.events = [json.loads(line) for line in bound["owner-events.jsonl"].splitlines()]
            terminal = json.loads(bound["native-terminal.json"])
            transport = json.loads(bound["transport.json"])
            need(len(self.requests) == len(self.responses) == len(self.events) == process["frames"] == terminal["frames"],
                 "all original actual frame counts")
            need(terminal["exit_code"] == transport["exit_code"] == 0
                 and terminal["pid"] == transport["pid"] == process["pid"]
                 and terminal["stdin_closed"] and terminal["stdout_EOF_observed_by_frozen_finish"]
                 and terminal["stderr_EOF_observed_by_frozen_finish"]
                 and terminal["executable_sha256"] == transport["executable_sha256"] == report["native_sha256"],
                 "actual process exit, both EOFs and exact native identity")
            self.frames = 0; self.phase = "initialization"
        def owner(self):
            row = self.events[0]["before"] if self.frames == 0 else self.events[self.frames - 1]["after"]
            return physical(row)
        def exchange(self, body):
            need(self.frames < len(self.events), "no replay past the captured terminal")
            event = self.events[self.frames]
            need(event["frame"] == self.frames + 1 and event["pid"] == self.process["pid"]
                 and event["phase"] == self.phase and body == self.requests[self.frames]
                 and event["request_bytes"] == len(body) and event["request_sha256"] == sha(body),
                 "every original complete request and phase")
            need(self.owner() == physical(event["before"]), "complete Owner continuity before request")
            response = self.responses[self.frames]
            need(event["response_bytes"] == len(response) and event["response_sha256"] == sha(response),
                 "every original complete response")
            physical(event["after"])
            self.frames += 1
            return response
        def finish(self):
            need(self.frames == len(self.requests), "every original frame consumed through EOF")

    replayed, total_frames = [], 0
    processes = values["processes.json"]
    need(len(processes) == 12 and len({p["pid"] for p in processes}) == 12, "twelve distinct native children")
    for group, process in enumerate(processes):
        need(process["directory"] == "native-%03d" % group and process["start"] == group * 32 and process["count"] == 32,
             "complete fixed case partition")
        native = Replay(process)
        ctx["count"].initialize(ctx["prod"], ctx["wire"], native, ctx["Memory"], ctx["life"])
        for index in range(group * 32, (group + 1) * 32):
            result = qualifier.run_case(cases[index], references[index], native, ctx)
            need(result == expected_results[index], "all numerical, layout, lifetime predicates and saved result")
            replayed.append(result)
        native.phase = "terminal-public-audit"
        need(native.run([(53,)])[0]["value"] == 1, "actual final public owner audit")
        native.finish(); total_frames += native.frames
    need(used == set(owners), "all original physical Owners decoded and bound to actual frames")
    actual = {p.name for p in (directory / "owners").iterdir()}
    need(actual == {digest + ".owner.xz" for digest in owners}, "complete Owner file census")
    failures = [row["index"] for row in replayed if not row["passed"]]
    need(failures == report["mismatches"] and total_frames == report["frames"], "actual complete numerical result")
    output = dict(schema="heptatorch.shrink-geometry384.readback.v1", status="PASS_COMPLETE_CAPTURE_REPLAY",
        numerical_status=report["status"], original_report_sha256=args.expected_report_sha256,
        cases=len(replayed), mismatches=failures, processes=len(processes), frames=total_frames,
        owner_files=len(owners), owner_decoded_bytes=sum(row["bytes"] for row in owners.values()),
        source_sha256=report["source_sha256"], native_sha256=report["native_sha256"],
        every_request_response_and_owner_replayed=True, frozen_predicates_reused=True,
        native_executed_by_reader=False, Torch_executed_by_reader=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(output, indent=2, sort_keys=True) + "\n")
    print(json.dumps(output, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
