#!/usr/bin/env python3
"""Read the complete authenticated recovery archive and export its whole diagnostic result."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import sys
import types
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def save(path, value):
    with path.open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def helpers(contract, output):
    path = ROOT / contract["helper"]["path"]
    original = path.read_bytes()
    need(identity(original) == {key: contract["helper"][key] for key in ("bytes", "sha256")},
         "entire original audited artifact recovery helper")
    ledger_raw = (HERE / "helper-edits.json").read_bytes()
    ledger = json.loads(ledger_raw)
    before = ledger["original_function"].encode("utf-8")
    after = ledger["current_function"].encode("utf-8")
    need(ledger["schema"] == "heptatorch.typed3104.report-export.helper-root-label-inverse.v1"
         and original.count(before) == 1 and before.count(b'{"runner-temp", "workspace"}') == 2
         and after == before.replace(b'{"runner-temp", "workspace"}', b'{"diagnostic", "workspace"}'),
         "only the two exact archive root-label sets change")
    derived = original.replace(before, after, 1)
    need(identity(derived) == ledger["derived"] and derived.count(after) == 1
         and derived.replace(after, before, 1) == original, "whole original helper source inverse")
    old_nodes, new_nodes = ast.parse(original).body, ast.parse(derived).body
    need(len(old_nodes) == len(new_nodes), "complete helper top-level node count")
    changes = []
    for old, new in zip(old_nodes, new_nodes):
        if ast.dump(old, include_attributes=False) != ast.dump(new, include_attributes=False):
            need(isinstance(old, ast.FunctionDef) and isinstance(new, ast.FunctionDef)
                 and old.name == new.name == "member_table", "all other complete helper AST nodes unchanged")
            changes.append(old.name)
    need(changes == ["member_table"], "single exact root-label receiving function")
    module = types.ModuleType("complete_recovery_archive_report_helpers")
    module.__file__ = str(path)
    exec(compile(derived, str(path) + ":diagnostic-root-only", "exec", dont_inherit=True, optimize=0),
         module.__dict__)
    (output / "original-helper.py").write_bytes(original)
    (output / "derived-helper.py").write_bytes(derived)
    (output / "helper-edits.json").write_bytes(ledger_raw)
    need(path.read_bytes() == original, "whole original helper remains unchanged")
    return module, dict(original=identity(original), derived=identity(derived),
                        complete_original_source_inverse=True, changed_AST_nodes=changes,
                        whole_archive_checks_unchanged=True)


def read_archive(zip_path, contract, helper, output):
    with zipfile.ZipFile(zip_path, "r") as archive:
        infos = archive.infolist()
        wanted = {"native-evidence.tar", "manifest.json", "SHA256SUMS"}
        need(len(infos) == 3 and {row.filename for row in infos} == wanted
             and all(row.filename == row.orig_filename and not row.is_dir()
                     and not (row.flag_bits & 1) for row in infos),
             "all three exact unencrypted recovery archive ZIP members")
        save(output / "original-ZIP-central-directory.json",
             [dict(name=row.filename, bytes=row.file_size, compressed_bytes=row.compress_size,
                   CRC=row.CRC, flags=row.flag_bits, compression=row.compress_type) for row in infos])
        need(archive.getinfo("manifest.json").file_size <= contract["maximum_metadata_bytes"]
             and archive.getinfo("SHA256SUMS").file_size <= 1024,
             "bounded complete original metadata")
        manifest_raw, sums = archive.read("manifest.json"), archive.read("SHA256SUMS")
        manifest = helper.parse_json(manifest_raw)
        need(0 < len(manifest["members"]) <= contract["maximum_members"]
             and set(manifest["source_roots"]) == set(contract["root_labels"]),
             "entire original recovery member population and root labels")
        tar = manifest["archive"]
        bound = dict(contract, members=len(manifest["members"]), tar_sha256=tar["sha256"],
                     source_roots=manifest["source_roots"])
        members = helper.member_table(manifest, bound)
        need(sums == (tar["sha256"] + "  native-evidence.tar\n"
                      + hashlib.sha256(manifest_raw).hexdigest() + "  manifest.json\n").encode("ascii")
             and archive.getinfo("native-evidence.tar").file_size == tar["size"],
             "exact complete original checksum lines and ZIP/TAR extent")
        (output / "original-manifest.json").write_bytes(manifest_raw)
        (output / "original-SHA256SUMS").write_bytes(sums)
        destinations = {}
        for name in contract["selected_reports"]:
            need(name in members and members[name]["kind"] == "file"
                 and "hardlink_to" not in members[name]
                 and 0 < members[name]["size"] <= contract["maximum_report_bytes"],
                 "each entire independent diagnostic report exists in the authenticated manifest")
            destinations[name] = output / "selected" / Path(name).name
        visited = []
        def visitor(event, row, sink):
            if event == "begin" and row["path"] in destinations:
                visited.append(row["path"])
                return helper.MultipleFiles([destinations[row["path"]]])
            return None
        whole = helper.parse_tar(archive, manifest, members, visitor)
        need(set(visited) == set(destinations) and len(visited) == len(destinations),
             "all complete selected report payloads materialized exactly once")
    selected = {}
    for name, path in destinations.items():
        fact = helper.file_identity(path)
        need(fact == dict(bytes=members[name]["size"], sha256=members[name]["sha256"]),
             "each complete selected report rehashed independently through EOF")
        selected[name] = dict(identity=fact, original_member=members[name], saved=str(path))
    return dict(archive=whole, manifest=identity(manifest_raw), checksums=identity(sums),
                members=len(members), complete_selected_reports=selected,
                every_original_regular_member_hashed_through_EOF=True,
                all_original_modes_links_times_and_headers_checked=True,
                whole_ZIP_CRC_and_TAR_EOF=True, archived_source_executed=False), destinations


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--zip", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "Python -I -S -B with assertions")
    output, zip_path = args.output.absolute(), args.zip.absolute()
    need(not output.exists() and not zip_path.exists(), "fresh whole-report export destinations")
    output.mkdir(parents=True)
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    contract_raw = (HERE / "source-contract.json").read_bytes()
    contract = json.loads(contract_raw)
    need(contract["schema"] == "heptatorch.typed3104.failure-recovery-report-export.v1",
         "fixed original successful recovery export scope")
    (output / "source-contract.json").write_bytes(contract_raw)
    (output / "export-source.py").write_bytes(Path(__file__).read_bytes())
    helper, helper_proof = helpers(contract, output)
    token = os.environ.pop("GITHUB_TOKEN")
    run = helper.api_json(contract, "/actions/runs/" + str(contract["run_id"]), token,
                          output / "official-recovery-run.json")
    jobs = helper.api_json(contract, "/actions/runs/" + str(contract["run_id"]) + "/jobs?per_page=100",
                           token, output / "official-recovery-jobs.json")
    artifact = helper.api_json(contract, "/actions/artifacts/" + str(contract["artifact_id"]),
                               token, output / "official-recovery-artifact.json")
    need(run["id"] == contract["run_id"] and run["head_sha"] == contract["run_head"]
         and run["path"] == contract["workflow_path"] and run["status"] == "completed"
         and run["conclusion"] == "success" and run["run_attempt"] == 1,
         "exact successful read-only recovery run and original attempt")
    need(jobs["total_count"] == len(jobs["jobs"]) == 1
         and jobs["jobs"][0]["id"] == contract["job_id"]
         and jobs["jobs"][0]["run_id"] == contract["run_id"]
         and jobs["jobs"][0]["status"] == "completed" and jobs["jobs"][0]["conclusion"] == "success",
         "entire original successful recovery job list")
    need(artifact["id"] == contract["artifact_id"] and not artifact["expired"]
         and artifact["size_in_bytes"] == contract["zip"]["bytes"]
         and artifact["digest"] == "sha256:" + contract["zip"]["sha256"]
         and artifact["workflow_run"]["id"] == contract["run_id"]
         and artifact["workflow_run"]["head_sha"] == contract["run_head"],
         "complete actual recovery artifact transport identity")
    zip_fact = helper.download(contract, token, zip_path)
    del token
    archive_proof, selected = read_archive(zip_path, contract, helper, output)
    original = helper.parse_json(selected[contract["console_report"]].read_bytes())
    session = helper.parse_json(selected[contract["selected_reports"][1]].read_bytes())
    reference = helper.parse_json(selected[contract["selected_reports"][2]].read_bytes())
    need(original["schema"] == "heptatorch.typed3104-complete2487-failure.complete-recovery.v1"
         and original["status"] == "PASS_COMPLETE_TYPED3104_COMPLETE2487_FIRST_SESSION_FAILURE_BYTE_RECOVERY"
         and original["qualification"] == "failed-run-byte-recovery-only"
         and original["original_run"] == contract["original_failed_run"]
         and original["original_job"] == contract["original_failed_job"]
         and original["original_run_conclusion"] == "failure"
         and original["original_failure_reclassified"] is False
         and original["native_or_Torch_executed"] is False
         and original["failed_poststate_inferred"] is False
         and original["typed3104_qualified"] is False
         and original["public_acceptance_promoted"] is False,
         "the entire recovered result keeps its failed-native scope")
    need(original["observed_failure"]["complete_first_session_readback"] == session
         and original["observed_failure"]["complete_original3104_reference_readback"] == reference,
         "the one whole console report contains both complete separately retained diagnostic reports")
    result = dict(schema="heptatorch.typed3104.whole-recovery-report-export.v1",
        status="PASS_COMPLETE_RECOVERY_ARCHIVE_AND_WHOLE_REPORT_READBACK",
        successful_recovery_run=contract["run_id"], successful_recovery_job=contract["job_id"],
        recovery_artifact=contract["artifact_id"], recovery_zip=zip_fact,
        complete_archive_readback=archive_proof, complete_helper_derivation=helper_proof,
        whole_console_report=archive_proof["complete_selected_reports"][contract["console_report"]],
        complete_original_native_failure_preserved=True,
        original_report_fields_removed=False, diagnostic_report_summarized=False,
        original_diagnostic_JSONL_and_all_Owners_retained_in_original_recovery_artifact=True,
        archived_source_executed=False, compiler_executed=False, native_or_Torch_executed=False,
        original_failure_reclassified=False, missing_poststate_inferred=False,
        typed3104_qualified=False, public_acceptance_promoted=False)
    save(output / "export-readback.json", result)
    for name, path in ((contract["console_report"], selected[contract["console_report"]]),
                       ("export-readback.json", output / "export-readback.json")):
        for record in helper.binary_chunks(name, path.read_bytes(), "complete-original-recovery-report-no-fields-removed"):
            print(json.dumps(record, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
