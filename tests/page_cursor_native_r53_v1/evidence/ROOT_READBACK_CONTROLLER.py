#!/usr/bin/env python3
"""Independently re-read the complete frozen finite page-cursor records."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tarfile


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def read(path):
    return json.loads(path.read_bytes())


def module(path):
    spec = importlib.util.spec_from_file_location("page_root_frozen", path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    repo, work = args.repo.resolve(strict=True), args.work.resolve()
    assert not work.exists() and not args.output.exists()
    work.mkdir(parents=True)
    test = repo / "tests/page_cursor_native_r53_v1"
    evidence = test / "evidence"
    tool = repo / "tools/current_runtime/page_cursor_portable_r53_v1/evidence"
    index = read(evidence / "ARCHIVE_INDEX.json")
    raw_files = raw_bytes = 0
    for archive_name, record in index.items():
        archive_path = evidence / archive_name
        assert pin(archive_path.read_bytes()) == record["archive"]
        actual = {}
        with tarfile.open(archive_path, "r:xz") as archive:
            for entry in archive:
                relative = Path(entry.name)
                assert entry.isfile() and not relative.is_absolute() and ".." not in relative.parts
                assert entry.name not in actual
                raw = archive.extractfile(entry).read()
                actual[entry.name] = pin(raw)
                destination = work / relative
                assert not destination.exists()
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(raw)
                raw_files += 1
                raw_bytes += len(raw)
        assert actual == record["members"]
    runner = module(test / "run.py")
    assert pin((test / "run.py").read_bytes())["sha256"] == "a42abb0ead7f798b184256648e7d25f405ea5c2166143b533d1af58188a26f3d"
    counts = []
    for name in ("baseline-matching-v3", "baseline-canonical-v3", "page-cursor-matching-v3", "page-cursor-canonical-v3"):
        directory = work / name
        report = read(directory / "REPORT.json")
        assert report["status"] == "PASS" and report["passed"] == report["total"] == 12
        assert report["inputs_unchanged"] and len(report["cases"]) == 12
        assert (directory / "CONTROLLER.py").read_bytes() == (test / "run.py").read_bytes()
        assert read(directory / "plan.json")["cases"] == [runner.case_id(case) for case in runner.CASES]
        capture_frames = replay_frames = 0
        for case in report["cases"]:
            assert case["status"] == "PASS" and case["all_original_request_response_frames_equal"]
            capture = runner.frames(directory / case["case"] / "capture", report["native"])
            replay = runner.frames(directory / case["case"] / "replay", report["native"])
            assert capture == replay and capture["frame_count"] == case["frame_count"]
            capture_frames += capture["frame_count"]
            replay_frames += replay["frame_count"]
        counts.append({"suite": name, "cases": 12, "capture_frames": capture_frames, "replay_frames": replay_frames})
    for role in ("matching", "canonical"):
        command = [sys.executable, "-I", "-S", "-B", str(test / "compare.py"),
                   "--baseline", str(work / ("baseline-" + role + "-v3")),
                   "--candidate", str(work / ("page-cursor-" + role + "-v3")),
                   "--output", str(work / ("root-compare-" + role))]
        process = subprocess.run(command, capture_output=True)
        assert process.returncode == 0 and process.stderr == b"", process.stdout
    expected_limits = {"source_bytes":1048576,"object_bytes":1048576,"functions":256,"blocks":2560,
                       "blocks_per_function":256,"instructions":8192,"parameters":16,"results":3,
                       "objects":64,"link_bytes":33554432,"image_bytes":16777216,
                       "stack_path_bytes":8384512,"stack_bytes":8388608,"stack_reserve_bytes":4096}
    for name in ("COLD_BUILD.json", "BASELINE_COLD_BUILD.json"):
        build = read(tool / name)
        assert build["status"] == "PASS_NATIVE_BUILD_ONLY" and not build["objects_reused"]
        assert build["limits"] == expected_limits and build["all_inputs_unchanged"]
        assert build["units_planned"] == len(build["units"]) == 64 and len(build["processes"]) == 65
        assert build["link_exit"] == 0 and build["native_bytes"] <= expected_limits["image_bytes"]
        for process in build["processes"]:
            assert process["started"] and process["exit_code"] == 0
            assert process["stdout_EOF"] and process["stderr_EOF"] and process["stderr_bytes"] == 0
        for unit in build["units"]:
            assert unit["compiler_exit"] == 0 and unit["compiler_stderr_bytes"] == 0
            assert unit["instructions"] <= 8192 and unit["object_bytes"] <= 1048576
    failures = [read(work / ("grad-clear-" + side + "-v3") / "REPORT.json") for side in ("baseline", "candidate")]
    assert failures[0]["cases"] == failures[1]["cases"]
    for failure in failures:
        assert failure["status"] == "FAIL" and failure["passed"] == 0 and failure["total"] == 6
        for case in failure["cases"]:
            assert case["status"] == "FAIL" and case["clear_error"]["native_status"] == 7
            assert case["refused_clear_preserved_gradient"] and case["native_audit"]
    result = {"schema":"heptatorch.page-cursor.root-readback.r53.v1", "status":"PASS_COMPLETE_FINITE_READBACK",
              "archive_count":len(index), "raw_files":raw_files, "raw_bytes":raw_bytes,
              "suites":counts, "case_runs":48, "compiler_and_linker_processes":130,
              "capture_frames":sum(row["capture_frames"] for row in counts),
              "replay_frames":sum(row["replay_frames"] for row in counts),
              "all_archive_members_rehashed":True,"all_frames_rechecked":True,
              "original_limits":expected_limits,"known_grad_clear_failed_runs_preserved":12,
              "full_pytorch_rewrite_complete":False}
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True)+"\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
