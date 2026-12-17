#!/usr/bin/env python3
"""Authenticate every original typed2877 auxiliary failure byte and relay six independently bounded whole-file groups; no archived code or native program is executed."""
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
CONTRACT_ID = {"bytes":200945,"sha256":"523edc78803b0e1e205ae65183d18a74689f4bc4431c1d3c615d46f0fac5f432"}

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
    need(contract["schema"] == "heptatorch.typed-main2877.auxiliary-grouped-parts.v1"
         and contract["repository"] == os.environ["GITHUB_REPOSITORY"]
         and contract["part_bytes"] == 1048576, "fixed original failed auxiliary run diagnostic scope")
    raw,own_stat = read_source(Path(__file__))
    retained = {contract_path:(contract_raw,contract_stat),Path(__file__).resolve():(raw,own_stat)}
    for path in (HERE/"source-edits.json",HERE/"README.md",HERE/"controls.py",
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
    spec = importlib.util.spec_from_file_location("typed2877_auxiliary_grouped_fixed_original_archive_reader",helper_path)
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

def group_layout(files,contract):
    """Partition every complete file, including empty files, without a cross-group slice."""
    need(type(files) is list and 0<len(files)<=contract["maximum_selected_files"]+3,
         "the original selected-file ceiling and three complete ZIP metadata files")
    need([row["path"] for row in files]==sorted(row["path"] for row in files)
         and len({row["path"] for row in files})==len(files),
         "exact path order and unique whole original files")
    groups,placed=[],[]
    total=0
    for row in files:
        need(type(row) is dict and set(row)=={"path","role","identity"},
             "one exact original whole-file descriptor")
        name=str(helper_normalized(row["path"]))
        fact=row["identity"]
        need(type(row["role"]) is str and row["role"] and type(fact) is dict
             and set(fact)=={"bytes","sha256"} and type(fact["bytes"]) is int
             and 0<=fact["bytes"]<=contract["max_report_bytes"]
             and type(fact["sha256"]) is str and re.fullmatch(r"[0-9a-f]{64}",fact["sha256"]),
             "every whole file fits one unchanged64MiB group; no file may be truncated")
        if not groups or groups[-1]["bytes"]+fact["bytes"]>contract["max_report_bytes"]:
            groups.append(dict(index=len(groups),offset=total,bytes=0,
                               first_file_index=len(placed),file_count=0))
        group=groups[-1]
        placed.append(dict(path=name,role=row["role"],identity=fact,bundle_offset=total,
                           group_index=group["index"],group_offset=group["bytes"]))
        group["bytes"]+=fact["bytes"]
        group["file_count"]+=1
        total+=fact["bytes"]
    part_start=0
    summary=[]
    for group in groups:
        need(0<group["bytes"]<=contract["max_report_bytes"] and group["file_count"]>0,
             "every explicit group has a positive bounded complete byte extent")
        group["part_count"]=(group["bytes"]+contract["part_bytes"]-1)//contract["part_bytes"]
        group["first_part_index"]=part_start
        need(1<=group["part_count"]<=contract["maximum_parts_per_group"],
             "each independent matrix contains at most64 complete oneMiB parts")
        part_start+=group["part_count"]
        first=group["first_file_index"]
        summary.append(dict(index=group["index"],bytes=group["bytes"],files=group["file_count"],
            part_count=group["part_count"],first_file=placed[first]["path"],
            last_file=placed[first+group["file_count"]-1]["path"]))
    need(len(groups)==contract["group_count"]==6 and summary==contract["group_partition"]
         and dict(files=len(placed),bytes=total,part_jobs=part_start,group_count=len(groups))
             ==contract["exact_original_selection"]
         and part_start<=contract["maximum_part_jobs"],
         "the complete observed1078-file census yields exactly six declared whole-file groups")
    return dict(layout="ordered-whole-files-in-independent-bounded-groups.v1",
                files=placed,groups=groups,bytes=total,part_count=part_start,
                part_bytes=contract["part_bytes"])

def selection_census(output,requested,contract,helper):
    files=[]
    roles={}
    for name,role in sorted(requested.items()):
        raw,_=read_source(output/helper_normalized(name))
        files.append(dict(path=name,role=role,identity=identity(raw)))
        own=roles.setdefault(role,dict(files=0,bytes=0))
        own["files"]+=1
        own["bytes"]+=len(raw)
    total=sum(row["identity"]["bytes"] for row in files)
    pinned=contract["fixed_inputs"]["observed_census"]
    previous_raw,_=read_source(ROOT/helper_normalized(pinned["path"]),
                              dict(bytes=pinned["bytes"],sha256=pinned["sha256"]))
    previous=parse_json(previous_raw)
    need(previous["schema"]=="heptatorch.typed-main2877.auxiliary-failure.prepack-census.v1"
         and previous["packing_started"] is False
         and previous["successful_preparation_claimed"] is False
         and previous["native_or_Torch_executed"] is False
         and previous["original_failure_reclassified"] is False,
         "complete immutable previous receiving failure, never native qualification")
    result=dict(schema="heptatorch.typed-main2877.auxiliary-grouped.prepack-census.v1",
        complete_files=files,total_files=len(files),total_bytes=total,role_totals=roles,
        whole_prior_failed_census=identity(previous_raw),
        exact_prior_file_identities_equal=files==previous["complete_files"],
        exact_prior_total_equal=(total==previous["total_bytes"] and len(files)==previous["total_files"]),
        maximum_selected_files=contract["maximum_selected_files"],
        fits_declared_file_population=len(files)<=contract["maximum_selected_files"]+3,
        per_group_bytes=contract["max_report_bytes"],group_count=contract["group_count"],
        maximum_parts_per_group=contract["maximum_parts_per_group"],part_bytes=contract["part_bytes"],
        original_failure_reclassified=False,native_or_Torch_executed=False,
        packing_started=False,successful_preparation_claimed=False)
    save(output/"complete-selection-before-packing.json",result)
    raw=read_source(output/"complete-selection-before-packing.json")[0]
    for row in helper.binary_chunks("complete-selection-before-packing.json",raw,
                                   "complete-original-file-census-before-independent-group-packing"):
        print(json.dumps(row,sort_keys=True,separators=(",",":")),flush=True)
    need(result["exact_prior_file_identities_equal"] and result["exact_prior_total_equal"]
         and result["fits_declared_file_population"] and roles==previous["role_totals"],
         "every original file and total match the full actual failed census before grouping")
    group_layout(files,contract)
    return result

def copy_complete(path,raw,allow_identical_existing=False):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists() or path.is_symlink():
        need(allow_identical_existing,"fresh complete artifact member")
        current,_=read_source(path,identity(raw))
        need(current==raw,"a shared metadata member is the identical complete original file")
    else:
        with path.open("xb") as stream:
            stream.write(raw)
        current,_=read_source(path,identity(raw))
        need(current==raw,"complete artifact copy read back byte for byte")

def pack_payloads(output,requested,contract,groups_root):
    files=[]
    for name,role in sorted(requested.items()):
        raw,_=read_source(output/helper_normalized(name))
        files.append(dict(path=name,role=role,identity=identity(raw)))
    shape=group_layout(files,contract)
    digest=hashlib.sha256()
    actual_groups,parts=[],[]
    for group in shape["groups"]:
        directory=groups_root/("group-"+str(group["index"]).zfill(3))
        directory.mkdir()
        member=contract["group_bundle_member"]
        selected=shape["files"][group["first_file_index"]:group["first_file_index"]+group["file_count"]]
        local_digest=hashlib.sha256()
        local_bytes=0
        with (directory/member).open("xb") as stream:
            for row in selected:
                path=output/helper_normalized(row["path"])
                raw,before=read_source(path,row["identity"])
                need(row["group_offset"]==local_bytes and row["bundle_offset"]==group["offset"]+local_bytes,
                     "each whole original file begins at its exact local and global offset")
                stream.write(raw)
                local_digest.update(raw)
                digest.update(raw)
                copy_complete(directory/helper_normalized(row["path"]),raw)
                local_bytes+=len(raw)
                current,after=read_source(path,row["identity"])
                need(current==raw and after==before,"complete original file stable through whole-file grouping")
        expected=dict(bytes=local_bytes,sha256=local_digest.hexdigest())
        raw,_=read_source(directory/member,expected)
        need(local_bytes==group["bytes"] and 0<len(raw)<=contract["max_report_bytes"],
             "entire independently bounded group through exact EOF")
        local=[]
        for offset in range(0,len(raw),contract["part_bytes"]):
            item=dict(index=len(parts),offset=group["offset"]+offset,group_index=group["index"],
                      group_part_index=len(local),group_offset=offset,
                      **identity(raw[offset:offset+contract["part_bytes"]]))
            local.append(item)
            parts.append(item)
        need(len(local)==group["part_count"]<=contract["maximum_parts_per_group"]
             and sum(row["bytes"] for row in local)==len(raw),
             "every byte in this group belongs to one complete bounded part")
        for row in selected:
            start=row["group_offset"]
            need(identity(raw[start:start+row["identity"]["bytes"]])==row["identity"],
                 "each entire original file is independently rehashed inside its one group")
        actual_groups.append(dict(group,member=member,identity=expected,parts=local))
    need(len(parts)==shape["part_count"] and sum(row["bytes"] for row in parts)==shape["bytes"],
         "all six group EOFs jointly cover the complete original stream")
    return dict(layout=shape["layout"],identity=dict(bytes=shape["bytes"],sha256=digest.hexdigest()),
                files=shape["files"],groups=actual_groups,parts=parts,part_count=len(parts),
                part_bytes=contract["part_bytes"])

def artifact_inventory(output):
    result = {}
    for directory,dirs,names in os.walk(output,followlinks=False):
        for name in dirs:
            path=Path(directory)/name
            need(not path.is_symlink(), "only own ordinary artifact directories")
            helper_normalized(path.relative_to(output).as_posix())
            need(not (path.parent==output and name in ("payload-plan.json","readback.json")),
                 "root self-index paths must never alias a directory")
        for name in names:
            path = Path(directory)/name
            need(not (path.parent==output and path.name in ("payload-plan.json","readback.json")),
                 "complete artifact inventory precedes its two own index reports")
            raw,_ = read_source(path)
            relative=str(helper_normalized(path.relative_to(output).as_posix()))
            need(relative not in result,"unique canonical complete artifact file path")
            result[relative] = identity(raw)
    return result

def final_artifact_inventory(output):
    result = {}
    for directory,dirs,names in os.walk(output,followlinks=False):
        for name in dirs:
            path=Path(directory)/name
            need(not path.is_symlink(), "only own ordinary artifact directories")
            helper_normalized(path.relative_to(output).as_posix())
            need(not (path.parent==output and name in ("payload-plan.json","readback.json")),
                 "root self-index paths must never alias a directory")
        for name in names:
            path = Path(directory)/name
            if path.parent==output and path.name in ("payload-plan.json","readback.json"):
                need(path.parent==output,"the two index reports are admitted only at the artifact root")
            raw,_ = read_source(path)
            relative=str(helper_normalized(path.relative_to(output).as_posix()))
            need(relative not in result,"unique canonical complete artifact file path")
            result[relative] = identity(raw)
    return result

def inventory_gate(directory,base,plan_raw,readback_raw,contract,label):
    """Account every original and index byte before this one bounded artifact is uploaded."""
    actual=final_artifact_inventory(directory)
    expected=dict(base)
    need("payload-plan.json" not in expected and "readback.json" not in expected,
         "root self-index reports cannot overwrite an earlier whole artifact member")
    expected.update({"payload-plan.json":identity(plan_raw),"readback.json":identity(readback_raw)})
    total=sum(row["bytes"] for row in actual.values())
    checks=dict(exact_complete_files=actual==expected,
        exact_member_count=len(actual)==len(base)+2,
        complete_member_count_within_limit=len(actual)<=contract["prepared_max_members"],
        total_bytes_equal=total==sum(row["bytes"] for row in base.values())+len(plan_raw)+len(readback_raw),
        total_uncompressed_bytes_within_limit=total<=contract["max_total_uncompressed_bytes"],
        every_complete_member_within_limit=all(row["bytes"]<=contract["max_member_bytes"] for row in actual.values()))
    result=dict(schema="heptatorch.typed-main2877.independent-group-artifact-inventory.v1",
        artifact_label=label,complete_actual_inventory=actual,complete_expected_inventory=expected,
        actual_member_count=len(actual),actual_total_uncompressed_bytes=total,checks=checks,
        limits={key:contract[key] for key in ("prepared_max_members","max_member_bytes","max_total_uncompressed_bytes")},
        native_or_Torch_executed=False,original_failure_reclassified=False)
    if not all(checks.values()):
        save(directory/"complete-prepared-inventory-failure.json",result)
    need(all(checks.values()),"every complete master/group artifact separately retains the original512MiB/member limits")
    return result

def group_input_facts(group,payload,source_facts,metadata_facts,contract):
    """The exact local artifact inventory, not a global content projection."""
    result={}
    def add(name,fact):
        name=str(helper_normalized(name))
        need(type(fact) is dict and set(fact)=={"bytes","sha256"}
             and type(fact["bytes"]) is int and fact["bytes"]>=0
             and type(fact["sha256"]) is str and re.fullmatch(r"[0-9a-f]{64}",fact["sha256"]),
             "an exact complete physical member identity")
        if name in result:
            need(name in {"original-archive/manifest.json","original-archive/SHA256SUMS",
                          "original-archive/native-member-readback.json"} and result[name]==fact,
                 "only the three explicitly shared whole metadata files may coalesce once")
        else:
            result[name]=fact
    for name,fact in source_facts.items():
        add("sources/"+name,fact)
    need(set(metadata_facts)=={"manifest.json","SHA256SUMS","native-member-readback.json"},
         "all three original complete ZIP metadata identities")
    for name,fact in metadata_facts.items():
        add("original-archive/"+name,fact)
    start=group["first_file_index"]
    for row in payload["files"][start:start+group["file_count"]]:
        need(row["group_index"]==group["index"],"all local raw files belong to this one whole-file group")
        add(row["path"],row["identity"])
    add(contract["group_bundle_member"],group["identity"])
    return result

def validate_group_plan(plan,preparation,contract,retained,selected,manifest_raw):
    need(type(plan) is dict and set(plan)=={
        "schema","source_artifact","source_zip","source_run","source_job","source_head",
        "complete_original_TAR","complete_original_manifest","complete_original_reports_and_streams",
        "complete_payload","expected_complete_population","complete_selection_before_packing",
        "complete_master_artifact_payloads","complete_group_artifact_payloads",
        "complete_original_metadata","complete_receiver_source_identities","official_original_failed_run",
        "original_failure_unchanged","original_expected_late_invalid_status",
        "native_or_Torch_executed","application_qualified"},
        "complete exact global grouped manifest; no missing or extra fields")
    need(plan["schema"]=="heptatorch.typed-main2877.complete-auxiliary-grouped-manifest.v1"
         and plan["source_artifact"]==contract["artifact_id"] and plan["source_zip"]==contract["zip"]
         and plan["source_run"]==contract["source_run"] and plan["source_job"]==contract["source_job"]
         and plan["source_head"]==contract["source_head"],
         "the unchanged original failed native source and artifact")
    expected_receipt_keys={
        "schema","status","official_source","whole_original_ZIP","complete_original_archive",
        "whole_original_native_archive_receipt","complete_report_readback","complete_manifest",
        "complete_receiver_sources","complete_original_population","complete_groups",
        "complete_part_jobs","entire_global_payload","original_failure_unchanged",
        "original_expected_late_invalid_status","archived_source_executed","native_or_Torch_executed",
        "application_qualified","full_pytorch_rewrite_complete"}
    need(type(preparation) is dict and set(preparation)==expected_receipt_keys
         and preparation["schema"]=="heptatorch.typed-main2877.complete-auxiliary-grouped-preparation.v1"
         and preparation["status"]=="PASS_COMPLETE_ORIGINAL_AUXILIARY_ARCHIVE_AND_SIX_WHOLE_FILE_GROUPS"
         and preparation["complete_manifest"]==identity(manifest_raw)
         and preparation["official_source"]==plan["official_original_failed_run"]
         and preparation["whole_original_ZIP"]==contract["zip"]
         and preparation["complete_report_readback"]==plan["complete_original_reports_and_streams"]
         and preparation["complete_original_population"]==plan["expected_complete_population"],
         "the whole successful preparation and every original diagnostic observation remain bound")
    for value in (plan,preparation):
        need(value["original_failure_unchanged"] is True and value["original_expected_late_invalid_status"]==7
             and value["native_or_Torch_executed"] is False and value["application_qualified"] is False,
             "all original failures and the original status7 expectation are retained")
    need(preparation["archived_source_executed"] is False
         and preparation["full_pytorch_rewrite_complete"] is False,
         "pure report transport cannot confer a native or Torch qualification")
    payload=plan["complete_payload"]
    need(type(payload) is dict and set(payload)=={
        "layout","identity","files","groups","parts","part_count","part_bytes"},
        "exact global whole-file/group/part inventory")
    need(type(payload["files"]) is list and all(type(row) is dict and set(row)=={
        "path","role","identity","bundle_offset","group_index","group_offset"}
        and all(type(row[key]) is int and row[key]>=0 for key in
                ("bundle_offset","group_index","group_offset")) for row in payload["files"]),
        "each complete original file has one exact group and two exact offsets")
    raw_files=[{key:row[key] for key in ("path","role","identity")} for row in payload["files"]]
    shape=group_layout(raw_files,contract)
    fact=payload["identity"]
    need(type(fact) is dict and set(fact)=={"bytes","sha256"} and type(fact["bytes"]) is int
         and fact["bytes"]==shape["bytes"] and type(fact["sha256"]) is str
         and re.fullmatch(r"[0-9a-f]{64}",fact["sha256"])
         and payload["layout"]==shape["layout"] and payload["files"]==shape["files"]
         and type(payload["part_count"]) is int and type(payload["part_bytes"]) is int
         and payload["part_count"]==shape["part_count"] and payload["part_bytes"]==shape["part_bytes"]
         and preparation["entire_global_payload"]==fact
         and type(preparation["complete_groups"]) is int and type(preparation["complete_part_jobs"]) is int
         and preparation["complete_groups"]==contract["group_count"]
         and preparation["complete_part_jobs"]==shape["part_count"],
         "exact whole global stream extent and complete deterministic file grouping")
    pinned=contract["fixed_inputs"]["observed_census"]
    prior=parse_json(read_source(ROOT/helper_normalized(pinned["path"]),
                     dict(bytes=pinned["bytes"],sha256=pinned["sha256"]))[0])
    need(raw_files==prior["complete_files"] and shape["bytes"]==prior["total_bytes"],
         "every immutable observed original file remains complete and exactly selected")
    need(type(payload["groups"]) is list and len(payload["groups"])==len(shape["groups"]),
         "all six groups are present, ordered and unique")
    parts=[]
    for expected,group in zip(shape["groups"],payload["groups"]):
        need(type(group) is dict and set(group)==set(expected)|{"member","identity","parts"}
             and all(type(group[key]) is int for key in expected)
             and {key:group[key] for key in expected}==expected
             and group["member"]==contract["group_bundle_member"],
             "exact complete group metadata and global bounds")
        group_fact=group["identity"]
        need(type(group_fact) is dict and set(group_fact)=={"bytes","sha256"}
             and type(group_fact["bytes"]) is int and group_fact["bytes"]==expected["bytes"]
             and type(group_fact["sha256"]) is str and re.fullmatch(r"[0-9a-f]{64}",group_fact["sha256"])
             and type(group["parts"]) is list and len(group["parts"])==group["part_count"],
             "the complete declared group identity and every local part")
        for index,row in enumerate(group["parts"]):
            local=index*contract["part_bytes"]
            need(type(row) is dict and set(row)=={
                "index","offset","group_index","group_part_index","group_offset","bytes","sha256"}
                and all(type(row[key]) is int for key in
                        ("index","offset","group_index","group_part_index","group_offset","bytes"))
                and row["index"]==len(parts) and row["offset"]==group["offset"]+local
                and row["group_index"]==group["index"] and row["group_part_index"]==index
                and row["group_offset"]==local
                and row["bytes"]==min(contract["part_bytes"],group["bytes"]-local)
                and type(row["sha256"]) is str and re.fullmatch(r"[0-9a-f]{64}",row["sha256"]),
                "strict global/local part indices, exact EOF and no duplicate or omitted interval")
            parts.append(row)
    need(payload["parts"]==parts and len(parts)==shape["part_count"]
         and sum(row["bytes"] for row in parts)==shape["bytes"],
         "all independent matrices have one complete ordered global part census")
    source_facts={path.relative_to(ROOT).as_posix():identity(raw) for path,(raw,_) in retained.items()}
    need(plan["complete_receiver_source_identities"]==source_facts
         and set(preparation["complete_receiver_sources"])==set(source_facts)
         and all(type(preparation["complete_receiver_sources"][name]) is dict
                 and set(preparation["complete_receiver_sources"][name])=={"identity","physical"}
                 and preparation["complete_receiver_sources"][name]["identity"]==fact
                 and type(preparation["complete_receiver_sources"][name]["physical"]) is dict
                 and set(preparation["complete_receiver_sources"][name]["physical"])=={
                     "st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"}
                 and all(type(value) is int for value in
                         preparation["complete_receiver_sources"][name]["physical"].values())
                 and preparation["complete_receiver_sources"][name]["physical"]["st_size"]==fact["bytes"]
                 and stat.S_ISREG(preparation["complete_receiver_sources"][name]["physical"]["st_mode"])
                 for name,fact in source_facts.items()),
         "every complete preparing source body equals the fixed receiving source body")
    metadata_facts={name:identity(selected["original-archive/"+name])
                    for name in ("manifest.json","SHA256SUMS","native-member-readback.json")}
    need(plan["complete_original_metadata"]==metadata_facts
         and type(plan["complete_group_artifact_payloads"]) is list
         and len(plan["complete_group_artifact_payloads"])==contract["group_count"],
         "all whole original metadata and every independent artifact inventory")
    for group,inventory in zip(payload["groups"],plan["complete_group_artifact_payloads"]):
        need(inventory==group_input_facts(group,payload,source_facts,metadata_facts,contract),
             "no missing or extra physical member in any declared group artifact")
    original_manifest=parse_json(selected["original-archive/manifest.json"])
    original_members,original_tar,missing=failure_manifest(original_manifest,contract)
    expected_selected=select_payloads(original_members,contract)
    need(metadata_facts["manifest.json"]==plan["complete_original_manifest"]
         and original_tar==plan["complete_original_TAR"]
         and missing==plan["complete_original_reports_and_streams"]["original_missing_inputs"],
         "whole original manifest/TAR and every actual missing selection are unchanged")
    original_receipt=validate_native_archive(
        {name:selected["original-archive/"+name] for name in metadata_facts},
        original_manifest,original_members,contract)
    need(preparation["whole_original_native_archive_receipt"]==original_receipt,
         "all21 original archive receipt fields remain independently checked")
    expected_files={"original-files/"+name:role for name,role in expected_selected.items()}
    expected_files.update({"original-archive/"+name:"whole-original-ZIP-metadata-file" for name in metadata_facts})
    need({row["path"]:row["role"] for row in raw_files}==expected_files,
         "all original selected files re-derived from every actual original manifest member")
    known=plan["complete_original_reports_and_streams"]["complete_selected_file_identities"]
    need(set(known)==set(expected_selected)
         and all(known[name]==member_identity(name,original_members) for name in expected_selected),
         "all full originally selected identities, never a result-dependent subset")
    facts={row["path"]:row["identity"] for row in raw_files}
    need(all(facts["original-files/"+name]==expected for name,expected in known.items())
         and all(facts["original-archive/"+name]==expected for name,expected in metadata_facts.items()),
         "the full group stream retains every original report/source/stream byte identity")
    need(complete_payload_census(payload["files"],contract)==plan["expected_complete_population"],
         "original complete source/report/stream census is unchanged")
    prepack=plan["complete_selection_before_packing"]
    need(prepack["schema"]=="heptatorch.typed-main2877.auxiliary-grouped.prepack-census.v1"
         and prepack["complete_files"]==raw_files and prepack["total_files"]==len(raw_files)
         and prepack["total_bytes"]==shape["bytes"] and prepack["role_totals"]==prior["role_totals"]
         and prepack["whole_prior_failed_census"]==dict(bytes=pinned["bytes"],sha256=pinned["sha256"])
         and prepack["exact_prior_file_identities_equal"] is True and prepack["exact_prior_total_equal"] is True
         and prepack["maximum_selected_files"]==contract["maximum_selected_files"]
         and prepack["fits_declared_file_population"] is True
         and prepack["packing_started"] is False and prepack["successful_preparation_claimed"] is False
         and prepack["native_or_Torch_executed"] is False and prepack["original_failure_reclassified"] is False,
         "the whole prepack census was retained before every group and never promoted to native success")
    master=plan["complete_master_artifact_payloads"]
    need(type(master) is dict and "payload-plan.json" not in master and "readback.json" not in master,
         "the master artifact indexes are outside their own complete input inventory")
    for name,expected in master.items():
        helper_normalized(name)
        need(type(expected) is dict and set(expected)=={"bytes","sha256"}
             and type(expected["bytes"]) is int and 0<=expected["bytes"]<=contract["max_member_bytes"]
             and type(expected["sha256"]) is str and re.fullmatch(r"[0-9a-f]{64}",expected["sha256"]),
             "every complete master-artifact physical file identity")
    need(all(master.get(name)==expected for name,expected in facts.items())
         and all(master.get("sources/"+name)==expected for name,expected in source_facts.items()),
         "all original full files and all whole receiver sources remain in the separate master artifact")
    return payload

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
    packed=pack_payloads(output,payloads,contract,args.group_root)
    need(sorted(path.name for path in args.group_root.iterdir())==
             ["group-"+str(index).zfill(3) for index in range(contract["group_count"])]
         and all(path.is_dir() and not path.is_symlink() for path in args.group_root.iterdir()),
         "all and only six ordinary independent preparation group directories")
    census=complete_payload_census(packed["files"],contract)
    for name,expected in actual["complete_selected_file_identities"].items():
        found=[row for row in packed["files"] if row["path"]=="original-files/"+name]
        need(len(found)==1 and found[0]["identity"]==expected,
             "all selected original bytes exported without truncation or omitted files")
    bindings=source_recheck(retained,output)
    source_facts={name:row["identity"] for name,row in bindings.items()}
    metadata_facts={name:identity(raw) for name,raw in selected.items()}
    save(output/"complete-original-archive-readback.json",dict(
        original_ZIP=zip_fact,complete_ZIP_readback=zip_proof,complete_TAR=whole,
        original_manifest=identity(selected["manifest.json"]),complete_members=len(members),
        every_complete_member_payload_and_mode_read=True,
        complete_original_native_receipt=original_receipt,
        archived_source_executed=False,native_or_Torch_executed=False,
        original_failure_reclassified=False))
    save(output/"complete-original-auxiliary-diagnostics.json",actual)
    group_inventories=[]
    for group in packed["groups"]:
        directory=args.group_root/("group-"+str(group["index"]).zfill(3))
        for path,(raw,_) in retained.items():
            copy_complete(directory/"sources"/path.relative_to(ROOT),raw)
        for name,raw in selected.items():
            copy_complete(directory/"original-archive"/name,raw,allow_identical_existing=True)
        inventory=artifact_inventory(directory)
        need(inventory==group_input_facts(group,packed,source_facts,metadata_facts,contract),
             "each independent group contains exactly its full files, whole bundle, metadata and source copies")
        group_inventories.append(inventory)
    complete_inputs=artifact_inventory(output)
    plan=dict(schema="heptatorch.typed-main2877.complete-auxiliary-grouped-manifest.v1",
        source_artifact=contract["artifact_id"],source_zip=contract["zip"],
        source_run=contract["source_run"],source_job=contract["source_job"],source_head=contract["source_head"],
        complete_original_TAR=whole,complete_original_manifest=identity(selected["manifest.json"]),
        complete_original_reports_and_streams=actual,complete_payload=packed,
        expected_complete_population=census,complete_selection_before_packing=census_before_packing,
        complete_master_artifact_payloads=complete_inputs,
        complete_group_artifact_payloads=group_inventories,
        complete_original_metadata=metadata_facts,complete_receiver_source_identities=source_facts,
        official_original_failed_run=official_metadata,
        original_failure_unchanged=True,original_expected_late_invalid_status=7,
        native_or_Torch_executed=False,application_qualified=False)
    save(output/"payload-plan.json",plan)
    plan_raw=read_source(output/"payload-plan.json")[0]
    receipt=dict(schema="heptatorch.typed-main2877.complete-auxiliary-grouped-preparation.v1",
        status="PASS_COMPLETE_ORIGINAL_AUXILIARY_ARCHIVE_AND_SIX_WHOLE_FILE_GROUPS",
        official_source=official_metadata,whole_original_ZIP=zip_fact,
        complete_original_archive=zip_proof,whole_original_native_archive_receipt=original_receipt,
        complete_report_readback=actual,complete_manifest=identity(plan_raw),
        complete_receiver_sources=bindings,complete_original_population=census,
        complete_groups=len(packed["groups"]),complete_part_jobs=packed["part_count"],
        entire_global_payload=packed["identity"],
        original_failure_unchanged=True,original_expected_late_invalid_status=7,
        archived_source_executed=False,native_or_Torch_executed=False,
        application_qualified=False,full_pytorch_rewrite_complete=False)
    save(output/"readback.json",receipt)
    readback_raw=read_source(output/"readback.json")[0]
    need(source_recheck(retained,output)==bindings,"complete source custody through all group preparation EOFs")
    inventories=[inventory_gate(output,complete_inputs,plan_raw,readback_raw,contract,"master")]
    for group,base in zip(packed["groups"],group_inventories):
        directory=args.group_root/("group-"+str(group["index"]).zfill(3))
        copy_complete(directory/"payload-plan.json",plan_raw)
        copy_complete(directory/"readback.json",readback_raw)
        inventories.append(inventory_gate(directory,base,plan_raw,readback_raw,contract,
                                          "group-"+str(group["index"])))
    diagnostic_raw=(json.dumps(dict(schema="heptatorch.typed-main2877.complete-independent-artifact-inventories.v1",
        complete_artifacts=inventories,all_groups=len(packed["groups"]),
        all_original_file_bytes=packed["identity"],part_matrices_emitted=False,
        original_failure_reclassified=False,native_or_Torch_executed=False),
        sort_keys=True,indent=2,allow_nan=False)+"\n").encode("utf-8")
    for record in helper.binary_chunks("complete-independent-artifact-inventories.json",diagnostic_raw,
                                      "every-whole-master-and-group-artifact-before-any-part-matrix"):
        print(json.dumps(record,sort_keys=True,separators=(",",":")),flush=True)
    with open(os.environ["GITHUB_OUTPUT"],"a",encoding="utf-8") as stream:
        for group in packed["groups"]:
            stream.write("group_"+str(group["index"])+"_matrix="+json.dumps(
                {"part":list(range(group["part_count"]))},separators=(",",":"))+"\n")
        stream.write("manifest_sha256="+identity(plan_raw)["sha256"]+"\n")
    for row in helper.binary_chunks("payload-plan.json",plan_raw,"complete-original-auxiliary-grouped-payload-manifest"):
        print(json.dumps(row,sort_keys=True,separators=(",",":")),flush=True)
    print(json.dumps(dict(status=receipt["status"],complete_manifest=identity(plan_raw),
        group_count=len(packed["groups"]),part_count=packed["part_count"],whole_payload=packed["identity"],
        all_original_files=len(packed["files"]),original_failure_unchanged=True,
        native_or_Torch_executed=False,application_qualified=False),sort_keys=True),flush=True)

def prepared_official(args,contract,helper,token,output):
    run_id=int(os.environ["GITHUB_RUN_ID"])
    attempt=int(os.environ["GITHUB_RUN_ATTEMPT"])
    run=helper.api_json(contract,"/actions/runs/"+str(run_id),token,output/"prepared-run.json")
    first=helper.api_json(contract,"/actions/runs/"+str(run_id)+"/jobs?per_page=100&page=1",
                          token,output/"prepared-jobs-1.json")
    allowed={contract["prepared_job"]}
    for group in contract["group_partition"]:
        for index in range(group["part_count"]):
            allowed.add("complete-auxiliary-group-"+str(group["index"])+"-part-"+str(index))
    need(type(first["total_count"]) is int and 2<=first["total_count"]<=len(allowed)
         and len(allowed)==1+contract["exact_original_selection"]["part_jobs"]
         and len(allowed)<=1+contract["maximum_part_jobs"],
         "complete bounded official job census across six independent part matrices")
    pages=[first]
    for page in range(2,(first["total_count"]+99)//100+1):
        pages.append(helper.api_json(contract,"/actions/runs/"+str(run_id)+"/jobs?per_page=100&page="+str(page),
                                     token,output/("prepared-jobs-"+str(page)+".json")))
    rows=[row for page in pages for row in page["jobs"]]
    need(all(page["total_count"]==first["total_count"] for page in pages)
         and len(rows)==len({row["id"] for row in rows})==len({row["name"] for row in rows})==first["total_count"]
         and all(type(row["id"]) is int and row["id"]>0 and row["name"] in allowed
                 and row["run_id"]==run_id and row["head_sha"]==os.environ["GITHUB_SHA"] for row in rows),
         "all official pages, exact distinct job identities and only the declared group matrices")
    need(run["id"]==run_id and run["run_attempt"]==attempt
         and run["head_sha"]==os.environ["GITHUB_SHA"] and run["path"]==contract["prepared_workflow"]
         and run["status"] in ("queued","in_progress"),
         "immutable current receiver run, retaining observed queued aggregate compatibility")
    prepared=[row for row in rows if row["name"]==contract["prepared_job"]]
    own=[row for row in rows
         if row["name"]=="complete-auxiliary-group-"+str(args.group)+"-part-"+str(args.index)]
    need(len(prepared)==1 and prepared[0]["status"]=="completed" and prepared[0]["conclusion"]=="success"
         and len(own)==1,
         "one actually successful whole preparation and this exact current local part job")
    artifact=helper.api_json(contract,"/actions/artifacts/"+str(args.prepared_artifact),token,
                             output/"prepared-artifact.json")
    master=helper.api_json(contract,"/actions/artifacts/"+str(args.master_artifact),token,
                           output/"prepared-master-artifact.json")
    prefix=contract["prepared_artifact_prefix"]+"-"+str(args.group)+"-"+str(run_id)+"-"+str(attempt)
    master_prefix=contract["prepared_master_artifact_prefix"]+"-"+str(run_id)+"-"+str(attempt)
    for value,expected_id,digest,name in (
            (artifact,args.prepared_artifact,args.prepared_sha256,prefix),
            (master,args.master_artifact,args.master_sha256,master_prefix)):
        need(type(value["id"]) is int and value["id"]==expected_id and value["expired"] is False
             and value["name"] in (name,name+"-retry") and value["digest"]=="sha256:"+digest
             and type(value["size_in_bytes"]) is int
             and 0<value["size_in_bytes"]<=contract["max_total_uncompressed_bytes"]
             and value["workflow_run"]["id"]==run_id
             and value["workflow_run"]["head_sha"]==os.environ["GITHUB_SHA"],
             "exact finalized bounded master/group artifact in the same run, attempt and source")
    need(master["id"]!=artifact["id"],"the full retained master and this group are distinct bounded artifacts")
    return dict(run=run,job_pages=pages,prepared_job=prepared[0],part_job=own[0],
                artifact=artifact,master_artifact=master,master_artifact_bytes_read_in_this_part=False),dict(
        bytes=artifact["size_in_bytes"],sha256=args.prepared_sha256)

def emit_payload_part(args,contract,helper,retained,output,zip_path):
    need(type(args.group) is int and 0<=args.group<contract["group_count"]
         and type(args.index) is int and 0<=args.index<contract["group_partition"][args.group]["part_count"]
         and type(args.prepared_artifact) is int and args.prepared_artifact>0
         and type(args.master_artifact) is int and args.master_artifact>0
         and all(type(value) is str and re.fullmatch(r"[0-9a-f]{64}",value)
                 for value in (args.prepared_sha256,args.master_sha256,args.manifest_sha256)),
         "one exact declared group/local part and complete successful preparation identities")
    token=os.environ.pop("GITHUB_TOKEN")
    metadata,expected_zip=prepared_official(args,contract,helper,token,output)
    zip_fact=helper.download(dict(contract,artifact_id=args.prepared_artifact,zip=expected_zip),token,zip_path)
    del token
    selected,archive_proof=prepared_archive(zip_path,contract)
    manifest_raw=selected["payload-plan.json"]
    need(identity(manifest_raw)["sha256"]==args.manifest_sha256,"whole global preparation manifest identity")
    plan=parse_json(manifest_raw)
    preparation=parse_json(selected["readback.json"])
    payload=validate_group_plan(plan,preparation,contract,retained,selected,manifest_raw)
    group=payload["groups"][args.group]
    rows={row["name"]:row for row in archive_proof["members"] if not row["directory"]}
    expected=dict(plan["complete_group_artifact_payloads"][args.group])
    expected.update({"payload-plan.json":identity(manifest_raw),"readback.json":identity(selected["readback.json"])})
    need(set(rows)==set(expected)
         and all(rows[name]["identity"]==fact for name,fact in expected.items()),
         "every actual local group artifact file is present exactly once and read through CRC/EOF")
    raw=selected[contract["group_bundle_member"]]
    need(identity(raw)==group["identity"] and len(raw)==group["bytes"]
         and 0<len(raw)<=contract["max_report_bytes"],
         "this entire group retains its complete unchanged64MiB bound and whole SHA256")
    local=[]
    for offset in range(0,len(raw),contract["part_bytes"]):
        local.append(dict(index=group["first_part_index"]+len(local),offset=group["offset"]+offset,
            group_index=args.group,group_part_index=len(local),group_offset=offset,
            **identity(raw[offset:offset+contract["part_bytes"]])))
    need(local==group["parts"] and len(local)==group["part_count"]
         and sum(row["bytes"] for row in local)==len(raw),
         "all actual local group intervals independently reconstructed through complete EOF")
    cursor=0
    own_files=payload["files"][group["first_file_index"]:group["first_file_index"]+group["file_count"]]
    for row in own_files:
        name=row["path"]
        size=row["identity"]["bytes"]
        need(row["group_index"]==args.group and row["group_offset"]==cursor
             and row["bundle_offset"]==group["offset"]+cursor
             and rows[name]["identity"]==row["identity"]
             and identity(raw[cursor:cursor+size])==row["identity"],
             "every complete assigned original file, including empty files, matches its full raw member and whole group")
        cursor+=size
    need(cursor==len(raw),"no omitted, duplicate, trailing or cross-group file bytes")
    row=local[args.index]
    part=raw[row["group_offset"]:row["group_offset"]+row["bytes"]]
    need(identity(part)==dict(bytes=row["bytes"],sha256=row["sha256"]),
         "one full bounded original byte interval is independently authenticated")
    member="payload-bytes.bin.part-"+str(row["index"]).zfill(3)
    copy_complete(output/member,part)
    part_inputs=artifact_inventory(output)
    copy_complete(output/"payload-plan.json",manifest_raw)
    source_bindings=source_recheck(retained,output)
    receipt=dict(schema="heptatorch.typed-main2877.complete-auxiliary-group-part-readback.v1",
        status="PASS_COMPLETE_LOCAL_AUXILIARY_GROUP_AND_ORIGINAL_PAYLOAD_PART",
        official_preparation=metadata,whole_group_preparation_ZIP=zip_fact,
        complete_group_archive_readback=archive_proof,complete_manifest_identity=identity(manifest_raw),
        entire_global_payload=payload["identity"],global_part_index=row["index"],
        group_index=args.group,group_local_part_index=args.index,part=row,
        complete_group=group,complete_group_files=own_files,
        complete_global_group_metadata=payload["groups"],
        complete_receiver_sources=source_bindings,
        this_entire_group_bytes_verified=True,other_group_bytes_read_in_this_part=False,
        all_groups_received_in_this_part=False,
        original_failure_unchanged=True,original_expected_late_invalid_status=7,
        archived_source_executed=False,native_or_Torch_executed=False,
        application_qualified=False,full_pytorch_rewrite_complete=False)
    save(output/"readback.json",receipt)
    inventory_gate(output,part_inputs,manifest_raw,read_source(output/"readback.json")[0],contract,
                   "received-group-"+str(args.group)+"-part-"+str(args.index))
    need(source_recheck(retained,output)==source_bindings,"complete part source custody through EOF")
    for record in helper.binary_chunks(member,part,
                                      "complete-original-auxiliary-failure-byte-interval-in-one-whole-file-group"):
        record.update(whole_payload_identity=payload["identity"],manifest_identity=identity(manifest_raw),
            part_index=row["index"],part_count=payload["part_count"],part_offset=row["offset"],
            part_identity=identity(part),group_index=args.group,group_count=len(payload["groups"]),
            group_member=group["member"],group_identity=group["identity"],group_offset=group["offset"],
            group_part_index=args.index,group_part_count=group["part_count"],
            part_group_offset=row["group_offset"])
        print(json.dumps(record,sort_keys=True,separators=(",",":")),flush=True)
    print(json.dumps(dict(status=receipt["status"],global_part_index=row["index"],group_index=args.group,
        local_part_index=args.index,part=row,complete_local_group=group["identity"],
        declared_global_payload=payload["identity"],manifest_identity=identity(manifest_raw),
        complete_local_files=len(own_files),all_global_files=len(payload["files"]),
        all_groups_received_in_this_part=False,original_failure_unchanged=True,
        native_or_Torch_executed=False,application_qualified=False),sort_keys=True),flush=True)

def prepared_archive(zip_path,contract):
    selected_names={"payload-plan.json","readback.json","original-archive/manifest.json",
                    "original-archive/SHA256SUMS","original-archive/native-member-readback.json",
                    contract["group_bundle_member"]}
    selected,records,names,canonical={ },[],set(),set()
    with zipfile.ZipFile(zip_path,"r") as source:
        infos=source.infolist()
        need(0<len(infos)<=contract["prepared_max_members"],"bounded complete independent group ZIP member census")
        need(sum(row.file_size for row in infos)<=contract["max_total_uncompressed_bytes"],
             "the original512MiB complete uncompressed limit applies to this entire group artifact")
        for info in infos:
            name=info.filename
            bare=name[:-1] if name.endswith("/") else name
            parsed=helper_normalized(bare)
            need(info.filename==info.orig_filename and str(parsed)==bare
                 and name not in names and bare not in canonical,
                 "exact unique canonical ZIP member paths; no file/directory alias")
            names.add(name)
            canonical.add(bare)
            need(not (info.flag_bits&1)
                 and info.compress_type in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED)
                 and 0<=info.file_size<=contract["max_member_bytes"],
                 "ordinary bounded complete unencrypted ZIP member")
            mode=info.external_attr>>16
            kind=stat.S_IFMT(mode)
            need(kind in ((0,stat.S_IFDIR) if info.is_dir() else (0,stat.S_IFREG))
                 and (not info.is_dir() or info.file_size==0),
                 "only ordinary files and empty directories, with no symbolic or special members")
            digest,count,chunks=hashlib.sha256(),0,[]
            with source.open(info,"r") as stream:
                while block:=stream.read(1<<20):
                    count+=len(block)
                    need(count<=info.file_size,"no bytes beyond the complete declared group member")
                    digest.update(block)
                    if name in selected_names:
                        chunks.append(block)
            need(count==info.file_size,"every entire group ZIP member through CRC and EOF")
            fact=dict(bytes=count,sha256=digest.hexdigest())
            records.append(dict(name=name,identity=fact,compressed_bytes=info.compress_size,
                CRC=info.CRC,flags=info.flag_bits,compression=info.compress_type,
                external_attr=info.external_attr,create_system=info.create_system,
                timestamp=list(info.date_time),header_offset=info.header_offset,
                extra=identity(info.extra),comment=identity(info.comment),directory=info.is_dir()))
            if name in selected_names:
                need(not info.is_dir(),"each exact selected group report/bundle is a whole ordinary file")
                selected[name]=b"".join(chunks)
        need(set(selected)==selected_names,"all and only complete required group metadata and its one whole bundle")
        files={row["name"] for row in records if not row["directory"]}
        need(all(any(name.startswith(row["name"]) for name in files)
                 for row in records if row["directory"]),
             "no undeclared empty directory tree or directory alias in a prepared artifact")
        comment=identity(source.comment)
    return selected,dict(members=records,member_count=len(records),comment=comment,
        complete_uncompressed_bytes=sum(row["identity"]["bytes"] for row in records),
        every_member_read_through_EOF_and_CRC=True,archived_source_executed=False)

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "literal Python -I -S -B with assertions")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase",choices=("prepare","part"),required=True)
    parser.add_argument("--group-root",type=Path)
    parser.add_argument("--group",type=int)
    parser.add_argument("--index",type=int)
    parser.add_argument("--prepared-artifact",type=int)
    parser.add_argument("--prepared-sha256")
    parser.add_argument("--master-artifact",type=int)
    parser.add_argument("--master-sha256")
    parser.add_argument("--manifest-sha256")
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--zip",type=Path,required=True)
    args=parser.parse_args()
    output,zip_path=args.output.absolute(),args.zip.absolute()
    need(not output.exists() and not output.is_symlink()
         and not zip_path.exists() and not zip_path.is_symlink(),
         "fresh complete receiver outputs")
    need(zip_path.parent==output.parent and zip_path.name=="download.zip",
         "the complete input ZIP is outside each separately bounded retained evidence directory")
    output.mkdir(parents=True)
    zip_path.parent.mkdir(parents=True,exist_ok=True)
    try:
        contract,helper,retained=sources(output)
        if args.phase=="prepare":
            need(args.group is None and args.index is None and args.prepared_artifact is None
                 and args.prepared_sha256 is None and args.master_artifact is None
                 and args.master_sha256 is None and args.manifest_sha256 is None
                 and args.group_root is not None,
                 "complete preparation selects every original file before all six independent groups")
            args.group_root=args.group_root.absolute()
            need(args.group_root==output.parent/"groups" and args.group_root!=output
                 and not args.group_root.exists() and not args.group_root.is_symlink(),
                 "six fresh sibling group directories, never nested in the full master artifact")
            args.group_root.mkdir()
            prepare_payloads(args,contract,helper,retained,output,zip_path)
        else:
            need(args.group_root is None,"a part job never creates or substitutes preparation groups")
            emit_payload_part(args,contract,helper,retained,output,zip_path)
        return 0
    except BaseException:
        save(output/"receiver-failure.json",dict(
            status="FAIL_COMPLETE_TYPED2877_ORIGINAL_AUXILIARY_GROUPED_PAYLOAD_READBACK",
            traceback=traceback.format_exc(),native_or_Torch_executed=False,
            original_failure_unchanged=True,application_qualified=False))
        raise

if __name__ == "__main__":
    raise SystemExit(main())
