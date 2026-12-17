#!/usr/bin/env python3
"""Authenticate the complete successful short32 recovery artifact and export every original diagnostic byte in bounded parts."""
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
CONTRACT_ID = {"bytes":19244,"sha256":"c8095e1507255c7dd1219babaf44bbbf23935783d31762712523f248014f28c1"}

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
    need(contract["schema"] == "heptatorch.explicit2492.whole-diagnostic-parts.v2"
         and contract["repository"] == os.environ["GITHUB_REPOSITORY"]
         and contract["part_bytes"]==1048576 and contract["max_report_bytes"]==64*1048576
         and contract["maximum_bundles"]==2 and contract["maximum_parts_per_bundle"]==64
         and contract["maximum_parts"]==128
         and contract["bundle_members"]==["payload-diagnostics-a.bin","payload-diagnostics-b.bin"]
         and contract["source_archive_directory"]==dict(member_count=243,uncompressed_bytes=120143540),
         "fixed full diagnostic population and two bounded whole transport bundles")
    raw,own_stat = read_source(Path(__file__))
    retained = {contract_path:(contract_raw,contract_stat),Path(__file__).resolve():(raw,own_stat)}
    for path in (HERE/"source-edits.json",HERE/"README.md"):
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
    spec = importlib.util.spec_from_file_location("short32_fixed_successful_recovery_reader",helper_path)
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

def archive(zip_path,contract,output):
    records,names,bare_names = [],set(),set()
    selected,root = {},None
    with zipfile.ZipFile(zip_path,"r") as source:
        infos = source.infolist()
        save(output/"complete-ZIP-central-directory.json",dict(member_count=len(infos),
            members=[dict(filename=row.filename,orig_filename=row.orig_filename,
                bytes=row.file_size,compressed_bytes=row.compress_size,CRC=row.CRC,
                flags=row.flag_bits,compression=row.compress_type,external_attr=row.external_attr,
                create_system=row.create_system,timestamp=list(row.date_time),header_offset=row.header_offset,
                extra=identity(row.extra),comment=identity(row.comment),directory=row.is_dir()) for row in infos]))
        print(json.dumps(dict(status="COMPLETE_AUTHENTICATED_ZIP_DIRECTORY_BEFORE_PAYLOAD_READ",
            member_count=len(infos),uncompressed_bytes=sum(row.file_size for row in infos)),sort_keys=True),flush=True)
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
                 and name not in names and bare not in bare_names, "exact unique relative ZIP member path")
            names.add(name)
            bare_names.add(bare)
            need(not (info.flag_bits & 1) and info.compress_type in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED)
                 and 0 <= info.file_size <= contract["max_member_bytes"], "ordinary bounded complete ZIP data")
            mode = info.external_attr >> 16
            kind = stat.S_IFMT(mode)
            need(kind in ((0,stat.S_IFDIR) if info.is_dir() else (0,stat.S_IFREG)),
                 "only original ordinary files and directories; no archived source execution")
            need(not info.is_dir() or info.file_size == 0, "empty ZIP directory payload")
        suffix = contract["evidence_root_suffix"]+"recovery-result.json"
        roots = [info.filename[:-len("recovery-result.json")] for info in infos
                 if not info.is_dir() and (info.filename == suffix or info.filename.endswith("/"+suffix))]
        need(len(roots) == 1, "one actual whole recovery evidence root from the complete ZIP census")
        root, = roots
        required = {root+name for name in contract["required_recovery_files"]}
        need(required <= names, "all complete original recovery reports, sources and official API files")
        for info in infos:
            name = info.filename
            destination = None
            if not info.is_dir() and name.startswith(root):
                relative = name[len(root):]
                destination = output/"recovered"/helper_normalized(relative)
                destination.parent.mkdir(parents=True,exist_ok=True)
            digest,count = hashlib.sha256(),0
            target = None if destination is None else destination.open("xb")
            try:
                with source.open(info,"r") as stream:
                    while block := stream.read(1 << 20):
                        count += len(block)
                        need(count <= info.file_size, "no bytes beyond the complete member extent")
                        digest.update(block)
                        if target is not None:
                            target.write(block)
            finally:
                if target is not None:
                    target.close()
            need(count == info.file_size, "complete member through EOF and ZIP CRC")
            fact = dict(bytes=count,sha256=digest.hexdigest())
            records.append(dict(name=name,identity=fact,compressed_bytes=info.compress_size,
                CRC=info.CRC,flags=info.flag_bits,compression=info.compress_type,
                external_attr=info.external_attr,create_system=info.create_system,
                timestamp=list(info.date_time),header_offset=info.header_offset,
                extra=identity(info.extra),comment=identity(info.comment),directory=info.is_dir()))
            if destination is not None:
                raw,_ = read_source(destination)
                need(identity(raw) == fact, "every selected complete original file read back")
                selected[relative] = fact
        comment = identity(source.comment)
    return dict(members=records,member_count=len(records),comment=comment,evidence_root=root,
        complete_uncompressed_bytes=sum(row["identity"]["bytes"] for row in records),
        complete_retained_evidence=selected,every_member_read_through_EOF_and_CRC=True,
        every_evidence_file_retained=True,archived_source_executed=False)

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

