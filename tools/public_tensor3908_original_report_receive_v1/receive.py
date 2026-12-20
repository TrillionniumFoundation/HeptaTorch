#!/usr/bin/env python3
"""Receive the fixed ordinary Tensor3908 reports and complete journals without execution."""
import argparse
import hashlib
import importlib.util
import json
import os
import resource
from pathlib import Path
import stat
import sys
import traceback
import zipfile

HERE = Path(__file__).resolve(strict=True).parent

def need(value, why):
    if not value:
        raise ValueError("Tensor3908 original receiver: " + why)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def load_module(name, raw):
    path = HERE / name
    spec = importlib.util.spec_from_file_location("tensor3908_receipt_" + name.replace(".", "_"), path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value

def inputs(expected_lock):
    lock_path = HERE / "source-lock.json"
    lock_raw = lock_path.read_bytes()
    need(hashlib.sha256(lock_raw).hexdigest() == expected_lock, "whole fixed source lock")
    lock = json.loads(lock_raw)
    need(lock["schema"] == "heptatorch.public.tensor3908.receiver-source-lock.v1", "fixed source-lock schema")
    actual = {p.name for p in HERE.iterdir() if p.is_file()}
    need(actual == set(lock["files"]) | {"source-lock.json"}, "exact complete source population")
    raw = {}
    for name, pin in lock["files"].items():
        path = HERE / name
        before = path.lstat()
        need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
             and before.st_nlink == 1, "ordinary canonical receiver input")
        value = path.read_bytes()
        after = path.lstat()
        fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_nlink", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(before, k) == getattr(after, k) for k in fields)
             and identity(value) == pin, "every whole fixed source input")
        if name.endswith(".py"):
            compile(value, str(path), "exec", dont_inherit=True, optimize=0)
        raw[name] = value
    return lock_raw, lock, raw

def official(R, D, contract, token, output, label):
    stable, save = R.stable, R.save
    fixed = contract["original"]
    prefix = "/actions/runs/" + str(fixed["run_id"])
    run = D.api_json(contract, prefix, token, output / (label + "-run.json"))
    jobs = D.api_json(contract, prefix + "/attempts/" + str(fixed["attempt"]) + "/jobs?per_page=100",
                      token, output / (label + "-jobs.json"))
    artifacts = D.api_json(contract, prefix + "/artifacts?per_page=100",
                           token, output / (label + "-artifacts.json"))
    keys = ("id", "head_sha", "run_attempt", "workflow_id", "path", "event", "status", "conclusion")
    expected = (fixed["run_id"], fixed["head"], fixed["attempt"], fixed["workflow_id"],
                fixed["path"], fixed["event"], fixed["run_status"], fixed["run_conclusion"])
    need(tuple(run[key] for key in keys) == expected
         and jobs["total_count"] == len(jobs["jobs"]) == 1,
         "the exact complete original attempt and whole job list")
    job = jobs["jobs"][0]
    need(job["id"] == fixed["job_id"] and job["run_id"] == fixed["run_id"]
         and job["run_attempt"] == fixed["attempt"] and job["head_sha"] == fixed["head"]
         and job["status"] == fixed["run_status"] and job["conclusion"] == fixed["run_conclusion"],
         "the exact original completed job")
    failures = [row for row in job["steps"] if row["conclusion"] == "failure"]
    need([row["number"] for row in failures] == fixed["failure_steps"]
         and [{key: row[key] for key in ("number", "name", "status", "conclusion")}
              for row in job["steps"]] == fixed["complete_steps"],
         "every original step name, state, conclusion and failure remains exact")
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
         "the fixed original artifact identity and originating completed run")
    frozen = [D.parse_json(stable(HERE / name)[0]) for name in
              ("original-run.json", "original-jobs.json", "original-artifacts.json")]
    need({key: run[key] for key in keys} == {key: frozen[0][key] for key in keys}
         and job == frozen[1]["jobs"][0] and artifacts == frozen[2],
         "all original job and artifact fields match the complete previously received official objects")
    binding = dict(run={key: run[key] for key in keys}, complete_job=job,
                   complete_artifact=artifact, complete_original_artifact_population=artifacts)
    save(output / (label + "-binding.json"), binding)
    return binding



