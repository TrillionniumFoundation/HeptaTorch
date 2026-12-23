#!/usr/bin/env python3
"""Read only small Owner7 PAX metadata through the unchanged bounded original ZIP reader."""
import argparse
import copy
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import tempfile
import traceback
import types
import zipfile

EXACT = json.loads(r'''{"repository":"TrillionniumFoundation/HeptaTorch","original_run":51370418068,"original_job":158714170776,"original_head":"1d5fe93acf983924041d0cec6d8dfc7f30d3be63","original_workflow":".github/workflows/hia-public4019-owner-native-qualification-active.yml","original_artifact":17686785770,"original_artifact_name":"public4019-unified-native-complete-51370418068-1","original_artifact_bytes":1663611154,"original_artifact_declared_digest":"sha256:f9e55c6ae4825ca40c3aef7032e99219602c5ba11a39548a72e9aac1ae6518e4"}''')
LIMITS = json.loads(r'''{"max_single_range_bytes":33554432,"max_transferred_bytes":134217728,"max_requests":256,"cache_block_bytes":1048576,"max_cache_bytes":12582912,"max_archive_members":200000,"max_member_bytes":16777216,"max_selected_bytes":67108864,"max_console_stderr_bytes":65536}''')
SELECTORS = json.loads(r'''[{"role":"pax-manifest","suffix":"hia-public4019-unified-complete-archive-51370418068-1/manifest.json","json":true,"fields":[]},{"role":"archive-custody","suffix":"hia-public4019-unified-archive-status-51370418068-1/archive-plan.json","json":true,"fields":[]},{"role":"archive-report","suffix":"hia-public4019-unified-archive-status-51370418068-1/archive-report.json","json":true,"fields":[]},{"role":"archive-exit","suffix":"hia-public4019-unified-archive-status-51370418068-1/archive-exit.json","json":true,"fields":[]},{"role":"archive-checksums","suffix":"hia-public4019-unified-complete-archive-51370418068-1/SHA256SUMS","json":false},{"role":"archive-stdout","suffix":"hia-public4019-unified-archive-status-51370418068-1/archive.stdout","json":false},{"role":"archive-stderr","suffix":"hia-public4019-unified-archive-status-51370418068-1/archive.stderr","json":false},{"role":"archive-fallback-paths","suffix":"hia-public4019-unified-archive-status-51370418068-1/complete-fallback-paths.txt","json":false}]''')
LAYOUT = json.loads(r'''[{"key":"core_mean","outer_output":"mean/collector-supervision","qualification_output":"mean/qualification"},{"key":"core_typed","outer_output":"typed/collector-supervision","qualification_output":"typed/qualification"},{"key":"public_mean_tensor","outer_output":"public-collectors-source/mean/supervision-tensor","qualification_output":"public-collectors-source/mean/qualification-tensor"},{"key":"public_mean_functional","outer_output":"public-collectors-source/mean/supervision-functional","qualification_output":"public-collectors-source/mean/qualification-functional"},{"key":"public_interfaces","outer_output":"public-collectors-source/interfaces/collector-supervision","qualification_output":"public-collectors-source/interfaces/qualification"},{"key":"f32_mean100","outer_output":"reduction-collectors-source/f32/collector-supervision","qualification_output":"reduction-collectors-source/f32/qualification"},{"key":"arg164_scalar29","outer_output":"reduction-collectors-source/arg/collector-supervision","qualification_output":"reduction-collectors-source/arg/qualification"}]''')
ORIGINAL_READER = json.loads(r'''{"path":"continuation/permute_gradient_version_artifact_readback_v1/read_original_reports.py","blob_sha":"a254e51aa880d3d8006ed30a72f6604119e09fa4","bytes":36491,"sha256":"831ba73e61edfd084570166969d611e9c61107b65465deb1a12678230c291562"}''')
TAR_SUFFIX = "hia-public4019-unified-complete-archive-51370418068-1/native-evidence.tar"
ORIGINAL_SCOPE = "hia-public4019-owner-native-51370418068-1"
ORIGINAL_RUNNER = "/home/runner/work/_temp"
STATUS_DIRECTORY = "hia-public4019-unified-archive-status-51370418068-1"
FAILED_STEP = {"number":56,"name":"Execute seven complete bounded collectors on the same two cold images","status":"completed","conclusion":"failure"}

FIELDS = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")

def need(value, label):
    if not value:
        raise ValueError(label)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encode(value):
    return (json.dumps(value, ensure_ascii=True, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def whole(path, limit=1048576):
    path = path.absolute()
    need(path.resolve(strict=True) == path and not path.is_symlink(), "canonical complete regular input")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and 0 <= before.st_size <= limit,
         "fixed whole file limit")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as stream:
        opened = os.fstat(stream.fileno())
        need(all(getattr(opened, k) == getattr(before, k) for k in FIELDS), "opened same source")
        raw = stream.read(before.st_size + 1)
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) ==
         getattr(final, k) for k in FIELDS), "complete stable source")
    return raw, dict(path=str(path),identity=identity(raw),physical={k:getattr(final,k) for k in FIELDS})

def fixed(root, pin):
    need(type(pin) is dict and set(pin) == {"path","blob_sha","bytes","sha256"}, "exact physical pin")
    path = PurePosixPath(pin["path"])
    need(not path.is_absolute() and str(path) == pin["path"] and path.parts
         and all(p not in ("",".","..") for p in path.parts), "closed repository relative pin")
    raw, fact = whole(root / path)
    need(fact["identity"] == {k:pin[k] for k in ("blob_sha","bytes","sha256")}, "complete fixed identity")
    return raw, fact

