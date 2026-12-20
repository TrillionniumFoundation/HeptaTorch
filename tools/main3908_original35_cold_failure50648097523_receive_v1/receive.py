#!/usr/bin/env python3
"""Receive the fixed failed Original35 artifact; execute no archived program."""
import argparse
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import tarfile
import traceback
import zipfile
import zlib

HERE = Path(__file__).resolve(strict=True).parent
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
BLOCK = 1048576
SCHEMA = "heptatorch.main3908.original35.cold-failure50648097523"

def need(value, why):
    if not value:
        raise ValueError("fixed Original35 cold failure: " + why)

def identity(raw):
    need(type(raw) is bytes, "whole byte string")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def canonical_name(name):
    need(type(name) is str and name and "\0" not in name and "\\" not in name, "ordinary pathname")
    path = PurePosixPath(name)
    need(not path.is_absolute() and str(path) == name and not name.endswith("/")
         and all(p not in ("", ".", "..") for p in path.parts), "canonical relative pathname")
    return path

def isolated():
    need(__debug__ and sys.implementation.name == "cpython"
         and tuple(sys.version_info[:3]) == (3, 12, 3)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "CPython3.12.3 -I -S -B")

def load_module(name, raw):
    path = HERE / name
    spec = importlib.util.spec_from_file_location("cold35_" + name.replace(".", "_"), path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value

def inputs(expected_lock):
    path = HERE / "source-lock.json"
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, "ordinary source lock")
    raw_lock = path.read_bytes()
    need(all(getattr(before, key) == getattr(path.lstat(), key) for key in FIELDS)
         and hashlib.sha256(raw_lock).hexdigest() == expected_lock, "whole stable source lock")
    lock = json.loads(raw_lock)
    need(lock["schema"] == SCHEMA + ".source-lock.v1", "fixed source-lock schema")
    need({p.name for p in HERE.iterdir()} == set(lock["files"]) | {"source-lock.json"},
         "entire exact receiver directory")
    raw = {}
    for name, pin in lock["files"].items():
        need(canonical_name(name).parts == (name,), "one source filename")
        source = HERE / name
        prior = source.lstat()
        need(source.resolve(strict=True) == source and stat.S_ISREG(prior.st_mode)
             and prior.st_nlink == 1, "canonical independent source")
        value = source.read_bytes()
        need(all(getattr(prior, key) == getattr(source.lstat(), key) for key in FIELDS)
             and identity(value) == pin, "whole source identity and custody: " + name)
        if name in ("receive.py", "check_source.py", "original_controller.py",
                    "original_download.py", "original_zip.py"):
            compile(value, str(source), "exec", dont_inherit=True, optimize=0)
        raw[name] = value
    return raw_lock, lock, raw

def official(R, D, contract, token, output, label):
    fixed = contract["original"]
    prefix = "/actions/runs/" + str(fixed["run_id"])
    run = D.api_json(contract, prefix, token, output / (label + "-run.json"))
    jobs = D.api_json(contract, prefix + "/attempts/1/jobs?per_page=100",
                      token, output / (label + "-jobs.json"))
    artifacts = D.api_json(contract, prefix + "/artifacts?per_page=100",
                           token, output / (label + "-artifacts.json"))
    keys = ("id", "head_sha", "run_attempt", "workflow_id", "path", "event", "status", "conclusion")
    need(tuple(run[k] for k in keys) == (fixed["run_id"], fixed["head"], 1,
         fixed["workflow_id"], fixed["path"], "push", "completed", "failure"), "exact failed original run")
    need(jobs["total_count"] == len(jobs["jobs"]) == 1, "complete original job population")
    job = jobs["jobs"][0]
    need(job["id"] == fixed["job_id"] and job["run_id"] == fixed["run_id"]
         and job["head_sha"] == fixed["head"] and job["run_attempt"] == 1
         and job["status"] == "completed" and job["conclusion"] == "failure", "exact failed original job")
    need([row["number"] for row in job["steps"]] == fixed["complete_step_numbers"]
         and all(row["status"] == "completed" and row["conclusion"] ==
             fixed["step_conclusions"][str(row["number"])] for row in job["steps"]),
         "every original step outcome, including cold/finalize failures and skipped applications")
    need(artifacts["total_count"] == len(artifacts["artifacts"]) == 1, "whole artifact population")
    artifact = artifacts["artifacts"][0]
    need(artifact["id"] == contract["artifact_id"] and artifact["name"] == contract["artifact_name"]
         and artifact["size_in_bytes"] == contract["zip"]["bytes"]
         and artifact["digest"] == "sha256:" + contract["zip"]["sha256"]
         and artifact["expired"] is False and artifact["workflow_run"]["id"] == fixed["run_id"]
         and artifact["workflow_run"]["head_sha"] == fixed["head"], "whole fixed original artifact")
    frozen = [D.parse_json(R.stable(HERE / name)[0]) for name in
              ("original-run.json", "original-jobs.json", "original-artifacts.json")]
    need({k: run[k] for k in keys} == {k: frozen[0][k] for k in keys}
         and jobs == frozen[1] and artifacts == frozen[2], "whole frozen official jobs and artifacts")
    result = dict(run={k: run[k] for k in keys}, complete_jobs=jobs, complete_artifacts=artifacts)
    R.save(output / (label + "-binding.json"), result)
    return result