def bind_public_cli_copy_source(contract, raw):
    proof = contract["original_public_cli_copy"]
    need(proof["schema"] == "heptatorch.public.tensor3908.original-public-cli-copy.v1"
         and proof["logical_original_path"] ==
             "runner-temp/hia-public-tensor-main3908-native/public-cli.json"
         and proof["captured_original_copy_path"] ==
             "runner-temp/hia-public-tensor-main3908-native-launcher/public-cli.json"
         and proof["captured_invocation_path"] ==
             "runner-temp/hia-public-tensor-main3908-native-launcher/invocation.json",
         "the original logical report and its exact archived byte-copy paths")
    workflow = raw["original-current-workflow.yml"]
    need(identity(workflow) == proof["original_workflow"]
         and proof["original_workflow"] == dict(bytes=103502,
             sha256="a9b913c80bd83427ab8e3302db392f9b053820bbed15e335f42c6d7f8c4f1366"),
         "the complete original workflow that wrote and archived the byte copy")
    blocks = [proof["complete_original_copy_source"]] + proof["complete_source_root_bindings"]
    need(len(blocks) == 4 and all(isinstance(block, str) and block
         and workflow.count(block.encode("utf-8")) == 1 for block in blocks),
         "unique complete original read_bytes/write_bytes and archive-include source")
    need(proof["complete_copy_identity"] == dict(bytes=563079,
             sha256="8b65e1792931de4c6d1a0bf3c35dd78a02f04df92fc07401d61539ece6f4215d")
         and proof["original_manifest"] == dict(bytes=16446169,
             sha256="251260fc6d8d61592c48f893a68f7bf4d17835ef9a3b52e22672253d6af0632b"),
         "the complete actually received original manifest and copied report identities")
    need(proof["required_population"] == 16 and proof["selected_population"] == 158
         and proof["selected_bytes"] == 33880354
         and proof["logical_original_path_not_archived"] is True
         and proof["original_failure_reclassified"] is False,
         "the original sixteen requirements and complete actual selection remain fixed")

def bind_public_cli_copy_manifest(contract, manifest_raw, manifest, members, selected):
    proof = contract["original_public_cli_copy"]
    need(identity(manifest_raw) == proof["original_manifest"]
         and len(members) == proof["original_manifest_member_count"] == 44386
         and manifest["requested_inputs"] == proof["complete_original_requested_inputs"]
         and manifest["missing_inputs"] == proof["complete_original_missing_inputs"],
         "every original manifest byte and its complete archive inclusion facts")
    need(proof["logical_original_path"] not in members
         and proof["captured_original_copy_path"] in selected
         and proof["captured_invocation_path"] in selected
         and len(contract["required_members"]) == len(set(contract["required_members"])) == 16,
         "the archived original copy satisfies the retained complete report requirement")
    for name, fixed in (
            (proof["captured_original_copy_path"], proof["complete_copy_identity"]),
            (proof["captured_invocation_path"], proof["complete_invocation_identity"])):
        row = members[name]
        need(row["kind"] == "file"
             and dict(bytes=row["size"], sha256=row["sha256"]) == fixed,
             "both complete original copied-report and copy-invocation manifest rows")
    actual = [dict(path=name, bytes=members[name]["size"], sha256=members[name]["sha256"])
              for name in selected]
    need(actual == proof["complete_selected_identities"]
         and len(actual) == proof["selected_population"]
         and sum(row["bytes"] for row in actual) == proof["selected_bytes"],
         "all158 complete original selected identities, including every journal and Owner file")

