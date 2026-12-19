#!/usr/bin/env python3
"""Receive the complete fixed failed Autograd subtree without executing its code."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import zipfile

HERE = Path(__file__).resolve(strict=True).parent

def need(value, why):
    if not value:
        raise ValueError("Autograd533 original receiver: " + why)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def load_module(name, raw):
    path = HERE / name
    spec = importlib.util.spec_from_file_location("autograd533_" + name.replace(".", "_"), path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value

def inputs(expected_lock):
    lock_path = HERE / "source-lock.json"
    lock_raw = lock_path.read_bytes()
    need(hashlib.sha256(lock_raw).hexdigest() == expected_lock, "whole fixed source lock")
    lock = json.loads(lock_raw)
    need(lock["schema"] == "heptatorch.autograd533.receiver-source-lock.v1", "fixed source-lock schema")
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

def receive(R, D, Z, contract, output, cache):
    token = os.environ.get("GH_TOKEN", "")
    need(bool(token), "read-only Actions token")
    before = R.official(D, contract, token, output, "before")
    path = cache / "original.zip"
    downloaded = D.download(contract, token, path)
    R.save(output / "download.json", dict(complete_original_ZIP=downloaded,
        original_artifact=contract["artifact_id"], native_reexecuted=False))
    raw, physical = R.stable(path, contract["zip"], contract["limits"]["whole_ZIP_bytes"])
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
    del raw
    R.save(output / "complete-ZIP-readback.json", whole_zip)
    R.write_raw(output / "original-manifest.json", manifest_raw)
    R.write_raw(output / "original-SHA256SUMS", sums)
    selected = sorted(name for name, row in members.items()
                      if name.startswith(contract["selected_prefix"]) and row["kind"] == "file")
    need(selected and set(contract["required_members"]) <= set(selected),
         "complete original failed application, Owner, request, stdout and stderr")
    total = sum(members[name]["size"] for name in selected)
    selection = dict(schema="heptatorch.autograd533.complete-subtree-selection.v1",
        original_prefix=contract["selected_prefix"], complete_file_count=len(selected),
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
    final_zip = R.stable_digest(path, contract["zip"], physical)
    after = R.official(D, contract, token, output, "after")
    need(before == after, "all original official job and artifact fields unchanged")
    result = dict(schema="heptatorch.autograd533.complete-original-subtree-receipt.v1",
        status="PASS_COMPLETE_ORIGINAL_AUTOGRAD_FAILURE_BYTES_ONLY",
        original_run=contract["original"], complete_ZIP=contract["zip"], complete_TAR=tar,
        complete_original_manifest=identity(manifest_raw), original_member_count=len(members),
        complete_original_payload_bytes=contract["original_regular_payload_bytes"],
        selected_prefix=contract["selected_prefix"], complete_selected_files=received,
        complete_selected_file_count=len(received), complete_selected_bytes=total,
        complete_actual_source_manifest_bindings=contract["source_pins"],
        original_ZIP_rehashed_after_reception=final_zip, original_failure_reclassified=False,
        original_owner_predicate_changed=False, archived_application_code_executed=False,
        native_reexecuted=False, Torch_reexecuted=False, autograd_qualified=False)
    R.save(output / "result.json", result)
    return result

def main():
    need(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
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
    Z = load_module("original_zip.py", raw["original_zip.py"])
    contract = D.parse_json(raw["contract.json"])
    need(contract["schema"] == "heptatorch.public.tensor-autograd533-failure-receive.v1"
         and os.environ["GITHUB_REPOSITORY"] == contract["repository"]
         and os.environ["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
         "exact repository, source branch and fixed original failed run")
    temp = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    output, cache = args.output.absolute(), args.cache.absolute()
    need(output == temp / "hia-autograd533-original-receipt"
         and cache == temp / "hia-autograd533-original-cache",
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
            native_reexecuted=False, autograd_qualified=False), sort_keys=True), flush=True)
        return result
    except BaseException as error:
        R.save(output / "failure.json", dict(status="FAIL_ORIGINAL_AUTOGRAD_RECEIPT",
            exception_type=type(error).__name__, exception=str(error),
            complete_traceback=traceback.format_exc(), original_failure_reclassified=False,
            native_reexecuted=False, autograd_qualified=False))
        raise

if __name__ == "__main__":
    main()
