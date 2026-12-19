#!/usr/bin/env python3
"""Receive exact Saved6 native22 whole report windows from the completed application; no archived execution."""
import argparse
import ast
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
NAMESPACE = "tools/saved6_native22_application_reports_receive_v1"
CONTRACT_PIN = {"bytes":45762,"sha256":"9e2cd9872c30901738c0a7038cc780740ae85008a02b069eed6fe3aebafeffe7"}
PREFIX = "saved6-native22-application-reports/"

def need(value, message):
    if not value:
        raise ValueError("fixed Saved6 native22 report-window receipt: " + message)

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

def source_admission(lock_sha, output):
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "actual CPython3.12 -I -S -B with assertions")
    lock_raw, lock_physical = stable(HERE/"source-lock.json")
    need(identity(lock_raw)["sha256"] == lock_sha, "exact externally fixed entire source lock")
    lock = parse(lock_raw)
    need(lock["schema"] == "heptatorch.saved6-native22.application-reports-receive.source-lock.v1",
         "fixed separate complete report-window receipt source profile")
    inputs = {}
    for name, pin in lock["files"].items():
        need(name.startswith(NAMESPACE+"/") and Path(name).as_posix() == name
             and ".." not in Path(name).parts, "one fixed receiving source path")
        raw, physical = stable(ROOT/name,pin)
        if name.endswith(".py"):
            compile(raw,str(ROOT/name),"exec",dont_inherit=True,optimize=0)
        inputs[name] = dict(identity=identity(raw),physical={k:str(v) for k,v in physical.items()})
    contract = parse(stable(HERE/"source-contract.json",CONTRACT_PIN)[0])
    need(contract["run_id"] == 50449630902 and contract["job_id"] == 155664561455
         and contract["artifact_id"] == 17296064646
         and contract["run_head"] == "7dfa15c1b3d11448c3221cfacfe5c265e054f6a1"
         and contract["repository"] == "TrillionniumFoundation/HeptaTorch"
         and contract["original_file_count"] == 63024
         and contract["original_file_bytes"] == 3243132332
         and contract["mode"] == "COMPLETE_FIXED_ORIGINAL_REPORT_WINDOW_ONLY",
         "exact completed Saved6 native22 run and fixed report-window scope")
    need(os.environ["GITHUB_REPOSITORY"] == contract["repository"]
         and os.environ["GITHUB_WORKFLOW_REF"].split("@",1)[0] ==
             contract["repository"]+"/"+contract["current_workflow"],
         "current read-only receipt workflow repository and path")
    for name in ("run","jobs","artifacts"):
        stable(HERE/("original-"+name+".json"),contract["original_snapshot_pins"][name])
    workflow=parse(stable(HERE/"original-workflow.json",contract["original_workflow_source"])[0])
    need(len(workflow["jobs"]["native"]["steps"]) == 21, "all original application workflow steps")
    script=workflow["jobs"]["native"]["steps"][5]["run"]
    marker="python3.12 -I -S -B - <<'PY'\n"
    need(script.count(marker)==1 and script.endswith("PY\n"),"complete original workflow pin-check Python body")
    body=script.split(marker,1)[1][:-3]
    assignments=[node for node in ast.parse(body).body if isinstance(node,ast.Assign)
                 and len(node.targets)==1 and isinstance(node.targets[0],ast.Name)
                 and node.targets[0].id=="expected"]
    need(len(assignments)==1,"one original literal complete30-input workflow map")
    original_pins=ast.literal_eval(assignments[0].value)
    application=parse(stable(HERE/"original-application-contract.json",contract["original_application_contract"])[0])
    need(len(original_pins)==30 and len(application["original_stage_inputs"])==17
         and len(application["local_inputs"])==28,"all original staged source populations")
    prefix="tests/rankn_f32_dag22_saved6_native3445_v1/"
    for name,pin in application["local_inputs"].items():
        need(original_pins[prefix+name]==pin,"whole original local pin agrees with contract")
    need(original_pins[prefix+"contract.json"]==contract["original_application_contract"]
         and original_pins["tools/current_runtime/current_f32_small_reduce_validation_v1/common.py"]==
             dict(bytes=9237,sha256="ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188"),
         "whole original contract and unchanged custody helper")
    expected={"staged-repository/"+name:pin for name,pin in application["original_stage_inputs"].items()}
    need(not (set(expected) & {"staged-repository/"+name for name in original_pins}),
         "all original17 and current30 source roles remain disjoint")
    expected.update({"staged-repository/"+name:pin for name,pin in original_pins.items()})
    need(len(expected)==47 and expected==contract["expected_staged_inputs"],
         "all47 staged identities derived from original30 literal and original17 contract")
    need(application["source"]==contract["original_source"] and application["source_functions"]==3445
         and application["required_Owner"]==contract["original_Owner"]
         and application["planned_population"]==contract["original_planned_population"]
         and application["reference"]==contract["original_reference_contract"]
         and application["supervision_seconds"]==contract["original_supervision"],
         "all original exact source, Owner, planned population, Torch and execution budgets retained")
    previous=parse(stable(HERE/"basis-bool-profile.json")[0])
    for key in ("maximum_selected_file_count","maximum_original_member_bytes","maximum_selected_original_bytes",
                "maximum_total_export_bytes","maximum_encoded_characters","maximum_part_bytes",
                "maximum_original_stream_bytes","chunk_characters"):
        need(contract["limits"][key]==previous["limits"][key],
             "no blind change to old selection or byte transport bound: "+key)
    fixed_selection_source(contract)
    index=parse(stable(HERE/"original-log-index.json")[0])
    whole=hashlib.sha256()
    size=0
    need(index["run"]==contract["run_id"] and index["job"]==contract["job_id"]
         and index["head"]==contract["run_head"] and len(index["parts"])==5,
         "all original whole job log parts and original execution role")
    for ordinal,row in enumerate(index["parts"]):
        need(row["ordinal"]==ordinal and row["offset"]==size,"contiguous complete original log order")
        raw,_=stable(HERE/("original-job.part-"+str(ordinal)+".log"),
                     {key:row[key] for key in ("bytes","sha256")})
        whole.update(raw)
        size+=len(raw)
    need(dict(bytes=size,sha256=whole.hexdigest())==index["whole_log"]==contract["original_complete_log"],
         "entire original job log including all chunks unchanged")
    loader = lambda name: module("saved6_body_"+name,HERE/(name+".py"),lock["files"][NAMESPACE+"/"+name+".py"])
    Z, D, X = loader("original_zip_receiver"), loader("original_download"), loader("archive_xz")
    controls = dict(ZIP=Z.receiver_controls(),XZ_PAX=X.controls())
    dump(output/"source-admission/controls.json",controls)
    report = dict(schema="heptatorch.saved6-native22.application-reports-receive.source-admission.v1",
        status="PASS_FIXED_SAVED6_NATIVE22_REPORT_WINDOW_RECEIVER_SOURCE_ONLY",
        complete_fixed_inputs=inputs,source_lock=identity(lock_raw),
        complete_original_selection_identity=contract["fixed_actual_selection"],
        complete_body_windows=contract["complete_body_windows"],
        complete_source_lock_physical={k:str(v) for k,v in lock_physical.items()},
        original_run=contract["run_id"],original_head=contract["run_head"],
        original_job=contract["job_id"],original_attempt=1,
        current_head=os.environ["GITHUB_SHA"],current_run=int(os.environ["GITHUB_RUN_ID"]),
        current_attempt=int(os.environ["GITHUB_RUN_ATTEMPT"]),
        complete_parser_controls=controls,archived_code_executed=False,
        native_executed=False,Torch_executed=False,qualification="HOLD")
    dump(output/"source-admission/report.json",report)
    print(json.dumps(dict(status=report["status"],native_executed=False,Torch_executed=False)),flush=True)
    return contract, Z, D, X, inputs

