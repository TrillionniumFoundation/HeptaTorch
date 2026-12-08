#!/usr/bin/env python3
"""Verify the complete archived evidence using only Python's standard library.

No Torch import, HIA compiler, native executable, or remote path is needed.
--original-root additionally checks all declared original raw directories byte for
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

SOURCE = "e8ec376f7804e9dee3cc52645394cc5f57b101ab2f11c7847559454526255a8b"
ELF = "7299ce7531770de2691de7aa40212994daa02af86f1c9d02cb51af0bed70602d"
PREDECESSOR_SOURCE = "04fbb49dc6502aa1ff217c8e91d48fdefb293b7b5330e1975045f1ca1058a9bb"
PREDECESSOR_ELF = "d7ef73c6150ede03d70831d449b1cc63a38f87bd7ce437166d891c8ec376fd9b"
AUDIT_SCRIPT = "c242dd410415e24d0020cb963afc1c39892c078e2a8b7a89ee2bc3bea0cd601e"
ORIGINAL_DESIGN = "5274a4687267ad72e87acfec539952edc9da9fea48c68639609a3fb518f4a1e8"
COMPONENT = "tools/current_runtime/parameterized_hardtanh_f32"
CASES = {
    "cases": 3160,
    "view_backward_cases": 564,
    "direct_leaf_cases": 2176,
    "backward_cases": 1784,
    "backward_attempts": 1828,
    "forward_refusals": 288,
    "backward_refusals": 44,
    "retained_view_gradient_cases": 564,
    "bound_direct_cases": 1440,
    "delayed_view_cases": 16,
    "bound_pairs": 40,
    "geometry_count": 101,
    "resource_controls": 8,
    "predecessor_refusals": 8
}
CONTROLS = {
    "preserved-round-opcode27": 4,
    "preserved-leaky-selector65537": 2,
    "preserved-fixed-activations": 4,
    "request-local-parameter-words": 2,
    "forward-error-atomic-rollback": 4,
    "backward-error-atomic-recovery": 2,
    "saved-version": 4,
    "retained-input-and-strided-seeds": 4,
    "fanout-owned-contributions": 1,
    "composed-and-mutated-output": 2,
    "unsupported-dtype": 20,
    "noncanonical-operation-word": 4,
    "stale-handle": 4,
    "actual-allocation-refusal": 8,
    "predecessor-refusal": 8,
    "predecessor-terminal": 1
}
SELECT = {
    "parameterized-hard-bounds-probe-v1/report.json",
    "parameterized-hard-build-v1/first/native/build.json",
    "parameterized-hard-smoke-v1/report.json",
    "parameterized-hard-ci-v1/ci.json", "parameterized-hard-ci-v1/source-controls.json",
    "parameterized-hard-ci-v1/qualification/report.json",
    "parameterized-hard-ci-v1/qualification/cases.json",
    "parameterized-hard-ci-v1/qualification/expected/index.json",
    "parameterized-hard-ci-v1/first/native/build.json",
    "parameterized-hard-ci-v1/second/native/build.json",
    "parameterized-hard-ci-v1/predecessor/native/build.json",
    "audit/clamp-independent-witness-on927-v1/report.json",
    "audit/parameterized-hardtanh-independent-witness-v1/report.json",
    "audit/parameterized-hardtanh-independent-witness-v1/expected/index.json",
    "metadata/terminal-jobs.json", "metadata/source-files.json", "metadata/qualification-summary.json",
}
RAW_GROUPS = tuple([
    "parameterized-hard-bounds-probe-v1",
    "parameterized-hard-build-v1",
    "parameterized-hard-smoke-v1",
    "parameterized-hard-ci-v1",
    "audit/clamp-independent-witness-on927-v1",
    "audit/clamp-independent-witness-on927-v1-meta",
    "audit/parameterized-hardtanh-independent-witness-v1",
    "audit/parameterized-hardtanh-independent-witness-v1-meta"
])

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
    assert index["schema"] == "heptatorch-parameterized-hardtanh-native-archive-v1"
    assert index["part_limit_bytes"] == 8 * 1024 * 1024
    assert index["manifest"]["path"] == "manifest.json"
    assert sha(directory / "manifest.json") == index["manifest"]["sha256"]
    for name, expected in index["tools"].items():
        assert name in ("package_archive.py", "verify_archive.py")
        assert sha(directory / name) == expected, ("tool bytes changed", name)
    assert set(index["tools"]) == {"package_archive.py", "verify_archive.py"}
    manifest = json.loads((directory / "manifest.json").read_text())
    assert manifest["schema"] == "heptatorch-parameterized-hardtanh-native-file-manifest-v1"
    assert manifest["source_sha256"] == SOURCE and manifest["native_sha256"] == ELF
    assert manifest["raw_directories_complete"] is True
    assert manifest["all_declared_raw_runs_preserved"] is True
    assert manifest["symlinks_or_special_files_allowed"] is False
    files = {safe_name(row["path"]): row for row in manifest["files"]}
    dirs = {safe_name(row["path"]): row for row in manifest["directories"]}
    assert len(files) == len(manifest["files"]) == index["file_count"] == manifest["file_count"]
    assert len(dirs) == len(manifest["directories"]) == index["directory_count"]
    assert not (set(files) & set(dirs))
    assert sum(row["bytes"] for row in files.values()) == index["file_bytes"] == manifest["file_bytes"]
    assert manifest["pinned_transitive_input_count"] == 284
    assert manifest["snapshotted_input_count"] == 294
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
                            cap = (32 if name == "parameterized-hard-ci-v1/qualification/cases.json" else 16) * 1024 * 1024
                            assert count <= cap
                            capture.extend(chunk)
                assert count == row["bytes"] and h.hexdigest() == row["sha256"], name
                if capture is not None:
                    selected[name] = json.loads(capture)
                seen_files.add(name)
    assert seen_files == set(files) and seen_dirs == set(dirs)
    assert set(selected) == SELECT

    ci = selected["parameterized-hard-ci-v1/ci.json"]
    q = selected["parameterized-hard-ci-v1/qualification/report.json"]
    controls = selected["parameterized-hard-ci-v1/source-controls.json"]
    assert ci["status"] == q["status"] == "PASS"
    assert controls["status"] == "PASS_SOURCE_CONTROLS_ONLY"
    assert ci["functions"] == 927 and ci["native_objects"] == 17
    assert {key: q[key] for key in CASES} == CASES
    assert ci["cases"] == 3160 and ci["backward_cases"] == 1784
    assert ci["controls"] == q["control_counts"] == CONTROLS
    assert sum(CONTROLS.values()) == len(q["controls"]) == 74
    assert controls["controls"] == 83 and controls["native_execution_performed"] is False
    assert ci["qualification_sha256"] == files["parameterized-hard-ci-v1/qualification/report.json"]["sha256"]
    for value in (ci, q):
        assert value["source_sha256"] == SOURCE and value["native_sha256"] == ELF
        assert value["canonical_credit"] is False and value["full_pytorch_rewrite_complete"] is False
    assert ci["two_cold_builds_identical"] is True and ci["inherited30_reexecuted"] is False
    assert q["native_executed"] is True and q["pytorch_executed"] is True
    assert q["all_inputs_unchanged"] is True
    assert len(q["oracle_checks"]) == 11 and all(value is True for value in q["oracle_checks"].values())
    assert q["kinds"] == [0, 1, 2, 3] and q["expected_frames"] == 8727 and q["elements"] == 59088
    assert q["source"]["whole_source_inverse_verified"] is True and q["source"]["functions"] == 927
    assert q["source"]["unchanged_predecessor_functions"] == 914
    assert q["source"]["saved_bound_offsets"] == [176, 184]
    assert len(q["source"]["changed_functions"]) == 5 and len(q["source"]["added_functions"]) == 8
    rows = selected["parameterized-hard-ci-v1/qualification/cases.json"]
    assert len(rows) == len({row["name"] for row in rows}) == 3160
    assert sum(row["forward_status"] == "REFUSED" for row in rows) == 288
    assert sum(row["backward_status"] == "REFUSED" for row in rows) == 44
    assert sum(row["backward_status"] == "PASS" for row in rows) == 1784
    assert sum(row["backward_status"] in ("PASS", "REFUSED") for row in rows) == 1828
    assert sum(row.get("retained_gradient") is not None for row in rows) == 564
    assert sum(row["elements"] for row in rows) == 59088
    assert all(row["input_unchanged"] is True for row in rows)
    for row in rows:
        counts = row["terminal_counts"]
        assert counts["valid_descriptors"] == 0
        assert all(counts["live_objects"][index] == 0 for index in (0, 2, 3, 6))

    expected_prefix = "parameterized-hard-ci-v1/qualification/"
    expected_index_name = expected_prefix + "expected/index.json"
    assert files[expected_index_name]["sha256"] == q["expected_index_sha256"]
    expected_frames = selected[expected_index_name]
    assert isinstance(expected_frames, list) and len(expected_frames) == q["expected_frames"] == 8727
    expected_paths, expected_byte_count = set(), 0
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
        for channel in ("stdout", "stderr"):
            name = "parameterized-hard-ci-v1/" + process["stage"] + "." + channel
            assert files[name]["sha256"] == process[channel + "_sha256"]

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
    design = "inputs/development/" + COMPONENT + "/DESIGN.md"
    assert files[design]["sha256"] == ORIGINAL_DESIGN
    publication = selected["metadata/source-files.json"]
    assert publication["source_sha256"] == SOURCE and publication["native_sha256"] == ELF
    assert len(publication["component_files"]) == 12
    assert publication["readme_written_after_ci"] is True and publication["source_files_frozen"] is True
    for row in publication["component_files"]:
        assert row["path"].startswith(original_prefix + "development/" + COMPONENT + "/")
        relative = row["path"].removeprefix(original_prefix)
        assert row["sha256"] in origins[relative]
        assert row["frozen_ci_input"] is (row["name"] != "README.md")
        if row["frozen_ci_input"]:
            assert ci["source_inputs"][row["path"]] == row["sha256"]
    summary = selected["metadata/qualification-summary.json"]
    assert summary["record_kind"] == "SUMMARY_OF_FULL_QUALIFICATION_REPORT"
    assert summary["full_report_sha256"] == files["parameterized-hard-ci-v1/qualification/report.json"]["sha256"]
    assert all(summary[key] == q[key] for key in CASES)
    assert summary["pinned_transitive_inputs"] == 284 and summary["qualification_input_pins"] == 291
    assert summary["ci_watched_inputs"] == 24

    first_objects, checked_unit_pins = {}, 0
    builds = [
        ("parameterized-hard-ci-v1/first/native/", SOURCE, ELF, 927),
        ("parameterized-hard-ci-v1/second/native/", SOURCE, ELF, 927),
        ("parameterized-hard-build-v1/first/native/", SOURCE, ELF, 927),
        ("parameterized-hard-ci-v1/predecessor/native/", PREDECESSOR_SOURCE, PREDECESSOR_ELF, 919),
    ]
    for prefix, source_hash, elf_hash, functions in builds:
        report = selected[prefix + "build.json"]
        assert report["status"] == "PASS_NATIVE_BUILD_ONLY"
        assert report["functions"] == report["complete_core_bodies_matched"] == functions
        assert report["units_planned"] == len(report["units"]) == 17
        assert report["objects_reused"] is False and report["all_inputs_unchanged"] is True
        assert report["runtime_qualified"] is False and report["result_executable_executed"] is False
        assert report["source_sha256"] == source_hash and report["native_sha256"] == elf_hash
        assert files[prefix + "runtime.hepta"]["sha256"] == source_hash
        assert files[prefix + "heptatorch"]["sha256"] == elf_hash
        unit_names = set()
        for unit in report["units"]:
            name = safe_name(unit["name"])
            assert "/" not in name and name not in unit_names
            unit_names.add(name)
            assert unit["compiler_exit"] == 0
            assert files[prefix + name + ".hepta"]["sha256"] == unit["source_sha256"]
            assert files[prefix + name + ".o"]["sha256"] == unit["object_sha256"]
            assert files[prefix + name + ".o"]["bytes"] == unit["object_bytes"]
            checked_unit_pins += 1
        assert len(unit_names) == 17
        objects = {name.removeprefix(prefix): row["sha256"] for name, row in files.items()
                   if name.startswith(prefix) and name.endswith(".o")}
        assert len(objects) == 17
        if prefix == "parameterized-hard-ci-v1/first/native/":
            first_objects = objects
        elif prefix in ("parameterized-hard-ci-v1/second/native/", "parameterized-hard-build-v1/first/native/"):
            assert objects == first_objects

    probe = selected["parameterized-hard-bounds-probe-v1/report.json"]
    assert probe["status"] == "OBSERVED_NOT_NATIVE_QUALIFICATION" and probe["native_executed"] is False
    assert probe["pytorch_executed"] is True and probe["bounds"] == 40
    assert probe["cases"] == len(probe["rows"]) == 720
    assert sum(row["forward_status"] == "ERROR" for row in probe["rows"]) == 144
    assert sum(row.get("backward_status") == "ERROR" for row in probe["rows"]) == 36
    assert probe["source_sha256"] == files["inputs/development/" + COMPONENT + "/probe_bounds.py"]["sha256"]
    assert len(probe["oracle_checks"]) == 11 and all(value is True for value in probe["oracle_checks"].values())
    smoke = selected["parameterized-hard-smoke-v1/report.json"]
    assert smoke["status"] == "PASS_NATIVE_SMOKE_ONLY" and smoke["full_qualification"] is False
    assert smoke["cases"] == len(smoke["rows"]) == 360
    assert sum(row["forward"] == "REFUSED" for row in smoke["rows"]) == 72
    assert sum(row.get("backward") == "REFUSED" for row in smoke["rows"]) == 18
    assert smoke["source"]["source_sha256"] == SOURCE and smoke["build"]["native_sha256"] == ELF
    assert len(smoke["oracle_checks"]) == 11 and all(value is True for value in smoke["oracle_checks"].values())

    witness = selected["audit/clamp-independent-witness-on927-v1/report.json"]
    assert witness["status"] == "PASS" and witness["cases"] == len(witness["rows"]) == 176
    assert witness["retained_gradient_cases"] == 96
    assert sum(row["retained_gradient_sha256"] is not None for row in witness["rows"]) == 96
    assert witness["source_sha256"] == SOURCE and witness["native_sha256"] == ELF
    assert witness["script_sha256"] == files["audit/clamp_independent_witness_v3.py"]["sha256"] == AUDIT_SCRIPT
    assert witness["native_executed"] is True and witness["pytorch_executed"] is True
    assert witness["full_pytorch_rewrite_complete"] is False
    assert len(witness["oracle_checks"]) == 11 and all(value is True for value in witness["oracle_checks"].values())

    parameter_witness = selected["audit/parameterized-hardtanh-independent-witness-v1/report.json"]
    assert parameter_witness["status"] == "PASS"
    assert parameter_witness["source_sha256"] == SOURCE and parameter_witness["native_sha256"] == ELF
    assert parameter_witness["cases"] == len(parameter_witness["rows"]) == 64
    assert parameter_witness["version_priority_cases"] == parameter_witness["backward_error_observations"] == 48
    assert parameter_witness["retained_lifetime_cases"] == 16 and parameter_witness["successful_backward_calls"] == 32
    assert parameter_witness["native_executed"] is True and parameter_witness["pytorch_executed"] is True
    assert parameter_witness["native_execution_performed"] is True
    assert parameter_witness["canonical_credit"] is False and parameter_witness["full_pytorch_rewrite_complete"] is False
    assert parameter_witness["script_sha256"] == files["audit/parameterized-hardtanh-independent-witness-v1.py"]["sha256"]
    assert parameter_witness["script_sha256"] == "2f16e4e653aefad576debe54a54fd472dbb098b903baf4f80cca2119588a8c64"
    assert parameter_witness["build_report_sha256"] == files["parameterized-hard-ci-v1/first/native/build.json"]["sha256"]
    assert len(parameter_witness["oracle_checks"]) == 11 and all(value is True for value in parameter_witness["oracle_checks"].values())
    priorities = [row for row in parameter_witness["rows"] if row["family"] == "saved-version-versus-delayed-overflow"]
    lifetimes = [row for row in parameter_witness["rows"] if row["family"] == "released-root-retained-view-parameter-lifetime"]
    assert len(priorities) == 48 and len(lifetimes) == 16
    assert all(row["owner_rollback_exact"] is True and
               row["native_backward_error_status"] == (6 if row["mutate_input"] else 1) for row in priorities)
    assert all(row["released_public_root"] is True and row["allocation_churn_pairs"] == 16 and
               len(row["backward_rounds"]) == 2 and
               all(round["saved_bounds"] == row["bounds"] for round in row["backward_rounds"]) for row in lifetimes)
    for row in parameter_witness["rows"]:
        assert row["terminal_counts"]["valid_descriptors"] == 0
        assert all(row["terminal_counts"]["live_objects"][index] == 0 for index in (0, 2, 3, 6))
    for absolute, wanted in parameter_witness["source_inputs"].items():
        assert absolute.startswith(original_prefix)
        relative = absolute.removeprefix(original_prefix)
        assert wanted in origins[relative], ("independent parameter input absent/changed", absolute)
    independent_prefix = "audit/parameterized-hardtanh-independent-witness-v1/"
    independent_index_name = independent_prefix + "expected/index.json"
    assert files[independent_index_name]["sha256"] == parameter_witness["expected_index_sha256"]
    independent_frames = selected[independent_index_name]
    assert len(independent_frames) == parameter_witness["expected_frames"] == 96
    independent_paths = set()
    for frame in independent_frames:
        relative = safe_name(frame["path"])
        assert relative.startswith("expected/") and relative != "expected/index.json"
        name = independent_prefix + relative
        assert name not in independent_paths
        independent_paths.add(name)
        assert files[name]["bytes"] == frame["bytes"] and files[name]["sha256"] == frame["sha256"]
    assert {name for name in files if name.startswith(independent_prefix + "expected/")} == independent_paths | {independent_index_name}

    jobs = selected["metadata/terminal-jobs.json"]
    assert jobs["transport_fields_omitted"] == ["launch_nonce"]
    for name in ("probe", "initial-build", "smoke", "ci", "inherited-witness", "parameter-witness"):
        job = jobs[name]
        assert "launch_nonce" not in job
        assert job["exit_code"] == 0 and job["state"] == "succeeded"
        assert job["timed_out"] is False and job["output_complete"] is True and job["output_durable"] is True
        assert job["terminal_publication_confirmed"] is True
        assert set(job["log_bytes"]) == {"stdout", "stderr"}
        assert all(value["seen"] == value["stored"] for value in job["log_bytes"].values())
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
                    assert stat.S_IMODE(path.stat().st_mode) == row["mode"], relative
            assert raw_files == {row["path"] for row in rows} and raw_dirs == group_dirs
            for name in raw_dirs:
                assert stat.S_IMODE((original_root / name).stat().st_mode) == dirs[name]["mode"], name
    receipt = json.loads((directory / "receipt.json").read_text())
    assert receipt["archive_index_sha256"] == sha(directory / "archive.json")
    assert receipt["archive_sha256"] == index["archive_sha256"]
    assert receipt["file_manifest_sha256"] == index["manifest"]["sha256"]
    assert receipt["recorded_qualification_status"] == "PASS"
    return {
        "schema": "heptatorch-parameterized-hardtanh-native-evidence-verification-v1",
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
        "independent_frame_index_links_verified": len(independent_paths),
        "expected_frame_file_bytes_verified": expected_byte_count,
        "complete_original_raw_directories_compared": original_root is not None,
        "failed_native_runs_recorded": 0, "ci_watched_inputs_verified": len(ci["source_inputs"]),
        "qualification_input_pins_verified": len(q["input_pins"]),
        "historical_design_and_final_readme_verified": True,
        "recorded_source_sha256": SOURCE, "recorded_native_sha256": ELF,
        "recorded_cases": 3160, "recorded_backward_cases": 1784,
        "recorded_inherited_independent_cases": 176, "recorded_inherited_retained_gradient_cases": 96,
        "recorded_parameter_independent_cases": parameter_witness["cases"],
        "all_archived_build_unit_source_and_object_pins_verified": checked_unit_pins,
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