def zip_names(raw, contract):
    # Discover names only. Unchanged strict ZIP geometry/CRC/EOF verifies every member below.
    with zipfile.ZipFile(io.BytesIO(raw), "r") as archive:
        names = [row.orig_filename for row in archive.infolist()]
    need(4 <= len(names) <= contract["limits"]["maximum_ZIP_files"]
         and len(names) == len(set(names)), "bounded entire original ZIP census")
    required = set(contract["required_ZIP_members"])
    need(required <= set(names), "both original uploaded directories and four required files")
    prefix = contract["source_output_prefix"]
    for name in names:
        canonical_name(name)
        if name in required:
            continue
        need(name == prefix + "/report.json.index.json"
             or re.fullmatch(re.escape(prefix) + r"/report\.json\.parts/part-[0-9]{4}\.json", name),
             "only original source-report storage companions accompany the three archive files")
    return names

def original_row(row, maximum=None):
    need(type(row) is dict and set(row) == {"identity", "physical", "mode"}, "entire original row")
    pin, physical = row["identity"], row["physical"]
    need(type(pin) is dict and set(pin) == {"bytes", "sha256"}
         and type(pin["bytes"]) is int and pin["bytes"] >= 0
         and type(pin["sha256"]) is str and re.fullmatch("[0-9a-f]{64}", pin["sha256"]),
         "whole original length and SHA256")
    need(type(physical) is dict and set(physical) == set(FIELDS)
         and all(type(physical[key]) is int for key in FIELDS)
         and stat.S_ISREG(physical["st_mode"]) and physical["st_nlink"] >= 1
         and physical["st_size"] == pin["bytes"] and type(row["mode"]) is int
         and row["mode"] == stat.S_IMODE(physical["st_mode"]), "all seven original physical integers and mode")
    if maximum is not None:
        need(pin["bytes"] <= maximum, "original whole-file bound")
    return pin

