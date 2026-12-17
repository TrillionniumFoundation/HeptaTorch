#!/usr/bin/env python3
"""Authenticate the complete successful report artifact and relay every original report byte in bounded parts."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CONTRACT_ID = {"bytes":1698,"sha256":"7e4a2b18ea0b878dbe740015d150e81ceb92b2e2c4b1eafc5bb1bfb42b382a69"}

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
    need(contract["schema"] == "heptatorch.typed3104.whole-report-parts.v1"
         and contract["repository"] == os.environ["GITHUB_REPOSITORY"]
         and contract["part_bytes"] == 1048576, "fixed complete report-part scope")
    raw,own_stat = read_source(Path(__file__))
    retained = {contract_path:(contract_raw,contract_stat),Path(__file__).resolve():(raw,own_stat)}
    for key in ("helper","exporter"):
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

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "literal Python -I -S -B with assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase",choices=("prepare","part"),required=True)
    parser.add_argument("--index",type=int)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--zip",type=Path,required=True)
    args = parser.parse_args()
    output,zip_path = args.output.absolute(),args.zip.absolute()
    need(not output.exists() and not zip_path.exists(), "fresh complete receiver outputs")
    output.mkdir(parents=True)
    zip_path.parent.mkdir(parents=True,exist_ok=True)
    try:
        contract,helper,retained = sources(output)
        token = os.environ.pop("GITHUB_TOKEN")
        metadata = official(contract,helper,token,output)
        zip_fact = helper.download(contract,token,zip_path)
        del token
        selected,archive_proof = archive(zip_path,contract)
        raw,scope = validate(selected,contract,helper,retained)
        count = (len(raw)+contract["part_bytes"]-1)//contract["part_bytes"]
        need(1 <= count <= 64, "complete bounded part population")
        parts = [dict(index=index,offset=offset,**identity(raw[offset:offset+contract["part_bytes"]]))
                 for index,offset in enumerate(range(0,len(raw),contract["part_bytes"]))]
        need(sum(row["bytes"] for row in parts) == len(raw), "every original byte covered once")
        manifest = dict(schema="heptatorch.typed3104.complete-report-parts-manifest.v1",
            source_artifact=contract["artifact_id"],source_zip=zip_fact,source_run=contract["source_run"],
            source_job=contract["source_job"],source_head=contract["source_head"],
            original_member=contract["report_member"],complete_report=identity(raw),
            part_bytes=contract["part_bytes"],part_count=count,parts=parts,
            original_failure_scope=scope,report_fields_removed=False,report_summarized=False)
        manifest_raw = (json.dumps(manifest,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
        (output/"parts-manifest.json").write_bytes(manifest_raw)
        if args.phase == "prepare":
            need(args.index is None, "preparation selects no incomplete prefix")
            matrix = dict(include=[dict(part=index) for index in range(count)])
            with Path(os.environ["GITHUB_OUTPUT"]).open("a",encoding="utf-8") as stream:
                stream.write("matrix="+json.dumps(matrix,sort_keys=True,separators=(",",":"))+"\n")
            print(json.dumps(dict(status="COMPLETE_ORIGINAL_REPORT_PARTS_MANIFEST",
                manifest_identity=identity(manifest_raw),manifest=manifest),sort_keys=True),flush=True)
        else:
            need(args.index is not None and 0 <= args.index < count, "one exact original part index")
            part = parts[args.index]
            payload = raw[part["offset"]:part["offset"]+part["bytes"]]
            need(identity(payload) == dict(bytes=part["bytes"],sha256=part["sha256"]), "whole exact selected byte interval")
            member = "recovery-result.json.part-"+str(args.index).zfill(3)
            (output/member).write_bytes(payload)
            for record in helper.binary_chunks(member,payload,"complete_original_report_byte_interval"):
                record.update(whole_report_identity=manifest["complete_report"],manifest_identity=identity(manifest_raw),
                    part_index=args.index,part_count=count,part_offset=part["offset"],part_identity=identity(payload))
                print(json.dumps(record,sort_keys=True,separators=(",",":")),flush=True)
        receipt = dict(schema="heptatorch.typed3104.complete-report-part-readback.v1",
            status="PASS_WHOLE_ARTIFACT_AND_COMPLETE_REPORT_PART_READBACK",phase=args.phase,index=args.index,
            official_source=metadata,whole_ZIP=zip_fact,complete_archive_readback=archive_proof,
            complete_manifest=manifest,complete_manifest_identity=identity(manifest_raw),
            complete_receiver_sources=source_recheck(retained,output),
            archived_source_executed=False,native_executed_by_reader=False,Torch_executed_by_reader=False,
            original_failure_reclassified=False,failed_poststate_inferred=False,typed3104_qualified=False)
        save(output/"readback.json",receipt)
        print(json.dumps(dict(status=receipt["status"],phase=args.phase,index=args.index,
            report_bytes=len(raw),part_count=count,whole_report_identity=manifest["complete_report"],
            native_executed_by_reader=False,original_failure_reclassified=False),sort_keys=True),flush=True)
        return 0
    except BaseException:
        save(output/"receiver-failure.json",dict(status="FAIL_COMPLETE_REPORT_PART_READBACK",
            traceback=traceback.format_exc(),native_executed_by_reader=False,original_failure_reclassified=False))
        raise

if __name__ == "__main__":
    raise SystemExit(main())
