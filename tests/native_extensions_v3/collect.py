#!/usr/bin/env python3
"""Collect raw-Bool flip and typed view-VJP references under complete private custody."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import sys
import types

ROOT = Path(__file__).resolve().parents[2]
SUPERVISOR_SHA = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
ENVIRONMENT_SHA = "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"
SUITES = {
    "overlap": ("rankn_as_strided_vjp_overlap_v1", ("cases.py", "base_cases.py", "reference.py")),
    "geometry": ("rankn_as_strided_vjp_geometry_v1", ("cases.py", "base_cases.py", "reference.py")),
    "base_overlap": ("rankn_as_strided_vjp_base_overlap_v1", ("cases.py", "base_cases.py", "reference.py")),
}


def identity(path):
    assert path.is_file() and not path.is_symlink(), str(path)
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return {"bytes": path.stat().st_size, "sha256": digest}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("prefix", "copied-manifest", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--suite", action="append", choices=tuple(SUITES), required=True)
    args = parser.parse_args()
    assert len(args.suite) == len(set(args.suite)), "each suite runs exactly once"
    suites = {name: SUITES[name] for name in args.suite}
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    prefix = args.prefix.resolve(strict=True)
    manifest = args.copied_manifest.resolve(strict=True)
    python = prefix / "bin/python3.12"
    verifier = ROOT / "tests/rankn_float_copysign_v1/reference_environment.py"
    supervisor = ROOT / "tests/current_runtime_process.py"
    assert identity(supervisor)["sha256"] == SUPERVISOR_SHA
    assert identity(verifier)["sha256"] == ENVIRONMENT_SHA
    selected = [Path(__file__).resolve(), supervisor, verifier, ROOT / "tests/pinned_reference_custody.py"]
    selected += [ROOT / "tests" / directory / name
                 for directory, names in suites.values() for name in names]
    inventory = {str(path.relative_to(ROOT)): identity(path) for path in selected}
    manifest_before = identity(manifest)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    for path in selected:
        target = output / "producer" / path.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(path.read_bytes())
    staged = {str(path.relative_to(ROOT)): identity(output / "producer" / path.relative_to(ROOT))
              for path in selected}
    assert staged == inventory, "complete fresh producer copies"
    module = types.ModuleType("original_reference_process_supervisor")
    module.__file__ = str(supervisor)
    exec(compile(supervisor.read_bytes(), str(supervisor), "exec"), module.__dict__)
    processes = []

    def run(label, arguments):
        directory = output / "processes" / label
        directory.mkdir(parents=True)
        command = ["/usr/bin/env", "ATEN_CPU_CAPABILITY=avx2", "OMP_NUM_THREADS=1",
                   "MKL_NUM_THREADS=1", "OPENBLAS_NUM_THREADS=1", str(python), "-I", "-B", *arguments]
        receipt = module.execute(command, directory, 900, cwd=ROOT)
        processes.append({"stage": label, "receipt": str(directory / "runner.json")})
        assert receipt["started"] and receipt["exit_code"] == 0, label
        assert receipt["stdout_EOF"] and receipt["stderr_EOF"], label
        assert not receipt.get("timed_out") and not receipt.get("execution_error"), label
        assert not receipt["forced_cleanup"] and not receipt["cleanup_errors"], label
        assert not receipt["running_descendants_after_cleanup"], label

    def verify(label):
        destination = output / (label + ".json")
        run(label, [str(verifier), "--prefix", str(prefix), "--wheel", str(prefix / "pytorch-reference-wheel.whl"),
                    "--copied-manifest", str(manifest), "--output", str(destination)])
        result = json.loads(destination.read_bytes())
        assert result["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
        assert result["wheel_members"] == 12567
        return result

    report = {"schema": "heptatorch.native-extensions.reference-custody.v3", "status": "RUNNING",
              "source_files": inventory, "copied_manifest": manifest_before, "processes": processes,
              "native_executed": False, "full_pytorch_rewrite_complete": False}
    try:
        with (prefix / "strict-oracle.lock").open("r+b") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            before = verify("installation-before")
            run("private-interpreter", ["-c", "import pathlib,sys; p=pathlib.Path(sys.argv[1]); "
                "assert pathlib.Path(sys.executable)==p/'bin/python3.12'; "
                "assert pathlib.Path(sys.prefix)==p and pathlib.Path(sys.base_prefix)==p; "
                "assert all(not pathlib.Path(x).exists() or pathlib.Path(x).resolve().is_relative_to(p) for x in sys.path); "
                "print(sys.version)", str(prefix)])
            for label, (directory, _) in suites.items():
                run(label, [str(output / "producer/tests" / directory / "reference.py"),
                            "--output", str(output / label)])
            after = verify("installation-after")
            assert before == after, "complete private installation changed"
            assert manifest_before == identity(manifest)
            assert inventory == {str(path.relative_to(ROOT)): identity(path) for path in selected}
            assert staged == {str(path.relative_to(ROOT)): identity(output / "producer" / path.relative_to(ROOT))
                              for path in selected}, "executed staged producers unchanged"
            reports = {label: json.loads((output / label / "report.json").read_bytes()) for label in suites}
            assert all(row["torch_version"] == "2.15.0+cpu" for row in reports.values())
            report.update(status="PASS_COMPLETE_PRIVATE_REFERENCE_COLLECTION", private_prefix=str(prefix),
                          wheel=before["wheel"], wheel_members=before["wheel_members"],
                          installation_files=before["installation_files"],
                          complete_installation_verified_before_and_after=True,
                          fresh_staged_reference_sources_executed=True,
                          private_interpreter_executed=True, references=reports)
    except BaseException as error:
        report.update(status="FAIL", error_type=type(error).__name__, error=str(error))
        raise
    finally:
        (output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "wheel_members": report["wheel_members"],
                      "references": {name: row.get("counts", row.get("cases"))
                                     for name, row in report["references"].items()}}, sort_keys=True))


if __name__ == "__main__":
    main()