def archive_metadata(D, contract, manifest_raw, summary_raw):
    manifest, summary = D.parse_json(manifest_raw), D.parse_json(summary_raw)
    need(set(manifest) == set(contract["manifest_keys"])
         and manifest["schema"] == "heptatorch.main3908.original35.complete-archive.v1"
         and manifest["status"] == "PASS_COMPLETE_ARCHIVE_STORAGE_ONLY"
         and manifest["execution_contract_sha256"] == contract["producer"]["contract"]["sha256"]
         and manifest["source_profile"] == "main3908"
         and manifest["candidate_source"] == contract["producer"]["candidate_source"]
         and manifest["candidate_image"] == contract["producer"]["candidate_image"],
         "whole original manifest schema and fixed source/image identities")
    root = PurePosixPath(manifest["complete_output_root"])
    need(root.is_absolute() and str(root) == manifest["complete_output_root"]
         and root.name == "main3908-original35-execution", "original output root")
    for key in ("gzip_EOF_and_full_TAR_payload_readback", "all_output_files_including_failures_preserved",
                "private_reference_environment_is_external_input", "archive_success_transfers_no_numerical_qualification"):
        need(manifest[key] is True, "original archive predicate: " + key)
    need(manifest["complete_external_installed_wheel_tree_claimed_archived"] is False,
         "original external installed-wheel boundary")
    original_row(manifest["archive"], contract["limits"]["maximum_expanded_ZIP_total_bytes"])
    files = manifest["complete_files"]
    need(type(files) is dict and type(manifest["file_count"]) is int
         and 0 < len(files) == manifest["file_count"] <= contract["limits"]["maximum_TAR_files"],
         "entire original manifest population")
    for name, row in files.items():
        canonical_name(name)
        original_row(row)
    need(manifest["uncompressed_payload_bytes"] ==
         sum(row["identity"]["bytes"] for row in files.values())
         <= contract["limits"]["maximum_expanded_TAR_bytes"], "complete original payload count")
    need(set(summary) == set(contract["summary_keys"])
         and summary["schema"] == "heptatorch.main3908.original35.archive-summary.v1"
         and summary["archive"] == manifest["archive"]["identity"]
         and summary["manifest"] == identity(manifest_raw) and summary["members"] == manifest["file_count"]
         and summary["complete_payload_bytes"] == manifest["uncompressed_payload_bytes"]
         and summary["source_profile"] == manifest["source_profile"]
         and summary["candidate_source"] == manifest["candidate_source"]
         and summary["candidate_image"] == manifest["candidate_image"]
         and summary["complete_actual_outputs_are_in_TAR"] is True
         and summary["full_TAR_download_and_member_admission_required"] is True
         and summary["inline_complete_case_reports_claimed"] is False
         and summary["original_failure_status_preserved"] is True, "entire original archive summary")
    need(summary["workflow_context"] == dict(GITHUB_REPOSITORY=contract["repository"],
         GITHUB_SHA=contract["original"]["head"], GITHUB_RUN_ID=str(contract["original"]["run_id"]),
         GITHUB_RUN_ATTEMPT="1", GITHUB_JOB="native"), "original archive workflow context")
    terminal = manifest["actual_numeric_terminal"]
    need(summary["actual_execution_status"] == (None if terminal is None else terminal["status"])
         and (terminal is None) == (manifest["terminal_identity"] is None),
         "original numerical terminal presence and status retained")
    return manifest, summary

def nested_process_paths(contract, files):
    selector = contract["nested_process_selector"]
    need(selector == dict(root="native",
         complete_leaf_names=["runner.json", "runner.stdout", "runner.stderr", "controller-failure.txt"]),
         "fixed original native supervisor and controller diagnostic leaves")
    return sorted([name for name in files if len(canonical_name(name).parts) >= 3
                   and canonical_name(name).parts[0] == selector["root"]
                   and canonical_name(name).name in selector["complete_leaf_names"]],
                  key=lambda name: PurePosixPath(name).parts)

def selection(contract, files):
    required, optional = contract["required_original_paths"], contract["optional_original_paths"]
    need(set(required) <= set(files), "all cold invocation receipts and original phase report")
    names = sorted(set(required) | (set(optional) & set(files))
                   | set(nested_process_paths(contract, files)),
                   key=lambda name: PurePosixPath(name).parts)
    need(len(names) <= contract["limits"]["maximum_export_files"] - 32, "selected population metadata reserve")
    total = 0
    for name in names:
        original_row(files[name], contract["limits"]["maximum_selected_member_bytes"])
        total += files[name]["identity"]["bytes"]
    need(total <= contract["limits"]["maximum_selected_total_bytes"], "unchanged selected whole-byte cap")
    return names, [name for name in optional if name not in files]

def original_header(name, row):
    member = tarfile.TarInfo("evidence/" + name)
    member.size = row["identity"]["bytes"]
    member.mode = row["mode"]
    member.uid = member.gid = member.mtime = 0
    member.uname = member.gname = ""
    return member.tobuf(format=tarfile.PAX_FORMAT, encoding="utf-8", errors="strict")

