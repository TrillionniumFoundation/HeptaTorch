#!/usr/bin/env python3
"""Authenticate the exact original case12 archive; retain full cold validation and relay complete critical reports, admitted HIA source and ELF bytes without archived-code execution."""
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
CONTRACT_ID = {"bytes":328045,"sha256":"1d705b243d3c00bd62e34811e6086a0d8b030e4737dbbf43f1a0f6dd84451bb6"}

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
    need(contract["schema"] == "heptatorch.typed-main2877.case12-critical-report-parts.v1"
         and contract["repository"] == os.environ["GITHUB_REPOSITORY"]
         and contract["part_bytes"] == 1048576, "fixed complete typed2877 cold report scope")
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
    spec = importlib.util.spec_from_file_location("typed2877_fixed_original_archive_reader",helper_path)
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
         and job["status"] == "completed" and job["conclusion"] == "success"
         and job["head_sha"] == contract["source_head"] and job["name"] == contract["expected_source_job_name"]
         and [{key:row[key] for key in ("number","name","status","conclusion")} for row in job["steps"]]
             == contract["expected_source_steps"],
         "the exact successful complete report reader job")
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

def archive(zip_path,contract,helper,output):
    """Read the exact four-member successful cold ZIP; stream its entire TAR separately."""
    expected = set(contract["original_zip_members"])
    selected,records,names = {},[],set()
    with zipfile.ZipFile(zip_path,"r") as source:
        infos = source.infolist()
        need(len(infos) == len(expected) == 4, "exact original cold archive has four whole ZIP members")
        for info in infos:
            name = str(helper_normalized(info.filename))
            need(info.filename == info.orig_filename and name in expected and name not in names
                 and not info.is_dir() and not (info.flag_bits & 1)
                 and info.compress_type in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED),
                 "all exact original ordinary unencrypted ZIP member names")
            names.add(name)
            mode = info.external_attr >> 16
            need(stat.S_IFMT(mode) in (0,stat.S_IFREG), "no symlink or special original ZIP entry")
            limit = contract["max_tar_bytes"] if name == "native-evidence.tar" else contract["max_member_bytes"]
            need(type(info.file_size) is int and 0 < info.file_size <= limit, "whole declared ZIP extent")
            record = dict(name=name,bytes=info.file_size,compressed_bytes=info.compress_size,
                CRC=info.CRC,flags=info.flag_bits,compression=info.compress_type,
                external_attr=info.external_attr,create_system=info.create_system,
                timestamp=list(info.date_time),header_offset=info.header_offset,
                extra=identity(info.extra),comment=identity(info.comment))
            if name != "native-evidence.tar":
                with source.open(info,"r") as stream:
                    raw = stream.read(limit+1)
                    need(len(raw) == info.file_size and stream.read(1) == b"",
                         "every whole original ZIP metadata file through CRC and EOF")
                selected[name] = raw
                record.update(identity=identity(raw),complete_EOF_and_CRC=True)
                path = output/"original-archive"/name
                path.parent.mkdir(parents=True,exist_ok=True)
                with path.open("xb") as stream:
                    stream.write(raw)
            records.append(record)
        need(names == expected and set(selected) == expected-{"native-evidence.tar"},
             "all original ZIP entries accounted for without selection by result")
        comment = identity(source.comment)
    manifest = helper.parse_json(selected["manifest.json"])
    need(set(manifest["source_roots"]) == {"cold","workspace","session","reference"},
         "exact four original cold, workspace, first-session and reference archive roots")
    roots = {name:PurePosixPath(value) for name,value in manifest["source_roots"].items()}
    need(all(path.is_absolute() and str(path) == manifest["source_roots"][name]
             and all(part not in (".","..") for part in path.parts) for name,path in roots.items())
         and roots["cold"].name == "hia-scoped-main-typed-triangle-cold"
         and roots["session"].name == "hia-scoped-main-typed-triangle-case12"
         and roots["reference"].name == "hia-scoped-main-typed-triangle-case12-reference"
         and all(left != right and left not in right.parents and right not in left.parents
                 for index,left in enumerate(roots.values()) for right in list(roots.values())[index+1:]),
         "distinct normalized actual original roots; no guessed restoration path")
    tar_fact = dict(bytes=manifest["archive"]["size"],sha256=manifest["archive"]["sha256"])
    need(type(tar_fact["bytes"]) is int and 0 < tar_fact["bytes"] <= contract["max_tar_bytes"]
         and re.fullmatch(r"[0-9a-f]{64}",tar_fact["sha256"])
         and next(row for row in records if row["name"]=="native-evidence.tar")["bytes"] == tar_fact["bytes"],
         "whole original TAR extent and digest are inside the independently pinned complete ZIP")
    checksums = (tar_fact["sha256"]+"  native-evidence.tar\n"
                 +identity(selected["manifest.json"])["sha256"]+"  manifest.json\n").encode("ascii")
    need(selected["SHA256SUMS"] == checksums, "entire exact original checksum file")
    member_contract = dict(source_roots=contract["source_roots"],tar_sha256=tar_fact["sha256"],
        members=len(manifest["members"]),source_pins={
            "workspace/"+path:fact for path,fact in contract["archived_source_pins"].items()},
        required_suffixes=[])
    members = helper.member_table(manifest,member_contract)
    return selected,manifest,members,dict(members=records,member_count=4,comment=comment,
        complete_uncompressed_bytes=sum(row["bytes"] for row in records),TAR=tar_fact,
        all_ZIP_metadata_read_through_EOF_and_CRC=True,complete_TAR_read_pending=True,
        original_TAR_identity_origin="complete manifest inside the fixed authenticated ZIP",
        archived_source_executed=False)

def original_path(name,manifest):
    parts = helper_normalized(name).parts
    need(len(parts)>1 and parts[0] in manifest["source_roots"], "exact original member root")
    return str(PurePosixPath(manifest["source_roots"][parts[0]]).joinpath(*parts[1:]))

def original_member(path,manifest):
    need(type(path) is str and PurePosixPath(path).is_absolute()
         and str(PurePosixPath(path)) == path and ".." not in PurePosixPath(path).parts,
         "canonical original absolute input path")
    matches = []
    for label,root in manifest["source_roots"].items():
        parent = PurePosixPath(root)
        candidate = PurePosixPath(path)
        if parent in candidate.parents:
            matches.append(str(PurePosixPath(label)/candidate.relative_to(parent)))
    need(len(matches)==1,"every original absolute input maps to exactly one original archive root")
    return matches[0]

def member_identity(name,members):
    need(name in members and members[name]["kind"] == "file", "every required complete original file: "+name)
    return dict(bytes=members[name]["size"],sha256=members[name]["sha256"])

