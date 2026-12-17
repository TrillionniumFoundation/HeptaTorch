#!/usr/bin/env python3
"""Authenticate the complete actual guarded2487 binary join failure archive and export whole original diagnostic JSON/source bytes without numerical or archived-code execution."""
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
CONTRACT_ID = {"bytes":48227,"sha256":"941cc23db667582f7c56711a97876fa9d46284c8340b9b19cb2bfeb97e06ca6d"}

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
    need(contract["schema"] == "heptatorch.guarded2487.binary-join-failure-parts.v1"
         and contract["repository"] == os.environ["GITHUB_REPOSITORY"]
         and contract["part_bytes"] == 1048576, "fixed original failed guarded binary join diagnostic scope")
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
    spec = importlib.util.spec_from_file_location("guarded2487_binary_join_fixed_original_archive_reader",helper_path)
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
         "the exact original failed guarded binary join run")
    expected = contract["expected_source_jobs"]
    need(type(jobs["total_count"]) is int and jobs["total_count"] == len(jobs["jobs"]) == len(expected) == 6
         and len({row["id"] for row in jobs["jobs"]}) == 6,
         "all six original cold, producer, reader and failed join jobs")
    observed = []
    for job in jobs["jobs"]:
        need(job["run_id"] == contract["source_run"] and job["head_sha"] == contract["source_head"],
             "every original job belongs to the exact fixed run and source commit")
        observed.append(dict(id=job["id"],name=job["name"],status=job["status"],
            conclusion=job["conclusion"],steps=[
                {key:row[key] for key in ("number","name","status","conclusion")} for row in job["steps"]]))
    need(sorted(observed,key=lambda row:row["id"]) == sorted(expected,key=lambda row:row["id"]),
         "all complete original job identities and every actual step outcome")
    failed = [row for row in observed if row["id"] == contract["source_job"]]
    need(len(failed) == 1 and failed[0]["name"] == contract["expected_source_job_name"]
         and failed[0]["status"] == "completed" and failed[0]["conclusion"] == "failure",
         "the original join failure is retained without reclassification")
    need(artifact["id"] == contract["artifact_id"] and artifact["name"] == contract["artifact_name"]
         and artifact["size_in_bytes"] == contract["zip"]["bytes"]
         and artifact["digest"] == "sha256:"+contract["zip"]["sha256"]
         and artifact["expired"] is False
         and artifact["workflow_run"]["id"] == contract["source_run"]
         and artifact["workflow_run"]["head_sha"] == contract["source_head"],
         "whole fixed original join artifact identity and provenance")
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
         and 0 < manifest["archive"]["size"] <= contract["max_tar_bytes"]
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
         and manifest.get("schema") == "heptatorch-evidence-archive-v1"
         and manifest.get("qualification") == "transport-only" and manifest.get("missing_inputs") == [],
         "complete original join manifest with the actual empty missing-input population")
    roots=manifest["source_roots"]
    need(type(roots) is dict and set(roots)==set(contract["source_roots"]),
         "both original workspace and runner-temp archive roots")
    paths={}
    for label,value in roots.items():
        need(type(value) is str and "\x00" not in value and "\\" not in value,
             "complete ordinary original root text")
        path=PurePosixPath(value)
        need(path.is_absolute() and str(path)==value and ".." not in path.parts
             and path.name==contract["source_root_basenames"][label],
             "canonical exact original absolute root and workflow basename")
        paths[label]=path
    need(len(set(paths.values()))==len(paths)
         and all(first not in second.parents for first in paths.values()
                 for second in paths.values() if first!=second),
         "distinct nonoverlapping original roots without rebasing")
    requested=manifest["requested_inputs"]
    optional=contract["optional_requested_inputs"]
    need(type(requested) is list and len(requested)==len(set(requested))
         and all(str(helper_normalized(name))==name for name in requested),
         "complete normalized original archive selections")
    present_optional=[name for name in optional if name in requested]
    expected=contract["requested_inputs"][:1]+present_optional+contract["requested_inputs"][1:]
    need(requested==expected,"entire original archive command order including only its four conditional toolchain roots")
    for index,name in enumerate(requested):
        path=helper_normalized(name)
        need(path.parts[0] in roots and len(path.parts)>=2
             and all(not path.is_relative_to(helper_normalized(other))
                     and not helper_normalized(other).is_relative_to(path) for other in requested[:index]),
             "every original selection is contained and independent")
    names={str(helper_normalized(row["path"])) for row in manifest["members"]}
    need(all(name in names or any(value.startswith(name+"/") for value in names) for name in requested),
         "all actual requested selections exist in the complete original member population")
    tar_fact=dict(bytes=manifest["archive"]["size"],sha256=manifest["archive"]["sha256"])
    need(type(tar_fact["bytes"]) is int and 0<tar_fact["bytes"]<=contract["max_tar_bytes"]
         and tar_fact==contract["original_tar"]
         and len(manifest["members"])==contract["original_member_count"],
         "the complete actual9,157,478,400-byte TAR and all44,917 members from the original log")
    member_contract=dict(source_roots=contract["source_roots"],tar_sha256=tar_fact["sha256"],
        members=contract["original_member_count"],missing_inputs=[],max_tar_bytes=contract["max_tar_bytes"],
        source_pins={"workspace/"+path:fact for path,fact in contract["archived_source_pins"].items()},
        required_suffixes=[])
    members=failure_member_table(manifest,member_contract)
    for name,row in members.items():
        path=helper_normalized(name)
        need(any(path==helper_normalized(parent) or path.is_relative_to(helper_normalized(parent))
                 for parent in requested),"every original member belongs to one actual requested subtree")
        for parent in path.parents:
            if str(parent) in members:
                need(members[str(parent)]["kind"]=="directory","no member traverses an archive link or file")
    need(len(contract["archived_source_pins"])==len(contract["whole_source_paths"])==21,
         "all21 complete actual join/producer/archive source files are fixed")
    return members,tar_fact,[]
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
        original_requested_inputs=manifest["requested_inputs"],original_missing_inputs=missing,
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
        need(members[name]["kind"]=="file" and "hardlink_to" not in members[name],
             "each selected complete original diagnostic/source is an ordinary independent member")
        need(name not in requested,"one exact original selected file appears once")
        requested[name]=role
    for path in contract["whole_source_paths"]:
        add("workspace/"+path,"whole-original-related-source")
    for name in contract["report_paths"]:
        add(name,"whole-original-join-diagnostic-report")
    need(len(contract["report_paths"])==8 and len(requested)==29,
         "two complete final reports, four complete candidate receipts, two complete inspections and21 complete sources")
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
    projection=contract["original_native_stdout_projection"]
    need(set(projection)=={"status","archive","complete_members","selected_native_binaries","missing_selected_native_paths"}
         and {key:actual[key] for key in projection}==projection,
         "complete actual original five-field stdout receipt equals its21-field archive receipt projection")
    return dict(whole_original_receipt=identity(raw),complete_fields=len(actual),
        original_physical_checks_retained_without_recreating_original_files=True,
        original_stdout_projection_independently_observed=False,
        complete_original_receipt=actual)

