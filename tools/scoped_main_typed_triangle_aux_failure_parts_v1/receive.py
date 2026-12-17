#!/usr/bin/env python3
"""Authenticate the entire original typed2877 auxiliary failure archive and relay complete diagnostics, process streams and related source bytes without archived-code execution."""
import argparse
import hashlib
import importlib.util
import json
import os
import re
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CONTRACT_ID = {"bytes":195469,"sha256":"5cb1f7b236aea03596285abb1264e2707baeb1aa93d9eee379b4500f6b7e7d20"}

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def save(path, value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("x",encoding="utf-8") as stream:
        stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")

def read_source(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete source: "+str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")
    physical = {key:getattr(before,key) for key in fields}
    need(physical == {key:getattr(after,key) for key in fields}, "complete stable source read")
    if expected is not None:
        need(identity(raw) == expected, "complete fixed source identity: "+str(path))
    return raw,physical

def sources(output):
    contract_path = HERE/"source-contract.json"
    contract_raw,contract_stat = read_source(contract_path,CONTRACT_ID)
    contract = json.loads(contract_raw)
    need(contract["schema"] == "heptatorch.typed-main2877.auxiliary-failure-parts.v1"
         and contract["repository"] == os.environ["GITHUB_REPOSITORY"]
         and contract["part_bytes"] == 1048576, "fixed original failed auxiliary run diagnostic scope")
    raw,own_stat = read_source(Path(__file__))
    retained = {contract_path:(contract_raw,contract_stat),Path(__file__).resolve():(raw,own_stat)}
    for path in (HERE/"source-edits.json",HERE/"README.md",
                 ROOT/contract["prepared_workflow"],ROOT/contract["prepared_workflow_edits"]):
        retained[path] = read_source(path)
    for fact in contract["fixed_inputs"].values():
        path = ROOT/helper_normalized(fact["path"])
        retained[path] = read_source(path,dict(bytes=fact["bytes"],sha256=fact["sha256"]))
    for path,(raw,_) in retained.items():
        target = output/"sources"/path.relative_to(ROOT)
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as stream:
            stream.write(raw)
        need(target.read_bytes() == raw, "every complete fixed source copy")
    helper_path = ROOT/contract["helper"]["path"]
    spec = importlib.util.spec_from_file_location("typed2877_auxiliary_fixed_original_archive_reader",helper_path)
    helper = importlib.util.module_from_spec(spec)
    exec(compile(retained[helper_path][0],str(helper_path),"exec",dont_inherit=True,optimize=0),helper.__dict__)
    return contract,helper,retained

def source_recheck(retained, output):
    result = {}
    for path,(raw,physical) in retained.items():
        current,current_stat = read_source(path)
        need(current == raw and current_stat == physical
             and (output/"sources"/path.relative_to(ROOT)).read_bytes() == raw,
             "all complete actual receiver sources remain unchanged")
        result[path.relative_to(ROOT).as_posix()] = dict(identity=identity(raw),physical=physical)
    return result

def official(contract,helper,token,output):
    run = helper.api_json(contract,"/actions/runs/"+str(contract["source_run"]),token,output/"source-run.json")
    jobs = helper.api_json(contract,"/actions/runs/"+str(contract["source_run"])+"/jobs?per_page=100",token,output/"source-jobs.json")
    artifact = helper.api_json(contract,"/actions/artifacts/"+str(contract["artifact_id"]),token,output/"source-artifact.json")
    need(run["id"] == contract["source_run"] and run["run_attempt"] == contract["source_attempt"]
         and run["head_sha"] == contract["source_head"] and run["path"] == contract["source_workflow"]
         and run["status"] == "completed" and run["conclusion"] == "failure",
         "the exact original failed auxiliary run")
    need(jobs["total_count"] == len(jobs["jobs"]) == 1, "the entire single-job source run")
    job, = jobs["jobs"]
    need(job["id"] == contract["source_job"] and job["run_id"] == contract["source_run"]
         and job["status"] == "completed" and job["conclusion"] == "failure"
         and job["head_sha"] == contract["source_head"] and job["name"] == contract["expected_source_job_name"]
         and [{key:row[key] for key in ("number","name","status","conclusion")} for row in job["steps"]]
             == contract["expected_source_steps"],
         "the exact original failed auxiliary job and all24 official step outcomes")
    need(artifact["id"] == contract["artifact_id"] and artifact["name"] == contract["artifact_name"]
         and artifact["size_in_bytes"] == contract["zip"]["bytes"]
         and artifact["digest"] == "sha256:"+contract["zip"]["sha256"]
         and artifact["expired"] is False
         and artifact["workflow_run"]["id"] == contract["source_run"]
         and artifact["workflow_run"]["head_sha"] == contract["source_head"],
         "whole fixed report artifact identity and provenance")
    return dict(run=run,jobs=jobs,artifact=artifact)

def no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "no duplicate JSON keys")
        result[key] = value
    return result

def parse_json(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=no_duplicate_keys,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))

def helper_normalized(name):
    need(type(name) is str and name and "\x00" not in name and "\\" not in name,
         "complete nonempty relative member name")
    path = PurePosixPath(name)
    need(not path.is_absolute() and str(path) == name
         and all(part not in ("",".","..") for part in path.parts), "exact relative member components")
    return path

def normalized(value):
    need(type(value) is str and value and "\0" not in value, "nonempty complete path text")
    parsed = PurePosixPath(value)
    need(not parsed.is_absolute() and str(parsed) == value
         and not any(part in ("", ".", "..") for part in parsed.parts),
         "one normalized relative archive path")
    return parsed

def failure_member_table(manifest, contract):
    need(manifest["schema"] == "heptatorch-evidence-archive-v1"
         and manifest["qualification"] == "transport-only"
         and manifest["missing_inputs"] == contract["missing_inputs"]
         and set(manifest["source_roots"]) == set(contract["source_roots"]),
         "complete original archive manifest and all original roots")
    need(manifest["archive"]["path"] == "native-evidence.tar"
         and manifest["archive"]["sha256"] == contract["tar_sha256"]
         and type(manifest["archive"]["size"]) is int
         and 0 < manifest["archive"]["size"] <= 8 << 30
         and len(manifest["members"]) == contract["members"],
         "fixed complete original TAR identity and all members")
    members = {}
    digest_pattern = re.compile(r"[0-9a-f]{64}\Z")
    for row in manifest["members"]:
        path = str(normalized(row["path"]))
        need(path not in members and normalized(path).parts[0] in manifest["source_roots"],
             "unique original member below one original root")
        need(re.fullmatch(r"[0-7]{4}", row["mode"]) is not None
             and type(row["uid"]) is int and type(row["gid"]) is int
             and type(row["mtime_ns"]) is int, "exact file mode and integer ownership/time")
        kind = row["kind"]
        need(kind in ("directory", "symlink", "file"), "only original archive member types")
        if kind == "file":
            need(type(row["size"]) is int and row["size"] >= 0
                 and digest_pattern.fullmatch(row["sha256"]) is not None,
                 "complete regular-file size and digest")
            if "hardlink_to" in row:
                target = str(normalized(row["hardlink_to"]))
                need(target in members and members[target]["kind"] == "file"
                     and members[target]["sha256"] == row["sha256"]
                     and members[target]["size"] == row["size"],
                     "hardlink refers to an entire previously authenticated file")
        elif kind == "symlink":
            need(type(row["target"]) is str and "\0" not in row["target"]
                 and hashlib.sha256(os.fsencode(row["target"])).hexdigest() == row["target_sha256"],
                 "entire symbolic target text and its digest without following it")
        members[path] = row
    for path, expected in contract["source_pins"].items():
        need(path in members and members[path]["kind"] == "file"
             and dict(bytes=members[path]["size"], sha256=members[path]["sha256"]) == expected,
             "whole source snapshot matches the independently fetched actual run head: " + path)
    for suffix in contract["required_suffixes"]:
        selected = [path for path, row in members.items()
                    if path.endswith("/"+suffix) and row["kind"] == "file"]
        need(selected, "every complete original/candidate observation kind is retained: "+suffix)
    return members

