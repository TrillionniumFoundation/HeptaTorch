#!/usr/bin/env python3
"""Prove the pure reader rejects a changed saved gradient without touching originals."""
import argparse
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("triangle_ad_negative_replay", HERE / "replay.py")
replay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(replay)
need = replay.s.need


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("native", "runtime", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--reference", type=Path)
    mode.add_argument("--capture-only", action="store_true")
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    original = args.native.resolve(strict=True)
    before = replay.inventory(original)
    args.output.mkdir(parents=True, exist_ok=False)
    private = args.output / "changed-evidence"
    shutil.copytree(original, private, symlinks=False)
    need(replay.inventory(private) == before, "whole private copy starts with every original byte")
    target = private / "cases.jsonl"
    lines = target.read_bytes().splitlines()
    first = json.loads(lines[0])
    gradient = first["backward"][0]["gradients"]["root"]
    need(gradient is not None and gradient["numel"] > 0, "fixed first actual gradient has bytes")
    raw = bytearray.fromhex(gradient["logical_hex"])
    raw[0] ^= 1
    gradient["logical_hex"] = raw.hex()
    # The immutable raw response and entire Owner remain unchanged. Only the
    # serialized claim is changed, which the pure reader must reconstruct.
    lines[0] = replay.native.reader.canonical(first).encode()
    target.write_bytes(b"\n".join(lines) + b"\n")
    changed = replay.inventory(private)
    need(set(changed) == set(before) and
         {name for name in before if before[name] != changed[name]} == {"cases.jsonl"},
         "exactly one private file changed; no transport, Owner, build or producer modification")
    argv = [sys.executable, "-I", "-S", "-B", str(HERE / "replay.py"),
            "--native", str(private), "--runtime", str(args.runtime.resolve(strict=True)),
            "--build-report", str(args.build_report.resolve(strict=True)),
            "--output", str(args.output / "refused-reader-output")]
    if args.capture_only:
        argv.append("--capture-only")
    else:
        argv.extend(("--reference", str(args.reference.resolve(strict=True))))
    result = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, timeout=1800, check=False)
    (args.output / "reader.stdout.bin").write_bytes(result.stdout)
    (args.output / "reader.stderr.bin").write_bytes(result.stderr)
    reason = b"all raw-owner, graph, gradient and numerical observations replay exactly"
    need(result.returncode == 1 and reason in result.stderr,
         "actual unchanged reader rejects the altered gradient for the intended comparison")
    need(replay.inventory(private) == changed, "reader left the private evidence unchanged")
    need(replay.inventory(original) == before, "every complete original file remains byte-identical")
    report = dict(schema="heptatorch.triangle-autograd.integrity-control.v1",
        status="PASS_CHANGED_GRADIENT_REJECTED", changed_file="cases.jsonl",
        complete_original_files=len(before), unchanged_private_files=len(before) - 1,
        original_inventory=before, changed_file_before=before["cases.jsonl"],
        changed_file_after=changed["cases.jsonl"], reader_argv=argv,
        reader_exit_code=result.returncode, expected_stderr_fragment=reason.decode(),
        stdout=replay.native.reader.identity(args.output / "reader.stdout.bin"),
        stderr=replay.native.reader.identity(args.output / "reader.stderr.bin"),
        original_evidence_unchanged=True, other_private_files_unchanged=True,
        native_executed=False, torch_executed=False, full_pytorch_rewrite_complete=False)
    (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(replay.native.reader.canonical({k: v for k, v in report.items() if k != "original_inventory"}))


if __name__ == "__main__":
    main()
