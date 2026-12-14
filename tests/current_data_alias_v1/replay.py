"""Replay recorded bytes through the unchanged original physical predicates.

No process is started. PID and transport fields identify the previously observed
child; they do not claim a second execution or an independent numerical oracle.
"""
import gzip
from pathlib import Path
import re
import struct

from support import document, identity, need, read, sha


def frames(raw, magic):
    result = []
    at = 0
    while at < len(raw):
        need(at + 16 <= len(raw), "complete retained wrapper header")
        actual, size = struct.unpack_from("<8sQ", raw, at)
        need(actual == magic and 32 <= size <= 1 << 20 and at + 16 + size <= len(raw),
             "ordinary complete retained wrapper frame")
        result.append(raw[at + 16:at + 16 + size])
        at += 16 + size
    need(at == len(raw), "no unconsumed wrapper bytes")
    return result


def inventory(directory):
    result = {}
    for path in sorted(directory.rglob("*")):
        need(not path.is_symlink(), "ordinary retained physical evidence path")
        if path.is_file():
            result[str(path.relative_to(directory))] = identity(path)
        else:
            need(path.is_dir(), "ordinary retained physical evidence directory")
    return result


class ReplaySession:
    def __init__(self, directory, image_sha):
        directory = Path(directory)
        self.directory, self.inputs = directory, inventory(directory)
        request_raw = read(directory / "raw/requests.frames.bin")
        response_raw = read(directory / "raw/responses.frames.bin")
        self.requests = frames(request_raw, b"HTOWNR01")
        self.responses = frames(response_raw, b"HTOWNS01")
        self.boundaries = [document(line) for line in read(directory / "owner-frames.jsonl").splitlines()]
        self.intents = [document(line) for line in read(directory / "raw/request-intents.jsonl").splitlines()]
        self.receipt = document(read(directory / "raw/transport.json"))
        manifest = document(read(directory / "owner-blob-manifest.json"))
        expected_files = {"owner-frames.jsonl", "owner-blob-manifest.json",
            "raw/requests.frames.bin", "raw/responses.frames.bin", "raw/request-intents.jsonl",
            "raw/transport.json", "raw/stderr.bin", "raw/extra-stdout-after-frames.bin"}
        expected_files.update(row["path"] for row in manifest.values())
        need(set(self.inputs) == expected_files, "all and only complete retained physical evidence files")
        self.blobs = {}
        for digest, row in manifest.items():
            need(re.fullmatch("[0-9a-f]{64}", digest) and row["sha256"] == digest
                 and row["path"] == "complete-owner/" + digest + ".bin.gz", "ordinary complete Owner blob")
            packed = read(directory / row["path"])
            need(len(packed) == row["compressed_bytes"] and sha(packed) == row["compressed_sha256"],
                 "whole retained compressed Owner")
            body = gzip.decompress(packed)
            need(len(body) == row["bytes"] and sha(body) == digest, "whole uncompressed Owner")
            self.blobs[digest] = body
        need(len(self.requests) == len(self.responses) == len(self.boundaries) ==
             len(self.intents) == self.receipt["frames"] > 0, "all actual frames and boundaries retained")
        r = self.receipt
        need(r["status"] == "PASS" and r["exit_code"] == 0
             and r["stdout_EOF"] is True and r["stderr_EOF"] is True
             and r["forced_cleanup"] is False and not r["errors"] and r["selected_image_unchanged"] is True
             and r["selected_native_sha256"] == r["actual_proc_exe_sha256"] == image_sha
             and r["request_stream_sha256"] == sha(request_raw)
             and r["response_stream_sha256"] == sha(response_raw), "complete successful actual transport")
        for name, count, digest in (
                ("stderr.bin", "stderr_bytes", "stderr_sha256"),
                ("extra-stdout-after-frames.bin", "extra_stdout_bytes", "extra_stdout_sha256")):
            raw = read(directory / "raw" / name)
            need(raw == b"" and r[count] == 0 and r[digest] == sha(raw), "complete empty final stream")
        self.pid, self.start_ticks = r["pid"], r["start_ticks"]
        self.actual_image_sha256 = self.binary_sha256 = image_sha
        self.frames, self.used = 0, set()
        self.current = self.boundaries[0]["before"]
        self.finish_receipt = None

    def owner(self):
        ref = self.current
        raw = self.blobs[ref["sha256"]]
        need(len(raw) == ref["length"], "complete recorded Owner length")
        self.used.add(ref["sha256"])
        return dict(bytes=raw, pointer=ref["pointer"], length=ref["length"])

    def exchange(self, body):
        index = self.frames
        need(index < len(self.requests), "no extra replay command")
        row, intent = self.boundaries[index], self.intents[index]
        need(body == self.requests[index] and row["index"] == index
             and row["request_bytes"] == len(body) and row["request_sha256"] == sha(body),
             "whole regenerated request equals actual retained request")
        wrapper = b"HTOWNR01" + struct.pack("<Q", len(body)) + body
        need(intent == dict(frame=index + 1, intended_bytes=len(wrapper), intended_sha256=sha(wrapper)),
             "complete actual write intent")
        need(all(self.current[field] == row["before"][field] for field in ("pointer", "length", "sha256")),
             "unbroken entire Owner boundary chain")
        self.owner()
        response = self.responses[index]
        need(len(response) == row["response_bytes"] and sha(response) == row["response_sha256"],
             "whole actual response")
        self.current = row["after"]
        self.owner()
        self.frames += 1
        return response

    def finish(self):
        need(self.frames == len(self.requests) and self.used == set(self.blobs),
             "every recorded frame and complete Owner blob consumed")
        need(inventory(self.directory) == self.inputs, "every complete physical record unchanged after replay")
        self.finish_receipt = self.receipt
        return self.receipt


def native_class(original_native, directories):
    class ReplayNative(original_native):
        def __init__(self, binary, source, owner_module, directory, image_sha):
            owner_module.pin_profile(binary, source)
            self.owner, self.directory = owner_module, directory
            directory.mkdir(exist_ok=False)
            (directory / "complete-owner").mkdir()
            self.blobs, self.boundaries = {}, []
            self.journal = (directory / "owner-frames.jsonl").open("x")
            selected = directories[directory.parent.name]
            self.s = ReplaySession(selected, image_sha)
    return ReplayNative