def bind_public_cli_copy_payload(R, D, contract, destinations):
    proof = contract["original_public_cli_copy"]
    copied, unused_copy_state = R.stable(destinations[proof["captured_original_copy_path"]],
        proof["complete_copy_identity"], contract["limits"]["maximum_selected_member_bytes"])
    invocation_raw, unused_invocation_state = R.stable(
        destinations[proof["captured_invocation_path"]],
        proof["complete_invocation_identity"], contract["limits"]["maximum_selected_member_bytes"])
    invocation = D.parse_json(invocation_raw)
    need(invocation["schema"] == "heptatorch.public-current3908.actual-cli-invocation.v1"
         and invocation["actual_launcher_result"] == identity(copied),
         "the complete original invocation records the exact copied launcher-report bytes")
    return dict(logical_original_path=proof["logical_original_path"],
        archived_original_copy_path=proof["captured_original_copy_path"],
        complete_copy_identity=identity(copied), complete_invocation_identity=identity(invocation_raw),
        original_workflow=proof["original_workflow"], original_manifest=proof["original_manifest"],
        original_report_requirement_retained=True, original_failure_reclassified=False)

def select_original_members(contract, members):
    prefixes = contract["selected_prefixes"]
    exact = contract["selected_exact_paths"]
    need(prefixes == [
        "runner-temp/hia-public-tensor-main3908-frontend/",
        "runner-temp/hia-public-tensor-main3908-native-launcher/"],
        "the two complete original Tensor application and launcher subtrees")
    need(exact == [
        "runner-temp/hia-public-dtype-frontend/qualification.json",
        "runner-temp/hia-public-tensor-main3908-native-launcher/public-cli.json"],
        "the original prerequisite and complete public launcher report")
    selected = sorted(name for name, row in members.items()
                      if row["kind"] == "file" and
                      (any(name.startswith(prefix) for prefix in prefixes) or name in exact))
    need(selected and len(selected) == len(set(selected))
         and set(contract["required_members"]) <= set(selected),
         "complete original reports and all journal, wire, Owner and observation bytes")
    for prefix in prefixes:
        need(any(name.startswith(prefix) for name in selected),
             "both complete original subtrees are present")
    need(set(exact) <= set(selected), "both independently required original whole reports")
    return selected