def load_module(raw, filename, name):
    result = types.ModuleType(name)
    result.__file__ = str(filename)
    exec(compile(raw,str(filename),"exec",dont_inherit=True,optimize=0),result.__dict__)
    return result

def admit_config(config):
    need(type(config) is dict and config.get("schema") ==
         "heptatorch.owner-seven.pax-metadata-input.v1", "exact metadata-only input schema")
    need(all(k in config and type(config[k]) is type(v) and config[k] == v for k,v in EXACT.items()),
         "exact original run/job/head/workflow/artifact/name/size/digest tuple")
    need(type(config["limits"]) is dict and set(config["limits"]) == set(LIMITS)
         and all(type(config["limits"][k]) is int and config["limits"][k] == v for k,v in LIMITS.items()),
         "unchanged complete production budgets")
    need(config["selectors"] == SELECTORS and config["required_roles"] ==
         [row["role"] for row in SELECTORS] and config["tar_suffix"] == TAR_SUFFIX,
         "exact small original archive metadata selectors")
    need(config["archive_payload_HTTP_history"] == dict(attempts=0,reserved_bytes=0,selected_bytes=0)
         and config["nested_target_body_read_enabled"] is False,
         "first range session for this archive; no nested tar body read")
    need(config["roles"]["original_reader"] == ORIGINAL_READER, "unchanged complete original range reader")

def validate_targets(plan, config, bodies):
    need(plan["schema"] == "heptatorch.owner-seven-original-error-chain.selector-plan.v1"
         and all(plan[k] == v for k,v in EXACT.items() if k != "repository")
         and plan["scope"] == ORIGINAL_SCOPE and plan["required_count"] == 28
         and plan["complete_stderr_bytes"] == 13442 and plan["actual_archive_GETs"] == 0
         and plan["qualification_granted"] is False, "exact original nested target plan")
    rows = plan["selectors"]
    expected = [(row["key"]+"-collector-stderr",row["outer_output"]+"/collector.stderr") for row in LAYOUT]
    expected += [(row["key"]+"-"+side+"-runner",row["qualification_output"]+
                  "/processes/"+side+"/runner.json") for row in LAYOUT for side in ("torch","native-a","native-b")]
    need(len(rows) == 28 and [(row["role"],row["pax_member"]) for row in rows] ==
         [(role,"runner-temp/"+ORIGINAL_SCOPE+"/"+path) for role,path in expected],
         "28 original target paths in exact seven-plus-twenty-one order")
    index = json.loads(bodies[config["roles"]["actual_decoded_index"]["path"]])
    need(index["run"] == EXACT["original_run"] and index["job"] == EXACT["original_job"]
         and index["head"] == EXACT["original_head"], "whole current actual evidence index")
    for item, layout in zip(rows[:7], LAYOUT):
        pin = item["identity_source"]
        need(pin in config["files"] and pin in index["complete_files"], "whole original outer indexed pin")
        value = json.loads(bodies[pin["path"]])
        seal = value["complete_stream_sealing"]["complete_manifest"]["value"]
        fact = seal["complete_streams"]["stderr"]
        need(seal["status"] == "COMPLETE_ORIGINAL_RAW_STREAMS" and seal["raw_bytes_changed"] is False
             and fact["identity"] == item["expected_identity"] and fact["path"] == item["source_path"]
             and item["source_path"] == ORIGINAL_RUNNER+"/"+ORIGINAL_SCOPE+"/"+layout["outer_output"]+"/collector.stderr"
             and value["fixed_context"]["original_collector_output"] ==
                 ORIGINAL_RUNNER+"/"+ORIGINAL_SCOPE+"/"+layout["qualification_output"],
             "exact complete original stderr identity and child output directory")
        for runner in [row for row in rows[7:] if row["source_role"] == layout["key"]]:
            need(runner["expected_identity"] is None and runner["expected_timeout_seconds"] == 600
                 and runner["original_producer"] == value["fixed_context"]["selected_collector"]["driver"]
                 and runner["original_fixture"] == value["fixed_context"]["selected_collector"]["fixture"]
                 and runner["original_producer"] in config["files"],
                 "unknown original runner identity; exact original producer and fixture")
    need(sum(row["expected_identity"]["bytes"] for row in rows[:7]) == 13442
         and all(row["required"] is True for row in rows), "all 28 exact targets remain required")
    return rows

def load_context(root, config):
    admit_config(config)
    need(len(config["files"]) == len({p["path"] for p in config["files"]}), "unique complete source pins")
    bodies, facts, compiled = {}, {}, []
    for pin in config["files"]:
        raw, fact = fixed(root,pin)
        bodies[pin["path"]], facts[pin["path"]] = raw, fact
        if pin["path"].endswith(".py"):
            compile(raw,pin["path"],"exec",dont_inherit=True,optimize=0)
            compiled.append(pin)
    need(config["program"] in config["files"] and identity(Path(__file__).read_bytes()) ==
         {k:config["program"][k] for k in ("blob_sha","bytes","sha256")}, "complete executing program")
    need(all(pin in config["files"] for pin in config["roles"].values()), "all role pins declared")
    reader = load_module(bodies[ORIGINAL_READER["path"]],root/ORIGINAL_READER["path"],
                         "unchanged_original_a254_range_reader")
    plan = json.loads(bodies[config["roles"]["target_plan"]["path"]])
    return reader,bodies,facts,compiled,plan,validate_targets(plan,config,bodies)

