#!/usr/bin/env python3
"""Stream and join the exact independently executed common2748 CI artifact.

This reader validates retained artifacts and reports. It executes no native
program, compiler, PyTorch oracle, or historical numerical reader.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import zipfile
import zlib

ARCHIVE_BYTES = 20201531
ARCHIVE_SHA = "2a915d7a2355c2aa967102781dab3738ad23c0c54b099dc009335258d50c1e65"
SOURCE_SHA = "8b3ec3da3d283bb2c345883bef008b672e46deaec6b27680088067080399105e"
NATIVE_SHA = "1a34376f2de7ee4e82b014f92ee5102e96499d8b79ecd3b496023f5b9f5cfae3"
HEAD = "1009a90f5694c6ae9fcad8661a4d4ac6e712b978"
EMPTY = hashlib.sha256(b"").hexdigest()
STAGES = [
    "restore-parent2662", "restore-inputs2671", "restore-inputs2699",
    "read-official-wheel-download", "read-official-wheel-completely",
    "source-donor2553", "cold-common2671", "cold-common2678",
    "cold-common2699", "cold-common2711", "observe-entire-cold2711",
    "restore-typed2732-portable", "restore-complete-normal4-and-original-pure",
    "cold-combined2748", "typed2732-and2748-normal4-native",
    "create-fresh-oracle", "install-official-fixed-oracle",
    "capture-fresh-reference8", "probe8-native", "probe8-pure",
    "common2711-and2748-overlap8-native",
]
REPORTS = [
    "report.json", "completed-processes.json",
    "complete-parent-build-before.json", "complete-parent-build-after.json",
    "common2748-build/report.json", "common2748-build/native/build.json",
    "common2748-build/composed/composition.json",
    "native-comparison/typed-normal4/report.json",
    "native-comparison/f32-overlap8/report.json",
    "parent/fresh-reference8/report.json", "parent/probe8-native/report.json",
    "parent/probe8-pure/report.json",
    "processes/restore-complete-normal4-and-original-pure/runner.stdout",
    "processes/restore-complete-normal4-and-original-pure/runner.json",
]


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(path):
    h = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(262144), b""):
            h.update(block)
            size += len(block)
    return {"bytes": size, "sha256": h.hexdigest()}


def clean_flat(receipt):
    need(receipt["started"] is True and receipt["exit_code"] == 0,
         "process did not start and exit successfully")
    need(receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True,
         "process stream EOF missing")
    need(receipt["stderr_bytes"] == 0 and receipt["stderr_sha256"] == EMPTY,
         "nonempty process stderr")
    need(not receipt.get("timed_out", False), "process timed out")
    need(not receipt.get("forced_cleanup", False), "process required cleanup")
    need(not receipt.get("cleanup_errors", []), "process cleanup error")
    need(not receipt.get("running_descendants_after_cleanup", []),
         "process descendant survived")
    need(not receipt.get("terminated_process_groups", []),
         "process group required termination")


def verify(archive):
    original = identity(archive)
    need(original == {"bytes": ARCHIVE_BYTES, "sha256": ARCHIVE_SHA},
         "original artifact identity")
    members = {}
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            path = PurePosixPath(info.filename)
            need(not path.is_absolute() and ".." not in path.parts
                 and str(path) == info.filename.rstrip("/")
                 and "\\" not in info.filename, "noncanonical ZIP path")
            need(info.filename not in members, "duplicate ZIP member")
            need(not info.flag_bits & 1, "encrypted ZIP member")
            mode = info.external_attr >> 16
            need(not stat.S_ISLNK(mode), "symlink ZIP member")
            h = hashlib.sha256()
            crc = 0
            size = 0
            with z.open(info) as stream:
                for block in iter(lambda: stream.read(262144), b""):
                    h.update(block)
                    crc = zlib.crc32(block, crc)
                    size += len(block)
            need(size == info.file_size and crc & 0xffffffff == info.CRC,
                 "member bytes or CRC mismatch: " + info.filename)
            members[info.filename] = {"bytes": size, "sha256": h.hexdigest(),
                                      "crc32": f"{crc & 0xffffffff:08x}"}
        need(len(members) == 1308, "complete ZIP member count")
        need(sum(x["bytes"] for x in members.values()) == 109743993,
             "complete ZIP logical byte count")

        def j(path):
            return json.loads(z.read(path))

        def meta(path):
            return {k: members[path][k] for k in ("bytes", "sha256")}

        def flat_stream(path, row, key):
            need(meta(path) == {"bytes": row[key + "_bytes"],
                                "sha256": row[key + "_sha256"]},
                 "process stream identity: " + path)

        top = j("report.json")
        need(top["status"] ==
             "PASS_COMBINED2748_COLD_BUILD_AND_BOTH_PARENTS_NATIVE_REGRESSIONS",
             "top CI status")
        need(top["commit"] == HEAD and str(top["run_id"]) == "49971874207",
             "CI source commit and run")
        need(top["functions"] == 2748 and top["actual_cold_builds"] ==
             [2671, 2678, 2699, 2711, 2748], "cold build inventory")
        need(top["full_pytorch_rewrite_complete"] is False and
             top["complete_original_numeric_and_owner_predicates_modified"] is False,
             "qualification limits")
        for key in ("all_original_response_and_owner_bytes_equal",
                    "all_source_inputs_unchanged",
                    "common2711_and_combined_native_executed",
                    "typed2732_and_combined_native_executed"):
            need(top[key] is True, "missing original gate: " + key)
        processes = j("completed-processes.json")
        need(top["processes"] == processes, "top and completed process list")
        need([x["name"] for x in processes] == STAGES, "full original 21 stages")
        for row in processes:
            name, receipt = row["name"], row["receipt"]
            prefix = "processes/" + name + "/"
            need(receipt == j(prefix + "runner.json") == j(prefix + "process.json"),
                 "original stage receipt joins: " + name)
            request = j(prefix + "request.json")
            need(request["argv"] == receipt["argv"] and
                 request["timeout_seconds"] == receipt["timeout_seconds"],
                 "stage request and executed argv: " + name)
            clean_flat(receipt)
            flat_stream(prefix + "runner.stdout", receipt, "stdout")
            flat_stream(prefix + "runner.stderr", receipt, "stderr")

        need(z.read("complete-parent-build-before.json") ==
             z.read("complete-parent-build-after.json"), "entire parent admission changed")
        need(z.read("common2748-build/inputs-before.json") ==
             z.read("common2748-build/inputs-after.json"), "entire cold build inputs changed")
        source = {"bytes": 9020423, "sha256": SOURCE_SHA}
        native = {"bytes": 10432512, "sha256": NATIVE_SHA}
        for path in ("common2748-build/aggregate.hepta",
                     "common2748-build/composed/aggregate.hepta",
                     "common2748-build/native/runtime.hepta",
                     "common2748-build/partition/runtime.hepta"):
            need(meta(path) == source, "physical complete source: " + path)
        need(meta("common2748-build/native/heptatorch") == native,
             "physical native ELF")
        need(top["source"] == source and top["native"] == native, "top physical identity")
        outer = j("common2748-build/report.json")
        need(outer["status"] == "PASS_COLD_COMMON2711_TYPED_CLONE2748_BUILD_ONLY"
             and outer["units"] == 52 and outer["native_processes"] == 53
             and outer["functions"] == 2748 and outer["objects_reused"] is False
             and outer["all_inputs_unchanged"] is True, "complete cold build report")
        need(outer["source"] == source and outer["native"] == native, "outer physical identity")
        need(len(outer["processes"]) == 3, "complete outer build processes")
        for name, row in zip(("compose", "partition", "cold-native"), outer["processes"]):
            prefix = "common2748-build/processes/" + name + "/"
            need(row == j(prefix + "terminal.json"), "outer build terminal")
            need(row["argv"] == j(prefix + "request.json")["argv"], "outer build argv")
            need(row["exit_code"] == 0 and row["stdout_EOF"] is True
                 and row["stderr_EOF"] is True and row["timed_out"] is False,
                 "outer build process success")
            need(row["stderr"]["bytes"] == 0, "outer build stderr")
            for key in ("stdout", "stderr"):
                need(meta(prefix + key) == row[key], "outer build physical stream")

        build = j("common2748-build/native/build.json")
        partition = j("common2748-build/partition/manifest.json")
        need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["functions"] == 2748
             and build["units_planned"] == 52 and len(build["units"]) == 52
             and len(build["processes"]) == 53 and build["objects_reused"] is False
             and build["all_inputs_unchanged"] is True, "native build completeness")
        need(build["source_sha256"] == SOURCE_SHA and build["native_sha256"] == NATIVE_SHA
             and build["native_bytes"] == native["bytes"], "native source and ELF identity")
        need(build["runtime_qualified"] is False and build["full_pytorch_rewrite_complete"] is False,
             "native build does not grant full runtime qualification")
        need(meta("common2748-build/partition/manifest.json")["sha256"] ==
             build["manifest_sha256"], "partition manifest physical identity")
        need(len(partition["units"]) == 52, "all physical partition units")
        for unit, process, part in zip(build["units"], build["processes"][:-1], partition["units"]):
            name = unit["name"]
            need(process["name"] == part["name"] == name, "unit process and partition name")
            clean_flat(process)
            need(unit["compiler_exit"] == 0 and unit["compiler_stderr_bytes"] == 0,
                 "unit compiler terminal")
            src = meta("common2748-build/native/" + name + ".hepta")
            obj = meta("common2748-build/native/" + name + ".o")
            need(src == meta("common2748-build/partition/" + part["path"]),
                 "native and partition complete source")
            need(src["sha256"] == unit["source_sha256"] == part["sha256"], "unit source identity")
            need(src == {"bytes": process["input_bytes"], "sha256": process["input_sha256"]},
                 "actual compiler complete input")
            need(obj == {"bytes": unit["object_bytes"], "sha256": unit["object_sha256"]},
                 "actual compiler object")
            flat_stream("common2748-build/native/" + name + ".o", process, "stdout")
            flat_stream("common2748-build/native/" + name + ".stderr", process, "stderr")
        link = build["processes"][-1]
        need(link["name"] == "link" and build["link_exit"] == 0, "actual final linker")
        clean_flat(link)
        need(meta("common2748-build/native/link.request.bin") ==
             {"bytes": link["input_bytes"], "sha256": link["input_sha256"]},
             "full linker input physical identity")
        flat_stream("common2748-build/native/heptatorch", link, "stdout")
        flat_stream("common2748-build/native/link.stderr", link, "stderr")
        for name, key in (("stack-module-compiler", "compiler_sha256"),
                          ("stack-linker-session", "linker_sha256")):
            need(meta("common2748-build/native/toolchain/" + name)["sha256"] == build[key],
                 "physical toolchain image identity")

        def differential(kind, expected):
            base = "native-comparison/" + kind
            report = j(base + "/report.json")
            need(report["status"] == "PASS_ALL_ORIGINAL_FRAMES_AND_OWNERS_ON_PARENT_AND_COMBINED_ELFS",
                 "complete native differential status")
            for key, value in expected.items():
                need(report[key] == value, "exact differential count: " + key)
            need(report["binaries"]["candidate"] == native, "same cold candidate ELF")
            need(report["native_executed"] is True and
                 report["parent_qualification_assumed_without_execution"] is False and
                 report["full_pytorch_rewrite_complete"] is False, "differential qualification scope")
            results = report["results"]
            need(len(results) == expected["sessions_per_image"], "every original session")
            counts = {k: 0 for k in ("frames_per_image", "native_processes", "original_owner_witnesses")}
            owner_bytes = 0
            for row in results:
                name = PurePosixPath(row["source"]).name
                need(j(base + "/" + name + "/report.json") == row, "session report join")
                need(row["status"] == "PASS_COMPLETE_PARENT_AND_COMBINED_NATIVE_SESSION"
                     and row["parent_exit"] == 0 and row["candidate_exit"] == 0
                     and row["complete_stdout_stderr_EOF"] is True, "native session terminal")
                for key in ("all_live_owner_bytes_equal", "all_original_owner_bytes_equal",
                            "all_response_bytes_equal"):
                    need(row[key] is True, "original session full byte predicate")
                need(row["candidate"] == native and row["parent"] == report["binaries"]["parent"],
                     "session physical image identities")
                frames = [json.loads(line) for line in z.read(base + "/" + name + "/frames.jsonl").splitlines()]
                need(len(frames) == row["frames_per_image"], "every frame retained")
                need([x["frame"] for x in frames] == list(range(1, len(frames) + 1)), "frame ordering")
                need(all(x["full_bytes_compared"] is True for x in frames), "complete frame bytes")
                need(sum(x["original_witnesses"] for x in frames) == row["original_owner_witnesses"],
                     "every original Owner witness counted")
                need(sum(x["owner"]["bytes"] * 2 for x in frames) == row["compared_owner_bytes"],
                     "all live parent and candidate Owner bytes counted")
                for key in counts:
                    counts[key] += row[key]
                owner_bytes += row["compared_owner_bytes"]
            need(all(counts[key] == expected[key] for key in counts), "session count totals")
            need(owner_bytes == expected["full_owner_bytes_compared"], "complete Owner byte totals")
            return {"status": report["status"], "binaries": report["binaries"], **expected}

        normal = differential("typed-normal4", {
            "sessions_per_image": 4, "frames_per_image": 56,
            "original_owner_witnesses": 64, "native_processes": 8,
            "full_owner_bytes_compared": 75144960})
        overlap = differential("f32-overlap8", {
            "sessions_per_image": 16, "frames_per_image": 240,
            "original_owner_witnesses": 320, "native_processes": 32,
            "full_owner_bytes_compared": 322948608})
        need(top["typed_normal4"] == j("native-comparison/typed-normal4/report.json")
             and top["f32_overlap8"] == j("native-comparison/f32-overlap8/report.json"),
             "top native result joins")
        parent = j("complete-parent-build-before.json")
        need(parent["native_sha256"] == overlap["binaries"]["parent"]["sha256"],
             "F32 cold parent full admission identity")

        historical = j("processes/restore-complete-normal4-and-original-pure/runner.stdout")
        need(historical["status"] == "PASS_INDEPENDENT_CI_ALL2293_ORIGINALS_AND_NORMAL4_PURE",
             "actual hosted full original restore and replay")
        for key, value in {"complete_original_files": 2293, "complete_original_bytes": 505889723,
                           "cases": 4, "frames": 56, "owners": 64,
                           "logical_owner_bytes": 44737536}.items():
            need(historical[key] == value, "full original restore and replay count: " + key)
        need(historical["native_sha256"] == normal["binaries"]["parent"]["sha256"],
             "restored original normal4 parent ELF identity")
        child = historical["terminal"]
        need(child["exit_code"] == 0 and child["timed_out"] is False
             and child["stdout_EOF"] is True and child["stderr_EOF"] is True
             and child["stderr"]["bytes"] == 0 and not child["terminated_owned_process_groups"],
             "full restore child terminal")
        for key in ("all_actual_original_failure_records_preserved",
                    "all_complete_Git_inputs_unchanged", "all_original_source_HIA_inverses_reproduced"):
            need(historical[key] is True, "full original restore predicate: " + key)

        reference = j("parent/fresh-reference8/report.json")
        baseline = j("parent/probe8-native/report.json")
        pure = j("parent/probe8-pure/report.json")
        need(reference["status"] == "PASS_ACTUAL_PINNED_TORCH_PREIMPLEMENTATION_PROBE"
             and reference["actual_Torch_executed"] is True, "actual fresh Torch reference")
        for key, value in {"cases": 8, "calls": 40, "clone_calls": 8, "backward_calls": 32}.items():
            need(reference[key] == value, "fresh reference count: " + key)
        need(reference["torch_version"] == "2.15.0+cpu" and reference["torch_git"] ==
             "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e", "pinned actual Torch identity")
        need(baseline["status"] == "PASS_NEW_IMAGE_COMPLETE_EIGHT_OVERLAP_CLONE_DIFFERENTIALS",
             "original F32 native gate")
        need(pure["status"] == "PASS_COMPLETE_EIGHT_OVERLAP_RAW_REPLAY", "original F32 pure reader")
        for report in (baseline, pure):
            for key, value in {"cases": 8, "sessions": 16, "frames": 240,
                               "clone_calls": 8, "backward_calls": 32,
                               "retained_overlap_refusals": 8}.items():
                need(report[key] == value, "original F32 native and pure counts: " + key)
        need(baseline["owner_observations"] == pure["owners"] == 320,
             "original F32 Owner count")
        need(pure["native_report_sha256"] == meta("parent/probe8-native/report.json")["sha256"],
             "pure report bound to actual native report bytes")
        need(pure["logical_bytes"] == 223687680 and pure["all_CAS_bytes_and_gzip_EOF_checked"] is True,
             "complete original F32 Owner replay")
        need(baseline["all_original_numeric_Owner_Version_layout_graph_and_rollback_predicates_unchanged"] is True
             and pure["complete_original_execute_and_all_Owner_predicates_reused"] is True,
             "all original F32 numerical and Owner assertions preserved")

        result = {
            "schema": "heptatorch.common2748.hosted-artifact-readback.v1",
            "status": "PASS_ALL1308_ZIP_MEMBERS_AND_COMPLETE_BUILD_AND_ORIGINAL_GATE_REPORT_JOINS",
            "run_id": 49971874207, "job_id": 154031861356, "artifact_id": 17081368319,
            "head_sha": HEAD, "archive": original,
            "members": len(members), "uncompressed_bytes": sum(x["bytes"] for x in members.values()),
            "every_member_streamed_to_EOF_crc32_and_sha256": True,
            "source": source, "native": native, "functions": 2748,
            "actual_cold_builds": top["actual_cold_builds"],
            "original_stages": STAGES, "all_21_stage_request_terminal_and_stream_joins": True,
            "all_52_units_partition_source_object_compiler_process_joins": True,
            "all_53_native_processes_exit0_dual_EOF_stderr0": True,
            "complete_link_request_and_ELF_physical_identity": True,
            "complete_parent_build_admission_before_after_bytes_equal": True,
            "complete_candidate_build_inputs_before_after_bytes_equal": True,
            "normal4_native": normal, "f32_overlap8_native": overlap,
            "all_20_native_session_reports_and_296_frame_rows_joined": True,
            "original_normal4_restore_and_pure": {
                key: historical[key] for key in ("status", "complete_original_files", "complete_original_bytes",
                                                "cases", "frames", "owners", "logical_owner_bytes")},
            "fresh_Torch": {key: reference[key] for key in (
                "status", "cases", "calls", "clone_calls", "backward_calls", "torch_version", "torch_git",
                "full_wheel_and_installation_custody")},
            "original_F32_native": {key: baseline[key] for key in (
                "status", "cases", "sessions", "frames", "owner_observations", "clone_calls",
                "backward_calls", "retained_overlap_refusals")},
            "original_F32_pure": {key: pure[key] for key in (
                "status", "cases", "sessions", "frames", "owners", "logical_bytes", "native_report_sha256")},
            "exact_report_members": {path: meta(path) for path in REPORTS},
            "local_native_execution": False, "local_Torch_execution": False,
            "full_archive_expansion": False,
            "historical_normal4_full_restored_tree_retained_in_this_ZIP": False,
            "all_PyTorch_dtypes_and_operations_qualified": False,
            "full_pytorch_rewrite_complete": False,
            "scope": "Original hosted native gates are evidenced by exact retained reports, frame rows and terminal streams. This local reader checks artifacts and joins; it does not execute those numerical gates again.",
        }
    need(identity(archive) == original, "archive changed during complete readback")
    result["archive_unchanged_after_complete_readback"] = True
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.archive)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": result["status"], "members": result["members"],
                      "units": 52, "native_processes": 53, "stage_processes": 21,
                      "normal_sessions": 4, "f32_sessions": 16}))


if __name__ == "__main__":
    main()