def receive(R, D, Z, contract, output, cache):
    token = os.environ.get("GH_TOKEN", "")
    need(bool(token), "read-only Actions token")
    before = official(R, D, contract, token, output, "before")
    path = cache / "original.zip"
    downloaded = D.download(contract, token, path)
    R.save(output / "download.json", dict(complete_original_ZIP=downloaded,
        original_artifact=contract["artifact_id"], native_reexecuted=False))
    with Z.FileBytes(path, contract["zip"], contract["limits"]["whole_ZIP_bytes"]) as raw:
        physical = raw.physical
        rows, geometry = Z.zip_directory(raw, contract["ZIP_members"],
                                        contract["limits"]["maximum_expanded_ZIP_total_bytes"])
        by_name = {row["name"]: row for row in rows}
        need(by_name["manifest.json"]["expanded"] <= contract["limits"]["maximum_manifest_bytes"]
             and by_name["SHA256SUMS"]["expanded"] <= contract["limits"]["maximum_checksums_bytes"],
             "complete bounded original metadata")
        with zipfile.ZipFile(path, "r") as archive:
            manifest_raw = archive.read("manifest.json")
            sums = archive.read("SHA256SUMS")
        manifest = D.parse_json(manifest_raw)
        members = D.member_table(manifest, contract)
        need(sum(row["size"] for row in members.values()
                 if row["kind"] == "file" and "hardlink_to" not in row)
             == contract["original_regular_payload_bytes"], "actual original whole payload census")
        tar_pin = dict(bytes=manifest["archive"]["size"], sha256=contract["tar_sha256"])
        need(by_name["native-evidence.tar"]["expanded"] == tar_pin["bytes"]
             and sums == (contract["tar_sha256"] + "  native-evidence.tar\n"
                 + identity(manifest_raw)["sha256"] + "  manifest.json\n").encode("ascii"),
             "both original checksum lines and TAR extent")
        whole_zip = Z.whole_zip(raw, contract["ZIP_members"],
            {"native-evidence.tar": tar_pin, "manifest.json": identity(manifest_raw),
             "SHA256SUMS": identity(sums)}, contract["limits"]["maximum_expanded_ZIP_total_bytes"])
        need(whole_zip["ZIP"] == contract["zip"] and whole_zip["geometry"] == geometry,
             "complete original ZIP and every member")
    R.save(output / "complete-ZIP-readback.json", whole_zip)
    R.write_raw(output / "original-manifest.json", manifest_raw)
    R.write_raw(output / "original-SHA256SUMS", sums)
    selected = select_original_members(contract, members)
    bind_public_cli_copy_manifest(contract, manifest_raw, manifest, members, selected)
    total = sum(members[name]["size"] for name in selected)
    selection = dict(schema="heptatorch.public.tensor3908.complete-subtree-selection.v1",
        original_prefixes=contract["selected_prefixes"], original_exact_paths=contract["selected_exact_paths"], complete_file_count=len(selected),
        complete_payload_bytes=total, complete_original_rows=[members[name] for name in selected],
        original_failure_reclassified=False)
    R.save(output / "selection.json", selection)
    need(len(selected) <= contract["limits"]["maximum_export_files"] - 20
         and total <= contract["limits"]["maximum_selected_total_bytes"]
         and all(members[name]["size"] <= contract["limits"]["maximum_selected_member_bytes"]
                 for name in selected), "complete selected subtree retains the original bounded limits")
    destinations = {name: output / "selected" / (format(i, "04d") + ".bin")
                    for i, name in enumerate(selected)}
    terminals = {}
    for name, destination in destinations.items():
        terminal = name
        while "hardlink_to" in members[terminal]:
            terminal = members[terminal]["hardlink_to"]
        terminals.setdefault(terminal, []).append(destination)
    visited = []
    def visitor(event, row, sink):
        if event == "begin" and row["path"] in terminals:
            visited.append(row["path"])
            return D.MultipleFiles(terminals[row["path"]])
        return None
    with zipfile.ZipFile(path, "r") as archive:
        tar = D.parse_tar(archive, manifest, members, visitor)
    need(tar == tar_pin and set(visited) == set(terminals),
         "all original TAR bytes, headers, modes, links, payloads, padding and EOF")
    received = []
    for name, destination in destinations.items():
        pin = dict(bytes=members[name]["size"], sha256=members[name]["sha256"])
        value, state = R.stable(destination, pin, contract["limits"]["maximum_selected_member_bytes"])
        received.append(dict(original_path=name, stored_path=destination.relative_to(output).as_posix(),
            identity=pin, complete_original_manifest_row=members[name],
            new_extracted_physical=state, every_original_payload_byte_received=True))
    copy_binding = bind_public_cli_copy_payload(R, D, contract, destinations)
    final_zip = R.stable_digest(path, contract["zip"], physical)
    after = official(R, D, contract, token, output, "after")
    need(before == after, "all original official job and artifact fields unchanged")
    result = dict(schema="heptatorch.public.tensor3908.complete-original-subtree-receipt.v1",
        status="PASS_COMPLETE_ORIGINAL_TENSOR3908_REPORT_BYTES_ONLY",
        original_run=contract["original"], complete_ZIP=contract["zip"], complete_TAR=tar,
        complete_original_manifest=identity(manifest_raw), original_member_count=len(members),
        complete_original_payload_bytes=contract["original_regular_payload_bytes"],
        selected_prefixes=contract["selected_prefixes"], selected_exact_paths=contract["selected_exact_paths"],
        complete_selected_files=received,
        complete_selected_file_count=len(received), complete_selected_bytes=total,
        complete_actual_source_manifest_bindings=contract["source_pins"],
        complete_original_public_cli_copy_binding=copy_binding,
        complete_bounded_ZIP_memory_profile=contract["memory_limits"],
        actual_address_space_limit=list(resource.getrlimit(resource.RLIMIT_AS)),
        complete_bounded_ZIP_readback=whole_zip["bounded_disk_readback"],
        original_ZIP_rehashed_after_reception=final_zip, original_failure_reclassified=False,
        original_owner_predicate_changed=False, archived_application_code_executed=False,
        native_reexecuted=False, Torch_reexecuted=False, public_tensor_qualified=False)
    R.save(output / "result.json", result)
    return result

