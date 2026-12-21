"""Exercise real temporary-file independence and failed-copy cleanup only."""
import argparse
import errno
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import sys
import tempfile
import traceback
import types

ROOT = Path(__file__).resolve().parents[2]
PREPARER = {"path": "tools/private_reference_single_link_v1/prepare.py", "blob_sha": "36fa1289367fbb9a709c498f34883678dfa0d9e8",
            "bytes": 13176, "sha256": "a745b82fbf4fae23689c160fbfe035b7f12c178932303fc9fcfb6961c4ae5599"}


def need(value, message):
    if not value:
        raise AssertionError(message)


def load_preparer():
    path = ROOT / PREPARER["path"]
    raw = path.read_bytes()
    need(path.is_file() and not path.is_symlink() and
         len(raw) == PREPARER["bytes"] and hashlib.sha256(raw).hexdigest() == PREPARER["sha256"] and
         hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
         == PREPARER["blob_sha"], "whole fixed preparation source")
    result = types.ModuleType("independent_private_wheel_source_controls")
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def run(args):
    report = {"schema": "heptatorch.private-reference.independent-wheel-source-controls.v1",
              "status": "ENTERED_ONCE", "complete_cases": [],
              "actual_temporary_filesystem_operations": True,
              "original_private_custody_or_Torch_executed": False,
              "actual_native": False, "qualification_granted": False}
    primary = None
    try:
        need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
             and sys.flags.isolated == 1 and sys.flags.no_site == 1 and
             sys.flags.dont_write_bytecode == 1, "isolated CPython3.12 SOURCE controls")
        P = load_preparer()
        report["preparer"] = PREPARER
        raw = bytes(range(256)) * 32 + b"\0independent-private-wheel\xff"
        expected = P.identity(raw)
        with tempfile.TemporaryDirectory(prefix="private-wheel-source-controls-") as temporary:
            root = Path(temporary).resolve(strict=True)
            source = root / "source.whl"
            source.write_bytes(raw)
            source.chmod(0o640)
            before = P.complete_fact(source)
            target = root / "copied.whl"
            retained = {}
            target_fact = P.copy_independent(source, target, expected, retained)
            need(target.read_bytes() == raw and P.complete_fact(source) == before,
                 "whole bytes and seven source physical fields remain identical")
            need(source.stat().st_nlink == target.stat().st_nlink == 1 and
                 (source.stat().st_dev, source.stat().st_ino) !=
                 (target.stat().st_dev, target.stat().st_ino),
                 "actual two distinct singly-linked file inodes")
            report["complete_cases"].append({"name": "independent-complete-copy",
                "status": "PASS", "copy": retained, "target": target_fact})

            marker = b"preexisting-destination-kept"
            occupied = root / "occupied.whl"
            occupied.write_bytes(marker)
            try:
                P.copy_independent(source, occupied, expected, {})
            except ValueError as error:
                need(str(error) == "fresh repository wheel", "exact preexisting refusal")
                need(occupied.read_bytes() == marker and P.complete_fact(source) == before,
                     "existing destination and source unchanged")
                report["complete_cases"].append({"name": "preexisting-destination-refused",
                    "status": "PASS", "complete_expected_failure": traceback.format_exc()})
            else:
                raise AssertionError("existing destination unexpectedly accepted")

            linked = root / "legacy-hardlink.whl"
            os.link(source, linked)
            need(source.stat().st_nlink == 2 and linked.stat().st_ino == source.stat().st_ino,
                 "actual legacy hardlink changes source nlink")
            try:
                P.copy_independent(source, root / "must-not-exist.whl", expected, {})
            except ValueError as error:
                need("ordinary singly-linked independent file:" in str(error)
                     and not (root / "must-not-exist.whl").exists(),
                     "linked private source refused before copy")
                report["complete_cases"].append({"name": "existing-private-hardlink-refused",
                    "status": "PASS", "source_nlink": source.stat().st_nlink,
                    "complete_expected_failure": traceback.format_exc()})
            else:
                raise AssertionError("hardlinked source unexpectedly accepted")
            linked.unlink()
            before_after_control = P.complete_fact(source)
            need(before_after_control["identity"] == before["identity"] and
                 source.stat().st_nlink == 1, "control-owned hardlink removed")

            outside = root / "symlink-target-kept.whl"
            outside.write_bytes(marker)
            link = root / "destination-symlink.whl"
            link.symlink_to(outside)
            try:
                P.copy_independent(source, link, expected, {})
            except ValueError as error:
                need(str(error) == "fresh repository wheel" and link.is_symlink()
                     and outside.read_bytes() == marker,
                     "existing symlink target never overwritten")
                report["complete_cases"].append({"name": "symlink-destination-refused",
                    "status": "PASS", "complete_expected_failure": traceback.format_exc()})
            else:
                raise AssertionError("symlink destination unexpectedly accepted")

            # A real kernel file-size limit creates an actual write/flush failure.
            # Restore both process settings before writing any SOURCE report.
            failing = root / "failed-owned-copy.whl"
            retained_failure = {}
            limits = resource.getrlimit(resource.RLIMIT_FSIZE)
            handler = signal.getsignal(signal.SIGXFSZ)
            need(limits[1] == resource.RLIM_INFINITY or limits[1] >= 128,
                 "existing hard file-size limit permits the bounded control")
            expected_error = None
            try:
                signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
                resource.setrlimit(resource.RLIMIT_FSIZE, (128, limits[1]))
                try:
                    P.copy_independent(source, failing, expected, retained_failure)
                except OSError as error:
                    expected_error = error
                    need(error.errno == errno.EFBIG, "original real file-size error retained")
                    failure_trace = traceback.format_exc()
            finally:
                resource.setrlimit(resource.RLIMIT_FSIZE, limits)
                signal.signal(signal.SIGXFSZ, handler)
            need(expected_error is not None and not failing.exists()
                 and retained_failure["cleanup"]["removed_owned_copy"] is True
                 and not retained_failure["cleanup"]["complete_secondary_failures"]
                 and P.complete_fact(source) == before_after_control,
                 "owned failed copy removed and complete original source unchanged")
            need(resource.getrlimit(resource.RLIMIT_FSIZE) == limits and
                 signal.getsignal(signal.SIGXFSZ) == handler,
                 "control process settings restored")
            report["complete_cases"].append({"name": "real-write-failure-owned-cleanup",
                "status": "PASS", "complete_expected_failure": failure_trace,
                "retained": retained_failure})
        need(not root.exists(), "all actual temporary control files cleaned up")
        need(len(report["complete_cases"]) == 5 and "torch" not in sys.modules,
             "exact five SOURCE filesystem controls and no Torch")
        report["temporary_directory_removed"] = True
        report["status"] = "PASS_FIVE_ACTUAL_TEMPORARY_FILESYSTEM_SOURCE_CONTROLS_ONLY"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL"
        report["complete_failure"] = traceback.format_exc()
    raw_report = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    try:
        output = args.output.absolute()
        need(output.parent.resolve(strict=True) == output.parent and
             not output.exists() and not output.is_symlink(), "fresh SOURCE control report")
        with output.open("xb") as stream:
            need(stream.write(raw_report) == len(raw_report), "whole SOURCE report write")
            stream.flush()
            os.fsync(stream.fileno())
        need(output.read_bytes() == raw_report, "whole SOURCE report readback")
        print(json.dumps({"status": report["status"], "cases": len(report["complete_cases"]),
                          "report": str(output), "bytes": len(raw_report),
                          "sha256": hashlib.sha256(raw_report).hexdigest()}, sort_keys=True),
              flush=True)
    except BaseException:
        if primary is not None:
            print(raw_report.decode("utf-8"), file=sys.stderr, flush=True)
            print(traceback.format_exc(), file=sys.stderr, flush=True)
            raise primary
        raise
    if primary is not None:
        raise primary
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
