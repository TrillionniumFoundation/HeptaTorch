#!/usr/bin/env python3
"""Reject a changed public-return claim after replaying the complete original frames."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def identity(path):
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def inventory(root):
    result = {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError("complete original ordinary evidence required")
        if path.is_file():
            result[path.relative_to(root).as_posix()] = identity(path)
    return result


def need(value, message):
    if not value:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("native", "runtime", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated pure integrity controller")
    root = args.native.resolve(strict=True)
    originals = inventory(root)
    original_public = json.loads((root / "public-entry-report.json").read_text())
    need(original_public["status"] == "PASS_NATIVE_PUBLIC_F32_OWNED_STEP48"
         and original_public["public_none_results"] == 432
         and original_public["public_events"] == originals["public-events.jsonl"],
         "complete original successful public gate and every original event")
    args.output.mkdir(parents=True, exist_ok=False)
    copied = args.output / "changed-native"
    shutil.copytree(root, copied, copy_function=shutil.copy2)
    need(inventory(copied) == originals, "complete private copy of every original byte")
    events_path = copied / "public-events.jsonl"
    events = [json.loads(line) for line in events_path.read_text().splitlines()]
    need(len(events) == 480 and events[0]["returned_none"] is True, "original first successful None return")
    events[0]["returned_none"] = False
    events_path.write_text("".join(json.dumps(event, sort_keys=True, separators=(",", ":")) + "\n"
                                   for event in events))
    report_path = copied / "public-entry-report.json"
    changed_public = json.loads(report_path.read_text())
    changed_public["public_events"] = identity(events_path)
    report_path.write_text(json.dumps(changed_public, sort_keys=True, indent=2) + "\n")
    changed = inventory(copied)
    need(set(changed) == set(originals)
         and {name for name in originals if changed[name] != originals[name]}
             == {"public-events.jsonl", "public-entry-report.json"},
         "only one return claim and its explicitly rebound event-file identity changed")
    reader = HERE / "run.py"
    reader_before = identity(reader)
    command = [sys.executable, "-I", "-S", "-B", str(reader), "--mode", "replay",
        "--native", str(copied), "--runtime", str(args.runtime.resolve(strict=True)),
        "--build-report", str(args.build_report.resolve(strict=True)),
        "--reference", str(args.reference.resolve(strict=True)), "--output", str(args.output / "reader")]
    process = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, timeout=300, check=False)
    (args.output / "stdout.bin").write_bytes(process.stdout)
    (args.output / "stderr.bin").write_bytes(process.stderr)
    fragment = b"all actual public calls replay from complete original response bytes"
    need(process.returncode != 0 and fragment in process.stderr,
         "full pure public reader rejects the changed return claim after reading original native responses")
    primary = json.loads((args.output / "reader/report.json").read_text())
    rejected = json.loads((args.output / "reader/public-entry-report.json").read_text())
    need(primary["status"] == "PASS_COMPLETE_TRIANGLE_OWNED_TRAINING_ACTUAL_DIFFERENTIAL_READBACK"
         and primary["cases"] == 48 and primary["counts"]["optimizer_calls"] == 432
         and primary["complete_original_files"] == len(originals)
         and rejected["status"] == "FAIL_PUBLIC_F32_OWNED_STEP48"
         and rejected["message"] == fragment.decode(),
         "all original Tensor/optimizer/Owner predicates passed before the public claim was rejected")
    need(inventory(root) == originals and inventory(copied) == changed
         and identity(reader) == reader_before, "complete originals, changed copy and reader unchanged by the control")
    result = dict(schema="heptatorch.triangle-owned-training.public-return-integrity.v1",
        status="PASS_CHANGED_PUBLIC_RETURN_CLAIM_REJECTED", reader_exit_code=process.returncode,
        changed_event_index=0, changed_field="returned_none", original_value=True, changed_value=False,
        changed_event_file_identity_explicitly_rebound=True, expected_stderr_fragment=fragment.decode(),
        complete_original_files=len(originals), unchanged_private_files=len(originals) - 2,
        complete_original_bytes=sum(item["bytes"] for item in originals.values()),
        complete_owner_bytes_replayed=primary["complete_owner_bytes_read"],
        original_evidence_unchanged=True, all_other_private_files_unchanged=True,
        native_executed=False, torch_executed=False, full_pytorch_rewrite_complete=False,
        command=command, reader=reader_before, controller=identity(Path(__file__).resolve()),
        stdout=identity(args.output / "stdout.bin"), stderr=identity(args.output / "stderr.bin"),
        original_public_report=originals["public-entry-report.json"],
        changed_public_report=changed["public-entry-report.json"],
        primary_raw_replay=identity(args.output / "reader/report.json"),
        refused_public_report=identity(args.output / "reader/public-entry-report.json"),
        original_inventory=originals, changed_inventory=changed)
    (args.output / "report.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in
        ("status", "reader_exit_code", "complete_original_files", "complete_owner_bytes_replayed")}))


if __name__ == "__main__":
    main()
