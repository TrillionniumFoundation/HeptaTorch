#!/usr/bin/env python3
"""Keep the original gate CLI while binding the complete new exact2504 reader."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SOURCE = "f552260a09c83d650f238cba820913db1219b0fab50f2fb6c847922e9e1d370b"
NATIVE = "f89333f1401a157f4fba33255eae9202096dcddce50376d26705be0f108ec386"
SOURCE_PACKAGE = Path("/data/heptatorch-26f138-f64-autograd-retained2504-candidate01/source/tools/current_runtime/f64_autograd_retained_v1")
PAIRED = Path("/data/heptatorch-26f138-f64-autograd-retained2504-candidate01/paired-v1/report.json")
READER_FILES = {
    "recheck.py": "997761e6a0c76ddddadb1db96c7132ea1a1b8c2454ece0689f9706eb1792aacf",
    "basis-build-reader.py": "58970eb3579627f593f50917a94b549f597843b4b3354b4913347e4e393ccb4c",
    "build-reader-edits.json": "ad68bdf470e54df0cf381dc014c7e46efcdec8c93e10a98b194da82b17927e11",
}


def identity(path):
    before = path.lstat()
    if not path.is_file() or path.is_symlink():
        raise ValueError("whole ordinary reader input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
    if any(getattr(before, k) != getattr(after, k) for k in fields):
        raise ValueError("whole reader input changed")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--source-sha256", required=True)
    parser.add_argument("--native-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise ValueError("complete isolated original gate admission")
    if (args.source_sha256, args.native_sha256) != (SOURCE, NATIVE) or args.build_report.resolve(strict=True) != PAIRED:
        raise ValueError("only the complete fixed exact2504 image")
    pins = {str((HERE / name).resolve(strict=True)): identity(HERE / name) for name in READER_FILES}
    if any(pins[str((HERE / name).resolve())]["sha256"] != sha for name, sha in READER_FILES.items()):
        raise ValueError("all complete frozen independent reader sources")
    spec = importlib.util.spec_from_file_location("original4984_exact2504_complete_reader", HERE / "recheck.py")
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    proof = reader.recheck(args.build_report, SOURCE_PACKAGE)
    self_path = Path(__file__).resolve(strict=True)
    pins[str(self_path)] = identity(self_path)
    for path, pin in pins.items():
        if identity(Path(path)) != pin or proof["inputs"].get(path, pin) != pin:
            raise ValueError("complete reader source and CLI bridge unchanged")
        proof["inputs"][path] = pin
    proof["complete_files_rechecked"] = len(proof["inputs"])
    proof["original_gate_cli_preserved"] = True
    with args.output.open("x") as stream:
        stream.write(json.dumps(proof, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: proof[k] for k in ("status", "source_sha256", "native_sha256", "counts")}), flush=True)


if __name__ == "__main__":
    main()