def verify_metadata(run, artifact, job):
    need(type(run["id"]) is int and run["id"] == EXACT["original_run"]
         and run["head_sha"] == EXACT["original_head"] and run["run_attempt"] == 1
         and run["status"] == "completed" and run["conclusion"] == "failure"
         and run["path"] == EXACT["original_workflow"], "exact completed failed original workflow")
    need(type(artifact["id"]) is int and artifact["id"] == EXACT["original_artifact"]
         and artifact["name"] == EXACT["original_artifact_name"]
         and artifact["size_in_bytes"] == EXACT["original_artifact_bytes"]
         and artifact["digest"] == EXACT["original_artifact_declared_digest"]
         and artifact["expired"] is False and artifact["workflow_run"]["id"] == EXACT["original_run"]
         and artifact["workflow_run"]["head_sha"] == EXACT["original_head"], "exact unexpired archive")
    need(type(job["id"]) is int and job["id"] == EXACT["original_job"]
         and job["run_id"] == EXACT["original_run"] and job["head_sha"] == EXACT["original_head"]
         and job["run_attempt"] == 1 and job["status"] == "completed"
         and job["conclusion"] == "failure" and job["name"] == "native", "exact original native job")
    failed = [row for row in job["steps"] if row["number"] == 56]
    need(len(failed) == 1 and all(failed[0][k] == v for k,v in FAILED_STEP.items()),
         "exact original failed seven-collector step56")

def tar_metadata(source, reader, output):
    with zipfile.ZipFile(source,"r",allowZip64=True) as archive:
        entries = archive.infolist()
        need(len(entries) <= LIMITS["max_archive_members"]
             and len({row.filename for row in entries}) == len(entries), "bounded unique ZIP directory")
        matches = [row for row in entries if row.filename == TAR_SUFFIX or row.filename.endswith("/"+TAR_SUFFIX)]
        need(len(matches) == 1, "one exact original PAX tar member")
        info = matches[0]
        need(not info.is_dir() and not (info.flag_bits & 1)
             and 0 <= info.header_offset < source.size, "regular unencrypted original tar descriptor")
        result = dict(archive_path=info.filename,original_bytes=info.file_size,
            compressed_bytes=info.compress_size,compression_method=info.compress_type,
            declared_zip_crc32=info.CRC,header_offset=info.header_offset,flag_bits=info.flag_bits,
            metadata_only=True,tar_member_payload_opened=False,incidental_cache_overlap_not_excluded=True,tar_CRC_verified=False,tar_SHA256_verified=False,
            whole_tar_member_read_with_original_reader_allowed=
                info.file_size<=LIMITS["max_member_bytes"] and info.compress_size<=LIMITS["max_member_bytes"],
            nested_original_body_count_recovered=0)
    reader.save(output/"complete-tar-member-metadata.json",reader.encode(result))
    return result

def valid_member_path(path):
    need(type(path) is str, "PAX path string")
    value = PurePosixPath(path)
    need(value.parts and not value.is_absolute() and str(value) == path
         and all(part not in ("",".","..") for part in value.parts), "closed original PAX path")

def original_target_manifest_index(payloads, targets):
    manifest_raw = payloads["pax-manifest"]
    manifest = json.loads(manifest_raw)
    wanted = {row["pax_member"] for row in targets}
    selected = [row for row in manifest["members"] if row.get("path") in wanted]
    return dict(schema="heptatorch.owner-seven.whole-manifest-target-projection.v1",
        whole_original_manifest_identity=identity(manifest_raw),
        complete_requested_paths=[row["pax_member"] for row in targets],
        complete_original_manifest_rows=selected,
        is_projection_not_original_member_body=True,original_target_bodies_read=False,
        original_target_body_identities_verified=False,tar_CRC_or_SHA_verified=False)

