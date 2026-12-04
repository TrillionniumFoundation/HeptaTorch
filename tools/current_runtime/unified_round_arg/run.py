#!/usr/bin/env python3
"""Run the exact common853 suites and retain verified compressed raw evidence."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import time

HERE = Path(__file__).resolve().parent
SUITES = ("round", "mixed", "floating-arg", "floating-resources", "arg", "scan", "count",
          "logical", "product", "extrema", "common", "arg-resources", "scan-resources")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def archive(directory, destination):
    """Hash every regular member and read the complete compressed archive back."""
    files = sorted(path for path in directory.rglob("*") if path.is_file())
    if any(path.is_symlink() for path in directory.rglob("*")):
        raise ValueError("raw execution evidence must not contain symlinks")
    entries = [{"path": str(path.relative_to(directory)), "bytes": path.stat().st_size,
                "sha256": sha(path.read_bytes())} for path in files]
    with tarfile.open(destination, "w:xz", preset=3) as target:
        for path in files:
            target.add(path, arcname=str(path.relative_to(directory)), recursive=False)
    with tarfile.open(destination, "r:xz") as retained:
        members = retained.getmembers()
        if [m.name for m in members] != [r["path"] for r in entries]:
            raise ValueError("archive member order or inventory mismatch")
        for member, entry in zip(members, entries):
            raw = retained.extractfile(member).read()
            if not member.isfile() or len(raw) != entry["bytes"] or sha(raw) != entry["sha256"]:
                raise ValueError("archive member readback mismatch: " + member.name)
    return {"path": destination.name, "bytes": destination.stat().st_size,
            "sha256": sha(destination.read_bytes()), "members": entries,
            "all_members_readback_verified": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "build", "second-build", "parent-build", "parent-source", "install-report", "torch-python", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--jobs", type=int, choices=(1, 2), default=2)
    parser.add_argument("--retain-uncompressed", action="store_true")
    a = parser.parse_args()
    assert not sys.flags.optimize
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "archives").mkdir()
    (a.output / "reports").mkdir()
    (a.output / "logs").mkdir()
    before = json.loads((a.build / "build.json").read_text())
    after = json.loads((a.second_build / "build.json").read_text())
    assert before["status"] == after["status"] == "PASS_NATIVE_BUILD_ONLY"
    assert before["source_sha256"] == after["source_sha256"] and before["native_sha256"] == after["native_sha256"]
    assert [(u["name"], u["object_sha256"]) for u in before["units"]] == [(u["name"], u["object_sha256"]) for u in after["units"]]
    report = {"schema": "heptatorch.unified-round-arg-run.v1", "status": "RUNNING",
              "source_sha256": before["source_sha256"], "native_sha256": before["native_sha256"],
              "two_independent_builds_all_objects_and_elf_identical": True,
              "functions": before["functions"], "units": len(before["units"]),
              "canonical_credit": False, "full_pytorch_rewrite_complete": False, "suites": []}
    watched = {str(path): sha(path.read_bytes()) for path in (Path(__file__), HERE / "compose.py", HERE / "qualify.py")}
    env = dict(os.environ, ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")

    def execute(suite):
        raw = a.output / suite
        command = [str(a.torch_python), "-I", "-B", str(HERE / "qualify.py"), "--suite", suite,
                   "--repository", str(a.repository), "--build", str(a.second_build),
                   "--parent-build", str(a.parent_build), "--parent-source", str(a.parent_source),
                   "--install-report", str(a.install_report), "--output", str(raw)]
        start = time.monotonic()
        stdout_path, stderr_path = (a.output / "logs" / (suite + "." + suffix) for suffix in ("stdout", "stderr"))
        with stdout_path.open("xb") as stdout, stderr_path.open("xb") as stderr:
            completed = subprocess.run(command, cwd=a.repository, env=env, stdout=stdout, stderr=stderr, timeout=1800)
        record = {"suite": suite, "argv": command, "elapsed_seconds": time.monotonic() - start,
                  "exit_code": completed.returncode, "stdout_EOF": True, "stderr_EOF": True,
                  "stdout_sha256": sha(stdout_path.read_bytes()), "stderr_sha256": sha(stderr_path.read_bytes())}
        receipt_path = raw / "qualification.json"
        if receipt_path.is_file():
            receipt = json.loads(receipt_path.read_text())
            record.update({key: receipt.get(key) for key in ("status", "cases", "elements", "frames", "actual_resource_controls", "native_sha256")})
            record["qualification_sha256"] = sha(receipt_path.read_bytes())
            # Full receipt remains in the archive; a compact index is also kept.
            index = {key: value for key, value in receipt.items() if key not in ("rows", "resource_results", "source_admission", "controls")}
            (a.output / "reports" / (suite + ".json")).write_text(json.dumps(index, indent=2, sort_keys=True) + "\n")
        if raw.is_dir():
            record["archive"] = archive(raw, a.output / "archives" / (suite + ".tar.xz"))
            (a.output / "archives" / (suite + ".members.json")).write_text(json.dumps(record["archive"], indent=2, sort_keys=True) + "\n")
            if not a.retain_uncompressed:
                shutil.rmtree(raw)
        return record

    def save():
        (a.output / "run.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")

    save()
    with ThreadPoolExecutor(max_workers=a.jobs) as pool:
        tasks = {pool.submit(execute, suite): suite for suite in SUITES}
        for future in as_completed(tasks):
            suite = tasks[future]
            try:
                record = future.result()
            except BaseException as error:
                record = {"suite": suite, "status": "RUNNER_FAILURE", "error": repr(error)}
            report["suites"].append(record)
            save()
            print(json.dumps({key: value for key, value in record.items() if key not in ("archive", "argv")}, sort_keys=True), flush=True)
    assert all(sha(Path(path).read_bytes()) == digest for path, digest in watched.items())
    report["source_pins"] = watched
    report["status"] = "SCOPED_PASS" if len(report["suites"]) == len(SUITES) and all(
        r.get("exit_code") == 0 and r.get("status") == "SCOPED_PASS" and r.get("native_sha256") == report["native_sha256"] for r in report["suites"]) else "FAIL"
    report["matrix_cases"] = sum(r.get("cases") or 0 for r in report["suites"] if r["suite"] != "mixed")
    report["actual_resource_controls"] = sum(r.get("actual_resource_controls") or 0 for r in report["suites"])
    save()
    print(json.dumps({key: value for key, value in report.items() if key not in ("suites", "source_pins")}, sort_keys=True))
    return 0 if report["status"] == "SCOPED_PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
