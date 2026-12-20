#!/usr/bin/env python3
"""Receive only the fixed cdfa baseline failure originals; execute no archived code."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile
import traceback
import types
import zipfile

HERE = Path(__file__).resolve(strict=True).parent
CONTRACT_SHA256 = "df8ecf82cb2b366c28e4bb74bf66356dd4c56106ddd83a2333d444008f9f49af"
PHYSICAL_FIELDS = ("st_dev", "st_ino", "st_mode", "st_size",
                   "st_mtime_ns", "st_ctime_ns", "st_nlink")


def need(ok, reason):
    if not ok:
        raise ValueError("fixed public dtype failure receipt: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def physical(info):
    return {key: getattr(info, key) for key in PHYSICAL_FIELDS}


def stable(path, expected=None, maximum=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path,
         "canonical input path without a traversed symbolic link")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "independent regular input file")
    if maximum is not None:
        need(0 <= before.st_size <= maximum, "whole input within its fixed byte bound")
    state = physical(before)
    with path.open("rb") as stream:
        need(physical(os.fstat(stream.fileno())) == state, "opened physical input")
        raw = stream.read()
        need(not stream.read(1) and physical(os.fstat(stream.fileno())) == state,
             "whole input through EOF without physical mutation")
    need(physical(path.lstat()) == state and len(raw) == before.st_size,
         "complete input physical readback")
    if expected is not None:
        need(identity(raw) == expected, "complete independently fixed input identity")
    return raw, state


def stable_digest(path, expected, before):
    path = Path(path)
    need(path.resolve(strict=True) == path and physical(path.lstat()) == before,
         "same independent original ZIP before final streaming readback")
    state, count = hashlib.sha256(), 0
    with path.open("rb") as stream:
        need(physical(os.fstat(stream.fileno())) == before, "same final opened ZIP")
        for block in iter(lambda: stream.read(1 << 20), b""):
            state.update(block)
            count += len(block)
            need(count <= expected["bytes"], "final ZIP never exceeds its fixed extent")
        need(physical(os.fstat(stream.fileno())) == before, "same ZIP through final EOF")
    need(physical(path.lstat()) == before
         and dict(bytes=count, sha256=state.hexdigest()) == expected,
         "all original ZIP bytes independently rehashed after selected readback")
    return dict(identity=expected, physical=before, complete_EOF=True)


def write_raw(path, raw):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    reread, state = stable(path, identity(raw))
    need(reread == raw, "complete written report readback")
    return dict(identity=identity(raw), physical=state)


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    return write_raw(path, raw)


def frozen_module(root, path, pin, name):
    source, state = stable(root / path, pin)
    module = types.ModuleType(name)
    module.__file__ = str(root / path)
    exec(compile(source, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(stable(root / path, pin)[1] == state, "whole helper unchanged after loading its definitions")
    return module


def source_proof(root, expected_lock, output):
    need(root == root.resolve(strict=True)
         and HERE == root / "tools/public_tensor_baseline_cdfa_failure_receive_v1/autograd",
         "the fixed independent receiver namespace under its actual producer root")
    lock_raw, lock_state = stable(HERE / "source-lock.json")
    need(identity(lock_raw)["sha256"] == expected_lock, "workflow-owned complete source lock")
    lock = json.loads(lock_raw)
    need(lock["schema"] == "heptatorch.public.tensor-baseline-cdfa-source-lock.v1"
         and lock["archived_code_executed"] is False,
         "the explicit recovery-only source lock")
    rows = {}
    for name, pin in lock["files"].items():
        relative = PurePosixPath(name)
        need(str(relative) == name and not relative.is_absolute()
             and ".." not in relative.parts and name.startswith("tools/public_tensor_baseline_cdfa_failure_receive_v1/autograd/"),
             "every source lock path in the one fixed namespace")
        raw, state = stable(root / name, pin)
        rows[name] = dict(identity=identity(raw), physical=state)
    contract_raw, contract_state = stable(HERE / "contract.json")
    need(identity(contract_raw)["sha256"] == CONTRACT_SHA256, "the complete source-owned fixed artifact contract")
    contract = json.loads(contract_raw)
    need(all(lock["files"].get(name) == pin for name, pin in contract["complete_fixed_inputs"].items())
         and lock["files"]["tools/public_tensor_baseline_cdfa_failure_receive_v1/autograd/contract.json"] == identity(contract_raw)
         and "tools/public_tensor_baseline_cdfa_failure_receive_v1/autograd/receive.py" in lock["files"],
         "every original helper, fixed official input, contract and executable is pinned")
    report = dict(schema="heptatorch.public.tensor-baseline-cdfa-source-readback.v1",
        status="PASS_COMPLETE_FIXED_RECOVERY_SOURCE_ONLY", producer_root=str(root),
        source_lock=dict(identity=identity(lock_raw), physical=lock_state),
        contract=dict(identity=identity(contract_raw), physical=contract_state),
        complete_inputs=rows, archived_code_executed=False,
        compiler_executed=False, native_executed=False, Torch_executed=False)
    save(output / "source.json", report)
    return contract, lock, report


def source_after(root, lock, original, output):
    rows = {}
    for name, pin in lock["files"].items():
        raw, state = stable(root / name, pin)
        rows[name] = dict(identity=identity(raw), physical=state)
    need(rows == original["complete_inputs"], "all receiver and original sources stable after recovery")
    raw, state = stable(HERE / "source-lock.json", original["source_lock"]["identity"])
    need(state == original["source_lock"]["physical"], "whole source lock physically unchanged")
    value = dict(schema="heptatorch.public.tensor-baseline-cdfa-source-final.v1",
        complete_inputs=rows, entire_original_source_readback_equal=True,
        source_lock=identity(raw), original_native_sources_changed=False)
    save(output / "source-after.json", value)
    return value


def official(D, contract, token, output, label):
    fixed = contract["original"]
    prefix = "/actions/runs/" + str(fixed["run_id"])
    run = D.api_json(contract, prefix, token, output / (label + "-run.json"))
    jobs = D.api_json(contract, prefix + "/attempts/" + str(fixed["attempt"]) + "/jobs?per_page=100",
                      token, output / (label + "-jobs.json"))
    artifacts = D.api_json(contract, prefix + "/artifacts?per_page=100",
                           token, output / (label + "-artifacts.json"))
    keys = ("id", "head_sha", "run_attempt", "workflow_id", "path", "event", "status", "conclusion")
    expected = (fixed["run_id"], fixed["head"], fixed["attempt"], fixed["workflow_id"],
                fixed["path"], fixed["event"], "completed", "failure")
    need(tuple(run[key] for key in keys) == expected
         and jobs["total_count"] == len(jobs["jobs"]) == 1,
         "the exact original completed failed attempt and whole job list")
    job = jobs["jobs"][0]
    need(job["id"] == fixed["job_id"] and job["run_id"] == fixed["run_id"]
         and job["run_attempt"] == fixed["attempt"] and job["head_sha"] == fixed["head"]
         and job["status"] == "completed" and job["conclusion"] == "failure",
         "the exact original failed job")
    failures = [row for row in job["steps"] if row["conclusion"] == "failure"]
    need(len(failures) == 1 and failures[0]["number"] == fixed["failure_step"],
         "the original step44 baseline refusal remains a failure")
    need(artifacts["total_count"] == len(artifacts["artifacts"]) == 2
         and [item["id"] for item in artifacts["artifacts"]] == fixed["complete_original_artifact_ids"],
         "both complete original artifacts, including the excluded build-only artifact")
    candidates = [item for item in artifacts["artifacts"] if item["id"] == contract["artifact_id"]]
    need(len(candidates) == 1, "only the exact original dtype artifact contains this baseline")
    artifact = candidates[0]
    need(artifact["id"] == contract["artifact_id"]
         and artifact["name"] == contract["artifact_name"]
         and artifact["size_in_bytes"] == contract["zip"]["bytes"]
         and artifact["digest"] == "sha256:" + contract["zip"]["sha256"]
         and artifact["expired"] is False
         and artifact["workflow_run"]["id"] == fixed["run_id"]
         and artifact["workflow_run"]["head_sha"] == fixed["head"],
         "the fixed original artifact identity and originating failed run")
    frozen = [D.parse_json(stable(HERE / name)[0]) for name in
              ("original-run.json", "original-jobs.json", "original-artifacts.json")]
    need({key: run[key] for key in keys} == {key: frozen[0][key] for key in keys}
         and job == frozen[1]["jobs"][0] and artifacts == frozen[2],
         "all original job and artifact fields match the complete previously received official objects")
    binding = dict(run={key: run[key] for key in keys}, complete_job=job,
                   complete_artifact=artifact, complete_original_artifact_population=artifacts)
    save(output / (label + "-binding.json"), binding)
    return binding


def original_absolute(manifest, relative):
    path = PurePosixPath(relative)
    need(str(path) == relative and not path.is_absolute()
         and ".." not in path.parts and "." not in path.parts and len(path.parts) > 1,
         "one normalized original archive path")
    root = PurePosixPath(manifest["source_roots"][path.parts[0]])
    need(root.is_absolute() and str(root) == manifest["source_roots"][path.parts[0]]
         and ".." not in root.parts, "complete canonical original archive root")
    return str(root.joinpath(*path.parts[1:]))


def original_relative(manifest, absolute, label):
    need(type(absolute) is str and "\0" not in absolute, "whole original absolute path string")
    value = PurePosixPath(absolute)
    root = PurePosixPath(manifest["source_roots"][label])
    need(value.is_absolute() and str(value) == absolute and ".." not in value.parts
         and root.is_absolute() and str(root) == manifest["source_roots"][label]
         and ".." not in root.parts and root in value.parents,
         "canonical original path contained by its fixed manifest root")
    result = label + "/" + value.relative_to(root).as_posix()
    need(original_absolute(manifest, result) == absolute,
         "exact two-way path mapping without guessed random directory names")
    return result


def bootstrap_observation(D, contract, zip_path, manifest, members, output):
    required = contract["bootstrap_required_paths"]
    optional = [contract["report_path"]] if contract["report_path"] not in required else []
    missing = [name for name in required + optional
               if name not in members or members[name]["kind"] != "file"]
    present = [name for name in required + optional if name not in missing]
    pins = {name: dict(bytes=members[name]["size"], sha256=members[name]["sha256"])
            for name in present}
    excess = [name for name, pin in pins.items()
              if pin["bytes"] > min(contract["limits"]["maximum_diagnostic_member_bytes"],
                                   contract["limits"]["maximum_selected_member_bytes"])]
    preliminary = dict(schema="heptatorch.public.tensor-cdfa.bootstrap-plan.v1",
        profile=contract["profile_id"], complete_required_paths=required,
        complete_optional_paths=optional, complete_present_member_identities=pins,
        complete_missing_paths=missing, complete_member_limit_violations=excess,
        original_failure_reclassified=False, public_qualification="HOLD")
    save(output / "bootstrap-plan.json", preliminary)
    need(not any(name in missing for name in required) and not excess
         and sum(pin["bytes"] for pin in pins.values()) <= contract["limits"]["maximum_selected_total_bytes"],
         "complete required original application/Owner/stdout/stderr bootstrap within original limits")
    terminals = {}
    for name in present:
        terminal = name
        while "hardlink_to" in members[terminal]:
            terminal = members[terminal]["hardlink_to"]
        terminals.setdefault(terminal, []).append(name)
    seen = set()
    with zipfile.ZipFile(zip_path, "r") as archive:
        with archive.open("native-evidence.tar", "r") as zipped:
            with tarfile.open(fileobj=zipped, mode="r|") as tar:
                for info in tar:
                    terminal = info.name.rstrip("/")
                    if terminal not in terminals:
                        continue
                    need(terminal not in seen, "one original bootstrap terminal")
                    D.header_matches(info, members[terminal])
                    need(info.isfile() and "hardlink_to" not in members[terminal],
                         "the exact complete ordinary terminal of every bootstrap member")
                    size = members[terminal]["size"]
                    with tar.extractfile(info) as stream:
                        value = stream.read(size + 1)
                        need(not stream.read(1), "complete bounded bootstrap through member EOF")
                    for name in terminals[terminal]:
                        need(identity(value) == pins[name],
                             "entire original bootstrap file equals its original manifest identity")
                        write_raw(output / "bootstrap" / name, value)
                    seen.add(terminal)
                    if seen == set(terminals):
                        break
    need(seen == set(terminals), "all complete original bootstrap members were found")
    if contract["report_path"] not in present:
        need(contract["selection_mode"] == "partial-observation",
             "the complete-observation profile requires its original observation")
        return None, None, pins
    raw, _ = stable(output / "bootstrap" / contract["report_path"], pins[contract["report_path"]])
    report = D.parse_json(raw)
    need(type(report) is dict, "one complete original observation object")
    # The complete ZIP was already admitted, and every TAR member is verified
    # again below. No preliminary member scan is treated as whole TAR receipt.
    return report, pins[contract["report_path"]], pins


def select_baseline(contract, manifest, members, report, report_pin, output):
    if report is None:
        need(contract["selection_mode"] == "partial-observation",
             "missing observation is allowed only for the fixed earlier supervisor failure")
        rows = None
    else:
        need(report.get("schema") == "heptatorch.public.tensor-actual-observation.v1"
             and report.get("side") == "a"
             and report.get("output") == original_absolute(manifest, contract["baseline_prefix"] + "/a/actual"),
             "fixed original failed-side observation and absolute output binding")
        rows = report.get("sessions")
        need(type(rows) is list and all(type(row) is dict for row in rows)
             and len(rows) <= len(contract["session_labels"])
             and [row.get("label") for row in rows] == contract["session_labels"][:len(rows)]
             and [row.get("side") for row in rows] == contract["session_sides"][:len(rows)]
             and all(type(row.get("pid")) is int and row["pid"] > 0 for row in rows)
             and len({row["pid"] for row in rows}) == len(rows),
             "every available complete original session row is an exact prefix of the original observer")
        if contract["selection_mode"] == "complete-three-observation":
            need(len(rows) == 3, "the later readback failure has the complete three original session rows")
    dynamic, journals = [], []
    base = contract["baseline_prefix"] + "/a/actual"
    if rows is not None:
        for ordinal, row in enumerate(rows):
            journal = original_relative(manifest, row["journal"], "runner-temp")
            relative = PurePosixPath(journal)
            if row["label"] == "secondary":
                need(journal == base + "/secondary-journal",
                     "the original explicit secondary journal")
            else:
                parent = PurePosixPath(base + "/journals")
                need(relative.parent == parent and relative.name.startswith("heptatorch-tensor-")
                     and len(relative.name) > len("heptatorch-tensor-"),
                     "private journal name comes only from this actual complete session row")
            need(journal not in [item["archive_path"] for item in journals],
                 "distinct original journal directories")
            names = [journal + "/" + suffix for suffix in contract["exact_dynamic_relative_paths"]]
            dynamic.extend(names)
            journals.append(dict(ordinal=ordinal, complete_original_session=row,
                archive_path=journal, complete_requested_member_paths=names))
    required = [contract["archive_prefix"] + "/" + suffix
                for suffix in contract["exact_static_required_relative_paths"]]
    optional = [contract["archive_prefix"] + "/" + suffix
                for suffix in contract["exact_static_optional_relative_paths"]]
    required += list(contract["exact_selected_source_files"])
    if contract["selection_mode"] == "complete-three-observation":
        required += dynamic
    else:
        optional += dynamic
    names = required + optional
    need(len(names) == len(set(names)) <= contract["maximum_selected_original_count"],
         "complete fixed static, dynamically named and source population without duplicates")
    if contract["selection_mode"] == "complete-three-observation":
        need(len(names) == contract["maximum_selected_original_count"],
             "all complete original later-failure members are requested")
    names = sorted(names)
    missing = [name for name in names if name not in members or members[name]["kind"] != "file"]
    facts = [dict(path=name, original_manifest_row=members[name],
                  identity=dict(bytes=members[name]["size"], sha256=members[name]["sha256"]))
             for name in names if name not in missing]
    total = sum(row["identity"]["bytes"] for row in facts)
    violations = [row for row in facts if row["identity"]["bytes"] >
        min(contract["limits"]["maximum_diagnostic_member_bytes"],
            contract["limits"]["maximum_selected_member_bytes"])]
    plan = dict(schema="heptatorch.public.tensor-cdfa.selection.v1",
        profile=contract["profile_id"], selection_mode=contract["selection_mode"],
        original_run=contract["original"], original_manifest=identity(
            stable(output / "original-manifest.json")[0]),
        complete_observation=report_pin, observation_present=report is not None,
        complete_original_sessions=rows, complete_dynamic_journals=journals,
        complete_selected_files=facts, requested_count=len(names), present_count=len(facts),
        complete_required_paths=sorted(required), complete_optional_paths=sorted(optional),
        missing_paths=missing, selected_bytes=total, complete_member_limit_violations=violations,
        original_member_limit=contract["limits"]["maximum_selected_member_bytes"],
        additional_diagnostic_member_limit=contract["limits"]["maximum_diagnostic_member_bytes"],
        original_selected_total_limit=contract["limits"]["maximum_selected_total_bytes"],
        gates=dict(all_required_members_present=not any(name in missing for name in required),
                   all_whole_members_within_limits=not violations,
                   selected_total_within_original_limit=total <= contract["limits"]["maximum_selected_total_bytes"],
                   selected_count_within_original_export_limit=len(facts) <= contract["limits"]["maximum_export_files"]),
        names_derived_from_complete_observation=report is not None, random_journal_names_guessed=False,
        missing_observation_or_incomplete_session_files_preserved=bool(missing) or report is None,
        original_individual_failing_predicate_known=False,
        original_failure_reclassified=False, original_native_reexecuted=False,
        public_qualification="HOLD")
    save(output / "selection.json", plan)
    need(all(plan["gates"].values()),
         "entire selected population and full diagnostic limits; see complete selection.json")
    return [row["path"] for row in facts], plan


def receive_archive(D, Z, contract, zip_path, output, cache):
    limits = contract["limits"]
    raw, zip_physical = stable(zip_path, contract["zip"], limits["whole_ZIP_bytes"])
    rows, geometry = Z.zip_directory(raw, contract["ZIP_members"],
                                    limits["maximum_expanded_ZIP_total_bytes"])
    need(sum(row["expanded"] for row in rows) <= limits["maximum_expanded_ZIP_total_bytes"],
         "complete expanded ZIP total including every original member")
    by_name = {row["name"]: row for row in rows}
    need(by_name["manifest.json"]["expanded"] <= limits["maximum_manifest_bytes"]
         and by_name["SHA256SUMS"]["expanded"] <= limits["maximum_checksums_bytes"],
         "whole manifest and checksums preserve their original bounds")
    with zipfile.ZipFile(zip_path, "r") as archive:
        manifest_raw = archive.read("manifest.json")
        sums = archive.read("SHA256SUMS")
    need(len(manifest_raw) == by_name["manifest.json"]["expanded"]
         and len(sums) == by_name["SHA256SUMS"]["expanded"],
         "both entire original metadata members through ZIP CRC and EOF")
    manifest = D.parse_json(manifest_raw)
    members = D.member_table(manifest, contract)
    need(sum(row["size"] for row in members.values()
             if row["kind"] == "file" and "hardlink_to" not in row)
         == contract["original_regular_payload_bytes"],
         "complete fixed actual original regular-file payload census")
    tar_pin = dict(bytes=manifest["archive"]["size"], sha256=contract["tar_sha256"])
    need(by_name["native-evidence.tar"]["expanded"] == tar_pin["bytes"]
         and sums == (contract["tar_sha256"] + "  native-evidence.tar\n"
                      + identity(manifest_raw)["sha256"] + "  manifest.json\n").encode("ascii"),
         "both complete original checksum lines and exact raw TAR extent")
    whole_zip = Z.whole_zip(raw, contract["ZIP_members"],
        {"native-evidence.tar": tar_pin, "manifest.json": identity(manifest_raw),
         "SHA256SUMS": identity(sums)}, limits["maximum_expanded_ZIP_total_bytes"])
    need(whole_zip["ZIP"] == contract["zip"] and whole_zip["geometry"] == geometry
         and whole_zip["archived_code_executed"] is False,
         "whole fixed ZIP, all compressed extents and all three complete original member hashes")
    del raw
    save(output / "complete-ZIP-readback.json", whole_zip)
    manifest_fact = write_raw(output / "original-manifest.json", manifest_raw)
    write_raw(output / "original-SHA256SUMS", sums)
    observation, observation_pin, bootstrap_pins = bootstrap_observation(
        D, contract, zip_path, manifest, members, output)
    selected, selection = select_baseline(
        contract, manifest, members, observation, observation_pin, output)
    destinations = {name: output / "selected" / name for name in selected}
    by_terminal = {}
    for name, destination in destinations.items():
        terminal = name
        while "hardlink_to" in members[terminal]:
            terminal = members[terminal]["hardlink_to"]
        by_terminal.setdefault(terminal, []).append(destination)
    visited = []
    def visitor(event, row, sink):
        if event == "begin" and row["path"] in by_terminal:
            visited.append(row["path"])
            return D.MultipleFiles(by_terminal[row["path"]])
        return None
    with zipfile.ZipFile(zip_path, "r") as archive:
        whole_tar = D.parse_tar(archive, manifest, members, visitor)
    need(whole_tar == tar_pin and set(visited) == set(by_terminal),
         "every original TAR header, full payload, mode, link, padding and complete EOF")
    received = {}
    for name, destination in destinations.items():
        pin = dict(bytes=members[name]["size"], sha256=members[name]["sha256"])
        value, current = stable(destination, pin,
            min(limits["maximum_selected_member_bytes"], limits["maximum_diagnostic_member_bytes"]))
        if name in contract["exact_selected_source_files"]:
            source = contract["exact_selected_source_files"][name]
            original, _ = stable(HERE / source["local_file"], source["identity"])
            need(value == original, "complete actual original archived source equals its exact frozen source body")
        received[name] = dict(original_identity=pin, current_extracted_physical=current,
                              complete_original_manifest_row=members[name])
    for name, pin in bootstrap_pins.items():
        observed_raw, _ = stable(output / "selected" / name, pin)
        need(observed_raw == stable(output / "bootstrap" / name, pin)[0],
             "every preliminary original equals its subsequently fully admitted member")
    manifest_after, manifest_state = stable(output / "original-manifest.json",
        identity(manifest_raw), limits["maximum_manifest_bytes"])
    need(manifest_after == manifest_raw and manifest_state == manifest_fact["physical"],
         "entire original manifest stays unchanged through complete reception")
    del manifest_after
    zip_after = stable_digest(zip_path, contract["zip"], zip_physical)
    report = dict(schema="heptatorch.public.tensor-baseline-cdfa.archive-readback.v1",
        status="PASS_COMPLETE_ORIGINAL_ARCHIVE_AND_EXACT_BASELINE_DIAGNOSTIC_BYTES_ONLY",
        original_run=contract["original"], original_ZIP=contract["zip"],
        complete_ZIP_readback=whole_zip, complete_TAR=whole_tar,
        original_manifest=identity(manifest_raw), original_checksums=identity(sums),
        complete_manifest_members=len(members),
        complete_regular_payload_bytes=contract["original_regular_payload_bytes"],
        complete_selection=identity(stable(output / "selection.json")[0]),
        selected_original_members=received,
        complete_original_source_manifest_bindings=contract["source_pins"],
        complete_selected_source_bodies_read=True,
        complete_original_ZIP_after_selected_readback=zip_after,
        extracted_physical_records_are_new_not_historical=True,
        original_run_failure_preserved=True, original_failure_reclassified=False,
        original_owner_predicate_changed=False, archived_code_executed=False,
        compiler_executed=False, native_executed=False, Torch_executed=False,
        original_build_image_bytes_independently_received=False,
        original_build_reports_independently_requalified=False,
        public_qualification="HOLD")
    save(output / "archive-readback.json", report)
    return manifest, members, report


def baseline_diagnostic(D, contract, manifest, members, output):
    selected = output / "selected"
    selection = D.parse_json(stable(output / "selection.json")[0])
    selected_names = {row["path"] for row in selection["complete_selected_files"]}
    def original(name):
        if name not in selected_names:
            return None, dict(path=name, present=False, missing_in_complete_original_manifest=name not in members)
        row = members[name]
        raw, state = stable(selected / name,
            dict(bytes=row["size"], sha256=row["sha256"]),
            min(contract["limits"]["maximum_selected_member_bytes"],
                contract["limits"]["maximum_diagnostic_member_bytes"]))
        return D.parse_json(raw), dict(path=name, present=True, identity=identity(raw),
                                      current_extracted_physical=state)
    application, application_fact = original(contract["application_report_path"])
    observation, observation_fact = original(contract["report_path"])
    owner, owner_fact = original(contract["owner_path"])
    request, request_fact = original(contract["owner_path"] + ".request.json")
    need(application is not None and owner is not None and request is not None,
         "the complete actual supervisor and original request are present")
    sessions = []
    for item in selection["complete_dynamic_journals"]:
        journal = item["archive_path"]
        runtime, runtime_fact = original(journal + "/runtime.json")
        admission, admission_fact = original(journal + "/admission.json")
        state, state_fact = original(journal + "/runtime-state.json")
        record = dict(complete_original_session=item["complete_original_session"],
            complete_runtime_file=runtime_fact, complete_admission_file=admission_fact,
            complete_runtime_state_file=state_fact, complete_runtime_live_state=state,
            historical_physical_values_are_json_data=True,
            original_live_Python_tuple_object_received=False,
            exact_failing_compound_conjunct="UNKNOWN_UNTIL_INDEPENDENT_ORIGINAL_DATA_REVIEW")
        if runtime is not None:
            record["complete_original_build_readback"] = runtime.get("complete_original_build_readback")
            record["complete_original_runtime_status"] = runtime.get("status")
            record["complete_original_runtime_flags"] = {key: runtime.get(key) for key in (
                "schema", "side", "child_pid", "native_frames", "native_exit_code",
                "closed", "broken_transport", "pending_release_count", "tracked_public_handles",
                "errors", "source", "native", "numerical_kernels_in_HIA", "Python_numerical_kernels",
                "original_session_source_unchanged", "original_input_and_response_body_bytes",
                "original_read_deadline_seconds", "original_close_deadline_seconds",
                "explicit_Owner_close_probe_executed", "full_frontend_qualified")}
        else:
            record["complete_original_build_readback"] = None
            record["complete_original_runtime_status"] = None
            record["complete_original_runtime_flags"] = None
        record["complete_original_admission_build_readback"] = (
            admission.get("complete_original_build_readback") if admission is not None else None)
        sessions.append(record)
    result = dict(schema="heptatorch.public.tensor-cdfa.actual-diagnostic.v1",
        status="COMPLETE_AVAILABLE_ORIGINAL_FAILURE_FIELDS_WITHOUT_REEXECUTION",
        profile=contract["profile_id"], original_run=contract["original"],
        original_artifact_id=contract["artifact_id"],
        complete_application_file=application_fact, complete_observation_file=observation_fact,
        complete_owner_file=owner_fact, complete_original_Owner=owner,
        complete_original_owner_request_file=request_fact,
        complete_original_owner_request=request,
        original_application_status=application.get("status"),
        original_actual_owned_processes_started=application.get("actual_owned_processes_started"),
        complete_original_application_traceback=application.get("traceback"),
        complete_original_application_records=application.get("records"),
        complete_original_application_readback=application.get("complete_readback"),
        complete_original_observation_status=(observation.get("status") if observation is not None else None),
        complete_original_observation_traceback=(observation.get("traceback") if observation is not None else None),
        complete_original_sessions=sessions,
        complete_original_missing_paths=selection["missing_paths"],
        original_literal_predicate_source=contract["exact_selected_source_files"][
            contract["original_predicate_archive_path"]],
        original_failure_reclassified=False, original_owner_predicate_changed=False,
        current_Runtime_modified=False, original_native_reexecuted=False,
        archived_code_executed=False, mathematical_checks_executed=False,
        actual_live_build_proof_recomputed=False,
        every_selected_original_request_and_response_file_retained=True,
        public_qualification="HOLD")
    save(output / "diagnostic.json", result)
    return result



def export_complete(D, contract, output):
    limits = contract["limits"]
    paths = sorted(path for path in output.rglob("*") if path.is_file()
                   and path.name not in ("transport-inventory.json", "export.json"))
    need(not any(path.is_symlink() for path in output.rglob("*")),
         "no symbolic output is followed during complete export")
    need(len(paths) <= limits["maximum_export_files"], "whole exported file census")
    files, chunks, raw_total, encoded_total = [], [], 0, 0
    for ordinal, path in enumerate(paths):
        relative = path.relative_to(output).as_posix()
        maximum = (limits["maximum_manifest_bytes"] if relative == "original-manifest.json"
                   else limits["maximum_selected_total_bytes"])
        raw, state = stable(path, maximum=maximum)
        raw_total += len(raw)
        need(raw_total <= limits["maximum_export_raw_bytes"], "all complete raw files including original manifest")
        parts = []
        offsets = list(range(0, len(raw), limits["raw_part_bytes"])) or [0]
        for part, start in enumerate(offsets):
            end = min(start + limits["raw_part_bytes"], len(raw))
            payload = raw[start:end]
            need(len(payload) <= limits["maximum_stream_bytes"], "one complete original transport stream")
            member = "tensor-baseline/" + relative + ".part-" + str(part)
            role = "complete-public-tensor-baseline-original-and-receiver-bytes"
            rows = D.binary_chunks(member, payload, role)
            need(rows and all(len(row["encoded"]) <= limits["chunk_characters"]
                             and len(row) == 12 for row in rows),
                 "the unchanged strict twelve-field 16KiB chunk protocol, including an empty original file")
            encoded = sum(len(row["encoded"]) for row in rows)
            encoded_total += encoded
            parts.append(dict(index=part, start=start, end=end, member=member,
                role=role, raw_identity=identity(payload), encoded_characters=encoded,
                chunk_count=len(rows)))
            chunks.extend(rows)
        files.append(dict(ordinal=ordinal, path=relative, complete_identity=identity(raw),
                          current_physical=state, complete_parts=parts))
    inventory = dict(schema="heptatorch.public.tensor-baseline-cdfa-export.v1",
        original_run=contract["original"], original_artifact=dict(
            id=contract["artifact_id"], name=contract["artifact_name"], **contract["zip"]),
        files=files, file_count=len(files), complete_raw_file_bytes=raw_total,
        raw_part_bytes=limits["raw_part_bytes"], original_failure_reclassified=False,
        all_selected_and_metadata_files_complete=True,
        actual_archive_code_executed=False, actual_native_reexecuted=False,
        actual_Torch_reexecuted=False, public_qualification="HOLD")
    inventory_raw = (json.dumps(inventory, sort_keys=True, separators=(",", ":"),
                                allow_nan=False) + "\n").encode("utf-8")
    need(len(inventory_raw) <= limits["maximum_stream_bytes"],
         "complete inventory is one bounded whole stream")
    inventory_chunks = D.binary_chunks("tensor-baseline/complete-inventory.json", inventory_raw,
                                      "complete-public-tensor-baseline-inventory")
    need(inventory_chunks and all(len(row) == 12 and
             len(row["encoded"]) <= limits["chunk_characters"] for row in inventory_chunks),
         "complete inventory uses the same unchanged transport")
    total_encoded = encoded_total + sum(len(row["encoded"]) for row in inventory_chunks)
    total_raw = raw_total + len(inventory_raw)
    # Save the full proposed inventory before an over-budget refusal; never truncate.
    write_raw(output / "transport-inventory.json", inventory_raw)
    need(total_encoded <= limits["maximum_encoded_characters"]
         and total_raw <= limits["maximum_export_raw_bytes"],
         "entire proposed export including its complete inventory obeys both original total limits")
    for fact in files:
        raw, state = stable(output / fact["path"], fact["complete_identity"])
        need(state == fact["current_physical"], "every exported whole file stable before emission")
    for row in inventory_chunks:
        print(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)
    for row in chunks:
        print(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)
    receipt = dict(schema="heptatorch.public.tensor-baseline-cdfa-export-complete.v1",
        status="COMPLETE_ORIGINAL_BASELINE_FAILURE_BYTES_EXPORTED",
        inventory=identity(inventory_raw), complete_file_count=len(files),
        complete_part_count=sum(len(row["complete_parts"]) for row in files),
        complete_chunk_count=len(inventory_chunks) + len(chunks),
        complete_raw_bytes_including_inventory=total_raw,
        complete_encoded_characters_including_inventory=total_encoded,
        original_failure_reclassified=False, native_reexecuted=False,
        public_tensor_qualified=False)
    save(output / "export.json", receipt)
    print(json.dumps(receipt, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)
    return receipt


def run(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site
         and sys.dont_write_bytecode and sys.implementation.name == "cpython",
         "the original isolated unoptimized CPython receiving host")
    root = args.producer_root.resolve(strict=True)
    output, cache = args.output.absolute(), args.cache.absolute()
    need(output == output.resolve() and cache == cache.resolve()
         and output != cache and output not in cache.parents and cache not in output.parents
         and not output.exists() and not cache.exists(),
         "fresh independent output and cache roots; complete ZIP cache is outside uploaded reports")
    output.mkdir(parents=True)
    cache.mkdir(parents=True)
    D, contract = None, None
    try:
        contract, lock, source = source_proof(root, args.source_lock_sha256, output)
        D = frozen_module(root, "tools/public_tensor_baseline_cdfa_failure_receive_v1/autograd/original_download.py",
            lock["files"]["tools/public_tensor_baseline_cdfa_failure_receive_v1/autograd/original_download.py"],
            "dtype_fixed_original_complete_download")
        Z = frozen_module(root, "tools/public_tensor_baseline_cdfa_failure_receive_v1/autograd/original_zip.py",
            lock["files"]["tools/public_tensor_baseline_cdfa_failure_receive_v1/autograd/original_zip.py"],
            "dtype_fixed_original_complete_zip")
        token = os.environ.get("GH_TOKEN", "")
        need(token, "the workflow read-only Actions token is present")
        save(output / "workflow-context.json", dict(
            current_receiver_environment={key: os.environ.get(key) for key in
                ("GITHUB_REPOSITORY", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
                 "GITHUB_SHA", "GITHUB_WORKFLOW_REF", "GITHUB_JOB")},
            original_run=contract["original"], source_only_context_is_not_original_process_custody=True))
        before = official(D, contract, token, output, "before")
        zip_path = cache / "original.zip"
        downloaded = D.download(contract, token, zip_path)
        save(output / "download.json", dict(complete_original_ZIP=downloaded,
            source_artifact_id=contract["artifact_id"], native_reexecuted=False))
        manifest, members, archive = receive_archive(D, Z, contract, zip_path, output, cache)
        diagnostic = baseline_diagnostic(D, contract, manifest, members, output)
        after = official(D, contract, token, output, "after")
        need(before == after, "the complete original official job/artifact custody remains unchanged")
        source_after(root, lock, source, output)
        result = dict(schema="heptatorch.public.tensor-baseline-cdfa-receive-result.v1",
            status="COMPLETE_ORIGINAL_BASELINE_BYTES_READY_FOR_BOUNDED_EXPORT",
            original_run=contract["original"], complete_archive_report=identity(
                stable(output / "archive-readback.json")[0]),
            complete_diagnostic=identity(stable(output / "diagnostic.json")[0]),
            original_manifest=archive["original_manifest"],
            selected_original_members=archive["selected_original_members"],
            original_application_status=diagnostic["original_application_status"],
            complete_official_before_after_equal=True, complete_source_before_after_equal=True,
            original_failure_reclassified=False, original_owner_predicate_changed=False,
            archived_code_executed=False, compiler_executed=False, native_executed=False,
            Torch_executed=False, public_tensor_qualified=False)
        save(output / "result.json", result)
    except BaseException as error:
        original_traceback = traceback.format_exc()
        try:
            save(output / "failure.json", dict(
                schema="heptatorch.public.tensor-baseline-cdfa-receiver-failure.v1",
                status="FAIL_RECEIVER_WITH_ORIGINAL_BYTES_RETAINED",
                exception_type=type(error).__name__, complete_exception=str(error),
                complete_traceback=original_traceback, native_reexecuted=False,
                original_failure_reclassified=False, public_tensor_qualified=False))
        except BaseException as recording:
            error.add_note("Failure evidence write also failed: " + repr(recording))
        if D is not None and contract is not None:
            try:
                export_complete(D, contract, output)
            except BaseException as exporting:
                error.add_note("Complete bounded failure export also failed: " + repr(exporting))
        raise
    try:
        receipt = export_complete(D, contract, output)
    except BaseException as error:
        try:
            save(output / "failure.json", dict(
                schema="heptatorch.public.tensor-baseline-cdfa-receiver-failure.v1",
                status="FAIL_COMPLETE_EXPORT_WITH_ALL_ORIGINAL_FILES_RETAINED",
                exception_type=type(error).__name__, complete_exception=str(error),
                complete_traceback=traceback.format_exc(), native_reexecuted=False,
                original_failure_reclassified=False, public_tensor_qualified=False))
        except BaseException as recording:
            error.add_note("Failure evidence write also failed: " + repr(recording))
        raise
    print(json.dumps(dict(status="PASS_EXACT_CDFA_BASELINE_FAILURE_BYTE_RECEIPT_ONLY",
        complete_export=receipt, original_run_remains_failed=True,
        original_owner_predicate_changed=False, archived_code_executed=False,
        native_reexecuted=False, Torch_reexecuted=False, public_tensor_qualified=False),
        sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("producer-root", "output", "cache"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--source-lock-sha256", required=True)
    return run(parser.parse_args())


if __name__ == "__main__":
    main()
