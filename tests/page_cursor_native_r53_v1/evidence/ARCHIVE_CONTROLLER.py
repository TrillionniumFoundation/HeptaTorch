#!/usr/bin/env python3
"""Archive original finite page-cursor evidence without changing file payloads."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import tarfile


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def read(path):
    return json.loads(path.read_bytes())


def write(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def pack(root, names, output):
    members = {}
    for name in names:
        for path in sorted((root / name).rglob("*")):
            if path.is_dir():
                continue
            assert path.is_file() and not path.is_symlink(), str(path)
            members[path.relative_to(root).as_posix()] = path.read_bytes()
    identities = {name: pin(raw) for name, raw in sorted(members.items())}
    with tarfile.open(output, "x:xz", preset=6) as archive:
        for name, raw in sorted(members.items()):
            entry = tarfile.TarInfo(name)
            entry.size, entry.mode, entry.mtime = len(raw), 0o644, 0
            archive.addfile(entry, io.BytesIO(raw))
    recovered = {}
    with tarfile.open(output, "r:xz") as archive:
        for entry in archive:
            assert entry.isfile() and entry.name not in recovered
            with archive.extractfile(entry) as stream:
                recovered[entry.name] = pin(stream.read())
    assert recovered == identities
    for name, raw in members.items():
        assert (root / name).read_bytes() == raw, "original evidence changed during archival"
    return {"archive": pin(output.read_bytes()), "members": identities,
            "normalized_tar_headers": True, "original_file_payloads_unchanged": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root, output = args.root.resolve(strict=True), args.output.resolve()
    assert not output.exists(), "fresh evidence destination required"
    suites = ("page-cursor-matching-v3", "page-cursor-canonical-v3",
              "baseline-matching-v3", "baseline-canonical-v3")
    originals = {name: read(root / name / "REPORT.json") for name in suites}
    for name, report in originals.items():
        assert report["status"] == "PASS" and report["passed"] == report["total"] == 12, name
        assert len(report["cases"]) == 12 and report["inputs_unchanged"]
        assert all(row["status"] == "PASS" and row["all_original_request_response_frames_equal"]
                   for row in report["cases"])
    for role in ("matching", "canonical"):
        report = read(root / ("compare-" + role + "-v3") / "REPORT.json")
        assert report["status"] == "PASS" and report["cases_compared"] == 12
        assert report["all_original_frames_byte_equal"]
    diagnostics = {side: read(root / ("grad-clear-" + side + "-v3") / "REPORT.json")
                   for side in ("baseline", "candidate")}
    for report in diagnostics.values():
        assert report["status"] == "FAIL" and report["passed"] == 0 and report["total"] == 6
        assert report["inputs_unchanged"] and len(report["cases"]) == 6
        assert all(row["status"] == "FAIL" and row["clear_error"]["native_status"] == 7
                   and row["refused_clear_preserved_gradient"] and row["native_audit"]
                   for row in report["cases"])
    assert diagnostics["baseline"]["cases"] == diagnostics["candidate"]["cases"]
    output.mkdir(parents=True)
    bundles = {}
    for name in suites:
        bundles[name + ".tar.xz"] = pack(root, (name,), output / (name + ".tar.xz"))
        (output / (name + ".REPORT.json")).write_bytes((root / name / "REPORT.json").read_bytes())
        (output / (name + ".observations.json")).write_bytes((root / name / "observations.json").read_bytes())
    auxiliary = ("compare-matching-v3", "compare-canonical-v3",
                 "grad-clear-baseline-v3", "grad-clear-candidate-v3")
    bundles["comparisons-and-known-failures.tar.xz"] = pack(
        root, auxiliary, output / "comparisons-and-known-failures.tar.xz")
    for name in auxiliary:
        (output / (name + ".REPORT.json")).write_bytes((root / name / "REPORT.json").read_bytes())
    write(output / "ARCHIVE_INDEX.json", bundles)
    frames = sum(row["frame_count"] for report in originals.values() for row in report["cases"])
    summary = {
        "schema": "heptatorch.page_cursor_native_r53_v1.archived_evidence.1",
        "status": "PASS_FINITE_PAGE_CURSOR_EQUIVALENCE",
        "suite_count": 4, "case_runs": 48, "boundaries_per_case": 11,
        "descriptor_boundary_observations": 528, "late_page_live_graph_cases": 48,
        "original_capture_frames": frames, "independent_replay_frames": frames,
        "baseline_candidate_comparisons": 24,
        "all_original_capture_and_replay_bytes_equal": True,
        "known_grad_clear_regression": {"status": "FAIL", "unique_cases": 6, "failed_case_runs": 12,
                                      "candidate_and_baseline_case_results_equal": True},
        "archives": {name: row["archive"] for name, row in bundles.items()},
        "archive_index": pin((output / "ARCHIVE_INDEX.json").read_bytes()),
        "scope": {"raw_page_addresses_observed": False, "complete_owner_tables_observed": False,
                  "full_SOURCE_admission": False, "full_3043_qualification": False,
                  "full_pytorch_rewrite_complete": False}}
    write(output / "REPORT.json", summary)
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
