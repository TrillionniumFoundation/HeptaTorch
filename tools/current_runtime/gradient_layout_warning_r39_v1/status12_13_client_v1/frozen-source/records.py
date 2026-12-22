#!/usr/bin/env python3
"""Pack and independently verify fixed observations and complete native frames."""
import argparse
from collections import Counter
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import struct
import tarfile

PHYSICAL = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid", "st_size", "st_mtime_ns", "st_ctime_ns")


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "short write")
        stream.flush()
        os.fsync(stream.fileno())


def physical(path):
    row = path.lstat()
    need(stat.S_ISREG(row.st_mode) and row.st_nlink == 1, "expected an ordinary file")
    return [str(getattr(row, key)) for key in PHYSICAL]


def frames(raw, marker):
    offset = 0
    while offset < len(raw):
        need(offset + 16 <= len(raw), "truncated frame header")
        magic, size = struct.unpack_from("<8sQ", raw, offset)
        end = offset + 16 + size
        need(magic == marker and 32 <= size <= 1 << 20 and end <= len(raw), "invalid frame extent")
        yield raw[offset:end]
        offset = end


def verify_trace(files, native):
    need(set(files) == {"requests.frames.bin", "responses.frames.bin", "frames.jsonl",
                        "stderr.bin", "stdout-after-responses.bin", "transport.json"}, "trace inventory changed")
    record = json.loads(files["transport.json"])
    need(record["process_stopped"] and record["clean_eof"] and record["exit_code"] == 0
         and record["error"] is None and not record["cleanup_errors"] and not record["automatic_request_retry"],
         "unclean or repeated native session")
    need(record["binary_before"] == record["binary_after"] == native, "native image changed")
    for name, key in (("requests.frames.bin", "requests.frames.bin"),
                      ("responses.frames.bin", "responses.frames.bin"), ("frames.jsonl", "frames.jsonl"),
                      ("stderr.bin", "stderr"), ("stdout-after-responses.bin", "stdout_after_responses")):
        need(pin(files[name]) == record[key], "trace stream identity changed")
    need(not files["stderr.bin"] and not files["stdout-after-responses.bin"], "unexpected native output")
    requests = list(frames(files["requests.frames.bin"], b"HTOWNR01"))
    responses = list(frames(files["responses.frames.bin"], b"HTOWNS01"))
    events = [json.loads(line) for line in files["frames.jsonl"].splitlines()]
    need(len(requests) == len(responses) == len(events) == record["attempted_frames"]
         == record["completed_frames"], "incomplete native traffic")
    counts, commands = Counter(), 0
    for index, (request, response, event) in enumerate(zip(requests, responses, events, strict=True), 1):
        need(event["frame"] == index and "transport_error" not in event, "frame sequence changed")
        need(pin(request) == event["request"] and pin(response) == event["response"], "frame identity changed")
        body, result = request[16:], response[16:]
        magic, count, size, versioned = struct.unpack_from("<8s3Q", body)
        profiles = {b"HTORCH03": 0, b"HTOPT066": 1, b"HTINSP01": 1, b"HTSTOR01": 1}
        need(magic in profiles and versioned == profiles[magic] and size == len(body)
             and 32 + 64 * count <= size, "invalid request extent")
        commands += count
        magic, version, completed, status = struct.unpack_from("<8s3Q", result)
        need(magic == b"HTORSP03" and version == 3 and status == event["status"], "response header changed")
        counts[str(status)] += 1
        if status:
            need(completed == 0 and len(result) == 32, "atomic refusal contains rows")
            continue
        need(completed == count, "result count changed")
        offset = 32
        for position in range(completed):
            need(offset + 32 <= len(result), "truncated result row")
            opcode, error, value, size = struct.unpack_from("<4Q", result, offset)
            expected = struct.unpack_from("<Q", body, 32 + 64 * position)[0]
            need(opcode == expected and error == 0, "result order or error changed")
            offset += 32 + size
            need(offset <= len(result), "truncated result payload")
        need(offset == len(result), "unconsumed native response")
    return {"sessions": 1, "frames": len(events), "commands": commands, "status_counts": dict(counts)}