def inspect_export(output, proof, path, role):
    raw,_ = read_source(output/"complete-members"/helper_normalized(path))
    need(identity(raw) == proof["complete_selected_members"][path],
         "whole original export member equals the complete restored byte identity")
    return identity(raw)

def validate_original_native_receipt(native_readback,manifest_raw,sums,members,contract):
    # The original producer writes its full 21-field report to this ZIP member,
    # then prints only these five fields.  The fixed contract retains that
    # actual stdout record; it is not the full archived report.
    stdout_fields = ("status", "archive", "complete_members",
                     "selected_native_binaries", "missing_selected_native_paths")
    need(type(native_readback) is dict
         and set(contract["actual_original_native_readback"]) == set(stdout_fields)
         and all(key in native_readback for key in stdout_fields)
         and {key: native_readback[key] for key in stdout_fields}
             == contract["actual_original_native_readback"],
         "all five original actual stdout fields agree with the full archived receipt")
    expected_native_readback = dict(contract["actual_original_native_readback"])
    expected_native_readback.update(
        schema="heptatorch.nested-options-logical.archive-readback.v1",
        qualification="transport-only", manifest=identity(manifest_raw), checksums=identity(sums),
        complete_file_payload_identities=sum(row["kind"] == "file" for row in members.values()),
        all_declared_member_payloads_and_modes_verified=True,
        selected_native_original_bytes_hashes_modes_and_extents_equal=True,
        single_sequential_archive_readback_pass=True, files_extracted=False,
        archived_producer_code_executed=False, compiler_executed=False,
        native_executed=False, actual_Torch_executed=False,
        earlier_failure_conclusions_changed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
    need(set(native_readback) == set(expected_native_readback)
         and native_readback == expected_native_readback
         and all(type(native_readback[key]) is bool
                 for key, value in expected_native_readback.items() if type(value) is bool)
         and type(native_readback["complete_members"]) is int
         and type(native_readback["complete_file_payload_identities"]) is int
         and native_readback["status"] == "PASS_COMPLETE_SEQUENTIAL_ARCHIVE_READBACK"
         and native_readback["archive"] == contract["tar"]
         and native_readback["complete_members"] == contract["members"],
         "all 21 original archived receipt fields, exact manifest/checksums/payload census, "
         "four cold images and both explicitly recorded absent companion images")
    for path,observation in native_readback["selected_native_binaries"].items():
        need(path in members and members[path]["kind"] == "file"
             and observation["archived"] == observation["original"]
                 == dict(bytes=members[path]["size"],sha256=members[path]["sha256"])
             and observation["mode"] == int(members[path]["mode"],8)
             and observation["every_byte_equal"] is observation["original_EOF"] is True
             and observation["original_physical_state_unchanged"] is True,
             "all six whole original native image observations bind the complete original manifest")
    for path in native_readback["missing_selected_native_paths"]:
        need(path not in members, "both actual original missing short caller images remain absent")

def diagnostics_readback(output, proof, contract):
    selected = proof["complete_selected_members"]
    base = contract["companion_prefix"]
    manifest = parse_json((output / "original-manifest.json").read_bytes())
    roots = manifest["source_roots"]
    workspace, temporary = roots["workspace"], roots["runner-temp"]
    need(PurePosixPath(workspace).is_absolute() and PurePosixPath(temporary).is_absolute(),
         "complete original physical root mapping")
    def physical(name):
        path = helper_normalized(name)
        return str(PurePosixPath(roots[path.parts[0]]).joinpath(*path.parts[1:]))
    def raw(name):
        need(name in selected, "selected whole original member: " + name)
        value = (output / "complete-members" / helper_normalized(name)).read_bytes()
        need(identity(value) == selected[name], "complete diagnostic member readback: " + name)
        return value
    companion = parse_json(raw(base + "report.json"))
    process_root = base + "processes/short32/"
    process = parse_json(raw(process_root + "process.json"))
    stdout, stderr = raw(process_root + "stdout.bin"), raw(process_root + "stderr.bin")
    need(companion["schema"] == "heptatorch.typed-view-coexistence.short-callers-build.v1"
         and companion["status"] == "FAIL" and companion["processes"] == [process]
         and companion["companions"] == {}
         and companion["native_application_executed"] is False
         and companion["Torch_executed"] is False and companion["runtime_qualified"] is False,
         "the exact failed first separate caller stage and unchanged qualification status")
    tool_members = dict(compiler=contract["application_prefix"]
        + "toolchain/hepta-stack-budget/native/stack-module-compiler",
        linker=contract["application_prefix"] + "linker16/generator-session-linker-image16")
    for name, member in tool_members.items():
        need(companion[name] == physical(member)
             == contract["actual_original_native_readback"]["selected_native_binaries"][member]["original_path"],
             "both actual whole original tool paths agree with the complete native archive receipt")
    expected = [process["argv"][0], "-I", "-S", "-B",
        workspace + "/tools/current_runtime/typed_view_coexistence_v1/short_portable.py",
        "--short-capacity", "32", "--manifest", physical(base + "short32/source/manifest.json"),
        "--source-root", physical(base + "short32/source"),
        "--compiler", companion["compiler"], "--linker", companion["linker"],
        "--output", physical(base + "short32/cold")]
    need(PurePosixPath(process["argv"][0]).is_absolute()
         and process["argv"] == expected and process["cwd"] == workspace
         and process["label"] == "short32" and process["timeout_seconds"] == 7200
         and process["started"] is True and process["stdout_EOF"] is process["stderr_EOF"] is True
         and process["stdout"] == identity(stdout) and process["stderr"] == identity(stderr),
         "the actual complete outer child argv, deadline, both streams, and original EOF receipts")
    need(process.get("exit_code") != 0 or process.get("timed_out") is True or stderr,
         "the original failed stage has an actual recorded failure condition")
    actual_production_reports = {}
    for side in ("parent", "candidate"):
        side_prefix = contract["application_prefix"] + side + "/"
        side_report = parse_json(raw(side_prefix + "candidate.json"))
        expected_side = contract["production_sources"][side]
        need(side_report["status"] == "PASS_COMPLETE_EXPLICIT2492_SIDE_TWO_COLD_BUILDS_ONLY"
             and side_report["side"] == side and side_report["source"] == expected_side
             and side_report["native_runtime_executed"] is False
             and side_report["runtime_qualified"] is False,
             "both original complete production sides retain their build-only outcomes")
        actual_colds = {}
        for cold in ("cold-a","cold-b"):
            build = parse_json(raw(side_prefix + cold + "/build.json"))
            image_member = side_prefix + cold + "/heptatorch"
            image = contract["actual_original_native_readback"]["selected_native_binaries"][image_member]
            need(build["status"] == "PASS_NATIVE_BUILD_ONLY"
                 and build["source_sha256"] == expected_side["sha256"]
                 and dict(bytes=build["native_bytes"],sha256=build["native_sha256"]) == image["archived"]
                 and build["result_executable_executed"] is False
                 and build["runtime_qualified"] is False,
                 "four actual complete production builds bind the original whole archive image receipt")
            actual_colds[cold] = dict(report=selected[side_prefix+cold+"/build.json"],
                native=image["archived"], complete_stack=build["stack"], complete_limits=build["limits"],
                actual_processes=build["processes"], complete_units=build["units"])
        actual_production_reports[side] = dict(report=selected[side_prefix+"candidate.json"],
            source=expected_side, actual_colds=actual_colds)
    exported = {}
    for path in contract["required_members"]:
        if path.endswith(".json"):
            exported[path] = inspect_export(output, proof, path, "complete-original-companion-and-production-report")
    for path in sorted(selected):
        if path.startswith(base) and (path.endswith("/stdout.bin") or path.endswith("/stderr.bin")
                                     or path.endswith(".stderr")):
            exported[path] = inspect_export(output, proof, path, "complete-original-child-diagnostic-stream")
    build_path = base + "short32/cold/build.json"
    actual_build = None
    present = build_path in selected
    if present:
        build_raw = raw(build_path)
        actual_build = parse_json(build_raw)
        exported[build_path] = inspect_export(output, proof, build_path, "complete-original-inner-build-report")
        for row in actual_build["processes"]:
            name = row["name"]
            need(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*",name) is not None,
                 "original compiler or linker process label")
            diagnostic = base + "short32/cold/" + name + ".stderr"
            if diagnostic in selected:
                value = raw(diagnostic)
                if "stderr_bytes" in row:
                    need(identity(value) == dict(bytes=row["stderr_bytes"],sha256=row["stderr_sha256"]),
                         "each whole actual native tool stderr matches its original receipt")
            source = base + "short32/cold/" + (name+".hepta" if name != "link" else "link.request.bin")
            if source in selected and "input_bytes" in row:
                need(identity(raw(source)) == dict(bytes=row["input_bytes"],sha256=row["input_sha256"]),
                     "each whole actual native tool input matches its original receipt")
            result_path = base + "short32/cold/" + (name+".o" if name != "link" else "link.stdout")
            if result_path in selected and "stdout_bytes" in row:
                need(identity(raw(result_path)) == dict(bytes=row["stdout_bytes"],sha256=row["stdout_sha256"]),
                     "each complete actual native tool stdout matches its original receipt")
            if row.get("exit_code") not in (None, 0) or row.get("timed_out") or row.get("stderr_bytes",0):
                for name_path in (source,result_path):
                    if name_path in selected:
                        exported[name_path] = inspect_export(output,proof,name_path,
                            "complete-actual-failed-native-tool-input-or-output")
    for path in sorted(contract["source_pins"]):
        need(identity(raw(path)) == contract["source_pins"][path],
             "every independently fetched original source snapshot remains whole")
    result = dict(schema="heptatorch.explicit2492-companion.actual-failure-diagnostics.v1",
        status="PASS_COMPLETE_ORIGINAL_FAILED_CHILD_DIAGNOSTICS_ONLY",
        original_outer_process=process, original_companion_report=companion,
        actual_inner_build_report_present=present, actual_inner_build_report=actual_build,
        actual_production_reports=actual_production_reports,
        complete_failed_child_stdout=identity(stdout),complete_failed_child_stderr=identity(stderr),
        every_selected_companion_file_retained=True,
        selected_companion_files=sum(path.startswith(base) for path in selected),
        lossless_exported_members=exported,
        original_failure_unchanged=True,native_application_executed=False,
        archived_code_executed=False,new_native_or_compiler_execution=False,
        qualification_promoted=False,public_qualification="HOLD")
    raw_result,_ = read_source(output/"complete-child-diagnostics.json")
    need(parse_json(raw_result) == result,
         "entire original child diagnostics rederived field-for-field without writing a substitute")
    return dict(report=identity(raw_result),original_outer_process=process,
        actual_inner_build_report_present=present,
        actual_inner_build_status=None if actual_build is None else actual_build.get("status"),
        all_companion_files_retained=True,lossless_exported_members=exported,
        original_failure_unchanged=True,new_native_or_compiler_execution=False)

def validate_recovery(contract,helper,retained,output,archive_proof):
    root = output/"recovered"
    observed = archive_proof["complete_retained_evidence"]
    def raw(name):
        need(name in observed, "one complete actual recovery file: "+name)
        value,_ = read_source(root/helper_normalized(name))
        need(identity(value) == observed[name], "whole recovery member unchanged: "+name)
        return value
    old_raw = retained[ROOT/contract["original_contract"]["path"]][0]
    old = parse_json(old_raw)
    need(old == contract["original_recovery_contract_data"]
         and raw("source-contract.json") == old_raw
         and raw("reader-source.py") == retained[ROOT/contract["helper"]["path"]][0]
         and raw("source-edits.json") == retained[ROOT/contract["original_edits"]["path"]][0],
         "complete successful recovery code and contract equal exact independently pinned sources")
    source_proof = helper.source_proof()
    need(parse_json(raw("source-proof.json")) == source_proof,
         "entire original source forward/position/global inverses independently repeated")
    result = parse_json(raw("recovery-result.json"))
    archive = parse_json(raw("complete-archive-readback.json"))
    need(result["status"] == "PASS_COMPLETE_FAILED_EXPLICIT2492_COMPANION_EVIDENCE_RECOVERY"
         and result["qualification"] == "failed-run-diagnostics-only"
         and result["original_run"] == old["run_id"] and result["original_run_remains"] == "failure"
         and result["original_head"] == old["run_head"] and result["artifact_id"] == old["artifact_id"]
         and result["zip"] == old["zip"] and result["archive"] == archive
         and result["source_proof"] == source_proof and result["public_qualification"] == "HOLD",
         "entire actual successful recovery binds the original failed run and full archive proof")
    for name in ("archived_code_executed","new_native_or_compiler_execution",
                 "original_boundary_suite_executed","qualification_promoted"):
        need(result[name] is False, "original failure/qualification scope unchanged: "+name)
    manifest_raw,sums = raw("original-manifest.json"),raw("original-SHA256SUMS")
    manifest = parse_json(manifest_raw)
    members = helper.member_table(manifest,old)
    need(manifest["archive"]["size"] == old["tar"]["bytes"]
         and sums == (old["tar_sha256"]+"  native-evidence.tar\n"
                      +identity(manifest_raw)["sha256"]+"  manifest.json\n").encode("ascii"),
         "all original manifest members and both original complete checksum lines")
    native_readback = parse_json(raw("original-native-member-readback.json"))
    validate_original_native_receipt(native_readback,manifest_raw,sums,members,old)
    selected = sorted(path for path,row in members.items() if row["kind"] == "file"
        and (any(path.endswith("/"+suffix) for suffix in old["required_suffixes"])
             or any(path.startswith(prefix) for prefix in old["selected_prefixes"])
             or path in old["required_members"]))
    expected = {path:dict(bytes=members[path]["size"],sha256=members[path]["sha256"])
                for path in set(selected)|set(old["source_pins"])}
    need(len(old["source_pins"]) == 19 and len(old["required_members"]) == 15
         and all(path in expected for path in old["required_members"])
         and set(name[len("complete-members/"):] for name in observed if name.startswith("complete-members/"))
             == set(expected), "all and only complete original selected subtree,15 required files and19 fixed sources")
    for path,fact in expected.items():
        need(identity(raw("complete-members/"+path)) == fact,
             "every complete original selected payload equals the full original manifest")
    wanted_archive = dict(archive=old["tar"],members=len(members),source_files=len(old["source_pins"]),
        selected_files=len(expected),complete_selected_members=expected,
        all_regular_members_read_through_eof=True,all_links_checked_without_following=True,
        zip_crc_and_whole_tar_through_eof=True,manifest=identity(manifest_raw),checksums=identity(sums))
    need(archive == wanted_archive and set(archive) == set(wanted_archive)
         and all(type(archive[k]) is bool for k in (
             "all_regular_members_read_through_eof","all_links_checked_without_following",
             "zip_crc_and_whole_tar_through_eof")),
         "entire original full ZIP/TAR readback contract retained, not a selected summary")
    original_run = parse_json(raw("official-original-run.json"))
    original_jobs = parse_json(raw("official-original-jobs.json"))
    original_artifact = parse_json(raw("official-original-artifact.json"))
    need(original_run["id"] == old["run_id"] and original_run["head_sha"] == old["run_head"]
         and original_run["path"] == old["workflow_path"] and original_run["status"] == "completed"
         and original_run["conclusion"] == "failure"
         and original_jobs["total_count"] == len(original_jobs["jobs"]) == 1
         and original_jobs["jobs"][0]["id"] == old["job_id"]
         and original_jobs["jobs"][0]["conclusion"] == "failure"
         and [(row["number"],row["name"]) for row in original_jobs["jobs"][0]["steps"]
              if row["conclusion"] == "failure"] == [tuple(old["failed_step"])]
         and original_artifact["id"] == old["artifact_id"]
         and original_artifact["size_in_bytes"] == old["zip"]["bytes"]
         and original_artifact["digest"] == "sha256:"+old["zip"]["sha256"]
         and original_artifact["workflow_run"]["id"] == old["run_id"]
         and original_artifact["workflow_run"]["head_sha"] == old["run_head"],
         "complete saved official original run/job/artifact records preserve the real failure")
    diagnostics = diagnostics_readback(root,archive,old)
    need(result["complete_actual_child_diagnostics"] == diagnostics,
         "every original diagnostic field and complete report identity rederived without a replacement report")
    detail = parse_json(raw("complete-child-diagnostics.json"))
    requested = {"recovered/"+name:"complete-original-recovery-report"
                 for name in contract["required_export_files"]}
    for path,fact in detail["lossless_exported_members"].items():
        need(path in expected and expected[path] == fact,
             "all original whole exported diagnostic members remain retained")
        requested["recovered/complete-members/"+path] = "complete-original-exported-diagnostic"
    base = old["companion_prefix"]
    for path in expected:
        if path.startswith(base) and (path.endswith("/stdout.bin") or path.endswith("/stderr.bin")
                                      or path.endswith(".stderr") or path.endswith("/process.json")):
            requested["recovered/complete-members/"+path] = "complete-original-child-stream-or-receipt"
    inner = detail["actual_inner_build_report"]
    processes = []
    if inner is not None:
        need(detail["actual_inner_build_report_present"] is True,
             "actual inner build report presence matches complete saved original data")
        for row in inner["processes"]:
            name = row["name"]
            need(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*",name) is not None,
                 "exact original inner native tool process name")
            paths = dict(input=base+"short32/cold/"+(name+".hepta" if name != "link" else "link.request.bin"),
                         stdout=base+"short32/cold/"+(name+".o" if name != "link" else "link.stdout"),
                         stderr=base+"short32/cold/"+name+".stderr")
            present = {}
            for role,path in paths.items():
                declared = role+"_bytes" in row or role+"_sha256" in row
                need(not declared or (role+"_bytes" in row and role+"_sha256" in row
                     and type(row[role+"_bytes"]) is int and row[role+"_bytes"] >= 0),
                     "complete declared native tool input/output identity")
                present[role] = path in expected
                if declared:
                    need(path in expected and expected[path] == dict(
                        bytes=row[role+"_bytes"],sha256=row[role+"_sha256"]),
                        "every declared whole inner native-tool input/stdout/stderr exists and matches")
                if path in expected:
                    raw("complete-members/"+path)
                    requested["recovered/complete-members/"+path] = "complete-inner-"+role
            processes.append(dict(complete_original_record=row,complete_paths=paths,
                                  actual_saved_presence=present))
    else:
        need(detail["actual_inner_build_report_present"] is False,
             "actual missing inner report is retained without inventing compiler execution")
    scope = dict(original_run=old["run_id"],original_job=old["job_id"],
        original_head=old["run_head"],original_run_remains="failure",
        successful_recovery_run=contract["source_run"],successful_recovery_job=contract["source_job"],
        original_ZIP=old["zip"],original_TAR=old["tar"],original_member_count=len(members),
        complete_selected_original_files=len(expected),complete_required_original_files=15,
        complete_original_source_pins=19,complete_recovery_report=identity(raw("recovery-result.json")),
        complete_child_diagnostics=identity(raw("complete-child-diagnostics.json")),
        complete_original_archive_readback=identity(raw("complete-archive-readback.json")),
        original_source_proof=source_proof,original_full_archive_predicates_retained=True,
        successful_recovery_archive_physically_read_again=True,
        original_failed_ZIP_and_TAR_physically_downloaded_again=False,
        complete_inner_process_records=processes,all_recorded_inner_and_outer_streams_retained=True,
        original_failure_reclassified=False,compiler_cause_assumed=False,diagnostic_text_summarized=False,
        archived_source_executed=False,native_or_Torch_executed=False,qualification_promoted=False)
    return requested,scope

def complete_payload_census(files,contract):
    names = set()
    roles = {}
    total = 0
    for row in files:
        need(set(row) == {"path","role","bundle_offset","identity"}
             and type(row["bundle_offset"]) is int and row["bundle_offset"] == total,
             "all complete selected diagnostic files have contiguous explicit bundle intervals")
        name = str(helper_normalized(row["path"]))
        fact = row["identity"]
        need(name not in names and isinstance(row["role"],str) and row["role"]
             and set(fact) == {"bytes","sha256"} and type(fact["bytes"]) is int and fact["bytes"] >= 0
             and isinstance(fact["sha256"],str) and re.fullmatch("[0-9a-f]{64}",fact["sha256"]),
             "exact unique whole file identity and explicit diagnostic role")
        names.add(name)
        roles[row["role"]] = roles.get(row["role"],0)+1
        total += fact["bytes"]
    required = {"recovered/"+name for name in contract["required_export_files"]}
    base = "recovered/complete-members/"+contract["original_recovery_contract_data"]["companion_prefix"]
    required |= {base+name for name in ("report.json","processes/short32/process.json",
                                        "processes/short32/stdout.bin","processes/short32/stderr.bin")}
    need(required <= names and files and total > 0,
         "all full original recovery reports and complete outer child streams are exported")
    return dict(files=len(files),bytes=total,roles=roles,complete_paths=sorted(names),
        complete_required_paths=sorted(required),original_failure_reclassified=False,
        selected_files_summarized=False,selected_file_bytes_omitted=False)

def pack_payloads(output,requested,contract):
    files,parts,work = [],[],[]
    total,digest = 0,hashlib.sha256()
    limit = contract["max_report_bytes"]
    try:
        for name,role in sorted(requested.items()):
            path = output/helper_normalized(name)
            raw,before = read_source(path)
            start,cursor = total,0
            need(total+len(raw)<=contract["source_archive_directory"]["uncompressed_bytes"],
                 "all selected original file bytes are bounded by the authenticated complete source ZIP")
            while cursor<len(raw):
                index=total//limit
                need(index<contract["maximum_bundles"],"complete payload fits the two explicit64MiB bundles")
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

def prepare_payloads(args,contract,helper,retained,output,zip_path):
    token = os.environ.pop("GITHUB_TOKEN")
    metadata = official(contract,helper,token,output)
    zip_fact = helper.download(contract,token,zip_path)
    old = contract["original_recovery_contract_data"]
    original_run = helper.api_json(contract,"/actions/runs/"+str(old["run_id"]),token,
                                  output/"current-original-failed-run.json")
    need(original_run["id"] == old["run_id"] and original_run["head_sha"] == old["run_head"]
         and original_run["path"] == old["workflow_path"] and original_run["status"] == "completed"
         and original_run["conclusion"] == "failure", "the original actual native run remains failed")
    del token
    archive_proof = archive(zip_path,contract,output)
    need(archive_proof["member_count"]==contract["source_archive_directory"]["member_count"]
         and archive_proof["complete_uncompressed_bytes"]==contract["source_archive_directory"]["uncompressed_bytes"],
         "the full original ZIP directory equals its observed complete243-member byte budget")
    save(output/"complete-received-ZIP-readback.json",archive_proof)
    requested,scope = validate_recovery(contract,helper,retained,output,archive_proof)
    packed = pack_payloads(output,requested,contract)
    population = complete_payload_census(packed["files"],contract)
    source_bindings = source_recheck(retained,output)
    inventory = artifact_inventory(output)
    receiver_files = {"sources/"+path.relative_to(ROOT).as_posix() for path in retained}
    receiver_files |= {"source-run.json","source-jobs.json","source-artifact.json",
        "current-original-failed-run.json","complete-ZIP-central-directory.json",
        "complete-received-ZIP-readback.json"}
    receiver_files.update(row["member"] for row in packed["bundles"])
    need(set(inventory) == {"recovered/"+name for name in archive_proof["complete_retained_evidence"]}
             | receiver_files and len(receiver_files)+2 == contract["prepared_base_additional_files"]+len(packed["bundles"])
         and contract["prepared_additional_files"]==contract["prepared_base_additional_files"]+contract["maximum_bundles"]
         and contract["prepared_max_members"] == contract["max_members"]+contract["prepared_additional_files"]
         and len(inventory)+2 <= contract["prepared_max_members"],
         "the complete retained original evidence plus all declared source/index files and bounded whole bundles; no omitted payload")
    need(sum(row["bytes"] for row in inventory.values()) <= contract["max_total_uncompressed_bytes"],
         "complete preparation artifact within the unchanged512MiB data bound")
    manifest = dict(schema="heptatorch.explicit2492.complete-diagnostic-parts-manifest.v2",
        source_artifact=contract["artifact_id"],source_zip=zip_fact,source_run=contract["source_run"],
        source_job=contract["source_job"],source_head=contract["source_head"],
        complete_payload=packed,complete_artifact_payloads=inventory,
        expected_complete_population=population,whole_original_failure_scope=scope,
        original_failure_reclassified=False,failed_poststate_inferred=False,native_or_Torch_executed=False)
    manifest_raw = (json.dumps(manifest,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    (output/"payload-plan.json").write_bytes(manifest_raw)
    receipt = dict(schema="heptatorch.explicit2492.complete-diagnostic-preparation.v2",
        status="PASS_COMPLETE_RECOVERY_ARTIFACT_AND_ALL_ORIGINAL_DIAGNOSTIC_BYTES",
        official_source=metadata,whole_successful_recovery_ZIP=zip_fact,
        complete_recovery_archive_readback=archive_proof,whole_original_failure_scope=scope,
        current_original_failed_run=original_run,complete_manifest=identity(manifest_raw),
        complete_receiver_sources=source_bindings,original_failure_reclassified=False,
        failed_poststate_inferred=False,archived_source_executed=False,
        native_or_Torch_executed=False,original_boundary_suite_qualified=False)
    save(output/"readback.json",receipt)
    need(source_recheck(retained,output) == source_bindings,
         "all source bytes and physical states retained through complete preparation")
    with Path(os.environ["GITHUB_OUTPUT"]).open("a",encoding="utf-8") as stream:
        stream.write("matrix="+json.dumps(dict(include=[dict(part=row["index"]) for row in packed["parts"]]),
                     sort_keys=True,separators=(",",":"))+"\n")
        stream.write("manifest_sha256="+identity(manifest_raw)["sha256"]+"\n")
    for record in helper.binary_chunks("payload-plan.json",manifest_raw,"complete-original-diagnostic-parts-manifest"):
        print(json.dumps(record,sort_keys=True,separators=(",",":")),flush=True)
    print(json.dumps(dict(status="COMPLETE_ORIGINAL_DIAGNOSTIC_PARTS_MANIFEST",
        manifest_identity=identity(manifest_raw),part_count=packed["part_count"],
        whole_payload=packed["identity"],bundle_count=len(packed["bundles"])),sort_keys=True),flush=True)
    print(json.dumps(dict(status=receipt["status"],whole_successful_recovery_ZIP=zip_fact,
        whole_payload=packed["identity"],part_count=packed["part_count"],bundle_count=len(packed["bundles"]),complete_files=len(packed["files"]),
        original_failure_reclassified=False,native_or_Torch_executed=False),sort_keys=True),flush=True)

def prepared_official(args,contract,helper,token,output):
    run_id=int(os.environ["GITHUB_RUN_ID"])
    attempt=int(os.environ["GITHUB_RUN_ATTEMPT"])
    run=helper.api_json(contract,"/actions/runs/"+str(run_id),token,output/"prepared-run.json")
    first=helper.api_json(contract,"/actions/runs/"+str(run_id)+"/jobs?per_page=100&page=1",
                          token,output/"prepared-jobs-1.json")
    need(type(first["total_count"]) is int and 2<=first["total_count"]<=contract["maximum_parts"]+1,
         "entire prepare plus at-most128 complete part jobs")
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
         "one actually successful complete original diagnostic preparation")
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
    need(manifest["schema"] == "heptatorch.explicit2492.complete-diagnostic-parts-manifest.v2"
         and manifest["source_artifact"] == contract["artifact_id"] and manifest["source_zip"] == contract["zip"]
         and manifest["source_run"] == contract["source_run"] and manifest["source_job"] == contract["source_job"]
         and manifest["source_head"] == contract["source_head"]
         and preparation["schema"] == "heptatorch.explicit2492.complete-diagnostic-preparation.v2"
         and preparation["status"] == "PASS_COMPLETE_RECOVERY_ARTIFACT_AND_ALL_ORIGINAL_DIAGNOSTIC_BYTES"
         and preparation["complete_manifest"] == identity(manifest_raw)
         and preparation["whole_successful_recovery_ZIP"] == contract["zip"]
         and preparation["whole_original_failure_scope"] == manifest["whole_original_failure_scope"],
         "the entire prepared payload remains bound to the exact successful original recovery artifact")
    for value in (manifest,preparation):
        need(value["original_failure_reclassified"] is False and value["failed_poststate_inferred"] is False
             and value["native_or_Torch_executed"] is False, "whole original failed-run scope remains unchanged")
    need(preparation["archived_source_executed"] is False
         and preparation["original_boundary_suite_qualified"] is False,
         "read-only preparation never promotes original qualification")
    scope = manifest["whole_original_failure_scope"]
    old = contract["original_recovery_contract_data"]
    need(scope["original_run"] == old["run_id"] and scope["original_job"] == old["job_id"]
         and scope["original_head"] == old["run_head"] and scope["original_run_remains"] == "failure"
         and scope["original_ZIP"] == old["zip"] and scope["original_TAR"] == old["tar"]
         and scope["original_member_count"] == old["members"]
         and scope["complete_required_original_files"] == 15 and scope["complete_original_source_pins"] == 19
         and scope["original_full_archive_predicates_retained"] is True
         and scope["all_recorded_inner_and_outer_streams_retained"] is True
         and scope["original_failed_ZIP_and_TAR_physically_downloaded_again"] is False
         and scope["original_failure_reclassified"] is scope["compiler_cause_assumed"]
             is scope["diagnostic_text_summarized"] is scope["archived_source_executed"]
             is scope["native_or_Torch_executed"] is scope["qualification_promoted"] is False,
         "the entire original failed-run and original archive scope survives restoration")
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
    need(set(selected)=={"payload-plan.json","readback.json"}|{row["member"] for row in bundle["bundles"]},
         "exact complete present bundle population; no missing or additional bundle")
    raw=b"".join(rebuilt)
    need(identity(raw)==bundle["identity"] and len(raw)==offset
         and 0<len(raw)<=contract["source_archive_directory"]["uncompressed_bytes"]
         and preparation["complete_recovery_archive_readback"]["member_count"]
             ==contract["source_archive_directory"]["member_count"]
         and preparation["complete_recovery_archive_readback"]["complete_uncompressed_bytes"]
             ==contract["source_archive_directory"]["uncompressed_bytes"],
         "every original diagnostic byte retained under the authenticated full source ZIP extent")
    need(complete_payload_census(bundle["files"],contract)==manifest["expected_complete_population"],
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
    row=parts[args.index]
    selected_bundle=bundle["bundles"][row["bundle_index"]]
    part=raw[row["offset"]:row["offset"]+row["bytes"]]
    need(identity(part)==dict(bytes=row["bytes"],sha256=row["sha256"]),
         "the selected whole interval has exactly its reconstructed original bytes")
    member="payload-bytes.bin.part-"+str(args.index).zfill(3)
    (output/member).write_bytes(part)
    (output/"payload-plan.json").write_bytes(manifest_raw)
    source_bindings = source_recheck(retained,output)
    receipt = dict(schema="heptatorch.explicit2492.complete-diagnostic-part-readback.v2",
        status="PASS_COMPLETE_PREPARATION_ARCHIVE_AND_ORIGINAL_PAYLOAD_PART",
        official_preparation=metadata,whole_preparation_ZIP=zip_fact,
        complete_preparation_archive_readback=archive_proof,complete_manifest_identity=identity(manifest_raw),
        whole_payload=bundle["identity"],index=args.index,part=row,
        complete_bundles=[{key:value for key,value in item.items() if key!="parts"} for item in bundle["bundles"]],
        complete_receiver_sources=source_bindings,
        original_failure_reclassified=False,failed_poststate_inferred=False,
        archived_source_executed=False,native_or_Torch_executed=False,original_boundary_suite_qualified=False)
    save(output/"readback.json",receipt)
    need(source_recheck(retained,output) == source_bindings, "complete part receiver source custody through EOF")
    for record in helper.binary_chunks(member,part,"complete-original-child-diagnostic-byte-interval"):
        record.update(whole_payload_identity=bundle["identity"],manifest_identity=identity(manifest_raw),
            part_index=args.index,part_count=len(parts),part_offset=row["offset"],part_identity=identity(part),
            bundle_index=row["bundle_index"],bundle_count=len(bundle["bundles"]),
            bundle_member=selected_bundle["member"],bundle_identity=selected_bundle["identity"],
            bundle_part_index=row["bundle_part_index"],bundle_offset=row["bundle_offset"])
        print(json.dumps(record,sort_keys=True,separators=(",",":")),flush=True)
    print(json.dumps(dict(status=receipt["status"],index=args.index,part=row,
        whole_payload=bundle["identity"],manifest_identity=identity(manifest_raw),
        bundle_count=len(bundle["bundles"]),complete_files=len(bundle["files"]),
        original_failure_reclassified=False,native_or_Torch_executed=False),sort_keys=True),flush=True)

def prepared_archive(zip_path,contract):
    selected_names = {"payload-plan.json","readback.json"} | set(contract["bundle_members"])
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
        need({"payload-plan.json","readback.json",contract["bundle_members"][0]}<=set(selected)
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
        save(output/"receiver-failure.json",dict(status="FAIL_COMPLETE_ORIGINAL_COMPANION_DIAGNOSTIC_READBACK",
            traceback=traceback.format_exc(),native_or_Torch_executed=False,
            original_failure_reclassified=False,failed_poststate_inferred=False))
        raise

if __name__ == "__main__":
    raise SystemExit(main())