def analyze_payloads(payloads, tar, config, targets):
    need(set(payloads) == {row["role"] for row in SELECTORS}, "all eight whole small metadata bodies")
    manifest_raw = payloads["pax-manifest"]
    manifest = json.loads(manifest_raw)
    custody = json.loads(payloads["archive-custody"])
    report = json.loads(payloads["archive-report"])
    exit_status = json.loads(payloads["archive-exit"])
    need(manifest["schema"] == "heptatorch-evidence-archive-v1"
         and manifest["qualification"] == "transport-only" and manifest["missing_inputs"] == []
         and manifest["source_roots"]["runner-temp"] == ORIGINAL_RUNNER, "original full PAX manifest scope")
    archive = manifest["archive"]
    need(set(archive) == {"path","size","sha256"} and archive["path"] == "native-evidence.tar"
         and type(archive["size"]) is int and archive["size"] == tar["original_bytes"]
         and re.fullmatch(r"[0-9a-f]{64}",archive["sha256"]) is not None,
         "whole manifest archive declaration matches ZIP size only, not a verified payload digest")
    expected_checksums = (archive["sha256"]+"  native-evidence.tar\n"+
                          hashlib.sha256(manifest_raw).hexdigest()+"  manifest.json\n").encode("ascii")
    need(payloads["archive-checksums"] == expected_checksums,
         "complete original checksum file; only the small manifest digest is verified here")
    members = manifest["members"]
    need(type(members) is list and len({row["path"] for row in members}) == len(members),
         "complete unique PAX manifest members")
    by_path = {}
    payload_bytes = 0
    for row in members:
        valid_member_path(row["path"])
        need(row["kind"] in ("file","directory","symlink"), "original PAX manifest kind")
        if row["kind"] == "file":
            need(type(row["size"]) is int and row["size"] >= 0
                 and re.fullmatch(r"[0-9a-f]{64}",row["sha256"]) is not None, "exact declared file size and digest")
            if "hardlink_to" in row:
                valid_member_path(row["hardlink_to"])
                need(row["hardlink_to"] in by_path and by_path[row["hardlink_to"]]["kind"] == "file"
                     and all(row[k] == by_path[row["hardlink_to"]][k] for k in ("size","sha256")),
                     "original earlier hardlink metadata")
            else:
                payload_bytes += row["size"]
        by_path[row["path"]] = row
    need(report["schema"] == "heptatorch.public4019-unified-native.complete-archive.v1"
         and report["status"] == "PASS_COMPLETE_SINGLE_COMMON_BUILD_MODE_PRESERVING_ARCHIVE_READBACK"
         and report["qualification"] == "transport-only" and report["actual_native"] is False
         and report["actual_Torch"] is False and report["numeric_result_reclassified"] is False
         and report["original_numerical_evidence_removed"] is False
         and report["complete_archive"] == archive
         and report["complete_readback"] == dict(members=len(members),full_payload_bytes=payload_bytes,
                                                archive_sha256=archive["sha256"]),
         "complete original archive transport report; historical readback is not a new recovery CRC")
    custody_identity = identity(payloads["archive-custody"])
    need({k:report["complete_archive_plan"][k] for k in custody_identity} == custody_identity
         and report["complete_archive_plan"]["path"] == ORIGINAL_RUNNER+"/"+STATUS_DIRECTORY+"/archive-plan.json",
         "complete original custody bytes identity")
    root_name = "runner-temp/"+ORIGINAL_SCOPE
    need(custody["schema"] == "heptatorch.public4019-unified-native.archive-source-custody.v1"
         and custody["qualification"] == "transport-only"
         and custody["complete_unified_collector_scope"] == ORIGINAL_RUNNER+"/"+ORIGINAL_SCOPE
         and custody["common_build_directory"] == ORIGINAL_RUNNER+"/"+ORIGINAL_SCOPE+"/native"
         and custody["single_common_build_archive_root"] == root_name
         and root_name in custody["present_complete_paths"]
         and root_name in manifest["requested_inputs"]
         and custody["exact_original_PAX_helper"] == config["roles"]["archive_helper"]
         and custody["all_seven_independent_child_Owner_raw_scopes_retained_whole"] is True
         and custody["complete_numeric_files_not_replaced_by_digests"] is True,
         "original complete common scope and original PAX helper custody")
    need(exit_status["schema"] == "heptatorch.public4019-unified-native.archive-exit.v1"
         and type(exit_status["exit_code"]) is int and exit_status["exit_code"] == 0
         and exit_status["complete_original_raw_evidence_kept"] is True
         and exit_status["full_PyTorch_qualification"] is False,
         "original archive process exited successfully without numeric qualification")
    need((ORIGINAL_RUNNER+"/"+ORIGINAL_SCOPE) in
         payloads["archive-fallback-paths"].decode("utf-8","strict").splitlines(),
         "original complete raw fallback scope remains recorded")
    selected, missing = [], []
    for target in targets:
        row = by_path.get(target["pax_member"])
        record = dict(role=target["role"],path=target["pax_member"],present=row is not None,
                      required=True,original_body_read=False,original_body_identity_verified=False)
        selected.append(record)
        if row is None:
            missing.append(target["role"])
            continue
        need(row["kind"] == "file", "required original error or runner is a regular-file declaration")
        record.update(declared_bytes=row["size"],declared_sha256=row["sha256"],
                      hardlink_to=row.get("hardlink_to"),
                      fits_unchanged_member_bound=row["size"] <= LIMITS["max_member_bytes"])
        if target["expected_identity"] is not None:
            expected = target["expected_identity"]
            need(row["size"] == expected["bytes"] and row["sha256"] == expected["sha256"],
                 "original stderr manifest metadata agrees with complete stopped outer receipt")
            record["original_stderr_identity_from_outer"] = expected
            record["manifest_metadata_matches_original_outer"] = True
        else:
            record["runner_timeout_not_observed"] = True
    method = tar["compression_method"]
    reason = ("ZIP_STORED may permit a separately reviewed bounded tar header/range reader; none ran"
              if method == zipfile.ZIP_STORED else
              "ZIP_DEFLATED requires sequential compressed-stream decoding; no tar payload was opened"
              if method == zipfile.ZIP_DEFLATED else
              "ZIP compression method is outside the unchanged original selected-member reader")
    return dict(schema="heptatorch.owner-seven.original-pax-metadata-feasibility.v1",
        status="COMPLETE_METADATA_ONLY_TARGET_BODIES_UNREAD",
        complete_manifest_identity=identity(manifest_raw),complete_member_count=len(members),
        complete_tar_descriptor=tar,complete_target_metadata=selected,missing_target_roles=missing,
        target_count=28,present_target_count=28-len(missing),
        target_declared_bytes=sum(row.get("declared_bytes",0) for row in selected),
        all_present_targets_fit_unchanged_member_bound=all(row.get("fits_unchanged_member_bound",False)
                                                           for row in selected),
        nested_recovery_performed=False,nested_original_bodies_recovered=0,
        whole_tar_CRC_verified=False,whole_tar_SHA256_verified=False,
        whole_artifact_digest_verified=False,compression_constraint=reason,
        metadata_report_is_not_numerical_qualification=True,child_timeout_conclusion=None)