def failure_manifest(manifest,contract):
    need(type(manifest) is dict and type(manifest.get("members")) is list
         and manifest.get("requested_inputs")==contract["requested_inputs"],
         "all657 exact original archive selections in original order")
    roots=manifest["source_roots"]
    need(type(roots) is dict and set(roots)==set(contract["source_roots"]),
         "all four actual original cold/workspace/auxiliary/reference roots")
    paths={}
    for label,value in roots.items():
        need(type(value) is str and "\x00" not in value and "\\" not in value,
             "complete ordinary original root text")
        path=PurePosixPath(value)
        need(path.is_absolute() and str(path)==value and ".." not in path.parts,
             "canonical complete original absolute root")
        if label in contract["source_root_basenames"]:
            need(path.name==contract["source_root_basenames"][label],
                 "exact original workflow root basename")
        paths[label]=path
    need(len(set(paths.values()))==len(paths)
         and all(first not in second.parents for first in paths.values()
                 for second in paths.values() if first!=second),
         "distinct nonoverlapping original roots without path rebasing")
    names={str(helper_normalized(row["path"])) for row in manifest["members"]}
    requested=contract["requested_inputs"]
    need(len(requested)==len(set(requested))==657
         and all(str(helper_normalized(name))==name for name in requested),
         "complete original normalized selection census")
    missing=[name for name in requested
             if name not in names and not any(value.startswith(name+"/") for value in names)]
    need(manifest["missing_inputs"]==missing,
         "exact original missing selections derived from every original member; no invented success output")
    tar_fact=dict(bytes=manifest["archive"]["size"],sha256=manifest["archive"]["sha256"])
    need(type(tar_fact["bytes"]) is int and 0<tar_fact["bytes"]<=contract["max_tar_bytes"]
         and type(tar_fact["sha256"]) is str and re.fullmatch(r"[0-9a-f]{64}",tar_fact["sha256"]),
         "entire original TAR extent and digest")
    member_contract=dict(source_roots=contract["source_roots"],tar_sha256=tar_fact["sha256"],
        members=len(manifest["members"]),missing_inputs=missing,source_pins={
            "workspace/"+path:fact for path,fact in contract["archived_source_pins"].items()},
        required_suffixes=[])
    members=failure_member_table(manifest,member_contract)
    need(len(contract["archived_source_pins"])==639,
         "all639 actual original source pins remain required even after failure")
    return members,tar_fact,missing

def archive(zip_path,contract,helper,output):
    """Read every byte of the exact four-member failed-run ZIP, including its entire TAR."""
    expected=set(contract["original_zip_members"])
    selected,records,names={},[],set()
    with zipfile.ZipFile(zip_path,"r") as source:
        infos=source.infolist()
        need(len(infos)==len(expected)==4,"exact four original ZIP members")
        for info in infos:
            name=str(helper_normalized(info.filename))
            need(info.filename==info.orig_filename and name in expected and name not in names
                 and not info.is_dir() and not (info.flag_bits&1)
                 and info.compress_type in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED),
                 "all exact original ordinary unencrypted ZIP member names")
            names.add(name)
            mode=info.external_attr>>16
            need(stat.S_IFMT(mode) in (0,stat.S_IFREG),"no symlink or special original ZIP entry")
            limit=contract["max_tar_bytes"] if name=="native-evidence.tar" else contract["max_member_bytes"]
            need(type(info.file_size) is int and 0<info.file_size<=limit,"whole declared ZIP extent")
            record=dict(name=name,bytes=info.file_size,compressed_bytes=info.compress_size,
                CRC=info.CRC,flags=info.flag_bits,compression=info.compress_type,
                external_attr=info.external_attr,create_system=info.create_system,
                timestamp=list(info.date_time),header_offset=info.header_offset,
                extra=identity(info.extra),comment=identity(info.comment))
            if name!="native-evidence.tar":
                with source.open(info,"r") as stream:
                    raw=stream.read(limit+1)
                    need(len(raw)==info.file_size and stream.read(1)==b"",
                         "every whole original ZIP metadata file through CRC and EOF")
                selected[name]=raw
                record.update(identity=identity(raw),complete_EOF_and_CRC=True)
                path=output/"original-archive"/name
                path.parent.mkdir(parents=True,exist_ok=True)
                with path.open("xb") as stream:
                    stream.write(raw)
            records.append(record)
        need(names==expected and set(selected)==expected-{"native-evidence.tar"},
             "all original ZIP entries accounted for without outcome filtering")
        comment=identity(source.comment)
    manifest=helper.parse_json(selected["manifest.json"])
    members,tar_fact,missing=failure_manifest(manifest,contract)
    need(next(row for row in records if row["name"]=="native-evidence.tar")["bytes"]==tar_fact["bytes"],
         "original TAR ZIP entry equals entire manifest extent")
    checksums=(tar_fact["sha256"]+"  native-evidence.tar\n"
               +identity(selected["manifest.json"])["sha256"]+"  manifest.json\n").encode("ascii")
    need(selected["SHA256SUMS"]==checksums,"entire exact original checksum file")
    return selected,manifest,members,dict(members=records,member_count=4,comment=comment,
        complete_uncompressed_bytes=sum(row["bytes"] for row in records),TAR=tar_fact,
        original_requested_inputs=contract["requested_inputs"],original_missing_inputs=missing,
        all_ZIP_metadata_read_through_EOF_and_CRC=True,complete_TAR_read_pending=True,
        original_TAR_identity_origin="complete manifest inside the fixed authenticated ZIP",
        archived_source_executed=False,original_failure_reclassified=False)

def original_path(name,manifest):
    parts = helper_normalized(name).parts
    need(len(parts)>1 and parts[0] in manifest["source_roots"], "exact original member root")
    return str(PurePosixPath(manifest["source_roots"][parts[0]]).joinpath(*parts[1:]))

def member_identity(name,members):
    need(name in members and members[name]["kind"] == "file", "every required complete original file: "+name)
    return dict(bytes=members[name]["size"],sha256=members[name]["sha256"])

