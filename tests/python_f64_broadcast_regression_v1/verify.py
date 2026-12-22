#!/usr/bin/env python3
"""Restore and replay both recorded F64 regression populations without a tensor runtime."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import signal
import subprocess
import sys
import tarfile
import time

ARCHIVE = {"bytes": 1696768, "sha256": "b2f560b6d6a6fd4ab9b4b2fb37f58889ea00bf874c4b4a754fcada2e8673c298"}
VERIFIER = {"bytes": 4847, "sha256": "19ac9757300412bdfc8480c42d67288d7fe2dac3c7c7f9d0446cc101b7c527d6"}
EXPECTED_FILES = 4596
EXPECTED_BYTES = 114743799
IMAGES = {
    "baseline-current12-v1": "aba4bda8b84d2080da6bc8a5f1419660c4f073dab5da469b3eeafef16aea468f",
    "candidate-v6-current12-v1": "7a8ca50004adc92456114f9ad86c02588dab85afd1c818331166f35436bf156a",
}


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = value if isinstance(value, bytes) else (json.dumps(
        value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with path.open("xb") as stream:
        assert stream.write(raw) == len(raw)
        stream.flush()
        os.fsync(stream.fileno())


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--archive", type=Path, default=Path(__file__).resolve().parent / "evidence/regression-records.tar.xz")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    raw = args.archive.read_bytes()
    assert pin(raw) == ARCHIVE, "archive identity mismatch"
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    restored = output / "restored"
    names, restored_bytes = set(), 0
    with tarfile.open(args.archive, "r:xz") as archive:
        for member in archive:
            name = PurePosixPath(member.name)
            assert member.isfile() and str(name) == member.name and name.parts
            assert not name.is_absolute() and ".." not in name.parts and "\\" not in member.name
            assert member.name not in names
            names.add(member.name)
            content = archive.extractfile(member).read()
            assert len(content) == member.size
            save(restored / member.name, content)
            restored_bytes += len(content)
    assert len(names) == EXPECTED_FILES and restored_bytes == EXPECTED_BYTES
    script = restored / "source/verify-regressions-v1.py"
    assert pin(script.read_bytes()) == VERIFIER
    rows = []
    for label, expected_image in IMAGES.items():
        record = restored / label
        captured = json.loads((record / "report.json").read_bytes())
        assert captured["status"] == "PASS"
        assert captured["products"]["image"]["sha256"] == expected_image
        assert captured["current12_modules"]["nn.py"]["sha256"] == "1cb6afdfa5c7912569ec2b476e149471982f319f1af5485eecc4437ba2ab466f"
        assert captured["current12_modules"]["_functional.py"]["sha256"] == "3ff995eac382ebf3a624c680f3cc7aae91179ba5afec7f951df34e22dca3daa3"
        control = output / "controls" / label
        control.mkdir(parents=True)
        argv = [sys.executable, "-I", "-S", "-B", str(script),
                "--record", str(record), "--output", str(output / label)]
        save(control / "request.json", {"argv": argv, "cwd": str(output),
                                      "timeout_seconds": 180, "stdin_bytes": 0})
        start = time.monotonic()
        process = subprocess.Popen(argv, cwd=output, stdin=subprocess.DEVNULL,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   start_new_session=True)
        timed_out = False
        try:
            stdout, stderr = process.communicate(timeout=180)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(process.pid, signal.SIGKILL)
            stdout, stderr = process.communicate()
        save(control / "stdout.bin", stdout)
        save(control / "stderr.bin", stderr)
        terminal = {"exit_code": process.returncode, "timed_out": timed_out,
                    "stdout": pin(stdout), "stderr": pin(stderr),
                    "stdout_EOF": True, "stderr_EOF": True, "process_stopped": True,
                    "seconds": time.monotonic() - start}
        save(control / "terminal.json", terminal)
        assert process.returncode == 0 and not timed_out and not stderr, (label, terminal)
        result = json.loads((output / label / "report.json").read_bytes())
        assert result["status"] == "PASS" and result["sessions"] == 237 and result["frames"] == 31751
        assert result["weighted_cases"] == 173 and result["dag_cases"] == 64
        assert result["new_native_execution"] is False and result["new_torch_execution"] is False
        rows.append({"capture": label, "image_sha256": expected_image, "result": result})
    report = {"schema": "heptatorch.e822.public-f64-regression-replay.v1",
              "status": "PASS", "archive": ARCHIVE, "restored_files": len(names),
              "restored_bytes": restored_bytes, "captures": rows,
              "recorded_native_sessions": 474, "replayed_full_frames": 63502,
              "weighted_policy": "Unchanged exact finite/infinite words, signed zero, NaN class and exact semantic metadata.",
              "dag_policy": {"cases_per_capture": 64, "rtol": 1e-13, "atol": 1e-13, "client": "frozen11"},
              "new_native_execution": False, "new_torch_execution": False, "compiler_executed": False}
    save(output / "report.json", report)
    print(json.dumps({key: report[key] for key in
                      ("status", "restored_files", "recorded_native_sessions", "replayed_full_frames",
                       "new_native_execution", "new_torch_execution")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