def range_ledger(source, selected=None, selection_started=False):
    uncertain = selected is None and selection_started
    attempted = (LIMITS["max_selected_bytes"] if uncertain else 0) if selected is None else selected["attempted_selected_bytes"]
    return dict(complete_HTTP_range_receipts=source.ranges,complete_HTTP_range_attempts=source.attempts,
        actual_archive_bytes_transferred=source.transferred,requested_HTTP_range_bytes=source.requested_bytes,
        reserved_HTTP_response_read_bytes=source.reserved_body_bytes,HTTP_attempt_count=len(source.attempts),
        attempted_selected_bytes=attempted,selected_debit_is_conservative_full_cap=uncertain,
        remaining_HTTP_attempts=LIMITS["max_requests"]-len(source.attempts),
        remaining_reserved_HTTP_bytes=LIMITS["max_transferred_bytes"]-source.reserved_body_bytes,
        remaining_selected_bytes=LIMITS["max_selected_bytes"]-attempted,
        HTTP_budget_includes_failed_attempts=True,transferred_bytes_are_confirmed_successes_only=True,
        historical_archive_payload_attempts=0,same_single_current_RangeFile=True)

def retain_metadata(source, reader, config, targets, output, report):
    selected = None
    selection_started = False
    try:
        descriptor = tar_metadata(source,reader,output)
        report["complete_tar_metadata"] = descriptor
        selection_started = True
        selected = reader.selected_members(source,config["selectors"],config["limits"],output)
        report["complete_small_member_selection"] = selected
        present = {row["role"]:row for row in selected["members"] if row["status"] == "COMPLETE_ORIGINAL_MEMBER"}
        need(set(config["required_roles"]) <= set(present), "missing or bounded-refused required small metadata")
        payloads = {}
        for selector in SELECTORS:
            row = present[selector["role"]]
            raw, fact = whole(output/row["retained"]["path"],LIMITS["max_member_bytes"])
            need(fact["identity"] == {k:row["retained"][k] for k in ("blob_sha","bytes","sha256")},
                 "complete selected ZIP member retention")
            payloads[selector["role"]] = raw
        target_index = original_target_manifest_index(payloads,targets)
        report["complete_original_target_manifest_projection"] = target_index
        report["retained_target_manifest_index"] = reader.save(
            output/"manifest-target-index.json",reader.encode(target_index))
        result = analyze_payloads(payloads,descriptor,config,targets)
        report["complete_metadata_feasibility"] = result
        report["retained_feasibility"] = reader.save(output/"metadata-feasibility.json",reader.encode(result))
        need(result["missing_target_roles"] == [], "required original nested target absent from complete manifest")
        return result
    finally:
        report["complete_budget_ledger"] = range_ledger(source,selected,selection_started)

def controlled_payloads(config, targets, mutate=None):
    """Only a SOURCE metadata fixture; no native output or valid tar body is simulated."""
    tar_body = b"\0" * 65536
    archive = dict(path="native-evidence.tar",size=len(tar_body),
                   sha256=hashlib.sha256(tar_body).hexdigest())
    members = []
    for target in targets:
        original = target["expected_identity"]
        fake = identity(b'{"controlled_SOURCE":true}\n') if original is None else original
        members.append(dict(path=target["pax_member"],kind="file",mode="0600",uid=0,gid=0,
                            mtime_ns=1798044608717972267,size=fake["bytes"],sha256=fake["sha256"]))
    if mutate is not None:
        mutate(members)
    root_name = "runner-temp/"+ORIGINAL_SCOPE
    manifest = dict(schema="heptatorch-evidence-archive-v1",qualification="transport-only",
        controlled_METADATA_SOURCE_fixture=True,source_roots={"runner-temp":ORIGINAL_RUNNER},
        requested_inputs=[root_name],missing_inputs=[],archive=archive,members=members)
    custody = dict(schema="heptatorch.public4019-unified-native.archive-source-custody.v1",
        qualification="transport-only",complete_unified_collector_scope=ORIGINAL_RUNNER+"/"+ORIGINAL_SCOPE,
        common_build_directory=ORIGINAL_RUNNER+"/"+ORIGINAL_SCOPE+"/native",
        single_common_build_archive_root=root_name,present_complete_paths=[root_name],
        exact_original_PAX_helper=config["roles"]["archive_helper"],
        all_seven_independent_child_Owner_raw_scopes_retained_whole=True,
        complete_numeric_files_not_replaced_by_digests=True)
    custody_raw = encode(custody)
    report = dict(schema="heptatorch.public4019-unified-native.complete-archive.v1",
        status="PASS_COMPLETE_SINGLE_COMMON_BUILD_MODE_PRESERVING_ARCHIVE_READBACK",
        qualification="transport-only",actual_native=False,actual_Torch=False,
        numeric_result_reclassified=False,original_numerical_evidence_removed=False,
        complete_archive=archive,
        complete_readback=dict(members=len(members),
            full_payload_bytes=sum(row["size"] for row in members if row["kind"]=="file" and "hardlink_to" not in row),
            archive_sha256=archive["sha256"]),
        complete_archive_plan=dict(path=ORIGINAL_RUNNER+"/"+STATUS_DIRECTORY+"/archive-plan.json",
                                   **identity(custody_raw)))
    manifest_raw = encode(manifest)
    payloads = {"pax-manifest":manifest_raw,"archive-custody":custody_raw,"archive-report":encode(report),
        "archive-exit":encode(dict(schema="heptatorch.public4019-unified-native.archive-exit.v1",
             exit_code=0,complete_original_raw_evidence_kept=True,full_PyTorch_qualification=False)),
        "archive-checksums":(archive["sha256"]+"  native-evidence.tar\n"+
                            hashlib.sha256(manifest_raw).hexdigest()+"  manifest.json\n").encode(),
        "archive-stdout":b"CONTROLLED SOURCE ARCHIVE METADATA\n","archive-stderr":b"",
        "archive-fallback-paths":(ORIGINAL_RUNNER+"/"+ORIGINAL_SCOPE+"\n").encode()}
    descriptor = dict(archive_path=TAR_SUFFIX,original_bytes=len(tar_body),compressed_bytes=len(tar_body),
        compression_method=zipfile.ZIP_STORED,declared_zip_crc32=0,header_offset=0,flag_bits=0,
        metadata_only=True,tar_member_payload_opened=False,incidental_cache_overlap_not_excluded=True,
        tar_CRC_verified=False,tar_SHA256_verified=False,
        whole_tar_member_read_with_original_reader_allowed=True,nested_original_body_count_recovered=0)
    return payloads,descriptor,tar_body