def main():
    need(__debug__ and sys.implementation.name == "cpython"
         and sys.version_info[:2] == (3, 12) and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
         "CPython3.12 -I -S -B without optimization")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--phase", choices=("receive", "export"), required=True)
    parser.add_argument("--source-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True)
    args = parser.parse_args()
    lock_raw, lock, raw = inputs(args.source_lock_sha256)
    R = load_module("original_controller.py", raw["original_controller.py"])
    D = load_module("original_download.py", raw["original_download.py"])
    Z = load_module("disk_zip.py", raw["disk_zip.py"])
    contract = D.parse_json(raw["contract.json"])
    bind_public_cli_copy_source(contract, raw)
    need(contract["memory_limits"] == dict(process_address_space_bytes=536870912,
         maximum_compressed_block_bytes=1048576, maximum_expanded_block_bytes=1048576,
         original_ZIP_memory_mapped=False, original_ZIP_whole_buffer=False),
         "fixed bounded disk-only ZIP memory profile")
    address_limit = contract["memory_limits"]["process_address_space_bytes"]
    current_soft, current_hard = resource.getrlimit(resource.RLIMIT_AS)
    need(all(value == resource.RLIM_INFINITY or value >= address_limit
             for value in (current_soft, current_hard)), "never raise an existing address-space restriction")
    resource.setrlimit(resource.RLIMIT_AS, (address_limit, address_limit))
    need(contract["schema"] == "heptatorch.public.tensor3908-original-receive.v1"
         and os.environ["GITHUB_REPOSITORY"] == contract["repository"]
         and os.environ["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
         "exact repository, source branch and fixed original completed run")
    temp = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    output, cache = args.output.absolute(), args.cache.absolute()
    need(output == temp / "hia-public-tensor3908-original-receipt"
         and cache == temp / "hia-public-tensor3908-original-cache",
         "fixed isolated output and cache outside all producer sources")
    if args.phase == "export":
        output.mkdir(parents=True, exist_ok=True)
        return R.export_complete(D, contract, output)
    need(not output.exists() and not cache.exists(), "fresh original receipt directories")
    output.mkdir()
    cache.mkdir()
    try:
        source = {}
        for name, value in raw.items():
            current, state = R.stable(HERE / name, lock["files"][name])
            need(current == value, "whole receiver source before actual receipt")
            source[name] = dict(identity=identity(value), physical=state)
        R.save(output / "source-before.json", dict(complete_sources=source,
            complete_source_lock=identity(lock_raw), original_helpers_unchanged=True))
        R.save(output / "workflow-context.json", {key: os.environ.get(key) for key in
            ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF", "GITHUB_RUN_ID",
             "GITHUB_RUN_ATTEMPT", "GITHUB_JOB", "GITHUB_WORKFLOW_REF")})
        result = receive(R, D, Z, contract, output, cache)
        for name, value in raw.items():
            current, state = R.stable(HERE / name, lock["files"][name])
            need(current == value and state == source[name]["physical"],
                 "whole receiver source and physical custody unchanged")
        R.save(output / "source-after.json", dict(complete_sources=source,
            complete_source_lock=identity(lock_raw), complete_source_bytes_unchanged=True))
        print(json.dumps(dict(status=result["status"], files=result["complete_selected_file_count"],
            bytes=result["complete_selected_bytes"], original_failure_reclassified=False,
            native_reexecuted=False, public_tensor_qualified=False), sort_keys=True), flush=True)
        return result
    except BaseException as error:
        R.save(output / "failure.json", dict(status="FAIL_ORIGINAL_TENSOR3908_RECEIPT",
            exception_type=type(error).__name__, exception=str(error),
            complete_traceback=traceback.format_exc(), original_failure_reclassified=False,
            native_reexecuted=False, public_tensor_qualified=False))
        raise

if __name__ == "__main__":
    main()