class GzipReader:
    """One original gzip member, bounded chunks, CRC/ISIZE and exact compressed EOF."""
    def __init__(self, path, expected, maximum):
        self.path, self.expected, self.maximum = path, expected, maximum
        self.stream = path.open("rb")
        self.before = {key:getattr(os.fstat(self.stream.fileno()), key) for key in FIELDS}
        need(stat.S_ISREG(self.before["st_mode"]) and self.before["st_nlink"] == 1
             and self.before["st_size"] == expected["bytes"], "whole retained gzip input")
        self.decoder = zlib.decompressobj(31)
        self.pending = b""
        self.ended = False
        self.compressed_hash, self.expanded_hash = hashlib.sha256(), hashlib.sha256()
        self.compressed_count = self.expanded_count = 0

    def read(self, amount):
        need(type(amount) is int and 0 < amount <= BLOCK, "bounded TAR read request")
        pieces, total = [], 0
        while total < amount and not self.ended:
            if not self.pending:
                self.pending = self.stream.read(BLOCK)
                self.compressed_count += len(self.pending)
                self.compressed_hash.update(self.pending)
                need(self.compressed_count <= self.expected["bytes"], "exact compressed input extent")
                need(self.pending, "gzip trailer and deflate EOF must precede physical EOF")
            block = self.decoder.decompress(self.pending, amount - total)
            self.pending = self.decoder.unconsumed_tail
            need(not self.decoder.unused_data, "no trailing or second gzip member")
            if block:
                pieces.append(block)
                total += len(block)
            if self.decoder.eof:
                need(not self.pending and not self.stream.read(1), "single gzip through physical EOF")
                need(dict(bytes=self.compressed_count, sha256=self.compressed_hash.hexdigest()) == self.expected,
                     "whole gzip identity, CRC32, ISIZE and EOF")
                self.ended = True
        raw = b"".join(pieces)
        self.expanded_count += len(raw)
        need(self.expanded_count <= self.maximum, "bounded expanded TAR")
        self.expanded_hash.update(raw)
        return raw

    def exact(self, amount):
        raw = self.read(amount)
        need(len(raw) == amount, "complete original TAR extent")
        return raw

    def finish(self):
        need(self.read(1) == b"" and self.ended, "gzip EOF after exact TAR record padding")
        after = {key:getattr(os.fstat(self.stream.fileno()), key) for key in FIELDS}
        need(after == self.before == {key:getattr(self.path.lstat(), key) for key in FIELDS},
             "retained gzip physical custody unchanged")
        return dict(bytes=self.expanded_count, sha256=self.expanded_hash.hexdigest())

    def close(self):
        self.stream.close()

def tar_receive(R, contract, manifest, gzip_path, output, selected):
    files = manifest["complete_files"]
    order = sorted(files, key=lambda name: PurePosixPath(name).parts)
    reader = GzipReader(gzip_path, manifest["archive"]["identity"],
                        contract["limits"]["maximum_expanded_TAR_bytes"])
    received, all_rows, position = {}, [], 0
    try:
        for ordinal, name in enumerate(order):
            row = files[name]
            header = original_header(name, row)
            need(len(header) <= BLOCK and reader.exact(len(header)) == header,
                 "exact original PAX/header/name/mode/size/owner/time in producer Path order")
            position += len(header)
            digest, count = hashlib.sha256(), 0
            target = None
            destination = output / "original" / name
            if name in selected:
                destination.parent.mkdir(parents=True, exist_ok=True)
                need(destination.resolve() == destination and not destination.exists()
                     and not destination.is_symlink(), "fresh canonical selected destination")
                target = destination.open("xb")
            try:
                while count < row["identity"]["bytes"]:
                    block = reader.exact(min(BLOCK, row["identity"]["bytes"] - count))
                    digest.update(block)
                    count += len(block)
                    if target is not None:
                        target.write(block)
                if target is not None:
                    target.flush()
                    os.fsync(target.fileno())
            finally:
                if target is not None:
                    target.close()
            pin = dict(bytes=count, sha256=digest.hexdigest())
            need(pin == row["identity"], "every original TAR payload whole SHA and EOF: " + name)
            padding = (-count) % 512
            if padding:
                need(reader.exact(padding) == b"\0" * padding, "exact zero payload padding")
            position += count + padding
            all_rows.append(dict(ordinal=ordinal, path=name, identity=pin,
                                 original_mode=row["mode"], selected=name in selected))
            if name in selected:
                original, physical = R.stable(destination, pin,
                    contract["limits"]["maximum_selected_member_bytes"])
                need(identity(original) == pin, "every selected original independently read back")
                received[name] = dict(identity=pin, original_physical=row["physical"],
                    original_mode=row["mode"], received_physical=physical, path="original/" + name)
        tail = 1024 + (-(position + 1024)) % 10240
        need(reader.exact(tail) == b"\0" * tail, "two TAR EOF blocks and original record padding")
        complete_tar = reader.finish()
        need(set(received) == set(selected), "every required and present optional original received")
        result = dict(schema=SCHEMA + ".complete-TAR-readback.v1",
            complete_original_gzip=manifest["archive"]["identity"], complete_computed_TAR=complete_tar,
            original_TAR_whole_hash_was_not_separately_pinned=True,
            complete_original_manifest=identity(R.stable(output / "original-manifest.json")[0]),
            complete_member_count=len(all_rows), complete_members=all_rows,
            producer_Path_component_order=True, exact_PAX_headers_and_modes=True,
            all_payloads_hashed=True, only_selected_payloads_saved=True,
            exact_gzip_CRC_ISIZE_single_member_EOF=True, exact_TAR_EOF=True,
            complete_selected=received, archived_code_executed=False,
            original_failure_reclassified=False, runtime_qualified=False)
        R.save(output / "complete-TAR-readback.json", result)
        return result
    finally:
        reader.close()