def select_payloads(members,contract):
    requested = {}
    def add(name,role):
        helper_normalized(name)
        member_identity(name,members)
        if name in requested:
            need(requested[name] == role, "one explicit role per complete original selected file")
        requested[name] = role
    for name in contract["required_reports"]:
        add(name,"whole-original-build-report")
    for directory in contract["outer_process_directories"]:
        for suffix in ("stdout","stderr"):
            add(directory+"/runner."+suffix,"whole-original-outer-process-stream")
    for side in ("a","b"):
        prefix = "cold/native-pair/"+side+"/native/"
        all_native = [name for name,row in members.items() if name.startswith(prefix) and row["kind"]=="file"]
        need(all_native, "entire actual native compiler output directory")
        for name in all_native:
            if name not in requested:
                add(name,"whole-original-inner-process-or-native-file")
        for leaf in ("manifest.json",):
            add("cold/native-pair/"+side+"/source/"+leaf,"whole-original-source-partition-file")
    for name in contract["native_members"][2:]:
        add(name,"whole-original-compiler-or-linker-ELF")
    for name in ("toolchain","linker32","linker16"):
        add("cold/custody/"+name+"/build.json","whole-original-tool-input-custody-report")
    for name,role in contract["additional_complete_members"].items():
        add(name,role)
    need(len(requested) <= contract["maximum_selected_files"],
         "original384 retained-file bound plus all26 explicitly required complete case12 files; no truncation")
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
    binaries = {}
    for name in contract["native_members"]:
        row = members[name]
        need(row["kind"]=="file" and "hardlink_to" not in row, "five complete independent native originals")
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
        selected_native_binaries=binaries,missing_selected_native_paths=[],
        all_declared_member_payloads_and_modes_verified=True,
        selected_native_original_bytes_hashes_modes_and_extents_equal=True,
        single_sequential_archive_readback_pass=True,files_extracted=False,
        archived_producer_code_executed=False,compiler_executed=False,native_executed=False,
        actual_Torch_executed=False,earlier_failure_conclusions_changed=False,
        runtime_qualified=False,full_pytorch_rewrite_complete=False)
    need(actual == expected, "all21 fields of the complete original archive readback, not its five-field stdout projection")
    return dict(whole_original_receipt=identity(raw),complete_fields=len(actual),
        original_physical_checks_retained_without_recreating_original_files=True,
        original_stdout_projection_independently_observed=False,
        complete_original_receipt=actual)

