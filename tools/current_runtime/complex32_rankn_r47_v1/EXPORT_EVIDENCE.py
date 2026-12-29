#!/usr/bin/env python3
"""Freeze the C32 rank-N increment with its first failures and final controls.

The complete source110 snapshot and generated executable are packaged separately.
This archive retains complete observation, Owner, replay, structural proof,
original control, and completed durable-job records; no generated object files.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import stat
import tarfile
import time


DIRECTORIES = [
    "rankn-package-v1", "rankn-package-v2", "rankn-package-v3", "rankn-package-v4", "rankn-package-v5",
    "rankn-model-controls-v1", "rankn-release-model-controls-v1", "rankn-distinct-controls-v1",
    "native-highrank804-canonical-v1", "native-highrank6-canonical-v2", "highrank-entry-stages-v1",
    "native-highrank6-canonical-v3", "native-highrank6-matching-v3",
    "native-highrank6-canonical-v4", "native-highrank6-matching-v4",
    "native-highrank6-canonical-v6", "native-highrank6-matching-v6",
    "model-rankn804-v1", "model-rankn804-v2", "model-rankn805-release-v1", "model-rankn805-release-v2",
    "model-original792-rankn-v1", "native-original24-canonical-rankn-v1",
    "native-original24-matching-rankn-v1", "distinct-native-rankn-v1",
]


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    a = p.parse_args()
    base, out = a.base.absolute(), a.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()

    def row(path):
        return {"path": str(path), **pin(path.read_bytes())}

    source_index = row(base / "source-v10/STATIC_SOURCE_INDEX.json")
    assert source_index["sha256"] == "722a9dc622e9ff899b341a3eb8282f5289098999566f7b772f4bd96560351af9"
    ix = json.loads(Path(source_index["path"]).read_bytes())
    source_report = json.loads((base / "source-v10/REPORT.json").read_bytes())
    cold = json.loads((base / "cold-v6/build.json").read_bytes())
    native = row(base / "cold-v6/heptatorch")
    assert native["sha256"] == "1619ec85f8504dce6b6df1f3502b97d9c32be35f20e523793321c041ef2dc82f"
    assert cold["native_sha256"] == native["sha256"] and cold["status"] == "PASS_NATIVE_BUILD_ONLY"
    assert len(cold["processes"]) == 65 and all(x["exit_code"] == 0 for x in cold["processes"])
    native_controls = {}
    for selection, label in (("highrank6", "native-highrank6-{}-v6"),
                             ("original24", "native-original24-{}-rankn-v1")):
        native_controls[selection] = {}
        for role in ("canonical", "matching"):
            report_path = base / label.format(role) / "REPORT.json"
            value = json.loads(report_path.read_bytes())
            assert value["status"] == "PASS_ORIGINAL_DIAGNOSTIC_CASES" and value["mismatched"] == 0
            assert value["source_index"] == source_index and value["native"] == native
            summaries = []
            for batch in value["batches"]:
                assert batch["status"] == "PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"
                assert batch["owner_summary"]["all_eight_tables_checked"]
                assert batch["owner_summary"]["only_descriptor_pages_remain"]
                assert batch["replay"]["all_wire_bytes_equal"]
                assert all(r["equal"] for r in batch["replay"]["owner"]["records"])
                assert batch["native_terminal"]["exit_code"] == 0
                summaries.append({"status": batch["status"], "frames": batch["replay"]["frames"],
                                  "owner_reads": batch["owner_summary"]["full_owner_reads"],
                                  "all_eight_tables_checked": True, "only_descriptor_pages_remain": True,
                                  "all_wire_bytes_equal": True, "all_complete_owner_snapshots_equal": True})
            native_controls[selection][role] = {"report": row(report_path), "case_ids": value["case_ids"],
                                               **{k: value[k] for k in ("status", "observed", "matched", "mismatched")},
                                               "batches": summaries}
    model_path = base / "model-original792-rankn-v1/REPORT.json"
    model = json.loads(model_path.read_bytes())
    assert model["status"] == "PASS_CURRENT_HIA_ORIGINAL_CASE792_OWNER_MODEL"
    distinct_path = base / "distinct-native-rankn-v1/REPORT.json"
    distinct = json.loads(distinct_path.read_bytes())
    assert distinct["status"] == "PASS_DIAGNOSTIC_EXECUTION_ONLY"
    assert distinct["counts"] == {"backward_result_matches": 12, "backward_steps": 12, "cases": 4,
                                   "forward_snapshot_matches": 4, "gradient_snapshot_matches": 12,
                                   "input_output_seed_unchanged": 12}
    results = {"schema": "r47.complex32-rankn.native-increment.v1",
               "status": "PASS_SCOPED_NATIVE30_BOTH_CLIENTS_AND_DISTINCT_CONTROLS",
               "source_index": source_index, "native": native, "cold_report": row(base / "cold-v6/build.json"),
               "source_census": {k: ix[k] for k in ("functions", "blocks", "instructions", "external_calls", "limits")},
               "source_counts": {k: len(ix[k]) for k in ("source82", "client14", "canonical_client14")},
               "maximum_ssa_slot": source_report["maximum_ssa_slot"],
               "all_original_structure_bodies": 8950, "native_build_processes": 65,
               "native_image_headroom_bytes": ix["limits"]["image_bytes"] - native["bytes"],
               "changed_native_functions": source_report["changed_native_functions"],
               "structural_report": row(base / "source-v10/REPORT.json"),
               "complete_structure_proof": source_report["structure_proof"],
               "whole_routes_inverse": source_report["whole_routes_inverse"],
               "native_controls": native_controls,
               "original792_model": {"report": row(model_path), "counts": model["counts"], "native_executed": False},
               "distinct_layout_controls": {"report": row(distinct_path), "counts": distinct["counts"],
                                             "Owner_capture_replay_executed": False, "original3043_member": False},
               "release_diagnostic": {"before": row(base / "model-rankn805-release-v1/REPORT.json"),
                                      "after": row(base / "model-rankn805-release-v2/REPORT.json"),
                                      "captured_tail_commands": 29, "before_error": 9, "after_error": 0,
                                      "native_executed": False},
               "first_failures_preserved": ["source-v5 original804 TypeError", "source-v6 original804-809 NativeError7",
                   "source-v7 original804-805 backward and release NativeError9",
                   "source-v8 original805 saved_dims NativeError7, missing warnings, release NativeError9"],
               "unqualified_compiled_intermediate": "source-v9/cold-v5",
               "full_source257_qualification": False, "full_original3043_qualification": False,
               "full_SOURCE_admission": None, "whole_project_closure": False,
               "integer_cast_and_query_optimization_composed": False}
    with (out / "ACTUAL_RESULTS.json").open("xb") as stream:
        stream.write(enc(results))

    members = {}
    def add(name, path):
        assert name not in members and not Path(name).is_absolute() and ".." not in Path(name).parts
        assert path.is_file() and not path.is_symlink() and stat.S_ISREG(path.stat().st_mode)
        members[name] = path
    for directory in DIRECTORIES:
        root = base / directory
        assert root.is_dir(), str(root)
        for path in sorted(root.rglob("*")):
            if path.is_file():
                add("artifacts/" + str(path.relative_to(base)), path)
    for directory in ("source-v6", "source-v7", "source-v8", "source-v9", "source-v10"):
        for path in sorted((base / directory).iterdir()):
            if path.is_file():
                add("artifacts/" + str(path.relative_to(base)), path)
    for directory in ("cold-v3", "cold-v4", "cold-v5", "cold-v6"):
        root = base / directory
        add("artifacts/" + directory + "/build.json", root / "build.json")
        for path in sorted(root.rglob("*.log")):
            add("artifacts/" + str(path.relative_to(base)), path)
    for path in sorted(base.glob("*REQUEST.json")):
        if "HIGHRANK" in path.name or "RANKN" in path.name:
            add("requests/" + path.name, path)
    for directory, name in (("package", "NATIVE_CASES.py"), ("package", "MODEL_CURRENT.py"),
                            ("routes-package-v2", "COMPLETE_ROUTES.py")):
        add("controllers/" + name, base / directory / name)
    for path in sorted((base / "distinct-controls-v1").iterdir()):
        if path.is_file():
            add("original-controls/distinct/" + path.name, path)
    authority_missing_stdin = {}
    job_root = Path("/home/qq/.local/state/hepta-runtime-mac-worker/jobs")
    for root in sorted(job_root.iterdir()):
        if not (root / "request.json").is_file() or not (root / "exit.witness.json").is_file():
            continue
        request_raw = (root / "request.json").read_bytes()
        request = json.loads(request_raw)
        if str(base) not in request_raw.decode() or not any(t in request_raw.decode() for t in ("rankn", "HIGHRANK", "highrank")):
            continue
        for name in ("request.json", "stdout.log", "stderr.log", "exit.json", "exit.witness.json", "launch.json", "started.json", "child.json"):
            add("authority/" + root.name + "/" + name, root / name)
        if (root / "stdin.bin").is_file():
            add("authority/" + root.name + "/stdin.bin", root / "stdin.bin")
        else:
            assert request.get("stdin_path") is None
            authority_missing_stdin[root.name] = {"stdin_file_present": False, "request_stdin_path": None}
    q = json.loads((base / "NATIVE_HIGHRANK6_CANONICAL_V6_REQUEST.json").read_bytes())
    controls = {name: q[name] for name in ("original_controller", "fixed_reference_controller", "strict_comparer", "common", "plan", "reference")}
    controls.update({"owner_" + k: v for k, v in q["owner_dependencies"].items()})
    controls["reference_observations"] = json.loads(Path(q["reference"]["path"]).read_bytes())["observations"]
    for name, entry in controls.items():
        path = Path(entry["path"])
        assert pin(path.read_bytes()) == {k: entry[k] for k in ("bytes", "sha256")}
        add("original-controls/" + name + "/" + path.name, path)
    model_controls = json.loads((base / "MODEL_RANKN_ORIGINAL792_V1_REQUEST.json").read_bytes())["original_controls"]
    for path in sorted(Path(model_controls["path"]).parent.iterdir()):
        if path.is_file():
            add("original-controls/model-v6/" + path.name, path)
    guard_root = Path("/home/qq/HeptaTorch-work/r47-complex32-original-owner-model-numeric-v1/physical-structure-controls-v1")
    for name in ("NATIVE_SSA_CAPACITY_GUARD.py", "SSA_CHECK.original.py", "SSA_DECLARATION_UNIQUENESS.py", "SSA_PROFILE.json", "CFG_EQUIVALENCE.py", "SPEC.original.json"):
        add("original-controls/structure/" + name, guard_root / name)
    add("ACTUAL_RESULTS.json", out / "ACTUAL_RESULTS.json")
    index = {"schema": "r47.complex32-rankn.source-v10-evidence.v1", "source_index": source_index,
             "native": native, "source110_packaged_separately": True, "generated_binaries_included": False,
             "full_SOURCE_admission": None, "full_original3043_qualification": False,
             "authority_missing_stdin": authority_missing_stdin, "files": {}}
    archive = out / "EVIDENCE.tar.xz"
    with archive.open("xb") as raw_file:
        with tarfile.open(fileobj=raw_file, mode="w:xz", preset=1) as tar:
            for name, path in sorted(members.items()):
                before = path.stat()
                raw = path.read_bytes()
                after = path.stat()
                assert (before.st_ino, before.st_size, before.st_mtime_ns) == (after.st_ino, after.st_size, after.st_mtime_ns)
                index["files"][name] = {"original_path": str(path), **pin(raw)}
                info = tarfile.TarInfo(name)
                info.size, info.mode, info.mtime = len(raw), 0o644, 0
                tar.addfile(info, io.BytesIO(raw))
    index_path = out / "EVIDENCE_INDEX.json"
    with index_path.open("xb") as stream:
        stream.write(enc(index))
    report = {"status": "PASS_FROZEN_C32_RANKN_EVIDENCE_ARCHIVE", "archive": row(archive), "index": row(index_path),
              "actual_results": row(out / "ACTUAL_RESULTS.json"), "files": len(members),
              "decoded_bytes": sum(v["bytes"] for v in index["files"].values()),
              "source_index": source_index, "native": native, "elapsed_seconds": time.monotonic() - started}
    with (out / "REPORT.json").open("xb") as stream:
        stream.write(enc(report))
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
