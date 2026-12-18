#!/usr/bin/env python3
"""Read the fixed successful retained3215 artifact and transmit complete original reports."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import traceback
import types
from contextlib import contextmanager

HERE = Path(__file__).resolve(strict=True).parent
ROOT = HERE.parents[1]
P_PATH = "tools/current_f32_small_reduce_failure_recovery_v1/receive.py"
R_PATH = "tools/explicit2492_short32_failure_recovery_v1/recover.py"

def need(ok, reason):
    if not ok:
        raise AssertionError("fixed Owner69 read-only receipt: " + reason)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read_stable(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "canonical actual input path")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "independent ordinary complete input")
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    physical = {key: getattr(before, key) for key in fields}
    with path.open("rb") as stream:
        need(all(getattr(os.fstat(stream.fileno()), key) == value for key, value in physical.items()),
             "opened input is the observed complete physical file")
        raw = stream.read()
        need(all(getattr(os.fstat(stream.fileno()), key) == value for key, value in physical.items()),
             "complete input remains physically unchanged through EOF")
    after = path.lstat()
    need(physical == {key: getattr(after, key) for key in fields} and len(raw) == before.st_size,
         "all complete input bytes and physical fields remain unchanged")
    if expected is not None:
        need(identity(raw) == expected, "complete fixed input identity: " + str(path))
    return raw, physical


def emit(value):
    print(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)


def require(ok, reason):
    if not ok:
        raise AssertionError("retained3215 complete original reports relay: " + reason)


def canonical_path(root, relative):
    require(type(relative) is str and relative and "\\" not in relative and "\0" not in relative,
            "complete relative input name")
    parsed = PurePosixPath(relative)
    require(not parsed.is_absolute() and str(parsed) == relative
            and all(part not in ("", ".", "..") for part in parsed.parts), "canonical relative input")
    path = root.joinpath(*parsed.parts)
    require(path.resolve(strict=True) == path, "ordinary input without any symlink component")
    return path


def source_proof(lock_sha, output, controls=False):
    require(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
            and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
            "the original isolated CPython3.12 interpreter and enabled assertions")
    require(re.fullmatch(r"[0-9a-f]{64}", lock_sha) is not None, "explicit whole source-lock SHA256")
    lock_path = HERE / "source-lock.json"
    lock_raw, lock_physical = read_stable(lock_path)
    require(len(lock_raw) <= 2 << 20 and identity(lock_raw)["sha256"] == lock_sha,
            "entire immutable source lock")
    lock = json.loads(lock_raw)
    require(lock["schema"] == "heptatorch.rankn-retain3215.reports-relay.source-lock.v1",
            "exact source lock schema")
    require(type(lock["files"]) is dict and P_PATH in lock["files"] and R_PATH in lock["files"],
            "both complete fixed original modules")
    sources, facts = {}, {}
    for name, expected in sorted(lock["files"].items()):
        path = canonical_path(ROOT, name)
        raw, physical = read_stable(path, expected)
        sources[name] = raw
        facts[name] = dict(identity=identity(raw), physical={k: str(v) for k, v in physical.items()})
        if name.endswith(".py"):
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    modules = []
    for name, key in ((P_PATH, "retained3215_fixed_complete_ZIP_reader"),
                      (R_PATH, "retained3215_fixed_complete_TAR_codec_reader")):
        module = types.ModuleType(key)
        module.__file__ = str(ROOT / name)
        exec(compile(sources[name], str(ROOT / name), "exec", dont_inherit=True, optimize=0), module.__dict__)
        modules.append(module)
    P, R = modules
    require(P.parse_json(lock_raw) == lock, "strict duplicate-free source lock")
    prefix = str(HERE.relative_to(ROOT))
    contract = P.parse_json(sources[prefix + "/source-contract.json"])
    actual = P.parse_json(sources[prefix + "/actual-success.json"])
    construction = P.parse_json(sources[prefix + "/source-construction.json"])
    here_raw = sources[prefix + "/receive.py"]
    copied = P.definitions(here_raw)
    original = P.definitions(sources[P_PATH])
    require(set(construction["copied_original_definitions"]) == {"need", "identity", "read_stable"},
            "exact three original bootstrap helpers")
    for name, row in construction["copied_original_definitions"].items():
        require(copied[name] == original[name] == row["complete_source"].encode("utf-8"),
                "every complete copied helper unchanged: " + name)
    complete = construction["complete_header"] + "".join(
        row["complete_source"] + "\n" for row in construction["complete_bootstrap_order"])
    complete += construction["complete_new_literal"]
    require(here_raw == complete.encode("utf-8"), "complete generated receiver reconstruction, no hidden suffix")
    require(construction["complete_original_module_pins"] ==
            {name: identity(sources[name]) for name in (P_PATH, R_PATH)}, "two unchanged complete modules")
    require(actual["run"] == contract["run_id"] == 50256496535
            and actual["job"] == contract["job_id"] == 155004256024
            and actual["head"] == contract["run_head"] == "e735690da0ecac9e6862a0dbcd24f84a8d427803",
            "one actual successful original run/job/head")
    require(actual["artifact"]["id"] == contract["artifact_id"] == 17211283495
            and dict(bytes=actual["artifact"]["size_in_bytes"],
                     sha256=actual["artifact"]["digest"].removeprefix("sha256:")) == contract["zip"],
            "exact whole existing ZIP identity")
    require(contract["selected_original_file_count"] == len(contract["required_members"]) == 117
            and len(set(contract["required_members"])) == 117
            and len(contract["source_pins"]) == 248 and len(contract["zip_members"]) == 11,
            "complete finite original files, sources and ZIP census")
    require(contract["limits"]["chunk_characters"] == 16384
            and contract["limits"]["maximum_encoded_characters"] == 16 << 20
            and contract["tar"] == dict(bytes=567633920,
                sha256="e0ff640c34245ad5f13a2f91d13b96c28a027f082736cf09a0f6e9a1a6bb61dd"),
            "unchanged codec interval and exact whole archive")
    require(contract["source"] == dict(bytes=10471982,
                sha256="71059bb8d003162bfce9c71fd801442f3c2082b778ef575cad60838f1e97d8f5"),
            "exact historical3215 source without qualification transfer")
    whole_controls = P.receiver_controls() if controls else None
    if controls:
        require(whole_controls["positive_count"] == 3 and whole_controls["rejection_count"] == 12,
                "all original complete generic ZIP controls")
    workflow_raw, workflow_physical = read_stable(ROOT / contract["current_workflow"])
    workflow = P.parse_json(workflow_raw)
    require(workflow["permissions"] == dict(contents="read", actions="read")
            and workflow["jobs"]["relay"]["timeout-minutes"] == 30
            and lock_sha in workflow["jobs"]["relay"]["steps"][1]["run"],
            "whole current workflow contains the exact source lock")
    for name, raw in sources.items():
        require(read_stable(ROOT / name, identity(raw))[0] == raw, "whole source unchanged after imports")
    require(read_stable(lock_path) == (lock_raw, lock_physical)
            and read_stable(ROOT / contract["current_workflow"]) == (workflow_raw, workflow_physical),
            "source lock and workflow complete bytes/physical state unchanged")
    report = dict(schema="heptatorch.rankn-retain3215.reports-relay.source-admission.v1",
        status="PASS_COMPLETE_RETAINED3215_REPORT_RELAY_SOURCE_ONLY",
        source_lock=identity(lock_raw), complete_fixed_inputs=facts,
        complete_workflow=identity(workflow_raw),
        copied_original_helpers={name: identity(copied[name]) for name in ("need", "identity", "read_stable")},
        complete_original_modules={name: identity(sources[name]) for name in (P_PATH, R_PATH)},
        complete_generic_ZIP_controls=whole_controls,
        complete_receiver_source_reconstructed=True, original_helper_bodies_changed=False,
        source_only=True, current_run=int(os.environ["GITHUB_RUN_ID"]),
        current_head=os.environ["GITHUB_SHA"], original_run=contract["run_id"],
        original_artifact=contract["artifact_id"], original_report_bytes_received=False,
        archived_code_executed=False, compiler_executed=False, native_executed=False,
        original_replay_executed=False, Torch_executed=False, public_qualification="HOLD")
    P.save(output / "source-proof.json", report)
    return P, R, contract, report


def official(R, contract, token, directory):
    directory.mkdir(parents=True, exist_ok=False)
    run = R.api_json(contract, "/actions/runs/" + str(contract["run_id"]), token, directory / "run.json")
    jobs = R.api_json(contract, "/actions/runs/" + str(contract["run_id"]) + "/jobs?per_page=100",
                      token, directory / "jobs.json")
    artifacts = R.api_json(contract, "/actions/runs/" + str(contract["run_id"]) + "/artifacts?per_page=100",
                           token, directory / "artifacts.json")
    require(run["id"] == contract["run_id"] and run["head_sha"] == contract["run_head"]
            and run["repository"]["full_name"] == contract["repository"]
            and run["head_repository"]["full_name"] == contract["repository"]
            and run["workflow_id"] == contract["workflow_id"] and run["run_attempt"] == 1
            and run["event"] == "push" and run["head_branch"] == contract["branch"]
            and run["path"] == contract["original_workflow"]
            and run["status"] == "completed" and run["conclusion"] == "success",
            "complete official original successful run identity")
    require(jobs["total_count"] == len(jobs["jobs"]) == 1, "the whole original single-job page")
    job = jobs["jobs"][0]
    require(job["id"] == contract["job_id"] and job["run_id"] == run["id"]
            and job["head_sha"] == contract["run_head"] and job["run_attempt"] == 1
            and job["name"] == "native" and job["status"] == "completed"
            and job["conclusion"] == "success", "the complete original native job")
    require(len(job["steps"]) == len(contract["expected_steps"]) == 19,
            "all nineteen original steps including post-checkout and complete")
    for actual, expected in zip(job["steps"], contract["expected_steps"]):
        require({key: actual[key] for key in expected} == expected,
                "entire exact original step name, noncontiguous number and conclusion")
    require(artifacts["total_count"] == len(artifacts["artifacts"]) == 1, "whole original artifact page")
    artifact = artifacts["artifacts"][0]
    require(artifact["id"] == contract["artifact_id"] and artifact["name"] == contract["artifact_name"]
            and artifact["size_in_bytes"] == contract["zip"]["bytes"]
            and artifact["digest"] == "sha256:" + contract["zip"]["sha256"]
            and artifact["expired"] is False
            and artifact["workflow_run"]["id"] == run["id"]
            and artifact["workflow_run"]["head_sha"] == contract["run_head"]
            and artifact["workflow_run"]["head_branch"] == contract["branch"],
            "the exact original successful artifact and full digest")
    return dict(run=run, jobs=jobs, artifacts=artifacts)


def payload_pin(row):
    return dict(bytes=row["size"], sha256=row["sha256"])


def archive_receipt(P, contract, output, manifest_raw, sums, members):
    receipt_raw = read_stable(output / "complete-members/complete-archive-readback.json")[0]
    receipt = P.parse_json(receipt_raw)
    expected = dict(contract["actual_original_native_readback"])
    expected.update(schema="heptatorch.nested-options-logical.archive-readback.v1",
        qualification="transport-only", manifest=identity(manifest_raw), checksums=identity(sums),
        complete_file_payload_identities=sum(row["kind"] == "file" for row in members.values()),
        all_declared_member_payloads_and_modes_verified=True,
        selected_native_original_bytes_hashes_modes_and_extents_equal=True,
        single_sequential_archive_readback_pass=True, files_extracted=False,
        archived_producer_code_executed=False, compiler_executed=False, native_executed=False,
        actual_Torch_executed=False, earlier_failure_conclusions_changed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    require(len(expected) == 21 and set(receipt) == set(expected) and receipt == expected,
            "all twenty-one original archive receipt fields, not only the five stdout fields")
    for name, value in expected.items():
        if type(value) is bool:
            require(type(receipt[name]) is bool, "exact receipt Boolean " + name)
    require(type(receipt["complete_members"]) is int
            and type(receipt["complete_file_payload_identities"]) is int,
            "integer original member populations")
    require(receipt["archive"] == contract["tar"]
            and receipt["complete_members"] == contract["members"]
            and receipt["missing_selected_native_paths"] == [], "whole original successful archive")
    for name, row in receipt["selected_native_binaries"].items():
        require(name in members and members[name]["kind"] == "file"
                and row["original"] == row["archived"] == payload_pin(members[name])
                and row["mode"] == int(members[name]["mode"], 8)
                and row["every_byte_equal"] is row["original_EOF"] is True
                and row["original_physical_state_unchanged"] is True,
                "every whole native image agrees with the original manifest: " + name)
    archive_result = P.parse_json(read_stable(output / "complete-members/result.json")[0])
    require(archive_result["status"] == "PASS_COMPLETE_ACTUAL_NATIVE_ARCHIVE_TRANSPORT_ONLY"
            and archive_result["actual_run_status"] == "PASS_COMPLETE_FINITE_SOURCE_NATIVE_AND_PURE_ONLY"
            and archive_result["complete_archive_readback"] == receipt
            and archive_result["archive_manifest"] == identity(manifest_raw)
            and archive_result["checksums"] == identity(sums)
            and archive_result["complete_archive"] == contract["tar"]
            and archive_result["complete_members"] == contract["members"]
            and archive_result["earlier_failed_phases"] == []
            and archive_result["fixed_input_failures_retained"] == []
            and archive_result["missing_requested_inputs"] == []
            and archive_result["missing_selected_native_paths"] == []
            and archive_result["runtime_qualified"] is False
            and archive_result["full_pytorch_rewrite_complete"] is False,
            "entire original successful transport report binds its full receipt")
    return receipt


class MaterializedTAR:
    def __init__(self, path):
        self.path = path
        before = path.lstat()
        require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
                and path.resolve(strict=True) == path, "ordinary independent materialized TAR")
        self.fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
        self.physical = {key: getattr(before, key) for key in self.fields}

    @contextmanager
    def open(self, name, mode):
        require(name == "native-evidence.tar" and mode == "r", "one fixed original TAR stream only")
        with self.path.open("rb") as stream:
            require({key: getattr(os.fstat(stream.fileno()), key) for key in self.fields} == self.physical,
                    "the opened whole TAR is the admitted physical file")
            yield stream
            require({key: getattr(os.fstat(stream.fileno()), key) for key in self.fields} == self.physical,
                    "same complete TAR physical file through EOF")
        require({key: getattr(self.path.lstat(), key) for key in self.fields} == self.physical,
                "same whole TAR path and physical file after complete read")


def receive_archive(P, R, contract, zip_path, output):
    zip_raw = read_stable(zip_path, contract["zip"])[0]
    rows, geometry = P.zip_directory(zip_raw, contract["zip_members"], contract["tar"]["bytes"])
    for row in rows:
        if row["name"] == "bundle/native-evidence.tar":
            require(row["expanded"] == contract["tar"]["bytes"], "entire exact TAR extent in ZIP")
        else:
            require(row["expanded"] <= contract["limits"]["maximum_manifest_bytes"],
                    "bounded whole original ZIP metadata member")
    zip_report = P.whole_zip(zip_raw, contract["zip_members"],
                            {"bundle/native-evidence.tar": contract["tar"]}, contract["tar"]["bytes"], output)
    require(zip_report["geometry"] == geometry, "independent whole ZIP geometry unchanged")
    del zip_raw
    manifest_raw = read_stable(output / "complete-members/bundle/manifest.json")[0]
    sums = read_stable(output / "complete-members/bundle/SHA256SUMS")[0]
    manifest = P.parse_json(manifest_raw)
    require(manifest["source_roots"] == contract["source_roots"]
            and manifest["archive"]["size"] == contract["tar"]["bytes"], "exact original roots and full TAR size")
    members = R.member_table(manifest, contract)
    require(sums == (contract["tar"]["sha256"] + "  native-evidence.tar\n"
                    + identity(manifest_raw)["sha256"] + "  manifest.json\n").encode("ascii"),
            "the two exact original checksum lines")
    receipt = archive_receipt(P, contract, output, manifest_raw, sums, members)
    for phase in contract["expected_phase_reports"]:
        require(phase["member"] in members and members[phase["member"]]["kind"] == "file"
                and payload_pin(members[phase["member"]]) == phase["identity"],
                "whole main report identity independently printed by the original native job: " + phase["phase"])
    by_terminal, destinations = {}, {}
    total = 0
    for name in contract["required_members"]:
        require(name in members and members[name]["kind"] == "file", "every complete required original file")
        row = members[name]
        require(row["size"] <= contract["limits"]["maximum_member_bytes"],
                "whole selected file cannot exceed explicit admission bound")
        total += row["size"]
        require(total <= contract["limits"]["maximum_selected_original_bytes"],
                "complete selected original byte budget")
        destination = output / "selected" / name
        destinations[name] = destination
        terminal = name
        while "hardlink_to" in members[terminal]:
            terminal = members[terminal]["hardlink_to"]
        by_terminal.setdefault(terminal, []).append(destination)
    visited = []
    def visitor(event, row, sink):
        if event == "begin" and row["path"] in by_terminal:
            visited.append(row["path"])
            return R.MultipleFiles(by_terminal[row["path"]])
        return None
    tar = MaterializedTAR(output / "complete-members/bundle/native-evidence.tar")
    whole = R.parse_tar(tar, manifest, members, visitor)
    require(whole == contract["tar"] and set(visited) == set(by_terminal),
            "all twenty thousand eight hundred ninety-six original TAR headers and payloads through EOF")
    selected = {}
    for name, destination in destinations.items():
        raw, physical = read_stable(destination, payload_pin(members[name]))
        selected[name] = dict(identity=identity(raw), original_manifest_record=members[name],
                              received_physical={key: str(value) for key, value in physical.items()})
    require(len(selected) == 117 and sum(row["identity"]["bytes"] for row in selected.values()) == total,
            "whole selected report population without projection or omission")
    P.save(output / "complete-ZIP-readback.json", zip_report)
    tar_report = dict(schema="heptatorch.rankn-retain3215.complete-original-TAR-readback.v1",
        status="PASS_COMPLETE_FIXED_RETAINED3215_TAR_BYTES_ONLY", archive=whole,
        original_member_count=len(members),
        original_regular_file_count=sum(row["kind"] == "file" for row in members.values()),
        original_source_pin_count=len(contract["source_pins"]), manifest=identity(manifest_raw),
        checksums=identity(sums), original_archive_receipt=identity(
            read_stable(output / "complete-members/complete-archive-readback.json")[0]),
        selected_original_file_count=len(selected), selected_original_file_bytes=total,
        complete_selected_files=selected, all_original_headers_names_modes_ownership_times_verified=True,
        all_original_regular_payloads_completely_read_and_SHA256_verified=True,
        all_links_verified_without_following=True, entire_TAR_through_EOF=True,
        archived_code_executed=False, compiler_executed=False, native_executed=False,
        original_replay_executed=False, Torch_executed=False, public_qualification="HOLD")
    P.save(output / "complete-TAR-readback.json", tar_report)
    return manifest, members, selected, zip_report, tar_report


def original_report_bindings(P, contract, output, members):
    prefix = "actual/hia-rankn-retain3215-native/"
    def raw(relative):
        name = prefix + relative
        return read_stable(output / "selected" / name, payload_pin(members[name]))[0]
    def value(relative):
        return P.parse_json(raw(relative))
    phases = {}
    for row in contract["expected_phase_reports"]:
        data = read_stable(output / "selected" / row["member"], row["identity"])[0]
        parsed = P.parse_json(data)
        require(parsed["status"] == row["producer_status"], "whole actual original phase status")
        phases[row["phase"]] = parsed
    source, cold, runtime, replay = (phases[name] for name in ("source", "cold", "runtime", "replay"))
    require(source["candidate"] == cold["source"] == runtime["source"] == replay["source"] == contract["source"],
            "one entire fixed historical3215 source across all four original principal reports")
    require(cold["native"] == runtime["native"] == replay["native"] == contract["native"],
            "the exact same complete native image in both cold builds and native/pure reports")
    require(cold["functions"] == 3215 and cold["units_per_cold"] == 60
            and cold["independently_produced_objects"] == 120
            and cold["application_compiler_linker_children"] == 122,
            "complete actual sixty-unit double cold population")
    for side in ("a", "b"):
        data = raw("cold/" + side + "/native/build.json")
        require(identity(data) == cold["original_build_reports"][side], "whole original cold build report")
        build = P.parse_json(data)
        require(dict(bytes=build["native_bytes"], sha256=build["native_sha256"]) == contract["native"],
                "original native build result and complete native identity")
    require(source["complete_decoder_controls"] == identity(raw("admission/decoder-controls.json"))
            and source["original_python_partition_executed"] is True
            and source["native_executed"] is False, "actual source and complete decoder control report")
    require(runtime["actual_processes"] == replay["actual_processes"] == 12
            and runtime["actual_wire_frames"] == replay["actual_wire_frames"] == 1054
            and runtime["actual_owner_observations"] == replay["actual_owner_observations"] == 2108
            and replay["source_predicted_puts"] == 1581
            and runtime["actual_public_client_frames"] == 1042
            and runtime["actual_empty_initialization_frames"] == 12,
            "all original runtime and pure population counts")
    require(runtime["native_executed"] is True
            and runtime["source_states_injected"] is False
            and replay["source_state_injected"] is False
            and replay["extra_internal_trial_requests_sent"] is False
            and runtime["Torch_executed"] is replay["Torch_executed"] is False
            and runtime["current3390_integrated"] is replay["current3390_integrated"] is False,
            "historical actual native execution, no source Owner injection or current-source transfer")
    require(len(runtime["cases"]) == len(replay["complete_cases"]) == 12
            and len(runtime["complete_source_prediction_reports"]) == 6, "whole twelve cases and six predictions")
    observations, wires, case_proofs, processes = 0, 0, [], set()
    for index, case_ref in enumerate(runtime["cases"]):
        side, ordinal = ("a", index) if index < 6 else ("b", index - 6)
        relative = "runtime/cases/" + side + "/%02d/" % ordinal
        case_raw = raw(relative + "result.json")
        require(case_ref["path"] == contract["original_native_root"] + "/" + relative + "result.json"
                and {key: case_ref[key] for key in ("bytes", "sha256")} == identity(case_raw)
                and case_ref["side"] == side and case_ref["ordinal"] == ordinal,
                "complete original case reference and its entire report")
        case = P.parse_json(case_raw)
        expected = contract["cases"][ordinal]
        require(case["status"] == "PASS_COMPLETE_FINITE_RETAINED3215_NATIVE_CASE"
                and case["side"] == side and case["ordinal"] == ordinal
                and case["name"] == expected["name"]
                and case["public_client_frames"] == expected["public_frames"]
                and case["source_entry_attempts"] == expected["source_entry_attempts"]
                and case["wire_frame_count"] == expected["public_frames"] + 1
                and case["actual_owner_observations"] == 2 * case["wire_frame_count"]
                and len(case["wire_frames"]) == case["wire_frame_count"]
                and len(case["observations"]) == case["actual_owner_observations"],
                "complete actual case identity and every public frame/Owner record")
        require(case["initial_original_owner_empty"] is True and case["expected_native"] == contract["native"]
                and case["source_states_injected"] is False and case["source_internal_trials_observed"] is False
                and case["extra_internal_trial_requests_sent"] is False
                and case["exit_code"] == 0 and case["stdout_EOF"] is case["stderr_EOF"] is True
                and case["original_finish_completed"] is case["all_capture_files_closed"] is True,
                "fresh actual original empty Owner, every frame and both actual EOFs")
        original = value(relative + "transport/transport.json")
        require(original == case["complete_original_transport"]
                and original["frames"] == case["wire_frame_count"]
                and original["pid"] == case["pid"] and original["exit_code"] == 0
                and original["responses_before_stdin_eof"] is True
                and original["executable_sha256"] == contract["native"]["sha256"],
                "complete unchanged original OwnerSession transport receipt")
        for channel in ("stdin", "stdout", "stderr"):
            data = raw(relative + "transport/" + channel + ".complete.bin")
            require(identity(data) == case["complete_pipe_captures"][channel]["identity"],
                    "all original actual native pipe bytes without truncation")
            if channel == "stderr":
                require(data == b"", "original actual empty stderr through EOF")
        processes.add((case["pid"], case["start_ticks"]))
        wires += case["wire_frame_count"]
        observations += case["actual_owner_observations"]
        case_proofs.append(dict(side=side, ordinal=ordinal, original_report=identity(case_raw),
            pid=case["pid"], start_ticks=case["start_ticks"], public_frames=case["public_client_frames"],
            wire_frames=case["wire_frame_count"], Owner_observations=case["actual_owner_observations"],
            actual_exit_code=case["exit_code"], stdout_EOF=case["stdout_EOF"], stderr_EOF=case["stderr_EOF"]))
    require(len(processes) == 12 and wires == 1054 and observations == 2108,
            "every complete original native process and exact observed population")
    for ordinal, row in enumerate(runtime["complete_source_prediction_reports"]):
        relative = "runtime/source-predictions/%02d.json" % ordinal
        require(row["path"] == contract["original_native_root"] + "/" + relative
                and {key: row[key] for key in ("bytes", "sha256")} == identity(raw(relative)),
                "complete original source prediction record, not native observations")
    report = dict(schema="heptatorch.rankn-retain3215.received-original-report-bindings.v1",
        status="PASS_COMPLETE_ORIGINAL_REPORT_IDENTITIES_AND_CROSS_BINDINGS_ONLY",
        source=contract["source"], native=contract["native"],
        complete_main_reports=contract["expected_phase_reports"], complete_case_bindings=case_proofs,
        original_native_processes=12, original_wire_frames=1054, original_owner_observations=2108,
        original_source_prediction_puts=1581, original_report_payloads_changed=False,
        actual_native_memory_reread_by_receiver=False, whole_Owner_CAS_received_by_host=False,
        original_replay_reexecuted=False, compiler_executed=False, native_executed=False,
        Torch_executed=False, public_qualification="HOLD")
    P.save(output / "complete-original-report-bindings.json", report)
    return report


def export_complete(P, R, contract, output, selected, source_report, custody):
    streams = []
    for name in contract["required_members"]:
        data = read_stable(output / "selected" / name, selected[name]["identity"])[0]
        streams.append(dict(member="original-tar/" + name, role="retained3215-original-tar-whole-file",
            origin="original-tar", original_member=name, identity=identity(data), raw=data))
    for name in contract["zip_members"]:
        if name == "bundle/native-evidence.tar":
            continue
        data = read_stable(output / "complete-members" / name)[0]
        streams.append(dict(member="original-zip/" + name, role="retained3215-original-zip-whole-file",
            origin="original-zip", original_member=name, identity=identity(data), raw=data))
    proofs = ["complete-ZIP-readback.json", "complete-TAR-readback.json",
              "complete-official-custody.json", "complete-original-report-bindings.json",
              "source-admission/source-proof.json"]
    proofs += ["official/" + moment + "/" + kind + ".json"
               for moment in ("before", "after") for kind in ("run", "jobs", "artifacts")]
    for name in proofs:
        data = read_stable(output / name)[0]
        streams.append(dict(member="current-proof/" + name, role="retained3215-complete-transport-proof",
            origin="receiver-proof", original_member=name, identity=identity(data), raw=data))
    require(len(streams) == 138 and len({row["member"] for row in streams}) == 138,
            "117 whole TAR files, ten whole ZIP metadata files and eleven complete receiving proofs")
    inventory = dict(schema="heptatorch.rankn-retain3215.complete-original-reports-relay.inventory.v1",
        status="COMPLETE_FIXED_RETAINED3215_ORIGINAL_REPORT_STREAM_INVENTORY",
        original_run=contract["run_id"], original_job=contract["job_id"], original_head=contract["run_head"],
        original_artifact=contract["artifact_id"], original_ZIP=contract["zip"], original_TAR=contract["tar"],
        complete_original_TAR_file_count=117, complete_original_ZIP_metadata_files=10,
        complete_receiving_proofs=11, complete_stream_count_including_inventory=139,
        complete_streams=[{key: row[key] for key in ("member", "role", "origin", "original_member", "identity")}
                          for row in streams],
        complete_export_raw_bytes_excluding_inventory=sum(row["identity"]["bytes"] for row in streams),
        all20896_original_TAR_members_read_and_verified=True,
        all248_original_source_pins_verified=True, original_report_payloads_changed=False,
        original_report_payloads_truncated=False, whole_Owner_CAS_transmitted=False,
        archived_code_executed=False, compiler_executed=False, native_executed=False,
        original_replay_executed=False, Torch_executed=False, public_qualification="HOLD")
    P.save(output / "complete-export-inventory.json", inventory)
    data = read_stable(output / "complete-export-inventory.json")[0]
    streams.append(dict(member="current-proof/complete-export-inventory.json",
        role="retained3215-complete-transport-proof", origin="receiver-proof",
        original_member="complete-export-inventory.json", identity=identity(data), raw=data))
    total_raw = sum(row["identity"]["bytes"] for row in streams)
    require(total_raw <= contract["limits"]["maximum_total_export_bytes"],
            "whole export byte budget before emitting any binary chunk")
    chunks, encoded = [], 0
    for row in streams:
        require(row["identity"]["bytes"] <= contract["limits"]["maximum_member_bytes"],
                "each complete stream has its explicit raw capacity")
        records = R.binary_chunks(row["member"], row["raw"], row["role"])
        encoded += sum(len(record["encoded"]) for record in records)
        require(encoded <= contract["limits"]["maximum_encoded_characters"],
                "unchanged aggregate16MiB base64 capacity before any original payload is emitted")
        chunks.extend(records)
    require(len(streams) == 139, "entire bounded original stream population")
    for record in chunks:
        emit(record)
    result = dict(complete_streams=139, complete_original_TAR_files=117,
        complete_original_ZIP_metadata_files=10, complete_receiving_proofs_including_inventory=12,
        complete_original_TAR_bytes=sum(row["identity"]["bytes"] for row in streams if row["origin"] == "original-tar"),
        complete_export_raw_bytes=total_raw, complete_encoded_characters=encoded,
        complete_export_inventory=identity(data),
        complete_12_field_chunks=len(chunks), chunk_characters=16384,
        no_original_payload_truncated=True, all_stream_capacities_checked_before_first_chunk=True)
    P.save(output / "complete-export-receipt.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    require(output.resolve(strict=True) == output, "canonical fresh read-only evidence output")
    source_output = output if args.check_only else output / "source-admission"
    source_output.mkdir(parents=True, exist_ok=True)
    P, R, contract, source_report = source_proof(args.source_lock_sha256, source_output, args.check_only)
    if args.check_only:
        emit(source_report)
        return
    token = os.environ.pop("GITHUB_TOKEN")
    try:
        before = official(R, contract, token, output / "official/before")
        zip_path = output / "original-native-artifact.zip"
        R.download(contract, token, zip_path)
        manifest, members, selected, zip_report, tar_report = receive_archive(P, R, contract, zip_path, output)
        bindings = original_report_bindings(P, contract, output, members)
        after = official(R, contract, token, output / "official/after")
    finally:
        del token
    require(before == after, "every complete original official metadata value unchanged across receipt")
    custody = dict(schema="heptatorch.rankn-retain3215.complete-original-official-custody.v1",
        before=before, after=after, every_original_record_unchanged=True,
        fixed_original_run=contract["run_id"], fixed_original_job=contract["job_id"],
        fixed_original_head=contract["run_head"], fixed_original_artifact=contract["artifact_id"],
        actual_original_conclusion="success", archived_code_executed=False,
        native_reexecuted=False, compiler_reexecuted=False, original_replay_reexecuted=False,
        public_qualification="HOLD")
    P.save(output / "complete-official-custody.json", custody)
    exported = export_complete(P, R, contract, output, selected, source_report, custody)
    result = dict(schema="heptatorch.rankn-retain3215.complete-original-reports-relay.result.v1",
        status="PASS_COMPLETE_FIXED_RETAINED3215_ORIGINAL_REPORTS_ONLY",
        current_run=int(os.environ["GITHUB_RUN_ID"]), current_head=os.environ["GITHUB_SHA"],
        source_only=False, fixed_original_run=contract["run_id"], fixed_original_job=contract["job_id"],
        fixed_original_head=contract["run_head"], fixed_original_artifact=contract["artifact_id"],
        original_success_preserved=True, whole_fixed_ZIP=contract["zip"], whole_fixed_TAR=contract["tar"],
        whole_ZIP_received=True, all20896_original_TAR_members_verified=True,
        all248_source_pins_verified=True, complete_export=exported,
        original_report_payloads_changed=False, original_report_payloads_truncated=False,
        archived_code_executed=False, compiler_executed=False, native_executed=False,
        original_replay_executed=False, Torch_executed=False, whole_Owner_CAS_received_by_host=False,
        public_qualification="HOLD")
    P.save(output / "result.json", result)
    emit(result)


if __name__ == "__main__":
    try:
        main()
    except BaseException:
        traceback.print_exc()
        raise
