#!/usr/bin/env python3
"""Verify all optimizer integration files, source bindings and native frames."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import tarfile


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--evidence", type=Path, default=Path(__file__).resolve().parent / "evidence")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    helper = Path(__file__).resolve().parents[1] / "python_adam_gradient_lifecycle_r53_v1/readback.py"
    spec = importlib.util.spec_from_file_location("adam_wire", helper)
    wire = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(wire)
    manifest = json.loads((args.evidence / "MANIFEST.json").read_text())
    archive = args.evidence / "COMPLETE_RECORDS.tar.xz"
    need(pin(archive.read_bytes()) == manifest["archive"], "archive identity")
    files = {}
    with tarfile.open(archive, "r:xz") as reader:
        for member in reader:
            name = PurePosixPath(member.name)
            need(member.isfile() and not member.sparse and not name.is_absolute()
                 and ".." not in name.parts and str(name) == member.name
                 and member.name not in files, "ordinary unique archive member")
            raw = reader.extractfile(member).read()
            need(pin(raw) == manifest["files"].get(member.name), "complete member identity")
            files[member.name] = raw
    need(set(files) == set(manifest["files"]), "complete archive population")
    runs, total_frames = [], 0
    for path in sorted(n for n in files if n.startswith("runs/") and n.endswith("/report.json")):
        prefix = path[:-len("/report.json")]
        report = json.loads(files[path])
        version = "final" if path.startswith("runs/final/") else "intermediate"
        label = prefix.split("/")[-1]
        role, suite = label.rsplit("-", 1)
        need(report["status"] == "PASS" and report["all_inputs_unchanged"]
             and report["passed"] == report["total"] == len(report["cases"]), "complete passing run")
        need(len(report["sources"]) == 14, "complete client source population")
        for name, digest in report["sources"].items():
            need(digest == pin(files[f"clients/{version}/{role}/heptatorch/{name}"]), "exact executed client")
        need(report["runner"] == pin(files["runners/" + suite + ".py"]), "exact executed runner")
        count = 0
        for case in report["cases"]:
            directory = prefix + "/" + case["case"]["name"]
            terminal = json.loads(files[directory + "/transport.json"])
            need(terminal["clean_eof"] and terminal["process_stopped"]
                 and terminal["exit_code"] == 0 and not terminal["cleanup_errors"], "clean native EOF")
            need(terminal["binary_before"] == terminal["binary_after"] == report["native"], "exact HIA image")
            requests = wire.frames(files[directory + "/requests.frames.bin"], b"HTOWNR01")
            replies = wire.frames(files[directory + "/responses.frames.bin"], b"HTOWNS01")
            events = [json.loads(s) for s in files[directory + "/frames.jsonl"].splitlines()]
            need(len(requests) == len(replies) == len(events) == terminal["completed_frames"], "complete frame census")
            for i, (request, reply, event) in enumerate(zip(requests, replies, events), 1):
                need(event["frame"] == i and event["request"] == pin(request)
                     and event["response"] == pin(reply), "complete indexed frame")
                status, _ = wire.responses(reply)
                need(status == event["status"], "actual native status")
            if suite in ("adam40", "truth26"):
                need(wire.inspect_session(files, directory, case, report["native"]) == len(events),
                     "independent Adam Storage and value binding")
            count += len(events)
        need(count == report["frames"], "complete run frame count")
        total_frames += count
        runs.append({"name": version + "/" + label, "passed": report["passed"],
                     "total": report["total"], "frame_pairs": count})
    need(len(runs) == 10, "six final and four intermediate executions")
    result = {"status": "PASS_COMPLETE_ARCHIVE_READBACK", "files": len(files),
              "runs": runs, "native_processes": sum(r["total"] for r in runs),
              "frame_pairs": total_frames, "archive": manifest["archive"]}
    if args.output:
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