def diagnose(R, D, contract, output, manifest, selected):
    prefix = "invocations/original-public-eight-phases/"
    originals = {name:R.stable(output / "original" / name,
                 manifest["complete_files"][name]["identity"])[0] for name in selected}
    intent = D.parse_json(originals[prefix + "intent.json"])
    result = D.parse_json(originals[prefix + "result.json"])
    phase = D.parse_json(originals["phase-cold.json"])
    need(phase["schema"] == "heptatorch.main3908.original35.execution-phase.v1"
         and phase["phase"] == "cold" and phase["status"] == "FAIL"
         and phase["execution_contract_sha256"] == contract["producer"]["contract"]["sha256"]
         and type(phase["error"]) is str and bool(phase["error"]), "complete original failed cold phase")
    for key in ("name", "argv", "cwd", "explicit_outer_deadline_seconds", "workflow_context",
                "environment_inherited", "complete_environment_claimed",
                "outer_wrapper_is_not_an_original_inner_process"):
        need(intent[key] == result[key], "intent/result immutable field: " + key)
    need(intent["name"] == "original-public-eight-phases" and intent["started"] is False
         and intent["exit_code"] is None and result["started"] is True
         and result["cwd"] == phase["repository"] and result["explicit_outer_deadline_seconds"] is None
         and result["environment_inherited"] is True and result["complete_environment_claimed"] is False
         and result["outer_wrapper_is_not_an_original_inner_process"] is True,
         "original outer invocation and its unchanged scope")
    argv = result["argv"]
    need(len(argv) == 13 and argv[1:4] == ["-I", "-S", "-B"]
         and argv[4] == phase["repository"] + "/tools/runtime_cli/current.py"
         and argv[5:7] == ["--profile", "main3908"] and argv[7] == "--baseline-root"
         and argv[9] == "--upstream-root"
         and argv[11:] == ["--output", manifest["complete_output_root"] + "/native"],
         "original public eight-phase command")
    for key, value in dict(GITHUB_REPOSITORY=contract["repository"],
             GITHUB_SHA=contract["original"]["head"], GITHUB_RUN_ID=str(contract["original"]["run_id"]),
             GITHUB_RUN_ATTEMPT="1", GITHUB_JOB="native").items():
        need(result["workflow_context"][key] == value and phase["workflow_context"][key] == value,
             "original process/phase context association")
    need(result["stdout"] == identity(originals[prefix + "stdout.bin"])
         and result["stderr"] == identity(originals[prefix + "stderr.bin"])
         and phase["complete_outer_invocations"] == [result],
         "arbitrary original stream bytes and complete process receipt association")
    if "complete-execution.json" in originals:
        terminal_raw = originals["complete-execution.json"]
        need(identity(terminal_raw) == manifest["terminal_identity"]
             and D.parse_json(terminal_raw) == manifest["actual_numeric_terminal"],
             "entire original failed terminal agrees with archive manifest")
    value = dict(schema=SCHEMA + ".diagnostic.v1", status="PASS_COMPLETE_ORIGINAL_FAILURE_BYTES_ONLY",
        original_phase_status=phase["status"], original_phase_error=phase["error"],
        complete_original_intent=intent, complete_original_outer_process=result,
        complete_original_stdout=identity(originals[prefix + "stdout.bin"]),
        complete_original_stderr=identity(originals[prefix + "stderr.bin"]),
        outer_wrapper_stderr_path="original/" + prefix + "stderr.bin",
        original_stream_bytes_not_decoded_or_rewritten=True, underlying_failure_cause_inferred=False,
        complete_nested_diagnostic_originals=[dict(path="original/" + name,
            identity=manifest["complete_files"][name]["identity"]) for name in selected
            if canonical_name(name).parts[0] == "native"],
        complete_nested_process_paths=nested_process_paths(contract, manifest["complete_files"]),
        original_phase_reports_are_not_assumed_successful=True,
        public_launcher_report_present="native/public-cli.json" in originals,
        actual_original_success_claimed=False, original_failure_reclassified=False,
        original_owner_predicates_changed=False, native_reexecuted=False, Torch_reexecuted=False,
        public_qualification="HOLD")
    R.save(output / "diagnostic.json", value)
    return value