def validate_reports(output,selected,manifest,members,contract):
    """Inspect complete authenticated reports without importing any archived producer."""
    cold = contract["original_cold_contract"]
    def raw(name):
        return read_source(output/"original-files"/helper_normalized(name),member_identity(name,members))[0]
    def document(name):
        return parse_json(raw(name))
    def fact(name):
        return member_identity(name,members)
    def input_fact(path,expected,with_mode=False):
        name = original_member(path,manifest)
        need(set(expected) == ({"bytes","sha256","mode"} if with_mode else {"bytes","sha256"})
             and fact(name) == {key:expected[key] for key in ("bytes","sha256")},
             "whole actual original input identity and exact fields")
        if with_mode:
            need(type(expected["mode"]) is int and expected["mode"] == int(members[name]["mode"],8),
                 "exact actual original input POSIX mode")
        return name
    def physical(name,value):
        need(set(value)=={"bytes","sha256","mode","stat"}
             and {key:value[key] for key in ("bytes","sha256")}==fact(name)
             and type(value["mode"]) is int and value["mode"]==int(members[name]["mode"],8),
             "complete original physical receipt retains exact identity and mode")
        row=value["stat"]
        need(set(row)=={"st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"}
             and all(type(x) is int for x in row.values())
             and row["st_size"]==value["bytes"] and stat.S_ISREG(row["st_mode"])
             and stat.S_IMODE(row["st_mode"])==value["mode"],
             "whole original stat witness, never a fabricated restored-file stat")
    def outer(directory,receipt):
        need(document(directory+"/runner.json")==receipt and receipt["started"] is True
             and receipt["exit_code"]==0 and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
             and not receipt.get("timed_out",False) and receipt["forced_cleanup"] is False
             and receipt["cleanup_errors"]==[] and receipt["running_descendants_after_cleanup"]==[]
             and "execution_error" not in receipt and receipt["timeout_seconds"]==1800,
             "complete original successful outer receipt and unchanged1800-second budget")
        for suffix in ("stdout","stderr"):
            need(identity(raw(directory+"/runner."+suffix))==dict(
                 bytes=receipt[suffix+"_bytes"],sha256=receipt[suffix+"_sha256"]),
                 "whole original outer stdout/stderr EOF identities")
        need(receipt["stderr_bytes"]==0, "original successful outer stderr is empty")
    def command(receipt,tail):
        argv=receipt["argv"]
        need(type(argv) is list and len(argv)==len(tail)+4 and PurePosixPath(argv[0]).is_absolute()
             and PurePosixPath(argv[0]).name=="python3.12"
             and argv[1:4]==["-I","-S","-B"] and argv[4:]==tail,
             "complete original actual argv, including every path and argument")
    reports={name:document(name) for name in contract["required_reports"]}
    admission=reports["cold/admission/result.json"]
    native=reports["cold/native-pair/result.json"]
    custody=reports["cold/custody/result.json"]
    phases=(("source",admission,"PASS_COMPLETE_TYPED_MAIN2877_SOURCE_READBACK_ONLY"),
            ("native",native,"PASS_EXACT_TYPED_MAIN2877_DOUBLE_COLD_BUILD_ONLY"),
            ("custody",custody,"PASS_ATTEMPTED_TOOLCHAIN_INPUT_CUSTODY"))
    expected_fixed=dict(cold["fixed_inputs"])
    for name in ("cold.py","source-contract.json","source-edits.json"):
        path="tools/current_runtime/scoped_main_typed_triangle_cold_v1/"+name
        expected_fixed[path]=contract["archived_source_pins"][path]
    for phase,value,status in phases:
        need(value["schema"]=="heptatorch.scoped-main-typed-triangle.double-cold.v1"
             and value["phase"]==phase and value["status"]==status
             and value["all_fixed_inputs_unchanged"] is True
             and all(value[key] is False for key in
                     ("application_executed","Torch_executed","runtime_qualified","full_pytorch_rewrite_complete"))
             and set(value["complete_fixed_inputs"])==set(expected_fixed),
             "whole original source/native/custody report scope and exact fixed-input census")
        for path,expected in expected_fixed.items():
            name="workspace/"+path
            need(fact(name)==expected,"every original complete fixed-source identity")
            physical(name,value["complete_fixed_inputs"][path])
    need(admission["complete_fixed_inputs"]==native["complete_fixed_inputs"]==custody["complete_fixed_inputs"],
         "every complete original same-filesystem source receipt remains identical across all three phases")
    checked=reports["cold/admission/source-check.json"]
    proof=reports["cold/admission/composed/source-admission.json"]
    additions={"input_paths","complete_source_copies","complete_candidate_path","producer",
               "complete_partition_manifest","complete_partition_files"}
    need(additions<=set(proof)
         and {key:value for key,value in proof.items() if key not in additions}==checked["complete_source_admission"],
         "entire actual checker and constructor proof equal after exactly the six declared CLI additions")
    need(checked["schema"]==cold["checker_result"]["schema"]
         and checked["status"]==cold["checker_result"]["status"]
         and checked["profile"]=="scoped-main-typed-triangle-source-only"
         and checked["functions"]==proof["functions"]==2877
         and proof["schema"]=="heptatorch.scoped-main-typed-triangle.source-admission.v1"
         and proof["status"]=="PASS_COMPLETE_TYPED_SUCCESSOR_SOURCE_STRUCTURE_ONLY"
         and proof["profile"]==checked["profile"]
         and proof["source"]==checked["source"]==cold["candidate"]
         and proof["parent_source"]==checked["parent_source"]==cold["parent_candidate"]
         and proof["original_source"]==checked["original_source"]==cold["fixed_inputs"][cold["source"]]
         and proof["donor_source"]==checked["donor_source"]==cold["fixed_inputs"][cold["donor"]]
         and proof["candidate_functional_status"]==cold["candidate_functional_status"],
         "whole actual typed2877 source identities and unpromoted functional status")
    for value in (checked,proof):
        need(value["source_only"] is True and value["public_qualification"]=="HOLD"
             and all(value[key] is False for key in
                 ("compiler_executed","native_executed","runtime_qualified",
                  "functional_models_complete","functional_qualification")),
             "source admission remains source-only within actual cold qualification")
    need(checked["old_numerical_qualification_transferred"] is False
         and checked["full_pytorch_rewrite_complete"] is False
         and proof["old_runtime_qualification_transferred"] is False
         and proof["native_stack_or_object_limits_qualified"] is False
         and checked["entire_original_parent_source_gate_executed"] is True
         and checked["entire_original_parent_constructor_proof_equal"] is True,
         "whole original historical scope predicates")
    parent=checked["complete_parent_source_gate"]
    need(parent==proof["complete_parent_source_gate"]
         and parent["source"]==cold["parent_candidate"] and parent["functions"]==2817
         and parent["schema"]=="heptatorch.scoped-common2778-coexist225.source-check.v1"
         and parent["status"]=="PASS_COMPLETE_MAIN2778_UA225_SOURCE_GATE_ONLY"
         and checked["complete_parent_constructor_admission"]==parent["complete_source_admission"]
         and checked["complete_parent_source_and_workflow_inverses"]==proof["complete_parent_source_and_workflow_inverses"]
         and proof["complete_partition"]["original"]==parent["complete_source_admission"]["complete_partition"]["current"],
         "entire original parent source proof remains present and equal")
    path_inputs={key:original_path("workspace/"+cold[key],manifest) for key in ("source","donor")}
    input_paths=dict(main=path_inputs["source"],donor=path_inputs["donor"])
    expected_checker={original_path("workspace/"+path,manifest):value for path,value in cold["checker_inputs"].items()}
    need(checked["input_paths"]==proof["input_paths"]==input_paths
         and checked["complete_inputs"]==proof["inputs"]==expected_checker
         and checked["actual_checker"]==dict(path=original_path("workspace/"+cold["checker"],manifest),
                                            source=cold["fixed_inputs"][cold["checker"]]),
         "all75 actual checker/constructor input paths, exact fields and source identities")
    for path,value in expected_checker.items():
        input_fact(path,value)
    code_rows=checked["complete_actual_module_code"]
    for key in ("composer","checker"):
        path=original_path("workspace/"+cold[key],manifest)
        rows=[row for row in code_rows if row["path"]==path]
        need(len(rows)==1 and rows[0]["source"]==cold["fixed_inputs"][cold[key]],
             "exact whole actual current module source in the retained CodeType census")
        if key=="composer":
            need(rows[0]==proof["actual_module_code"], "whole producer CodeType receipt equal")
    need(all(row["every_complete_actual_code_object_equal"] is True for row in code_rows),
         "all original full CodeType comparisons are retained, not recreated here")
    need(proof["complete_candidate_path"]=="aggregate.hepta"
         and proof["complete_source_copies"]==cold["composer_outputs"]
         and proof["producer"]==cold["composer_producers"],"exact whole constructor outputs")
    for name,value in cold["composer_outputs"].items():
        need(fact("cold/admission/composed/"+name)==value,"entire admitted aggregate copy")
    for name,value in cold["composer_producers"].items():
        need(fact("cold/admission/composed/producer/"+name)==value
             and fact("workspace/"+str(PurePosixPath(cold["composer"]).parent/name))==value,
             "entire archived actual producer equals its declared committed source")
    partition=proof["complete_partition"]["current"]
    need(partition["source"]==cold["candidate"] and partition["functions"]==2877
         and partition["total_units"]==len(partition["units"])==55
         and partition["original_limits"]==cold["source_partition_limits"]
         and partition["original_group_limits"]==dict(instructions=3600,blocks=1000,functions=65)
         and partition["compiler_executed"] is False and partition["objects_produced"] is False
         and partition["runtime_qualified"] is False,
         "whole55-unit source partition and every original source limit")
    independent=checked["complete_independent_source_checks"]
    need(independent["complete_typed_SSA"]==proof["complete_typed_SSA"]
         and independent["complete_current_call_graph"]==proof["complete_current_call_graph"]
         and independent["complete_partition"]==partition,
         "whole independently produced source checks remain exact")
    source_rows=admission["supervised_processes"]
    need(len(source_rows)==2 and [row["phase"] for row in source_rows]==["source-check","compose"],
         "both complete original source supervisor entries")
    for row,key in zip(source_rows,("checker","composer")):
        directory="cold/admission/processes/"+row["phase"]
        need(set(row)=={"phase","receipt"},"exact source process record fields")
        outer(directory,row["receipt"])
        destination="cold/admission/"+("source-check.json" if key=="checker" else "composed")
        command(row["receipt"],[original_path("workspace/"+cold[key],manifest),"--main",input_paths["main"],
            "--donor",input_paths["donor"],"--output",original_path(destination,manifest)])
    source_binding=native["complete_source_phase"]["binding"]
    need(native["complete_source_phase"]==dict(report=fact("cold/admission/result.json"),
             binding=source_binding,supervised_processes=source_rows)
         and all(admission[key]==value for key,value in source_binding.items())
         and source_binding["complete_source_check"]==fact("cold/admission/source-check.json")
         and source_binding["complete_source_admission"]==fact("cold/admission/composed/source-admission.json"),
         "entire original source phase and generated-file binding preserved")
    expected_generated={"composed/"+name for name in cold["composer_outputs"]}
    expected_generated.update("composed/producer/"+name for name in cold["composer_producers"])
    expected_generated.update(("source-check.json","composed/source-admission.json",
                               "composed/source/manifest.json","composed/source/runtime.hepta"))
    expected_generated.update("composed/source/units/"+row["name"]+".hepta" for row in partition["units"])
    need(set(source_binding)=={"complete_source_check","complete_source_admission","complete_generated_source_files"}
         and set(source_binding["complete_generated_source_files"])==expected_generated,
         "entire exact source binding, all67 original generated physical files")
    need(proof["complete_partition_manifest"]==dict(path="source/manifest.json",
             **fact("cold/admission/composed/source/manifest.json"))
         and fact("cold/admission/composed/source/runtime.hepta")==cold["candidate"],
         "whole actual CLI partition manifest/runtime identities")
    expected_cli_files=[]
    for row in partition["units"]:
        path="source/units/"+row["name"]+".hepta"
        need(fact("cold/admission/composed/"+path)==row["source"],"all55 constructor-exported full source units")
        expected_cli_files.append(dict(path=path,**row["source"]))
    need(proof["complete_partition_files"]==expected_cli_files,
         "complete ordered constructor CLI source-file population")
    for name,value in source_binding["complete_generated_source_files"].items():
        physical("cold/admission/"+name,value)
    builds={}
    required_inner={}
    for side in ("a","b"):
        prefix="cold/native-pair/"+side+"/native/"
        report=reports[prefix+"build.json"]
        builds[side]=report
        need(report["status"]=="PASS_NATIVE_BUILD_ONLY"
             and report["functions"]==report["complete_core_bodies_matched"]==2877
             and report["units_planned"]==len(report["units"])==55
             and report["profile"]==cold["partition_name"]
             and report["compiler_sha256"]==cold["compiler"]["sha256"]
             and report["linker_sha256"]==cold["linker"]["sha256"]
             and report["source_sha256"]==cold["candidate"]["sha256"]
             and report["limits"]==cold["limits"] and report["link_exit"]==0
             and report["objects_reused"] is False and report["all_inputs_unchanged"] is True
             and all(report[key] is False for key in
                 ("result_executable_executed","runtime_qualified","torch_executed","full_pytorch_rewrite_complete")),
             "each entire actual55-unit native build report and unchanged native limits")
        need(report["stack"]["maximum_path_bytes"]<=cold["limits"]["stack_path_bytes"]==8384512
             and cold["limits"]["stack_reserve_bytes"]==4096 and cold["limits"]["stack_bytes"]==8388608,
             "original complete stack path and reserve remain unchanged")
        image=raw(prefix+"heptatorch")
        need(identity(image)==dict(bytes=report["native_bytes"],sha256=report["native_sha256"])
             and len(image)>=64 and image[:6]==b"\x7fELF\x02\x01"
             and int.from_bytes(image[16:18],"little")==2 and int.from_bytes(image[18:20],"little")==62
             and len(image)<=cold["limits"]["image_bytes"],
             "entire actual native ELF retained without execution")
        units=report["units"]
        names=[row["name"] for row in units]
        need(len(set(names))==55 and all(re.fullmatch(r"[A-Za-z0-9_]+",name) for name in names)
             and [row["name"] for row in report["processes"]]==names+["link"],
             "all55 original compile children and linker once, in full original order")
        for row in units:
            name=row["name"]
            unit_raw,object_raw=raw(prefix+name+".hepta"),raw(prefix+name+".o")
            need(len(unit_raw)<=cold["limits"]["source_bytes"]
                 and 64<=len(object_raw)<=cold["limits"]["object_bytes"]
                 and object_raw[:6]==b"\x7fELF\x02\x01"
                 and int.from_bytes(object_raw[16:18],"little")==1
                 and int.from_bytes(object_raw[18:20],"little")==62
                 and identity(unit_raw)["sha256"]==row["source_sha256"]
                 and identity(object_raw)==dict(bytes=row["object_bytes"],sha256=row["object_sha256"])
                 and row["compiler_exit"]==0 and row["compiler_stderr_bytes"]==0,
                 "every entire unit input and actual compiler stdout object")
        for row in report["processes"]:
            name=row["name"]
            paths=dict(input=prefix+("link.request.bin" if name=="link" else name+".hepta"),
                       stdout=prefix+("heptatorch" if name=="link" else name+".o"),
                       stderr=prefix+name+".stderr")
            need(row["started"] is True and row["exit_code"]==0 and row["stdout_EOF"] is True
                 and row["stderr_EOF"] is True and not row.get("timed_out",False),
                 "every actual compiler/linker completed with both original EOFs")
            for field,path in paths.items():
                expected=dict(bytes=row[field+"_bytes"],sha256=row[field+"_sha256"])
                need(identity(raw(path))==expected,"entire actual native stdin/stdout/stderr payload")
                required_inner[path]=expected
            if name=="link":
                need(row["input_bytes"]<=cold["limits"]["link_bytes"],
                     "whole original linker request remains within32MiB")
            need(row["stderr_bytes"]==0,"complete original successful native stderr")
        for path,expected in report["inputs"].items():
            input_fact(path,expected)
        for tool,expected in (("stack-module-compiler",cold["compiler"]),("stack-linker-session",cold["linker"])):
            name=prefix+"toolchain/"+tool
            need(identity(raw(name))==expected and int(members[name]["mode"],8)==0o500,
                 "both actual immutable tool snapshots retained in each native output")
        source_prefix="cold/native-pair/"+side+"/source/"
        actual_partition=reports[source_prefix+"partition.json"]
        actual_manifest=parse_json(raw(source_prefix+"manifest.json"))
        need(actual_manifest==partition["complete_manifest"]
             and fact(source_prefix+"runtime.hepta")==cold["candidate"]
             and actual_partition["schema"]=="heptatorch.complete-runtime-partition.v1"
             and actual_partition["status"]=="SOURCE_CHECKED_NATIVE_NOT_RUN"
             and actual_partition["compiler_executed"] is False and actual_partition["runtime_executed"] is False
             and actual_partition["original_unit_pins_reproduced"] is False
             and actual_partition["manifest_sha256"]==fact(source_prefix+"manifest.json")["sha256"]
             and report["manifest_sha256"]==fact(source_prefix+"manifest.json")["sha256"]
             and all(actual_partition[key]==report[key]==value
                     for key,value in partition["complete_original_source_check"].items()),
             "whole actual source partition and native compiler admission match complete source proof")
        for path,sha in actual_partition["inputs"].items():
            need(fact(original_member(path,manifest))["sha256"]==sha,"complete original partition input")
        expected_partition_inputs={
            original_path("workspace/tools/current_runtime/integrated_is_set_to1317_v1/"+name,manifest)
            for name in ("partition_portable.py","build_portable.py","rng03.hepta","owners.hepta")}
        expected_partition_inputs.add(original_path("cold/admission/composed/aggregate.hepta",manifest))
        need(set(actual_partition["inputs"])==expected_partition_inputs,
             "exact complete five original partition input paths")
        for entry,row in zip(actual_manifest["units"],partition["units"]):
            need(entry["name"]==row["name"] and entry["path"]=="units/"+row["name"]+".hepta"
                 and entry["sha256"]==row["source"]["sha256"]
                 and fact(source_prefix+entry["path"])==row["source"],
                 "all actual complete partition unit identities")
        need(set(native["complete_partition_files"][side])==
             {"runtime.hepta","manifest.json","partition.json"}|
             {entry["path"] for entry in actual_manifest["units"]},
             "all58 complete original physical source partition files")
        for name,value in native["complete_partition_files"][side].items():
            physical(source_prefix+name,value)
        physical(prefix+"heptatorch",native["physical_build_files"][side]["executable"])
        need(set(native["physical_build_files"][side]["objects"])==set(names),"entire55-object physical census")
        for name,value in native["physical_build_files"][side]["objects"].items():
            physical(prefix+name+".o",value)
    need(len(required_inner)==336 and sum(len(value["processes"]) for value in builds.values())==112,
         "all112 complete inner processes and their336 distinct whole input/output stream files")
    deterministic=("units","source_sha256","functions","blocks","instructions","units_planned",
        "complete_core_bodies_matched","global_exports","module_dependencies","limits",
        "native_sha256","native_bytes","stack","linker_image16_derivation")
    need(all(builds["a"][key]==builds["b"][key] for key in deterministic),
         "every original deterministic full build field remains equal")
    left,right=builds["a"],builds["b"]
    names=["heptatorch","runtime.hepta","manifest.json","link.request.bin"]
    names += [row["name"]+suffix for row in left["units"] for suffix in (".hepta",".o")]
    compared=[]
    for name in names:
        a,b=["cold/native-pair/"+side+"/native/"+name for side in ("a","b")]
        need(raw(a)==raw(b),"new full archived-byte comparison of every original cold pair")
        compared.append(dict(path=name,identity=fact(a),distinct_inodes=True))
    need(native["complete_compared_files"]==compared and len(compared)==114,
         "entire original114-file independent-cold comparison receipt preserved")
    pa,pb=[native["physical_build_files"][side]["executable"]["stat"] for side in ("a","b")]
    need((pa["st_dev"],pa["st_ino"])!=(pb["st_dev"],pb["st_ino"]),
         "original actual two-produced-ELF physical witnesses are distinct")
    need(native["native"]==fact("cold/native-pair/a/native/heptatorch")==fact("cold/native-pair/b/native/heptatorch")
         and native["source"]==cold["candidate"] and native["functions"]==2877
         and native["units_per_cold"]==55 and native["independently_produced_objects"]==110
         and native["application_compiler_linker_children"]==112
         and native["stack"]==left["stack"] and native["native_tools_executed"] is True
         and native["original_build_reports"]=={side:fact("cold/native-pair/"+side+"/native/build.json")
                                               for side in ("a","b")},
         "complete actual doublecold outcome and both dynamic ELF identities")
    rows=native["supervised_processes"]
    need(len(rows)==4 and [(row["side"],row["phase"]) for row in rows]
         ==[(side,phase) for side in ("a","b") for phase in ("partition","native")],
         "all four original independent native-pair outer processes")
    for row in rows:
        need(set(row)=={"side","phase","receipt"},"exact original native-pair process fields")
        side,phase=row["side"],row["phase"]
        outer("cold/native-pair/processes/"+side+"-"+phase,row["receipt"])
        source="cold/native-pair/"+side+"/source"
        native_dir="cold/native-pair/"+side+"/native"
        if phase=="partition":
            tail=[original_path("workspace/tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py",manifest),
                  "--runtime",original_path("cold/admission/composed/aggregate.hepta",manifest),
                  "--rng",original_path("workspace/tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta",manifest),
                  "--owners",original_path("workspace/tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta",manifest),
                  "--name",cold["partition_name"],"--prefix",cold["partition_prefix"],
                  "--output",original_path(source,manifest)]
        else:
            tail=[original_path("workspace/tools/current_runtime/linker_image16_v1/portable.py",manifest),
                  "--manifest",original_path(source+"/manifest.json",manifest),
                  "--source-root",original_path(source,manifest),
                  "--compiler",original_path(contract["native_members"][2],manifest),
                  "--linker",original_path(contract["native_members"][4],manifest),
                  "--output",original_path(native_dir,manifest)]
        command(row["receipt"],tail)
    statuses={"toolchain":"PASS_NATIVE_TOOLCHAIN_BUILD_ONLY","linker32":"PASS_NATIVE_INPUT32_LINKER_BUILD_ONLY",
              "linker16":"PASS_NATIVE_IMAGE16_LINKER_BUILD_ONLY"}
    need(custody["missing_original_reports"]==[] and set(custody["original_reports"])==set(statuses)
         and custody["earlier_failure_conclusions_changed"] is False
         and custody["qualification"]=="transport-only","all original toolchain custody reports present")
    for name,status in statuses.items():
        original=reports["cold/"+name+"/build.json"]
        copied=document("cold/custody/"+name+"/build.json")
        need(original["status"]==status and original["all_inputs_unchanged"] is True
             and set(copied)==set(original)|{"complete_input_snapshots"}
             and all(copied[key]==value for key,value in original.items() if key!="complete_input_snapshots")
             and set(copied["complete_input_snapshots"])==set(original["inputs"]),
             "whole unchanged native-tool build report with only its complete input snapshot addition")
        for path,value in original["inputs"].items():
            need(type(path) is str and PurePosixPath(path).is_absolute()
                 and str(PurePosixPath(path))==path and ".." not in PurePosixPath(path).parts,
                 "complete canonical original absolute tool input path, including external system inputs")
            need(type(value) is dict and set(value)=={"bytes","sha256","mode"}
                 and type(value["bytes"]) is int and value["bytes"]>=0
                 and type(value["sha256"]) is str and re.fullmatch(r"[0-9a-f]{64}",value["sha256"])
                 and type(value["mode"]) is int and 0<=value["mode"]<=0o7777,
                 "complete original tool input identity and source POSIX mode, never a restored-host path")
            declared=copied["complete_input_snapshots"][path]
            relative="input-snapshots/"+value["sha256"]+".bin"
            need(type(declared) is dict and set(declared)=={"path","bytes","sha256","mode"}
                 and all(type(declared[key]) is type(value[key]) for key in ("bytes","sha256","mode"))
                 and declared==dict(path=relative,**value),
                 "every complete source input is exactly preserved in its canonical whole snapshot record")
            snapshot="cold/custody/"+name+"/"+relative
            need(fact(snapshot)==dict(bytes=value["bytes"],sha256=value["sha256"])
                 and int(members[snapshot]["mode"],8)==0o400,
                 "entire actual readonly tool input snapshot inside the full TAR")
            candidate=PurePosixPath(path)
            roots=[PurePosixPath(root) for root in manifest["source_roots"].values()
                   if candidate==PurePosixPath(root) or PurePosixPath(root) in candidate.parents]
            need(len(roots)<=1,"each original input is inside at most one authenticated archive root")
            if roots:
                input_fact(path,value,with_mode=True)
        need(custody["original_reports"][name]==dict(
            original=fact("cold/"+name+"/build.json"),
            source=original_path("cold/"+name+"/build.json",manifest),
            attempted_inputs=len(original["inputs"]),copied_report=fact("cold/custody/"+name+"/build.json")),
            "whole original per-tool input-custody receipt")
    need(fact(contract["native_members"][2])==cold["compiler"]
         and fact(contract["native_members"][4])==cold["linker"],"entire fixed actual compiler and image16 linker")
    return dict(complete_original_reports=18,complete_outer_processes=6,
        complete_inner_processes=112,complete_inner_stream_files=len(required_inner),
        complete_inner_stream_identities=required_inner,
        complete_fixed_source_receipts=len(expected_fixed),complete_checker_inputs=75,
        complete_paired_files_compared_again=114,
        actual_native_pair=native["native"],actual_native_copies={
            side:fact("cold/native-pair/"+side+"/native/heptatorch") for side in ("a","b")},
        original_limits=cold["limits"],original_outer_timeout_seconds=1800,
        original_build_only_success_retained=True,
        original_physical_witnesses_preserved_without_local_stat_substitution=True,
        compiler_executed_by_receiver=False,native_executed_by_receiver=False,
        actual_Torch_executed_by_receiver=False,application_qualified=False,
        full_pytorch_rewrite_complete=False)

