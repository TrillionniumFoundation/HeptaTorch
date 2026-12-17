#!/usr/bin/env python3
"""Authenticate both complete original artifacts and relay all actual Owner, stream, reference and source bytes without executing archived code."""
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
CONTRACT_ID = {"bytes":35782,"sha256":"a780aafa57bbef121c2c0f74a9b06d8f6266d76f439249164fc4d566030e38f6"}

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
    need(contract["schema"] == "heptatorch.typed3104.whole-failure-payload-parts.v1"
         and contract["repository"] == os.environ["GITHUB_REPOSITORY"]
         and contract["part_bytes"] == 1048576, "fixed complete report-part scope")
    raw,own_stat = read_source(Path(__file__))
    retained = {contract_path:(contract_raw,contract_stat),Path(__file__).resolve():(raw,own_stat)}
    for key in ("helper","exporter","upstream_recovery_contract","upstream_helper_edits",
                "original_recovery_contract","parent_receiver","parent_contract"):
        fact = contract[key]
        path = ROOT/fact["path"]
        retained[path] = read_source(path,dict(bytes=fact["bytes"],sha256=fact["sha256"]))
    for path,(raw,_) in retained.items():
        target = output/"sources"/path.relative_to(ROOT)
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as stream:
            stream.write(raw)
        need(target.read_bytes() == raw, "every whole source copy")
    helper_path = ROOT/contract["helper"]["path"]
    spec = importlib.util.spec_from_file_location("whole_report_parts_fixed_original_reader",helper_path)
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
         and run["status"] == "completed" and run["conclusion"] == "success",
         "the exact successful complete report export run")
    need(jobs["total_count"] == len(jobs["jobs"]) == 1, "the entire single-job source run")
    job, = jobs["jobs"]
    need(job["id"] == contract["source_job"] and job["run_id"] == contract["source_run"]
         and job["status"] == "completed" and job["conclusion"] == "success",
         "the exact successful complete report reader job")
    need(artifact["id"] == contract["artifact_id"] and artifact["name"] == contract["artifact_name"]
         and artifact["size_in_bytes"] == contract["zip"]["bytes"]
         and artifact["digest"] == "sha256:"+contract["zip"]["sha256"]
         and artifact["expired"] is False
         and artifact["workflow_run"]["id"] == contract["source_run"]
         and artifact["workflow_run"]["head_sha"] == contract["source_head"],
         "whole fixed report artifact identity and provenance")
    return dict(run=run,jobs=jobs,artifact=artifact)

def archive(zip_path,contract):
    selected_names = {contract[key] for key in ("report_member","session_member","reference_member","export_readback_member")}
    selected_names.update(("export-source.py","source-contract.json"))
    selected,records,names = {},[],set()
    with zipfile.ZipFile(zip_path,"r") as source:
        infos = source.infolist()
        need(0 < len(infos) <= contract["max_members"], "bounded complete ZIP member census")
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
        need(set(selected) == selected_names, "all six complete selected source/report members exist exactly once")
        comment = identity(source.comment)
    return selected,dict(members=records,member_count=len(records),comment=comment,
        complete_uncompressed_bytes=sum(row["identity"]["bytes"] for row in records),
        every_member_read_through_EOF_and_CRC=True,archived_source_executed=False)

def validate(selected,contract,helper,retained):
    raw = selected[contract["report_member"]]
    need(0 < len(raw) <= contract["max_report_bytes"], "bounded entire original report; no truncation")
    original = helper.parse_json(raw)
    session = helper.parse_json(selected[contract["session_member"]])
    reference = helper.parse_json(selected[contract["reference_member"]])
    export = helper.parse_json(selected[contract["export_readback_member"]])
    old_contract = helper.parse_json(selected["source-contract.json"])
    need(selected["export-source.py"] == retained[ROOT/contract["exporter"]["path"]][0],
         "the whole successful prior exporter is the exact committed source")
    need(old_contract["schema"] == "heptatorch.typed3104.failure-recovery-report-export.v1"
         and old_contract["run_id"] == contract["original_recovery_run"]
         and old_contract["job_id"] == contract["original_recovery_job"]
         and old_contract["artifact_id"] == contract["original_recovery_artifact"]
         and old_contract["zip"] == contract["original_recovery_zip"],
         "the whole prior export contract remains bound to the original recovery archive")
    need(export["schema"] == "heptatorch.typed3104.whole-recovery-report-export.v1"
         and export["status"] == "PASS_COMPLETE_RECOVERY_ARCHIVE_AND_WHOLE_REPORT_READBACK"
         and export["successful_recovery_run"] == contract["original_recovery_run"]
         and export["successful_recovery_job"] == contract["original_recovery_job"]
         and export["recovery_artifact"] == contract["original_recovery_artifact"]
         and export["recovery_zip"] == contract["original_recovery_zip"]
         and export["whole_console_report"]["identity"] == identity(raw),
         "the complete prior reader binds the exact whole report bytes")
    for field in ("original_report_fields_removed","diagnostic_report_summarized","archived_source_executed",
                  "compiler_executed","native_or_Torch_executed","original_failure_reclassified",
                  "missing_poststate_inferred","typed3104_qualified","public_acceptance_promoted"):
        need(export[field] is False, "prior reader keeps its complete failed-run scope: "+field)
    need(original["schema"] == "heptatorch.typed3104-complete2487-failure.complete-recovery.v1"
         and original["status"] == "PASS_COMPLETE_TYPED3104_COMPLETE2487_FIRST_SESSION_FAILURE_BYTE_RECOVERY"
         and original["qualification"] == "failed-run-byte-recovery-only"
         and original["original_run"] == contract["original_failed_run"]
         and original["original_job"] == contract["original_failed_job"]
         and original["original_run_conclusion"] == "failure", "entire original failed native result")
    for field in ("original_failure_reclassified","native_or_Torch_executed","failed_poststate_inferred",
                  "typed3104_qualified","public_acceptance_promoted"):
        need(original[field] is False, "original failed-run scope preserved: "+field)
    need(original["observed_failure"]["complete_first_session_readback"] == session
         and original["observed_failure"]["complete_original3104_reference_readback"] == reference,
         "both whole separate original reports equal their complete embedded fields")
    return raw,dict(original_report=identity(raw),complete_session_report=identity(selected[contract["session_member"]]),
        complete_reference_report=identity(selected[contract["reference_member"]]),
        complete_prior_export_readback=identity(selected[contract["export_readback_member"]]),
        complete_original_failure_scope_preserved=True,previous_failure_reclassified=False,
        failed_poststate_inferred=False,typed3104_qualified=False,public_acceptance_promoted=False)