def source_controls(reader, config, bodies, plan, targets, output):
    rows = []
    def passed(name, **extra):
        rows.append(dict(name=name,status="PASS",controlled_SOURCE_fixture=True,**extra))
    def refused(name, action):
        try:
            action()
        except (ValueError,AssertionError) as error:
            passed(name,expected_rejection_observed=True,error_type=type(error).__qualname__,message=str(error))
        else:
            raise AssertionError("SOURCE refusal did not occur: "+name)
    admit_config(config)
    passed("exact-original-nine-field-tuple-and-small-metadata-input")
    for key,value in EXACT.items():
        altered = copy.deepcopy(config)
        altered[key] = value + 1 if type(value) is int else "unrelated-"+value
        refused("reject-changed-"+key,lambda altered=altered:admit_config(altered))
    for key in ("max_member_bytes","max_selected_bytes","max_transferred_bytes","max_requests"):
        altered = copy.deepcopy(config)
        altered["limits"][key] += 1
        refused("reject-enlarged-"+key,lambda altered=altered:admit_config(altered))
    altered = copy.deepcopy(config)
    altered["selectors"][0]["suffix"] = "unrelated/manifest.json"
    refused("reject-unrelated-ZIP-selector",lambda:admit_config(altered))
    altered_plan = copy.deepcopy(plan)
    altered_plan["selectors"].pop()
    refused("reject-missing-original-runner-target",lambda:validate_targets(altered_plan,config,bodies))
    altered_plan = copy.deepcopy(plan)
    altered_plan["selectors"][0]["expected_identity"]["sha256"] = "0"*64
    refused("reject-changed-original-stderr-identity",lambda:validate_targets(altered_plan,config,bodies))
    run = dict(id=EXACT["original_run"],head_sha=EXACT["original_head"],run_attempt=1,
               status="completed",conclusion="failure",path=EXACT["original_workflow"])
    artifact = dict(id=EXACT["original_artifact"],name=EXACT["original_artifact_name"],
        size_in_bytes=EXACT["original_artifact_bytes"],digest=EXACT["original_artifact_declared_digest"],
        expired=False,workflow_run=dict(id=EXACT["original_run"],head_sha=EXACT["original_head"]))
    job = dict(id=EXACT["original_job"],run_id=EXACT["original_run"],head_sha=EXACT["original_head"],
               run_attempt=1,status="completed",conclusion="failure",name="native",steps=[dict(FAILED_STEP)])
    verify_metadata(run,artifact,job)
    passed("exact-live-metadata-interface-with-controlled-values")
    bad_job = copy.deepcopy(job)
    bad_job["id"] += 1
    refused("reject-wrong-job-in-current-run",lambda:verify_metadata(run,artifact,bad_job))
    bad_artifact = copy.deepcopy(artifact)
    bad_artifact["id"] = 17678378534
    refused("reject-unrelated-upstream-transport-artifact",lambda:verify_metadata(run,bad_artifact,job))
    bad_step = copy.deepcopy(job)
    bad_step["steps"][0]["number"] = 55
    refused("reject-wrong-failed-step",lambda:verify_metadata(run,artifact,bad_step))
    payloads, descriptor, tar_body = controlled_payloads(config,targets)
    for method in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer,"w",compression=method,allowZip64=True) as archive:
            archive.writestr(TAR_SUFFIX,tar_body)
            for selector in SELECTORS:
                archive.writestr(selector["suffix"],payloads[selector["role"]])
        blob = bytearray(buffer.getvalue())
        cursor = 0
        corrupt = 0
        while True:
            cursor = blob.find(b"PK\x01\x02",cursor)
            if cursor < 0:
                break
            name_length = int.from_bytes(blob[cursor+28:cursor+30],"little")
            name = bytes(blob[cursor+46:cursor+46+name_length]).decode()
            if name == TAR_SUFFIX:
                crc = int.from_bytes(blob[cursor+16:cursor+20],"little")
                blob[cursor+16:cursor+20] = (crc ^ 1).to_bytes(4,"little")
                corrupt += 1
            cursor += 46 + name_length
        need(corrupt == 1, "controlled unread tar has one deliberately invalid CRC")
        raw = bytes(blob)
        destination = output/("controlled-zip-"+str(method))
        destination.mkdir()
        source = reader.RangeFile(len(raw),lambda start,end:raw[start:end+1],LIMITS)
        observed = {}
        result = retain_metadata(source,reader,config,targets,destination,observed)
        need(result["present_target_count"] == 28 and result["nested_original_bodies_recovered"] == 0
             and result["whole_tar_CRC_verified"] is False and result["whole_tar_SHA256_verified"] is False
             and result["complete_tar_descriptor"]["compression_method"] == method
             and result["complete_tar_descriptor"]["tar_member_payload_opened"] is False
             and len(observed["complete_small_member_selection"]["members"]) == 8,
             "actual whole small ZIP members; deliberately corrupt tar never opened or declared verified")
        for selector in SELECTORS:
            row = next(row for row in observed["complete_small_member_selection"]["members"]
                       if row["role"] == selector["role"])
            need((destination/row["retained"]["path"]).read_bytes() == payloads[selector["role"]],
                 "complete original selected-byte equality in controlled ZIP")
        passed("actual-ZIP-small-metadata-and-unread-tar-method-"+str(method),
               complete_small_members=8,nested_bodies_read=0,declared_tar_CRC_intentionally_invalid=True)
    wrong = dict(payloads)
    wrong["archive-checksums"] += b"x"
    refused("reject-changed-whole-original-checksum-file",
            lambda:analyze_payloads(wrong,descriptor,config,targets))
    wrong, _, _ = controlled_payloads(config,targets,lambda rows:rows[0].update(sha256="0"*64))
    refused("reject-manifest-stderr-digest-disagrees-with-original-outer",
            lambda:analyze_payloads(wrong,descriptor,config,targets))
    duplicate, _, _ = controlled_payloads(config,targets,lambda rows:rows.append(dict(rows[0])))
    refused("reject-duplicate-original-PAX-target-path",
            lambda:analyze_payloads(duplicate,descriptor,config,targets))
    missing, _, _ = controlled_payloads(config,targets,lambda rows:rows.pop())
    observed_missing = analyze_payloads(missing,descriptor,config,targets)
    need(observed_missing["missing_target_roles"] == [targets[-1]["role"]]
         and observed_missing["present_target_count"] == 27
         and observed_missing["nested_original_bodies_recovered"] == 0,
         "missing original target remains explicitly missing")
    passed("missing-original-target-retains-metadata-without-body-or-timeout-claim")
    wrong_kind, _, _ = controlled_payloads(config,targets,lambda rows:rows[0].update(kind="symlink"))
    refused("reject-required-original-target-symlink",
            lambda:analyze_payloads(wrong_kind,descriptor,config,targets))
    unknown = dict(descriptor,compression_method=99)
    result = analyze_payloads(payloads,unknown,config,targets)
    need("outside" in result["compression_constraint"] and result["nested_original_bodies_recovered"] == 0,
         "unsupported tar compression is not treated as payload recovery")
    passed("unknown-central-compression-remains-unread")
    empty_reader = reader.RangeFile(64,lambda start,end:b"x"*(end-start+1),LIMITS)
    uncertain = range_ledger(empty_reader,None,True)
    need(uncertain["selected_debit_is_conservative_full_cap"] is True
         and uncertain["attempted_selected_bytes"] == LIMITS["max_selected_bytes"]
         and uncertain["remaining_selected_bytes"] == 0,
         "interrupted original selection cannot refund any unknown selected-byte debit")
    passed("interrupted-selection-conservatively-debits-complete-selected-cap")
    need(len(rows) == 30 and all(row["status"] == "PASS" for row in rows), "all 30 new actual SOURCE controls")
    parent = reader.selftest(LIMITS)
    need(parent["status"] == "PASS" and parent["actual_CPython"] is True
         and parent["actual_HTTP"] is False and parent["actual_native"] is False
         and len(parent["checks"]) == 12, "all twelve unchanged original range and failed-debit controls")
    reader.save(output/"original-range-controls.json",reader.encode(parent))
    return dict(complete_controls=rows,new_control_count=30,
                complete_original_range_controls=parent,original_range_control_count=12)

