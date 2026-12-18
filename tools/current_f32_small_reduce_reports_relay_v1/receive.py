#!/usr/bin/env python3
"""Read the fixed successful Owner69 reports artifact and relay ten original whole files."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve(strict=True).parent
ROOT = HERE.parents[1]
CONTRACT_ID = {"bytes":142215,"sha256":"01eab0c1d94258e030fd3b8ead2795aaa0f63ddccb39e1ef7deeb3a6b733806f"}
ORIGINAL_PATH = "tools/current_f32_small_reduce_failure_recovery_v1/receive.py"
ORIGINAL_ID = {"bytes":70540,"sha256":"090ecf3932305631fe95d73bca71017f346aa1581ec49e4222669c2f1f4ac0ab"}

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



def original_module():
    raw, physical = read_stable(ROOT / ORIGINAL_PATH, ORIGINAL_ID)
    module = types.ModuleType("fixed_complete_owner69_original_read_only_receiver")
    module.__file__ = str(ROOT / ORIGINAL_PATH)
    exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module, physical


def recovery_contract(P, contract, capsule):
    fixed = contract["actual_recovery"]
    actual = capsule["complete_official"]
    run = P.parse_json(actual["run"].encode("utf-8"))
    jobs = P.parse_json(actual["jobs"].encode("utf-8"))
    artifacts = P.parse_json(actual["artifacts"].encode("utf-8"))
    need(capsule["run"] == fixed["run_id"] == 50235045834
         and capsule["head"] == fixed["run_head"] == "bd7016466c44b12c60dc671c85de2fe8129d951a"
         and run["status"] == "completed" and run["conclusion"] == "failure"
         and jobs["total_count"] == len(jobs["jobs"]) == 3
         and artifacts["total_count"] == len(artifacts["artifacts"]) == 3,
         "complete actual three-group failure metadata, without upgrading the aggregate run")
    reports = [row for row in jobs["jobs"] if row["id"] == fixed["job_id"]]
    need(len(reports) == 1 and reports[0]["status"] == "completed"
         and reports[0]["conclusion"] == "success"
         and reports[0]["name"] == "Owner69 complete original group (reports)"
         and [(row["number"], row["status"], row["conclusion"]) for row in reports[0]["steps"]] ==
             [(1,"completed","success"),(2,"completed","success"),(3,"completed","success"),
              (4,"completed","success"),(5,"completed","success"),(6,"completed","skipped"),
              (7,"completed","success"),(14,"completed","success"),(15,"completed","success")],
         "the actual reports job completed its entire original receipt and upload")
    return dict(repository=contract["repository"], **fixed,
        expected_run_metadata=run, expected_jobs=jobs["jobs"],
        expected_artifacts_metadata=artifacts["artifacts"])


def source_proof(P, output):
    output.mkdir(parents=True, exist_ok=False)
    contract_raw, contract_physical = read_stable(HERE / "source-contract.json", CONTRACT_ID)
    contract = P.parse_json(contract_raw)
    ledger_raw, ledger_physical = read_stable(HERE / "source-edits.json")
    ledger = P.parse_json(ledger_raw)
    need(contract["schema"] == "heptatorch.owner69.complete-critical-reports-relay.contract.v1"
         and contract["current_namespace"] == HERE.relative_to(ROOT).as_posix()
         and contract["complete_reports_file_count"] == 274
         and contract["complete_reports_bytes"] == 74656095
         and contract["critical_original_file_count"] == 10
         and contract["critical_original_file_bytes"] == 3164169
         and contract["whole_archive_member_count"] == 363
         and contract["limits"] == dict(read_only_job_minutes=30,
             maximum_all_archive_raw_bytes=201326592, maximum_archive_files=384,
             maximum_member_bytes=67108864, maximum_complete_proof_bytes=1048576,
             maximum_encoded_characters=4194304, original_maximum_encoded_characters=16777216,
             chunk_characters=16384)
         and contract["execution"] == dict(archived_code=False, compiler=False, native=False,
             Torch=False, original_qualifier_reexecuted=False)
         and contract["original_predicates_changed"] is False
         and contract["original_failure_reclassified"] is False
         and contract["all274_reports_received_by_host"] is False
         and contract["public_qualification"] == "HOLD", "exact separate bounded whole-report relay")
    own_names = {"receive.py", "source-contract.json", "complete-original-census.json",
                 "actual-recovery.json", "README.md"}
    need(ledger["source_contract"] == CONTRACT_ID
         and set(ledger["current_sources"]) == {contract["current_namespace"] + "/" + n for n in own_names}
         and ledger["fixed_original_source_pins"] == contract["fixed_original_source_pins"]
         and len(ledger["fixed_original_source_pins"]) == 8,
         "entire new and unchanged original source populations")
    states, complete = {}, {}
    pins = {**ledger["current_sources"], **ledger["fixed_original_source_pins"]}
    for name, expected in sorted(pins.items()):
        P.canonical_member(name)
        raw, physical = read_stable(ROOT / name, expected)
        states[str(ROOT / name)] = dict(identity=identity(raw), physical=physical)
        complete[name] = raw
        destination = output / "complete-current-sources" / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as stream:
            stream.write(raw)
        need(read_stable(destination)[0] == raw, "complete independent source copy")
        if name.endswith(".py"):
            compile(raw, str(ROOT / name), "exec", dont_inherit=True, optimize=0)
    own_raw = complete[contract["current_namespace"] + "/receive.py"]
    own_defs, old_defs = P.definitions(own_raw), P.definitions(complete[ORIGINAL_PATH])
    need(set(ledger["copied_complete_helpers"]) == {"need", "identity", "read_stable"},
         "all three complete bootstrap helpers")
    for name, pin in ledger["copied_complete_helpers"].items():
        need(own_defs[name] == old_defs[name] and identity(own_defs[name]) == pin,
             "unchanged entire original bootstrap helper: " + name)
    assembled = ledger["program_header"].encode("utf-8")
    for name in ("need","identity","read_stable"):
        assembled += old_defs[name] + b"\n\n"
    assembled += ledger["new_functions_and_entrypoint"].encode("utf-8")
    need(assembled == own_raw, "complete new module assembled from entire frozen bootstrap helpers and literal new functions")
    census_raw = complete[contract["current_namespace"] + "/complete-original-census.json"]
    capsule_raw = complete[contract["current_namespace"] + "/actual-recovery.json"]
    need(identity(census_raw) == contract["complete_census"]
         and identity(capsule_raw) == contract["complete_actual_recovery_capsule"],
         "complete actual original census and actual terminal recovery metadata")
    census = P.parse_json(census_raw)
    reports = census["entire_disjoint_group_population"]["reports"]
    need(census["all_group_files"] == 313 and census["all_group_bytes"] == 110484732
         and census["original_file_count"] == 60655 and census["original_file_bytes"] == 3478850611
         and census["selected_members_truncated"] is False
         and reports["file_count"] == contract["complete_reports_file_count"]
         and reports["file_bytes"] == contract["complete_reports_bytes"]
         and {name: row["identity"] for name, row in reports["files"].items()} ==
             contract["complete_report_identities"],
         "all 274 whole report identities come from the fully decoded actual shared census")
    names = contract["whole_archive_members"]
    need(len(names) == len(set(names)) == 363 and names == sorted(names)
         and len(contract["known_archive_member_pins"]) == 293,
         "complete expected reports artifact population and prior whole-file pins")
    d = contract["whole_archive_members_derivation"]
    derived = [group + "/" + name for group in ("source", "received") for name in d["source_and_received_each"]]
    derived += ["received/" + name for name in d["received_additional"]]
    derived += ["received/official-" + label + "-" + name for label in ("before", "after")
                for name in d["official_before_and_after_each"]]
    derived += ["received/complete-members/" + name for name in d["complete_metadata_members"]]
    derived += ["received/selected/" + name for name in reports["files"]]
    need(sorted(derived) == names and len(derived) == len(set(derived)),
         "complete exact archive names derived from original source and all 274 report names")
    actual_contract = recovery_contract(P, contract, P.parse_json(capsule_raw))
    old_contract, helper, old_states, old_proof = P.source_proof(output / "complete-original-source-gate")
    need(old_contract["run_id"] == contract["original_failure"]["run_id"]
         and old_contract["job_id"] == contract["original_failure"]["job_id"]
         and old_contract["run_head"] == contract["original_failure"]["run_head"]
         and old_contract["artifact_id"] == contract["original_failure"]["artifact_id"]
         and old_contract["zip"] == contract["original_failure"]["zip"]
         and old_proof["status"] == "PASS_COMPLETE_OWNER69_READ_ONLY_RECEIVER_SOURCES_ONLY",
         "the entire original source gate and original bounds execute unchanged")
    workflow_raw, workflow_physical = read_stable(ROOT / contract["current_workflow"])
    workflow = P.parse_json(workflow_raw)
    job = workflow["jobs"]["relay"]
    need(workflow["permissions"] == {"contents":"read","actions":"read"}
         and set(workflow["jobs"]) == {"relay"} and "strategy" not in job and "env" not in job
         and job["runs-on"] == "ubuntu-24.04" and job["timeout-minutes"] == 30
         and len(job["steps"]) == 6
         and job["steps"][0]["uses"] == "actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803"
         and job["steps"][0]["with"]["persist-credentials"] is False
         and all(job["steps"][i]["uses"] == "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"
                 for i in (3,4)), "one bounded read-only six-step workflow")
    expected_pins = {**pins, contract["current_namespace"] + "/source-edits.json": identity(ledger_raw)}
    need(job["steps"][1]["run"] == ledger["workflow_pin_prefix"]
         + json.dumps(expected_pins, sort_keys=True, indent=2) + ledger["workflow_pin_suffix"],
         "complete literal workflow source gate pins every old and new byte before executing it")
    states.update(old_states)
    states[str(HERE / "source-edits.json")] = dict(identity=identity(ledger_raw), physical=ledger_physical)
    states[str(ROOT / contract["current_workflow"])] = dict(identity=identity(workflow_raw), physical=workflow_physical)
    proof = dict(schema="heptatorch.owner69.complete-critical-reports-relay.source-proof.v1",
        status="PASS_COMPLETE_OWNER69_REPORTS_RELAY_SOURCES_ONLY",
        source_contract=CONTRACT_ID, source_ledger=identity(ledger_raw),
        complete_current_sources=states, copied_complete_helpers=ledger["copied_complete_helpers"],
        entire_original_source_gate=old_proof,
        entire_expected_archive_names=names, known_archive_member_pins=contract["known_archive_member_pins"],
        entire_actual_shared_census=identity(census_raw), entire_actual_terminal_capsule=identity(capsule_raw),
        actual_reports_archive_received=False, archived_code_executed=False, compiler_executed=False,
        native_executed=False, Torch_executed=False, original_qualifier_reexecuted=False,
        original_predicates_changed=False, original_failure_reclassified=False, public_qualification="HOLD")
    P.save(output / "source-proof.json", proof)
    return contract, actual_contract, helper, states, old_contract, census, proof


def validate_original_proofs(P, contract, old_contract, expected_census, root, zip_proof):
    def whole(name):
        raw, physical = read_stable(root / "received" / name)
        return raw, physical, P.parse_json(raw)
    _, _, census = whole("complete-fixed-group-census.json")
    need(census["all_group_bytes"] == expected_census["all_group_bytes"]
         and census["all_group_files"] == expected_census["all_group_files"]
         and census["original_file_bytes"] == expected_census["original_file_bytes"]
         and census["original_file_count"] == expected_census["original_file_count"]
         and census["selected_members_truncated"] is False
         and census["entire_disjoint_group_population"]["reports"] ==
             expected_census["entire_disjoint_group_population"]["reports"]
         and census["entire_disjoint_group_population"]["sources"] ==
             expected_census["entire_disjoint_group_population"]["sources"],
         "complete actual cross-group populations, retaining original report physical identities")
    for name, row in census["entire_disjoint_group_population"]["manifest"]["files"].items():
        need(row["identity"] == expected_census["entire_disjoint_group_population"]["manifest"]["files"][name]["identity"],
             "same complete original manifest metadata bytes")
    _, _, previous_zip = whole("complete-fixed-ZIP-readback.json")
    need(previous_zip["ZIP"] == old_contract["zip"] and previous_zip["member_count"] == 4
         and previous_zip["complete_ZIP_received"] is True
         and previous_zip["every_compressed_member_through_deflate_EOF"] is True
         and previous_zip["every_retained_member_rehashed_in_full"] is True,
         "retained complete original 754 MB artifact receipt, without redownloading or rerunning it")
    _, _, tar = whole("complete-fixed-TAR-readback.json")
    need(tar["original_file_count"] == tar["original_manifest_file_count"] == 60655
         and tar["original_regular_file_bytes"] == 3478850611 and tar["selected_file_count"] == 274
         and tar["all_original_payloads_whole_rehashed"] is True
         and tar["all_original_names_modes_order_and_sizes_verified"] is True
         and tar["whole_TAR"]["complete_XZ_CRC64_and_EOF"] is True
         and tar["whole_TAR"]["entire_TAR_including_end_records_and_padding_received"] is True
         and tar["whole_TAR"]["concatenated_or_trailing_XZ_bytes"] is False
         and set(tar["complete_selected_files"]) == set(contract["complete_report_identities"]),
         "entire previously completed original XZ TAR and all 274 original whole files")
    _, _, inventory = whole("complete-original-group-inventory.json")
    rows = inventory["complete_original_files"]
    need(inventory["group"] == "reports" and inventory["complete_original_file_count"] == len(rows) == 274
         and inventory["complete_stream_count_including_inventory"] == 281
         and inventory["fixed_original_run"] == old_contract["run_id"]
         and inventory["fixed_original_job"] == old_contract["job_id"]
         and inventory["fixed_original_head"] == old_contract["run_head"]
         and inventory["fixed_original_artifact"] == old_contract["artifact_id"]
         and inventory["complete_original_ZIP"] == old_contract["zip"]
         and [row["original_path"] for row in rows] == old_contract["groups"]["reports"]["members"],
         "complete original ordered reports export inventory")
    for row in rows:
        name = row["original_path"]
        need(row["original_archive"] == "tar"
             and row["stream_member"] == "original-tar/" + name
             and row["stream_role"] == "owner69-original-reports-whole-file"
             and row["identity"] == contract["complete_report_identities"][name]
             and row["original_group_record"] == census["entire_disjoint_group_population"]["reports"]["files"][name]
             and row["received_physical"] == tar["complete_selected_files"][name]["received_physical"]
             and zip_proof["complete_members"]["received/selected/" + name]["identity"] == row["identity"],
             "every original full report identity and complete original export custody")
    for name, row in inventory["complete_transport_proofs"].items():
        raw, physical = read_stable(root / "received" / name, row["identity"])
        need(row["stream_member"] == "current-proof/" + name
             and row["stream_role"] == "owner69-whole-transport-proof",
             "every entire original group transport proof remains byte-identical")
    _, _, source = whole("source-admission/source-proof.json")
    need(source["status"] == "PASS_COMPLETE_OWNER69_READ_ONLY_RECEIVER_SOURCES_ONLY"
         and source["current_receiver"] == ORIGINAL_ID
         and source["source_contract"] == P.CONTRACT_ID
         and source["complete_generic_ZIP_controls"]["positive_count"] == 3
         and source["complete_generic_ZIP_controls"]["rejection_count"] == 12
         and source["complete_generic_XZ_TAR_controls"]["positive_count"] == 1
         and source["complete_generic_XZ_TAR_controls"]["rejection_count"] == 20,
         "actual archived original source controls passed without executing archived code now")
    for relative, pin in contract["fixed_original_source_pins"].items():
        matches = [row for absolute, row in source["complete_current_sources"].items()
                   if absolute.endswith("/" + relative)]
        need(len(matches) == 1 and matches[0]["identity"] == pin,
             "each whole original report producer input agrees with its actual source admission")
    _, _, stage = whole("complete-original-stage-custody.json")
    need(stage["complete_fixed_source_count"] == 35
         and stage["complete_fixed_source_identities"] == old_contract["whole_original_stage_inputs"],
         "complete original 35-stage-input custody remains preserved")
    _, _, custody = whole("complete-official-custody.json")
    need(P.encoded(custody["before"]) == P.encoded(custody["after"])
         and custody["every_original_record_unchanged"] is True
         and custody["before"]["run"] == old_contract["expected_run_metadata"]
         and P.encoded(sorted(custody["before"]["jobs"],key=lambda row:row["id"])) ==
             P.encoded(sorted(old_contract["expected_jobs"],key=lambda row:row["id"]))
         and P.encoded(sorted(custody["before"]["artifacts"],key=lambda row:row["id"])) ==
             P.encoded(sorted(old_contract["expected_artifacts_metadata"],key=lambda row:row["id"])),
         "all complete original terminal failure metadata remain unchanged")
    _, _, execution = whole("current-read-only-execution.json")
    need(execution["status"] == "PASS_COMPLETE_ORIGINAL_OWNER69_GROUP_EXPORT_ONLY"
         and execution["group"] == "reports" and execution["current_run"] == 50235045834
         and execution["current_head"] == contract["actual_recovery"]["run_head"]
         and execution["whole_fixed_ZIP_received"] is True
         and execution["whole_fixed_XZ_and_TAR_received"] is True
         and execution["all_60655_original_files_rehashed"] is True
         and execution["complete_original_group_exported"] is True
         and execution["complete_group_export"]["complete_original_files"] == 274,
         "entire actual successful reports-group execution receipt")
    for proof in (inventory, source, tar, custody, execution):
        need(proof["original_failure_reclassified"] is False, "original numerical failure remains an actual failure")
    return dict(status="PASS_WHOLE_EXISTING_REPORTS_ARTIFACT_AND_ORIGINAL_CUSTODY_ONLY",
        complete_original_report_count=274, complete_original_report_bytes=74656095,
        original_native_run=old_contract["run_id"], original_failure_reclassified=False,
        original_qualifier_reexecuted=False, public_qualification="HOLD")


def export_complete(P, helper, contract, output):
    root = output / "complete-members"
    records, streams, proofs = [], [], {}
    for row in contract["critical_original_files"]:
        raw, physical = read_stable(root / row["archive_path"], row["identity"])
        member = "original-owner69/" + row["original_path"]
        role = "owner69-critical-original-whole-file"
        records.append(dict(**row, stream_member=member, stream_role=role, received_physical=physical))
        streams.append((member, helper.binary_chunks(member, raw, role)))
    proof_inputs = [("recovery-proof/" + name, root / "received" / name)
                    for name in contract["complete_original_proofs"]]
    proof_inputs += [("current-proof/" + name, output / name) for name in (
        "complete-reports-ZIP-readback.json", "complete-official-custody.json", "source-admission/source-proof.json")]
    for member, path in proof_inputs:
        raw, physical = read_stable(path)
        need(len(raw) <= contract["limits"]["maximum_complete_proof_bytes"],
             "one complete proof remains within the unchanged one-MiB proof cap")
        role = "owner69-critical-whole-transport-proof"
        proofs[member] = dict(identity=identity(raw), stream_member=member, stream_role=role,
                             received_physical=physical)
        streams.append((member, helper.binary_chunks(member, raw, role)))
    inventory = dict(schema="heptatorch.owner69.complete-critical-reports-relay.inventory.v1",
        status="COMPLETE_ORIGINAL_OWNER69_TEN_REPORT_FILES",
        fixed_recovery=contract["actual_recovery"], original_failure=contract["original_failure"],
        complete_original_files=records, complete_transport_proofs=proofs,
        complete_original_file_count=10, complete_original_file_bytes=3164169,
        complete_stream_count_including_inventory=21,
        entire_reports_artifact_read_and_all_363_members_rehashed=True,
        all274_original_report_identities_verified=True, all274_reports_received_by_host=False,
        original_report_bytes_parsed_or_modified=False, original_reports_truncated=False,
        original_predicates_changed=False, original_failure_reclassified=False,
        archived_code_executed=False, compiler_executed=False, native_executed=False, Torch_executed=False,
        original_qualifier_reexecuted=False, numerical_qualification_inferred=False, public_qualification="HOLD")
    P.save(output / "complete-critical-inventory.json", inventory)
    raw, physical = read_stable(output / "complete-critical-inventory.json")
    member = "current-proof/complete-critical-inventory.json"
    streams.append((member, helper.binary_chunks(member, raw, "owner69-critical-whole-transport-proof")))
    total = sum(len(row["encoded"]) for _, rows in streams for row in rows)
    need(len(raw) <= 1 << 20 and len(streams) == len({name for name,_ in streams}) == 21,
         "the entire inventory and exact whole stream population")
    capacity = dict(complete_encoded_characters=total, complete_streams=21,
        maximum_encoded_characters=contract["limits"]["maximum_encoded_characters"],
        original_maximum_encoded_characters=contract["limits"]["original_maximum_encoded_characters"],
        original_files_split_or_projected=False, any_binary_chunk_already_emitted=False)
    P.save(output / "complete-inline-capacity.json", capacity)
    need(total <= contract["limits"]["maximum_encoded_characters"],
         "all complete original files and all complete proof streams fit the smaller log bound before output")
    for _, rows in streams:
        for row in rows:
            print(json.dumps(row,sort_keys=True,separators=(",",":")),flush=True)
    return dict(complete_original_files=10, complete_original_file_bytes=3164169, complete_streams=21,
        complete_encoded_characters=total, complete_export_inventory=identity(raw),
        every_selected_original_byte_exported=True, all274_reports_received_by_host=False,
        original_failure_reclassified=False, public_qualification="HOLD")


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12),
         "actual unoptimized isolated CPython3.12 -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--check-only", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    temporary = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    output = args.output.absolute()
    need(output == output.resolve() and output.is_relative_to(temporary)
         and not output.exists() and not output.is_symlink(), "fresh ordinary output under actual runner temporary root")
    output.mkdir(parents=True)
    execution = dict(schema="heptatorch.owner69.complete-critical-reports-relay.execution.v1",
        status="FAIL_OWNER69_COMPLETE_CRITICAL_REPORTS_RELAY", source_only=args.check_only,
        current_run=int(os.environ["GITHUB_RUN_ID"]), current_head=os.environ["GITHUB_SHA"],
        fixed_recovery_run=50235045834, fixed_reports_artifact=17200024235,
        original_native_run=50216933501, original_native_job=154874881037,
        whole_reports_ZIP_received=False, all363_archive_files_rehashed=False,
        all274_report_identities_verified=False, complete_ten_original_files_exported=False,
        original_native_archive_redownloaded=False, original_predicates_changed=False,
        original_qualifier_reexecuted=False, archived_code_executed=False, compiler_executed=False,
        native_executed=False, Torch_executed=False, original_failure_reclassified=False,
        numerical_qualification_inferred=False, public_qualification="HOLD")
    failed = False
    P = None
    try:
        P, bootstrap_physical = original_module()
        contract, actual_contract, helper, states, old_contract, census, source = source_proof(P,output/"source-admission")
        if args.check_only:
            execution["status"] = "PASS_COMPLETE_OWNER69_REPORTS_RELAY_SOURCES_ONLY"
        else:
            token = os.environ.pop("GITHUB_TOKEN")
            try:
                before = P.official(helper,actual_contract,token,output,"official-before")
                path = output.parent/(output.name+".whole-fixed-reports.zip")
                need(not path.exists() and not path.is_symlink(),"fresh exact reports archive download")
                downloaded = helper.download(actual_contract,token,path)
                raw, physical = read_stable(path,contract["actual_recovery"]["zip"])
                rows, geometry = P.zip_directory(raw,contract["whole_archive_members"],contract["limits"]["maximum_member_bytes"])
                need(len(rows)==363 and len(rows)<=contract["limits"]["maximum_archive_files"]
                     and sum(row["expanded"] for row in rows)<=contract["limits"]["maximum_all_archive_raw_bytes"],
                     "entire exact reports artifact remains inside original file/count/raw-byte bounds")
                proof=P.whole_zip(raw,contract["whole_archive_members"],contract["known_archive_member_pins"],
                                  contract["limits"]["maximum_member_bytes"],output)
                P.save(output/"complete-reports-ZIP-readback.json",proof)
                del raw
                checked=validate_original_proofs(P,contract,old_contract,census,output/"complete-members",proof)
                P.save(output/"complete-original-recovery-custody.json",checked)
                after=P.official(helper,actual_contract,token,output,"official-after")
                need(P.encoded(before)==P.encoded(after),"all complete recovery metadata physically received before and after")
                P.save(output/"complete-official-custody.json",dict(
                    status="PASS_COMPLETE_REPORTS_RECOVERY_METADATA_BEFORE_AND_AFTER",before=before,after=after,
                    every_original_record_unchanged=True,aggregate_recovery_run_conclusion="failure",
                    selected_reports_job_conclusion="success",original_failure_reclassified=False))
                again,final_physical=read_stable(path,contract["actual_recovery"]["zip"])
                need(physical==final_physical,"entire downloaded reports ZIP remains physically unchanged through final EOF")
                del again
            finally:
                del token
            path.unlink()
            execution.update(whole_reports_ZIP_received=True,all363_archive_files_rehashed=True,
                all274_report_identities_verified=True)
            result=export_complete(P,helper,contract,output)
            execution.update(status="PASS_COMPLETE_OWNER69_TEN_ORIGINAL_REPORT_FILES_ONLY",
                complete_ten_original_files_exported=True,complete_export=result)
        for absolute,row in states.items():
            raw,physical=read_stable(Path(absolute),row["identity"])
            need(physical==row["physical"],"every full receiving source retained unchanged through export EOF")
        need(read_stable(ROOT/ORIGINAL_PATH,ORIGINAL_ID)[1]==bootstrap_physical,
             "entire original imported receiver is the same physical source at final EOF")
        print(json.dumps(execution,sort_keys=True,separators=(",",":")),flush=True)
    except BaseException as error:
        failed=True
        execution["failure"]=dict(type=type(error).__name__,message=str(error),complete_traceback=traceback.format_exc())
        raise
    finally:
        if P is not None:
            try:
                P.save(output/"current-read-only-execution.json",execution)
            except BaseException:
                if not failed:
                    raise
                traceback.print_exc(file=sys.stderr)


if __name__=="__main__":
    main()