def additional_report_metadata(zip_path, archive_proof, selected, contract, helper, output):
    """Read exact original manifest bytes only after the whole small ZIP has passed."""
    rows = {row["name"]: row for row in archive_proof["members"]}
    export = helper.parse_json(selected[contract["export_readback_member"]])
    expected = export["complete_archive_readback"]
    names = ("original-manifest.json", "original-SHA256SUMS", "original-ZIP-central-directory.json")
    retained = {}
    with zipfile.ZipFile(zip_path, "r") as source:
        for name in names:
            matches = [path for path in rows if PurePosixPath(path).name == name and not rows[path]["directory"]]
            need(matches == [name], "one exact original producer metadata member: "+name)
            raw = source.read(name)
            need(identity(raw) == rows[name]["identity"], "whole already authenticated metadata member")
            retained[name] = raw
    need(identity(retained["original-manifest.json"]) == expected["manifest"]
         and identity(retained["original-SHA256SUMS"]) == expected["checksums"],
         "small ZIP retains the exact manifest and checksums from the full upstream archive")
    folder = output/"report-export"
    folder.mkdir()
    for name,raw in retained.items():
        (folder/name).write_bytes(raw)
    (folder/"export-readback.json").write_bytes(selected[contract["export_readback_member"]])
    (folder/"source-contract.json").write_bytes(selected["source-contract.json"])
    return retained,export

