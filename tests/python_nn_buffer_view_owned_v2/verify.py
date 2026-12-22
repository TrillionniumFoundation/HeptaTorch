#!/usr/bin/env python3
"""Verify complete frozen Buffer/view/gradient evidence without a native executable."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import tarfile

def digest(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def outer_frames(raw, magic):
    frames = []
    offset = 0
    while offset < len(raw):
        assert offset + 16 <= len(raw), "truncated owned-session header"
        assert raw[offset:offset + 8] == magic
        size = struct.unpack_from("<Q", raw, offset + 8)[0]
        end = offset + 16 + size
        assert end <= len(raw), "truncated owned-session body"
        frames.append(raw[offset:end])
        offset = end
    assert offset == len(raw)
    return frames

def verify_wire(files):
    sessions = frames = refusals = 0
    for path in sorted(files):
        if not path.startswith("qualification/") or not path.endswith("/requests.frames.bin"):
            continue
        parent = path.rsplit("/", 1)[0]
        requests = outer_frames(files[path], b"HTOWNR01")
        responses = outer_frames(files[parent + "/responses.frames.bin"], b"HTOWNS01")
        assert len(requests) == len(responses), parent
        transport = json.loads(files[parent + "/transport.json"])
        assert transport["exit_code"] == 0 and transport["clean_eof"]
        assert transport["process_stopped"] and transport["cleanup_errors"] == []
        assert transport["error"] is None
        assert transport["attempted_frames"] == transport["completed_frames"] == len(requests)
        assert transport["binary_before"] == transport["binary_after"]
        assert files[parent + "/stderr.bin"] == files[parent + "/stdout-after-responses.bin"] == b""
        for name in ("requests.frames.bin", "responses.frames.bin", "frames.jsonl"):
            assert digest(files[parent + "/" + name]) == transport[name]
        events = [json.loads(line) for line in files[parent + "/frames.jsonl"].splitlines()]
        assert len(events) == len(requests)
        for index, (request, response, event) in enumerate(zip(requests, responses, events)):
            body, answer = request[16:], response[16:]
            assert len(body) >= 32 and len(answer) >= 32
            count = struct.unpack_from("<Q", body, 8)[0]
            assert 32 + count * 64 <= len(body)
            magic, version, rows, status = struct.unpack_from("<8s3Q", answer)
            assert magic == b"HTORSP03" and version == 3
            assert event["frame"] == index + 1
            assert event["request"] == digest(request) and event["response"] == digest(response)
            assert event["status"] == status
            if status:
                assert rows == 0 and len(answer) == 32
                refusals += 1
            else:
                assert rows == count
                at = 32
                for row_index in range(rows):
                    assert at + 32 <= len(answer)
                    opcode, error, value, size = struct.unpack_from("<4Q", answer, at)
                    assert error == 0
                    assert opcode == struct.unpack_from("<Q", body, 32 + row_index * 64)[0]
                    at += 32 + size
                    assert at <= len(answer)
                assert at == len(answer)
            frames += 1
        sessions += 1
    return {"sessions": sessions, "complete_frame_pairs": frames, "atomic_refusals": refusals}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    here = Path(__file__).resolve().parent
    p.add_argument("--archive", type=Path, default=here / "evidence.tar.xz")
    p.add_argument("--index", type=Path, default=here / "evidence-index.json")
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    assert not args.output.exists(), "preserve prior verification"
    index = json.loads(args.index.read_bytes())
    assert digest(args.archive.read_bytes()) == index["archive"]
    expected = {r["path"]: {k: r[k] for k in ("bytes", "sha256")} for r in index["files"]}
    assert len(expected) == len(index["files"])
    files = {}
    with tarfile.open(args.archive, "r|xz") as archive:
        for member in archive:
            assert member.isfile() and not member.name.startswith("/")
            assert ".." not in Path(member.name).parts
            assert member.name in expected and member.name not in files
            assert member.size == expected[member.name]["bytes"]
            raw = archive.extractfile(member).read()
            assert digest(raw) == expected[member.name], member.name
            files[member.name] = raw
    assert set(files) == set(expected)
    wire = verify_wire(files)
    def read(path):
        return json.loads(files[path])
    outcomes = []
    reference_map = {
        "buffer": ("buffer88", 88),
        "ownership": ("ownership12", 12),
        "view": ("view10", 10),
    }
    for root in index["qualified_variants"]:
        q = read(root + "/original110/report.json")
        assert q["qualification_status"] == "PASS"
        for label, (reference, count) in reference_map.items():
            a = read(root + "/original110/" + label + "-native/results.json")
            r = read("references/" + reference + "/results.json")
            assert a["results"] == r["results"] and len(a["results"]) == count
            assert a["cleanup_errors"] == []
            for key in ("observer", "source", "matrix", "matrix_sha256"):
                if key in r:
                    assert a[key] == r[key], (root, label, key)
        assert len(q["lifetime_outcomes"]) == 10
        for life in q["lifetime_outcomes"]:
            assert life["same_observation_as_ordinary"] and not life["cleanup_errors"]
            assert life["object_kinds_return_to_initialized_quiescent"]
            assert life["final_counts"] == [0, 1, 0, 0, 0, 1]
        new = read(root + "/grad12-native/results.json")
        ref = read("references/grad12/results.json")
        assert new["results"] == ref["results"] and len(new["results"]) == 12
        assert new["source"] == ref["source"] and new["matrix_sha256"] == ref["matrix_sha256"]
        assert new["cleanup_errors"] == [] and len(new["lifetimes"]) == 12
        for life in new["lifetimes"]:
            assert life["snapshots"][-1]["words"][5:11] == [0, 1, 0, 0, 0, 1]
        atomic = read(root + "/atomic8/report.json")
        assert atomic["status"] == "PASS" and atomic["cases"] == atomic["passed"] == 8
        for row in atomic["rows"]:
            assert row["passed"] and row["final_counts"] == [0, 1, 0, 0, 0, 1]
        outcomes.append({"variant": root, "real_oracle_cases": 122,
                         "atomic_wire_cases": 8, "lifetime_checks": 22})
    upstream = read("qualification/isolated12/upstream31/report.json")
    assert upstream["status"] == "PASS" and upstream["total_native_sessions"] == 31
    for actual_name, ref_name in (("native-only13", "native13"), ("owned13", "owned13"), ("owned5", "owned5")):
        actual = read("qualification/isolated12/upstream31/" + actual_name + "/report.json")
        ref = read("references/upstream31/" + ref_name + ".json")
        assert len(actual["cases"]) == len(ref["cases"])
        for a, r in zip(actual["cases"], ref["cases"]):
            assert {k: v for k, v in a.items() if k != "transport"} == {k: v for k, v in r.items() if k != "transport"}
            for key in ("frames", "commands", "requests", "responses"):
                assert a["transport"][key] == r["transport"][key]
    report = {"schema": "heptatorch.buffer-view-owned.offline-verification.v2",
              "status": "PASS", "files": len(files), "bytes": sum(map(len, files.values())),
              "archive": index["archive"], "wire": wire, "qualified_variants": outcomes,
              "upstream_wire_sessions": 31, "unique_real_oracle_cases": 122,
              "native_executed": False, "torch_executed": False}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