def population(files, label):
    prefix = label + "/"
    get = lambda name: json.loads(files[prefix + name])
    report, comparison = get("report.json"), get("comparison/report.json")
    reference, candidate = get("reference/results.json"), get("candidate/results.json")
    need(reference["backend"] == "torch" and candidate["backend"] == "native", "backends changed")
    need(reference["torch_version"] == "2.15.0+cpu"
         and reference["torch_commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e", "reference version changed")
    observer = "observe_controls.py" if report.get("suite") == "controls24" else "observe.py"
    need(reference["source"] == candidate["source"] == pin(files[prefix + "source/" + observer]), "observer changed")
    need(reference["matrix"] == candidate["matrix"] == comparison["matrix"], "case matrix changed")
    ids = [case["id"] for case in reference["matrix"]]
    count = 24 if observer == "observe_controls.py" else 32
    need(len(ids) == len(set(ids)) == count and ids == [row["id"] for row in reference["results"]]
         == [row["id"] for row in candidate["results"]], "case inventory changed")
    differences = []
    for index, (expected, actual) in enumerate(zip(reference["results"], candidate["results"], strict=True)):
        if expected["observation"] != actual["observation"]:
            differences.append({"id": expected["id"], "reference": expected["observation"], "candidate": actual["observation"]})
        need(get(f"candidate/cases/{index:03d}.json") == actual, "native case record changed")
        name = prefix + f"reference/cases/{index:03d}.json"
        if name in files:
            need(json.loads(files[name]) == expected, "reference case record changed")
    leaks = [row["id"] for row in candidate["results"]
             if not row["lifecycle"].get("all_released_to_initialized_baseline", False)]
    matches = count - len(differences)
    status = "FAIL" if differences or leaks else "PASS"
    need(comparison["cases"] == report["cases"] == count and comparison["matching_observations"]
         == report["exact_matching_observations"] == matches, "qualification count changed")
    need(comparison["status"] == report["status"] == status
         and comparison["differences"] == differences and comparison["lifecycle_failures"]
         == report["lifecycle_failures"] == leaks, "saved semantic failures changed")
    need(comparison["reference"] == pin(files[prefix + "reference/results.json"])
         and comparison["candidate"] == pin(files[prefix + "candidate/results.json"])
         and report["comparison"] == pin(files[prefix + "comparison/report.json"]), "comparison inputs changed")
    need(get("inputs-before.json") == get("inputs-after.json") and report["all_input_identities_unchanged"], "inputs changed")
    need(not report["full_pytorch_rewrite_complete"] and not comparison["full_pytorch_rewrite_complete"], "unsupported global claim")
    modules = {PurePosixPath(name).name: pin(raw) for name, raw in files.items()
               if name.startswith(prefix + "client/heptatorch/") and name.endswith(".py")}
    need(len(modules) == 13 and modules == report["modules"] == candidate["modules"], "client inventory changed")
    native = report["native"]
    need(candidate["native"] == native, "capture image changed")
    for step in report["steps"]:
        name = step["name"]
        need(step == get("steps/" + name + "/terminal.json"), "process terminal changed")
        need(step["stdout_EOF"] and step["stderr_EOF"] and not step["timed_out"], "incomplete process")
        need(step["exit_code"] == (int(status == "FAIL") if name == "comparison" else 0), "unexpected process exit")
        for stream in ("stdout", "stderr"):
            need(step[stream] == pin(files[prefix + "steps/" + name + "/" + stream + ".bin"]), "process stream changed")
        need(step["stderr"]["bytes"] == 0, "unexpected capture stderr")
    sessions = sorted({name.rsplit("/", 1)[0] for name in files if name.startswith(prefix + "candidate/wire/")})
    need(sessions == [prefix + f"candidate/wire/{i:03d}" for i in range(count)], "wire session inventory changed")
    wire = {"sessions": 0, "frames": 0, "commands": 0, "status_counts": {}}
    for session in sessions:
        records = {name[len(session) + 1:]: raw for name, raw in files.items() if name.startswith(session + "/")}
        summary = verify_trace(records, native)
        for key in ("sessions", "frames", "commands"):
            wire[key] += summary[key]
        for key, value in summary["status_counts"].items():
            wire["status_counts"][key] = wire["status_counts"].get(key, 0) + value
    return {"compatibility_status": status, "cases": count, "matching_observations": matches,
            "lifecycle_failures": leaks, "native": native, "wire": wire,
            "report": pin(files[prefix + "report.json"])}


def pack(plan_path, output):
    plan = json.loads(plan_path.read_bytes())
    need(not output.exists(), "output already exists")
    files, identities = {}, {}
    for label, entry in plan["groups"].items():
        need(label and PurePosixPath(label).name == label and label != "INDEX.json", "unsafe group label")
        root = Path(entry["path"]).resolve(strict=True)
        need(pin((root / "report.json").read_bytes()) == entry["report"], "capture report pin changed")
        for path in sorted(root.rglob("*")):
            need(not path.is_symlink(), "capture contains a symlink")
            if path.is_dir():
                continue
            before = physical(path)
            raw = path.read_bytes()
            need(physical(path) == before, "capture changed while reading")
            name = label + "/" + path.relative_to(root).as_posix()
            need(name not in files, "duplicate input")
            files[name] = raw
            identities[str(path)] = {"physical": before, **pin(raw)}
    groups = {label: population(files, label) for label in plan["groups"]}
    files["INDEX.json"] = encode({"schema": "heptatorch.no-grad-view.member-index.v1",
                                   "files": {name: pin(raw) for name, raw in files.items()}})
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:xz", preset=6) as archive:
        for name, raw in files.items():
            member = tarfile.TarInfo(name)
            member.size, member.mode, member.mtime = len(raw), 0o644, 0
            archive.addfile(member, io.BytesIO(raw))
    for name, expected in identities.items():
        path = Path(name)
        need(physical(path) == expected["physical"] and pin(path.read_bytes())
             == {key: expected[key] for key in ("bytes", "sha256")}, "capture changed during publication")
    raw = buffer.getvalue()
    receipt = {"schema": "heptatorch.no-grad-view.records.v1", "archive": {"file": "records.tar.xz", **pin(raw),
               "files": len(files), "content_bytes": sum(len(value) for value in files.values())},
               "groups": groups, "all_capture_inputs_unchanged": True,
               "source": pin(Path(__file__).read_bytes()), "full_pytorch_rewrite_complete": False}
    output.mkdir(parents=True, exist_ok=False)
    save(output / "records.tar.xz", raw)
    save(output / "receipt.json", encode(receipt))
    save(output / "pack-plan.json", plan_path.read_bytes())
    save(output / "capture-identities.json", encode(identities))
    return receipt


def verify(archive_path, receipt_path):
    receipt = json.loads(receipt_path.read_bytes())
    need(receipt["schema"] == "heptatorch.no-grad-view.records.v1", "receipt schema changed")
    need(pin(archive_path.read_bytes()) == {key: receipt["archive"][key] for key in ("bytes", "sha256")}, "archive changed")
    files, total = {}, 0
    with tarfile.open(archive_path, "r:xz") as archive:
        for member in archive:
            name = PurePosixPath(member.name)
            need(member.isfile() and not name.is_absolute() and ".." not in name.parts and "\\" not in member.name
                 and str(name) == member.name and member.name not in files, "unsafe or duplicate archive member")
            total += member.size
            need(0 <= member.size <= 32 << 20 and total <= 256 << 20, "oversized archive")
            raw = archive.extractfile(member).read()
            need(len(raw) == member.size, "truncated archive member")
            files[member.name] = raw
    need(json.loads(files["INDEX.json"])["files"] == {name: pin(raw) for name, raw in files.items()
                                                     if name != "INDEX.json"}, "archive inventory changed")
    need(len(files) == receipt["archive"]["files"] and total == receipt["archive"]["content_bytes"], "archive totals changed")
    groups = {label: population(files, label) for label in receipt["groups"]}
    need(groups == receipt["groups"], "qualification populations changed")
    return {"schema": "heptatorch.no-grad-view.records-verification.v1", "status": "PASS_RECORD_INTEGRITY",
            "archive": receipt["archive"], "groups": groups, "new_native_execution": False,
            "new_torch_execution": False, "full_pytorch_rewrite_complete": False}


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--pack-plan", type=Path)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--receipt", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "assertions must be enabled")
    if args.pack_plan:
        result = pack(args.pack_plan, args.output)
    else:
        need(args.archive and args.receipt, "archive and receipt required")
        result = verify(args.archive, args.receipt)
        save(args.output, encode(result))
    print(json.dumps(result, sort_keys=True), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