def validate_source_report(raw, config, input_identity):
    value = json.loads(raw)
    need(value["schema"] == "heptatorch.owner-seven.pax-metadata-SOURCE.v1"
         and value["status"] == "PASS_ACTUAL_CPYTHON_METADATA_SOURCE_ONLY"
         and value["complete_input"]["identity"] == input_identity
         and value["program"] == config["program"] and value["source_only"] is True
         and value["actual_CPython"] is True and value["actual_HTTP"] is False
         and value["actual_native"] is False and value["actual_Torch"] is False
         and value["new_control_count"] == 30 and value["original_range_control_count"] == 12
         and len(value["complete_controls"]) == 30
         and all(row["status"] == "PASS" for row in value["complete_controls"])
         and value["complete_original_range_controls"]["status"] == "PASS"
         and len(value["complete_original_range_controls"]["checks"]) == 12
         and value["complete_compiled_inputs"] ==
             [pin for pin in config["files"] if pin["path"].endswith(".py")]
         and set(value["complete_inputs_before"]) == {pin["path"] for pin in config["files"]}
         and value["complete_inputs_before"] == value["complete_inputs_after"],
         "whole fresh SOURCE result and every exact input/compiler/control")
    for pin in config["files"]:
        need(value["complete_inputs_after"][pin["path"]]["identity"] ==
             {k:pin[k] for k in ("blob_sha","bytes","sha256")}, "all SOURCE report physical identities")
    return value