def metadata(contract, run, jobs, artifacts, artifact):
    need(run["id"] == contract["run_id"] and run["head_sha"] == contract["run_head"]
         and run["run_attempt"] == 1 and run["status"] == "completed"
         and run["conclusion"] == "success" and run["event"] == "push"
         and run["workflow_id"] == contract["workflow_id"]
         and run["path"] == contract["original_workflow"]
         and run["head_branch"] == contract["branch"]
         and run["repository"]["id"] == run["head_repository"]["id"] == contract["repository_id"]
         and run["repository"]["full_name"] == run["head_repository"]["full_name"] == contract["repository"],
         "one exact completed original successful application run")
    need(jobs["total_count"] == len(jobs["jobs"]) == 1, "entire original single job page")
    job = jobs["jobs"][0]
    need(job["id"] == contract["job_id"] and job["run_id"] == run["id"]
         and job["run_attempt"] == 1 and job["head_sha"] == run["head_sha"]
         and job["conclusion"] == "success" and job["status"] == "completed"
         and job["steps"] == contract["complete_original_steps"],
         "every original complete step including application and archive")
    need(artifacts["total_count"] == len(artifacts["artifacts"]) == 2
         and artifacts == contract["complete_fixed_artifacts"]
         and [row for row in artifacts["artifacts"] if row["id"] == contract["artifact_id"]] == [artifact]
         and artifact == contract["complete_fixed_artifact"],
         "complete original two-artifact page and exact independent selected application artifact")
    need(artifact["expired"] is False and artifact["size_in_bytes"] == contract["zip"]["bytes"]
         and artifact["digest"] == "sha256:"+contract["zip"]["sha256"],
         "fixed entire available original ZIP identity")
    return dict(original_run=run["id"],original_job=job["id"],original_head=run["head_sha"],
                original_attempt=1,original_status=run["status"],original_conclusion=run["conclusion"],
                complete_original_steps=job["steps"],complete_original_artifact=artifact)

