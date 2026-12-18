#!/usr/bin/env python3
"""Receive one fixed failed native artifact; inspect original bytes without replay."""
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


def require(ok, reason):
    if not ok:
        raise AssertionError("fixed current3424 original link-failure receipt: " + reason)


def emit(value):
    print(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False), flush=True)


def canonical_path(root, relative):
    require(type(relative) is str and relative and "\\" not in relative and "\0" not in relative,
            "complete relative input name")
    parsed = PurePosixPath(relative)
    require(not parsed.is_absolute() and str(parsed) == relative
            and all(part not in ("", ".", "..") for part in parsed.parts), "canonical relative input")
    path = root.joinpath(*parsed.parts)
    require(path.resolve(strict=True) == path, "ordinary input without any symlink component")
    return path


def apply_transaction(transaction):
    before = transaction["complete_original"].encode()
    ledger, current = transaction["ledger"], before
    require(identity(before) == ledger["original"], "whole declared original construction source")
    for edit in ledger["edits"]:
        old, new, at = edit["before"].encode(), edit["after"].encode(), edit["at"]
        require(old and new and current.count(old) == 1 and current.find(old) == at
                and identity(current) == edit["original"], "whole source forward context and identity")
        current = current[:at] + new + current[at + len(old):]
        require(identity(current) == edit["current"], "whole intermediate construction identity")
    require(current == transaction["current"].encode() and identity(current) == ledger["current"],
            "entire constructed output")
    global_inverse = coordinate_inverse = current
    for edit in reversed(ledger["edits"]):
        old, new, at = edit["before"].encode(), edit["after"].encode(), edit["at"]
        require(global_inverse.count(new) == 1 and coordinate_inverse[at:at + len(new)] == new,
                "entire source inverse contexts")
        global_inverse = global_inverse.replace(new, old, 1)
        coordinate_inverse = coordinate_inverse[:at] + old + coordinate_inverse[at + len(new):]
    require(global_inverse == coordinate_inverse == before, "independent whole global and coordinate inverses")
    return current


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
            and run["status"] == "completed" and run["conclusion"] == "failure",
            "complete official original failed run identity")
    require(jobs["total_count"] == len(jobs["jobs"]) == 1, "whole original single-job page")
    job = jobs["jobs"][0]
    require(job["id"] == contract["job_id"] and job["run_id"] == run["id"]
            and job["head_sha"] == contract["run_head"] and job["run_attempt"] == 1
            and job["name"] == "native" and job["status"] == "completed"
            and job["conclusion"] == "failure", "complete original failed native job")
    require(len(job["steps"]) == len(contract["expected_steps"]) == 18,
            "all eighteen original steps including noncontiguous post steps")
    for actual, expected in zip(job["steps"], contract["expected_steps"]):
        require({key: actual[key] for key in expected} == expected,
                "each exact original step name, noncontiguous number and conclusion")
    require(artifacts["total_count"] == len(artifacts["artifacts"]) == 1, "whole original artifact page")
    artifact = artifacts["artifacts"][0]
    require(artifact["id"] == contract["artifact_id"] and artifact["name"] == contract["artifact_name"]
            and artifact["size_in_bytes"] == contract["zip"]["bytes"]
            and artifact["digest"] == "sha256:" + contract["zip"]["sha256"]
            and artifact["expired"] is False and artifact["workflow_run"]["id"] == run["id"]
            and artifact["workflow_run"]["head_sha"] == contract["run_head"]
            and artifact["workflow_run"]["head_branch"] == contract["branch"],
            "exact original failed artifact and complete ZIP identity")
    return dict(run=run, jobs=jobs, artifacts=artifacts)