def validate_case12_reports(output,selected,manifest,members,contract):
    """Bind complete original report bytes; never import or rerun their producers."""
    def raw(name):
        return read_source(output/"original-files"/helper_normalized(name),member_identity(name,members))[0]
    def doc(name):
        return parse_json(raw(name))
    def fact(name):
        return member_identity(name,members)
    reports={name:doc(name) for name in contract["critical_json_reports"]}
    original=doc("workspace/"+contract["original_case12_contract_path"])
    need(original==contract["original_case12_contract"],
         "entire original case12 contract is physically present in the authenticated archive")
    expected=dict(original["fixed_inputs"])
    expected.update({"tests/scoped_main_typed_triangle_case12_v1/"+name:value
                     for name,value in original["local_inputs"].items()})
    expected[contract["original_case12_contract_path"]]=fact("workspace/"+contract["original_case12_contract_path"])
    expected[contract["source_workflow"]]=fact("workspace/"+contract["source_workflow"])
    need(expected==contract["archived_source_pins"] and len(expected)==674,
         "every original fixed/local/contract/workflow source pin, with no missing or extra source")
    source=reports["session/source-check.json"]
    q=reports["session/qualification.json"]
    launch=reports["session/sessions/report.json"]
    native=reports["session/sessions/native/report.json"]
    pure=reports["session/sessions/replay/report.json"]
    need(source["schema"]=="heptatorch.scoped-main-typed-triangle.case12-source-check.v1"
         and source["status"]=="PASS_COMPLETE_TYPED2877_ORIGINAL_SESSION0_SOURCE_ONLY"
         and source["candidate"]==original["candidate"] and source["functions"]==2877 and source["units"]==55
         and source["native_executed"] is False and source["public_qualification"]=="HOLD",
         "complete original source admission retains its exact source-only scope")
    need(q["schema"]=="heptatorch.scoped-main-typed-triangle.case12-qualification.v1"
         and q["status"]=="PASS_COMPLETE_TYPED2877_ORIGINAL_SESSION0_NATIVE_AND_PURE"
         and q["source"]==original["candidate"] and q["functions"]==2877 and q["units"]==55
         and q["actual_first_original_session_qualified"] is True
         and q["cases"]==16 and q["sessions"]==1 and q["target_case_index"]==12
         and q["complete_Owner_CAS_and_EOF_consumed"] is True
         and q["all_complete_inputs_unchanged"] is True
         and q["public_qualification"]=="HOLD"
         and all(q[key] is False for key in (
            "native_executed_by_reader","Torch_executed_by_reader",
            "old_native_qualification_transferred","original2492_failure_reclassified",
            "complete_3104_qualified","resource12_qualified","auxiliary8_qualified",
            "historical2492_prestate_identity_claimed","whole_pytorch_contract_qualified",
            "full_pytorch_rewrite_complete")),
         "the full original final report records only the original sixteen-case native session")
    counters={"reference_cases":3104,"reference_backwards":24832,"reference_phases":49664,
        "successful_backward_calls":128,"typed_backward_calls":96,"original221_backward_calls":32,
        "lifetime_phases":256,"extra_format_controls":15,"old_domain_refusals":32,
        "original217_format_refusals":16,"actual_owner_corruption_controls_each_process":102,
        "total_actual_owner_corruption_controls":204,"observer_corruption_phases_each_process":2,
        "explicit_activation_frames":1}
    need(all(type(q[key]) is int and q[key]==value for key,value in counters.items()),
         "all original report population denominators remain exact")
    need(launch["schema"]=="heptatorch.scoped-main-typed-triangle.case12-supervised.v1"
         and launch["status"]=="PASS_SUPERVISED_TYPED2877_ORIGINAL_SESSION0"
         and launch["planned_stages"]==len(launch["stages"])==2
         and launch["native_executed"] is True and launch["actual_reference_admitted"] is True
         and launch["native_executed_by_launcher"] is False and launch["Torch_executed_by_launcher"] is False
         and launch["complete_original_session0_preserved"] is True
         and launch["target_case_index"]==12 and launch["all_inputs_unchanged"] is True
         and launch["complete_source_preflight"]==launch["complete_source_postflight"]==q["complete_source_guard"],
         "whole original supervised launcher and its repeated source gate")
    need(q["complete_actual_native_report"]==native and q["complete_actual_pure_report"]==pure,
         "all bytes of separately received native/pure documents bind their full final-report values")
    statuses={"native":"PASS_COMPLETE_MAIN_TYPED2877_ORIGINAL_SESSION0_NATIVE",
              "replay":"PASS_COMPLETE_MAIN_TYPED2877_ORIGINAL_SESSION0_PHYSICAL_READBACK"}
    process_links={}
    for index,phase in enumerate(("native","replay")):
        directory="session/sessions/processes/"+phase
        receipt=reports[directory+"/runner.json"]
        result_name="session/sessions/"+phase+"/report.json"
        result=reports[result_name]
        stage=launch["stages"][index]
        final=q["complete_actual_processes"][phase]
        need(stage["name"]==phase and stage["status"]=="PASS"
             and stage["actual_runner"]==final["receipt"]==receipt
             and stage["actual_result"]==result and stage["actual_status"]==result["status"]==statuses[phase]
             and stage["receipt"]==stage["actual_runner_identity"]==final["receipt_identity"]==fact(directory+"/runner.json")
             and stage["result"]==stage["actual_result_identity"]==final["result_identity"]==fact(result_name)
             and stage["actual_pid"]==receipt["pid"] and type(receipt["pid"]) is int
             and stage["timeout_seconds"]==receipt["timeout_seconds"]==7200,
             "whole original native/pure result, actual PID, argv and unchanged7200 deadline")
        need(receipt["started"] is True and receipt["exit_code"]==0
             and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
             and not receipt.get("timed_out",False) and receipt["forced_cleanup"] is False
             and receipt["cleanup_errors"]==[] and receipt["running_descendants_after_cleanup"]==[]
             and "execution_error" not in receipt,
             "both complete original native/pure supervisor streams reached EOF and clean exit")
        binary=original_path("cold/native-pair/a/native/heptatorch",manifest)
        candidate=original_path("cold/native-pair/result.json",manifest)
        reference=original_path("reference/evidence/typed-reference/observed",manifest)
        tail=["--binary",binary,"--candidate",candidate,"--reference",reference]
        if phase=="replay":
            tail.extend(["--native",original_path("session/sessions/native",manifest)])
        tail.extend(["--output",original_path("session/sessions/"+phase,manifest),"--session-index","0"])
        argv=receipt["argv"]
        need(type(argv) is list and len(argv)==len(tail)+5
             and PurePosixPath(argv[0]).is_absolute() and PurePosixPath(argv[0]).name=="python3.12"
             and argv[1:4]==["-I","-S","-B"]
             and argv[4]==original_path("workspace/tests/scoped_main_typed_triangle_case12_v1/"+phase+".py",manifest)
             and argv[5:]==tail and stage["argv"]==argv,
             "every original controller argument binds the original absolute archive roots")
        streams={}
        for suffix in ("stdout","stderr"):
            name=directory+"/runner."+suffix
            expected_stream=dict(bytes=receipt[suffix+"_bytes"],sha256=receipt[suffix+"_sha256"])
            need(identity(raw(name))==expected_stream,"complete original case12 "+phase+" "+suffix)
            streams[suffix]=expected_stream
        process_links[phase]=dict(receipt=fact(directory+"/runner.json"),result=fact(result_name),
                                 argv=argv,pid=receipt["pid"],timeout_seconds=7200,streams=streams)
    for result in (native,pure):
        need(result["cases"]==16 and result["session_index"]==0 and result["target_case_index"]==12
             and result["production_functions"]==2877
             and result["production_source_sha256"]==original["candidate"]["sha256"]
             and result["all3104_reference_rows_read_in_original_order_through_EOF"] is True
             and result["complete3104_native_qualification"] is False
             and result["original_complete_session0_preserved"] is True
             and result["actual_Torch_compared"] is True,
             "whole actual application reports retain the original population and source identity")
    need(native["native_executed"] is True and pure["native_executed_by_reader"] is False
         and pure["actual_Torch_executed_by_reader"] is False and pure["original_evidence_modified"] is False
         and pure["all_complete_original_frames_and_Owners_consumed"] is True
         and pure["all_raw16_values_layouts_Versions_lifetimes_and_controls_replayed"] is True
         and native["counts"]==pure["counts"]
         and all(native[key]==pure[key] for key in ("frames","owner_observations","rollback_frames")),
         "entire original native and pure reports agree without a new application replay")
    raw_cases=raw("session/sessions/native/cases.jsonl")
    lines=raw_cases.splitlines(keepends=True)
    need(len(lines)==16 and all(line.endswith(b"\n") for line in lines),
         "all sixteen complete original case lines through EOF")
    cases=[parse_json(line) for line in lines]
    need(all(line==(json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode("utf-8")
             for line,value in zip(lines,cases,strict=True))
         and q["complete_original_case_results"]==cases
         and q["complete_case_stream"]==identity(raw_cases)
         and [row["index"] for row in cases]==list(range(16))
         and all(row["status"]=="PASS" and row["session"]=="batch-0000" for row in cases)
         and cases[12]["id"]=="typed-triangle-0012-rank-5-r5-legacy218-1",
         "complete canonical first-session case stream equals the final report without omitting case12 prehistory")
    custody=reports["reference/evidence/typed-reference-custody.json"]
    after=reports["reference/evidence/typed-reference-custody-after-session.json"]
    budget=reports["reference/evidence/typed-reference-budget.json"]
    complete=dict(complete_original_private_custody=custody,complete_original_reference_budget=budget)
    need(custody==after and q["whole_original_reference_custody"]==q["whole_after_session_reference_custody"]==complete
         and launch["complete_original_reference_custody"]==complete
         and custody["cases"]==3104 and custody["counts"]==dict(success=3104,error=0,backward_success=24832,backward_error=0)
         and budget["status"]=="PASS_COMPLETE_TYPED3104_REFERENCE_HOST_BUDGET7200_READBACK"
         and budget["actual_timeout_seconds"]==7200 and budget["original_timeout_seconds"]==3600,
         "whole original complete3104 reference and original7200 custody reports are retained")
    for prefix in ("private-environment","private-dependencies"):
        names=["reference/evidence/"+prefix+"-"+suffix+".json" for suffix in ("before","after","after-session")]
        values=[reports[name] for name in names]
        installed=q["complete_after_session_private_installation"][prefix]
        need(values[0]==values[1]==values[2]==installed["report"]
             and all(installed[key]==fact(name) for key,name in zip(
                 ("complete_before","complete_after","complete_after_session"),names,strict=True)),
             "all complete original private installation reports and three separate raw-file identities")
    aggregate="cold/admission/composed/aggregate.hepta"
    need(identity(raw(aggregate))==original["candidate"],
         "every byte of the actual native-admitted full2877 HIA aggregate")
    return dict(schema="heptatorch.typed-main2877.case12-complete-report-links.v1",
        status="PASS_COMPLETE_ORIGINAL_CASE12_REPORT_BYTES_AND_LINKS",
        complete_json_report_identities={name:fact(name) for name in contract["critical_json_reports"]},
        complete_original_case_stream=identity(raw_cases),complete_native_admitted_source=identity(raw(aggregate)),
        complete_original_case12_contract=fact("workspace/"+contract["original_case12_contract_path"]),
        complete_archived_source_pins=len(expected),complete_process_links=process_links,
        complete_original_final_report=fact("session/qualification.json"),original_case_population=16,
        original_report_counter_values=counters,original_report_values_reclassified=False,
        all_original_Owner_CAS_bytes_exported_to_host=False,
        original_native_and_pure_semantic_predicates_reexecuted=False,
        compiler_executed_by_receiver=False,native_executed_by_receiver=False,
        actual_Torch_executed_by_receiver=False,application_qualified_by_receiver=False,
        full_pytorch_rewrite_complete=False)

def complete_payload_census(files,contract):
    names={row["path"]:row for row in files}
    expected={"original-files/"+name:role for name,role in contract["critical_transport_members"].items()}
    expected.update({"original-archive/"+name:"whole-original-ZIP-metadata-file"
                     for name in ("manifest.json","SHA256SUMS","native-member-readback.json")})
    need(len(names)==len(files)==len(expected) and set(names)==set(expected)
         and len(files)<=contract["maximum_selected_files"]+3,
         "exact full critical-file population; no file selected by status or diagnostic text")
    for name,role in expected.items():
        row=names[name]
        fact=row["identity"]
        need(str(helper_normalized(row["path"]))==name and row["role"]==role
             and set(fact)=={"bytes","sha256"} and type(fact["bytes"]) is int and fact["bytes"]>=0
             and re.fullmatch(r"[0-9a-f]{64}",fact["sha256"]),
             "whole original file identity and explicit role including empty process streams")
    return dict(complete_files=len(files),complete_original_cold_reports=18,
        complete_original_cold_outer_streams=12,complete_case12_json_reports=16,
        complete_case12_native_and_pure_outer_streams=4,
        complete_original_case_streams=1,complete_admitted_HIA_aggregates=1,
        complete_native_binary_files=5,complete_original_source_files=4,
        complete_original_tool_input_custody_reports=3,complete_source_partition_manifests=2,
        original_archive_metadata_files=3,
        all336_inner_streams_validated_in_preparation_and_prepared_ZIP=True,
        all336_inner_stream_bytes_exported_to_host=False,
        empty_files=sum(row["identity"]["bytes"]==0 for row in files))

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
    result=dict(schema="heptatorch.typed-main2877.case12-critical.prepack-census.v1",
        complete_files=files,total_files=len(files),total_bytes=total,role_totals=roles,
        maximum_payload_bytes=contract["maximum_payload_bytes"],
        maximum_bundles=contract["maximum_bundles"],per_bundle_bytes=contract["max_report_bytes"],
        maximum_parts=contract["maximum_parts"],part_bytes=contract["part_bytes"],
        fits_declared_payload_budget=0<total<=contract["maximum_payload_bytes"],
        maximum_selected_files=contract["maximum_selected_files"],
        fits_declared_file_population=len(files)<=contract["maximum_selected_files"]+3,
        packing_started=False,successful_preparation_claimed=False,original_build_only_scope_unchanged=True,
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
    need(whole==zip_proof["TAR"],"entire fixed original TAR was physically read through ZIP CRC and EOF")
    zip_proof["complete_TAR_read_pending"]=False
    zip_proof["complete_TAR_read_through_EOF_and_CRC"]=True
    for row in zip_proof["members"]:
        if row["name"]=="native-evidence.tar":
            row.update(identity=whole,complete_EOF_and_CRC=True)
    original_receipt=validate_native_archive(selected,manifest,members,contract)
    actual=validate_reports(output,selected,manifest,members,contract)
    actual_case12=validate_case12_reports(output,selected,manifest,members,contract)
    original_contract=parse_json(retained[ROOT/contract["cold_contract_path"]][0])
    need(original_contract==contract["original_cold_contract"],
         "complete fixed physical original cold contract equals this declared source scope")
    need(all(name in copied and copied[name]["role"]==role
             for name,role in contract["critical_transport_members"].items()),
         "every explicitly declared whole critical file was copied from the entire original TAR")
    payloads={"original-files/"+name:copied[name]["role"]
              for name in contract["critical_transport_members"]}
    payloads.update({"original-archive/"+name:"whole-original-ZIP-metadata-file" for name in selected})
    save(output/"complete-original-archive-readback.json",dict(
        original_ZIP=zip_fact,complete_ZIP_readback=zip_proof,complete_TAR=whole,
        original_manifest=identity(selected["manifest.json"]),complete_members=len(members),
        every_complete_member_payload_and_mode_read=True,
        complete_original_native_receipt=original_receipt,
        archived_source_executed=False,native_or_Torch_executed=False))
    save(output/"complete-original-cold-report-readback.json",actual)
    save(output/"complete-original-case12-report-readback.json",actual_case12)
    census_before_packing=selection_census(output,payloads,contract,helper)
    packed=pack_payloads(output,payloads,contract)
    census=complete_payload_census(packed["files"],contract)
    for name,expected in actual["complete_inner_stream_identities"].items():
        need(name in copied and copied[name]["identity"]==expected,
             "all336 actual inner process streams remain whole in the preparation artifact")
    bindings=source_recheck(retained,output)
    complete_inputs=artifact_inventory(output)
    plan=dict(schema="heptatorch.typed-main2877.case12-critical-parts-manifest.v1",
        source_artifact=contract["artifact_id"],source_zip=contract["zip"],
        source_run=contract["source_run"],source_job=contract["source_job"],source_head=contract["source_head"],
        complete_original_TAR=whole,complete_original_manifest=identity(selected["manifest.json"]),
        complete_original_reports_and_streams=actual,complete_original_case12_report_links=actual_case12,
        complete_payload=packed,
        expected_complete_population=census,complete_selection_before_packing=census_before_packing,
        complete_artifact_payloads=complete_inputs,
        original_build_only_scope_unchanged=True,native_or_Torch_executed=False,application_qualified=False)
    save(output/"payload-plan.json",plan)
    plan_raw=read_source(output/"payload-plan.json")[0]
    receipt=dict(schema="heptatorch.typed-main2877.case12-critical-preparation.v1",
        status="PASS_COMPLETE_ORIGINAL_CASE12_ARCHIVE_AND_CRITICAL_REPORT_BYTES",
        official_source=official_metadata,whole_original_ZIP=zip_fact,
        complete_original_archive=zip_proof,whole_original_native_archive_receipt=original_receipt,
        complete_report_readback=actual,complete_case12_report_readback=actual_case12,
        complete_manifest=identity(plan_raw),
        complete_receiver_sources=bindings,complete_original_population=census,
        original_build_only_scope_unchanged=True,archived_source_executed=False,
        native_or_Torch_executed=False,application_qualified=False,full_pytorch_rewrite_complete=False)
    save(output/"readback.json",receipt)
    need(source_recheck(retained,output)==bindings,"all complete source custody through preparation EOF")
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
    for row in helper.binary_chunks("payload-plan.json",plan_raw,"complete-original-case12-critical-payload-manifest"):
        print(json.dumps(row,sort_keys=True,separators=(",",":")),flush=True)
    print(json.dumps(dict(status=receipt["status"],complete_manifest=identity(plan_raw),
        part_count=packed["part_count"],whole_payload=packed["identity"],
        actual_native_pair=actual["actual_native_pair"],original_build_only_scope_unchanged=True,
        native_or_Torch_executed=False,application_qualified=False),sort_keys=True),flush=True)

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
    need(plan["schema"]=="heptatorch.typed-main2877.case12-critical-parts-manifest.v1"
         and plan["source_artifact"]==contract["artifact_id"] and plan["source_zip"]==contract["zip"]
         and plan["source_run"]==contract["source_run"] and plan["source_job"]==contract["source_job"]
         and plan["source_head"]==contract["source_head"]
         and preparation["schema"]=="heptatorch.typed-main2877.case12-critical-preparation.v1"
         and preparation["status"]=="PASS_COMPLETE_ORIGINAL_CASE12_ARCHIVE_AND_CRITICAL_REPORT_BYTES"
         and preparation["complete_manifest"]==identity(manifest_raw)
         and preparation["complete_report_readback"]==plan["complete_original_reports_and_streams"]
         and preparation["complete_case12_report_readback"]==plan["complete_original_case12_report_links"],
         "entire successful preparation bound to exact original complete artifact and full report proof")
    for value in (plan,preparation):
        need(value["original_build_only_scope_unchanged"] is True and value["native_or_Torch_executed"] is False
             and value["application_qualified"] is False,"original cold success never becomes application qualification")
    need(preparation["archived_source_executed"] is False and preparation["full_pytorch_rewrite_complete"] is False,
         "pure transport-only preparation")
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
    need(set(selected)=={"payload-plan.json","readback.json"}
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
    for name,fact in plan["complete_original_reports_and_streams"]["complete_inner_stream_identities"].items():
        need("original-files/"+name in rows and rows["original-files/"+name]["identity"]==fact,
             "all336 complete inner streams were independently read through prepared ZIP CRC and EOF")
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
    receipt=dict(schema="heptatorch.typed-main2877.case12-critical-part-readback.v1",
        status="PASS_COMPLETE_CASE12_PREPARATION_ARCHIVE_AND_ORIGINAL_PAYLOAD_PART",
        official_preparation=metadata,whole_preparation_ZIP=zip_fact,
        complete_preparation_archive_readback=archive_proof,complete_manifest_identity=identity(manifest_raw),
        whole_payload=bundle["identity"],index=args.index,part=row,
        complete_bundles=[{key:value for key,value in item.items() if key!="parts"} for item in bundle["bundles"]],
        complete_receiver_sources=source_bindings,original_build_only_scope_unchanged=True,
        archived_source_executed=False,
        native_or_Torch_executed=False,application_qualified=False,full_pytorch_rewrite_complete=False)
    save(output/"readback.json",receipt)
    need(source_recheck(retained,output)==source_bindings,"complete part source custody through EOF")
    for record in helper.binary_chunks(member,part,"complete-original-case12-critical-report-source-or-ELF-byte-interval"):
        record.update(whole_payload_identity=bundle["identity"],manifest_identity=identity(manifest_raw),
            part_index=args.index,part_count=len(parts),part_offset=row["offset"],part_identity=identity(part),
            bundle_index=row["bundle_index"],bundle_count=len(bundle["bundles"]),
            bundle_member=selected_bundle["member"],bundle_identity=selected_bundle["identity"],
            bundle_part_index=row["bundle_part_index"],bundle_offset=row["bundle_offset"])
        print(json.dumps(record,sort_keys=True,separators=(",",":")),flush=True)
    print(json.dumps(dict(status=receipt["status"],index=args.index,part=row,
        whole_payload=bundle["identity"],manifest_identity=identity(manifest_raw),
        bundle_count=len(bundle["bundles"]),complete_files=len(bundle["files"]),
        original_build_only_scope_unchanged=True,native_or_Torch_executed=False),sort_keys=True),flush=True)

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
        save(output/"receiver-failure.json",dict(status="FAIL_COMPLETE_ORIGINAL_CASE12_CRITICAL_PAYLOAD_READBACK",
            traceback=traceback.format_exc(),native_or_Torch_executed=False,
            original_build_only_scope_unchanged=True,application_qualified=False))
        raise

if __name__ == "__main__":
    raise SystemExit(main())