def select_payloads(members,contract):
    requested={}
    def add(name,role):
        helper_normalized(name)
        member_identity(name,members)
        requested.setdefault(name,role)
    for path in contract["whole_source_paths"]:
        add("workspace/"+path,"whole-original-related-source")
    for name,row in sorted(members.items()):
        if row["kind"]!="file":
            continue
        leaf=PurePosixPath(name).name
        if name.startswith("auxiliary/") and "/producer/" not in name:
            if (leaf.endswith((".json",".jsonl",".ndjson",".maps",".limits",".log",".stdout",".stderr"))
                or leaf in ("stdout","stderr","stdout.bin","stderr.bin")
                or name.startswith("auxiliary/sessions/processes/")):
                add(name,"whole-original-auxiliary-diagnostic")
        if name.startswith("reference/evidence/") and "/observed/" not in name:
            if (leaf.endswith((".json",".jsonl",".ndjson",".stdout",".stderr"))
                or leaf in ("stdout","stderr","stdout.bin","stderr.bin")
                or name.startswith("reference/evidence/domain-reference/execution/")):
                add(name,"whole-original-reference-custody-or-process-diagnostic")
        if name.startswith("cold/") and leaf.endswith((".json",".stdout",".stderr")):
            add(name,"whole-original-build-report-or-process-diagnostic")
        for side in ("a","b"):
            if name.startswith("cold/native-pair/"+side+"/native/"):
                add(name,"whole-original-native-build-file-or-stream")
        if (name.startswith(("cold/","auxiliary/","reference/evidence/"))
            and (leaf in ("stdout","stderr","stdout.bin","stderr.bin","runner.stdout","runner.stderr")
                 or leaf.endswith((".stdout",".stderr")))):
            add(name,"whole-original-supervised-process-stream")
    for name in contract["native_members"]:
        if name in members:
            add(name,"whole-original-native-binary")
    candidate=contract["candidate_source_member"]
    if candidate in members:
        need(member_identity(candidate,members)==contract["candidate_source_identity"],
             "entire actual archived typed2877 aggregate has the exact frozen fbf4 identity")
        add(candidate,"whole-original-typed2877-aggregate-source")
    need(requested,"nonempty complete original diagnostic and source selection")
    return requested

def retain_tar(zip_path,manifest,members,requested,helper,output):
    """Stream every TAR member; copy only complete declared files and all hardlink payloads."""
    copies = {}
    for name in requested:
        target = name
        seen = set()
        while "hardlink_to" in members[target]:
            need(target not in seen,"acyclic prior complete hardlink target")
            seen.add(target)
            target = members[target]["hardlink_to"]
        need(members[target]["kind"]=="file","selected whole file has an ordinary source payload")
        copies.setdefault(target,[]).append(name)
    def visitor(event,row,sink):
        if event == "end":
            return None
        names = copies.get(row["path"],[])
        if not names:
            return None
        paths = []
        for name in names:
            path = output/"original-files"/helper_normalized(name)
            path.parent.mkdir(parents=True,exist_ok=True)
            paths.append(path)
        return helper.MultipleFiles(paths)
    with zipfile.ZipFile(zip_path,"r") as zipped:
        whole = helper.parse_tar(zipped,manifest,members,visitor)
    result = {}
    for name,role in sorted(requested.items()):
        raw,_ = read_source(output/"original-files"/helper_normalized(name),member_identity(name,members))
        result[name] = dict(role=role,identity=identity(raw))
    return whole,result

def validate_native_archive(selected,manifest,members,contract):
    raw = selected["native-member-readback.json"]
    actual = parse_json(raw)
    binaries,missing = {},[]
    for name in contract["native_members"]:
        if name not in members:
            missing.append(name)
            continue
        row = members[name]
        need(row["kind"]=="file" and "hardlink_to" not in row, "every actually present complete independent native original")
        fact = member_identity(name,members)
        binaries[name] = dict(original_path=original_path(name,manifest),archived=fact,original=fact,
            mode=int(row["mode"],8),every_byte_equal=True,original_EOF=True,
            original_physical_state_unchanged=True)
    expected = dict(schema="heptatorch.nested-options-logical.archive-readback.v1",
        status="PASS_COMPLETE_SEQUENTIAL_ARCHIVE_READBACK",qualification="transport-only",
        archive=dict(bytes=manifest["archive"]["size"],sha256=manifest["archive"]["sha256"]),
        manifest=identity(selected["manifest.json"]),checksums=identity(selected["SHA256SUMS"]),
        complete_members=len(members),
        complete_file_payload_identities=sum(row["kind"]=="file" for row in members.values()),
        selected_native_binaries=binaries,missing_selected_native_paths=missing,
        all_declared_member_payloads_and_modes_verified=True,
        selected_native_original_bytes_hashes_modes_and_extents_equal=True,
        single_sequential_archive_readback_pass=True,files_extracted=False,
        archived_producer_code_executed=False,compiler_executed=False,native_executed=False,
        actual_Torch_executed=False,earlier_failure_conclusions_changed=False,
        runtime_qualified=False,full_pytorch_rewrite_complete=False)
    need(json.dumps(actual,sort_keys=True,separators=(",",":"),allow_nan=False)
         == json.dumps(expected,sort_keys=True,separators=(",",":"),allow_nan=False), "all21 fields of the complete original archive readback, not its five-field stdout projection")
    return dict(whole_original_receipt=identity(raw),complete_fields=len(actual),
        original_physical_checks_retained_without_recreating_original_files=True,
        original_stdout_projection_independently_observed=False,
        complete_original_receipt=actual)

