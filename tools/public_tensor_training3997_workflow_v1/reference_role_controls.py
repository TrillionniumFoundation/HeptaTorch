"""Finite real file-I/O controls for the new reference-role copy helper.

These controls use synthetic files only. They do not run Torch, a compiler,
an image, or any numerical/native qualification.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import sys
import traceback
import types

HELPER_SHA256 = "890e18940e528a01aa7504b406963373d99a9d4009faecd967535f2cb872f0d9"
HELPER_BYTES = 11640


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    if output.exists() or output.is_symlink():
        raise ValueError("fresh complete controls output")
    output.mkdir(parents=True)
    report = {"schema": "heptatorch.training3997.reference-role-file-controls.v1",
              "classification": "NON_NATIVE_REAL_FILE_IO",
              "status": "ENTERED_ONCE", "cases": [],
              "Torch_executed": False, "native_executed": False}
    try:
        path = Path(__file__).resolve().with_name("prepare_reference_roots.py")
        raw = path.read_bytes()
        assert len(raw) == HELPER_BYTES and hashlib.sha256(raw).hexdigest() == HELPER_SHA256
        module = types.ModuleType("training3997_reference_role_controls")
        module.__file__ = str(path)
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
        assert module.STABLE == ("st_dev", "st_ino", "st_mode", "st_size",
                                 "st_mtime_ns", "st_ctime_ns", "st_nlink")
        assert "torch" not in sys.modules

        def case(name, function, refused=False):
            directory = output / name
            directory.mkdir()
            item = {"name": name, "expected_refusal": refused}
            try:
                item["complete_return"] = function(directory)
                assert not refused, "required refusal did not occur"
                item["status"] = "PASS"
            except ValueError as error:
                item["complete_expected_exception"] = {
                    "type": type(error).__name__, "message": str(error),
                    "traceback": traceback.format_exc()}
                if not refused:
                    raise
                item["status"] = "PASS_EXACT_VALUE_ERROR_REFUSAL"
            finally:
                report["cases"].append(item)

        def positive(directory, data):
            source, destination = directory / "source.bin", directory / "copy.bin"
            source.write_bytes(data)
            os.chmod(source, 0o640)
            before = module.regular(source)
            result = module.copy_role(source, destination, module.identity(data))
            assert source.read_bytes() == destination.read_bytes() == data
            assert module.regular(source) == before
            assert source.stat().st_nlink == destination.stat().st_nlink == 1
            assert source.stat().st_ino != destination.stat().st_ino
            assert (destination.stat().st_mode & 0o777) == 0o640
            assert module.complete_identity(destination) == module.identity(data)
            return result

        case("complete_binary_copy", lambda directory: positive(
            directory, bytes(range(256)) * 65 + b"\\0complete-EOF"))
        case("complete_empty_copy", lambda directory: positive(directory, b""))

        def existing(directory):
            source, destination = directory / "source.bin", directory / "copy.bin"
            source.write_bytes(b"original source")
            destination.write_bytes(b"preserve existing destination")
            try:
                return module.copy_role(source, destination)
            finally:
                assert destination.read_bytes() == b"preserve existing destination"
                assert source.read_bytes() == b"original source"
        case("existing_destination", existing, True)

        def wrong_identity(directory):
            source, destination = directory / "source.bin", directory / "copy.bin"
            source.write_bytes(b"complete source")
            try:
                return module.copy_role(source, destination,
                    {"bytes": 15, "sha256": "0" * 64})
            finally:
                assert source.read_bytes() == b"complete source"
                assert destination.read_bytes() == b"complete source"
        case("wrong_complete_identity_retains_copy", wrong_identity, True)

        def source_link(directory):
            target, source = directory / "target.bin", directory / "source.bin"
            target.write_bytes(b"original target")
            source.symlink_to(target)
            try:
                return module.copy_role(source, directory / "copy.bin")
            finally:
                assert not (directory / "copy.bin").exists()
                assert target.read_bytes() == b"original target"
        case("source_symlink", source_link, True)

        def destination_link(directory):
            source, target, destination = (directory / name for name in
                                           ("source.bin", "target.bin", "copy.bin"))
            source.write_bytes(b"source")
            target.write_bytes(b"preserve target")
            destination.symlink_to(target)
            try:
                return module.copy_role(source, destination)
            finally:
                assert target.read_bytes() == b"preserve target"
                assert source.read_bytes() == b"source"
        case("destination_symlink", destination_link, True)

        assert len(report["cases"]) == 6 and all(
            row["status"].startswith("PASS") for row in report["cases"])
        assert "torch" not in sys.modules
        report["status"] = "PASS_SIX_COMPLETE_NON_NATIVE_FILE_IO_CONTROLS"
    except BaseException:
        report["status"] = "FAIL"
        report["complete_failure"] = traceback.format_exc()
        raise
    finally:
        raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
        target = output / "report.json"
        with target.open("xb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        assert target.read_bytes() == raw
        print(json.dumps({"status": report["status"], "complete_report":
              {"path": str(target), "bytes": len(raw),
               "sha256": hashlib.sha256(raw).hexdigest()}},
              sort_keys=True, allow_nan=False), flush=True)


if __name__ == "__main__":
    main()
