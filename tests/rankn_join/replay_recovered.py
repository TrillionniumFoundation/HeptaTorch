#!/usr/bin/env python3
"""New archive-only join replay; never starts a native or Torch process.

Owner blobs are read with a small bounded cache so a complete multi-gigabyte
logical archive can be verified without keeping its uncompressed bytes in RAM.
"""
import argparse
from functools import lru_cache
import gzip
import importlib.util
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("replay_recovered_join_support", HERE / "recovered_support.py")
s = importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
wire = s.module(s.ROOT / "tests/differentiable_view_native_review/protocol.py", "recovered_archive_wire")
observer = s.module(s.ROOT / "tests/rankn_tensor/observer.py", "recovered_archive_owner")
SOURCE = "d764c800fd50f693ae33e65999eb9603399e2245952535eda51eaca0240ed180"
ELF = "aecf086a4ea89c4fc0f256f60639f2b5bd610dc9bf37122f7fb0e6ecd58096c0"


def create(source):
    geometry = s.inputs.geometry(source); data = bytes.fromhex(source["physical_hex"])
    return (147, 1, 1, wire.Payload(geometry), len(geometry), wire.Payload(data), len(data), 0)


def join(handles, action=1, dim=0):
    return (156, 1, action, len(handles), wire.Payload(struct.pack("<" + "Q" * len(handles), *handles)), dim, 0, 0)


def release(handles):
    return [(147, 1, 5, h) for h in handles]


class Archive:
    def __init__(self, path):
        self.path = path
        self.block_index = None
        index = path.parent / "owner-blocks.jsonl.gz"
        if index.exists():
            self.block_index = {}
            for line in gzip.decompress(index.read_bytes()).splitlines():
                item = json.loads(line)
                s.need(item["path"] not in self.block_index, "unique complete Owner block index")
                self.block_index[item["path"]] = item
        self.observed = json.loads((path / "observations.json").read_text())
        self.transport = json.loads((path / "transport/transport.json").read_text())
        requests = s.frame_parts((path / "transport/requests.frames.bin").read_bytes(), b"HTOWNR01")
        responses = s.frame_parts((path / "transport/responses.frames.bin").read_bytes(), b"HTOWNS01")
        t = self.transport
        s.need(len(requests) == len(responses) == len(self.observed["frames"]) == t["frames"] == len(t["rows"]),
               "complete ordered transport and observation census")
        s.need(t["exit_code"] == 0 and t["responses_before_stdin_eof"] is True and t["executable_sha256"] == ELF,
               "actual exact native image, successful exit and responses before stdin EOF")
        self.owners = {}
        self.owner_bytes = 0
        for entry in self.observed["owners"]:
            s.need(entry["label"] not in self.owners, "unique Owner snapshot label")
            self.owners[entry["label"]] = entry
            raw = self.blob(entry["file"])
            s.need(len(raw) == entry["length"] and s.sha(raw) == entry["sha256"], "complete unchanged Owner snapshot")
            self.owner_bytes += len(raw)
        self.frames, self.rollback, self.readonly, self.refusals = {}, 0, 0, 0
        for number, (req, resp, record, timing) in enumerate(zip(requests, responses, self.observed["frames"], t["rows"]), 1):
            s.need(record["frame"] == timing["frame"] == number
                   and timing["pid"] == t["pid"] and timing["stdin_open"] is True
                   and timing["response_bytes"] == len(resp), "each actual frame belongs to same live child")
            s.need(s.sha(req) == record["request_sha256"] and s.sha(resp) == record["response_sha256"], "raw frame identities")
            commands, (status, values) = s.request(req), s.response(resp)
            s.need(len(commands) == record["commands"] and status == record["expected_status"] == record["observed_status"],
                   "complete observed command count and status")
            label = record["label"]; s.need(label not in self.frames, "unique transaction labels")
            if status or record.get("readonly"):
                a, b = self.owners[label + "-before"], self.owners[label + "-after"]
                before, after = self.blob(a["file"]), self.blob(b["file"])
                s.need(a["frame"] == number - 1 and b["frame"] == number and before == after
                       and len(before) == record["owner_length"]
                       and s.sha(before) == record["owner_before_sha256"] == record["owner_after_sha256"],
                       "whole same-transaction Owner byte equality")
                if status:
                    s.need(a["pointer"] == b["pointer"] and record["rollback"] and not values,
                           "refusal preserves original allocation and publishes no result")
                    self.rollback += len(before); self.refusals += 1
                else:self.readonly += len(before)
            if not status:
                s.need(len(commands) == len(values) and [c[0] for c in commands] == [v["opcode"] for v in values],
                       "complete ordered successful command records")
            self.frames[label] = dict(raw=req, status=status, values=values, number=number)
        s.need(self.rollback == self.observed["rollback_bytes"] and self.readonly == self.observed["readonly_bytes"],
               "independently derived rollback and read-only byte totals")

    @lru_cache(maxsize=4)
    def blob(self, filename):
        rel = Path(filename)
        s.need(not rel.is_absolute() and ".." not in rel.parts, "relative archive member")
        if self.block_index is not None:
            entry = self.block_index[str(Path(self.path.name) / rel)]
            body = b"".join(self.block(key) for key in entry["blocks"])
            s.need(len(body) == entry["bytes"] and s.sha(body) == entry["sha256"],
                   "complete losslessly reconstructed original physical Owner")
            return body
        return gzip.decompress((self.path / rel).read_bytes())

    @lru_cache(maxsize=128)
    def block(self, key):
        s.need(len(key) == 64 and all(c in "0123456789abcdef" for c in key), "content-addressed block name")
        raw = gzip.decompress((self.path.parent / "owner-blocks" / (key + ".gz")).read_bytes())
        s.need(0 < len(raw) <= 65536 and s.sha(raw) == key, "complete exact archived byte block")
        return raw

    def memory(self, label, frame):
        entry = self.owners[label]
        s.need(entry["frame"] == frame, "physical observation belongs to exact frame")
        return observer.Memory(self.blob(entry["file"]))

    def expect(self, label, commands, status=0):
        frame = self.frames[label]
        s.need(frame["raw"] == wire.packet(commands) and frame["status"] == status,
               "literal complete transaction and independently specified outcome: " + label)
        return frame