def official(D, contract, token, directory):
    directory.mkdir(parents=True,exist_ok=False)
    base="/actions/runs/"+str(contract["run_id"])
    result={}
    for name,suffix in (("run",base+"/attempts/1"),("jobs",base+"/attempts/1/jobs?per_page=100"),
                         ("artifacts",base+"/artifacts?per_page=100"),
                         ("artifact","/actions/artifacts/"+str(contract["artifact_id"]))):
        result[name]=D.api_json(contract,suffix,token,directory/(name+".json"))
    return result, metadata(contract,**result)

def selection_plan(contract, rows, output):
    required=set(contract["required_original_members"])
    need(len(required)==len(contract["required_original_members"]),"unique complete requested original report roles")
    chosen=required & set(rows)
    recipe=contract["additional_original_selection"]
    for name in rows:
        if (name.startswith(recipe["all_native_files_below"])
            or name.startswith(recipe["all_process_receipts_below"])
            or name.startswith(recipe["source_process_receipts_below"])
            or (name.startswith(recipe["reference_custody_json_below"])
                and name.endswith((".json",".jsonl")))):
            chosen.add(name)
    limits=contract["limits"]
    records=[dict(path=name,identity=rows[name]["identity"]) for name in sorted(chosen)]
    bounds=dict(required_original_members=required<=set(rows),
        selected_file_count=len(chosen)<=limits["maximum_selected_file_count"],
        original_member_bytes=all(rows[n]["identity"]["bytes"]<=limits["maximum_original_member_bytes"] for n in chosen),
        selected_original_bytes=sum(rows[n]["identity"]["bytes"] for n in chosen)<=limits["maximum_selected_original_bytes"])
    need(not any(n.startswith("application/cold-binding/images/") or
                 n.startswith("application/private-file-snapshots/") for n in chosen),
         "requested report roles contain no native ELF or installed-library snapshots")
    plan=dict(schema="heptatorch.saved6-native22.complete-selection-diagnostic.v1",
        status="COMPLETE_ACTUAL_MANIFEST_AND_REPORT_SELECTION_ONLY",
        original_run=contract["run_id"],original_job=contract["job_id"],original_artifact=contract["artifact_id"],
        original_manifest=contract["manifest"],whole_original_ZIP=contract["zip"],
        chosen_files=records,chosen_file_count=len(records),
        chosen_total_bytes=sum(row["identity"]["bytes"] for row in records),
        chosen_maximum_member_bytes=max((row["identity"]["bytes"] for row in records),default=0),
        missing_required_members=sorted(required-set(rows)),
        failed_bounds=sorted(k for k,v in bounds.items() if not v),
        complete_bounds=bounds,unchanged_limits=limits,
        original_selection_derived_from_complete_manifest=True,
        all_complete_original_member_identities_received=True,
        original_selected_report_bytes_received=False,original_XZ_decoded=False,
        original_limits_changed=False,native_executed=False,Torch_executed=False,
        archived_code_executed=False,qualification="HOLD")
    dump(output/"complete-selection-diagnostic.json",plan)
    return plan

def original_member_within_limit(contract, original_name, fact):
    if fact["bytes"] <= contract["limits"]["maximum_original_member_bytes"]:
        return True
    return (contract["manifest"] == contract["fixed_oversized_original_members_manifest"]
            and isinstance(original_name,str)
            and original_name in contract["fixed_oversized_original_members"]
            and fact == contract["fixed_oversized_original_members"][original_name])