def diagnostics(output,manifest,members,requested,contract):
    """Keep complete original bytes; report parsing and bindings never reinterpret the failure."""
    documents,observations={},{}
    for name,role in sorted(requested.items()):
        row=dict(identity=member_identity(name,members),role=role)
        if name.startswith("workspace/"):
            continue
        leaf=PurePosixPath(name).name
        if leaf.endswith(".json"):
            raw=read_source(output/"original-files"/helper_normalized(name),row["identity"])[0]
            try:
                value=parse_json(raw)
                documents[name]=value
                row["JSON_type"]=type(value).__name__
                if type(value) is dict:
                    row["top_level_fields"]=sorted(value)
                    row["reported_diagnostic_fields"]={key:value[key] for key in
                        ("schema","status","phase","native_executed","actual_Torch_compared",
                         "exception_type","message","traceback","finish_error","execution_error",
                         "cleanup_errors","timeout_seconds","exit_code","timed_out","forced_cleanup",
                         "stdout_EOF","stderr_EOF","cases","frames","owner_observations",
                         "original_late_invalid_status") if key in value}
            except (ValueError,UnicodeError,AssertionError) as exc:
                row["JSON_parse_error"]=dict(type=type(exc).__name__,message=str(exc))
                row["complete_unmodified_raw_file_still_exported"]=True
        observations[name]=row
    expected_paths=list(dict.fromkeys(contract["report_paths"]+contract["original_cold_report_paths"]))
    presence={}
    for name in expected_paths:
        present=name in members
        presence[name]=dict(present_in_original_manifest=present,
            kind=members[name]["kind"] if present else None,
            complete_regular_file_exported=name in requested,
            stage_execution_inferred_from_presence=False)
    stream_checks=[]
    for name,value in sorted(documents.items()):
        if PurePosixPath(name).name!="runner.json" or type(value) is not dict:
            continue
        directory=str(PurePosixPath(name).parent)
        record=dict(runner=name,runner_identity=member_identity(name,members),streams={})
        for channel in ("stdout","stderr"):
            path=directory+"/runner."+channel
            keys=(channel+"_bytes",channel+"_sha256")
            present=path in members and members[path]["kind"]=="file"
            complete=path in requested
            expected={key:value[key] for key in keys if key in value}
            observation=dict(path=path,present_in_original_manifest=present,
                complete_file_exported=complete,original_declared_fields=expected)
            if present:
                observation["actual_manifest_identity"]=member_identity(path,members)
            if complete and all(key in value for key in keys):
                declared=dict(bytes=value[keys[0]],sha256=value[keys[1]])
                observation["declared_identity_has_exact_types"]=(
                    type(declared["bytes"]) is int and type(declared["sha256"]) is str)
                observation["full_bytes_match_original_receipt"]=(
                    observation["declared_identity_has_exact_types"]
                    and member_identity(path,members)==declared)
            record["streams"][channel]=observation
        stream_checks.append(record)
    embedded=[]
    launcher_name="auxiliary/sessions/report.json"
    launcher=documents.get(launcher_name)
    if type(launcher) is dict and type(launcher.get("stages")) is list:
        for index,stage in enumerate(launcher["stages"]):
            if type(stage) is not dict:
                embedded.append(dict(index=index,original_stage_type=type(stage).__name__))
                continue
            name=stage.get("name")
            observation=dict(index=index,original_stage_name=name,original_status=stage.get("status"))
            if name in ("negative-native","negative-replay"):
                for key,path in (
                    ("actual_runner","auxiliary/sessions/processes/"+name+"/runner.json"),
                    ("actual_result","auxiliary/sessions/"+name+"/report.json")):
                    present=path in members and members[path]["kind"]=="file"
                    item=dict(path=path,embedded_value_present=key in stage,
                        embedded_identity_present=key+"_identity" in stage,
                        separate_file_present=present,separate_file_exported=path in requested)
                    if present:
                        item["separate_identity"]=member_identity(path,members)
                    if present and key+"_identity" in stage:
                        item["whole_identity_equal"]=stage[key+"_identity"]==member_identity(path,members)
                    if key in stage and path in documents:
                        item["whole_JSON_object_equal"]=(
                            json.dumps(stage[key],sort_keys=True,separators=(",",":"),allow_nan=False)
                            ==json.dumps(documents[path],sort_keys=True,separators=(",",":"),allow_nan=False))
                    observation[key]=item
            embedded.append(observation)
    return dict(schema="heptatorch.typed-main2877.original-auxiliary-failure-diagnostics.v1",
        original_run_conclusion="failure",original_job_conclusion="failure",
        original_source_run=contract["source_run"],original_source_job=contract["source_job"],
        original_expected_late_invalid_status=7,original_missing_inputs=manifest["missing_inputs"],
        complete_manifest_members=len(members),complete_selected_files=len(requested),
        complete_selected_file_identities={name:member_identity(name,members) for name in sorted(requested)},
        expected_report_presence=presence,raw_report_and_diagnostic_observations=observations,
        original_supervisor_stream_binding_observations=stream_checks,
        whole_launcher_embedded_object_binding_observations=embedded,
        complete_raw_reports_are_exported_in_full=True,parse_projection_replaces_raw_reports=False,
        observation_mismatches_reclassify_original_failure=False,stage_execution_inferred=False,
        native_execution_flags_are_attributed_to_original_reports_only=True,
        Owner_payloads_decoded=False,numerical_replay_executed=False,
        original_failure_reclassified=False,archived_source_executed=False,
        native_or_Torch_executed=False,application_qualified=False)

def complete_payload_census(files,contract):
    names={row["path"]:row for row in files}
    need(len(names)==len(files) and 0<len(names)<=contract["maximum_selected_files"]+3,
         "unique complete selected-file census including empty actual streams")
    for row in files:
        name=str(helper_normalized(row["path"]))
        fact=row["identity"]
        need(name.startswith(("original-files/","original-archive/"))
             and set(fact)=={"bytes","sha256"} and type(fact["bytes"]) is int and fact["bytes"]>=0
             and type(fact["sha256"]) is str and re.fullmatch(r"[0-9a-f]{64}",fact["sha256"])
             and type(row["role"]) is str,"every complete selected extent and exact identity")
    for path in contract["whole_source_paths"]:
        name="original-files/workspace/"+path
        need(name in names and names[name]["role"]=="whole-original-related-source"
             and names[name]["identity"]==contract["archived_source_pins"][path],
             "every entire original related Python/source file remains present and exact")
    for name in ("manifest.json","SHA256SUMS","native-member-readback.json"):
        need("original-archive/"+name in names,"all three whole original ZIP metadata files")
    return dict(complete_files=len(files),complete_related_source_files=len(contract["whole_source_paths"]),
        complete_native_files_present=sum("original-files/"+name in names for name in contract["native_members"]),
        actual_report_files_present=sum("original-files/"+name in names
            for name in contract["report_paths"]+contract["original_cold_report_paths"]),
        original_archive_metadata_files=3,empty_files=sum(row["identity"]["bytes"]==0 for row in files),
        absent_reports_are_not_fabricated=True,original_failure_reclassified=False)

def selection_census(output,requested,contract,helper):
    files=[]
    roles={}
    for name,role in sorted(requested.items()):
        raw,_=read_source(output/helper_normalized(name))
        row=dict(path=name,role=role,identity=identity(raw))
        files.append(row)
        own=roles.setdefault(role,dict(files=0,bytes=0))
        own["files"]+=1
        own["bytes"]+=len(raw)
    total=sum(row["identity"]["bytes"] for row in files)
    result=dict(schema="heptatorch.typed-main2877.auxiliary-failure.prepack-census.v1",
        complete_files=files,total_files=len(files),total_bytes=total,role_totals=roles,
        maximum_payload_bytes=contract["maximum_payload_bytes"],
        maximum_bundles=contract["maximum_bundles"],per_bundle_bytes=contract["max_report_bytes"],
        maximum_parts=contract["maximum_parts"],part_bytes=contract["part_bytes"],
        fits_declared_payload_budget=0<total<=contract["maximum_payload_bytes"],
        maximum_selected_files=contract["maximum_selected_files"],
        fits_declared_file_population=len(files)<=contract["maximum_selected_files"]+3,
        packing_started=False,successful_preparation_claimed=False,original_failure_reclassified=False,
        native_or_Torch_executed=False)
    save(output/"complete-selection-before-packing.json",result)
    raw=read_source(output/"complete-selection-before-packing.json")[0]
    for row in helper.binary_chunks("complete-selection-before-packing.json",raw,
                                   "complete-original-file-census-before-bundle-budget"):
        print(json.dumps(row,sort_keys=True,separators=(",",":")),flush=True)
    need(result["fits_declared_payload_budget"] and result["fits_declared_file_population"],
         "all original file identities and total saved before enforcing192MiB receiving budget; no truncation")
    return result

