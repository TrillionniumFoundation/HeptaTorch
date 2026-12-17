#!/usr/bin/env python3
"""Small actual source checks; never composes an aggregate or executes a native tool."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import resource
import stat
import subprocess
import sys
import time
import traceback


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def capture(path):
    path = Path(path)
    before = path.lstat()
    assert stat.S_ISREG(before.st_mode) and not path.is_symlink()
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    assert len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in fields)
    return dict(path=str(path.resolve()), **identity(raw),
                physical={k: getattr(before, k) for k in fields})


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("repository", "parent-package", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    resource.setrlimit(resource.RLIMIT_AS, (256 * 1024 * 1024, 256 * 1024 * 1024))
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    root, parent = args.repository.resolve(strict=True), args.parent_package.resolve(strict=True)
    package = root / "tools/current_runtime/typed_training_f64_saved_fix_v1"
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    report = dict(schema="heptatorch.f64-saved-unified3061.small-source-preflight.v1",
                  status="RUNNING", processes=[], controls=[],
                  profile=dict(address_space_bytes=256*1024*1024, cpu_seconds=60,
                               help_timeout_seconds=20, native_execution_allowed=False),
                  complete_source_composer_executed=False, aggregate_read=False,
                  native_executed=False, torch_executed=False,
                  native_identity_or_unit_count_predicted=False,
                  numerical_qualification_transferred=False)
    try:
        names = ("graft.py", "inputs-lock.json", "compose.py", "build.py",
                 "build-derivation.json", "source-lock.json")
        inputs = [package / name for name in names]
        inputs += [parent / "build.py", root / "tools/current_runtime/rankn_logical_not_v2/build.py",
                   Path(__file__).resolve()]
        before = {str(p): capture(p) for p in inputs}
        report["before"] = before
        for path in inputs:
            if path.suffix == ".py":
                compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0)
        lock = json.loads((package / "source-lock.json").read_bytes())
        assert set(lock["files"]) == set(names[:5])
        assert {name: identity((package / name).read_bytes()) for name in lock["files"]} == lock["files"]
        builder = load(package / "build.py", "actual_unified3061_builder_source_check")
        composer = load(package / "compose.py", "actual_unified3061_composer_source_check")
        effective, derivation = builder.derive(root, parent)
        assert derivation == json.loads((package / "build-derivation.json").read_bytes())
        compile(effective, "complete-effective-build-driver", "exec", dont_inherit=True, optimize=0)
        (output / "effective-build-driver.py").write_bytes(effective)
        report["complete_driver_derivation"] = derivation
        report["effective_driver"] = capture(output / "effective-build-driver.py")
        for label, argv in (
            ("compose-help", [sys.executable, "-I", "-S", "-B", str(package / "compose.py"), "--help"]),
            ("build-help", [sys.executable, "-I", "-S", "-B", str(package / "build.py"),
                           "--repository", str(root), "--parent-package", str(parent),
                           "--donor", str(output / "not-opened-donor.hepta"), "--help"]),
        ):
            start = time.monotonic()
            timed_out = False
            try:
                process = subprocess.run(argv, cwd=root, capture_output=True, timeout=20)
                stdout, stderr, code = process.stdout, process.stderr, process.returncode
            except subprocess.TimeoutExpired as exc:
                timed_out = True
                stdout, stderr, code = exc.stdout or b"", exc.stderr or b"", None
            (output / (label + ".stdout")).write_bytes(stdout)
            (output / (label + ".stderr")).write_bytes(stderr)
            report["processes"].append(dict(name=label, argv=argv, exit_code=code,
                timed_out=timed_out, stdout_EOF=not timed_out, stderr_EOF=not timed_out,
                elapsed_seconds=time.monotonic()-start,
                stdout=capture(output / (label + ".stdout")),
                stderr=capture(output / (label + ".stderr"))))
            assert code == 0 and stderr == b"" and b"usage:" in stdout and not timed_out
        def rejection(name, action):
            try:
                action()
            except ValueError as exc:
                report["controls"].append(dict(name=name, status="PASS_EXPECTED_REJECTION",
                                               error=str(exc)))
            else:
                raise AssertionError("changed fixed source accepted: " + name)
        rejection("wrong-parent-sha-before-any-aggregate-read",
                  lambda: composer.compose(output / "missing-parent", "0"*64,
                                           root, output / "missing-donor", parent))
        bad_parent = output / "wrong-parent-driver"
        bad_parent.mkdir()
        (bad_parent / "build.py").write_bytes((parent / "build.py").read_bytes() + b"\n")
        rejection("one-byte-parent-driver-change", lambda: builder.derive(root, bad_parent))
        bad_root = output / "wrong-original-driver"
        bad_original = bad_root / builder.ORIGINAL
        bad_original.parent.mkdir(parents=True)
        bad_original.write_bytes((root / builder.ORIGINAL).read_bytes() + b"\n")
        rejection("one-byte-original-driver-change", lambda: builder.derive(bad_root, parent))
        after = {str(p): capture(p) for p in inputs}
        report["after"] = after
        assert after == before
        report.update(status="PASS_COMPLETE_DRIVER_INVERSES_COMPILE_HELP_AND_THREE_REJECTIONS",
                      all_complete_checked_inputs_unchanged=True,
                      whole_frozen_graft_bytes_unchanged=True,
                      complete_parent_3056_effective_inverse=True,
                      complete_original_image16_inverse=True)
    except BaseException:
        report.update(status="FAIL_SOURCE_PREFLIGHT_RETAINED", traceback=traceback.format_exc())
        raise
    finally:
        report["elapsed_seconds"] = time.monotonic() - started
        (output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + chr(10))
    print(json.dumps({k: report[k] for k in
                     ("status", "elapsed_seconds", "native_executed", "torch_executed",
                      "complete_source_composer_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