def save_new(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
    need(path.read_bytes() == raw, "complete unchanged saved output")
    return dict(path=path.name,**identity(raw))

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--input",type=Path,required=True)
    parser.add_argument("--input-sha256",required=True)
    parser.add_argument("--mode",choices=("source","metadata"),required=True)
    parser.add_argument("--source-report",type=Path)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "actual isolated CPython3.12")
    root = args.repository.resolve(strict=True)
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh canonical metadata or SOURCE output")
    output.mkdir(parents=True)
    source_mode = args.mode == "source"
    report = dict(schema="heptatorch.owner-seven.pax-metadata-SOURCE.v1" if source_mode else
                         "heptatorch.owner-seven.original-pax-metadata-recovery.v1",
        status="FAIL_SOURCE_ONLY" if source_mode else "FAIL_ORIGINAL_METADATA_RECOVERY",
        source_only=source_mode,actual_CPython=True,actual_HTTP=False,actual_native=False,actual_Torch=False,
        original_run_reexecuted=False,original_failure_reclassified=False,
        original_comparator_reexecuted=False,native_qualification=False,
        nested_original_bodies_recovered=0,whole_artifact_digest_verified=False,
        whole_tar_CRC_verified=False,whole_tar_SHA256_verified=False)
    primary = None
    try:
        input_raw, input_fact = whole(args.input)
        need(hashlib.sha256(input_raw).hexdigest() == args.input_sha256, "whole fixed metadata input")
        config = json.loads(input_raw)
        reader,bodies,facts,compiled,plan,targets = load_context(root,config)
        report.update(complete_input=input_fact,program=config["program"],
                      complete_inputs_before=facts,complete_compiled_inputs=compiled)
        save_new(output/"complete-input.json",input_raw)
        if source_mode:
            need(args.source_report is None, "SOURCE mode has no inherited result")
            report.update(source_controls(reader,config,bodies,plan,targets,output))
            report["complete_inputs_after"] = {p["path"]:fixed(root,p)[1] for p in config["files"]}
            need(report["complete_inputs_after"] == facts, "complete SOURCE inputs unchanged")
            report["status"] = "PASS_ACTUAL_CPYTHON_METADATA_SOURCE_ONLY"
        else:
            need(args.source_report is not None, "current complete SOURCE result required")
            source_raw, source_fact = whole(args.source_report,LIMITS["max_member_bytes"])
            validate_source_report(source_raw,config,identity(input_raw))
            report["admitted_current_SOURCE"] = source_fact
            save_new(output/"complete-admitted-source-report.json",source_raw)
            original_controls = reader.selftest(LIMITS)
            need(original_controls["status"] == "PASS" and len(original_controls["checks"]) == 12,
                 "unchanged original range controls again before reading token")
            report["original_range_controls"] = save_new(
                output/"original-range-controls.json",reader.encode(original_controls))
            token = os.environ.get("GH_TOKEN","")
            need(bool(token), "read-only GitHub token required only after complete SOURCE admission")
            report["actual_HTTP"] = True
            run_raw, run = reader.api_json(EXACT["repository"],"/actions/runs/"+str(EXACT["original_run"]),token)
            save_new(output/"original-run.json",run_raw)
            artifact_raw, artifact = reader.api_json(EXACT["repository"],
                "/actions/artifacts/"+str(EXACT["original_artifact"]),token)
            save_new(output/"original-artifact.json",artifact_raw)
            job_raw, job = reader.api_json(EXACT["repository"],"/actions/jobs/"+str(EXACT["original_job"]),token)
            save_new(output/"original-job.json",job_raw)
            verify_metadata(run,artifact,job)
            url = reader.signed_artifact_url(EXACT["repository"],EXACT["original_artifact"],token)
            source = reader.RangeFile(EXACT["original_artifact_bytes"],
                reader.actual_fetch(url,EXACT["original_artifact_bytes"]),LIMITS)
            retain_metadata(source,reader,config,targets,output,report)
            report["complete_inputs_after"] = {p["path"]:fixed(root,p)[1] for p in config["files"]}
            need(report["complete_inputs_after"] == facts, "complete recovery SOURCE inputs unchanged")
            report["status"] = "PASS_COMPLETE_SMALL_METADATA_ONLY_TARGET_BODIES_UNREAD"
            report["scope"] = ("Only complete small ZIP members and tar central metadata were read. "
                "Twenty-eight target paths are manifest declarations; their bodies, child timeout verdicts, "
                "the tar CRC/SHA and whole artifact digest remain unverified. Original native failure remains.")
    except BaseException as error:
        primary = error
        report["complete_error"] = "".join(traceback.format_exception(error))
    finally:
        name = "source-report.json" if source_mode else "diagnostic-report.json"
        retained = save_new(output/name,encode(report))
        print(json.dumps(dict(status=report["status"],source_only=source_mode,complete_report=retained,
            actual_native=False,actual_Torch=False,nested_original_bodies_recovered=0),sort_keys=True))
    if primary is not None:
        raise primary

if __name__ == "__main__":
    main()
