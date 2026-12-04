#!/usr/bin/env python3
"""Recheck recorded matrix frames and complete physical owners without native/Torch execution."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def split_frames(raw, magic):
    frames, at = [], 0
    while at < len(raw):
        assert at + 16 <= len(raw)
        observed, size = struct.unpack_from("<8sQ", raw, at)
        assert observed == magic and 32 <= size <= 1 << 20 and at + 16 + size <= len(raw)
        frames.append(raw[at + 16:at + 16 + size])
        at += 16 + size
    return frames


class Replay:
    def __init__(self, directory, w):
        self.directory, self.w = directory, w
        self.requests = split_frames((directory / "requests.frames.bin").read_bytes(), b"HTOWNR01")
        self.responses = split_frames((directory / "responses.frames.bin").read_bytes(), b"HTOWNS01")
        assert len(self.requests) == len(self.responses)
        self.owners = json.loads((directory / "owner-events.json").read_text())
        self.receipt = json.loads((directory / "transport.json").read_text())
        assert self.receipt["exit_code"] == 0 and self.receipt["responses_before_stdin_eof"]
        assert self.receipt["frames"] == len(self.responses)
        self.frames = self.owner_index = 0

    def exchange(self, request):
        assert self.frames < len(self.requests)
        assert request == self.requests[self.frames], (self.directory, self.frames, "original request differs")
        result = self.responses[self.frames]
        self.frames += 1
        return result

    def run(self, commands):
        status, records = self.w.parse(self.exchange(self.w.packet(commands)))
        assert status == 0 and len(records) == len(commands)
        assert [r["opcode"] for r in records] == [c[0] for c in commands]
        return records

    def owner(self):
        assert self.owner_index < len(self.owners)
        record = self.owners[self.owner_index]
        self.owner_index += 1
        assert record["frame"] == self.frames, (self.directory, self.owner_index, self.frames, record)
        raw = gzip.decompress((self.directory / record["path"]).read_bytes())
        assert len(raw) == record["length"] and sha(raw) == record["sha256"]
        return {"pointer": record["pointer"], "length": record["length"], "bytes": raw, "live": record["live"]}

    def finish(self):
        assert self.frames == len(self.requests) and self.owner_index == len(self.owners)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    a = parser.parse_args()
    assert not sys.flags.optimize
    q = load(a.repository / "tools/current_runtime/empty_strided_offset/qualify.py", "empty_offset_replay_predicates")
    report = json.loads((a.evidence / "qualification.json").read_text())
    assert report["status"] == "SCOPED_PASS"
    for path, digest in report["input_pins"].items():
        candidate = a.evidence / "source-inputs" / Path(path).name
        if candidate.exists():
            assert sha(candidate.read_bytes()) == digest
    assert (a.evidence / "source-inputs/qualify.py").read_bytes() == Path(q.__file__).read_bytes()
    m = {name: q.load(a.repository / "tools/current_runtime" / path, "empty_replay_" + name, pin)
         for name, (path, pin) in q.PINS.items()}
    w = m["prod"].load(a.repository / "tests/integer_tensor_review/wire/protocol.py", "empty_replay_wire", m["prod"].WIRE)
    m["prod"].bind(a.repository / "tests/half_logical/native.py", m["prod"].OWNER)
    sys.path.insert(0, str(a.repository / "tests"))
    from half_logical.native import Memory
    recipes = list(q.cases(a.repository))
    assert recipes == json.loads((a.evidence / "recipes.json").read_text())
    rows = json.loads((a.evidence / "matrix.json").read_text())
    assert len(rows) == len(recipes) == report["cases"]
    matrix_frames = owner_reads = 0
    for start in range(0, len(recipes), 80):
        session = Replay(a.evidence / ("matrix-%04d" % start), w)
        assert session.receipt["executable_sha256"] == report["native_sha256"]
        m["count"].initialize(m["prod"], w, session, Memory, m["life"])
        for row, spec in zip(rows[start:start + 80], recipes[start:start + 80]):
            assert row["recipe"] == spec
            dtype, raw = spec["dtype"], q.input_raw(spec["dtype"])
            root = m["prod"].create(w, session, dtype, (2,), raw)
            q.check_family(m, w, Memory, session, root, raw, dtype, [2], [])
            before = session.owner()
            counter = Memory(before["bytes"]).q(120)
            request = w.packet([q.packet(w, root, spec["shape"], spec["strides"], spec["offset"])])
            status, records = w.parse(session.exchange(request))
            if not row["accepted"]:
                assert status == row["native_status"] == 3 and records == [] and session.owner() == before
                assert row["complete_owner_rollback"] and row["error"]["type"] in ("RuntimeError", "OverflowError")
            else:
                assert status == 0 and len(records) == 1 and sha(request) == row["request_sha256"]
                wanted = row["reference"]
                assert wanted["incarnation"] == counter + 1 and wanted["created_version"] == 0
                assert wanted["shape"] == spec["shape"] and wanted["strides"] == spec["strides"]
                assert wanted["offset"] == spec["offset"] and wanted["numel"] == 0
                token = records[0]["value"]
                q.check_family(m, w, Memory, session, root, raw, dtype, [2], [(token, wanted)])
                session.run([(41, token)])
                q.check_family(m, w, Memory, session, root, raw, dtype, [2], [])
            session.run([(41, root)])
        q.terminal(m, w, Memory, session)
        matrix_frames += session.frames
        owner_reads += session.owner_index
    all_frames = all_owner_reads = full_owner_bytes = 0
    for transport in report["transports"]:
        directory = a.evidence / transport["directory"]
        assert sha((directory / "transport.json").read_bytes()) == transport["receipt_sha256"]
        session = Replay(directory, w)
        assert session.receipt["executable_sha256"] == transport["native_sha256"]
        assert len(session.requests) == transport["frames"]
        for request, response in zip(session.requests, session.responses):
            assert request[:8] == b"HTORCH03"
            count, extent, reserved = struct.unpack_from("<3Q", request, 8)
            assert extent == len(request) and reserved == 0 and 32 + count * 64 <= extent
            status, records = w.parse(response)
            if not status:
                assert len(records) == count
                assert [r["opcode"] for r in records] == [struct.unpack_from("<Q", request, 32 + i * 64)[0] for i in range(count)]
            else:
                assert not records
        for owner in session.owners:
            raw = gzip.decompress((directory / owner["path"]).read_bytes())
            assert len(raw) == owner["length"] and sha(raw) == owner["sha256"]
            assert 0 <= owner["frame"] <= len(session.requests) and owner["live"] == 1
            full_owner_bytes += len(raw)
        all_frames += len(session.requests)
        all_owner_reads += len(session.owners)
    assert all_frames == report["frames"]
    result = {"schema": "heptatorch.empty-offset-physical-readback.v1", "status": "PASS",
              "native_executed": False, "pytorch_executed": False,
              "matrix_cases_replayed": len(rows), "matrix_frames_replayed": matrix_frames,
              "matrix_owner_predicates_replayed": owner_reads,
              "all_recorded_frames_decoded": all_frames, "all_owner_reads_verified": all_owner_reads,
              "complete_owner_bytes_verified": full_owner_bytes,
              "all84_descriptor_and8_table_matrix_predicates_preserved": True,
              "additional_lifetime_guard_resource_scope": "complete original transport and physical-byte integrity readback",
              "qualification_sha256": sha((a.evidence / "qualification.json").read_bytes())}
    a.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