def fixed_selection_source(contract):
    raw,physical=stable(HERE/contract["fixed_actual_selection_path"],contract["fixed_actual_selection"])
    original=parse(raw)
    need(original["schema"]=="heptatorch.saved6-native22.complete-selection-diagnostic.v1"
         and original["original_run"]==contract["run_id"] and original["original_job"]==contract["job_id"]
         and original["original_artifact"]==contract["artifact_id"]
         and original["original_manifest"]==contract["manifest"]
         and original["whole_original_ZIP"]==contract["zip"]
         and original["unchanged_limits"]==contract["limits"],
         "entire already-received exact original manifest-selection binding")
    records=original["chosen_files"]
    need(len(records)==original["chosen_file_count"]==4861
         and sum(row["identity"]["bytes"] for row in records)==original["chosen_total_bytes"]==247561021
         and [row["path"] for row in records]==sorted({row["path"] for row in records})
         and original["missing_required_members"]==[]
         and original["failed_bounds"]==["original_member_bytes","selected_file_count"],
         "complete original4861-selection and both historical bound failures retained")
    need(contract["fixed_oversized_original_members_manifest"]==contract["manifest"]
         and {row["path"]:row["identity"] for row in records
              if row["identity"]["bytes"]>contract["limits"]["maximum_original_member_bytes"]}
             ==contract["fixed_oversized_original_members"]
         and set(contract["fixed_oversized_original_members"])
             =={"application/qualification/report.json","application/report.json"},
         "only the two measured complete original oversized reports")
    cursor=0
    windows=contract["complete_body_windows"]
    need(len(windows)==3,"exact three disjoint bounded body windows")
    for index,window in enumerate(windows):
        need(window["index"]==index and window["start"]==cursor
             and window["end"]>cursor and window["end"]<=len(records),
             "all exact original window coordinates")
        chosen=records[cursor:window["end"]]
        encoded=(json.dumps(chosen,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("ascii")
        need(len(chosen)==window["file_count"]<=contract["limits"]["maximum_selected_file_count"]
             and sum(row["identity"]["bytes"] for row in chosen)==window["file_bytes"]
             <=contract["limits"]["maximum_selected_original_bytes"]
             and identity(encoded)==window["complete_selected_records"],
             "whole ordered window identities and original count/byte bounds")
        need(all(original_member_within_limit(contract,row["path"],row["identity"]) for row in chosen),
             "default original member bound or one exact fixed member exception")
        cursor=window["end"]
    need(cursor==len(records) and stable(HERE/contract["fixed_actual_selection_path"],
         contract["fixed_actual_selection"])==(raw,physical),"whole original selection covered exactly once")
    return original

def select_window(contract, rows, output, window_index, D):
    original=fixed_selection_source(contract)
    actual=selection_plan(contract,rows,output)
    actual_raw,_=stable(output/"complete-selection-diagnostic.json",contract["fixed_actual_selection"])
    need(parse(actual_raw)==original==actual,"every current original manifest path/identity reproduces the full received selection")
    need(isinstance(window_index,int) and 0<=window_index<len(contract["complete_body_windows"]),
         "one exact bounded original window index")
    window=contract["complete_body_windows"][window_index]
    selected=original["chosen_files"][window["start"]:window["end"]]
    chosen=[row["path"] for row in selected]
    limits=contract["limits"]
    bounds=dict(selected_file_count=len(chosen)<=limits["maximum_selected_file_count"],
        original_member_bytes=all(original_member_within_limit(contract,n,rows[n]["identity"]) for n in chosen),
        selected_original_bytes=sum(rows[n]["identity"]["bytes"] for n in chosen)<=limits["maximum_selected_original_bytes"])
    report=dict(schema="heptatorch.saved6-native22.exact-body-window-selection.v1",
        status="EXACT_ORIGINAL_WINDOW_SELECTION_SOURCE_ONLY",window=window,
        whole_original_selection=contract["fixed_actual_selection"],
        all_original_member_count=original["chosen_file_count"],all_original_member_bytes=original["chosen_total_bytes"],
        selected_files=selected,complete_bounds=bounds,
        failed_bounds=sorted(k for k,v in bounds.items() if not v),unchanged_limits=limits,
        fixed_oversized_original_members_manifest=contract["fixed_oversized_original_members_manifest"],
        fixed_oversized_original_members=contract["fixed_oversized_original_members"],
        original_report_body_received=False,native_executed=False,Torch_executed=False,qualification="HOLD")
    dump(output/"complete-window-selection.json",report)
    if not all(bounds.values()):
        export_failed_window_diagnostic(D,contract,output,window)
    need(all(bounds.values()) and len(chosen)==window["file_count"]
         and sum(rows[n]["identity"]["bytes"] for n in chosen)==window["file_bytes"],
         "entire exact window within all unchanged count/total/transport bounds")
    return chosen,window

def archive(Z, D, X, contract, zip_path, cache, output, window_index):
    raw, zip_physical = stable(zip_path,contract["zip"])
    known={"evidence.tar.xz":contract["archive"],"manifest.json":contract["manifest"],
           "checksums.json":contract["checksums"]}
    zipped=Z.whole_zip(raw,contract["zip_members"],known,
                       contract["limits"]["maximum_outer_member_bytes"],cache/"ZIP")
    need(stable(zip_path,contract["zip"])==(raw,zip_physical),
         "whole original ZIP and physical identity unchanged through all members")
    del raw
    dump(output/"complete-ZIP-readback.json",zipped)
    outer=cache/"ZIP/complete-members"
    manifest_raw,_=stable(outer/"manifest.json",contract["manifest"])
    need(len(manifest_raw)<=contract["limits"]["maximum_manifest_bytes"],"entire fixed original manifest extent")
    manifest=parse(manifest_raw)
    need(manifest["root"]==contract["original_application_root"],"exact original Saved6 application archive root")
    rows=X.validate_manifest(manifest,contract["original_file_count"],contract["original_file_bytes"])
    checksums=parse(stable(outer/"checksums.json",contract["checksums"])[0])
    readback_raw,_=stable(outer/"readback.json",zipped["complete_members"]["readback.json"]["identity"])
    readback=parse(readback_raw)
    need(checksums==dict(archive=contract["archive"],manifest=contract["manifest"])
         and readback==contract["complete_original_archive_readback"],
         "whole original archive checksums and complete original readback report")
    for name,pin in contract["expected_staged_inputs"].items():
        need(name in rows and rows[name]["identity"]==pin,"every complete fixed original staged input: "+name)
    write(output/"complete-original-manifest.json",manifest_raw)
    chosen,window=select_window(contract,rows,output,window_index,D)
    tar_path=cache/"complete-original.tar"
    xz_path=outer/"evidence.tar.xz"
    xz_before=xz_path.stat()
    with xz_path.open("rb") as source,tar_path.open("xb") as destination:
        xz=X.inflate_xz(source,destination,contract["archive"],contract["limits"]["maximum_tar_bytes"])
    need(all(getattr(xz_before,k)==getattr(xz_path.stat(),k) for k in FIELDS),
         "original whole XZ file unchanged across decoding")
    tar_before=tar_path.stat()
    need(not tar_path.is_symlink() and stat.S_ISREG(tar_before.st_mode) and tar_before.st_nlink==1,
         "ordinary independent materialized TAR before its complete read")
    with tar_path.open("rb") as source:
        tar=X.consume_tar(source,manifest,contract["original_file_count"],contract["original_file_bytes"],
                          chosen,output/"selected")
    need(tar["TAR_bytes"]==xz["expanded"]["bytes"],"complete decoded TAR identity/reader extent binding")
    selected_readback={}
    for name in chosen:
        saved,physical=stable(output/"selected"/name,rows[name]["identity"])
        need(identity(saved)==tar["selected_original_rows"][name]["identity"],
             "complete selected file reread equals original manifest and TAR read")
        selected_readback[name]=dict(identity=identity(saved),
            current_transport_physical={k:str(v) for k,v in physical.items()},
            entire_original_TAR_member_bytes_equal=True)
    dump(output/"complete-selected-file-readback.json",selected_readback)
    tar_hash,tar_count=hashlib.sha256(),0
    with tar_path.open("rb") as source:
        while block:=source.read(1<<20):
            tar_count+=len(block)
            need(tar_count<=xz["expanded"]["bytes"],"no decoded TAR byte beyond exact XZ result")
            tar_hash.update(block)
    need(dict(bytes=tar_count,sha256=tar_hash.hexdigest())==xz["expanded"]
         and all(getattr(tar_before,k)==getattr(tar_path.stat(),k) for k in FIELDS),
         "whole materialized decoded TAR reread matches exact XZ bytes")
    write(output/"original-archive-readback.json",readback_raw)
    write(output/"original-checksums.json",stable(outer/"checksums.json",contract["checksums"])[0])
    dump(output/"complete-XZ-readback.json",xz)
    dump(output/"complete-TAR-readback.json",tar)
    binding=dict(schema="heptatorch.saved6-native22.application-original-window-bindings.v1",
        status="PASS_ALL47_STAGED_TAR_BYTES_AND_EXACT_ORIGINAL_REPORT_WINDOW_ONLY",
        complete_expected_staged_inputs=contract["expected_staged_inputs"],
        complete_actual_original_staged_rows={n:rows[n] for n in contract["expected_staged_inputs"]},
        original_source=contract["original_source"],original_Owner=contract["original_Owner"],
        source_and_Owner_bytes_received_in_this_profile=False,
        actual_native_ELF_bytes_received_in_this_profile=False,
        reported_image_identity_to_check_in_complete_original_binding_report=contract["reported_native_image"],
        original_manifest=contract["manifest"],whole_original_ZIP=contract["zip"],
        whole_original_XZ=contract["archive"],whole_decoded_original_TAR=xz["expanded"],
        every_original_member_SHA256_recomputed=True,complete_staged_file_bytes_rehashed=True,
        complete_original_selection=contract["fixed_actual_selection"],window=window,
        native_executed=False,Torch_executed=False,archived_code_executed=False,qualification="HOLD")
    dump(output/"complete-original-source-binding.json",binding)
    if "application/report.json" in chosen:
        application=parse(stable(output/"selected/application/report.json",
                                 rows["application/report.json"]["identity"])[0])
        need(application["schema"]=="heptatorch.rankn-f32-dag22-saved6-native3445.application.v1"
             and application["status"]==contract["original_bounded_status"]
             and application["qualification"]==contract["original_bounded_qualification"]
             and application["native_executed"] is True and application["Torch_executed"] is True
             and application["full_pytorch_rewrite_complete"] is False
             and application["runtime_qualified"] is False
             and application["bounded_declared22_finite_matmul_qualified"] is True,
             "entire original Saved6 application report retains its exact original bounded scope")
    return chosen,window,zipped,xz,tar

def planned_parts(D, raw, prefix, role, limits):
    parts,encoded=[],0
    for index,start in enumerate(range(0,max(1,len(raw)),limits["maximum_part_bytes"])):
        part=raw[start:start+limits["maximum_part_bytes"]]
        member=prefix+"/part-"+("%04d"%index)+".bin"
        need(len(part)<=limits["maximum_original_stream_bytes"],"unchanged original per-stream extent")
        chunks=D.binary_chunks(member,part,role)
        chars=sum(len(row["encoded"]) for row in chunks)
        need(chunks and all(len(row["encoded"])<=limits["chunk_characters"] for row in chunks),
             "all original16KiB complete zlib/base64 chunk intervals")
        parts.append(dict(index=index,start=start,end=start+len(part),member=member,
            identity=identity(part),compressed_identity=chunks[0]["compressed_identity"],
            chunk_count=len(chunks),encoded_characters=chars))
        encoded+=chars
    return parts,encoded

def emit_planned_parts(D, raw, parts, role):
    observed,cursor=0,0
    for index,part in enumerate(parts):
        value=raw[part["start"]:part["end"]]
        need(part["index"]==index and part["start"]==cursor and identity(value)==part["identity"],
             "all complete original bytes in exact contiguous intervals")
        chunks=D.binary_chunks(part["member"],value,role)
        need(len(chunks)==part["chunk_count"]
             and sum(len(row["encoded"]) for row in chunks)==part["encoded_characters"]
             and chunks[0]["compressed_identity"]==part["compressed_identity"],
             "whole original compressed bytes and complete chunk metadata unchanged")
        for row in chunks:
            print(json.dumps(row,sort_keys=True,separators=(",",":"),allow_nan=False),flush=True)
            observed+=len(row["encoded"])
        cursor=part["end"]
    need(cursor==len(raw),"complete original byte stream EOF")
    return observed

def export_paths(D, contract, paths, selected, selected_readback, output, window, scope):
    need(scope in ("body","selection-diagnostic") and len(paths)==len(set(paths)),
         "one exact complete byte export population")
    need(set(selected_readback)==set(selected),"all complete selected saved-file bindings")
    limits=contract["limits"]
    prefix=PREFIX+"window-"+str(window["index"])+"/"+scope
    role="saved6-native22-"+scope+"-complete-byte-part"
    records,total,encoded=[],0,0
    for ordinal,name in enumerate(paths):
        if name.startswith("selected/"):
            original_name=name[len("selected/"):]
            need(original_name in selected_readback,"only exact selected original file paths")
            original=selected_readback[original_name]
            raw,physical=stable(output/name,original["identity"])
            need({key:str(value) for key,value in physical.items()}==original["current_transport_physical"],
                 "same entire selected file and all original receiving physical fields")
        else:
            original_name=None
            expected=contract["manifest"] if name=="complete-original-manifest.json" else (
                contract["checksums"] if name=="original-checksums.json" else (
                contract["fixed_actual_selection"] if name=="complete-selection-diagnostic.json" else None))
            raw,physical=stable(output/name,expected)
        need(original_member_within_limit(contract,original_name,identity(raw)),
             "unchanged original report bound or exact manifest/path/whole-identity exception")
        parts,chars=planned_parts(D,raw,prefix+"/files/"+("%04d"%ordinal),role,limits)
        total+=len(raw)
        encoded+=chars
        records.append(dict(ordinal=ordinal,path=name,identity=identity(raw),
            physical={key:str(value) for key,value in physical.items()},part_count=len(parts),parts=parts,
            complete_original_bytes_preserved=True,byte_encoding="raw"))
    inventory=dict(schema="heptatorch.saved6-native22.application-body-window.complete-export.v1",
        status="COMPLETE_ORIGINAL_REPORT_WINDOW_EXPORT_PLAN" if scope=="body" else
               "COMPLETE_ORIGINAL_SELECTION_FAILURE_DIAGNOSTIC_PLAN",
        scope=scope,window=window,whole_original_selection=contract["fixed_actual_selection"],
        original_run=contract["run_id"],original_job=contract["job_id"],original_head=contract["run_head"],
        original_attempt=1,original_artifact=contract["artifact_id"],whole_original_ZIP=contract["zip"],
        whole_original_manifest=contract["manifest"],whole_original_XZ=contract["archive"],
        original_archive_member_count=contract["original_file_count"],
        files=records,file_count=len(records),complete_bytes=total,selected_original_members=selected,
        limits=limits,original_reports_truncated=False,original_bytes_changed=False,
        archived_code_executed=False,native_executed=False,Torch_executed=False,
        all_original_report_windows_received=False,qualification="HOLD")
    inventory_name=scope+"-export-inventory.json"
    dump(output/inventory_name,inventory)
    inventory_raw,inventory_physical=stable(output/inventory_name)
    need(len(inventory_raw)<=limits["maximum_original_member_bytes"],
         "whole inventory remains within original ordinary-report bound")
    inventory_role="saved6-native22-"+scope+"-complete-inventory-part"
    inventory_parts,inventory_encoded=planned_parts(D,inventory_raw,prefix+"/inventory",inventory_role,limits)
    encoded+=inventory_encoded
    root=dict(schema="heptatorch.saved6-native22.complete-inventory-byte-root.v1",
        status="COMPLETE_ORIGINAL_WINDOW_INVENTORY_BYTE_ROOT",scope=scope,window=window,
        original_run=contract["run_id"],original_job=contract["job_id"],original_head=contract["run_head"],
        original_artifact=contract["artifact_id"],whole_original_manifest=contract["manifest"],
        whole_original_selection=contract["fixed_actual_selection"],
        inventory=identity(inventory_raw),physical={key:str(value) for key,value in inventory_physical.items()},
        part_count=len(inventory_parts),parts=inventory_parts,
        complete_raw_report_bytes=total,complete_exported_files=len(records),
        all_original_inventory_bytes_preserved=True,qualification="HOLD")
    root_name=scope+"-export-inventory-root.json"
    dump(output/root_name,root)
    root_raw,root_physical=stable(output/root_name)
    need(len(root_raw)<=limits["maximum_part_bytes"],"one complete bounded inventory root")
    initial=D.binary_chunks(prefix+"/export-inventory-root.json",root_raw,
                            "saved6-native22-"+scope+"-complete-inventory-root")
    encoded+=sum(len(row["encoded"]) for row in initial)
    need(total+len(inventory_raw)+len(root_raw)<=limits["maximum_total_export_bytes"]
         and encoded<=limits["maximum_encoded_characters"],
         "all raw and encoded bytes planned within unchanged total limits before emission")
    for row in initial:
        print(json.dumps(row,sort_keys=True,separators=(",",":"),allow_nan=False),flush=True)
    observed=sum(len(row["encoded"]) for row in initial)
    observed+=emit_planned_parts(D,inventory_raw,inventory_parts,inventory_role)
    need(stable(output/inventory_name,identity(inventory_raw))==(inventory_raw,inventory_physical),
         "complete original inventory unchanged through all bounded parts")
    for record in records:
        raw,physical=stable(output/record["path"],record["identity"])
        need({key:str(value) for key,value in physical.items()}==record["physical"],
             "whole saved report and all physical observations unchanged before export")
        observed+=emit_planned_parts(D,raw,record["parts"],role)
        need(stable(output/record["path"],record["identity"])==(raw,physical),
             "whole saved original report unchanged through export EOF")
    need(observed==encoded and stable(output/root_name,identity(root_raw))==(root_raw,root_physical),
         "all planned encoded characters and entire inventory root unchanged")
    return dict(inventory_root=identity(root_raw),inventory=identity(inventory_raw),
        inventory_parts=len(inventory_parts),complete_files=len(records),
        complete_original_selected_files=len(selected),complete_bytes=total,
        complete_parts=sum(row["part_count"] for row in records),
        encoded_characters=encoded,scope=scope,window=window)

def export_failed_window_diagnostic(D, contract, output, window):
    return export_paths(D,contract,["complete-original-manifest.json",
        "complete-selection-diagnostic.json","complete-window-selection.json"],
        [],{},output,window,"selection-diagnostic")

def export_window(D, contract, selected, output, window):
    paths=["source-admission/report.json","source-admission/controls.json",
           "complete-original-manifest.json","original-archive-readback.json","original-checksums.json",
           "complete-ZIP-readback.json","complete-XZ-readback.json","complete-TAR-readback.json",
           "complete-original-source-binding.json","complete-selected-file-readback.json",
           "complete-selection-diagnostic.json","complete-window-selection.json","complete-official-custody.json"]
    paths+=["official/"+phase+"/"+name+".json" for phase in ("before","after")
            for name in ("run","jobs","artifacts","artifact")]
    need(len(paths)==len(set(paths))==21,"all21 complete window metadata files once")
    paths+=["selected/"+name for name in selected]
    selected_readback=parse(stable(output/"complete-selected-file-readback.json")[0])
    return export_paths(D,contract,paths,selected,selected_readback,output,window,"body")

def verify_sources(source_inputs):
    for name,record in source_inputs.items():
        raw,physical=stable(ROOT/name,record["identity"])
        need({key:str(value) for key,value in physical.items()}==record["physical"],
             "whole executing source custody unchanged through complete original manifest receipt")
    return source_inputs

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--source-lock-sha256",required=True)
    parser.add_argument("--window",type=int,choices=(0,1,2),required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--cache",type=Path,required=True)
    args=parser.parse_args()
    output=args.output.resolve()
    cache=args.cache.resolve()
    need(not output.exists() and not cache.exists() and not output.is_relative_to(ROOT)
         and not cache.is_relative_to(ROOT) and not output.is_relative_to(cache)
         and not cache.is_relative_to(output),"fresh separate read-only report and transport directories")
    output.mkdir(parents=True,exist_ok=False)
    cache.mkdir(parents=True,exist_ok=False)
    result=dict(schema="heptatorch.saved6-native22.application-report-window.result.v1",
        status="FAIL_COMPLETE_ORIGINAL_SAVED6_NATIVE22_REPORT_WINDOW",
        window_index=args.window,native_executed=False,Torch_executed=False,compiler_executed=False,
        archived_code_executed=False,original_failure_reclassified=False,
        original_qualification_recomputed=False,selected_original_report_bodies_received=False,
        original_application_report_received=False,original_XZ_decoded=False,
        all_original_report_windows_received=False,qualification="HOLD")
    try:
        contract,Z,D,X,source_inputs=source_admission(args.source_lock_sha256,output)
        token=os.environ["GH_TOKEN"]
        before,before_proof=official(D,contract,token,output/"official/before")
        zip_path=cache/"complete-original.zip"
        D.download(contract,token,zip_path)
        selected,window,zipped,xz,tar=archive(Z,D,X,contract,zip_path,cache,output,args.window)
        after,after_proof=official(D,contract,token,output/"official/after")
        need(before==after and before_proof==after_proof,"all complete original official metadata unchanged")
        verify_sources(source_inputs)
        dump(output/"complete-official-custody.json",dict(before=before_proof,after=after_proof,
             complete_original_metadata_equal=True,complete_fixed_source_inputs=source_inputs))
        transferred=export_window(D,contract,selected,output,window)
        result.update(status="PASS_COMPLETE_ORIGINAL_SAVED6_NATIVE22_REPORT_WINDOW_BYTES_ONLY",
            window=window,original_run=contract["run_id"],original_job=contract["job_id"],
            original_head=contract["run_head"],original_artifact=contract["artifact_id"],
            whole_original_ZIP=contract["zip"],whole_original_XZ=contract["archive"],
            whole_original_manifest=contract["manifest"],whole_decoded_original_TAR=xz["expanded"],
            complete_original_archive_members=tar["original_file_count"],
            complete_original_archive_file_bytes=tar["original_file_bytes"],
            whole_original_selection=contract["fixed_actual_selection"],
            selected_file_count=len(selected),selected_total_bytes=window["file_bytes"],
            selected_original_report_bodies_received=True,
            original_application_report_received="application/report.json" in selected,
            original_XZ_decoded=True,complete_export=transferred,
            actual_native_ELF_bytes_exported=False)
    except BaseException as error:
        result["failure"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
        raise
    finally:
        dump(output/"result.json",result)
        print(json.dumps(result,sort_keys=True,separators=(",",":"),allow_nan=False),flush=True)


if __name__=="__main__":
    main()
