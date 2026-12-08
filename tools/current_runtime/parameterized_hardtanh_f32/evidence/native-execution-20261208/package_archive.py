#!/usr/bin/env python3
"""Archive every byte of parameterized Hardtanh runs and independent witnesses.

This does not execute Torch, compile HIA, or declare a new numerical result.
The current component and all pinned transitive inputs are snapshotted before
documentation changes. No regular file in any declared raw directory is omitted.
"""
from __future__ import annotations
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile

sys.dont_write_bytecode = True
COMPONENT = "tools/current_runtime/parameterized_hardtanh_f32"
SOURCE = "e8ec376f7804e9dee3cc52645394cc5f57b101ab2f11c7847559454526255a8b"
ELF = "7299ce7531770de2691de7aa40212994daa02af86f1c9d02cb51af0bed70602d"
PART_BYTES = 6 * 1024 * 1024
RAW_GROUPS = [
    "parameterized-hard-bounds-probe-v1",
    "parameterized-hard-build-v1",
    "parameterized-hard-smoke-v1",
    "parameterized-hard-ci-v1",
    "audit/clamp-independent-witness-on927-v1",
    "audit/clamp-independent-witness-on927-v1-meta",
    "audit/parameterized-hardtanh-independent-witness-v1",
    "audit/parameterized-hardtanh-independent-witness-v1-meta"
]
AUDIT_FILES = [
    "parameterized-hard-smoke-v1.py",
    "audit/clamp_independent_witness_v3.py",
    "audit/clamp-independent-witness-on927.py",
    "audit/parameterized-hardtanh-independent-witness-v1.py",
    "audit/parameterized-hardtanh-independent-source-review.json",
    "audit/parameterized-hardtanh-audit-receipts-v2.py"
]

