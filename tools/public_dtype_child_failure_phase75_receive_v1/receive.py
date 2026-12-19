#!/usr/bin/env python3
"""Receive fixed phase75 dtype failure bytes; original77 refusal and deferred journals remain."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback
import types
import zipfile

HERE = Path(__file__).resolve(strict=True).parent
CONTRACT_SHA256 = "6d6d94265801213a8d66f0475066863292343bea82bc8dd68eade8be03d8398f"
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
         and HERE == root / "tools/public_dtype_child_failure_phase75_receive_v1",
         "the fixed independent receiver namespace under its actual producer root")
    lock_raw, lock_state = stable(HERE / "source-lock.json")
    need(identity(lock_raw)["sha256"] == expected_lock, "workflow-owned complete source lock")
    lock = json.loads(lock_raw)
    need(lock["schema"] == "heptatorch.public.dtype-child-failure-phase75-source-lock.v1"
         and lock["archived_code_executed"] is False,
         "the explicit recovery-only source lock")
    rows = {}
    for name, pin in lock["files"].items():
        relative = PurePosixPath(name)
        need(str(relative) == name and not relative.is_absolute()
             and ".." not in relative.parts and name.startswith("tools/public_dtype_child_failure_phase75_receive_v1/"),
             "every source lock path in the one fixed namespace")
        raw, state = stable(root / name, pin)
        rows[name] = dict(identity=identity(raw), physical=state)
    contract_raw, contract_state = stable(HERE / "contract.json")
    need(identity(contract_raw)["sha256"] == CONTRACT_SHA256, "the complete source-owned fixed artifact contract")
    contract = json.loads(contract_raw)
    need(all(lock["files"].get(name) == pin for name, pin in contract["complete_fixed_inputs"].items())
         and lock["files"]["tools/public_dtype_child_failure_phase75_receive_v1/contract.json"] == identity(contract_raw)
         and "tools/public_dtype_child_failure_phase75_receive_v1/receive.py" in lock["files"],
         "every original helper, fixed official input, contract and executable is pinned")
    report = dict(schema="heptatorch.public.dtype-child-failure-source-readback.v1",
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
    value = dict(schema="heptatorch.public.dtype-child-failure-source-final.v1",
        complete_inputs=rows, entire_original_source_readback_equal=True,
        source_lock=identity(raw), original_native_sources_changed=False)
    save(output / "source-after.json", value)
    return value


def official(D, contract, token, output, label):
    fixed = contract["original"]
    prefix = "/actions/runs/" + str(fixed["run_id"])
    run = D.api_json(contract, prefix, token, output / (label + "-run.json"))
    jobs = D.api_json(contract, prefix + "/jobs?filter=latest&per_page=100",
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
         "the original step28 process-owner refusal remains a failure")
    need(artifacts["total_count"] == len(artifacts["artifacts"]) == 1,
         "the complete original one-artifact list")
    artifact = artifacts["artifacts"][0]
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
         and job == frozen[1]["jobs"][0] and artifact == frozen[2]["artifacts"][0],
         "all original job and artifact fields match the complete previously received official objects")
    binding = dict(run={key: run[key] for key in keys}, complete_job=job, complete_artifact=artifact)
    save(output / (label + "-binding.json"), binding)
    return binding


def selected_names(contract, members):
    selected = set(contract["source_pins"]) | set(contract["required_members"])
    for name, row in members.items():
        if row["kind"] != "file":
            continue
        if name.startswith(contract["frontend_prefix"]) or any(
                name.startswith(prefix) for prefix in contract["archived_source_prefixes"]):
            selected.add(name)
    need(all(name in members and members[name]["kind"] == "file" for name in selected),
         "all required original source and application files are present")
    limit = contract["limits"]
    need(len(selected) <= limit["maximum_export_files"]
         and all(members[name]["size"] <= limit["maximum_selected_member_bytes"] for name in selected)
         and sum(members[name]["size"] for name in selected) <= limit["maximum_selected_total_bytes"],
         "complete selected files obey the original per-file, count and total bounds")
    return sorted(selected)


def phase_scope(contract):
    phase = contract["phase"]
    return dict(phase_id=phase["id"], original_selected_count=phase["original_selected_count"],
        original_selected_bytes=phase["original_selected_bytes"],
        phase_selected_count=phase["phase_selected_count"],
        phase_selected_bytes=phase["phase_selected_bytes"],
        complete_deferred_original_scope=phase["complete_deferred_original_scope"],
        deferred_original_members_received=False, all_original_77_members_received=False,
        original_selection_limit_failure_preserved=True,
        prior_receiver=phase["prior_receiver"], original_manifest=phase["manifest_identity"],
        manifest_bytes_reemitted=False, public_dtype_qualified=False)


def selected_phase_names(contract, members, output):
    phase = contract["phase"]
    selected = set(contract["source_pins"]) | set(contract["required_members"])
    for name, row in members.items():
        if row["kind"] != "file":
            continue
        if name.startswith(contract["frontend_prefix"]) or any(
                name.startswith(prefix) for prefix in contract["archived_source_prefixes"]):
            selected.add(name)
    need(all(name in members and members[name]["kind"] == "file" for name in selected),
         "all original selected source and application members remain present")
    complete = {name: dict(bytes=members[name]["size"], sha256=members[name]["sha256"])
                for name in sorted(selected)}
    prior_raw, _ = stable(HERE / "prior-selection-reproduction.json",
                          phase["prior_selection_identity"])
    prior = json.loads(prior_raw)
    recorded = {row["path"]: dict(bytes=row["size"], sha256=row["sha256"])
                for row in prior["complete_selected_file_rows"]}
    need(prior["status"] == "COMPLETE_ORIGINAL_MANIFEST_SELECTION_LIMIT_FAILURE_REPRODUCED"
         and prior["manifest_identity"] == phase["manifest_identity"]
         and len(prior["complete_selected_file_rows"]) == len(recorded)
         and complete == recorded == phase["complete_original_scope"]
         and len(complete) == prior["selected_count"] == phase["original_selected_count"] == 77
         and sum(row["bytes"] for row in complete.values())
             == prior["selected_bytes"] == phase["original_selected_bytes"] == 78922870,
         "the entire exact original 77-file scope and original failure evidence")
    limit = contract["limits"]
    predicates = dict(file_count=len(selected) <= limit["maximum_export_files"],
        individual_size=all(members[name]["size"] <= limit["maximum_selected_member_bytes"]
                            for name in selected),
        total_size=sum(members[name]["size"] for name in selected)
                   <= limit["maximum_selected_total_bytes"])
    need(predicates == dict(file_count=True, individual_size=False, total_size=False)
         and predicates == prior["original_predicates"],
         "the original unchanged 77-file predicate still refuses this exact scope")
    original_refusal = None
    try:
        selected_names(contract, members)
    except ValueError as error:
        need(str(error) == "fixed public dtype failure receipt: complete selected files obey "
             "the original per-file, count and total bounds",
             "only the exact original selection-size refusal is retained")
        original_refusal = str(error)
    else:
        raise ValueError("the unchanged original 77-file selection unexpectedly passed")
    deferred = phase["complete_deferred_original_scope"]
    need(len(deferred) == 2
         and all(name in complete and complete[name] == pin for name, pin in deferred.items())
         and not (set(deferred) & (set(contract["source_pins"]) | set(contract["required_members"])))
         and {name: pin for name, pin in complete.items()
              if pin["bytes"] > limit["maximum_selected_member_bytes"]} == deferred,
         "only the two complete fixed oversized successful argument journals are deferred")
    phase_members = {name: row for name, row in members.items() if name not in deferred}
    phase_selected = selected_names(contract, phase_members)
    phase_complete = {name: complete[name] for name in phase_selected}
    failed_child = phase["first_failed_child"]
    need(phase_complete == phase["complete_phase_scope"]
         and len(phase_selected) == phase["phase_selected_count"] == 75
         and sum(row["bytes"] for row in phase_complete.values())
             == phase["phase_selected_bytes"] == 6605222
         and phase_complete[failed_child["path"]] == dict(
             bytes=failed_child["bytes"], sha256=failed_child["sha256"])
         and set(phase_selected) | set(deferred) == selected
         and not set(phase_selected) & set(deferred),
         "the exact disjoint 75-plus-two partition retains the whole failed child stderr")
    report = dict(schema="heptatorch.public.dtype-child-failure-phase75-selection.v1",
        status="PASS_EXACT_PHASE75_SELECTION_WITH_ORIGINAL77_FAILURE_PRESERVED",
        complete_original_selection=complete, complete_original_predicates=predicates,
        complete_original_refusal=original_refusal,
        complete_original_manifest_rows=[members[name] for name in sorted(selected)],
        selected_original_members=phase_selected, complete_phase_selection=phase_complete,
        phase_scope=phase_scope(contract), original_limits=limit,
        original_failure_reclassified=False, original_owner_predicate_changed=False,
        archived_code_executed=False, native_reexecuted=False, public_dtype_qualified=False)
    save(output / "phase-selection.json", report)
    return phase_selected, report


def save_manifest_reference(contract, manifest_raw, cache, output):
    phase = contract["phase"]
    need(identity(manifest_raw) == phase["manifest_identity"],
         "the entire freshly received original manifest matches its previously received whole identity")
    prior_raw, _ = stable(HERE / "prior-receiver-result.json", phase["prior_host_identity"])
    prior = json.loads(prior_raw)
    prior_result = prior["complete_result"]
    prior_files = prior_result["complete_transport"]["complete_files"]
    original = [row for row in prior_files if row["path"] == "original-manifest.json"]
    parts = [row for row in prior["complete_part_storage"]
             if row["path"] == "original-manifest.json"]
    need(prior["status"] == "COMPLETE" and len(original) == 1
         and original[0]["complete_identity"] == phase["manifest_identity"]
         and parts == phase["complete_prior_manifest_parts"]
         and prior_result["profile"]["run_id"] == phase["prior_receiver"]["run_id"]
         and prior_result["profile"]["job_id"] == phase["prior_receiver"]["job_id"]
         and prior_result["profile"]["head"] == phase["prior_receiver"]["head"]
         and prior_result["profile"]["attempt"] == phase["prior_receiver"]["attempt"]
         and prior_result["original_run_failure_preserved"] is True
         and prior_result["public_dtype_qualified"] is False
         and prior_result["receiver_failure_reclassified"] is False,
         "the fixed complete earlier failure receipt and all original manifest part references")
    cursor = 0
    for ordinal, part in enumerate(parts):
        need(part["index"] == ordinal and part["start"] == cursor
             and part["end"] - part["start"] == part["raw_identity"]["bytes"]
             and 0 < part["raw_identity"]["bytes"] <= contract["limits"]["raw_part_bytes"],
             "all prior original manifest parts are ordered and contiguous")
        cursor = part["end"]
    need(cursor == phase["manifest_identity"]["bytes"],
         "the prior complete original manifest references reach exact whole EOF")
    destination = cache / "original-manifest.json"
    written = write_raw(destination, manifest_raw)
    report = dict(schema="heptatorch.public.dtype-child-failure-phase75-manifest-reference.v1",
        status="COMPLETE_FRESH_MANIFEST_WITH_FIXED_PRIOR_WHOLE_BYTE_REFERENCE",
        original_manifest=phase["manifest_identity"],
        complete_prior_manifest_parts=parts,
        prior_complete_host_receipt=phase["prior_host_receipt"],
        prior_receiver=phase["prior_receiver"],
        current_manifest=dict(path=str(destination), **written),
        fresh_entire_manifest_readback=True, fresh_entire_manifest_matches_prior_identity=True,
        complete_prior_bytes_reemitted=False, cache_is_outside_export=True,
        original_failure_reclassified=False, public_dtype_qualified=False)
    save(output / "original-manifest-reference.json", report)
    return report


def receive_archive(D, Z, contract, zip_path, output, cache):
    limits = contract["limits"]
    raw, zip_physical = stable(zip_path, contract["zip"], limits["whole_ZIP_bytes"])
    rows, geometry = Z.zip_directory(raw, contract["ZIP_members"],
                                    limits["maximum_expanded_ZIP_total_bytes"])
    need(sum(row["expanded"] for row in rows) <= limits["maximum_expanded_ZIP_total_bytes"],
         "complete expanded ZIP total, including every member")
    by_name = {row["name"]: row for row in rows}
    need(by_name["manifest.json"]["expanded"] <= limits["maximum_manifest_bytes"]
         and by_name["SHA256SUMS"]["expanded"] <= limits["maximum_checksums_bytes"],
         "original bounded whole manifest and checksum members")
    with zipfile.ZipFile(zip_path, "r") as archive:
        manifest_raw = archive.read("manifest.json")
        sums = archive.read("SHA256SUMS")
    need(len(manifest_raw) == by_name["manifest.json"]["expanded"]
         and len(sums) == by_name["SHA256SUMS"]["expanded"],
         "all metadata bytes through ZIP CRC and EOF")
    need(identity(manifest_raw) == contract["phase"]["manifest_identity"],
         "complete fresh original manifest identity fixed by the actual prior receipt")
    manifest = D.parse_json(manifest_raw)
    members = D.member_table(manifest, contract)
    need(sum(row["size"] for row in members.values()
             if row["kind"] == "file" and "hardlink_to" not in row)
         == contract["original_regular_payload_bytes"],
         "the complete actual original regular-payload census")
    original_pin_rows = {}
    for name, sha256 in contract["complete_original_workflow_source_SHA256_inputs"].items():
        need(name in members and members[name]["kind"] == "file"
             and members[name]["sha256"] == sha256,
             "every complete inherited workflow source pin: " + name)
        original_pin_rows[name] = dict(bytes=members[name]["size"], sha256=sha256)
    tar_pin = dict(bytes=manifest["archive"]["size"], sha256=contract["tar_sha256"])
    need(by_name["native-evidence.tar"]["expanded"] == tar_pin["bytes"]
         and sums == (contract["tar_sha256"] + "  native-evidence.tar\n"
                      + identity(manifest_raw)["sha256"] + "  manifest.json\n").encode("ascii"),
         "both exact original checksum lines and full TAR extent")
    whole_zip = Z.whole_zip(raw, contract["ZIP_members"],
        {"native-evidence.tar": tar_pin, "manifest.json": identity(manifest_raw),
         "SHA256SUMS": identity(sums)}, limits["maximum_expanded_ZIP_total_bytes"])
    need(whole_zip["ZIP"] == contract["zip"]
         and whole_zip["geometry"] == geometry
         and whole_zip["archived_code_executed"] is False,
         "entire original ZIP, every compressed extent and all three complete member identities")
    del raw
    save(output / "complete-ZIP-readback.json", whole_zip)
    manifest_reference = save_manifest_reference(contract, manifest_raw, cache, output)
    write_raw(output / "original-SHA256SUMS", sums)
    selected, selection = selected_phase_names(contract, members, output)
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
         "all TAR headers, links, modes, payloads, selected files, padding and complete EOF")
    received = {}
    for name, destination in destinations.items():
        pin = dict(bytes=members[name]["size"], sha256=members[name]["sha256"])
        value, current = stable(destination, pin, limits["maximum_selected_member_bytes"])
        received[name] = dict(original_identity=pin, current_physical=current,
                              original_manifest_row=members[name])
    manifest_after, manifest_state = stable(cache / "original-manifest.json",
        contract["phase"]["manifest_identity"], limits["maximum_manifest_bytes"])
    need(manifest_after == manifest_raw
         and manifest_state == manifest_reference["current_manifest"]["physical"],
         "entire fresh cached manifest remains unchanged through complete TAR reception")
    del manifest_after
    zip_after = stable_digest(zip_path, contract["zip"], zip_physical)
    report = dict(schema="heptatorch.public.dtype-child-failure-complete-archive.v1",
        status="PASS_COMPLETE_ORIGINAL_ARCHIVE_AND_EXACT_PHASE75_BYTES_ONLY",
        phase_scope=phase_scope(contract),
        complete_phase_selection=identity(stable(output / "phase-selection.json")[0]),
        complete_original_manifest_reference=identity(
            stable(output / "original-manifest-reference.json")[0]),
        original_run=contract["original"], original_ZIP=contract["zip"],
        complete_ZIP_readback=whole_zip, complete_TAR=whole_tar,
        original_manifest=identity(manifest_raw), original_checksums=identity(sums),
        complete_manifest_members=len(members),
        complete_regular_payload_bytes=contract["original_regular_payload_bytes"],
        complete_source_pins=contract["source_pins"],
        complete_original_workflow_source_pins=original_pin_rows,
        selected_original_members=selected, complete_selected_files=received,
        final_original_ZIP_readback=zip_after,
        all_regular_original_members_hashed_through_EOF=True,
        links_and_metadata_verified_without_following=True,
        all_selected_files_independently_rehashed=True,
        original_failure_reclassified=False, archived_code_executed=False,
        compiler_executed=False, native_executed=False, Torch_executed=False,
        public_qualification="HOLD")
    save(output / "archive-readback.json", report)
    return manifest, members, report


def historical_member(path, roots):
    need(type(path) is str and path.startswith("/") and "\0" not in path,
         "complete original absolute path")
    candidates = []
    for label, root in roots.items():
        need(type(root) is str and root.startswith("/"), "original manifest source root")
        prefix = root.rstrip("/") + "/"
        if path.startswith(prefix):
            relative = path[len(prefix):]
            parsed = PurePosixPath(relative)
            need(str(parsed) == relative and ".." not in parsed.parts and not parsed.is_absolute(),
                 "the original path remains under its declared archive root")
            candidates.append((len(prefix), label + "/" + relative))
    need(candidates, "original absolute path belongs to a preserved archive root")
    return max(candidates)[1]


def process_diagnostic(D, contract, manifest, members, output):
    base = contract["frontend_prefix"] + "application/"
    app_name = base + "report.json"
    raw, _ = stable(output / "selected" / app_name)
    application = D.parse_json(raw)
    need(application["schema"] == "heptatorch.public.dtype-complete-execution.v1"
         and application["status"] == "FAIL_INCOMPLETE_PUBLIC_DTYPE_EXECUTION"
         and application["expected_processes"] == contract["original"]["expected_processes"]
         and application["full_frontend_qualified"] is False,
         "the exact incomplete original public application is preserved")
    records = application["records"]
    need(type(records) is list and len(records) <= contract["original"]["expected_processes"],
         "the original finite started-record population")
    rows = []
    def optional(name):
        if name not in members:
            return dict(present=False, original_member=name), None
        need(members[name]["kind"] == "file", "original process output is a regular manifest file")
        path = output / "selected" / name
        data, state = stable(path, dict(bytes=members[name]["size"], sha256=members[name]["sha256"]))
        return dict(present=True, original_member=name, identity=identity(data),
                    current_physical=state), data
    def parsed_or_error(raw):
        if raw is None:
            return dict(present=False), None
        try:
            value = D.parse_json(raw)
        except (ValueError, UnicodeError, AssertionError) as error:
            return dict(present=True, valid_JSON=False, error_type=type(error).__name__,
                        complete_error=str(error)), None
        return dict(present=True, valid_JSON=True, JSON_object=type(value) is dict), value
    for ordinal, record in enumerate(records):
        cold, kind = record["cold"], record["kind"]
        need(cold in contract["process_colds"] and kind in contract["process_kinds"]
             and ordinal == contract["process_colds"].index(cold) * len(contract["process_kinds"])
                 + contract["process_kinds"].index(kind),
             "the exact ordered original first/second and arguments/objects/pickle sequence")
        process = base + cold + "/" + kind + "-process"
        need(historical_member(record["process_directory"], manifest["source_roots"]) == process,
             "the original reported process directory maps to its complete archived directory")
        files, bytes_by_name = {}, {}
        for name in contract["process_members"]:
            files[name], bytes_by_name[name] = optional(process + "/" + name)
        owner_parse, disk_owner = parsed_or_error(bytes_by_name["owner.json"])
        request_parse, request = parsed_or_error(bytes_by_name["owner.json.request.json"])
        actual = record.get("actual")
        cleanup = actual.get("cleanup") if type(actual) is dict else None
        clauses = {
            "status_is_OWNED_PROCESS_COMPLETED": type(actual) is dict and actual.get("status") == "OWNED_PROCESS_COMPLETED",
            "returncode_type_is_exact_int": type(actual) is dict and type(actual.get("returncode")) is int,
            "returncode_equals_zero": type(actual) is dict and actual.get("returncode") == 0,
            "cleanup_complete_is_True": type(cleanup) is dict and cleanup.get("complete") is True,
            "exit_observed_before_deadline_is_True": type(actual) is dict and actual.get("exit_observed_before_deadline") is True,
            "supervisor_returncode_equals_zero": type(actual) is dict and actual.get("supervisor_returncode") == 0,
        }
        disk_checks = dict(
            whole_receipt_identity_matches=type(actual) is dict and bytes_by_name["owner.json"] is not None
                and actual.get("receipt_sha256") == identity(bytes_by_name["owner.json"])["sha256"],
            every_on_disk_receipt_field_matches=type(actual) is dict and type(disk_owner) is dict
                and all(key in actual and actual[key] == value for key, value in disk_owner.items()),
            child_stdout_claim_matches=bytes_by_name["stdout.raw"] is not None
                and record.get("actual_stdout") == identity(bytes_by_name["stdout.raw"]),
            child_stderr_claim_matches=bytes_by_name["stderr.raw"] is not None
                and record.get("actual_stderr") == identity(bytes_by_name["stderr.raw"]),
            child_stderr_is_empty=bytes_by_name["stderr.raw"] == b"",
            request_command_matches=type(request) is dict and request.get("command") == record["actual_argv"],
            request_cwd_matches=type(request) is dict and request.get("cwd") == record["runtime"],
            request_environment_matches=type(request) is dict and request.get("env") == application["environment"],
            request_qualification_seconds_matches=type(request) is dict
                and request.get("qualification_seconds") == record["qualification_seconds"] == application["qualification_seconds"],
            request_implementation_matches=type(request) is dict
                and request.get("implementation_sha256") == contract["source_pins"][
                    "upstream/tools/hia_selfhost_process_owner.py"]["sha256"],
            original_request_hash_matches=type(disk_owner) is dict
                and bytes_by_name["owner.json.request.json"] is not None
                and disk_owner.get("request_sha256") == identity(bytes_by_name["owner.json.request.json"])["sha256"])
        rows.append(dict(ordinal=ordinal, complete_original_record=record,
            complete_process_files=files,
            absent_original_process_files=[name for name, fact in files.items() if not fact["present"]],
            original_owner_JSON=owner_parse, original_request_JSON=request_parse,
            original_completed_owner_first_need_clauses=clauses,
            original_completed_owner_first_need_would_accept=all(clauses.values()),
            subsequent_original_identity_and_input_observations=disk_checks))
    result = dict(schema="heptatorch.public.dtype-child-failure-diagnostic.v1",
        status="RECEIVED_ORIGINAL_INCOMPLETE_PROCESS_EVIDENCE_WITHOUT_REEXECUTION",
        application_report=dict(original_member=app_name, **identity(raw)),
        complete_original_status=application["status"],
        original_actual_processes_started=application["actual_processes_started"],
        complete_original_traceback=application.get("traceback"),
        complete_process_records=rows,
        original_missing_files_preserved=True, original_completed_owner_unchanged=True,
        original_failure_reclassified=False, native_reexecuted=False,
        Torch_reexecuted=False, diagnosis_from_original_full_bytes_only=True,
        public_dtype_qualified=False)
    save(output / "diagnostic.json", result)
    return result


def export_complete(D, contract, output):
    limits = contract["limits"]
    need(not (output / "original-manifest.json").exists(),
         "the complete original manifest uses its fixed prior byte reference and separate fresh cache")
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
            member = "dtype-child/" + relative + ".part-" + str(part)
            role = "complete-public-dtype-original-and-receiver-bytes"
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
    inventory = dict(schema="heptatorch.public.dtype-child-failure-export.v1",
        phase_scope=phase_scope(contract),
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
    inventory_chunks = D.binary_chunks("dtype-child/complete-inventory.json", inventory_raw,
                                      "complete-public-dtype-child-inventory")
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
    receipt = dict(schema="heptatorch.public.dtype-child-failure-export-complete.v1",
        status="COMPLETE_PHASE75_FAILURE_BYTES_EXPORTED_ORIGINAL77_INCOMPLETE",
        phase_scope=phase_scope(contract),
        inventory=identity(inventory_raw), complete_file_count=len(files),
        complete_part_count=sum(len(row["complete_parts"]) for row in files),
        complete_chunk_count=len(inventory_chunks) + len(chunks),
        complete_raw_bytes_including_inventory=total_raw,
        complete_encoded_characters_including_inventory=total_encoded,
        original_failure_reclassified=False, native_reexecuted=False,
        public_dtype_qualified=False)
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
        D = frozen_module(root, "tools/public_dtype_child_failure_phase75_receive_v1/original_download.py",
            lock["files"]["tools/public_dtype_child_failure_phase75_receive_v1/original_download.py"],
            "dtype_fixed_original_complete_download")
        Z = frozen_module(root, "tools/public_dtype_child_failure_phase75_receive_v1/original_zip.py",
            lock["files"]["tools/public_dtype_child_failure_phase75_receive_v1/original_zip.py"],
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
        diagnostic = process_diagnostic(D, contract, manifest, members, output)
        after = official(D, contract, token, output, "after")
        need(before == after, "the complete original official job/artifact custody remains unchanged")
        source_after(root, lock, source, output)
        result = dict(schema="heptatorch.public.dtype-child-failure-receive-result.v1",
            status="COMPLETE_PHASE75_BYTES_READY_FOR_BOUNDED_EXPORT_ORIGINAL77_INCOMPLETE",
            phase_scope=phase_scope(contract),
            original_run=contract["original"], complete_archive_report=identity(
                stable(output / "archive-readback.json")[0]),
            complete_diagnostic=identity(stable(output / "diagnostic.json")[0]),
            original_manifest=archive["original_manifest"],
            selected_original_members=archive["selected_original_members"],
            original_application_status=diagnostic["complete_original_status"],
            complete_official_before_after_equal=True, complete_source_before_after_equal=True,
            original_failure_reclassified=False, original_owner_predicate_changed=False,
            archived_code_executed=False, compiler_executed=False, native_executed=False,
            Torch_executed=False, public_dtype_qualified=False)
        save(output / "result.json", result)
    except BaseException as error:
        original_traceback = traceback.format_exc()
        try:
            save(output / "failure.json", dict(
                schema="heptatorch.public.dtype-child-failure-receiver-failure.v1",
                status="FAIL_RECEIVER_WITH_ORIGINAL_BYTES_RETAINED",
                exception_type=type(error).__name__, complete_exception=str(error),
                complete_traceback=original_traceback, native_reexecuted=False,
                original_failure_reclassified=False, public_dtype_qualified=False))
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
                schema="heptatorch.public.dtype-child-failure-receiver-failure.v1",
                status="FAIL_COMPLETE_EXPORT_WITH_ALL_ORIGINAL_FILES_RETAINED",
                exception_type=type(error).__name__, complete_exception=str(error),
                complete_traceback=traceback.format_exc(), native_reexecuted=False,
                original_failure_reclassified=False, public_dtype_qualified=False))
        except BaseException as recording:
            error.add_note("Failure evidence write also failed: " + repr(recording))
        raise
    print(json.dumps(dict(status="PASS_EXACT_PHASE75_DTYPE_FAILURE_BYTE_RECEIPT_ONLY",
        phase_scope=phase_scope(contract),
        complete_export=receipt, original_run_remains_failed=True,
        original_owner_predicate_changed=False, archived_code_executed=False,
        native_reexecuted=False, Torch_reexecuted=False, public_dtype_qualified=False),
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
