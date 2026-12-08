#!/usr/bin/env python3
"""Verify the complete archived evidence using only Python's standard library.

No Torch import, HIA compiler, native executable, or remote path is needed.
--original-root additionally checks the six original raw directories byte for
byte, including their complete file/directory inventories. Verification does
not rerun or expand the recorded finite numerical qualification.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import lzma
from pathlib import Path, PurePosixPath
import re
import stat
import tarfile
import tempfile

SOURCE = "04fbb49dc6502aa1ff217c8e91d48fdefb293b7b5330e1975045f1ca1058a9bb"
ELF = "d7ef73c6150ede03d70831d449b1cc63a38f87bd7ce437166d891c8ec376fd9b"
SOURCE916 = "555f8f60f794d25a882fa77ad7d38bc0c1d6c2fc221d1168b1476a0cbfb2aaa1"
ELF916 = "05defa274184bcf8c2c7e68500acb2e86fc31c5133b013f7fc5aadf3d921b228"
SOURCE919_SSA_REFUSAL = "0422c43c1f46a28a79a08a810c0f7eb40d62a16fa74423704db734e0d57787a5"
AUDIT_SCRIPT = "c242dd410415e24d0020cb963afc1c39892c078e2a8b7a89ee2bc3bea0cd601e"
ORIGINAL_README = "8074f966352a7340b805357ccbad8604fe7cdfb586f95578b89053de4aaf5a78"
CONTROLS = {
    "actual-allocation-refusal": 4, "composed-and-mutated-output": 2,
    "fanout-owned-contributions": 1, "noncanonical-operation-word": 4,
    "predecessor-refusal": 4, "predecessor-terminal": 1,
    "preserved-leaky-selector65537": 2, "preserved-round-opcode27": 4,
    "retained-input-and-strided-seeds": 2, "saved-version": 2,
    "stale-handle": 2, "unsupported-dtype": 10,
}
SELECT = {
    "clamp-ci-v1/failure.json", "clamp-ci-v2/failure.json",
    "clamp-ci-v3/ci.json", "clamp-ci-v3/source-controls.json",
    "clamp-ci-v3/qualification/report.json",
    "clamp-ci-v3/qualification/expected/index.json",
    "clamp-ci-v3/first/native/build.json",
    "clamp-ci-v3/second/native/build.json",
    "audit/clamp-independent-witness/failure.json",
    "audit/clamp-independent-witness-v2/failure.json",
    "audit/clamp-independent-witness-v3/report.json",
    "metadata/terminal-jobs.json",
}
RAW_GROUPS = (
    "clamp-ci-v1", "clamp-ci-v2", "clamp-ci-v3",
    "audit/clamp-independent-witness",
    "audit/clamp-independent-witness-v2",
    "audit/clamp-independent-witness-v3",
)

def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def safe_name(name):
    p = PurePosixPath(name)
    assert name and "\\" not in name and not p.is_absolute()
    assert str(p) == name and all(part not in ("", ".", "..") for part in p.parts), name
    return name

def verify(directory, original_root=None):
    directory = directory.resolve()
    index = json.loads((directory / "archive.json").read_text())
    assert index["schema"] == "heptatorch-clamp-native-archive-v1"
    assert index["part_limit_bytes"] == 8 * 1024 * 1024
    assert index["manifest"]["path"] == "manifest.json"
    assert sha(directory / "manifest.json") == index["manifest"]["sha256"]
    for name, expected in index["tools"].items():
        assert name in ("package_archive.py", "verify_archive.py")
        assert sha(directory / name) == expected, ("tool bytes changed", name)
    assert set(index["tools"]) == {"package_archive.py", "verify_archive.py"}
    manifest = json.loads((directory / "manifest.json").read_text())
    assert manifest["schema"] == "heptatorch-clamp-native-file-manifest-v1"
    assert manifest["source_sha256"] == SOURCE and manifest["native_sha256"] == ELF
    assert manifest["raw_directories_complete"] is True
    assert manifest["historical_failed_runs_preserved"] is True
    assert manifest["symlinks_or_special_files_allowed"] is False
    files = {safe_name(row["path"]): row for row in manifest["files"]}
    dirs = {safe_name(row["path"]): row for row in manifest["directories"]}
    assert len(files) == len(manifest["files"]) == index["file_count"] == manifest["file_count"]
    assert len(dirs) == len(manifest["directories"]) == index["directory_count"]
    assert not (set(files) & set(dirs))
    assert sum(row["bytes"] for row in files.values()) == index["file_bytes"] == manifest["file_bytes"]
    assert manifest["pinned_transitive_input_count"] == 275
    assert tuple(row["path"] for row in manifest["raw_groups"]) == RAW_GROUPS
    actual_parts = sorted(path.name for path in directory.glob("complete.tar.xz.part*"))
    assert actual_parts == [row["path"] for row in index["parts"]]
    seen_files, seen_dirs, selected = set(), set(), {}
    compressed_hash = hashlib.sha256()
    compressed_bytes = 0
    with tempfile.TemporaryFile() as joined:
        for number, row in enumerate(index["parts"]):
            assert row["path"] == f"complete.tar.xz.part{number:03d}"
            assert re.fullmatch(r"complete\.tar\.xz\.part\d{3}", row["path"])
            path = directory / row["path"]
            assert not path.is_symlink() and path.is_file()
            assert 0 < row["bytes"] <= index["part_limit_bytes"]
            assert path.stat().st_size == row["bytes"] and sha(path) == row["sha256"]
            with path.open("rb") as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    joined.write(chunk); compressed_hash.update(chunk)
                    compressed_bytes += len(chunk)
        assert compressed_bytes == index["compressed_bytes"]
        assert compressed_hash.hexdigest() == index["archive_sha256"]
        # The tar end marker can precede the XZ checksum/footer. Decode the
        # entire single XZ stream first and require its authenticated EOF.
        joined.seek(0)
        decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
        tar_hash, tar_bytes, tar_tail = hashlib.sha256(), 0, b""
        while True:
            chunk = joined.read(1024 * 1024) if decoder.needs_input else b""
            if decoder.needs_input and not chunk:
                break
            decoded = decoder.decompress(chunk, max_length=1024 * 1024)
            tar_hash.update(decoded); tar_bytes += len(decoded)
            tar_tail = (tar_tail + decoded)[-1024:]
            if decoder.eof:
                assert decoder.unused_data == b"" and joined.read(1) == b""
                break
        assert decoder.eof and tar_bytes > 0 and tar_bytes % tarfile.RECORDSIZE == 0
        assert tar_tail == bytes(1024)
        joined.seek(0)
        with tarfile.open(fileobj=joined, mode="r:xz") as archive:
            for member in archive:
                name = safe_name(member.name.rstrip("/") if member.isdir() else member.name)
                assert member.uid == member.gid == member.mtime == 0
                assert member.uname == member.gname == ""
                if member.isdir():
                    assert name in dirs and name not in seen_dirs, ("unexpected directory", name)
                    assert member.mode == dirs[name]["mode"]
                    seen_dirs.add(name)
                    continue
                assert member.isfile(), ("nonregular archive member", name)
                assert name in files and name not in seen_files, ("unexpected file", name)
                row = files[name]
                assert member.size == row["bytes"] and member.mode == row["mode"], name
                h, count = hashlib.sha256(), 0
                capture = bytearray() if name in SELECT else None
                with archive.extractfile(member) as stream:
                    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                        h.update(chunk); count += len(chunk)
                        if capture is not None:
                            assert count <= 16 * 1024 * 1024
                            capture.extend(chunk)
                assert count == row["bytes"] and h.hexdigest() == row["sha256"], name
                if capture is not None:
                    selected[name] = json.loads(capture)
                seen_files.add(name)
    assert seen_files == set(files) and seen_dirs == set(dirs)
    assert set(selected) == SELECT

    ci = selected["clamp-ci-v3/ci.json"]
    q = selected["clamp-ci-v3/qualification/report.json"]
    controls = selected["clamp-ci-v3/source-controls.json"]
    assert ci["status"] == q["status"] == "PASS"
    assert controls["status"] == "PASS_SOURCE_CONTROLS_ONLY"
    assert ci["functions"] == 919 and ci["native_objects"] == 17
    assert ci["cases"] == q["cases"] == 852
    assert ci["backward_cases"] == q["backward_cases"] == 622
    assert ci["controls"] == CONTROLS and sum(CONTROLS.values()) == len(q["controls"]) == 38
    assert controls["controls"] == 74 and controls["native_execution_performed"] is False
    assert ci["qualification_sha256"] == files["clamp-ci-v3/qualification/report.json"]["sha256"]
    for value in (ci, q):
        assert value["source_sha256"] == SOURCE and value["native_sha256"] == ELF
        assert value["canonical_credit"] is False and value["full_pytorch_rewrite_complete"] is False
    assert ci["two_cold_builds_identical"] is True and ci["inherited29_reexecuted"] is False
    assert q["native_executed"] is True and q["pytorch_executed"] is True
    assert q["all_inputs_unchanged"] is True
    assert len(q["oracle_checks"]) == 11 and all(v is True for v in q["oracle_checks"].values())
    assert q["geometry_count"] == 101 and q["direct_leaf_cases"] == 368 and q["view_backward_cases"] == 282
    assert q["resource_controls"] == q["predecessor_refusals"] == 4
    assert q["kinds"] == [0, 1] and q["expected_frames"] == 2359 and q["elements"] == 17232
    assert q["source"]["whole_source_inverse_verified"] is True and q["source"]["functions"] == 919
    assert q["source"]["unchanged_predecessor_functions"] == 904
    expected_prefix = "clamp-ci-v3/qualification/"
    expected_index_name = expected_prefix + "expected/index.json"
    assert files[expected_index_name]["sha256"] == q["expected_index_sha256"]
    expected_frames = selected[expected_index_name]
    assert isinstance(expected_frames, list) and len(expected_frames) == q["expected_frames"] == 2359
    expected_paths = set()
    expected_byte_count = 0
    for frame in expected_frames:
        relative = safe_name(frame["path"])
        assert relative.startswith("expected/") and relative != "expected/index.json"
        name = expected_prefix + relative
        assert name not in expected_paths
        expected_paths.add(name)
        assert files[name]["bytes"] == frame["bytes"] and files[name]["sha256"] == frame["sha256"], name
        expected_byte_count += frame["bytes"]
    assert {name for name in files if name.startswith(expected_prefix + "expected/")} == expected_paths | {expected_index_name}
    assert len(ci["processes"]) == 8
    for process in ci["processes"]:
        assert process["exit_code"] == 0 and process["timed_out"] is False
        assert process["stdout_EOF"] is True and process["stderr_EOF"] is True

    for absolute, wanted in ci["source_inputs"].items():
        name = manifest["ci_watched_inputs"][absolute]
        assert files[name]["sha256"] == wanted, ("watched input absent/changed", absolute)
    origins = {}
    for row in files.values():
        origins.setdefault(row["origin"], set()).add(row["sha256"])
    original_prefix = "/home/qq/heptatorch-cbbf7222-20261208/"
    for absolute, wanted in q["input_pins"].items():
        assert absolute.startswith(original_prefix), absolute
        relative = absolute.removeprefix(original_prefix)
        assert wanted in origins[relative], ("qualification input absent/changed", absolute)
    readme = "inputs/development/tools/current_runtime/clamp_activations_f32/README.md"
    assert files[readme]["sha256"] == ORIGINAL_README

    first_objects = {}
    for build in ("first", "second"):
        prefix = f"clamp-ci-v3/{build}/native/"
        report = selected[prefix + "build.json"]
        assert report["status"] == "PASS_NATIVE_BUILD_ONLY"
        assert report["functions"] == report["complete_core_bodies_matched"] == 919
        assert report["units_planned"] == len(report["units"]) == 17
        assert report["objects_reused"] is False and report["all_inputs_unchanged"] is True
        assert report["runtime_qualified"] is False and report["result_executable_executed"] is False
        assert report["source_sha256"] == SOURCE and report["native_sha256"] == ELF
        assert files[prefix + "runtime.hepta"]["sha256"] == SOURCE
        assert files[prefix + "heptatorch"]["sha256"] == ELF
        unit_names = set()
        for unit in report["units"]:
            name = safe_name(unit["name"])
            assert "/" not in name and name not in unit_names
            unit_names.add(name)
            assert unit["compiler_exit"] == 0
            assert files[prefix + name + ".hepta"]["sha256"] == unit["source_sha256"]
            assert files[prefix + name + ".o"]["sha256"] == unit["object_sha256"]
            assert files[prefix + name + ".o"]["bytes"] == unit["object_bytes"]
        assert len(unit_names) == 17
        objects = {name.removeprefix(prefix): row["sha256"] for name, row in files.items()
                   if name.startswith(prefix) and name.endswith(".o")}
        assert len(objects) == 17
        if build == "first":
            first_objects = objects
        else:
            assert objects == first_objects

    for run in ("clamp-ci-v1", "clamp-ci-v2"):
        failure = selected[run + "/failure.json"]
        assert failure["status"] == "FAIL" and failure["runtime_qualified"] is False
        assert run + "/ci.json" not in files
    assert "strides" in selected["clamp-ci-v1/failure.json"]["traceback"]
    assert "first-build" in selected["clamp-ci-v2/failure.json"]["traceback"]
    assert files["clamp-ci-v1/first/native/runtime.hepta"]["sha256"] == SOURCE916
    assert files["clamp-ci-v1/first/native/heptatorch"]["sha256"] == ELF916
    assert files["clamp-ci-v2/first/native/runtime.hepta"]["sha256"] == SOURCE919_SSA_REFUSAL
    assert "clamp-ci-v2/first/native/heptatorch" not in files

    for folder, completed in (("clamp-independent-witness", 40), ("clamp-independent-witness-v2", 56)):
        failure = selected["audit/" + folder + "/failure.json"]
        assert failure["status"] == "FAIL" and failure["completed_cases"] == completed
        assert len(failure["rows"]) == completed
        assert "audit/" + folder + "/report.json" not in files
    witness = selected["audit/clamp-independent-witness-v3/report.json"]
    assert witness["status"] == "PASS" and witness["cases"] == len(witness["rows"]) == 176
    assert witness["retained_gradient_cases"] == 96
    assert sum(row["retained_gradient_sha256"] is not None for row in witness["rows"]) == 96
    assert witness["source_sha256"] == SOURCE and witness["native_sha256"] == ELF
    assert witness["script_sha256"] == files["audit/clamp_independent_witness_v3.py"]["sha256"] == AUDIT_SCRIPT
    assert witness["native_executed"] is True and witness["pytorch_executed"] is True
    assert witness["full_pytorch_rewrite_complete"] is False
    assert len(witness["oracle_checks"]) == 11 and all(v is True for v in witness["oracle_checks"].values())

    jobs = selected["metadata/terminal-jobs.json"]
    assert jobs["transport_fields_omitted"] == ["launch_nonce"]
    for name, expected_exit in (("v1", 1), ("v2", 1), ("v3", 0), ("audit-v3", 0)):
        job = jobs[name]
        assert "launch_nonce" not in job
        assert job["exit_code"] == expected_exit
        assert job["state"] == ("succeeded" if expected_exit == 0 else "failed")
        assert job["timed_out"] is False and job["output_complete"] is True and job["output_durable"] is True
        assert all(v is True for v in job["log_synced"].values())
        assert all(v is False for v in job["log_truncated"].values())

    for group in manifest["raw_groups"]:
        rows = [row for row in files.values() if row["group"] == group["path"]]
        group_dirs = {name for name in dirs if name == group["path"] or name.startswith(group["path"] + "/")}
        assert len(rows) == group["files"] and sum(row["bytes"] for row in rows) == group["bytes"]
        assert len(group_dirs) == group["directories"]
        if original_root is not None:
            source = original_root / group["path"]
            assert source.is_dir() and not source.is_symlink()
            raw_files, raw_dirs = set(), {group["path"]}
            for path in source.rglob("*"):
                assert not path.is_symlink(), path
                relative = str(path.relative_to(original_root))
                if path.is_dir():
                    raw_dirs.add(relative)
                else:
                    assert stat.S_ISREG(path.lstat().st_mode), path
                    raw_files.add(relative)
                    row = files[relative]
                    assert path.stat().st_size == row["bytes"] and sha(path) == row["sha256"], relative
            assert raw_files == {row["path"] for row in rows} and raw_dirs == group_dirs
    receipt = json.loads((directory / "receipt.json").read_text())
    assert receipt["archive_index_sha256"] == sha(directory / "archive.json")
    assert receipt["archive_sha256"] == index["archive_sha256"]
    assert receipt["file_manifest_sha256"] == index["manifest"]["sha256"]
    assert receipt["recorded_qualification_status"] == "PASS"
    return {
        "schema": "heptatorch-clamp-native-evidence-verification-v1",
        "status": "PASS", "verification_kind": "offline_archive_byte_and_record_consistency",
        "archive_sha256": index["archive_sha256"], "manifest_sha256": index["manifest"]["sha256"],
        "archive_index_sha256": sha(directory / "archive.json"),
        "verifier_sha256": sha(Path(__file__)),
        "files_verified": len(files), "directories_verified": len(dirs),
        "uncompressed_file_bytes": index["file_bytes"], "compressed_bytes": compressed_bytes,
        "parts_verified": len(index["parts"]),
        "all_archive_members_read_and_hashed": True,
        "xz_stream_eof_checksum_verified": True,
        "uncompressed_tar_bytes": tar_bytes,
        "uncompressed_tar_sha256": tar_hash.hexdigest(),
        "cold_build_unit_source_and_object_pins_verified": 34,
        "expected_frame_index_links_verified": len(expected_paths),
        "expected_frame_file_bytes_verified": expected_byte_count,
        "complete_original_raw_directories_compared": original_root is not None,
        "historical_failures_preserved": 4, "ci_watched_inputs_verified": len(ci["source_inputs"]),
        "qualification_input_pins_verified": len(q["input_pins"]),
        "original_readme_verified": True,
        "recorded_source_sha256": SOURCE, "recorded_native_sha256": ELF,
        "recorded_cases": 852, "recorded_backward_cases": 622,
        "recorded_independent_cases": 176, "recorded_retained_gradient_cases": 96,
        "native_execution_performed_by_verifier": False,
        "pytorch_execution_performed_by_verifier": False,
        "canonical_credit": False, "full_pytorch_rewrite_complete": False,
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--original-root", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = verify(args.directory, args.original_root.resolve() if args.original_root else None)
    text = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        with args.output.open("x") as stream:
            stream.write(text)
    print(text, end="")

if __name__ == "__main__":
    main()