def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def write_json(path: Path, value) -> None:
    payload = (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(payload)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--staging", type=Path)
    args = parser.parse_args()
    root, output = args.root.resolve(), args.output.resolve()
    repo = root / "development"
    stage = args.staging.resolve() if args.staging else root / "parameterized-hard-evidence-staging-v1"
    stage.mkdir(exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)
    for name in ("manifest.json", "archive.json", "receipt.json", "pack-report.json"):
        if (output / name).exists():
            raise RuntimeError("refusing to overwrite evidence: " + name)
    if list(output.glob("complete.tar.xz.part*")):
        raise RuntimeError("refusing to overwrite existing archive parts")
    ci = json.loads((root / "parameterized-hard-ci-v1/ci.json").read_text())
    assert ci["status"] == "PASS" and ci["functions"] == 927
    assert ci["source_sha256"] == SOURCE and ci["native_sha256"] == ELF
    assert ci["cases"] == 3160 and ci["backward_cases"] == 1784
    assert ci["two_cold_builds_identical"] is True
    spec = importlib.util.spec_from_file_location(
        "parameterized_hardtanh_evidence_project", repo / COMPONENT / "project.py")
    project = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = project
    spec.loader.exec_module(project)
    pinned_inputs = project.verify_inputs(repo)
    files = {}
    directories = {}
    raw_groups = []

    def check_source(path):
        path.relative_to(root)
        q = path
        while q != root:
            if q.is_symlink():
                raise RuntimeError("symlink refused: " + str(q))
            q = q.parent
        return path.lstat()

    def directory(name, mode=None):
        if name in ("", "."):
            return
        p = PurePosixPath(name)
        if p.is_absolute() or any(v in ("", ".", "..") for v in p.parts):
            raise RuntimeError("unsafe archive directory: " + name)
        previous = directories.get(name)
        if previous is None:
            directories[name] = 0o755 if mode is None else mode
        elif mode is not None and previous != mode:
            raise RuntimeError("conflicting directory mode: " + name)
        directory(str(p.parent))

    def add(path, name, group):
        st = check_source(path)
        if not stat.S_ISREG(st.st_mode):
            raise RuntimeError("nonregular file refused: " + str(path))
        if name in files:
            if files[name]["origin"] != str(path.relative_to(root)):
                raise RuntimeError("duplicate archive name: " + name)
            return
        p = PurePosixPath(name)
        if p.is_absolute() or any(v in ("", ".", "..") for v in p.parts):
            raise RuntimeError("unsafe archive file: " + name)
        directory(str(p.parent))
        files[name] = {
            "path": name, "origin": str(path.relative_to(root)),
            "bytes": st.st_size, "mode": stat.S_IMODE(st.st_mode),
            "sha256": digest(path), "group": group,
        }

    for group in RAW_GROUPS:
        source = root / group
        st = check_source(source)
        if not stat.S_ISDIR(st.st_mode):
            raise RuntimeError("missing raw directory: " + group)
        group_files, group_bytes, group_dirs = 0, 0, 0
        directory(group, stat.S_IMODE(st.st_mode))
        for path in sorted(source.rglob("*")):
            st = check_source(path)
            name = str(path.relative_to(root))
            if stat.S_ISDIR(st.st_mode):
                directory(name, stat.S_IMODE(st.st_mode)); group_dirs += 1
            elif stat.S_ISREG(st.st_mode):
                add(path, name, group)
                group_files += 1; group_bytes += st.st_size
            else:
                raise RuntimeError("nonregular raw entry refused: " + str(path))
        raw_groups.append({
            "path": group, "files": group_files, "bytes": group_bytes,
            "directories": group_dirs + 1, "complete_recursive_inventory": True,
        })
    for relative in AUDIT_FILES:
        add(root / relative, relative, "audit-scripts-and-review")
    add(stage / "public-terminal-jobs.json", "metadata/terminal-jobs.json", "terminal-job-receipts")
    jobs = json.loads((stage / "public-terminal-jobs.json").read_bytes())
    assert jobs["transport_fields_omitted"] == ["launch_nonce"]
    for label in ("probe", "initial-build", "smoke", "ci", "inherited-witness", "parameter-witness"):
        job = jobs[label]
        assert "launch_nonce" not in job
        assert job["timed_out"] is False and job["terminal_publication_confirmed"] is True
        assert set(job["log_bytes"]) == {"stdout", "stderr"}
        assert all(value["seen"] == value["stored"] for value in job["log_bytes"].values())
        assert job["state"] == "succeeded" and job["exit_code"] == 0
        assert job["output_complete"] is True and job["output_durable"] is True
    for filename in ("source-files.json", "qualification-summary.json"):
        add(stage / filename, "metadata/" + filename, "publication-source-and-result-index")
    add(repo / COMPONENT / "README.md", "documentation/final-README.md", "post-ci-documentation")

    inputs = {}
    for path, payload in pinned_inputs.items():
        path = Path(path)
        assert path.is_absolute() and isinstance(payload, bytes)
        assert path.read_bytes() == payload
        inputs[path] = hashlib.sha256(payload).hexdigest()
    for absolute, wanted in ci["source_inputs"].items():
        path = Path(absolute)
        assert digest(path) == wanted, ("CI watched input changed before snapshot", absolute)
        if path in inputs:
            assert inputs[path] == wanted
        inputs[path] = wanted
    qualification = json.loads((root / "parameterized-hard-ci-v1/qualification/report.json").read_text())
    for absolute, wanted in qualification["input_pins"].items():
        path = Path(absolute)
        assert path.is_absolute() and digest(path) == wanted, ("qualification input changed", absolute)
        if path in inputs:
            assert inputs[path] == wanted
        inputs[path] = wanted
    for path in sorted(inputs):
        name = "inputs/" + str(path.relative_to(root))
        add(path, name, "frozen-source-inputs")
        assert files[name]["sha256"] == inputs[path]

    def no_transport_secret(value):
        if isinstance(value, dict):
            assert "launch_nonce" not in value, "private transport field must not enter public archive"
            for child in value.values():
                no_transport_secret(child)
        elif isinstance(value, list):
            for child in value:
                no_transport_secret(child)
    for row in files.values():
        if row["path"].endswith(".json"):
            no_transport_secret(json.loads((root / row["origin"]).read_bytes()))

    manifest = {
        "schema": "heptatorch-parameterized-hardtanh-native-file-manifest-v1",
        "source_sha256": SOURCE, "native_sha256": ELF,
        "raw_groups": raw_groups,
        "files": [files[name] for name in sorted(files)],
        "directories": [{"path": name, "mode": directories[name]} for name in sorted(directories)],
        "file_count": len(files),
        "file_bytes": sum(row["bytes"] for row in files.values()),
        "pinned_transitive_input_count": len(pinned_inputs),
        "snapshotted_input_count": len(inputs),
        "ci_watched_inputs": {
            absolute: "inputs/" + str(Path(absolute).relative_to(root))
            for absolute in ci["source_inputs"]
        },
        "raw_directories_complete": True,
        "symlinks_or_special_files_allowed": False,
        "all_declared_raw_runs_preserved": True,
    }
    archive = stage / "complete.tar.xz"
    if archive.exists():
        raise RuntimeError("refusing to replace staged archive")
    with tarfile.open(archive, "w:xz", preset=9, format=tarfile.PAX_FORMAT) as tar:
        for name in sorted(directories):
            info = tarfile.TarInfo(name)
            info.type = tarfile.DIRTYPE
            info.mode = directories[name]
            info.uid = info.gid = info.mtime = 0
            info.uname = info.gname = ""
            tar.addfile(info)
        for name in sorted(files):
            row = files[name]
            path = root / row["origin"]
            info = tarfile.TarInfo(name)
            info.size = row["bytes"]; info.mode = row["mode"]
            info.uid = info.gid = info.mtime = 0
            info.uname = info.gname = ""
            with path.open("rb") as stream:
                tar.addfile(info, stream)

    # Re-read every original byte after writing; detect mutation during collection.
    for row in files.values():
        path = root / row["origin"]
        assert path.stat().st_size == row["bytes"] and digest(path) == row["sha256"], row["path"]
        assert stat.S_IMODE(path.stat().st_mode) == row["mode"], row["path"]
    for group in RAW_GROUPS:
        current = {str(p.relative_to(root)) for p in (root / group).rglob("*") if p.is_file()}
        expected = {p for p, row in files.items() if row["group"] == group}
        assert current == expected, ("raw file inventory changed", group)
        current_dirs = {str(p.relative_to(root)) for p in (root / group).rglob("*") if p.is_dir()} | {group}
        expected_dirs = {p for p in directories if p == group or p.startswith(group + "/")}
        assert current_dirs == expected_dirs, ("raw directory inventory changed", group)
    for name, mode in directories.items():
        if name in RAW_GROUPS or any(name.startswith(group + "/") for group in RAW_GROUPS):
            assert stat.S_IMODE((root / name).stat().st_mode) == mode, name
    write_json(output / "manifest.json", manifest)
    parts = []
    with archive.open("rb") as source:
        number = 0
        while chunk := source.read(PART_BYTES):
            name = f"complete.tar.xz.part{number:03d}"
            with (output / name).open("xb") as destination:
                destination.write(chunk)
            parts.append({"path": name, "bytes": len(chunk), "sha256": hashlib.sha256(chunk).hexdigest()})
            number += 1
    index = {
        "schema": "heptatorch-parameterized-hardtanh-native-archive-v1",
        "compression": "xz", "tar_format": "pax", "part_limit_bytes": 8 * 1024 * 1024,
        "archive_sha256": digest(archive), "compressed_bytes": archive.stat().st_size,
        "file_count": len(files), "file_bytes": manifest["file_bytes"],
        "directory_count": len(directories), "parts": parts,
        "manifest": {"path": "manifest.json", "sha256": digest(output / "manifest.json")},
        "tools": {
            name: digest(output / name)
            for name in ("package_archive.py", "verify_archive.py")
        },
    }
    write_json(output / "archive.json", index)
    receipt = {
        "schema": "heptatorch-parameterized-hardtanh-native-execution-receipt-v1",
        "recorded_qualification_status": "PASS",
        "source_sha256": SOURCE, "native_sha256": ELF,
        "functions": 927, "native_objects": 17,
        "standard_matrix": {"cases": 3160, "backward_cases": 1784, "backward_attempts": 1828,
                            "forward_refusals": 288, "backward_refusals": 44,
                            "retained_view_gradient_cases": 564, "runtime_controls": 74,
                            "source_controls": 83},
        "inherited_independent_matrix": {"cases": 176, "retained_gradient_cases": 96},
        "parameter_independent_matrix": {"cases": 64, "version_priority_cases": 48,
                                         "retained_lifetime_cases": 16, "successful_backward_calls": 32,
                                         "backward_error_observations": 48, "expected_frames": 96},
        "design_probe": {"cases": 720, "native_executed": False},
        "initial_native_smoke": {"cases": 360, "full_qualification": False},
        "cold_builds": 2, "two_cold_builds_identical": True,
        "raw_groups": raw_groups, "preserved_failures": [],
        "ci_report": "parameterized-hard-ci-v1/ci.json",
        "standard_qualification": "parameterized-hard-ci-v1/qualification/report.json",
        "inherited_independent_qualification": "audit/clamp-independent-witness-on927-v1/report.json",
        "parameter_independent_qualification": "audit/parameterized-hardtanh-independent-witness-v1/report.json",
        "recorded_job_receipts": "metadata/terminal-jobs.json",
        "archive_index_sha256": digest(output / "archive.json"),
        "archive_sha256": index["archive_sha256"],
        "file_manifest_sha256": index["manifest"]["sha256"],
        "historical_design_preserved": "inputs/development/" + COMPONENT + "/DESIGN.md",
        "historical_design_sha256": "5274a4687267ad72e87acfec539952edc9da9fea48c68639609a3fb518f4a1e8",
        "final_readme": "documentation/final-README.md",
        "canonical_credit": False, "full_pytorch_rewrite_complete": False,
        "inherited30_reexecuted_by_this_component": False,
        "archive_creation_performed_native_execution": False,
        "readback_verification": "verify_archive.py must be run separately; see verification.json",
    }
    write_json(output / "receipt.json", receipt)
    report = {
        "status": "PACKAGED_NOT_YET_READBACK_VERIFIED",
        "files": len(files), "directories": len(directories),
        "raw_bytes": manifest["file_bytes"], "compressed_bytes": index["compressed_bytes"],
        "parts": parts, "archive_sha256": index["archive_sha256"],
        "manifest_sha256": index["manifest"]["sha256"],
        "raw_groups": raw_groups,
        "pinned_transitive_inputs": len(pinned_inputs), "snapshotted_inputs": len(inputs),
        "original_bytes_rehashed_after_archive_write": True,
    }
    write_json(output / "pack-report.json", report)
    print(json.dumps(report, sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
