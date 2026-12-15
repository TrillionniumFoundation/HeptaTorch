#!/usr/bin/env python3
"""Require the pure reader to reject a changed summary count over unchanged raw evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys


def identity(path):
    raw = Path(path).read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("native", "runtime", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    source = args.native.resolve(strict=True)
    original = source / "report.json"
    before = identity(original)
    report = json.loads(original.read_text())
    assert report["status"] == "PASS_NATIVE_TRIANGLE_INDICES_ALLOCATION_RECOVERY"
    assert report["counts"]["actual_allocation_failures"] == 6
    args.output.mkdir(parents=True, exist_ok=False)
    copied = args.output / "mutated-copy"
    shutil.copytree(source, copied)
    report["counts"]["actual_allocation_failures"] = 5
    (copied / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    checked = 0
    for path in sorted(source.rglob("*")):
        assert not path.is_symlink()
        if path.is_file() and path != original:
            assert identity(path) == identity(copied / path.relative_to(source))
            checked += 1
    verifier = Path(__file__).resolve().with_name("resources.py")
    command = [sys.executable, "-I", "-S", "-B", str(verifier), "--mode", "replay",
               "--native", str(copied), "--runtime", str(args.runtime.resolve(strict=True)),
               "--build-report", str(args.build_report.resolve(strict=True)),
               "--output", str(args.output / "reader-output")]
    process = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True, timeout=120)
    (args.output / "stdout.bin").write_bytes(process.stdout)
    (args.output / "stderr.bin").write_bytes(process.stderr)
    assert process.returncode != 0 and not process.stdout
    assert b"every reported resource count equals complete replayed outcomes and frozen totals" in process.stderr
    assert identity(original) == before
    result = dict(schema="heptatorch.triangle-indices.resources.summary-count-control.v1",
        status="PASS_CHANGED_COUNT_REJECTED", mutated_field="counts.actual_allocation_failures",
        original_value=6, changed_value=5, original_report=before,
        mutated_report=identity(copied / "report.json"),
        unchanged_other_files=checked, original_evidence_unchanged=True,
        argv=command, exit_code=process.returncode,
        stdout=identity(args.output / "stdout.bin"), stderr=identity(args.output / "stderr.bin"),
        verifier=identity(verifier), controller=identity(Path(__file__).resolve()),
        native_executed=False, torch_executed=False)
    (args.output / "report.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