def diagnostics(output,manifest,members,requested,contract):
    """Bind full original JSON files and report observations without evaluating or changing their verdicts."""
    documents={}
    observations={}
    for name in contract["report_paths"]:
        fact=member_identity(name,members)
        raw=read_source(output/"original-files"/helper_normalized(name),fact)[0]
        value=parse_json(raw)
        need(type(value) is dict,"each complete actual original join diagnostic is one JSON object")
        documents[name]=value
        observations[name]=dict(identity=fact,top_level_fields=sorted(value),
            original_schema=value.get("schema"),original_status=value.get("status"))
    families={}
    for dtype,paths in contract["families"].items():
        inspection=documents[paths["inspection"]]
        final=documents[paths["selected"]["final"]]
        candidate=documents[paths["selected"]["candidate"]]
        parent=documents[paths["selected"]["original_candidate"]]
        projection=paths["complete_original_inspection_stdout"]
        need({key:inspection[key] for key in projection}==projection
             and inspection["schema"]=="heptatorch.scoped-complete2487.binary-family-archive-inspection.v1"
             and inspection["purpose"]=="join-pure-readback"
             and inspection["status"]=="PASS_COMPLETE_BINARY_FAMILY_ARCHIVE_PURE_INSPECTION"
             and inspection["producer"]["run_id"]==contract["source_run"]
             and inspection["producer"]["head_sha"]==contract["source_head"]
             and inspection["current_restored_files"]=={}
             and inspection["every_archive_member_verified"] is True
             and inspection["whole_zip_and_tar_identity_verified"] is True
             and inspection["native_executed"] is False and inspection["actual_Torch_executed"] is False,
             "complete original inspection equals every field of its actual original stdout receipt")
        inner=paths["original_members"]
        need(set(inspection["complete_selected_pure_payloads"])==set(inner.values()),
             "the original inspection selected the exact13 original paths, including the unchanged original source selection")
        nested={}
        for key,name in inner.items():
            outer_name=paths["selected"][key]
            actual=member_identity(outer_name,members)
            retained=inspection["complete_selected_pure_payloads"][name]
            archived=inspection["complete_original_member_inventory"][name]
            need(members[outer_name]["kind"]=="file" and "hardlink_to" not in members[outer_name]
                 and archived["kind"]=="file" and "hardlink_to" not in archived
                 and actual=={field:retained[field] for field in ("bytes","sha256")}
                 and actual==dict(bytes=archived["size"],sha256=archived["sha256"])
                 and retained["path"]==original_path(outer_name,manifest)
                 and retained["original_mode"]==int(archived["mode"],8),
                 "all13 nested original selections bind to completely read outer TAR payload identities")
            nested[key]=dict(original_inner_name=name,outer_member=outer_name,identity=actual,
                original_inner_mode=int(archived["mode"],8),outer_copied_mode=int(members[outer_name]["mode"],8),
                whole_payload_read_as_part_of_TAR=True,exported_as_diagnostic_file=outer_name in requested)
        need(final["schema"]=="heptatorch.scoped-complete2487.binary-family-final-readback.v1"
             and final["status"]=="PASS_COMPLETE_SELECTED_SCOPED2487_BINARY_FAMILY_WITH_ALL_CUSTODY"
             and final["dtype"]==dtype
             and parent["schema"]==candidate["schema"]=="heptatorch.scoped-complete2487.cold-build.v1"
             and parent["side"]=="parent" and candidate["side"]=="candidate",
             "the complete actual original final and both actual cold-side receipts retain their original roles")
        admission=final["complete_source_and_cold_admission"]
        need(type(admission) is dict,"entire original nested four-cold admission retained in the full final JSON")
        selected_source=nested["original_source"]["identity"]
        selected_native=nested["original_binary"]["identity"]
        checks={
            "line214_schema":admission["schema"]=="heptatorch.scoped-complete2487.binary.complete-four-cold-admission.v1",
            "line215_original_and_repaired_images":admission["original_cold_images"]==admission["repaired_cold_images"]==2,
            "line216_complete_images":admission["complete_cold_images"]==4,
            "line217_original_and_repaired_tools":admission["original_native_tool_processes"]==admission["repaired_native_tool_processes"]==90,
            "line218_complete_tools":admission["complete_native_tool_processes"]==180,
            "line219_parent_native_identities":admission["original_native_identity"]==selected_native==parent["native"],
            "line220_selected_parent_source_identity":selected_source==parent["source"]==candidate["original_source"],
            "line221_parent_build_native":selected_native==admission["complete_guarded_parent_build"]["artifacts"]["heptatorch"],
            "line222_parent_build_source":selected_source["sha256"]==admission["complete_guarded_parent_build"]["source_sha256"],
            "line223_complete_source_proofs":parent["complete_source_proof"]==candidate["complete_source_proof"]==admission["complete_scoped_complete2487_source"],
            "line225_complete_parent_candidate":nested["original_candidate"]["identity"]==admission["complete_parent_candidate"],
            "line226_complete_current_candidate":nested["candidate"]["identity"]==admission["complete_current_candidate"],
            "line227_repaired_native":candidate["native"]==admission["repaired_native_identity"],
            "line228_unchanged_compared_files":admission["complete_guarded_parent_cold_pair"]["compared_files"]==138,
            "line229_all_pair_receipt_flags":all(pair[key] is True for pair in
                (final["cold_pair"],admission["complete_guarded_parent_cold_pair"]) for key in
                ("actual_artifacts_compared_byte_for_byte","shared_artifact_inodes_rejected","receipts_independently_bound")),
            "line233_original_predicates":admission["all_original_numeric_Owner_error_resource_predicates_preserved"] is True,
            "line234_all_objects_ELF":admission["every_complete_native_object_and_ELF_recompared"] is True,
            "line235_all_original_artifact_predicates":admission["every_original_artifact_and_cold_predicate_reexecuted"] is True,
            "line236_native_identity_not_predicted":admission["new_native_identity_predicted"] is False,
            "line237_failure_not_reclassified":admission["original_failure_reclassified"] is False,
            "line238_original_qualification_not_transferred":admission["original_numerical_qualification_transferred"] is False}
        correct_inner=inner["original_source"].removesuffix("aggregate.hepta")+"parent.hepta"
        correct_outer=paths["selected"]["original_source"].removesuffix("aggregate.hepta")+"parent.hepta"
        parents=inspection["complete_original_member_inventory"]
        correct_original=parents.get(correct_inner)
        families[dtype]=dict(
            complete_final=member_identity(paths["selected"]["final"],members),
            complete_inspection=member_identity(paths["inspection"],members),
            complete_parent_candidate=member_identity(paths["selected"]["original_candidate"],members),
            complete_current_candidate=member_identity(paths["selected"]["candidate"],members),
            complete_admission_JSON_identity=identity(json.dumps(admission,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")),
            canonical_admission_identity_is_derived_not_a_separate_original_file=True,
            original_counts={key:final[key] for key in (
                "native_input_pairs","fresh_reference_input_pairs","fresh_reference_input_cases",
                "binary_matrix_calls","actual_native_child_processes","actual_allocation_failures",
                "same_process_recovery_results","actual_resource_limit_bytes")},
            complete_nested_original_selections=nested,
            original_selected_parent_source=selected_source,
            parent_candidate_declared_source=parent["source"],
            current_candidate_declared_original_source=candidate["original_source"],
            parent_build_declared_source_sha256=admission["complete_guarded_parent_build"]["source_sha256"],
            original_compared_files=admission["complete_guarded_parent_cold_pair"]["compared_files"],
            unchanged_original_expected_compared_files=contract["original_join_compared_files"],
            admission_field_observations=checks,
            failed_original_admission_field_observations=[key for key,value in checks.items() if not value],
            observations_do_not_reexecute_original_filesystem_or_ELF_pair_checks=True,
            original_correct_parent_source_member=correct_inner,
            original_correct_parent_source_member_present=correct_original is not None,
            original_correct_parent_source_manifest_record=correct_original,
            correct_parent_source_present_in_join_outer_archive=correct_outer in members,
            complete_original_raw_reports_exported_without_projection=True,
            original_join_failure_reclassified=False,join_qualified=False)
    return dict(schema="heptatorch.guarded2487.original-binary-join-failure-diagnostics.v1",
        original_run_conclusion="failure",original_job_conclusion="failure",
        original_source_run=contract["source_run"],original_source_job=contract["source_job"],
        original_join_compared_files=contract["original_join_compared_files"],
        original_missing_inputs=manifest["missing_inputs"],
        complete_manifest_members=len(members),complete_selected_files=len(requested),
        complete_selected_file_identities={name:member_identity(name,members) for name in sorted(requested)},
        raw_complete_report_observations=observations,complete_family_observations=families,
        complete_raw_reports_are_exported_in_full=True,parse_projection_replaces_raw_reports=False,
        observation_mismatches_reclassify_original_failure=False,
        other_image_qualification_transferred=False,full_native_or_pure_numerical_population_replayed=False,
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
    result=dict(schema="heptatorch.guarded2487.binary-join-failure.prepack-census.v1",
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
    save(output/"complete-original-archive-readback.json",dict(
        original_ZIP=zip_fact,complete_ZIP_readback=zip_proof,complete_TAR=whole,
        original_manifest=identity(selected["manifest.json"]),complete_members=len(members),
        every_complete_member_payload_and_mode_read=True,
        complete_original_native_receipt=original_receipt,
        archived_source_executed=False,native_or_Torch_executed=False,
        original_failure_reclassified=False))
    save(output/"complete-original-binary-join-diagnostics.json",actual)
    diagnostic_raw=read_source(output/"complete-original-binary-join-diagnostics.json")[0]
    need(parse_json(diagnostic_raw)==actual,"complete saved diagnostic equals all actual original field observations")
    source_recheck(retained,output)
    for record in helper.binary_chunks("complete-original-binary-join-diagnostics.json",diagnostic_raw,
                                      "complete-original-binary-join-diagnostics-before-packing"):
        print(json.dumps(record,sort_keys=True,separators=(",",":")),flush=True)
    print(json.dumps(dict(schema="heptatorch.guarded2487.original-join-diagnostic-observation-summary.v1",
        original_run=contract["source_run"],original_job=contract["source_job"],
        complete_diagnostic_report=identity(read_source(output/"complete-original-binary-join-diagnostics.json")[0]),
        original_failure_unchanged=True,transport_preparation_complete=False,
        families={dtype:{key:row[key] for key in ("original_selected_parent_source",
            "parent_candidate_declared_source","current_candidate_declared_original_source",
            "original_compared_files","failed_original_admission_field_observations")}
            for dtype,row in actual["complete_family_observations"].items()},
        archived_source_executed=False,native_or_Torch_executed=False),sort_keys=True),flush=True)
    census_before_packing=selection_census(output,payloads,contract,helper)
    packed=pack_payloads(output,payloads,contract)
    census=complete_payload_census(packed["files"],contract)
    for name,expected in actual["complete_selected_file_identities"].items():
        found=[row for row in packed["files"] if row["path"]=="original-files/"+name]
        need(len(found)==1 and found[0]["identity"]==expected,"all selected original bytes exported without truncation")
    bindings=source_recheck(retained,output)
    complete_inputs=artifact_inventory(output)
    plan=dict(schema="heptatorch.guarded2487.complete-binary-join-failure-parts-manifest.v1",
        source_artifact=contract["artifact_id"],source_zip=contract["zip"],
        source_run=contract["source_run"],source_job=contract["source_job"],source_head=contract["source_head"],
        complete_original_TAR=whole,complete_original_manifest=identity(selected["manifest.json"]),
        complete_original_reports_and_streams=actual,complete_payload=packed,
        expected_complete_population=census,complete_selection_before_packing=census_before_packing,
        complete_artifact_payloads=complete_inputs,
        official_original_failed_run=official_metadata,
        original_failure_unchanged=True,original_join_compared_files=138,
        native_or_Torch_executed=False,application_qualified=False)
    save(output/"payload-plan.json",plan)
    plan_raw=read_source(output/"payload-plan.json")[0]
    receipt=dict(schema="heptatorch.guarded2487.complete-binary-join-failure-preparation.v1",
        status="PASS_COMPLETE_ORIGINAL_BINARY_JOIN_FAILURE_ARCHIVE_AND_DIAGNOSTIC_BYTES",
        official_source=official_metadata,whole_original_ZIP=zip_fact,
        complete_original_archive=zip_proof,whole_original_native_archive_receipt=original_receipt,
        complete_report_readback=actual,complete_manifest=identity(plan_raw),
        complete_receiver_sources=bindings,complete_original_population=census,
        original_failure_unchanged=True,original_join_compared_files=138,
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
    for row in helper.binary_chunks("payload-plan.json",plan_raw,"complete-original-binary-join-failure-payload-manifest"):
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
    need(plan["schema"]=="heptatorch.guarded2487.complete-binary-join-failure-parts-manifest.v1"
         and plan["source_artifact"]==contract["artifact_id"] and plan["source_zip"]==contract["zip"]
         and plan["source_run"]==contract["source_run"] and plan["source_job"]==contract["source_job"]
         and plan["source_head"]==contract["source_head"]
         and preparation["schema"]=="heptatorch.guarded2487.complete-binary-join-failure-preparation.v1"
         and preparation["status"]=="PASS_COMPLETE_ORIGINAL_BINARY_JOIN_FAILURE_ARCHIVE_AND_DIAGNOSTIC_BYTES"
         and preparation["complete_manifest"]==identity(manifest_raw)
         and preparation["complete_report_readback"]==plan["complete_original_reports_and_streams"],
         "entire successful preparation bound to exact original complete artifact and full report proof")
    for value in (plan,preparation):
        need(value["original_failure_unchanged"] is True and value["native_or_Torch_executed"] is False
             and value["application_qualified"] is False,"transporting the original failure never confers application qualification")
    need(preparation["archived_source_executed"] is False and preparation["full_pytorch_rewrite_complete"] is False,
         "pure transport-only preparation")
    need(plan["original_join_compared_files"]==138
         and preparation["original_join_compared_files"]==138,
         "original compared_files138 expectation remains unchanged")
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
    receipt=dict(schema="heptatorch.guarded2487.complete-binary-join-failure-part-readback.v1",
        status="PASS_COMPLETE_BINARY_JOIN_FAILURE_PREPARATION_AND_ORIGINAL_PAYLOAD_PART",
        official_preparation=metadata,whole_preparation_ZIP=zip_fact,
        complete_preparation_archive_readback=archive_proof,complete_manifest_identity=identity(manifest_raw),
        whole_payload=bundle["identity"],index=args.index,part=row,
        complete_bundles=[{key:value for key,value in item.items() if key!="parts"} for item in bundle["bundles"]],
        complete_receiver_sources=source_bindings,original_failure_unchanged=True,
        original_join_compared_files=138,archived_source_executed=False,
        native_or_Torch_executed=False,application_qualified=False,full_pytorch_rewrite_complete=False)
    save(output/"readback.json",receipt)
    need(source_recheck(retained,output)==source_bindings,"complete part source custody through EOF")
    for record in helper.binary_chunks(member,part,"complete-original-binary-join-failure-diagnostic-or-source-byte-interval"):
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
        save(output/"receiver-failure.json",dict(status="FAIL_COMPLETE_GUARDED2487_ORIGINAL_BINARY_JOIN_FAILURE_PAYLOAD_READBACK",
            traceback=traceback.format_exc(),native_or_Torch_executed=False,
            original_failure_unchanged=True,application_qualified=False))
        raise

if __name__ == "__main__":
    raise SystemExit(main())