def source_proof(lock_sha, output, controls=False):
    require(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
            and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,
            "isolated CPython3.12 -I -S -B with enabled assertions")
    require(re.fullmatch("[0-9a-f]{64}", lock_sha) is not None, "whole source-lock SHA256")
    lock_path = HERE / "source-lock.json"
    lock_raw, lock_physical = read_stable(lock_path)
    require(len(lock_raw) <= 2097152 and identity(lock_raw)["sha256"] == lock_sha,
            "entire workflow-pinned source lock")
    lock = json.loads(lock_raw)
    require(lock["schema"] == "heptatorch.current3424.link-failure-relay.source-lock.v1"
            and type(lock["files"]) is dict and P_PATH in lock["files"] and R_PATH in lock["files"],
            "complete relay input lock")
    sources, facts = {}, {}
    for name, expected in sorted(lock["files"].items()):
        path = canonical_path(ROOT, name)
        raw, physical = read_stable(path, expected)
        sources[name] = raw
        facts[name] = dict(identity=identity(raw), physical={key: str(v) for key, v in physical.items()})
        if name.endswith(".py"):
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    prefix = HERE.relative_to(ROOT).as_posix()
    modules = []
    module_names = ((P_PATH, "fixed_original_ZIP_reader"), (R_PATH, "fixed_original_download_codec"),
        (prefix + "/archive_reader.py", "complete_original_gzip_TAR_reader"),
        (prefix + "/elf_readback.py", "complete_original_ELF_reader"),
        (prefix + "/original_inspect_stack.py", "unchanged_original_stack_inspector"))
    for name, module_name in module_names:
        module = types.ModuleType(module_name)
        module.__file__ = str(ROOT / name)
        exec(compile(sources[name], module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
        modules.append(module)
    P, R, A, E, inspector = modules
    require(P.parse_json(lock_raw) == lock, "strict duplicate-free source lock")
    contract = P.parse_json(sources[prefix + "/source-contract.json"])
    construction = P.parse_json(sources[prefix + "/source-construction.json"])
    actual = P.parse_json(sources[prefix + "/actual-failure.json"])
    copied, original = P.definitions(sources[prefix + "/receive.py"]), P.definitions(sources[P_PATH])
    require(set(construction["copied_original_definitions"]) == {"need", "identity", "read_stable"},
            "exact three complete original bootstrap helpers")
    for name, row in construction["copied_original_definitions"].items():
        require(copied[name] == original[name] == row["complete_source"].encode(),
                "whole copied bootstrap helper unchanged: " + name)
    reconstructed = construction["complete_header"] + "".join(
        row["complete_source"] + "\n" for row in construction["complete_bootstrap_order"])
    reconstructed += construction["complete_new_literal"]
    require(reconstructed.encode() == sources[prefix + "/receive.py"],
            "whole new producer exactly reconstructed, including every suffix")
    for file_name in ("archive_reader.py", "elf_readback.py", "original_inspect_stack.py"):
        require(sources[prefix + "/" + file_name] ==
                construction["complete_other_modules"][file_name].encode(),
                "complete explicitly constructed module: " + file_name)
    require(apply_transaction(construction["ELF_diagnostic_preservation_transaction"]) ==
            sources[prefix + "/elf_readback.py"], "complete diagnostic refusal-preservation inverse")
    require(contract["run_id"] == actual["run_id"] == 50328845936
            and contract["job_id"] == actual["job_id"] == 155250850243
            and contract["run_head"] == actual["run_head"] ==
                "cbf60a2142ccf4df53cd70bb7b18c9e419b4ffa0"
            and contract["artifact_id"] == actual["artifact_id"] == 17251502116,
            "one exact original failed run/job/head/artifact")
    require(contract["zip"] == actual["zip"] == dict(bytes=84722306,
            sha256="bcfb26d83595c4b4dc31286d0c6c4a6f4b920ba3eafcf3e031d53df1703c15bd")
            and contract["gzip"] == actual["gzip"] == dict(bytes=85428729,
            sha256="7de6a3d097c0d46d9078fe67630546eb1f2b5ec0c6acbda5173697b064bb4c0d")
            and contract["complete_original_file_count"] == 2628,
            "whole official ZIP and original gzip identities, exact whole census")
    original_contract = P.parse_json(sources[contract["original_contract_path"]])
    expected_pins = {}
    workspace = contract["original_workspace"]
    for root, key in ((workspace + "/.toolchain/public32-fixed-base/", "base_inputs"),
                      (workspace + "/" + contract["original_namespace"] + "/", "local_inputs"),
                      (workspace + "/", "repository_inputs")):
        for path, expected in original_contract[key].items():
            require(root + path not in expected_pins, "unique original fixed input")
            expected_pins[root + path] = expected
    expected_pins[workspace + "/" + contract["original_namespace"] + "/contract.json"] = identity(
        sources[contract["original_contract_path"]])
    require(expected_pins == contract["original_source_pins"] and len(expected_pins) == 248,
            "all original native input pins derived from the complete original contract")
    plan = P.parse_json(sources[contract["original_plan_path"]])
    require(plan["source"] == contract["source"] and plan["units_planned"] == 62
            and len(plan["unit_roster"]) == 62
            and contract["unit_sources"] == [dict(name=r["name"], source=r["source"])
                                            for r in plan["unit_roster"]],
            "whole original sixty-two-unit plan and all original source byte pins")
    original_log = sources[contract["original_log_path"]]
    observed_archives = []
    for line in original_log.decode("utf-8").splitlines():
        if '"PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"' not in line or "{" not in line:
            continue
        value = P.parse_json(line[line.index("{"):].encode())
        observed_archives.append(value)
    require(observed_archives == [contract["original_archive_log_receipt"]],
            "entire original log contains exactly the pinned original gzip receipt")
    require(contract["limits"] == P.parse_json(sources[contract["original_relay_contract_path"]])["limits"]
            and contract["limits"]["maximum_encoded_characters"] == 16777216
            and contract["limits"]["chunk_characters"] == 16384
            and contract["selected_original_file_count"] == len(contract["required_members"])
            and contract["zip_members"] == ["complete-evidence.tar.gz", "complete-archive.json"],
            "all original relay budgets and the complete exact output plan")
    zip_controls = P.receiver_controls() if controls else None
    archive_controls = A.controls() if controls else None
    if controls:
        require(zip_controls["positive_count"] == 3 and zip_controls["rejection_count"] == 12
                and len(archive_controls["positives"]) == 2 and len(archive_controls["refusals"]) == 8,
                "all original ZIP and new finite whole archive controls")
    workflow_raw, workflow_physical = read_stable(ROOT / contract["current_workflow"])
    workflow = P.parse_json(workflow_raw)
    require(workflow["permissions"] == dict(contents="read", actions="read")
            and workflow["jobs"]["relay"]["timeout-minutes"] == 30
            and lock_sha in workflow["jobs"]["relay"]["steps"][1]["run"],
            "complete current read-only workflow and exact source-lock pin")
    for name, raw in sources.items():
        require(read_stable(ROOT / name, identity(raw))[0] == raw, "whole fixed input stable after imports")
    require(read_stable(lock_path) == (lock_raw, lock_physical)
            and read_stable(ROOT / contract["current_workflow"]) == (workflow_raw, workflow_physical),
            "complete source lock and workflow remain physically unchanged")
    report = dict(schema="heptatorch.current3424.link-failure-relay.source-admission.v1",
        status="PASS_COMPLETE_FIXED_LINK_FAILURE_RELAY_SOURCE_ONLY",
        source_lock=identity(lock_raw), complete_fixed_inputs=facts,
        complete_workflow=identity(workflow_raw),
        copied_original_helpers={name: identity(copied[name]) for name in ("need", "identity", "read_stable")},
        complete_generic_ZIP_controls=zip_controls, complete_archive_controls=archive_controls,
        complete_source_reconstructed=True, original_helpers_changed=False,
        original_run=contract["run_id"], original_artifact=contract["artifact_id"],
        original_native_conclusion="failure", source_only=True,
        current_run=int(os.environ["GITHUB_RUN_ID"]), current_head=os.environ["GITHUB_SHA"],
        archived_code_executed=False, compiler_executed=False, linker_executed=False,
        native_executed=False, Torch_executed=False, original_report_bytes_received=False,
        first_linker_refusal_proven=False, runtime_qualified=False, qualification="HOLD")
    P.save(output / "source-proof.json", report)
    return P, R, A, E, inspector, contract, report, sources


def receive_archive(P, A, contract, zip_path, output):
    zip_raw = read_stable(zip_path, contract["zip"])[0]
    zip_report = P.whole_zip(zip_raw, contract["zip_members"],
        {"complete-evidence.tar.gz": contract["gzip"]}, contract["gzip"]["bytes"], output)
    del zip_raw
    require(zip_report["member_count"] == 2 and zip_report["ZIP"] == contract["zip"],
            "entire exact original two-member ZIP")
    metadata_raw = read_stable(output / "complete-members/complete-archive.json")[0]
    require(len(metadata_raw) <= contract["limits"]["maximum_manifest_bytes"],
            "complete original archive metadata within the unchanged bound")
    archive = P.parse_json(metadata_raw)
    A.rows_and_extent(archive, contract["complete_original_file_count"])
    require(archive["archive"] == contract["gzip"]
            and set(archive["complete_fixed_inputs"]) == set(contract["original_source_pins"]),
            "complete original gzip and every fixed input record")
    for name, expected in contract["original_source_pins"].items():
        fact = archive["complete_fixed_inputs"][name]
        require(dict(bytes=fact["bytes"], sha256=fact["sha256"]) == expected
                and fact["stat"]["st_size"] == expected["bytes"]
                and stat.S_ISREG(fact["stat"]["st_mode"])
                and stat.S_IMODE(fact["stat"]["st_mode"]) == fact["mode"],
                "whole original fixed input identity and regular-file metadata: " + name)
    rows = {row["path"]: row for row in archive["complete_files"]}
    require(set(contract["required_members"]) <= set(rows), "every entire selected original exists")
    for name, expected in contract["known_original_pins"].items():
        require(name in rows and rows[name]["identity"] == expected,
                "original archive ledger agrees with independently fixed bytes: " + name)
    total_selected = sum(rows[name]["identity"]["bytes"] for name in contract["required_members"])
    require(total_selected <= contract["limits"]["maximum_selected_original_bytes"]
            and all(rows[name]["identity"]["bytes"] <= contract["limits"]["maximum_member_bytes"]
                    for name in contract["required_members"]),
            "every complete selected member and their aggregate remain within original bounds")
    tar_report = A.materialize_and_receive(P, archive,
        output / "complete-members/complete-evidence.tar.gz", contract["gzip"],
        contract["complete_original_file_count"], sorted(contract["required_members"]),
        output, output / "selected")
    tar_report["complete_original_archive_metadata_identity"] = identity(metadata_raw)
    tar_report["original_fixed_input_records_verified"] = len(contract["original_source_pins"])
    tar_report["all_fixed_input_payloads_independently_identified_within_TAR"] = False
    P.save(output / "complete-ZIP-readback.json", zip_report)
    P.save(output / "complete-TAR-readback.json", tar_report)
    return archive, rows, zip_report, tar_report


def original_report_bindings(P, contract, sources, rows, output):
    def raw(name):
        return read_stable(output / "selected" / name, rows[name]["identity"])[0]
    build_raw = raw("cold/a/native/build.json")
    require(build_raw == sources[contract["original_build_path"]],
            "whole original native build report equals the earlier complete official log stream")
    build = P.parse_json(build_raw)
    linker_build = P.parse_json(raw("linker16/build.json"))
    require(raw("linker16/build.json") == sources[contract["original_linker_build_path"]],
            "whole actual linker rebuild report equals its previous complete stream")
    require(build["status"] == contract["actual_build_status"]
            and build["error"] == "native tool refused: link"
            and build["source_sha256"] == contract["source"]["sha256"]
            and len(build["processes"]) == 63 and len(build["units"]) == 62,
            "original first-cold linker failure is preserved")
    link = build["processes"][-1]
    require(link["name"] == "link" and link["started"] is True and link["exit_code"] == 2
            and link["stdout_EOF"] is True and link["stderr_EOF"] is True
            and link["stdout_bytes"] == link["stderr_bytes"] == 0
            and link["timeout_seconds"] == 120 and link["environment"] == {"PATH": ""},
            "complete actual native linker arguments, failure and both EOFs")
    require(raw("cold/a/native/link.stdout") == raw("cold/a/native/link.stderr") == b""
            and identity(raw("cold/a/native/link.request.bin")) ==
                dict(bytes=link["input_bytes"], sha256=link["input_sha256"]),
            "full original link stdin/stdout/stderr rather than digest-only claims")
    plan = P.parse_json(sources[contract["original_plan_path"]])
    require(raw("cold/a/native/manifest.json") == plan["manifest_raw"].encode()
            and identity(raw("cold/a/native/manifest.json")) == plan["manifest_identity"],
            "whole manifest is the original exact planned manifest")
    derived_builder = raw("cold/a/native/complete-recorded-image16-builder.py")
    argument = P.parse_json(raw("cold/a/native/complete-native-argument-derivation.json"))
    require(argument == build["actual_process_recording_derivation"]
            and identity(derived_builder) == argument["current"]
            and argument["all_original_native_acceptance_predicates_preserved"] is True,
            "complete actual builder source and original argument derivation")
    linker_source = raw("linker16/linker.hepta")
    recovery = P.parse_json(sources[contract["linker_source_recovery_path"]])
    require(linker_source == apply_transaction(recovery["complete_source_derivation"])
            and identity(linker_source) == recovery["derived"]
            and recovery["original_relocation_cap"] == 32768,
            "complete actual numerical linker source, all original transforms and unchanged cap")
    admission = P.parse_json(raw("linker16/source-admission.json"))
    require(admission["schema"] == "heptatorch.linker-image16.source.v1"
            and admission["source_sha256"] == identity(linker_source)["sha256"]
            and admission["original_sha256"] == recovery["original"]["sha256"]
            and admission["functions"] == 44 and admission["unchanged_function_count"] == 41
            and admission["complete_source_inverse"] is True
            and admission["original_object_module_stack_and_relocation_checks_preserved"] is True
            and admission["native_executed"] is False,
            "whole original successful image16 source admission without native-application qualification")
    require(identity(raw("linker16/generator-session-linker-image16")) == link["tool_identity"]
            == contract["linker"], "whole actual rebuilt linker binary read as inert bytes only")
    require(P.parse_json(raw("custody/result.json"))["earlier_failure_conclusions_changed"] is False
            and P.parse_json(raw("run.json"))["status"] == contract["actual_run_status"]
            and P.parse_json(raw("cold/result.json"))["status"] == contract["actual_cold_status"],
            "all original run/cold/custody failure conclusions remain unchanged")
    report = dict(schema="heptatorch.current3424.link-failure-relay.original-report-bindings.v1",
        status="PASS_COMPLETE_ORIGINAL_FAILED_REPORT_AND_TOOL_BYTES",
        complete_original_build=identity(build_raw), complete_actual_linker_source=identity(linker_source),
        complete_actual_linker_binary=link["tool_identity"], complete_original_manifest=plan["manifest_identity"],
        complete_actual_recorded_builder=identity(derived_builder),
        complete_original_request=identity(raw("cold/a/native/link.request.bin")),
        complete_original_argument_derivation=argument, complete_original_linker_source_admission=admission,
        original_failed_link_process=link, original_successful_compiler_children=62,
        original_fixed_input_records=248, actual_object_bytes_received=True,
        first_native_linker_refusal_proven=False, original_failure_changed=False,
        archived_code_executed=False, compiler_executed=False, linker_executed=False,
        native_executed=False, runtime_qualified=False, qualification="HOLD")
    P.save(output / "complete-original-report-bindings.json", report)
    return build, plan, report


def export_complete(P, R, contract, rows, output):
    streams = []
    for name in contract["required_members"]:
        data = read_stable(output / "selected" / name, rows[name]["identity"])[0]
        streams.append(dict(member="original-tar/" + name, role="current3424-link-failure-original-file",
            origin="original-tar", original_member=name, identity=identity(data), raw=data))
    data = read_stable(output / "complete-members/complete-archive.json")[0]
    streams.append(dict(member="original-zip/complete-archive.json",
        role="current3424-link-failure-original-ZIP-metadata", origin="original-zip",
        original_member="complete-archive.json", identity=identity(data), raw=data))
    for name in contract["complete_ELF_report_paths"] + contract["complete_receiving_proof_paths"]:
        data = read_stable(output / name)[0]
        streams.append(dict(member="current-proof/" + name, role="current3424-complete-link-failure-proof",
            origin="receiver-proof", original_member=name, identity=identity(data), raw=data))
    require(len(streams) == contract["complete_stream_count"] - 1
            and len({row["member"] for row in streams}) == len(streams),
            "all original source/object bytes and all complete receiving proofs exactly once")
    inventory = dict(schema="heptatorch.current3424.link-failure-relay.inventory.v1",
        status="COMPLETE_FIXED_ORIGINAL_LINK_FAILURE_STREAM_INVENTORY",
        original_run=contract["run_id"], original_job=contract["job_id"], original_head=contract["run_head"],
        original_artifact=contract["artifact_id"], original_ZIP=contract["zip"], original_gzip=contract["gzip"],
        complete_original_TAR_file_count=contract["selected_original_file_count"],
        complete_original_ZIP_metadata_files=1, complete_object_reports=62,
        complete_stream_count_including_inventory=contract["complete_stream_count"],
        complete_streams=[{key: row[key] for key in ("member", "role", "origin", "original_member", "identity")}
                          for row in streams],
        complete_export_raw_bytes_excluding_inventory=sum(row["identity"]["bytes"] for row in streams),
        all2628_original_payloads_and_headers_verified=True, all248_original_input_records_verified=True,
        all62_complete_unit_sources_and_all62_ELF_bytes_transmitted=True,
        original_report_payloads_changed=False, original_report_payloads_truncated=False,
        complete_raw_TAR_transmitted=False, complete_original_ZIP_transmitted=False,
        archived_code_executed=False, compiler_executed=False, linker_executed=False,
        native_executed=False, Torch_executed=False, first_native_linker_refusal_proven=False,
        original_failure_reclassified=False, qualification="HOLD")
    P.save(output / "complete-export-inventory.json", inventory)
    data = read_stable(output / "complete-export-inventory.json")[0]
    streams.append(dict(member="current-proof/complete-export-inventory.json",
        role="current3424-complete-link-failure-proof", origin="receiver-proof",
        original_member="complete-export-inventory.json", identity=identity(data), raw=data))
    total_raw = sum(row["identity"]["bytes"] for row in streams)
    require(total_raw <= contract["limits"]["maximum_total_export_bytes"],
            "complete total export within unchanged original raw bound before emitting")
    chunks, encoded = [], 0
    for row in streams:
        require(row["identity"]["bytes"] <= contract["limits"]["maximum_member_bytes"],
                "every complete stream within original whole-member bound")
        records = R.binary_chunks(row["member"], row["raw"], row["role"])
        encoded += sum(len(record["encoded"]) for record in records)
        require(encoded <= contract["limits"]["maximum_encoded_characters"],
                "unchanged aggregate16MiB encoded budget before any binary payload emission")
        chunks.extend(records)
    for record in chunks:
        emit(record)
    report = dict(complete_streams=len(streams),
        complete_original_TAR_files=contract["selected_original_file_count"],
        complete_original_ZIP_metadata_files=1, complete_ELF_reports=62,
        complete_export_raw_bytes=total_raw, complete_encoded_characters=encoded,
        complete_export_inventory=identity(data), complete_12_field_chunks=len(chunks),
        chunk_characters=16384, all_capacities_checked_before_first_chunk=True,
        no_original_payload_truncated=True)
    P.save(output / "complete-export-receipt.json", report)
    return report


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--source-lock-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    require(output.resolve(strict=True) == output, "canonical fresh read-only evidence output")
    source_output = output if args.check_only else output / "source-admission"
    source_output.mkdir(parents=True, exist_ok=True)
    try:
        P, R, A, E, inspector, contract, source_report, sources = source_proof(
            args.source_lock_sha256, source_output, args.check_only)
        if args.check_only:
            emit(source_report)
            return
        token = os.environ.pop("GITHUB_TOKEN")
        try:
            before = official(R, contract, token, output / "official/before")
            zip_path = output / "original-failed-artifact.zip"
            R.download(contract, token, zip_path)
            archive, rows, zip_report, tar_report = receive_archive(P, A, contract, zip_path, output)
            build, plan, bindings = original_report_bindings(P, contract, sources, rows, output)
            request = read_stable(output / "selected/cold/a/native/link.request.bin",
                                  contract["known_original_pins"]["cold/a/native/link.request.bin"])[0]
            def source_read(name, expected):
                require(rows[name]["identity"] == expected, "original archived HIA source is independently pinned")
                return read_stable(output / "selected" / name, expected)[0]
            objects, summary = E.inspect_request(request, build, plan, source_read, inspector)
            require(len(objects) == 62, "every original object has a complete report")
            for name, report in zip(contract["complete_ELF_report_paths"], objects):
                P.save(output / name, report)
            P.save(output / "complete-original-ELF-summary.json", summary)
            after = official(R, contract, token, output / "official/after")
        finally:
            del token
        require(before == after, "all original official metadata values unchanged across complete receipt")
        custody = dict(schema="heptatorch.current3424.link-failure-relay.official-custody.v1",
            before=before, after=after, every_original_record_unchanged=True,
            fixed_original_run=contract["run_id"], fixed_original_job=contract["job_id"],
            fixed_original_head=contract["run_head"], fixed_original_artifact=contract["artifact_id"],
            actual_original_conclusion="failure", archived_code_executed=False,
            native_reexecuted=False, compiler_reexecuted=False, linker_reexecuted=False,
            original_failure_changed=False, qualification="HOLD")
        P.save(output / "complete-official-custody.json", custody)
        exported = export_complete(P, R, contract, rows, output)
        result = dict(schema="heptatorch.current3424.link-failure-relay.result.v1",
            status="PASS_COMPLETE_FIXED_FAILED_NATIVE_ARTIFACT_BYTES_ONLY",
            current_run=int(os.environ["GITHUB_RUN_ID"]), current_head=os.environ["GITHUB_SHA"],
            fixed_original_run=contract["run_id"], fixed_original_job=contract["job_id"],
            fixed_original_head=contract["run_head"], fixed_original_artifact=contract["artifact_id"],
            original_failure_preserved=True, whole_fixed_ZIP=contract["zip"], whole_fixed_gzip=contract["gzip"],
            whole_ZIP_received=True, all2628_original_payloads_verified=True,
            complete_object_count=62, complete_original_request=bindings["complete_original_request"],
            actual_ELF_summary_status=summary["status"],
            complete_actual_relocation_count=summary["complete_actual_relocation_count"],
            first_native_linker_refusal_proven=False, complete_export=exported,
            original_report_payloads_changed=False, original_report_payloads_truncated=False,
            archived_code_executed=False, compiler_executed=False, linker_executed=False,
            native_executed=False, Torch_executed=False, runtime_qualified=False, qualification="HOLD")
        P.save(output / "result.json", result)
        emit(result)
    except BaseException:
        with (output / "failure.txt").open("xb") as stream:
            stream.write(traceback.format_exc().encode())
        raise


if __name__ == "__main__":
    main()