def upstream_helpers(contract,retained,output):
    path = ROOT/contract["exporter"]["path"]
    spec = importlib.util.spec_from_file_location("complete_typed_payload_fixed_exporter",path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(retained[path][0],str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    folder = output/"upstream-helper"
    folder.mkdir()
    helper,proof = module.helpers(contract["upstream"],folder)
    need(proof["complete_original_source_inverse"] is True
         and proof["changed_AST_nodes"] == ["member_table"]
         and proof["whole_archive_checks_unchanged"] is True,
         "entire original two-root-label helper derivation")
    return helper,proof

def upstream_official(contract,helper,token,output):
    upstream = contract["upstream"]
    mapped = dict(contract,source_run=upstream["run_id"],source_job=upstream["job_id"],
        source_head=upstream["run_head"],source_attempt=1,source_workflow=upstream["workflow_path"],
        artifact_id=upstream["artifact_id"],artifact_name=contract["upstream_artifact_name"],zip=upstream["zip"])
    folder = output/"upstream-official"
    folder.mkdir()
    return official(mapped,helper,token,folder)

def payload_selection(members,contract,original,session):
    upstream = contract["upstream"]
    root = PurePosixPath(upstream["console_report"]).parent
    recovery = contract["original_recovery_contract_data"]
    original_root = root/"original-members"
    expected = contract["expected_payloads"]
    captured = {row["original_member"]: row["complete_identity"]
                for row in original["observed_failure"]["complete_captured_payloads"]}
    need(len(captured) == len(original["observed_failure"]["complete_captured_payloads"]),
         "every complete original captured file has one exact path")
    roles,expected_bytes = {},{}
    for row in expected["captured"]:
        member = row["original_member"]
        need(captured.get(member) == row["complete_identity"], "fixed complete observed raw file identity")
        path = str(original_root/helper_normalized(member))
        roles[path] = "complete-original-session-file"
        expected_bytes[path] = row["complete_identity"]
    retained = [row for row in session["all_unique_whole_decoded_Owner_proofs"]
                if row["decoded_whole_Owner_retained"] is True]
    by_digest = {row["decoded_identity"]["sha256"]: row for row in retained}
    need(len(retained) == len(by_digest) == 3
         and set(by_digest) == {row["sha256"] for row in expected["owners"]},
         "all three actual retained whole Owners; no chosen prefix or replacement Owner")
    owner_paths = set()
    for row in expected["owners"]:
        actual = by_digest[row["sha256"]]
        need(actual["decoded_identity"] == dict(bytes=row["bytes"],sha256=row["sha256"])
             and actual["retained_whole_Owner"] == row["path"],
             "entire retained Owner identity and actual saved relative path")
        path = str(root/helper_normalized(row["path"]))
        owner_paths.add(path)
        roles[path] = "complete-original-decoded-Owner"
        expected_bytes[path] = actual["decoded_identity"]
    actual_owner_paths = {path for path,row in members.items()
                          if path.startswith(str(root/"decoded-original-owners")+"/") and row["kind"] == "file"}
    need(actual_owner_paths == owner_paths, "the complete actual decoded-Owner subtree is exactly retained")
    auxiliaries = list(upstream["selected_reports"]) + [
        str(root/"source-contract.json"),str(root/"complete-diagnostic-records.jsonl"),
        str(original_root/helper_normalized(recovery["reference_prefix"])/"observed/population.json"),
        str(original_root/helper_normalized(recovery["runtime_member"]))]
    targets = set(roles) | set(auxiliaries)
    for path in targets:
        need(path in members and members[path]["kind"] == "file", "actual full manifest member: "+path)
        if path in expected_bytes:
            need(dict(bytes=members[path]["size"],sha256=members[path]["sha256"]) == expected_bytes[path],
                 "complete original report identity equals the full upstream manifest: "+path)
    need(sum(members[path]["size"] for path in targets) <= contract["max_total_uncompressed_bytes"],
         "complete selected payloads stay within the existing full-artifact byte bound")
    return dict(root=str(root),original_root=str(original_root),roles=roles,
                targets=sorted(targets),expected_bytes=expected_bytes)

def helper_normalized(name):
    need(type(name) is str and name and "\x00" not in name and "\\" not in name,
         "complete nonempty relative member name")
    path = PurePosixPath(name)
    need(not path.is_absolute() and str(path) == name
         and all(part not in ("",".","..") for part in path.parts), "exact relative member components")
    return path

def read_upstream_payloads(zip_path,contract,metadata,export,original,session,helper,output):
    upstream = contract["upstream"]
    with zipfile.ZipFile(zip_path,"r") as archive:
        infos = archive.infolist()
        wanted = {"native-evidence.tar","manifest.json","SHA256SUMS"}
        need(len(infos) == 3 and {row.filename for row in infos} == wanted
             and all(row.filename == row.orig_filename and not row.is_dir()
                     and not (row.flag_bits & 1) for row in infos),
             "all three complete original upstream recovery ZIP members")
        need(archive.getinfo("manifest.json").file_size <= upstream["maximum_metadata_bytes"]
             and archive.getinfo("SHA256SUMS").file_size <= 1024,
             "original complete metadata bounds")
        manifest_raw,sums = archive.read("manifest.json"),archive.read("SHA256SUMS")
        need(manifest_raw == metadata["original-manifest.json"]
             and sums == metadata["original-SHA256SUMS"],
             "upstream ZIP metadata bytes equal the independently authenticated complete small ZIP copies")
        manifest = helper.parse_json(manifest_raw)
        need(0 < len(manifest["members"]) <= upstream["maximum_members"]
             and set(manifest["source_roots"]) == set(upstream["root_labels"]),
             "entire upstream manifest population and original root labels")
        tar = manifest["archive"]
        bound = dict(upstream,members=len(manifest["members"]),tar_sha256=tar["sha256"],
                     source_roots=manifest["source_roots"])
        members = helper.member_table(manifest,bound)
        need(sums == (tar["sha256"]+"  native-evidence.tar\n"
                      +hashlib.sha256(manifest_raw).hexdigest()+"  manifest.json\n").encode("ascii")
             and archive.getinfo("native-evidence.tar").file_size == tar["size"]
             and dict(bytes=tar["size"],sha256=tar["sha256"]) == export["complete_archive_readback"]["archive"]
             and len(members) == export["complete_archive_readback"]["members"],
             "complete upstream TAR/checksums/extent bind the original successful whole exporter")
        selection = payload_selection(members,contract,original,session)
        destinations = {path: output/"payload-inputs"/Path(path) for path in selection["targets"]}
        by_terminal = {}
        for path,destination in destinations.items():
            terminal = path
            while "hardlink_to" in members[terminal]:
                terminal = members[terminal]["hardlink_to"]
            by_terminal.setdefault(terminal,[]).append(destination)
        visited = []
        def visitor(event,row,sink):
            if event == "begin" and row["path"] in by_terminal:
                visited.append(row["path"])
                return helper.MultipleFiles(by_terminal[row["path"]])
            return None
        whole = helper.parse_tar(archive,manifest,members,visitor)
        need(set(visited) == set(by_terminal) and len(visited) == len(by_terminal),
             "each selected whole target materialized from its exact complete ordinary payload")
    observed = {}
    for path,destination in destinations.items():
        fact = helper.file_identity(destination)
        need(fact == dict(bytes=members[path]["size"],sha256=members[path]["sha256"]),
             "every whole selected upstream payload independently rehashed through EOF")
        observed[path] = fact
    proof = dict(archive=whole,manifest=identity(manifest_raw),checksums=identity(sums),
        complete_members=len(members),complete_selected_members=observed,
        complete_selection=selection,every_original_regular_member_hashed_through_EOF=True,
        all_original_modes_links_times_and_headers_checked=True,whole_ZIP_CRC_and_TAR_EOF=True,
        archived_source_executed=False)
    return destinations,proof

def raw_recipe_spans(raw,helper):
    text = raw.decode("utf-8")
    decoder = json.JSONDecoder(object_pairs_hook=helper.no_duplicate_keys)
    at = len(text)-len(text.lstrip())
    need(at < len(text) and text[at] == "[", "whole original population is an actual JSON array")
    at += 1
    result = []
    while True:
        at += len(text[at:])-len(text[at:].lstrip())
        need(at < len(text), "complete original population through array EOF")
        if text[at] == "]":
            at += 1
            break
        start = at
        value,at = decoder.raw_decode(text,at)
        piece = text[start:at].encode("utf-8")
        result.append(dict(value=value,raw=piece,byte_offset=len(text[:start].encode("utf-8"))))
        at += len(text[at:])-len(text[at:].lstrip())
        need(at < len(text) and text[at] in ",]", "original recipe separator")
        if text[at] == "]":
            at += 1
            break
        at += 1
    need(not text[at:].strip() and [row["value"] for row in result] == helper.parse_json(raw),
         "every original recipe byte span belongs to the complete parsed population")
    return result

def materialize_reference_and_source(destinations,contract,original,session,small_identities,helper,output):
    recovery = contract["original_recovery_contract_data"]
    root = PurePosixPath(contract["upstream"]["console_report"]).parent
    def path(name):
        return destinations[name]
    contract_raw = path(str(root/"source-contract.json")).read_bytes()
    need(contract_raw == (ROOT/contract["original_recovery_contract"]["path"]).read_bytes(),
         "the actual upstream recovery contract equals the complete fixed physical original")
    for name,key in zip(contract["upstream"]["selected_reports"],
                        ("report_member","session_member","reference_member")):
        need(helper.file_identity(path(name)) == small_identities[key],
             "each whole upstream report equals the entire separately authenticated small ZIP copy")
    records_path = path(str(root/"complete-diagnostic-records.jsonl"))
    need(helper.file_identity(records_path) == original["complete_diagnostic_records"],
         "all complete original diagnostic JSONL bytes")
    population_member = recovery["reference_prefix"]+"/observed/population.json"
    population_path = path(str(root/"original-members"/helper_normalized(population_member)))
    population_raw = population_path.read_bytes()
    recipes = raw_recipe_spans(population_raw,helper)
    need(len(recipes) == 3104 and len({row["value"]["id"] for row in recipes}) == 3104
         and recovery["reference_case_indices"] == list(range(16)),
         "whole original 3104 input population and exact first sixteen selected recipes")
    source_member = recovery["runtime_member"]
    source_path = path(str(root/"original-members"/helper_normalized(source_member)))
    source_raw = source_path.read_bytes()
    need(identity(source_raw) == recovery["source_pins"][source_member],
         "entire exact original HIA snapshot before any textual function selection")
    reference_member = recovery["reference_prefix"]+"/observed/cases.jsonl.gz"
    chunks,reference_records,function_records = {},{},{}
    total = 0
    for index,line,row in helper.complete_json_lines(records_path):
        total += 1
        if row.get("status") == "COMPLETE_ORIGINAL_TEXT_CHUNK" and row.get("role") == "complete-original-observed-row":
            name = row["original_member"]
            chunks.setdefault(name,[]).append(row)
        elif row.get("status") == "COMPLETE_ORIGINAL_FAILED_CASE_RECIPE_AND_REFERENCE":
            need(row["index"] not in reference_records, "one complete actual reference/recipe record per original index")
            reference_records[row["index"]] = row
        elif row.get("status") == "COMPLETE_ORIGINAL_HIA_FUNCTION_SOURCE":
            need(row["name"] not in function_records, "one whole original HIA source record per name")
            function_records[row["name"]] = row
    need(total == original["diagnostic_records"] and set(reference_records) == set(range(16))
         and set(function_records) == set(recovery["projected_HIA_functions"])
         and len(function_records) == 44,
         "every original diagnostic record and complete sixteen-reference/44-function population")
    requested,reference_index,source_index = {},[],[]
    need(set(chunks) == {reference_member+"#line-"+str(index+1) for index in range(16)},
         "all and only the original sixteen complete observed reference rows")
    reference_folder = output/"selected-reference"
    source_folder = output/"selected-source-functions"
    reference_folder.mkdir()
    source_folder.mkdir()
    for index in range(16):
        name = reference_member+"#line-"+str(index+1)
        complete,parts,offset = None,[],0
        for number,row in enumerate(chunks[name]):
            piece = row["raw_text"].encode("utf-8")
            need(row["chunk_index"] == number and row["byte_offset"] == offset
                 and identity(piece) == row["chunk_identity"],
                 "every full original text chunk identity and exact byte offset")
            if complete is None:
                complete = row["complete_identity"]
            need(row["complete_identity"] == complete, "one complete original reference identity")
            parts.append(piece)
            offset += len(piece)
        raw = b"".join(parts)
        metadata = reference_records[index]
        need(identity(raw) == complete == metadata["original_line_identity"]
             and metadata["original_member"] == reference_member
             and metadata["id"] == recipes[index]["value"]["id"]
             and metadata["recipe"] == recipes[index]["value"]
             and helper.parse_json(raw)["id"] == metadata["id"]
             and raw.endswith(b"\n") and raw.count(b"\n") == 1,
             "complete actual observed JSONL row and verbatim original recipe; no generated expectations")
        row_path = reference_folder/("row-"+str(index).zfill(4)+".jsonl")
        recipe_path = reference_folder/("recipe-"+str(index).zfill(4)+".json")
        row_path.write_bytes(raw)
        recipe_path.write_bytes(recipes[index]["raw"])
        requested[row_path.relative_to(output).as_posix()] = "complete-original-selected-reference-row"
        requested[recipe_path.relative_to(output).as_posix()] = "verbatim-original-recipe-byte-span"
        reference_index.append(dict(index=index,id=metadata["id"],row=identity(raw),
            original_line=metadata["original_line_identity"],recipe=identity(recipes[index]["raw"]),
            whole_population=identity(population_raw),recipe_byte_offset=recipes[index]["byte_offset"],
            original_reference_record=metadata))
    need([row["id"] for row in reference_index]
         == original["observed_failure"]["complete_original3104_reference_readback"]["selected_row_ids"],
         "all original selected reference IDs in complete order")
    for name in recovery["projected_HIA_functions"]:
        need(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*",name), "exact ordinary original function identifier")
        pattern = rb"^fn "+name.encode("ascii")+rb"\([^\n]* entry\([^\n]*\)\n[\s\S]*?^end(?:\n|$)"
        found = list(re.finditer(pattern,source_raw,re.MULTILINE))
        need(len(found) == 1, "one complete actual HIA body: "+name)
        body = found[0].group(0)
        record = function_records[name]
        need(identity(body) == recovery["projected_HIA_function_pins"][name]
             == record["complete_function"]
             and record["source"].encode("utf-8") == body
             and record["source_identity"] == identity(source_raw)
             and record["byte_offset"] == found[0].start()
             and record["original_member"] == source_member and record["source_executed"] is False,
             "entire original function and position match both full physical source and actual diagnostic record")
        target = source_folder/(name+".hepta")
        target.write_bytes(body)
        requested[target.relative_to(output).as_posix()] = "complete-original-HIA-function-source-never-executed"
        source_index.append(dict(name=name,original_member=source_member,source_identity=identity(source_raw),
            byte_offset=found[0].start(),complete_function=identity(body)))
    save(reference_folder/"index.json",dict(rows=reference_index,whole_original_population=identity(population_raw),
        actual_reference_reexecuted=False))
    save(source_folder/"index.json",dict(functions=source_index,entire_original_source=identity(source_raw),
        archived_source_executed=False))
    requested[(reference_folder/"index.json").relative_to(output).as_posix()] = "complete-reference-byte-span-index"
    requested[(source_folder/"index.json").relative_to(output).as_posix()] = "complete-original-source-body-index"
    return requested,dict(complete_diagnostic_records=total,complete_selected_reference_rows=16,
        complete_verbatim_selected_recipes=16,complete_HIA_source_functions=44,
        complete_original_population=identity(population_raw),entire_original_HIA_source=identity(source_raw),
        reference_index=reference_index,source_index=source_index,
        actual_reference_reexecuted=False,archived_source_executed=False)

def verify_saved_raw_payloads(destinations,selection,contract,session,helper,output):
    root = PurePosixPath(selection["root"])
    original_root = PurePosixPath(selection["original_root"])
    recovery = contract["original_recovery_contract_data"]
    def raw(member):
        path = str(original_root/helper_normalized(member))
        value = destinations[path].read_bytes()
        need(identity(value) == selection["expected_bytes"][path], "every requested actual raw file identity")
        return value
    session_name = recovery["failed_session"]
    metadata_raw = raw(session_name+"/frames.jsonl")
    witnesses_raw = raw(session_name+"/owner-witnesses.jsonl")
    metadata = [helper.parse_json(line) for line in metadata_raw.splitlines(keepends=True)]
    witnesses = [helper.parse_json(line) for line in witnesses_raw.splitlines(keepends=True)]
    need(all(line.endswith(b"\n") and line.strip() for line in metadata_raw.splitlines(keepends=True))
         and all(line.endswith(b"\n") and line.strip() for line in witnesses_raw.splitlines(keepends=True)),
         "all complete actual metadata and Owner JSONL records through EOF")
    streams = {}
    for name,magic in (("requests",b"HTOWNR01"),("responses",b"HTOWNS01")):
        member = session_name+"/transport/"+name+".frames.bin"
        streams[name] = helper.frames(member,raw(member),magic)
    need(len(metadata) == len(streams["requests"]) == len(streams["responses"])
         == session["complete_metadata_frames"]
         and len(witnesses) == session["complete_owner_witnesses"],
         "all original physical frames and every Owner witness are retained, not only the failed frame")
    for number,(row,request,response) in enumerate(zip(metadata,streams["requests"],streams["responses"])):
        need(row["frame"] == number+1
             and row["request_sha256"] == request["body_identity"]["sha256"]
             and row["response_sha256"] == response["body_identity"]["sha256"],
             "each entire actual metadata row binds both complete actual physical packet bodies")
    transport = helper.parse_json(raw(session_name+"/transport/transport.json"))
    cases_raw = raw(recovery["native_cases"])
    cases = [helper.parse_json(line) for line in cases_raw.splitlines(keepends=True)]
    need(all(line.endswith(b"\n") and line.strip() for line in cases_raw.splitlines(keepends=True))
         and len(cases) == session["complete_native_cases_before_failure"]
         and [row["id"] for row in cases] == session["complete_native_case_ids"],
         "all actual completed native rows remain their exact partial population")
    last = session["last_actual_prestate_witness"]
    need(last in witnesses and identity(destinations[str(root/"decoded-original-owners"/(last["sha256"]+".bin"))].read_bytes())
         == dict(bytes=last["length"],sha256=last["sha256"]),
         "entire last actual prestate Owner is bound to its actual saved witness")
    left,right = session["actual_before_late_witness"],session["actual_after_late_witness"]
    need(left in witnesses and right in witnesses, "both actual late witnesses occur in the whole saved journal")
    left_raw = destinations[str(root/"decoded-original-owners"/(left["sha256"]+".bin"))].read_bytes()
    right_raw = destinations[str(root/"decoded-original-owners"/(right["sha256"]+".bin"))].read_bytes()
    need(identity(left_raw) == dict(bytes=left["length"],sha256=left["sha256"])
         and identity(right_raw) == dict(bytes=right["length"],sha256=right["sha256"])
         and (left["pointer"] == right["pointer"] and left_raw == right_raw)
             == session["actual_whole_late_Owner_pointer_and_bytes_equal"],
         "both complete saved late Owners retain their original actual byte and pointer relation")
    after = any(row["frame"] >= session["original_mismatch"]["frame"] for row in witnesses)
    need(after == session["any_actual_witness_after_failed_frame"] is False,
         "no missing failed-frame poststate is manufactured")
    requested = {destinations[path].relative_to(output).as_posix():role
                 for path,role in selection["roles"].items()}
    return requested,dict(whole_original_files=6,whole_decoded_Owners=3,
        complete_frames=len(metadata),complete_owner_witnesses=len(witnesses),
        complete_native_cases=len(cases),whole_transport_report=transport,
        last_actual_prestate_witness=last,actual_before_late_witness=left,actual_after_late_witness=right,
        complete_late_Owner_pointer_and_bytes_equal=left["pointer"] == right["pointer"] and left_raw == right_raw,
        any_actual_witness_after_failed_frame=after,failed_poststate_inferred=False)

def complete_payload_census(files,contract):
    """Bind every selected whole file to its explicit original role; no recursive projection."""
    root = PurePosixPath(contract["upstream"]["console_report"]).parent
    expected = {}
    for row in contract["expected_payloads"]["captured"]:
        path = str(PurePosixPath("payload-inputs")/root/"original-members"/helper_normalized(row["original_member"]))
        expected[path] = ("complete-original-session-file",row["complete_identity"])
    for row in contract["expected_payloads"]["owners"]:
        path = str(PurePosixPath("payload-inputs")/root/helper_normalized(row["path"]))
        expected[path] = ("complete-original-decoded-Owner",dict(bytes=row["bytes"],sha256=row["sha256"]))
    for index in range(16):
        expected["selected-reference/row-"+str(index).zfill(4)+".jsonl"] = (
            "complete-original-selected-reference-row",None)
        expected["selected-reference/recipe-"+str(index).zfill(4)+".json"] = (
            "verbatim-original-recipe-byte-span",None)
    original = contract["original_recovery_contract_data"]
    for name in original["projected_HIA_functions"]:
        expected["selected-source-functions/"+name+".hepta"] = (
            "complete-original-HIA-function-source-never-executed",original["projected_HIA_function_pins"][name])
    expected["selected-reference/index.json"] = ("complete-reference-byte-span-index",None)
    expected["selected-source-functions/index.json"] = ("complete-original-source-body-index",None)
    need(len(expected) == len(files) == 87 and {row["path"] for row in files} == set(expected),
         "all 3 whole Owners, 6 raw files, 16 rows, 16 recipes, 44 bodies and 2 indexes exactly once")
    for row in files:
        role,fact = expected[row["path"]]
        need(row["role"] == role and set(row["identity"]) == {"bytes","sha256"}
             and type(row["identity"]["bytes"]) is int and row["identity"]["bytes"] > 0
             and re.fullmatch(r"[0-9a-f]{64}",row["identity"]["sha256"])
             and (fact is None or row["identity"] == fact),
             "each complete original payload has its exact role, extent and fixed identity where observed")
    return dict(whole_Owners=3,original_files=6,reference_rows=16,recipes=16,HIA_functions=44,
                complete_byte_span_indexes=2,complete_files=87)

def pack_payloads(output,requested,contract):
    target = output/"payload-bytes.bin"
    files,parts,total = [],[],0
    digest = hashlib.sha256()
    with target.open("xb") as bundle:
        for name,role in sorted(requested.items()):
            path = output/helper_normalized(name)
            raw,before = read_source(path)
            start = total
            bundle.write(raw)
            digest.update(raw)
            total += len(raw)
            current,after = read_source(path)
            need(current == raw and after == before, "whole selected original payload stable during packing")
            files.append(dict(path=name,role=role,bundle_offset=start,identity=identity(raw)))
    need(total > 0 and total <= contract["max_report_bytes"],
         "entire requested payload bundle stays within the original complete 64MiB report bound")
    with target.open("rb") as stream:
        offset = 0
        while raw := stream.read(contract["part_bytes"]):
            parts.append(dict(index=len(parts),offset=offset,**identity(raw)))
            offset += len(raw)
        need(offset == total, "complete packed payload through EOF")
    need(1 <= len(parts) <= 64 and sum(row["bytes"] for row in parts) == total
         and sum(row["identity"]["bytes"] for row in files) == total,
         "all requested bytes covered exactly once by the unchanged 1MiB/64-part bounds")
    return dict(member="payload-bytes.bin",identity=dict(bytes=total,sha256=digest.hexdigest()),
                files=files,parts=parts,part_count=len(parts),part_bytes=contract["part_bytes"])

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

def prepare_payloads(args,contract,helper,retained,output,zip_path):
    token = os.environ.pop("GITHUB_TOKEN")
    metadata = official(contract,helper,token,output)
    zip_fact = helper.download(contract,token,zip_path)
    selected,archive_proof = archive(zip_path,contract)
    raw,scope = validate(selected,contract,helper,retained)
    need(identity(raw) == contract["whole_original_report"], "the exact whole root-reassembled original report")
    original = helper.parse_json(raw)
    session = helper.parse_json(selected[contract["session_member"]])
    small_identities = {key:identity(selected[contract[key]]) for key in
                        ("report_member","session_member","reference_member")}
    old_contract = helper.parse_json(selected["source-contract.json"])
    need(selected["source-contract.json"] == retained[ROOT/contract["upstream_recovery_contract"]["path"]][0]
         and old_contract == contract["upstream"]
         and helper.parse_json(retained[ROOT/contract["original_recovery_contract"]["path"]][0])
             == contract["original_recovery_contract_data"],
         "both whole original physical contracts bind the two exact actual artifacts")
    extra,export = additional_report_metadata(zip_path,archive_proof,selected,contract,helper,output)
    upstream_helper,helper_proof = upstream_helpers(contract,retained,output)
    upstream_metadata = upstream_official(contract,helper,token,output)
    upstream_zip = zip_path.with_name(zip_path.name+".upstream")
    need(not upstream_zip.exists(), "fresh complete upstream ZIP destination")
    upstream_fact = helper.download(contract["upstream"],token,upstream_zip)
    del token
    destinations,upstream_proof = read_upstream_payloads(upstream_zip,contract,extra,export,
        original,session,upstream_helper,output)
    requested,raw_proof = verify_saved_raw_payloads(destinations,upstream_proof["complete_selection"],
        contract,session,helper,output)
    derived,derived_proof = materialize_reference_and_source(destinations,contract,original,session,
        small_identities,helper,output)
    need(not (set(requested)&set(derived)), "distinct complete raw and original textual payload paths")
    requested.update(derived)
    packed = pack_payloads(output,requested,contract)
    population = complete_payload_census(packed["files"],contract)
    source_bindings = source_recheck(retained,output)
    inventory = artifact_inventory(output)
    need(sum(row["bytes"] for row in inventory.values()) <= contract["max_total_uncompressed_bytes"],
         "complete preparation artifact within the unchanged 512MiB data bound")
    manifest = dict(schema="heptatorch.typed3104.complete-failure-payload-parts-manifest.v1",
        source_artifact=contract["artifact_id"],source_zip=zip_fact,source_run=contract["source_run"],
        source_head=contract["source_head"],whole_original_report=identity(raw),
        upstream_artifact=contract["upstream"]["artifact_id"],upstream_zip=upstream_fact,
        upstream_archive=upstream_proof["archive"],upstream_manifest=upstream_proof["manifest"],
        complete_payload=packed,complete_artifact_payloads=inventory,
        expected_complete_population=population,
        whole_original_failure_scope=scope,original_failure_reclassified=False,
        failed_poststate_inferred=False,native_or_Torch_executed=False)
    manifest_raw = (json.dumps(manifest,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    (output/"payload-plan.json").write_bytes(manifest_raw)
    receipt = dict(schema="heptatorch.typed3104.complete-failure-payload-preparation.v1",
        status="PASS_COMPLETE_TWO_ARTIFACTS_AND_ALL_ORIGINAL_FAILURE_PAYLOAD_BYTES",
        small_official_source=metadata,whole_small_ZIP=zip_fact,complete_small_archive_readback=archive_proof,
        whole_original_failure_scope=scope,upstream_official_source=upstream_metadata,
        whole_upstream_ZIP=upstream_fact,complete_upstream_archive_readback=upstream_proof,
        whole_original_helper_derivation=helper_proof,complete_original_raw_payload_readback=raw_proof,
        complete_original_reference_and_source_readback=derived_proof,
        complete_manifest=identity(manifest_raw),complete_receiver_sources=source_bindings,
        original_failure_reclassified=False,failed_poststate_inferred=False,
        archived_source_executed=False,native_or_Torch_executed=False,typed3104_qualified=False)
    save(output/"readback.json",receipt)
    need(source_recheck(retained,output) == source_bindings, "all source bytes and physical states retained through complete preparation")
    with Path(os.environ["GITHUB_OUTPUT"]).open("a",encoding="utf-8") as stream:
        stream.write("matrix="+json.dumps(dict(include=[dict(part=row["index"]) for row in packed["parts"]]),
                     sort_keys=True,separators=(",",":"))+"\n")
        stream.write("manifest_sha256="+identity(manifest_raw)["sha256"]+"\n")
    for record in helper.binary_chunks("payload-plan.json",manifest_raw,"complete-original-failure-payload-parts-manifest"):
        print(json.dumps(record,sort_keys=True,separators=(",",":")),flush=True)
    print(json.dumps(dict(status="COMPLETE_ORIGINAL_FAILURE_PAYLOAD_PARTS_MANIFEST",
        manifest_identity=identity(manifest_raw),part_count=packed["part_count"],
        whole_payload=packed["identity"]),sort_keys=True),flush=True)
    print(json.dumps(dict(status=receipt["status"],whole_small_ZIP=zip_fact,whole_upstream_ZIP=upstream_fact,
        whole_payload=packed["identity"],part_count=packed["part_count"],whole_Owners=3,
        original_stream_files=6,reference_rows=16,recipes=16,HIA_functions=44,
        original_failure_reclassified=False,native_or_Torch_executed=False),sort_keys=True),flush=True)

def prepared_official(args,contract,helper,token,output):
    run_id = int(os.environ["GITHUB_RUN_ID"])
    attempt = int(os.environ["GITHUB_RUN_ATTEMPT"])
    run = helper.api_json(contract,"/actions/runs/"+str(run_id),token,output/"prepared-run.json")
    jobs = helper.api_json(contract,"/actions/runs/"+str(run_id)+"/jobs?per_page=100",token,output/"prepared-jobs.json")
    artifact = helper.api_json(contract,"/actions/artifacts/"+str(args.prepared_artifact),token,output/"prepared-artifact.json")
    need(run["id"] == run_id and run["run_attempt"] == attempt
         and run["head_sha"] == os.environ["GITHUB_SHA"]
         and run["path"] == contract["prepared_workflow"] and run["status"] in ("queued","in_progress"),
         "the current immutable complete payload receiver run")
    need(jobs["total_count"] == len(jobs["jobs"]) and len(jobs["jobs"]) <= 65,
         "entire prepare plus unchanged at-most-64 part-job population")
    prepared = [row for row in jobs["jobs"] if row["name"] == contract["prepared_job"]]
    need(len(prepared) == 1 and prepared[0]["status"] == "completed"
         and prepared[0]["conclusion"] == "success" and prepared[0]["run_id"] == run_id
         and prepared[0]["head_sha"] == os.environ["GITHUB_SHA"],
         "one actually successful whole two-artifact preparation; no failed preparation accepted")
    prefix = contract["prepared_artifact_prefix"]+"-"+str(run_id)+"-"+str(attempt)
    need(artifact["id"] == args.prepared_artifact and artifact["expired"] is False
         and artifact["name"] in (prefix,prefix+"-retry")
         and artifact["digest"] == "sha256:"+args.prepared_sha256
         and 0 < artifact["size_in_bytes"] <= contract["max_total_uncompressed_bytes"]
         and artifact["workflow_run"]["id"] == run_id
         and artifact["workflow_run"]["head_sha"] == os.environ["GITHUB_SHA"],
         "complete actual successful preparation artifact identity and same-run provenance")
    return dict(run=run,jobs=jobs,artifact=artifact),dict(bytes=artifact["size_in_bytes"],sha256=args.prepared_sha256)

def emit_payload_part(args,contract,helper,retained,output,zip_path):
    need(args.index is not None and args.prepared_artifact is not None
         and args.prepared_sha256 is not None and args.manifest_sha256 is not None
         and re.fullmatch(r"[0-9a-f]{64}",args.prepared_sha256)
         and re.fullmatch(r"[0-9a-f]{64}",args.manifest_sha256),
         "complete independent successful preparation identity and one part index")
    token = os.environ.pop("GITHUB_TOKEN")
    metadata,expected_zip = prepared_official(args,contract,helper,token,output)
    prepared_contract = dict(contract,artifact_id=args.prepared_artifact,zip=expected_zip)
    zip_fact = helper.download(prepared_contract,token,zip_path)
    del token
    selected,archive_proof = prepared_archive(zip_path,contract)
    manifest_raw = selected["payload-plan.json"]
    need(identity(manifest_raw)["sha256"] == args.manifest_sha256,
         "whole actual preparation manifest identity supplied by the successful preparation job")
    manifest = helper.parse_json(manifest_raw)
    preparation = helper.parse_json(selected["readback.json"])
    need(manifest["schema"] == "heptatorch.typed3104.complete-failure-payload-parts-manifest.v1"
         and manifest["source_artifact"] == contract["artifact_id"] and manifest["source_zip"] == contract["zip"]
         and manifest["upstream_artifact"] == contract["upstream"]["artifact_id"]
         and manifest["upstream_zip"] == contract["upstream"]["zip"]
         and manifest["whole_original_report"] == contract["whole_original_report"]
         and preparation["schema"] == "heptatorch.typed3104.complete-failure-payload-preparation.v1"
         and preparation["status"] == "PASS_COMPLETE_TWO_ARTIFACTS_AND_ALL_ORIGINAL_FAILURE_PAYLOAD_BYTES"
         and preparation["complete_manifest"] == identity(manifest_raw),
         "the complete prepared payload remains bound to both original immutable artifacts")
    for value in (manifest,preparation):
        need(value["original_failure_reclassified"] is False and value["failed_poststate_inferred"] is False
             and value["native_or_Torch_executed"] is False, "whole original failed-run scope remains unchanged")
    need(preparation["archived_source_executed"] is False and preparation["typed3104_qualified"] is False,
         "read-only preparation never promotes original qualification")
    rows = {row["name"]:row for row in archive_proof["members"] if not row["directory"]}
    expected_members = manifest["complete_artifact_payloads"]
    need(set(rows) == set(expected_members)|{"payload-plan.json","readback.json"},
         "all prepared artifact files are declared exactly; no extra or missing selected inputs")
    for name,fact in expected_members.items():
        need(rows[name]["identity"] == fact, "every complete prepared input retained through full ZIP CRC/EOF")
    for path,(raw,_) in retained.items():
        name = "sources/"+path.relative_to(ROOT).as_posix()
        need(name in rows and rows[name]["identity"] == identity(raw),
             "whole actual preparing source equals this independently pinned receiver source")
    bundle = manifest["complete_payload"]
    raw = selected["payload-bytes.bin"]
    need(bundle["member"] == "payload-bytes.bin" and identity(raw) == bundle["identity"]
         and bundle["part_bytes"] == contract["part_bytes"] and 1 <= bundle["part_count"] <= 64,
         "whole exact complete requested payload, never an incomplete Owner or stream")
    need(complete_payload_census(bundle["files"],contract) == manifest["expected_complete_population"],
         "complete explicit payload population is unchanged across artifact restoration")
    files_end = 0
    seen = set()
    for row in bundle["files"]:
        name = str(helper_normalized(row["path"]))
        fact = row["identity"]
        need(name not in seen and row["bundle_offset"] == files_end
             and name in rows and rows[name]["identity"] == fact
             and identity(raw[files_end:files_end+fact["bytes"]]) == fact,
             "each complete original file occupies its whole exact nonoverlapping bundle interval")
        seen.add(name)
        files_end += fact["bytes"]
    need(files_end == len(raw), "no omitted or trailing complete payload bytes")
    parts = [dict(index=index,offset=offset,**identity(raw[offset:offset+contract["part_bytes"]]))
             for index,offset in enumerate(range(0,len(raw),contract["part_bytes"]))]
    need(parts == bundle["parts"] and len(parts) == bundle["part_count"]
         and 0 <= args.index < len(parts), "all exact original parts are reconstructed independently")
    row = parts[args.index]
    part = raw[row["offset"]:row["offset"]+row["bytes"]]
    member = "payload-bytes.bin.part-"+str(args.index).zfill(3)
    (output/member).write_bytes(part)
    (output/"payload-plan.json").write_bytes(manifest_raw)
    source_bindings = source_recheck(retained,output)
    receipt = dict(schema="heptatorch.typed3104.complete-failure-payload-part-readback.v1",
        status="PASS_COMPLETE_PREPARATION_ARCHIVE_AND_ORIGINAL_PAYLOAD_PART",
        official_preparation=metadata,whole_preparation_ZIP=zip_fact,
        complete_preparation_archive_readback=archive_proof,complete_manifest_identity=identity(manifest_raw),
        whole_payload=bundle["identity"],index=args.index,part=row,complete_receiver_sources=source_bindings,
        original_failure_reclassified=False,failed_poststate_inferred=False,
        archived_source_executed=False,native_or_Torch_executed=False,typed3104_qualified=False)
    save(output/"readback.json",receipt)
    need(source_recheck(retained,output) == source_bindings, "complete part receiver source custody through EOF")
    for record in helper.binary_chunks(member,part,"complete-original-failure-payload-byte-interval"):
        record.update(whole_payload_identity=bundle["identity"],manifest_identity=identity(manifest_raw),
            part_index=args.index,part_count=len(parts),part_offset=row["offset"],part_identity=identity(part))
        print(json.dumps(record,sort_keys=True,separators=(",",":")),flush=True)
    print(json.dumps(dict(status=receipt["status"],index=args.index,part=row,
        whole_payload=bundle["identity"],manifest_identity=identity(manifest_raw),
        original_failure_reclassified=False,native_or_Torch_executed=False),sort_keys=True),flush=True)

def prepared_archive(zip_path,contract):
    selected_names = {"payload-plan.json","readback.json","payload-bytes.bin"}
    selected,records,names = {},[],set()
    with zipfile.ZipFile(zip_path,"r") as source:
        infos = source.infolist()
        need(0 < len(infos) <= contract["max_members"], "bounded complete ZIP member census")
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
        need(set(selected) == selected_names, "all three complete prepared manifest/receipt/payload members exist exactly once")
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
        save(output/"receiver-failure.json",dict(status="FAIL_COMPLETE_ORIGINAL_FAILURE_PAYLOAD_READBACK",
            traceback=traceback.format_exc(),native_or_Torch_executed=False,
            original_failure_reclassified=False,failed_poststate_inferred=False))
        raise

if __name__ == "__main__":
    raise SystemExit(main())