def receive(R, D, Z, contract, output, cache):
    token = os.environ.get("GH_TOKEN", "")
    need(bool(token), "read-only Actions token")
    before = official(R, D, contract, token, output, "before")
    zip_path = cache / "original.zip"
    downloaded = D.download(contract, token, zip_path)
    R.save(output / "download.json", dict(complete_original_ZIP=downloaded,
           original_artifact=contract["artifact_id"], native_reexecuted=False))
    raw, physical = R.stable(zip_path, contract["zip"], contract["limits"]["whole_ZIP_bytes"])
    names = zip_names(raw, contract)
    rows, geometry = Z.zip_directory(raw, names, contract["limits"]["maximum_expanded_ZIP_total_bytes"])
    table = {row["name"]:row for row in rows}
    need(sum(row["expanded"] for row in rows) <= contract["limits"]["maximum_expanded_ZIP_total_bytes"],
         "all ZIP member bodies obey bounded aggregate expansion")
    ap = contract["archive_prefix"] + "/"
    need(table[ap + "complete-archive.json"]["expanded"] <= contract["limits"]["maximum_manifest_bytes"]
         and table[ap + "archive-summary.json"]["expanded"] <= 16384,
         "whole original manifest and summary bounds")
    whole = Z.whole_zip(raw, names, {}, contract["limits"]["maximum_expanded_ZIP_total_bytes"], output=cache)
    need(whole["ZIP"] == contract["zip"] and whole["geometry"] == geometry,
         "whole ZIP geometry, every member CRC and compressed EOF")
    del raw
    R.save(output / "complete-ZIP-readback.json", whole)
    member_root = cache / "complete-members"
    manifest_raw = R.stable(member_root / ap / "complete-archive.json",
                           maximum=contract["limits"]["maximum_manifest_bytes"])[0]
    summary_raw = R.stable(member_root / ap / "archive-summary.json", maximum=16384)[0]
    R.write_raw(output / "original-manifest.json", manifest_raw)
    R.write_raw(output / "original-archive-summary.json", summary_raw)
    manifest, summary = archive_metadata(D, contract, manifest_raw, summary_raw)
    need(whole["complete_members"][ap + "complete-evidence.tar.gz"]["identity"] ==
         manifest["archive"]["identity"], "original manifest binds complete gzip member")
    selected, missing = selection(contract, manifest["complete_files"])
    R.save(output / "selection.json", dict(complete_original_manifest=identity(manifest_raw),
        required_paths=contract["required_original_paths"], optional_paths=contract["optional_original_paths"],
        native_phase_reports=contract["native_phase_reports"],
        nested_process_selector=contract["nested_process_selector"],
        nested_process_paths=nested_process_paths(contract, manifest["complete_files"]),
        selected=[dict(path=name, **manifest["complete_files"][name]) for name in selected],
        absent_optional_paths=missing, original_file_count=manifest["file_count"],
        original_payload_bytes=manifest["uncompressed_payload_bytes"],
        selected_raw_bytes=sum(manifest["complete_files"][name]["identity"]["bytes"] for name in selected),
        no_missing_required_path_waived=True))
    tar_result = tar_receive(R, contract, manifest, member_root / ap / "complete-evidence.tar.gz",
                             output, selected)
    diagnose(R, D, contract, output, manifest, selected)
    final_zip = R.stable_digest(zip_path, contract["zip"], physical)
    after = official(R, D, contract, token, output, "after")
    need(before == after, "complete original official records unchanged after reception")
    result = dict(schema=SCHEMA + ".receipt.v1",
        status="PASS_COMPLETE_ORIGINAL_COLD_FAILURE_BYTES_ONLY",
        original_run=contract["original"], original_ZIP=contract["zip"],
        original_manifest=identity(manifest_raw), complete_computed_TAR=tar_result["complete_computed_TAR"],
        original_archive_files=manifest["file_count"], complete_selected=tar_result["complete_selected"],
        complete_selected_file_count=len(selected),
        complete_selected_bytes=sum(manifest["complete_files"][name]["identity"]["bytes"] for name in selected),
        absent_optional_paths=missing, complete_final_ZIP_readback=final_zip,
        complete_original_diagnostic=identity(R.stable(output / "diagnostic.json")[0]),
        original_failure_reclassified=False, original_owner_predicates_changed=False,
        actual_archived_code_executed=False, actual_native_reexecuted=False, actual_Torch_reexecuted=False,
        runtime_qualified=False, full_original_qualification=False)
    R.save(output / "result.json", result)
    return result