def pack_payloads(output,requested,contract):
    files,parts,work = [],[],[]
    total,digest = 0,hashlib.sha256()
    limit = contract["max_report_bytes"]
    try:
        for name,role in sorted(requested.items()):
            path = output/helper_normalized(name)
            raw,before = read_source(path)
            start,cursor = total,0
            need(total+len(raw)<=contract["maximum_payload_bytes"],
                 "all selected complete original file bytes fit the explicit192MiB total receiving ceiling")
            while cursor<len(raw):
                index=total//limit
                need(index<contract["maximum_bundles"],"complete payload fits at most three explicit64MiB bundles")
                if index==len(work):
                    member=contract["bundle_members"][index]
                    work.append(dict(member=member,offset=total,bytes=0,digest=hashlib.sha256(),
                                     stream=(output/member).open("xb")))
                row=work[index]
                count=min(len(raw)-cursor,limit-row["bytes"])
                block=raw[cursor:cursor+count]
                need(count>0,"every original byte advances the complete bounded bundle")
                row["stream"].write(block)
                row["digest"].update(block)
                digest.update(block)
                row["bytes"]+=count
                total+=count
                cursor+=count
            current,after = read_source(path)
            need(current==raw and after==before,"whole selected original payload stable during packing")
            files.append(dict(path=name,role=role,bundle_offset=start,identity=identity(raw)))
    finally:
        for row in work:
            row["stream"].close()
    need(total>0 and len(work)<=contract["maximum_bundles"]
         and sum(row["identity"]["bytes"] for row in files)==total,
         "every original file remains complete in the ordered whole payload stream")
    bundles=[]
    for index,row in enumerate(work):
        expected=dict(bytes=row["bytes"],sha256=row["digest"].hexdigest())
        raw,_=read_source(output/row["member"],expected)
        need(0<len(raw)<=limit and (index==len(work)-1 or len(raw)==limit),
             "each complete bundle has the original64MiB ceiling and exact preceding boundary")
        local=[]
        for offset in range(0,len(raw),contract["part_bytes"]):
            part=dict(index=len(parts),offset=row["offset"]+offset,bundle_index=index,
                      bundle_part_index=len(local),bundle_offset=offset,
                      **identity(raw[offset:offset+contract["part_bytes"]]))
            local.append(part)
            parts.append(part)
        need(1<=len(local)<=contract["maximum_parts_per_bundle"]
             and sum(part["bytes"] for part in local)==len(raw),"all whole bytes of each64MiB bundle")
        bundles.append(dict(member=row["member"],offset=row["offset"],identity=expected,
                            parts=local,part_count=len(local)))
    need(1<=len(parts)<=contract["maximum_parts"]
         and len(parts)==(total+contract["part_bytes"]-1)//contract["part_bytes"]
         and sum(row["bytes"] for row in parts)==total,"complete flat bounded part matrix and exact full EOF")
    return dict(layout="ordered-complete-file-stream-in-bounded-bundles.v2",
                identity=dict(bytes=total,sha256=digest.hexdigest()),files=files,bundles=bundles,
                parts=parts,part_count=len(parts),part_bytes=contract["part_bytes"])

def artifact_inventory(output):
    result = {}
    for directory,dirs,names in os.walk(output,followlinks=False):
        for name in dirs:
            need(not (Path(directory)/name).is_symlink(), "only own ordinary artifact directories")
        for name in names:
            path = Path(directory)/name
            need(path.name not in ("payload-plan.json","readback.json"),
                 "complete artifact inventory precedes its two own index reports")
            raw,_ = read_source(path)
            result[path.relative_to(output).as_posix()] = identity(raw)
    return result

def final_artifact_inventory(output):
    result = {}
    for directory,dirs,names in os.walk(output,followlinks=False):
        for name in dirs:
            need(not (Path(directory)/name).is_symlink(), "only own ordinary artifact directories")
        for name in names:
            path = Path(directory)/name
            if path.name in ("payload-plan.json","readback.json"):
                need(path.parent==output,"the two index reports are admitted only at the artifact root")
            raw,_ = read_source(path)
            result[path.relative_to(output).as_posix()] = identity(raw)
    return result

