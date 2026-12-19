#!/usr/bin/env python3
"""Receive two exhaustive windows of exact Bool25 reports; never execute archived code."""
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
NAMESPACE = "tools/bool25_application_archive_receive_windows_v1"
CONTRACT_PIN = {"bytes":22934,"sha256":"040ab689992f6cb1df62269bb6550d093acd605ed734f6943be033f5e1e0a532"}
PREFIX = "bool25-application-report-receive/"

def need(value, message):
    if not value:
        raise ValueError("fixed Bool25 application report receipt: " + message)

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
    need(lock["schema"] == "heptatorch.bool25.application-archive-receive.source-lock.v1",
         "fixed separate application receipt source profile")
    inputs = {}
    for name, pin in lock["files"].items():
        need(name.startswith(NAMESPACE+"/") and Path(name).as_posix() == name
             and ".." not in Path(name).parts, "one fixed receiving source path")
        raw, physical = stable(ROOT/name,pin)
        if name.endswith(".py"):
            compile(raw,str(ROOT/name),"exec",dont_inherit=True,optimize=0)
        inputs[name] = dict(identity=identity(raw),physical={k:str(v) for k,v in physical.items()})
    contract = parse(stable(HERE/"source-contract.json",CONTRACT_PIN)[0])
    need(contract["run_id"] == 50443446004 and contract["run_head"] == "bcd7d37aefcdc01b2b15485387492e7e54957ec5"
         and contract["repository"] == "TrillionniumFoundation/HeptaTorch"
         and contract["original_file_count"] == 58420
         and contract["original_file_bytes"] == 3336315337,
         "exact completed Bool25 execution and entire original archive census")
    need(os.environ["GITHUB_REPOSITORY"] == contract["repository"]
         and os.environ["GITHUB_WORKFLOW_REF"].split("@",1)[0] ==
             contract["repository"]+"/"+contract["current_workflow"],
         "current read-only receipt workflow repository and path")
    for name in ("run","jobs","artifacts"):
        stable(HERE/("original-"+name+".json"),contract["original_snapshot_pins"][name])
    workflow=parse(stable(HERE/"original-workflow.json",contract["original_workflow_source"])[0])
    script=workflow["jobs"]["native"]["steps"][3]["run"]
    marker="python3.12 -I -S -B - <<'PY'\n"
    need(script.count(marker)==1 and script.endswith("PY\n"),"complete original workflow pin-check Python body")
    body=script.split(marker,1)[1][:-3]
    assignments=[node for node in ast.parse(body).body if isinstance(node,ast.Assign)
                 and len(node.targets)==1 and isinstance(node.targets[0],ast.Name)
                 and node.targets[0].id=="expected"]
    need(len(assignments)==1,"one original literal complete54-input workflow map")
    original_pins=ast.literal_eval(assignments[0].value)
    expected={}
    for name,pin in original_pins.items():
        if name.startswith(".source/"):
            continue
        if name.startswith(".toolchain/affinity3434-reference-base/"):
            name=name[len(".toolchain/affinity3434-reference-base/"):]
        expected["staged-repository/"+name]=pin
    need(len(original_pins)==54 and len(expected)==47 and expected==contract["expected_staged_inputs"],
         "all47 staged identities derived from the full original54-input workflow literal")
    application=parse(stable(HERE/"original-application-contract.json",contract["original_application_contract"])[0])
    need(application["source"]==contract["original_source"] and application["source_functions"]==3435
         and application["planned_population"]["public_frames"]==52
         and application["planned_population"]["whole_owner_reads"]==64
         and application["planned_population"]["complete_tensor_comparisons"]==10
         and application["existing_image_reuse"]["original_failed_run"]==contract["original_failed_application_run"],
         "complete original native/reference bounded population and preserved failed source run")
    stable(HERE/"original-job.log",contract["original_complete_log"])
    loader = lambda name: module("bool25_receipt_"+name,HERE/(name+".py"),lock["files"][NAMESPACE+"/"+name+".py"])
    Z, D, X = loader("original_zip_receiver"), loader("original_download"), loader("archive_xz")
    controls = dict(ZIP=Z.receiver_controls(),XZ_PAX=X.controls())
    dump(output/"source-admission/controls.json",controls)
    report = dict(schema="heptatorch.bool25.application-archive-receive.source-admission.v1",
        status="PASS_FIXED_BOOL25_APPLICATION_RECEIVER_SOURCE_ONLY",
        complete_fixed_inputs=inputs,source_lock=identity(lock_raw),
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
    need(artifacts["total_count"] == len(artifacts["artifacts"]) == 1
         and artifacts["artifacts"][0] == artifact == contract["complete_fixed_artifact"],
         "complete exact original artifact page and independent artifact endpoint")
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

def selection_diagnostic(D, contract, rows, chosen, output, bounds):
    records=[dict(path=name,identity=rows[name]["identity"]) for name in sorted(chosen)]
    plan=dict(schema="heptatorch.bool25.complete-selection-diagnostic.v1",
        status="ORIGINAL_SELECTION_BOUND_FAILURE_PRESERVED",
        original_manifest=contract["manifest"],whole_original_ZIP=contract["zip"],
        chosen_files=records,chosen_file_count=len(records),
        chosen_total_bytes=sum(r["identity"]["bytes"] for r in records),
        chosen_maximum_member_bytes=max((r["identity"]["bytes"] for r in records),default=0),
        failed_bounds=sorted(k for k,v in bounds.items() if not v),
        complete_bounds=bounds,unchanged_limits=contract["limits"],
        original_selection_unchanged=True,qualification="HOLD")
    dump(output/"complete-selection-diagnostic.json",plan)
    paths=["complete-original-manifest.json","complete-selection-diagnostic.json"]
    files,total,encoded=[],0,0
    for name in paths:
        expected=contract["manifest"] if name=="complete-original-manifest.json" else None
        raw,physical=stable(output/name,expected)
        need(len(raw)<=contract["manifest"]["bytes"]+65536,"complete diagnostic bounded by fixed original manifest extent")
        parts=[]
        for index,start in enumerate(range(0,max(1,len(raw)),contract["limits"]["maximum_part_bytes"])):
            value=raw[start:start+contract["limits"]["maximum_part_bytes"]]
            member="bool25-selection-diagnostic/"+name+"/part-"+("%04d"%index)+".bin"
            chunks=D.binary_chunks(member,value,"bool25-complete-selection-diagnostic-byte-part")
            chars=sum(len(c["encoded"]) for c in chunks)
            need(chunks and all(len(c["encoded"])<=contract["limits"]["chunk_characters"] for c in chunks),
                 "unchanged bounded original diagnostic chunks")
            parts.append(dict(index=index,start=start,end=start+len(value),member=member,
                identity=identity(value),compressed_identity=chunks[0]["compressed_identity"],
                chunk_count=len(chunks),encoded_characters=chars))
            encoded+=chars
        total+=len(raw)
        files.append(dict(path=name,identity=identity(raw),
            physical={k:str(v) for k,v in physical.items()},parts=parts))
    inventory=dict(schema="heptatorch.bool25.complete-selection-diagnostic-export.v1",
        status="COMPLETE_ORIGINAL_MANIFEST_AND_SELECTION_DIAGNOSTIC",
        files=files,file_count=len(files),complete_bytes=total,
        encoded_characters=encoded,original_run=contract["run_id"],
        original_artifact=contract["artifact_id"],original_manifest=contract["manifest"],
        original_failed_bound_preserved=True,qualification="HOLD")
    need(encoded<=contract["limits"]["maximum_encoded_characters"],
         "complete diagnostic transport planned before any emission")
    dump(output/"complete-selection-diagnostic-export.json",inventory)
    print(json.dumps(inventory,sort_keys=True,separators=(",",":"),allow_nan=False),flush=True)
    emitted=0
    for record in files:
        raw,physical=stable(output/record["path"],record["identity"])
        need({k:str(v) for k,v in physical.items()}==record["physical"],"same complete original diagnostic file")
        cursor=0
        for part in record["parts"]:
            value=raw[part["start"]:part["end"]]
            need(part["start"]==cursor and identity(value)==part["identity"],"all original diagnostic bytes once")
            chunks=D.binary_chunks(part["member"],value,"bool25-complete-selection-diagnostic-byte-part")
            need(len(chunks)==part["chunk_count"] and chunks[0]["compressed_identity"]==part["compressed_identity"]
                 and sum(len(c["encoded"]) for c in chunks)==part["encoded_characters"],
                 "complete original compressed diagnostic bytes unchanged")
            for chunk in chunks:
                print(json.dumps(chunk,sort_keys=True,separators=(",",":"),allow_nan=False),flush=True)
                emitted+=len(chunk["encoded"])
            cursor=part["end"]
        need(cursor==len(raw) and stable(output/record["path"],record["identity"])==(raw,physical),
             "complete original diagnostic file unchanged through EOF")
    need(emitted==encoded,"complete diagnostic encoded extent")
    return inventory

def original_member_within_limit(contract, name, actual):
    if actual["bytes"] <= contract["limits"]["maximum_original_member_bytes"]:
        return True
    exception = contract["exact_original_member_size_exception"]
    return (exception["manifest"] == contract["manifest"]
            and name == exception["path"]
            and actual == exception["identity"])

def select(contract, rows, D, output):
    chosen=set(contract["required_original_members"])
    need(chosen <= set(rows), "all exact required original application reports are present")
    recipe=contract["additional_original_selection"]
    for name in rows:
        if (name.startswith(recipe["all_native_files_below"])
            or name.startswith(recipe["all_process_receipts_below"])
            or name.startswith(recipe["source_process_receipts_below"])
            or (name.startswith(recipe["reference_custody_json_below"])
                and name.endswith((".json",".jsonl")))):
            chosen.add(name)
    limits=contract["limits"]
    bounds=dict(selected_file_count=len(chosen)<=limits["maximum_selected_file_count"],
        original_member_bytes=all(original_member_within_limit(contract,n,rows[n]["identity"]) for n in chosen),
        selected_original_bytes=sum(rows[n]["identity"]["bytes"] for n in chosen)<=limits["maximum_selected_original_bytes"])
    if not all(bounds.values()):
        selection_diagnostic(D,contract,rows,chosen,output,bounds)
    need(all(bounds.values()),
         "bounded complete original reports and native wire/Owner bytes; no partial fields")
    need(not any(n.startswith("application/cold-binding/images/") or
                 n.startswith("application/private-file-snapshots/") for n in chosen),
         "report receipt contains no native executable or installed-library byte snapshots")
    return sorted(chosen)

def archive(Z, D, X, contract, zip_path, cache, output):
    raw, _ = stable(zip_path,contract["zip"])
    known={"evidence.tar.xz":contract["archive"],"manifest.json":contract["manifest"],
           "checksums.json":contract["checksums"]}
    zipped=Z.whole_zip(raw,contract["zip_members"],known,
                       contract["limits"]["maximum_outer_member_bytes"],cache/"ZIP")
    del raw
    dump(output/"complete-ZIP-readback.json",zipped)
    outer=cache/"ZIP/complete-members"
    manifest_raw,_=stable(outer/"manifest.json",contract["manifest"])
    need(len(manifest_raw)<=contract["limits"]["maximum_manifest_bytes"],"entire fixed original manifest extent")
    manifest=parse(manifest_raw)
    rows=X.validate_manifest(manifest,contract["original_file_count"],contract["original_file_bytes"])
    checksums=parse(stable(outer/"checksums.json",contract["checksums"])[0])
    readback_raw,_=stable(outer/"readback.json",zipped["complete_members"]["readback.json"]["identity"])
    readback=parse(readback_raw)
    need(checksums==dict(archive=contract["archive"],manifest=contract["manifest"])
         and readback==contract["complete_original_archive_readback"],
         "whole original archive checksums and complete original readback report")
    for name,pin in contract["expected_staged_inputs"].items():
        need(name in rows and rows[name]["identity"]==pin,"every complete fixed original staged input: "+name)
    source_names=["reconstructed-source/aggregate.hepta"]+[
        "application/cold-binding/images/"+side+"/runtime.hepta" for side in ("a","b")]
    need(all(name in rows and rows[name]["identity"]==contract["original_source"] for name in source_names),
         "same exact original3435 whole source and both actual application source copies")
    write(output/"complete-original-manifest.json",manifest_raw)
    chosen=select(contract,rows,D,output)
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
    binding=dict(schema="heptatorch.bool25.application-original-source-bindings.v1",
        status="PASS_ALL47_ORIGINAL_STAGED_INPUTS_AND_FULL3435_SOURCE_BYTES_ONLY",
        complete_expected_staged_inputs=contract["expected_staged_inputs"],
        complete_actual_original_staged_rows={n:rows[n] for n in contract["expected_staged_inputs"]},
        complete_actual_original_source_rows={n:rows[n] for n in source_names},
        original_manifest=contract["manifest"],whole_original_ZIP=contract["zip"],
        whole_original_XZ=contract["archive"],whole_decoded_original_TAR=xz["expanded"],
        every_original_member_SHA256_recomputed=True,
        native_executed=False,Torch_executed=False,archived_code_executed=False,qualification="HOLD")
    dump(output/"complete-original-source-binding.json",binding)
    application=parse(stable(output/"selected/application/report.json")[0])
    need(application["status"]==contract["original_bounded_status"]
         and application["qualification"]==contract["original_bounded_qualification"]
         and application["native_executed"] is True and application["Torch_executed"] is True
         and application["original_failure_reclassified"] is False
         and application["full_pytorch_rewrite_complete"] is False
         and application["runtime_qualified"] is False,
         "complete original application report retains its exact bounded scope")
    return chosen,zipped,xz,tar

def export(D, contract, selected, output):
    paths=["source-admission/report.json","source-admission/controls.json",
           "complete-original-manifest.json","original-archive-readback.json","original-checksums.json",
           "complete-ZIP-readback.json","complete-XZ-readback.json","complete-TAR-readback.json",
           "complete-original-source-binding.json","complete-selected-file-readback.json","complete-official-custody.json"]
    paths += ["official/"+phase+"/"+name+".json" for phase in ("before","after")
              for name in ("run","jobs","artifacts","artifact")]
    paths += ["selected/"+name for name in selected]
    need(len(paths)==len(set(paths)),"complete original and receiving reports each selected once")
    limits=contract["limits"]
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
            expected=contract["manifest"] if name=="complete-original-manifest.json" else (
                contract["checksums"] if name=="original-checksums.json" else None)
            raw,physical=stable(output/name,expected)
        need(original_member_within_limit(contract,
                 name[len("selected/"):] if name.startswith("selected/") else None, identity(raw)),
             "whole report size bound or exact original manifest/path/identity exception without field removal")
        parts=[]
        for index,start in enumerate(range(0,max(1,len(raw)),limits["maximum_part_bytes"])):
            part=raw[start:start+limits["maximum_part_bytes"]]
            member=PREFIX+"files/"+("%04d"%ordinal)+"/part-"+("%04d"%index)+".bin"
            need(len(part)<=limits["maximum_original_stream_bytes"],"unchanged original per-stream extent")
            chunks=D.binary_chunks(member,part,"bool25-application-complete-byte-part")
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
    inventory=dict(schema="heptatorch.bool25.application-archive-receive.complete-export.v1",
        status="COMPLETE_BOOL25_APPLICATION_REPORT_BYTE_EXPORT_PLAN",
        original_run=contract["run_id"],original_job=contract["job_id"],original_head=contract["run_head"],
        original_attempt=1,original_artifact=contract["artifact_id"],whole_original_ZIP=contract["zip"],
        whole_original_manifest=contract["manifest"],whole_original_XZ=contract["archive"],
        original_archive_member_count=contract["original_file_count"],files=records,file_count=len(records),
        complete_bytes=total,selected_original_members=selected,limits=limits,
        original_reports_truncated=False,original_bytes_changed=False,
        compiler_executed=False,native_executed=False,Torch_executed=False,
        archived_code_executed=False,qualification="HOLD")
    dump(output/"export-inventory.json",inventory)
    inventory_raw,_=stable(output/"export-inventory.json")
    need(len(inventory_raw)<=limits["maximum_part_bytes"],"complete inventory in one bounded original stream")
    initial=D.binary_chunks(PREFIX+"export-inventory.json",inventory_raw,"bool25-application-complete-export-inventory")
    encoded += sum(len(x["encoded"]) for x in initial)
    transport_bounds=dict(total_export_bytes=total+len(inventory_raw)<=limits["maximum_total_export_bytes"],
        encoded_characters=encoded<=limits["maximum_encoded_characters"])
    if not all(transport_bounds.values()):
        metadata_encoded=sum(len(row["encoded"]) for row in initial)
        need(metadata_encoded<=limits["maximum_encoded_characters"],
             "complete inventory diagnostic alone preserves original encoded bound")
        diagnostic=dict(schema="heptatorch.bool25.complete-transport-bound-diagnostic.v1",
            status="ORIGINAL_BOOL25_EXPORT_BOUND_FAILURE_PRESERVED",
            complete_inventory=identity(inventory_raw),inventory_member=PREFIX+"export-inventory.json",
            inventory_role="bool25-application-complete-export-inventory",
            inventory_compressed_identity=initial[0]["compressed_identity"],
            inventory_chunks=len(initial),inventory_encoded_characters=metadata_encoded,
            complete_original_report_file_count=len(records),complete_original_report_bytes=total,
            total_export_bytes_including_inventory=total+len(inventory_raw),
            total_encoded_characters=encoded,complete_bounds=transport_bounds,
            failed_bounds=[name for name,value in transport_bounds.items() if not value],
            original_limits=limits,original_archive_member_count=contract["original_file_count"],
            whole_original_ZIP=contract["zip"],whole_original_manifest=contract["manifest"],
            original_run=contract["run_id"],original_job=contract["job_id"],
            original_head=contract["run_head"],original_artifact=contract["artifact_id"],
            original_report_payload_emitted=False,original_acceptance_changed=False,
            archived_code_executed=False,native_executed=False,Torch_executed=False,
            qualification="HOLD")
        dump(output/"transport-bound-diagnostic.json",diagnostic)
        print(json.dumps(diagnostic,sort_keys=True,separators=(",",":")),flush=True)
        for row in initial:
            print(json.dumps(row,sort_keys=True,separators=(",",":")),flush=True)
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
            chunks=D.binary_chunks(part["member"],value,"bool25-application-complete-byte-part")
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

def choose_export_window(contract, paths, records, selected, window_index):
    plan=contract["two_window_export"]
    need(type(window_index) is int and window_index in (0,1),
         "one of the two separately bounded whole-file windows")
    basis_raw,_=stable(HERE/"original-failed-export-inventory.json",plan["complete_original_failed_inventory"])
    diagnostic_raw,_=stable(HERE/"original-transport-bound-diagnostic.json",plan["complete_original_failed_diagnostic"])
    basis,diagnostic=parse(basis_raw),parse(diagnostic_raw)
    need(basis["schema"]=="heptatorch.bool25.application-archive-receive.complete-export.v1"
         and basis["status"]=="COMPLETE_BOOL25_APPLICATION_REPORT_BYTE_EXPORT_PLAN"
         and basis["original_run"]==contract["run_id"]
         and basis["original_job"]==contract["job_id"]
         and basis["original_head"]==contract["run_head"]
         and basis["original_artifact"]==contract["artifact_id"]
         and basis["original_attempt"]==1
         and basis["whole_original_ZIP"]==contract["zip"]
         and basis["whole_original_XZ"]==contract["archive"]
         and basis["whole_original_manifest"]==contract["manifest"]
         and basis["original_archive_member_count"]==contract["original_file_count"]
         and basis["limits"]==contract["limits"],
         "complete fixed historical export inventory and original archive identity")
    need(diagnostic["status"]=="ORIGINAL_BOOL25_EXPORT_BOUND_FAILURE_PRESERVED"
         and diagnostic["complete_inventory"]==identity(basis_raw)
         and diagnostic["original_limits"]==contract["limits"]
         and diagnostic["failed_bounds"]==["encoded_characters"]
         and diagnostic["complete_bounds"]==dict(encoded_characters=False,total_export_bytes=True)
         and diagnostic["original_report_payload_emitted"] is False
         and diagnostic["original_acceptance_changed"] is False,
         "the original global transport failure remains a failure")
    old=basis["files"]
    need(len(old)==basis["file_count"]==len(paths)==len(records)==206
         and len(selected)==187 and selected==basis["selected_original_members"]
         and [row["ordinal"] for row in old]==list(range(206))
         and paths==[row["path"] for row in old]
         and len(set(paths))==206,
         "all original206 paths retain their exact complete order")
    old_encoded=sum(part["encoded_characters"] for row in old for part in row["parts"])
    need(sum(row["identity"]["bytes"] for row in old)==basis["complete_bytes"]==225516217
         and old_encoded==41168068
         and diagnostic["inventory_encoded_characters"]==76180
         and old_encoded+diagnostic["inventory_encoded_characters"]==diagnostic["total_encoded_characters"]==41244248
         and diagnostic["total_encoded_characters"]>contract["limits"]["maximum_encoded_characters"],
         "actual historical encoded overflow without changing its original gate")
    for ordinal,(current,previous) in enumerate(zip(records,old)):
        need(current["ordinal"]==previous["ordinal"]==ordinal
             and current["path"]==previous["path"]==paths[ordinal],
             "whole current file aligned with the fixed historical ordinal")
        if current["path"].startswith("selected/"):
            need(current["identity"]==previous["identity"],
                 "every selected original file keeps its whole manifest-bound identity")
    need(plan["windows"]==[dict(index=0,start=0,end=188),dict(index=1,start=188,end=206)]
         and plan["whole_file_count"]==206 and plan["complete_original_selected_count"]==187
         and plan["original_global_failure_reclassified"] is False
         and plan["limits_unchanged"] is True,
         "fixed disjoint exhaustive two-window contract")
    window=plan["windows"][window_index]
    chosen=records[window["start"]:window["end"]]
    need(len(chosen)==window["end"]-window["start"]
         and [row["ordinal"] for row in chosen]==list(range(window["start"],window["end"])),
         "each window retains complete files with original global ordinals")
    return chosen,window

def export_window(D, contract, selected, output, window_index):
    paths=["source-admission/report.json","source-admission/controls.json",
           "complete-original-manifest.json","original-archive-readback.json","original-checksums.json",
           "complete-ZIP-readback.json","complete-XZ-readback.json","complete-TAR-readback.json",
           "complete-original-source-binding.json","complete-selected-file-readback.json","complete-official-custody.json"]
    paths += ["official/"+phase+"/"+name+".json" for phase in ("before","after")
              for name in ("run","jobs","artifacts","artifact")]
    paths += ["selected/"+name for name in selected]
    need(len(paths)==len(set(paths)),"complete original and receiving reports each selected once")
    limits=contract["limits"]
    prefix=PREFIX+"window-"+str(window_index)+"/"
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
            expected=contract["manifest"] if name=="complete-original-manifest.json" else (
                contract["checksums"] if name=="original-checksums.json" else None)
            raw,physical=stable(output/name,expected)
        need(original_member_within_limit(contract,
                 name[len("selected/"):] if name.startswith("selected/") else None, identity(raw)),
             "whole report size bound or exact original manifest/path/identity exception without field removal")
        parts=[]
        for index,start in enumerate(range(0,max(1,len(raw)),limits["maximum_part_bytes"])):
            part=raw[start:start+limits["maximum_part_bytes"]]
            member=prefix+"files/"+("%04d"%ordinal)+"/part-"+("%04d"%index)+".bin"
            need(len(part)<=limits["maximum_original_stream_bytes"],"unchanged original per-stream extent")
            chunks=D.binary_chunks(member,part,"bool25-application-complete-byte-part")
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
    records,window=choose_export_window(contract,paths,records,selected,window_index)
    total=sum(row["identity"]["bytes"] for row in records)
    encoded=sum(part["encoded_characters"] for row in records for part in row["parts"])
    inventory=dict(schema="heptatorch.bool25.application-archive-receive.window-export.v1",
        status="COMPLETE_BOOL25_APPLICATION_REPORT_WINDOW_BYTE_EXPORT_PLAN",
        original_run=contract["run_id"],original_job=contract["job_id"],original_head=contract["run_head"],
        original_attempt=1,original_artifact=contract["artifact_id"],whole_original_ZIP=contract["zip"],
        whole_original_manifest=contract["manifest"],whole_original_XZ=contract["archive"],
        original_archive_member_count=contract["original_file_count"],files=records,file_count=len(records),
        window_index=window_index,window=window,window_count=2,whole_file_count=206,
        original_failed_global_inventory=contract["two_window_export"]["complete_original_failed_inventory"],
        original_failed_global_diagnostic=contract["two_window_export"]["complete_original_failed_diagnostic"],
        original_global_failure_reclassified=False,all187_original_files_revalidated=True,
        current_window_inventory_measured=True,complete_original_order=[row["path"] for row in parse(stable(HERE/"original-failed-export-inventory.json",contract["two_window_export"]["complete_original_failed_inventory"])[0])["files"]],
        complete_bytes=total,selected_original_members=selected,limits=limits,
        original_reports_truncated=False,original_bytes_changed=False,
        compiler_executed=False,native_executed=False,Torch_executed=False,
        archived_code_executed=False,qualification="HOLD")
    dump(output/"export-inventory.json",inventory)
    inventory_raw,_=stable(output/"export-inventory.json")
    need(len(inventory_raw)<=limits["maximum_part_bytes"],"complete inventory in one bounded original stream")
    initial=D.binary_chunks(prefix+"export-inventory.json",inventory_raw,"bool25-application-complete-export-inventory")
    encoded += sum(len(x["encoded"]) for x in initial)
    transport_bounds=dict(total_export_bytes=total+len(inventory_raw)<=limits["maximum_total_export_bytes"],
        encoded_characters=encoded<=limits["maximum_encoded_characters"])
    if not all(transport_bounds.values()):
        metadata_encoded=sum(len(row["encoded"]) for row in initial)
        need(metadata_encoded<=limits["maximum_encoded_characters"],
             "complete inventory diagnostic alone preserves original encoded bound")
        diagnostic=dict(schema="heptatorch.bool25.complete-transport-bound-diagnostic.v1",
            status="CURRENT_BOOL25_WINDOW_EXPORT_BOUND_FAILURE",
            window_index=window_index,window=window,whole_file_count=206,
            original_global_failure_reclassified=False,
            complete_inventory=identity(inventory_raw),inventory_member=prefix+"export-inventory.json",
            inventory_role="bool25-application-complete-export-inventory",
            inventory_compressed_identity=initial[0]["compressed_identity"],
            inventory_chunks=len(initial),inventory_encoded_characters=metadata_encoded,
            complete_original_report_file_count=len(records),complete_original_report_bytes=total,
            total_export_bytes_including_inventory=total+len(inventory_raw),
            total_encoded_characters=encoded,complete_bounds=transport_bounds,
            failed_bounds=[name for name,value in transport_bounds.items() if not value],
            original_limits=limits,original_archive_member_count=contract["original_file_count"],
            whole_original_ZIP=contract["zip"],whole_original_manifest=contract["manifest"],
            original_run=contract["run_id"],original_job=contract["job_id"],
            original_head=contract["run_head"],original_artifact=contract["artifact_id"],
            original_report_payload_emitted=False,original_acceptance_changed=False,
            archived_code_executed=False,native_executed=False,Torch_executed=False,
            qualification="HOLD")
        dump(output/"transport-bound-diagnostic.json",diagnostic)
        print(json.dumps(diagnostic,sort_keys=True,separators=(",",":")),flush=True)
        for row in initial:
            print(json.dumps(row,sort_keys=True,separators=(",",":")),flush=True)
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
            chunks=D.binary_chunks(part["member"],value,"bool25-application-complete-byte-part")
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
    return dict(inventory=identity(inventory_raw),window_index=window_index,window=window,
                whole_file_count=206,window_count=2,original_global_failure_reclassified=False,
                complete_files=len(records),
                complete_original_selected_files=len(selected),complete_bytes=total,
                complete_parts=sum(x["part_count"] for x in records),encoded_characters=encoded)

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--source-lock-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--cache",type=Path,required=True)
    parser.add_argument("--window",type=int,choices=(0,1),required=True)
    args=parser.parse_args()
    output=args.output.resolve()
    cache=args.cache.resolve()
    need(not output.exists() and not cache.exists() and not output.is_relative_to(ROOT)
         and not cache.is_relative_to(ROOT) and not output.is_relative_to(cache)
         and not cache.is_relative_to(output),"fresh separate read-only receipt and transport directories")
    output.mkdir(parents=True,exist_ok=False)
    cache.mkdir(parents=True,exist_ok=False)
    result=dict(schema="heptatorch.bool25.application-archive-receive.result.v1",
        status="FAIL_COMPLETE_ORIGINAL_BOOL25_WINDOW_RECEIPT",window_index=args.window,
        whole_report_windows_required=2,original_global_failure_reclassified=False,native_executed=False,
        Torch_executed=False,compiler_executed=False,archived_code_executed=False,
        original_failure_reclassified=False,original_qualification_recomputed=False,qualification="HOLD")
    try:
        contract,Z,D,X,source_inputs=source_admission(args.source_lock_sha256,output)
        token=os.environ["GH_TOKEN"]
        before,before_proof=official(D,contract,token,output/"official/before")
        zip_path=cache/"complete-original.zip"
        D.download(contract,token,zip_path)
        selected,zipped,xz,tar=archive(Z,D,X,contract,zip_path,cache,output)
        after,after_proof=official(D,contract,token,output/"official/after")
        need(before==after and before_proof==after_proof,"all complete original official metadata unchanged")
        for name,record in source_inputs.items():
            raw,physical=stable(ROOT/name,record["identity"])
            need({k:str(v) for k,v in physical.items()}==record["physical"],
                 "whole executing source custody unchanged through original archive read")
        dump(output/"complete-official-custody.json",dict(before=before_proof,after=after_proof,
             complete_original_metadata_equal=True,complete_fixed_source_inputs=source_inputs))
        transferred=export_window(D,contract,selected,output,args.window)
        result.update(status="PASS_COMPLETE_ORIGINAL_BOOL25_WINDOW_BYTES_ONLY",
            original_run=contract["run_id"],original_job=contract["job_id"],original_head=contract["run_head"],
            original_artifact=contract["artifact_id"],original_reported_application_status=contract["original_bounded_status"],
            original_reported_bounded_qualification=contract["original_bounded_qualification"],
            whole_original_ZIP=contract["zip"],whole_original_XZ=contract["archive"],
            whole_original_manifest=contract["manifest"],whole_decoded_original_TAR=xz["expanded"],
            complete_original_archive_members=tar["original_file_count"],
            complete_original_archive_file_bytes=tar["original_file_bytes"],
            complete_export=transferred,actual_native_ELF_bytes_exported=False)
    except BaseException as error:
        result["failure"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
        raise
    finally:
        dump(output/"result.json",result)
        print(json.dumps(result,sort_keys=True,separators=(",",":")),flush=True)

if __name__=="__main__":
    main()
