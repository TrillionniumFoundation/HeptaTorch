#!/usr/bin/env python3
"""Receive complete fixed original94 archived reports without executing archived code."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import traceback

HERE = Path(__file__).resolve(strict=True).parent
ROOT = HERE.parents[1]
NAMESPACE = "tools/original94_combined3439_report_receive_v1"
CONTRACT_PIN = {"bytes":102016,"sha256":"6fba565f1856e03c5ddcd75e6a937f8a8e9c43b4842893e849b47cfb7f710a8d"}
PREFIX = "original94-report-receive/"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")

def need(value, message):
    if not value:
        raise ValueError("fixed Original94 report receipt: " + message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def pairs(items):
    result = {}
    for key, value in items:
        need(key not in result, "no duplicate JSON key")
        result[key] = value
    return result

def parse(raw):
    return json.loads(raw.decode("utf-8", errors="strict"), object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON")))

FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")

def stable(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
         "normalized complete source/report path")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary independent whole file")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        raw = stream.read()
        closed = os.fstat(stream.fileno())
    observations = [{key:getattr(x,key) for key in FIELDS}
                    for x in (before,opened,closed,path.lstat())]
    need(all(x == observations[0] for x in observations)
         and len(raw) == before.st_size, "all complete original physical observations unchanged")
    if expected is not None:
        need(identity(raw) == expected, "entire fixed file identity: " + path.name)
    return raw, observations[0]

def dump(path, value):
    raw = (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("ascii")
    write(path,raw)
    return identity(raw)

def write(path, raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    need(path.resolve() == path and not path.exists() and not path.is_symlink(), "fresh exact output path")
    with path.open("xb") as stream:
        stream.write(raw)
    need(stable(path)[0] == raw, "complete output byte readback")

def module(name, path, expected):
    raw, before = stable(path,expected)
    spec = importlib.util.spec_from_file_location(name,path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__)
    need(stable(path,expected) == (raw,before), "whole original helper unchanged after loading")
    return result

def official(D, contract, token, directory):
    directory.mkdir(parents=True,exist_ok=False)
    base="/actions/runs/"+str(contract["run_id"])
    result={}
    for name,suffix in (("run",base+"/attempts/1"),("jobs",base+"/attempts/1/jobs?per_page=100"),
                         ("artifacts",base+"/artifacts?per_page=100"),
                         ("artifact","/actions/artifacts/"+str(contract["artifact_id"]))):
        result[name]=D.api_json(contract,suffix,token,directory/(name+".json"))
    return result, metadata(contract,**result)

def source_admission(lock_sha, output):
    need(__debug__ and sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize,"actual isolated CPython3.12 with original assertions")
    lock_raw,lock_physical=stable(HERE/"source-lock.json")
    need(identity(lock_raw)["sha256"]==lock_sha,"complete externally pinned receiving source lock")
    lock=parse(lock_raw)
    need(lock["schema"]=="heptatorch.original94-combined3439-report-receive.source-lock.v1",
         "separate original94 receipt source profile")
    inputs={}
    for name,pin0 in lock["files"].items():
        need(name.startswith(NAMESPACE+"/") and Path(name).as_posix()==name
             and ".." not in Path(name).parts,"one fixed receiving source path")
        raw,physical=stable(ROOT/name,pin0)
        if name.endswith(".py"):
            compile(raw,str(ROOT/name),"exec",dont_inherit=True,optimize=0)
        inputs[name]=dict(identity=identity(raw),physical={k:str(v) for k,v in physical.items()})
    inputs[NAMESPACE+"/source-lock.json"]=dict(identity=identity(lock_raw),
        physical={k:str(v) for k,v in lock_physical.items()})
    contract=parse(stable(HERE/"source-contract.json",CONTRACT_PIN)[0])
    need(contract["run_id"]==50443760887 and contract["job_id"]==155645922011
         and contract["run_head"]=="c9eec592419bc9cce4ac41c91e16c5513159de6f"
         and contract["artifact_id"]==17294009674 and contract["complete_original_file_count"]==7817,
         "one exact completed original94 artifact")
    need(os.environ["GITHUB_REPOSITORY"]==contract["repository"]
         and os.environ["GITHUB_WORKFLOW_REF"].split("@",1)[0]==
             contract["repository"]+"/"+contract["current_workflow"],
         "fixed new read-only receipt repository and workflow")
    loader=lambda name:module("original94_receipt_"+name,HERE/(name+".py"),
                             lock["files"][NAMESPACE+"/"+name+".py"])
    Z,D,A=loader("original_zip"),loader("original_download"),loader("archive_reader")
    construction=parse(stable(HERE/"source-construction.json")[0])
    driver_raw=stable(HERE/"receive.py")[0]
    whole=(construction["complete_header"]+"".join(construction["complete_copied_functions"])+
           construction["complete_new_literal"]).encode("utf-8")
    need(whole==driver_raw,"complete receiving driver generated without omitted suffix")
    old=stable(HERE/"basis-driver.py",construction["basis_driver"])[0]
    old_defs,new_defs=Z.definitions(old),Z.definitions(driver_raw)
    for name in construction["copied_function_names"]:
        need(old_defs[name]==new_defs[name],"whole original bootstrap helper unchanged: "+name)
    derivation=construction["archive_reader"]
    current=derivation["complete_original"].encode("utf-8")
    need(identity(current)==derivation["original"],"complete original gzip/PAX reader")
    for row in derivation["edits"]:
        before,after=row["before"].encode("utf-8"),row["after"].encode("utf-8")
        at=row["at"]
        need(identity(current)==row["original"] and current[at:at+len(before)]==before,
             "exact complete archive metadata edit")
        current=current[:at]+after+current[at+len(before):]
        need(identity(current)==row["current"],"whole archive metadata edit result")
    need(current==stable(HERE/"archive_reader.py",derivation["current"])[0],
         "complete derived reader equals executing source")
    inverse=current
    for row in reversed(derivation["edits"]):
        before,after=row["before"].encode("utf-8"),row["after"].encode("utf-8")
        at=row["at"]
        need(inverse[at:at+len(after)]==after,"complete source inverse context")
        inverse=inverse[:at]+before+inverse[at+len(after):]
    need(inverse==derivation["complete_original"].encode("utf-8"),
         "complete source inverse preserves original gzip/PAX algorithms")
    application=parse(stable(HERE/"original-application-contract.json",
                             contract["original_application_contract"])[0])
    native=parse(stable(HERE/"original-native-contract.json",contract["original_native_contract"])[0])
    need(application["source"]==native["candidate"]==contract["original_source"]
         and native["functions"]==3439 and native["units"]==62
         and application["Torch_executed_this_run"] is False
         and application["planned_population"]["recipes"]==94
         and application["planned_population"]["native_processes"]==190
         and application["planned_population"]["historical_reference_cases"]==92,
         "complete original application/native contracts retain bounded populations")
    expected={}
    workspace=contract["original_workspace"]
    for root,key in ((workspace+"/.toolchain/public32-fixed-base/","base_inputs"),
                     (workspace+"/"+contract["original_native_namespace"]+"/","local_inputs"),
                     (workspace+"/","repository_inputs")):
        for name,pin0 in native[key].items():
            need(root+name not in expected,"unique full original native input")
            expected[root+name]=pin0
    expected[workspace+"/"+contract["original_native_namespace"]+"/contract.json"]=contract["original_native_contract"]
    need(expected==contract["original_native_input_pins"] and len(expected)==327,
         "all327 complete original native source identities derived from actual full contract")
    for name,key in (("original-archive.py","original_archive_source"),
                     ("original-common.py","original_common_source"),
                     ("original-qualify.py","original_qualifier_source"),
                     ("original-workflow.json","original_workflow_source")):
        stable(HERE/name,contract[key])
    original_workflow=parse(stable(HERE/"original-workflow.json")[0])
    step=original_workflow["jobs"]["native"]["steps"][21]
    need(step["name"]=="Archive every original94 attempted byte and independently read all members back"
         and "--contract-sha256 "+contract["original_application_contract"]["sha256"] in step["run"]
         and original_workflow["jobs"]["native"]["steps"][22]["with"]["path"]==
             ("$"+"{{ runner.temp }}/hia-int64-original94-combined3439-artifact/"),
         "exact original source-bound archive writer and single artifact directory")
    index=parse(stable(HERE/"original-log-index.json",contract["original_log_index_identity"])[0])
    need(index==contract["original_log_index"],"complete original log index")
    log=bytearray()
    for number,row in enumerate(index["parts"]):
        need(row["offset_bytes"]==len(log),"contiguous complete original log byte intervals")
        part=stable(HERE/("original-job.part-"+str(number)+".log"),
                    {k:row[k] for k in ("bytes","sha256")})[0]
        log.extend(part)
    need(identity(log)==contract["original_complete_log"]==index["whole"],
         "entire original official log with physical EOF and no substituted summaries")
    locators=[];archives=[]
    for line in bytes(log).decode("utf-8",errors="strict").splitlines():
        start=line.find("{")
        if start<0 or not ("COMPLETE_ORIGINAL94_ARCHIVED_REPORT_LOCATORS_ONLY" in line
                          or "PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE" in line):
            continue
        try:
            row=parse(line[start:].strip().encode("utf-8"))
        except (ValueError,UnicodeError):
            continue
        if type(row) is dict and row.get("status")=="COMPLETE_ORIGINAL94_ARCHIVED_REPORT_LOCATORS_ONLY":
            locators.append(row)
        if type(row) is dict and row.get("status")=="PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE" and row.get("complete_files")==7817:
            archives.append(row)
    need(locators==[contract["complete_original_report_locator"]]
         and archives==[contract["complete_original_archive_log_receipt"]],
         "full official original log binds the four complete report identities and archive census")
    del log
    for name,pin0 in contract["original_snapshots"].items():
        stable(HERE/("original-"+name+".json"),pin0)
    controls=A.controls()
    dump(output/"source-admission/controls.json",controls)
    report=dict(schema="heptatorch.original94-report-receive.source-admission.v1",
        status="PASS_FIXED_ORIGINAL94_RECEIVING_SOURCE_ONLY",complete_fixed_inputs=inputs,
        complete_archive_reader_controls=controls,original_run=contract["run_id"],
        original_job=contract["job_id"],original_head=contract["run_head"],
        current_run=int(os.environ["GITHUB_RUN_ID"]),current_head=os.environ["GITHUB_SHA"],
        current_attempt=int(os.environ["GITHUB_RUN_ATTEMPT"]),
        compiler_executed=False,native_executed=False,Torch_executed=False,
        archived_code_executed=False,qualification="HOLD")
    dump(output/"source-admission/report.json",report)
    return contract,Z,D,A,inputs

def metadata(contract, run, jobs, artifacts, artifact):
    need(run["id"]==contract["run_id"] and run["head_sha"]==contract["run_head"]
         and run["run_attempt"]==1 and run["status"]=="completed" and run["conclusion"]=="success"
         and run["event"]=="push" and run["workflow_id"]==contract["workflow_id"]
         and run["path"]==contract["original_workflow"] and run["head_branch"]==contract["branch"]
         and run["repository"]["id"]==run["head_repository"]["id"]==contract["repository_id"]
         and run["repository"]["full_name"]==run["head_repository"]["full_name"]==contract["repository"],
         "exact completed original94 run identity")
    need(jobs["total_count"]==len(jobs["jobs"])==1,"entire original single-job page")
    job=jobs["jobs"][0]
    need(job["id"]==contract["job_id"] and job["run_id"]==run["id"]
         and job["head_sha"]==run["head_sha"] and job["run_attempt"]==1
         and job["status"]=="completed" and job["conclusion"]=="success"
         and job["steps"]==contract["complete_original_steps"],
         "all original steps including noncontiguous post steps")
    need(artifacts==contract["complete_fixed_artifacts"]
         and artifacts["total_count"]==len(artifacts["artifacts"])==2
         and artifact==contract["complete_fixed_artifact"]
         and sum(row==artifact for row in artifacts["artifacts"])==1
         and artifact["id"]==contract["artifact_id"] and artifact["expired"] is False
         and artifact["size_in_bytes"]==contract["zip"]["bytes"]
         and artifact["digest"]=="sha256:"+contract["zip"]["sha256"],
         "one fixed application artifact in the complete original two-artifact page")
    return dict(original_run=run["id"],original_job=job["id"],original_head=run["head_sha"],
        original_attempt=1,complete_original_steps=job["steps"],
        complete_original_artifact=artifact,complete_original_artifacts=artifacts)

def selection_diagnostic(D, contract, table, selected, historical, output, bounds):
    zipped=parse(stable(output/"complete-ZIP-readback.json")[0])
    manifest_pin=zipped["complete_members"]["complete-archive.json"]["identity"]
    chosen=[dict(path=name,identity=table[name]["identity"]) for name in sorted(selected)]
    plan=dict(schema="heptatorch.original94.complete-selection-diagnostic.v1",
        status="ORIGINAL_SELECTION_BOUND_FAILURE_PRESERVED",
        original_run=contract["run_id"],original_job=contract["job_id"],
        original_head=contract["run_head"],original_artifact=contract["artifact_id"],
        whole_original_ZIP=contract["zip"],whole_original_gzip=contract["gzip"],
        complete_original_inventory_identity=manifest_pin,
        complete_original_archive_member_count=contract["complete_original_file_count"],
        chosen_files=chosen,chosen_file_count=len(chosen),
        chosen_total_bytes=sum(row["identity"]["bytes"] for row in chosen),
        chosen_maximum_member_bytes=max((row["identity"]["bytes"] for row in chosen),default=0),
        oversized_members=[row for row in chosen
            if row["identity"]["bytes"]>contract["limits"]["maximum_original_member_bytes"]],
        complete_bounds=bounds,failed_bounds=sorted(key for key,value in bounds.items() if not value),
        required_original_members=contract["required_original_members"],
        complete_additional_original_selection=contract["additional_original_selection"],
        complete_historical_report_matches=historical,unchanged_limits=contract["limits"],
        original_selection_unchanged=True,original_inventory_bound_by_fixed_ZIP=True,
        original_inventory_identity_previously_known=contract["original_manifest_identity_previously_received"],complete_TAR_received=False,
        original_report_bodies_received=False,official_after_received=False,
        native_executed=False,Torch_executed=False,compiler_executed=False,
        archived_code_executed=False,original_qualification_recomputed=False,qualification="HOLD")
    plan_pin=dump(output/"complete-selection-diagnostic.json",plan)
    print(json.dumps(dict(status="ORIGINAL94_SELECTION_BOUND_FAILURE_DIAGNOSTIC",
        complete_selection_diagnostic=plan_pin,complete_original_inventory=manifest_pin,
        chosen_file_count=plan["chosen_file_count"],chosen_total_bytes=plan["chosen_total_bytes"],
        chosen_maximum_member_bytes=plan["chosen_maximum_member_bytes"],
        failed_bounds=plan["failed_bounds"],complete_bounds=bounds,
        unchanged_limits=contract["limits"],original_failure_preserved=True,
        complete_TAR_received=False,original_report_bodies_received=False,qualification="HOLD"),
        sort_keys=True,separators=(",",":"),allow_nan=False),flush=True)
    expected={"complete-original-archive.json":manifest_pin,
              "complete-selection-diagnostic.json":plan_pin}
    files,total,encoded=[],0,0
    limits=contract["limits"]
    for name,pin0 in expected.items():
        raw,physical=stable(output/name,pin0)
        need(len(raw)<=limits["maximum_manifest_bytes"]
             and len(raw)<=limits["maximum_original_member_bytes"],
             "whole diagnostic metadata within unchanged manifest and single-file bounds")
        parts=[]
        for index,start in enumerate(range(0,max(1,len(raw)),limits["maximum_part_bytes"])):
            value=raw[start:start+limits["maximum_part_bytes"]]
            need(len(value)<=limits["maximum_original_stream_bytes"],
                 "unchanged original diagnostic stream extent")
            member="original94-selection-diagnostic/"+name+"/part-"+("%04d"%index)+".bin"
            chunks=D.binary_chunks(member,value,"original94-complete-selection-diagnostic-byte-part")
            chars=sum(len(chunk["encoded"]) for chunk in chunks)
            need(chunks and all(len(chunk["encoded"])<=limits["chunk_characters"] for chunk in chunks),
                 "unchanged original complete diagnostic chunk extent")
            parts.append(dict(index=index,start=start,end=start+len(value),member=member,
                identity=identity(value),compressed_identity=chunks[0]["compressed_identity"],
                chunk_count=len(chunks),encoded_characters=chars))
            encoded+=chars
        total+=len(raw)
        files.append(dict(path=name,identity=identity(raw),
            physical={key:str(value) for key,value in physical.items()},parts=parts))
    inventory=dict(schema="heptatorch.original94.complete-selection-diagnostic-export.v1",
        status="COMPLETE_ORIGINAL_MANIFEST_AND_SELECTION_DIAGNOSTIC",
        original_run=contract["run_id"],original_job=contract["job_id"],
        original_head=contract["run_head"],original_artifact=contract["artifact_id"],
        whole_original_ZIP=contract["zip"],whole_original_gzip=contract["gzip"],
        whole_original_inventory=manifest_pin,files=files,file_count=len(files),
        complete_bytes=total,encoded_characters=encoded,unchanged_limits=limits,
        original_failed_bound_preserved=True,complete_TAR_received=False,
        original_report_bodies_received=False,native_executed=False,Torch_executed=False,
        compiler_executed=False,archived_code_executed=False,qualification="HOLD")
    dump(output/"complete-selection-diagnostic-export.json",inventory)
    inventory_raw,_=stable(output/"complete-selection-diagnostic-export.json")
    need(len(inventory_raw)<=limits["maximum_part_bytes"]
         and total+len(inventory_raw)<=limits["maximum_total_export_bytes"]
         and encoded<=limits["maximum_encoded_characters"],
         "entire diagnostic transport planned within unchanged bounds before any payload emission")
    print(json.dumps(inventory,sort_keys=True,separators=(",",":"),allow_nan=False),flush=True)
    emitted=0
    for record in files:
        raw,physical=stable(output/record["path"],record["identity"])
        need({key:str(value) for key,value in physical.items()}==record["physical"],
             "same whole original diagnostic file before emission")
        cursor=0
        for part in record["parts"]:
            value=raw[part["start"]:part["end"]]
            need(part["start"]==cursor and identity(value)==part["identity"],
                 "complete contiguous original diagnostic byte intervals")
            chunks=D.binary_chunks(part["member"],value,"original94-complete-selection-diagnostic-byte-part")
            need(len(chunks)==part["chunk_count"]
                 and chunks[0]["compressed_identity"]==part["compressed_identity"]
                 and sum(len(chunk["encoded"]) for chunk in chunks)==part["encoded_characters"],
                 "complete original diagnostic compressed bytes and chunks unchanged")
            for chunk in chunks:
                print(json.dumps(chunk,sort_keys=True,separators=(",",":"),allow_nan=False),flush=True)
                emitted+=len(chunk["encoded"])
            cursor=part["end"]
        need(cursor==len(raw) and stable(output/record["path"],record["identity"])==(raw,physical),
             "whole original diagnostic file unchanged through physical EOF")
    need(emitted==encoded,"complete original diagnostic encoded extent")
    return inventory

def original_member_within_limit(contract, name, actual):
    if actual["bytes"] <= contract["limits"]["maximum_original_member_bytes"]:
        return True
    return any(
        exception["manifest"] == contract["manifest"]
        and name == exception["path"]
        and actual == exception["identity"]
        for exception in contract["exact_original_member_size_exceptions"]
    )

def select(contract, rows, D, output):
    table={row["path"]:row for row in rows}
    selected=set(contract["required_original_members"])
    need(selected<=set(table),"all complete original application and child reports exist")
    recipe=contract["additional_original_selection"]
    for name in table:
        if any(name.startswith(prefix) for prefix in recipe["whole_process_files_below"]):
            selected.add(name)
    historical={}
    for role,pin0 in recipe["historical_reference_reports_by_whole_identity"].items():
        matches=sorted(name for name,row in table.items()
            if name.startswith(recipe["historical_reference_prefix"]) and row["identity"]==pin0)
        need(matches,"complete fixed historical reference report exists: "+role)
        historical[role]=matches
        selected.update(matches)
    limits=contract["limits"]
    bounds=dict(selected_file_count=len(selected)<=limits["maximum_selected_file_count"],
        original_member_bytes=all(original_member_within_limit(contract,name,table[name]["identity"]) for name in selected),
        selected_original_bytes=sum(table[name]["identity"]["bytes"] for name in selected)<=limits["maximum_selected_original_bytes"])
    if not all(bounds.values()):
        selection_diagnostic(D,contract,table,selected,historical,output,bounds)
    need(len(selected)<=limits["maximum_selected_file_count"]
         and all(original_member_within_limit(contract,n,table[n]["identity"]) for n in selected)
         and sum(table[n]["identity"]["bytes"] for n in selected)<=limits["maximum_selected_original_bytes"],
         "fixed whole selected report population and byte bounds; never truncate fields")
    return sorted(selected),historical

def cross_bind_reports(contract, output, proof):
    def received(name):
        raw,_=stable(output/"selected"/name,proof["selected_complete_originals"][name])
        return parse(raw),identity(raw)
    stage,stage_pin=received("original94/admission/result.json")
    join,join_pin=received("original94/qualification/report.json")
    binding,binding_pin=received("original94/admission/cold-binding/binding.json")
    reference,reference_pin=received("original94/admission/reference/report.json")
    need(stage["status"]=="PASS_COMBINED3439_ORIGINAL94_REFERENCE_AND_COLD_PREPARATION"
         and stage["source"]==contract["original_source"]
         and stage["same_producer_workspace_only"] is True
         and stage["compiler_linker_children_started_by_stage"]==0
         and stage["Torch_executed_this_run"] is False
         and stage["native_executed_by_stage"] is False
         and stage["original_actual_Torch_reference_received"] is True
         and stage["original_actual_Torch_reference_admission_complete"] is True,
         "entire original preparation and original historical-reference scope")
    need(stage["cold_binding"]["identity"]==binding_pin
         and stage["historical_reference"]["identity"]==reference_pin
         and binding["status"]=="PASS_COMPLETE_ACTUAL_SOURCE_AND_COLD_BINDING"
         and binding["source"]==contract["original_source"]
         and reference["status"]=="PASS_COMPLETE_ORIGINAL_FIXED92_REFERENCE_AND_CUSTODY"
         and reference["Torch_executed_this_run"] is False
         and reference["native_executed_this_run"] is False,
         "full original preparation links cold and historical report bytes")
    need(join["status"]=="PASS_BOTH_COMBINED3439_ORIGINAL94_NATIVE_PURE_AND_HISTORICAL_FIXED92"
         and join["source"]==contract["original_source"]
         and join["complete_preparation"]==stage_pin
         and join["application_qualification"]=="FINITE_ORIGINAL94_ON_BOTH_IMAGES_ONLY"
         and join["Torch_executed_this_run"] is False
         and join["new_native_executed_by_join"] is False
         and join["full_pytorch_rewrite_complete"] is False,
         "entire original bounded qualifier report")
    sides={}
    for side in ("a","b"):
        name="original94/"+side+"/report.json"
        report,rpin=received(name)
        config,cpin=received("original94/admission/image-"+side+".json")
        selected=stage["images"][side]
        need(selected["identity"]==cpin and selected["complete_config"]==config==report["config"]
             and config["source"]==contract["original_source"]
             and config["image"]==binding["images"][side]["native"]
             and config["side"]==report["side"]==side
             and report["status"]=="PASS_COMBINED3439_ORIGINAL94_COMPLETE_PURE_AND_FIXED92_STRICT"
             and report["error"] is None and report["native_executed"] is True
             and report["Torch_executed_this_run"] is False
             and report["actual_reference_rerun"] is False
             and report["all_inputs_unchanged"] is True
             and report["original_raw_replay_complete"] is True,
             "whole side report and original admitted configuration")
        need((report["native_cases"],report["normal_forwards"],report["values"],report["matmul_refusals"],
              report["UInt64_factory_only_controls"],report["resource_controls"],report["reference_cases"],
              report["native_Torch_fields"])==(94,80,351,11,1,2,92,3668)
             and report["observed_native_processes"]==95
             and report["observed_native_recipe_processes"]==94
             and report["observed_prerequisite_native_processes"]==1,
             "original side report preserves the full recorded94 population")
        children={}
        for role,suffix in (("source","prepared/source-admission.json"),
                            ("UInt64-factory-control","UInt64-factory-control/report.json"),
                            ("native94","native94/report.json"),("pure94","pure94/report.json"),
                            ("strict92","strict92/report.json")):
            child,pin0=received("original94/"+side+"/"+suffix)
            original=report["reports"][role]
            need({key:original[key] for key in ("bytes","sha256")}==pin0
                 and child["status"]==original["status"],"whole nested original report identity and status")
            children[role]=dict(identity=pin0,value=child)
        native,pure,strict=(children[x]["value"] for x in ("native94","pure94","strict92"))
        need(native["cases"]==len(native["rows"])==94 and native["failed_cases"]==[]
             and native["native_executed"] is True and native["Torch_executed"] is False
             and native["source"]==contract["original_source"] and native["native"]==config["image"]
             and native["frames"]==report["frames"]
             and native["complete_Owner_endpoints"]==report["Owner_endpoints"],
             "complete native94 report case rows and actual reported source")
        need(pure["original_report"]==children["native94"]["identity"]
             and pure["complete_original_case_reports_equal"] is True and pure["cases"]==94
             and pure["all_inputs_unchanged"] is True
             and pure["frames"]==native["frames"]
             and pure["Owner_endpoints"]==native["complete_Owner_endpoints"]
             and pure["audit"]==dict(process_attempts=0,torch_import_attempts=0),
             "whole original pure report cross-bindings; no numerical replay by receiver")
        fixed=contract["additional_original_selection"]["historical_reference_reports_by_whole_identity"]
        need(strict["original_native"]==children["native94"]["identity"]
             and strict["independent_pure_report"]==children["pure94"]["identity"]
             and strict["actual_reference"]==fixed["actual_matmul"]
             and strict["original_provenance"]==fixed["actual_eleven"]
             and strict["native_Torch_tensor_field_comparisons"]==3668
             and len(strict["rows"])==94 and strict["failures"]==[]
             and strict["all11_original_predicates"] is True
             and strict["entire_before_after_custody_equal"] is True
             and strict["all_native_pure_input_files_reread"] is True
             and strict["audit"]==dict(process_attempts=0,torch_import_attempts=0)
             and strict["processes_launched"] is False and strict["Torch_imported"] is False,
             "full archived strict14field report and fixed historical report identities")
        need(join["complete_side_reports"][side]["identity"]==rpin
             and join["complete_child_report_pins"][side]["native"]==children["native94"]["identity"]
             and join["complete_child_report_pins"][side]["pure"]==children["pure94"]["identity"]
             and join["complete_child_report_pins"][side]["strict"]==children["strict92"]["identity"]
             and join["complete_child_report_pins"][side]["image"]==config["image"],
             "original whole join links all side and child report identities")
        sides[side]=dict(report=rpin,config=cpin,image=config["image"],frames=report["frames"],
            Owner_endpoints=report["Owner_endpoints"],
            children={key:row["identity"] for key,row in children.items()})
    need(sides["a"]["image"]==sides["b"]["image"]==join["native"]
         and join["frames"]==sum(r["frames"] for r in sides.values())
         and join["complete_Owner_endpoints"]==sum(r["Owner_endpoints"] for r in sides.values())
         and join["observed_native_processes"]==190
         and join["native_Torch_tensor_field_comparisons"]==7336,
         "original complete two-side join and exact recorded process/field counts")
    return dict(schema="heptatorch.original94-complete-report-cross-bindings.v1",
        status="PASS_ORIGINAL_FULL_REPORT_BYTES_AND_RECORDED_CROSS_BINDINGS_ONLY",
        preparation=stage_pin,qualification_report=join_pin,sides=sides,
        numerical_values_recomputed=False,Owner_replay_executed=False,
        original_qualifier_executed=False,original_bounded_qualification=join["application_qualification"],
        original_Torch_repeated=False,native_executed=False,Torch_executed=False,qualification="HOLD")

def archive(Z,A,D,contract,zip_path,cache,output):
    raw,_=stable(zip_path,contract["zip"])
    zipped=Z.whole_zip(raw,contract["zip_members"],{"complete-evidence.tar.gz":contract["gzip"]},
                       contract["limits"]["maximum_outer_member_bytes"],cache/"ZIP")
    del raw
    dump(output/"complete-ZIP-readback.json",zipped)
    outer=cache/"ZIP/complete-members"
    manifest_pin=zipped["complete_members"]["complete-archive.json"]["identity"]
    manifest_raw,_=stable(outer/"complete-archive.json",manifest_pin)
    need(identity(manifest_raw)==contract["manifest"]
         and len(manifest_raw)<=contract["limits"]["maximum_manifest_bytes"],
         "whole fixed original archive inventory within unchanged manifest bound")
    inventory=parse(manifest_raw)
    rows,headers,payload_end,tar_extent=A.rows_and_extent(inventory,contract["complete_original_file_count"])
    need(inventory["archive"]==contract["gzip"]
         and inventory["complete_application_contract"]==contract["original_application_contract"]
         and inventory["complete_workflow"]==contract["original_workflow_source"],
         "full original writer inventory pins exact archive/application/workflow bytes")
    facts=inventory["complete_fixed_inputs"]
    need(set(facts)==set(contract["original_native_input_pins"]),
         "all327 original native source custody entries and no substituted set")
    for name,pin0 in contract["original_native_input_pins"].items():
        fact=facts[name]
        need({key:fact[key] for key in ("bytes","sha256")}==pin0
             and set(fact)=={"bytes","sha256","mode","stat"}
             and set(fact["stat"])==set(FIELDS)
             and all(type(x) is int for x in fact["stat"].values())
             and stat.S_ISREG(fact["stat"]["st_mode"])
             and fact["mode"]==stat.S_IMODE(fact["stat"]["st_mode"])
             and fact["stat"]["st_size"]==pin0["bytes"],
             "whole original source identity and complete physical record")
    table={row["path"]:row for row in rows}
    for name,pin0 in contract["original_report_pins"].items():
        need(name in table and table[name]["identity"]==pin0,
             "every full original94 report independently pinned by complete official log")
    write(output/"complete-original-archive.json",manifest_raw)
    selected,historical=select(contract,rows,D,output)
    tar=A.materialize_and_receive(Z,inventory,outer/"complete-evidence.tar.gz",contract["gzip"],
                                  contract["complete_original_file_count"],selected,cache,output/"selected")
    selected_readback={}
    for name in selected:
        value,physical=stable(output/"selected"/name,table[name]["identity"])
        need(identity(value)==tar["selected_complete_originals"][name],
             "full selected persisted bytes equal original TAR and manifest")
        selected_readback[name]=dict(identity=identity(value),
            current_transport_physical={k:str(v) for k,v in physical.items()},
            entire_original_TAR_member_bytes_equal=True)
    dump(output/"complete-TAR-readback.json",tar)
    dump(output/"complete-selected-file-readback.json",selected_readback)
    dump(output/"complete-original-source-bindings.json",dict(
        schema="heptatorch.original94-full-source-report-binding.v1",
        status="PASS_FIXED_ZIP_GZIP_ALL7817_MEMBERS_AND327_SOURCE_PINS_ONLY",
        original_ZIP=contract["zip"],original_gzip=contract["gzip"],
        complete_original_inventory_identity=manifest_pin,
        complete_original_native_inputs=facts,complete_original_report_pins=contract["original_report_pins"],
        complete_historical_report_matches=historical,
        original_inventory_identity_previously_known=contract["original_manifest_identity_previously_received"],
        original_inventory_identity_bound_by_fixed_ZIP=True,
        complete_original_application_contract=inventory["complete_application_contract"],
        complete_original_workflow=inventory["complete_workflow"],
        native_executed=False,Torch_executed=False,archived_code_executed=False,qualification="HOLD"))
    reports=cross_bind_reports(contract,output,tar)
    dump(output/"complete-report-cross-bindings.json",reports)
    return selected,zipped,tar

def export(D, contract, selected, output):
    paths=["source-admission/report.json","source-admission/controls.json",
           "complete-original-archive.json","complete-ZIP-readback.json","complete-TAR-readback.json",
           "complete-original-source-bindings.json","complete-report-cross-bindings.json",
           "complete-selected-file-readback.json","complete-official-custody.json"]
    paths += ["official/"+phase+"/"+name+".json" for phase in ("before","after")
              for name in ("run","jobs","artifacts","artifact")]
    paths += ["selected/"+name for name in selected]
    need(len(paths)==len(set(paths)),"complete original and receiving reports each selected once")
    limits=contract["limits"]
    inventory_expected=parse(stable(output/"complete-ZIP-readback.json")[0])["complete_members"]["complete-archive.json"]["identity"]
    need(inventory_expected==contract["manifest"],"same full fixed original manifest at export")
    selected_readback=parse(stable(output/"complete-selected-file-readback.json")[0])
    need(set(selected_readback)==set(selected),"all original selected saved-file bindings")
    records,total,encoded=[],0,0
    for ordinal,name in enumerate(paths):
        if name.startswith("selected/"):
            original=selected_readback[name[len("selected/"):]]
            raw,physical=stable(output/name,original["identity"])
            need({k:str(v) for k,v in physical.items()}==original["current_transport_physical"],
                 "same full selected original file and physical identity before export")
        else:
            expected=inventory_expected if name=="complete-original-archive.json" else None
            raw,physical=stable(output/name,expected)
        if name=="complete-TAR-readback.json":
            need(len(raw)<=limits["maximum_complete_TAR_proof_bytes"],
                 "whole report size bound without field removal")
        else:
            need(original_member_within_limit(contract,
                     name[len("selected/"):] if name.startswith("selected/") else None, identity(raw)),
                 "whole report size bound or exact original manifest/path/identity exception without field removal")
        parts=[]
        for index,start in enumerate(range(0,max(1,len(raw)),limits["maximum_part_bytes"])):
            part=raw[start:start+limits["maximum_part_bytes"]]
            member=PREFIX+"files/"+("%04d"%ordinal)+"/part-"+("%04d"%index)+".bin"
            need(len(part)<=limits["maximum_original_stream_bytes"],"unchanged original per-stream extent")
            chunks=D.binary_chunks(member,part,"original94-complete-byte-part")
            chars=sum(len(x["encoded"]) for x in chunks)
            need(chunks and all(len(x["encoded"])<=limits["chunk_characters"] for x in chunks),
                 "unchanged original16KiB complete zlib/base64 chunks")
            parts.append(dict(index=index,start=start,end=start+len(part),member=member,
                identity=identity(part),compressed_identity=chunks[0]["compressed_identity"],
                chunk_count=len(chunks),encoded_characters=chars))
            encoded += chars
        total += len(raw)
        records.append(dict(ordinal=ordinal,path=name,identity=identity(raw),
            physical={k:str(v) for k,v in physical.items()},part_count=len(parts),parts=parts,
            complete_original_bytes_preserved=True,byte_encoding="raw"))
    inventory=dict(schema="heptatorch.original94.report-receive.complete-export.v1",
        status="COMPLETE_ORIGINAL94_REPORT_BYTE_EXPORT_PLAN",
        original_run=contract["run_id"],original_job=contract["job_id"],original_head=contract["run_head"],
        original_attempt=1,original_artifact=contract["artifact_id"],whole_original_ZIP=contract["zip"],
        whole_original_inventory=inventory_expected,whole_original_gzip=contract["gzip"],
        original_archive_member_count=contract["complete_original_file_count"],files=records,file_count=len(records),
        complete_bytes=total,selected_original_members=selected,limits=limits,
        original_reports_truncated=False,original_bytes_changed=False,
        compiler_executed=False,native_executed=False,Torch_executed=False,
        archived_code_executed=False,qualification="HOLD")
    dump(output/"export-inventory.json",inventory)
    inventory_raw,_=stable(output/"export-inventory.json")
    need(len(inventory_raw)<=limits["maximum_part_bytes"],"complete inventory in one bounded original stream")
    initial=D.binary_chunks(PREFIX+"export-inventory.json",inventory_raw,"original94-complete-export-inventory")
    encoded += sum(len(x["encoded"]) for x in initial)
    need(total+len(inventory_raw)<=limits["maximum_total_export_bytes"]
         and encoded<=limits["maximum_encoded_characters"],
         "complete separately bounded transport plan before emitting any partial original payload")
    for row in initial:
        print(json.dumps(row,sort_keys=True,separators=(",",":")),flush=True)
    observed=sum(len(x["encoded"]) for x in initial)
    for record in records:
        raw,physical=stable(output/record["path"],record["identity"])
        need({k:str(v) for k,v in physical.items()}==record["physical"],"same complete physical report before export")
        cursor=0
        for part in record["parts"]:
            value=raw[part["start"]:part["end"]]
            need(part["start"]==cursor and identity(value)==part["identity"],"whole contiguous original byte range")
            chunks=D.binary_chunks(part["member"],value,"original94-complete-byte-part")
            need(len(chunks)==part["chunk_count"]
                 and sum(len(x["encoded"]) for x in chunks)==part["encoded_characters"]
                 and chunks[0]["compressed_identity"]==part["compressed_identity"],
                 "entire original compressed part and chunk metadata unchanged")
            for row in chunks:
                print(json.dumps(row,sort_keys=True,separators=(",",":")),flush=True)
                observed += len(row["encoded"])
            cursor=part["end"]
        need(cursor==len(raw) and stable(output/record["path"],record["identity"])==(raw,physical),
             "all original report bytes once and unchanged through complete export")
    need(observed==encoded,"complete planned and emitted encoded extent")
    return dict(inventory=identity(inventory_raw),complete_files=len(records),
                complete_original_selected_files=len(selected),complete_bytes=total,
                complete_parts=sum(x["part_count"] for x in records),encoded_characters=encoded)

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--source-lock-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--cache",type=Path,required=True)
    args=parser.parse_args()
    output,cache=args.output.resolve(),args.cache.resolve()
    need(not output.exists() and not cache.exists() and not output.is_relative_to(ROOT)
         and not cache.is_relative_to(ROOT) and not output.is_relative_to(cache)
         and not cache.is_relative_to(output),"fresh separate receipt/cache directories")
    output.mkdir(parents=True,exist_ok=False);cache.mkdir(parents=True,exist_ok=False)
    result=dict(schema="heptatorch.original94-report-receive.result.v1",
        status="FAIL_COMPLETE_ORIGINAL94_REPORT_RECEIPT",native_executed=False,
        Torch_executed=False,compiler_executed=False,archived_code_executed=False,
        original_failures_reclassified=False,original_qualification_recomputed=False,qualification="HOLD")
    try:
        contract,Z,D,A,source_inputs=source_admission(args.source_lock_sha256,output)
        token=os.environ["GH_TOKEN"]
        before,before_proof=official(D,contract,token,output/"official/before")
        zip_path=cache/"complete-original.zip"
        D.download(contract,token,zip_path)
        selected,zipped,tar=archive(Z,A,D,contract,zip_path,cache,output)
        after,after_proof=official(D,contract,token,output/"official/after")
        need(before==after and before_proof==after_proof,
             "all complete original official metadata unchanged across actual receipt")
        for name,record in source_inputs.items():
            raw,physical=stable(ROOT/name,record["identity"])
            need({k:str(v) for k,v in physical.items()}==record["physical"],
                 "complete original receiving source custody unchanged through EOF")
        dump(output/"complete-official-custody.json",dict(before=before_proof,after=after_proof,
             complete_original_metadata_equal=True,complete_fixed_source_inputs=source_inputs))
        exported=export(D,contract,selected,output)
        result.update(status="PASS_COMPLETE_ORIGINAL94_REPORT_BYTES_ONLY",
            original_run=contract["run_id"],original_job=contract["job_id"],original_head=contract["run_head"],
            original_artifact=contract["artifact_id"],whole_original_ZIP=contract["zip"],
            whole_original_gzip=contract["gzip"],complete_original_archive_members=tar["original_file_count"],
            complete_materialized_TAR=tar["complete_materialized_TAR_identity"],
            complete_export=exported,original_reported_bounded_qualification="FINITE_ORIGINAL94_ON_BOTH_IMAGES_ONLY",
            actual_native_ELF_bytes_exported=False,all_original_Owner_payloads_exported=False)
    except BaseException as error:
        result["failure"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
        raise
    finally:
        dump(output/"result.json",result)
        print(json.dumps(result,sort_keys=True,separators=(",",":"),allow_nan=False),flush=True)

if __name__=="__main__":
    main()