def prepare_payloads(args,contract,helper,retained,output,zip_path):
    helper_proof=helper.source_proof()
    save(output/"complete-live-archive-helper-proof.json",helper_proof)
    token=os.environ.pop("GITHUB_TOKEN")
    official_metadata=official(contract,helper,token,output)
    zip_fact=helper.download(contract,token,zip_path)
    del token
    selected,manifest,members,zip_proof=archive(zip_path,contract,helper,output)
    requested=select_payloads(members,contract)
    whole,copied=retain_tar(zip_path,manifest,members,requested,helper,output)
    need(whole==zip_proof["TAR"],"entire original failed-run TAR read through ZIP CRC and EOF")
    zip_proof["complete_TAR_read_pending"]=False
    zip_proof["complete_TAR_read_through_EOF_and_CRC"]=True
    for row in zip_proof["members"]:
        if row["name"]=="native-evidence.tar":
            row.update(identity=whole,complete_EOF_and_CRC=True)
    original_receipt=validate_native_archive(selected,manifest,members,contract)
    actual=diagnostics(output,manifest,members,requested,contract)
    payloads={"original-files/"+name:value["role"] for name,value in copied.items()}
    payloads.update({"original-archive/"+name:"whole-original-ZIP-metadata-file" for name in selected})
    census_before_packing=selection_census(output,payloads,contract,helper)
    packed=pack_payloads(output,payloads,contract)
    census=complete_payload_census(packed["files"],contract)
    for name,expected in actual["complete_selected_file_identities"].items():
        found=[row for row in packed["files"] if row["path"]=="original-files/"+name]
        need(len(found)==1 and found[0]["identity"]==expected,"all selected original bytes exported without truncation")
    bindings=source_recheck(retained,output)
    save(output/"complete-original-archive-readback.json",dict(
        original_ZIP=zip_fact,complete_ZIP_readback=zip_proof,complete_TAR=whole,
        original_manifest=identity(selected["manifest.json"]),complete_members=len(members),
        every_complete_member_payload_and_mode_read=True,
        complete_original_native_receipt=original_receipt,
        archived_source_executed=False,native_or_Torch_executed=False,
        original_failure_reclassified=False))
    save(output/"complete-original-auxiliary-diagnostics.json",actual)
    complete_inputs=artifact_inventory(output)
    plan=dict(schema="heptatorch.typed-main2877.complete-auxiliary-failure-parts-manifest.v1",
        source_artifact=contract["artifact_id"],source_zip=contract["zip"],
        source_run=contract["source_run"],source_job=contract["source_job"],source_head=contract["source_head"],
        complete_original_TAR=whole,complete_original_manifest=identity(selected["manifest.json"]),
        complete_original_reports_and_streams=actual,complete_payload=packed,
        expected_complete_population=census,complete_selection_before_packing=census_before_packing,
        complete_artifact_payloads=complete_inputs,
        official_original_failed_run=official_metadata,
        original_failure_unchanged=True,original_expected_late_invalid_status=7,
        native_or_Torch_executed=False,application_qualified=False)
    save(output/"payload-plan.json",plan)
    plan_raw=read_source(output/"payload-plan.json")[0]
    receipt=dict(schema="heptatorch.typed-main2877.complete-auxiliary-failure-preparation.v1",
        status="PASS_COMPLETE_ORIGINAL_AUXILIARY_FAILURE_ARCHIVE_AND_DIAGNOSTIC_BYTES",
        official_source=official_metadata,whole_original_ZIP=zip_fact,
        complete_original_archive=zip_proof,whole_original_native_archive_receipt=original_receipt,
        complete_report_readback=actual,complete_manifest=identity(plan_raw),
        complete_receiver_sources=bindings,complete_original_population=census,
        original_failure_unchanged=True,original_expected_late_invalid_status=7,
        archived_source_executed=False,native_or_Torch_executed=False,
        application_qualified=False,full_pytorch_rewrite_complete=False)
    save(output/"readback.json",receipt)
    need(source_recheck(retained,output)==bindings,"complete source custody through preparation EOF")
    final_inventory=final_artifact_inventory(output)
    readback_raw=read_source(output/"readback.json")[0]
    expected_inventory=dict(complete_inputs)
    expected_inventory.update({"payload-plan.json":identity(plan_raw),"readback.json":identity(readback_raw)})
    total_bytes=sum(fact["bytes"] for fact in final_inventory.values())
    expected_total=sum(fact["bytes"] for fact in complete_inputs.values())+len(plan_raw)+len(readback_raw)
    checks=dict(exact_complete_files=final_inventory==expected_inventory,
        exact_member_count=len(final_inventory)==len(complete_inputs)+2,
        complete_member_count_within_limit=len(final_inventory)<=contract["prepared_max_members"],
        total_bytes_equal=total_bytes==expected_total,
        total_uncompressed_bytes_within_limit=total_bytes<=contract["max_total_uncompressed_bytes"],
        every_complete_member_within_limit=all(fact["bytes"]<=contract["max_member_bytes"]
                                              for fact in final_inventory.values()))
    final_inventory_diagnostic=dict(schema="heptatorch.complete-prepared-inventory-before-matrix.v1",
        complete_actual_inventory=final_inventory,complete_expected_inventory=expected_inventory,
        actual_member_count=len(final_inventory),expected_member_count=len(complete_inputs)+2,
        actual_total_uncompressed_bytes=total_bytes,expected_total_uncompressed_bytes=expected_total,
        limits={key:contract[key] for key in
                ("prepared_max_members","max_member_bytes","max_total_uncompressed_bytes")},
        checks=checks,matrix_emitted=False,native_or_Torch_executed=False)
    if not all(checks.values()):
        save(output/"complete-prepared-inventory-failure.json",final_inventory_diagnostic)
    diagnostic_raw=(json.dumps(final_inventory_diagnostic,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("utf-8")
    for record in helper.binary_chunks("complete-prepared-inventory-before-matrix.json",diagnostic_raw,
                                      "complete-actual-preparation-inventory-before-matrix"):
        print(json.dumps(record,sort_keys=True,separators=(",",":")),flush=True)
    need(all(checks.values()),
         "whole preparation inventory including both complete index JSON files is inside every unchanged ZIP limit")
    with open(os.environ["GITHUB_OUTPUT"],"a",encoding="utf-8") as stream:
        stream.write("matrix="+json.dumps({"part":list(range(packed["part_count"]))},separators=(",",":"))+"\n")
        stream.write("manifest_sha256="+identity(plan_raw)["sha256"]+"\n")
    for row in helper.binary_chunks("payload-plan.json",plan_raw,"complete-original-auxiliary-failure-payload-manifest"):
        print(json.dumps(row,sort_keys=True,separators=(",",":")),flush=True)
    print(json.dumps(dict(status=receipt["status"],complete_manifest=identity(plan_raw),
        part_count=packed["part_count"],whole_payload=packed["identity"],
        original_failure_unchanged=True,native_or_Torch_executed=False,
        application_qualified=False),sort_keys=True),flush=True)

def prepared_official(args,contract,helper,token,output):
    run_id=int(os.environ["GITHUB_RUN_ID"])
    attempt=int(os.environ["GITHUB_RUN_ATTEMPT"])
    run=helper.api_json(contract,"/actions/runs/"+str(run_id),token,output/"prepared-run.json")
    first=helper.api_json(contract,"/actions/runs/"+str(run_id)+"/jobs?per_page=100&page=1",
                          token,output/"prepared-jobs-1.json")
    need(type(first["total_count"]) is int and 2<=first["total_count"]<=193,
         "entire prepare plus at-most192 complete part jobs")
    pages=[first]
    for page in range(2,(first["total_count"]+99)//100+1):
        pages.append(helper.api_json(contract,"/actions/runs/"+str(run_id)+"/jobs?per_page=100&page="+str(page),
                                     token,output/("prepared-jobs-"+str(page)+".json")))
    rows=[row for page in pages for row in page["jobs"]]
    need(all(page["total_count"]==first["total_count"] for page in pages)
         and len(rows)==len({row["id"] for row in rows})==first["total_count"],
         "all official job pages and exact complete unique job population")
    artifact=helper.api_json(contract,"/actions/artifacts/"+str(args.prepared_artifact),token,output/"prepared-artifact.json")
    need(run["id"]==run_id and run["run_attempt"]==attempt
         and run["head_sha"]==os.environ["GITHUB_SHA"] and run["path"]==contract["prepared_workflow"]
         and run["status"] in ("queued","in_progress"),
         "immutable current receiver run; retain corrected queued aggregate-state compatibility")
    prepared=[row for row in rows if row["name"]==contract["prepared_job"]]
    need(len(prepared)==1 and prepared[0]["status"]=="completed" and prepared[0]["conclusion"]=="success"
         and prepared[0]["run_id"]==run_id and prepared[0]["head_sha"]==os.environ["GITHUB_SHA"],
         "one actually successful complete ZIP/TAR and all-payload preparation")
    prefix=contract["prepared_artifact_prefix"]+"-"+str(run_id)+"-"+str(attempt)
    need(artifact["id"]==args.prepared_artifact and artifact["expired"] is False
         and artifact["name"] in (prefix,prefix+"-retry") and artifact["digest"]=="sha256:"+args.prepared_sha256
         and 0<artifact["size_in_bytes"]<=contract["max_total_uncompressed_bytes"]
         and artifact["workflow_run"]["id"]==run_id
         and artifact["workflow_run"]["head_sha"]==os.environ["GITHUB_SHA"],
         "entire successful preparation artifact and exact same-run provenance")
    return dict(run=run,job_pages=pages,artifact=artifact),dict(
        bytes=artifact["size_in_bytes"],sha256=args.prepared_sha256)

def emit_payload_part(args,contract,helper,retained,output,zip_path):
    need(args.index is not None and args.prepared_artifact is not None
         and args.prepared_sha256 is not None and args.manifest_sha256 is not None
         and re.fullmatch(r"[0-9a-f]{64}",args.prepared_sha256)
         and re.fullmatch(r"[0-9a-f]{64}",args.manifest_sha256),
         "complete successful preparation identity and one exact part index")
    token=os.environ.pop("GITHUB_TOKEN")
    metadata,expected_zip=prepared_official(args,contract,helper,token,output)
    zip_fact=helper.download(dict(contract,artifact_id=args.prepared_artifact,zip=expected_zip),token,zip_path)
    del token
    selected,archive_proof=prepared_archive(zip_path,contract)
    manifest_raw=selected["payload-plan.json"]
    need(identity(manifest_raw)["sha256"]==args.manifest_sha256,"whole successful preparation manifest identity")
    plan=parse_json(manifest_raw)
    preparation=parse_json(selected["readback.json"])
    need(plan["schema"]=="heptatorch.typed-main2877.complete-auxiliary-failure-parts-manifest.v1"
         and plan["source_artifact"]==contract["artifact_id"] and plan["source_zip"]==contract["zip"]
         and plan["source_run"]==contract["source_run"] and plan["source_job"]==contract["source_job"]
         and plan["source_head"]==contract["source_head"]
         and preparation["schema"]=="heptatorch.typed-main2877.complete-auxiliary-failure-preparation.v1"
         and preparation["status"]=="PASS_COMPLETE_ORIGINAL_AUXILIARY_FAILURE_ARCHIVE_AND_DIAGNOSTIC_BYTES"
         and preparation["complete_manifest"]==identity(manifest_raw)
         and preparation["complete_report_readback"]==plan["complete_original_reports_and_streams"],
         "entire successful preparation bound to exact original complete artifact and full report proof")
    for value in (plan,preparation):
        need(value["original_failure_unchanged"] is True and value["native_or_Torch_executed"] is False
             and value["application_qualified"] is False,"transporting the original failure never confers application qualification")
    need(preparation["archived_source_executed"] is False and preparation["full_pytorch_rewrite_complete"] is False,
         "pure transport-only preparation")
    need(plan["original_expected_late_invalid_status"]==7
         and preparation["original_expected_late_invalid_status"]==7,
         "original status7 expectation remains unchanged")
    rows={row["name"]:row for row in archive_proof["members"] if not row["directory"]}
    expected=plan["complete_artifact_payloads"]
    need(set(rows)==set(expected)|{"payload-plan.json","readback.json"},
         "all prepared files declared exactly; no missing or undeclared file")
    for name,fact in expected.items():
        need(rows[name]["identity"]==fact,"every complete prepared file through ZIP CRC and EOF")
    for path,(raw,_) in retained.items():
        name="sources/"+path.relative_to(ROOT).as_posix()
        need(name in rows and rows[name]["identity"]==identity(raw),
             "all entire actual preparing source files equal current fixed receiver sources")
    bundle = plan["complete_payload"]
    need(set(bundle)=={"layout","identity","files","bundles","parts","part_count","part_bytes"}
         and bundle["layout"]=="ordered-complete-file-stream-in-bounded-bundles.v2"
         and bundle["part_bytes"]==contract["part_bytes"]
         and type(bundle["bundles"]) is list and 1<=len(bundle["bundles"])<=contract["maximum_bundles"],
         "whole exact complete diagnostic bundle layout, never a partial original file")
    rebuilt,parts,offset=[],[],0
    for index,value in enumerate(bundle["bundles"]):
        need(set(value)=={"member","offset","identity","parts","part_count"}
             and value["member"]==contract["bundle_members"][index] and value["offset"]==offset,
             "exact ordered canonical whole bundle members and contiguous global offsets")
        member_raw=selected[value["member"]]
        need(identity(member_raw)==value["identity"] and 0<len(member_raw)<=contract["max_report_bytes"]
             and (index==len(bundle["bundles"])-1 or len(member_raw)==contract["max_report_bytes"]),
             "every whole actual bounded64MiB bundle is independently SHA256 checked")
        local=[]
        for local_offset in range(0,len(member_raw),contract["part_bytes"]):
            row=dict(index=len(parts),offset=offset+local_offset,bundle_index=index,
                     bundle_part_index=len(local),bundle_offset=local_offset,
                     **identity(member_raw[local_offset:local_offset+contract["part_bytes"]]))
            local.append(row)
            parts.append(row)
        need(local==value["parts"] and len(local)==value["part_count"]
             and 1<=len(local)<=contract["maximum_parts_per_bundle"],
             "all complete original per-bundle1MiB intervals are reconstructed independently")
        rebuilt.append(member_raw)
        offset+=len(member_raw)
    need(set(selected)=={"payload-plan.json","readback.json","original-archive/manifest.json",
                         "original-archive/SHA256SUMS","original-archive/native-member-readback.json"}
                         |{row["member"] for row in bundle["bundles"]},
         "exact complete present bundle population; no missing or additional bundle")
    raw=b"".join(rebuilt)
    need(identity(raw)==bundle["identity"] and len(raw)==offset
         and 0<len(raw)<=contract["maximum_payload_bytes"],
         "every original diagnostic byte retains its whole identity under the declared192MiB total")
    need(complete_payload_census(bundle["files"],contract)==plan["expected_complete_population"],
         "complete explicit payload population is unchanged across artifact restoration")
    files_end=0
    seen=set()
    for row in bundle["files"]:
        name=str(helper_normalized(row["path"]))
        fact=row["identity"]
        need(name not in seen and row["bundle_offset"]==files_end
             and name in rows and rows[name]["identity"]==fact
             and identity(raw[files_end:files_end+fact["bytes"]])==fact,
             "every whole original file, including a cross-bundle file, retains its complete exact SHA256")
        seen.add(name)
        files_end+=fact["bytes"]
    need(files_end==len(raw),"no omitted or trailing complete original payload bytes")
    need(parts==bundle["parts"] and len(parts)==bundle["part_count"]
         and 1<=len(parts)<=contract["maximum_parts"]
         and len(parts)==(len(raw)+contract["part_bytes"]-1)//contract["part_bytes"]
         and 0<=args.index<len(parts),"entire explicit flat part matrix reconstructed from all complete bundles")
    original_manifest=parse_json(selected["original-archive/manifest.json"])
    original_members,original_tar,missing=failure_manifest(original_manifest,contract)
    expected_selected=select_payloads(original_members,contract)
    need(identity(selected["original-archive/manifest.json"])==plan["complete_original_manifest"]
         and original_tar==plan["complete_original_TAR"]
         and missing==plan["complete_original_reports_and_streams"]["original_missing_inputs"],
         "whole original manifest, TAR identity and actual missing selection census")
    expected_files={"original-files/"+name:role for name,role in expected_selected.items()}
    expected_files.update({"original-archive/"+name:"whole-original-ZIP-metadata-file"
                          for name in ("manifest.json","SHA256SUMS","native-member-readback.json")})
    need({row["path"]:row["role"] for row in bundle["files"]}==expected_files,
         "all actual diagnostics and sources are selected independently from every original manifest member")
    for name,fact in plan["complete_original_reports_and_streams"]["complete_selected_file_identities"].items():
        found=[row for row in bundle["files"] if row["path"]=="original-files/"+name]
        need(len(found)==1 and found[0]["identity"]==fact==member_identity(name,original_members),
             "every complete selected original file remains retained")
    need(set(plan["complete_original_reports_and_streams"]["complete_selected_file_identities"])
         ==set(expected_selected),"all and only full originally selected file identities")
    prepack=plan["complete_selection_before_packing"]
    need(prepack["complete_files"]==[{key:row[key] for key in ("path","role","identity")}
                                    for row in bundle["files"]]
         and prepack["total_files"]==len(bundle["files"])
         and prepack["total_bytes"]==len(raw) and prepack["fits_declared_payload_budget"] is True
         and prepack["maximum_payload_bytes"]==contract["maximum_payload_bytes"]
         and prepack["maximum_selected_files"]==contract["maximum_selected_files"]
         and prepack["fits_declared_file_population"] is True
         and prepack["packing_started"] is False and prepack["successful_preparation_claimed"] is False,
         "complete original prepack census equals every restored original full file")
    row=parts[args.index]
    selected_bundle=bundle["bundles"][row["bundle_index"]]
    part=raw[row["offset"]:row["offset"]+row["bytes"]]
    need(identity(part)==dict(bytes=row["bytes"],sha256=row["sha256"]),
         "the selected whole interval has exactly its reconstructed original bytes")
    member="payload-bytes.bin.part-"+str(args.index).zfill(3)
    (output/member).write_bytes(part)
    (output/"payload-plan.json").write_bytes(manifest_raw)
    source_bindings=source_recheck(retained,output)
    receipt=dict(schema="heptatorch.typed-main2877.complete-auxiliary-failure-part-readback.v1",
        status="PASS_COMPLETE_AUXILIARY_FAILURE_PREPARATION_AND_ORIGINAL_PAYLOAD_PART",
        official_preparation=metadata,whole_preparation_ZIP=zip_fact,
        complete_preparation_archive_readback=archive_proof,complete_manifest_identity=identity(manifest_raw),
        whole_payload=bundle["identity"],index=args.index,part=row,
        complete_bundles=[{key:value for key,value in item.items() if key!="parts"} for item in bundle["bundles"]],
        complete_receiver_sources=source_bindings,original_failure_unchanged=True,
        original_expected_late_invalid_status=7,archived_source_executed=False,
        native_or_Torch_executed=False,application_qualified=False,full_pytorch_rewrite_complete=False)
    save(output/"readback.json",receipt)
    need(source_recheck(retained,output)==source_bindings,"complete part source custody through EOF")
    for record in helper.binary_chunks(member,part,"complete-original-auxiliary-failure-diagnostic-or-source-byte-interval"):
        record.update(whole_payload_identity=bundle["identity"],manifest_identity=identity(manifest_raw),
            part_index=args.index,part_count=len(parts),part_offset=row["offset"],part_identity=identity(part),
            bundle_index=row["bundle_index"],bundle_count=len(bundle["bundles"]),
            bundle_member=selected_bundle["member"],bundle_identity=selected_bundle["identity"],
            bundle_part_index=row["bundle_part_index"],bundle_offset=row["bundle_offset"])
        print(json.dumps(record,sort_keys=True,separators=(",",":")),flush=True)
    print(json.dumps(dict(status=receipt["status"],index=args.index,part=row,
        whole_payload=bundle["identity"],manifest_identity=identity(manifest_raw),
        bundle_count=len(bundle["bundles"]),complete_files=len(bundle["files"]),
        original_failure_unchanged=True,native_or_Torch_executed=False),sort_keys=True),flush=True)

def prepared_archive(zip_path,contract):
    selected_names = {"payload-plan.json","readback.json","original-archive/manifest.json",
                      "original-archive/SHA256SUMS","original-archive/native-member-readback.json"} | set(contract["bundle_members"])
    selected,records,names = {},[],set()
    with zipfile.ZipFile(zip_path,"r") as source:
        infos = source.infolist()
        need(0 < len(infos) <= contract["prepared_max_members"], "bounded complete ZIP member census")
        need(sum(row.file_size for row in infos) <= contract["max_total_uncompressed_bytes"],
             "bounded complete uncompressed artifact extent")
        for info in infos:
            name = info.filename
            bare = name[:-1] if name.endswith("/") else name
            parsed = PurePosixPath(bare)
            need(info.filename == info.orig_filename and bare and not name.startswith("/")
                 and "\\" not in name and "\x00" not in name
                 and str(parsed) == bare and all(part not in ("",".","..") for part in parsed.parts)
                 and name not in names, "exact unique relative ZIP member path")
            names.add(name)
            need(not (info.flag_bits & 1) and info.compress_type in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED)
                 and 0 <= info.file_size <= contract["max_member_bytes"], "ordinary bounded complete ZIP data")
            mode = info.external_attr >> 16
            kind = stat.S_IFMT(mode)
            need(kind in ((0,stat.S_IFDIR) if info.is_dir() else (0,stat.S_IFREG)),
                 "only original ordinary files and directories; no source extraction")
            need(not info.is_dir() or info.file_size == 0, "empty ZIP directory payload")
            digest,count,chunks = hashlib.sha256(),0,[]
            with source.open(info,"r") as stream:
                while block := stream.read(1 << 20):
                    count += len(block)
                    need(count <= info.file_size, "no bytes beyond the complete member extent")
                    digest.update(block)
                    if name in selected_names:
                        chunks.append(block)
            need(count == info.file_size, "complete member through EOF and ZIP CRC")
            fact = dict(bytes=count,sha256=digest.hexdigest())
            records.append(dict(name=name,identity=fact,compressed_bytes=info.compress_size,
                CRC=info.CRC,flags=info.flag_bits,compression=info.compress_type,
                external_attr=info.external_attr,create_system=info.create_system,
                timestamp=list(info.date_time),header_offset=info.header_offset,
                extra=identity(info.extra),comment=identity(info.comment),directory=info.is_dir()))
            if name in selected_names:
                selected[name] = b"".join(chunks)
        need({"payload-plan.json","readback.json","original-archive/manifest.json",
              "original-archive/SHA256SUMS","original-archive/native-member-readback.json",
              contract["bundle_members"][0]}<=set(selected)
             and set(selected)<=selected_names,
             "both complete prepared metadata files and every present bounded payload bundle are retained exactly")
        comment = identity(source.comment)
    return selected,dict(members=records,member_count=len(records),comment=comment,
        complete_uncompressed_bytes=sum(row["identity"]["bytes"] for row in records),
        every_member_read_through_EOF_and_CRC=True,archived_source_executed=False)

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "literal Python -I -S -B with assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase",choices=("prepare","part"),required=True)
    parser.add_argument("--index",type=int)
    parser.add_argument("--prepared-artifact",type=int)
    parser.add_argument("--prepared-sha256")
    parser.add_argument("--manifest-sha256")
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--zip",type=Path,required=True)
    args = parser.parse_args()
    output,zip_path = args.output.absolute(),args.zip.absolute()
    need(not output.exists() and not zip_path.exists(), "fresh complete receiver outputs")
    output.mkdir(parents=True)
    zip_path.parent.mkdir(parents=True,exist_ok=True)
    try:
        contract,helper,retained = sources(output)
        if args.phase == "prepare":
            need(args.index is None and args.prepared_artifact is None
                 and args.prepared_sha256 is None and args.manifest_sha256 is None,
                 "complete preparation selects no partial payload")
            prepare_payloads(args,contract,helper,retained,output,zip_path)
        else:
            emit_payload_part(args,contract,helper,retained,output,zip_path)
        return 0
    except BaseException:
        save(output/"receiver-failure.json",dict(status="FAIL_COMPLETE_TYPED2877_ORIGINAL_AUXILIARY_FAILURE_PAYLOAD_READBACK",
            traceback=traceback.format_exc(),native_or_Torch_executed=False,
            original_failure_unchanged=True,application_qualified=False))
        raise

if __name__ == "__main__":
    raise SystemExit(main())