def main():
    isolated()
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
    need(contract["schema"] == SCHEMA + ".receive-contract.v1"
         and os.environ["GITHUB_REPOSITORY"] == contract["repository"]
         and os.environ["GITHUB_REF"] == "refs/heads/hia/continuation-20261215",
         "fixed repository, branch and receipt contract")
    temp = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    output, cache = args.output.absolute(), args.cache.absolute()
    need(output == temp / "hia-main3908-original35-cold50648097523-receipt"
         and cache == temp / "hia-main3908-original35-cold50648097523-cache", "fixed independent output/cache")
    if args.phase == "export":
        output.mkdir(parents=True, exist_ok=True)
        try:
            return R.export_complete(D, contract, output)
        except BaseException as error:
            original = traceback.format_exc()
            try:
                R.save(output / "export-failure.json", dict(status="FAIL_COMPLETE_BOUNDED_EXPORT",
                    exception_type=type(error).__name__, exception=str(error), complete_traceback=original,
                    all_prior_original_bytes_preserved=True, original_failure_reclassified=False))
            except BaseException as recording:
                error.add_note("Complete export failure recording also failed: " + repr(recording))
            raise
    need(not output.exists() and not cache.exists(), "one fresh original receipt attempt")
    output.mkdir()
    cache.mkdir()
    try:
        source = {}
        for name, value in raw.items():
            current, state = R.stable(HERE / name, lock["files"][name])
            need(current == value, "whole current receiver source")
            source[name] = dict(identity=identity(value), physical=state)
        R.save(output / "source-before.json", dict(complete_sources=source,
               complete_source_lock=identity(lock_raw), original_helpers_unchanged=True))
        R.save(output / "workflow-context.json", {key:os.environ.get(key) for key in
            ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_REF", "GITHUB_RUN_ID",
             "GITHUB_RUN_ATTEMPT", "GITHUB_JOB", "GITHUB_WORKFLOW_REF")})
        result = receive(R, D, Z, contract, output, cache)
        for name, value in raw.items():
            current, state = R.stable(HERE / name, lock["files"][name])
            need(current == value and state == source[name]["physical"], "whole source after readback")
        R.save(output / "source-after.json", dict(complete_sources=source,
               complete_source_lock=identity(lock_raw), complete_source_bytes_unchanged=True))
        print(json.dumps(dict(status=result["status"], files=result["complete_selected_file_count"],
              bytes=result["complete_selected_bytes"], original_failure_reclassified=False,
              runtime_qualified=False), sort_keys=True), flush=True)
        return result
    except BaseException as error:
        original = traceback.format_exc()
        try:
            R.save(output / "failure.json", dict(status="FAIL_FIXED_ORIGINAL_COLD_FAILURE_RECEIPT",
                exception_type=type(error).__name__, exception=str(error), complete_traceback=original,
                all_prior_original_bytes_preserved=True, original_failure_reclassified=False,
                native_reexecuted=False, runtime_qualified=False))
        except BaseException as recording:
            error.add_note("Complete failure recording also failed: " + repr(recording))
        raise

if __name__ == "__main__":
    main()