def case(archive, sample):
    row, label = sample["input"], sample["input"]["id"]
    commands = [create(source) for source in row["tensors"]]
    count = len(commands)
    for i in range(count):commands += [(147, 1, 2, wire.reference(i + 1)), (147, 1, 3, wire.reference(i + 1))]
    first = archive.expect(label + "-create", commands)
    records = first["values"]; handles = [r["value"] for r in records[:count]]
    before = archive.memory(label + "-before", first["number"])
    originals, witnesses = [], []
    for i, (h, expected) in enumerate(zip(handles, sample["tensors"])):
        query = s.metadata(records[count + 2 * i], records[count + 2 * i + 1], h, expected)
        originals.append(s.tensor(before, h, expected, query)); witnesses.append(s.witness(before, h))
    output = None
    if sample["status"] == "error":
        operation = archive.expect(label + "-refused", [join(handles, row["action"], row["dim"])], 2)
    else:
        operation = archive.expect(label + "-join", [join(handles, row["action"], row["dim"]),
            (147, 1, 2, wire.reference(1)), (147, 1, 3, wire.reference(1))])
        value, query, read = operation["values"]
        s.need(value["opcode"] == 156 and not value["payload"], "new result identity without fabricated payload")
        output = value["value"]; q = s.metadata(query, read, output, sample["result"])
    s.need(operation["number"] == first["number"] + 1, "operation follows source creation")
    after = archive.memory(label + "-after", operation["number"])
    s.need(witnesses == [s.witness(after, h) for h in handles], "every actual input-owned byte unchanged")
    if output is not None:
        value = s.tensor(after, output, sample["result"], q)
        for field in ("token", "storage", "version_handle"):
            s.need(value[field] not in {x[field] for x in originals}, "fresh result " + field)
    final = archive.expect(label + "-release", release(handles + ([output] if output is not None else [])))
    s.need(final["number"] == operation["number"] + 1, "release follows complete join transaction")
    s.empty(archive.memory(label + "-released", final["number"]))
    return [label + "-create", label + ("-refused" if sample["status"] == "error" else "-join"), label + "-release"]


def bind_report(path, expected_status):
    report = json.loads((path / "report.json").read_text())
    s.need(report["status"] == expected_status and report["reference_sha256"] == s.REFERENCE_SHA
           and report["build"]["source_sha256"] == SOURCE and report["build"]["native_sha256"] == ELF
           and report["full_pytorch_rewrite_complete"] is False
           and report["former_controller_byte_equality"] is False, "exact reviewed image and explicit post-reset provenance")
    for name, digest in report["source_files"].items():
        s.need(s.sha((path / "producer" / name).read_bytes()) == digest
               and s.sha((HERE / name).read_bytes()) == digest, "complete actual new producer source " + name)
    return report


def matrix(path, reference):
    report = bind_report(path, "PASS_RECOVERED_JOIN_NATIVE_MATRIX")
    _, rows = s.reference(reference)
    archive = Archive(path / "numerical")
    labels = []
    for index, row in enumerate(rows):
        labels += case(archive, row)
        if (index + 1) % 500 == 0:print(json.dumps(dict(replayed=index + 1, total=len(rows))), flush=True)
    s.need(list(archive.frames) == labels and len(labels) == report["frames"] == 10158
           and len(archive.owners) == report["complete_owner_observations"] == 11262
           and archive.refusals == report["errors"] == 552
           and report["cases"] == 3386 and report["successes"] == 2834,
           "complete literal matrix and physical archive census")
    return dict(status="PASS_RECOVERED_JOIN_ARCHIVE_REPLAY", cases=3386, successes=2834, errors=552,
                frames=len(labels), complete_owner_observations=len(archive.owners),
                complete_owner_bytes=archive.owner_bytes, rollback_bytes=archive.rollback,
                source_sha256=SOURCE, native_sha256=ELF, reference_sha256=s.REFERENCE_SHA,
                native_report_sha256=s.sha((path / "report.json").read_bytes()),
                native_executed=False, torch_executed=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("matrix",))
    for name in ("native", "reference", "output"):parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args(); s.pin_helpers()
    result = matrix(args.native, args.reference)
    with args.output.open("x") as stream:stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
