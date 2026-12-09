#!/usr/bin/env python3
"""Compare every native/reference row and independently re-read strict reference custody."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import traceback

HERE=Path(__file__).resolve().parent
COMPONENT=HERE.parent
ROOT=COMPONENT.parents[2]
REPLAY="fc6aee39bbeefcfb0ae427f6b49b28bfa3e7ebdd68c62acb2dfb2732fb664dea"
QUALIFIER="9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7"
REFERENCE="836db699bf2fb2ef845a67783f27760f072b674377187770f1524ce63bf1aef6"
REFERENCE_DRIVER="49a77d491c80d113924c09735c182e78bee3b53e27612a7a37fd3fb34bf4c044"
CUSTODY="fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"

def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
    if not value:raise AssertionError(message)
def module(path,name,expected):
    need(sha(path.read_bytes())==expected,"frozen reader source "+str(path))
    spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec);sys.modules[name]=result;spec.loader.exec_module(result);return result
def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+"\n")

def terminal(reader,metadata,job_id):
    row=reader.jsonfile(metadata/"terminal-status.json")
    need(row["job_id"]==job_id and row["state"]=="succeeded" and row["exit_code"]==0
         and not row["cancelled"] and not row["timed_out"]
         and row["output_complete"] and row["output_durable"] and row["terminal_publication_confirmed"],
         "successful authoritative original job")
    for key in ("stdout","stderr"):
        raw=reader.read(metadata/key)
        need(len(raw)==row["log_bytes"][key]["seen"]==row["log_bytes"][key]["stored"]
             and row["log_synced"][key] and not row["log_truncated"][key] and row["log_errors"][key] is None,
             "full original authoritative process stream")
        if key=="stderr":need(raw==b"","successful source-bound job has no stderr")
    return row

def native_geometry(meta):
    rank=meta["rank"]
    return dict(shape=meta["shape"][:rank],strides=meta["strides"][:rank],
        storage_bytes=meta["storage_bytes"],storage_offset_bytes=meta["storage_offset"],
        version=meta["version"],requires_grad=bool(meta["requires_grad"]),numel=meta["numel"])

def geometry_from_frames(reader,wire,directory,process,spec):
    requests=reader.frames(reader.read(directory/"requests.frames.bin",process["requests_sha256"]),b"HTOWNR01")
    responses=reader.frames(reader.read(directory/"responses.frames.bin",process["responses_sha256"]),b"HTOWNS01")
    need(len(requests)==len(responses)==process["frames"],"full same native streams for independent geometry extraction")
    view=None;output=None;view_metas=[];output_metas=[]
    for request,response in zip(requests,responses):
        status,records=wire.parse(response)
        if status:continue
        need(request[:8]==b"HTORCH03","actual public tensor packet")
        count,total,reserved=struct.unpack_from("<3Q",request,8)
        need(total==len(request) and reserved==0 and len(records)==count,"exact actual request record envelope")
        for index,row in enumerate(records):
            command=struct.unpack_from("<8Q",request,32+64*index)
            need(command[0]==row["opcode"],"response/command opcode identity")
            if command[0]==111 and view is None:view=row["value"]
            if command[0]==3 and command[1] in (65537,65541) and output is None:output=row["value"]
            if command[0]==13:
                value=native_geometry(wire.meta(row))
                if command[1]==view:view_metas.append(value)
                if output is not None and command[1]==output:output_metas.append(value)
    if spec["family"]=="nonempty_bounds":return None
    need(view is not None and view_metas,"every actual empty view was publicly observed")
    if spec["operation"]=="view":
        need(output is None,"direct view case has no activation")
    else:need(output is not None and len(output_metas)==1,"one actual fresh activation metadata")
    return dict(view_final=view_metas[-1],view_initial=view_metas[0],
                output=output_metas[0] if output_metas else None,view_metadata_reads=len(view_metas))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--native",required=True,type=Path)
    p.add_argument("--expected-native-report-sha256",required=True)
    p.add_argument("--native-replay",required=True,type=Path)
    p.add_argument("--native-replay-metadata",required=True,type=Path)
    p.add_argument("--expected-native-replay-report-sha256",required=True)
    p.add_argument("--native-replay-job-id",required=True)
    p.add_argument("--reference",required=True,type=Path)
    p.add_argument("--reference-metadata",required=True,type=Path)
    p.add_argument("--expected-reference-report-sha256",required=True)
    p.add_argument("--reference-job-id",required=True)
    p.add_argument("--output",required=True,type=Path)
    a=p.parse_args();a.output=a.output.absolute();a.output.mkdir(parents=True,exist_ok=False)
    rows=[]
    try:
        need(__debug__ and not sys.flags.optimize,"all comparison/custody assertions enabled")
        reader=module(HERE/"replay.py","empty_saved_comparison_recorded_reader",REPLAY)
        own=reader.read(Path(__file__).resolve())
        q=reader.module(COMPONENT/"qualify.py","empty_saved_comparison_qualifier",QUALIFIER)
        ctx=q.helpers()
        nr=reader.jsonfile(a.native/"report.json",a.expected_native_report_sha256)
        replay=reader.jsonfile(a.native_replay,a.expected_native_replay_report_sha256)
        need(replay["status"]=="PASS_COMPLETE_RECORDED_PUBLIC_LIFECYCLE_PREDICATES"
             and replay["native_report_sha256"]==a.expected_native_report_sha256
             and replay["cases"]==188 and replay["frames"]==7794 and replay["refusal_frames"]==823
             and replay["physical_owner_files"]==1844
             and replay["physical_owner_bytes"]==1288301232
             and replay["reader_sha256"]==REPLAY and replay["complete_execution_directory_verified"] is True,
             "actual complete native physical replay is bound to the same native report")
        terminal(reader,a.native_replay_metadata,a.native_replay_job_id)
        rr=reader.jsonfile(a.reference/"report.json",a.expected_reference_report_sha256)
        need(rr["status"]=="PASS_FIXED_TORCH_EMPTY_VIEW_REFERENCE"
             and rr["reader_source_sha256"]==REFERENCE and rr["fixture_source_sha256"]==q.FIXTURES_SOURCE
             and rr["fixed_Torch_executed"] is True and rr["native_executed"] is False
             and rr["full_original_installed_wheel_custody"] is True,
             "completed strict fixed Torch reference with identical fixtures")
        terminal(reader,a.reference_metadata,a.reference_job_id)
        process=reader.jsonfile(a.reference_metadata/"process.json")
        intent=reader.jsonfile(a.reference_metadata/"launch-intent.json")
        reader.read(a.reference_metadata/"reference.py",REFERENCE)
        reader.read(a.reference_metadata/"run_reference.py",REFERENCE_DRIVER)
        need(process["exit_code"]==0 and not process["timed_out"] and process["stdout_EOF"] and process["stderr_EOF"]
             and process["source_unchanged"] and process["python_unchanged"]
             and process["reference_sha256"]==REFERENCE
             and process["shared_lock"]==str(ROOT.parent/"oracle.lock")
             and process["argv"]==intent["argv"] and process["cwd"]==intent["cwd"]==str(ROOT)
             and process["environment"]==intent["environment"] and process["python"]==intent["python"],
             "actual strict child provenance and shared-lock execution")
        for channel in ("stdout","stderr"):
            raw=reader.read(a.reference_metadata/("reference."+channel),process[channel+"_sha256"])
            need(len(raw)==process[channel+"_bytes"] and (channel!="stderr" or not raw),
                 "actual strict child complete streams")
        actual=rr["actual_process"]
        need(actual["pid"]==process["pid"] and actual["ppid"]==process["ppid"]
             and actual["argv"]==process["argv"] and actual["cwd"]==process["cwd"]
             and actual["python"]==process["python"],
             "actual reference process belongs to supervised original child")
        expected_env=dict(process["environment"],TORCHINDUCTOR_CACHE_DIR="/tmp/torchinductor_qq")
        need(actual["environment"]==expected_env,"exact explicit process environment plus observed fixed-Torch cache setting")
        custody=reader.module(ROOT/"tests/pinned_reference_custody.py","empty_saved_comparison_reference_custody",CUSTODY)
        capsule=a.reference/"reference-capsule"
        reference_inputs=reader.jsonfile(capsule/"reference-inputs.json",rr["reference_inputs_sha256"])
        need(reference_inputs["actual_process"]==actual,"original reference receipt binds the same actual process")
        def role_read(relative,expected=None):
            if relative.startswith("pytorch76/"):path=capsule/relative[len("pytorch76/"):]
            elif relative.startswith("inputs/repository/"):path=ROOT/relative[len("inputs/repository/"):]
            elif relative=="inputs/runtime/python.bin":path=Path(process["python"]["path"])
            else:raise AssertionError("unrecognized original custody role "+relative)
            return reader.read(path,expected)
        source_receipt=custody.read_reference(role_read,rr,
            dict(local_observed_oracle=False,paths=dict(repository=str(ROOT))),actual)
        reader.read(capsule/"installed-before.json",rr["installed_before_sha256"])
        reader.read(capsule/"installed-after.json",rr["installed_after_sha256"])
        installed_receipt=custody.read_wheel_entities(ROOT,capsule,reader.read,actual)
        source_inputs=reader.jsonfile(a.reference/"source-input-manifest.json")
        need(source_inputs==rr["source_inputs"] and len(source_inputs)==5,"complete actual reference source inventory")
        for path,row in source_inputs.items():
            blob=reader.read(reader.inside(a.reference,row["snapshot"]),row["sha256"])
            need(len(blob)==row["bytes"] and reader.read(Path(path),row["sha256"])==blob,"every actual reference source snapshot")
        plan=reader.jsonfile(a.native/"cases.json",nr["cases_sha256"])
        need(reader.jsonfile(a.reference/"cases.json",rr["cases_sha256"])==plan
             and plan==json.loads(json.dumps(q.fixtures.cases())),"same complete 188 fixtures and exact order")
        reader.read(a.native/"case-results.jsonl",nr["case_results_sha256"])
        reader.read(a.reference/"case-results.jsonl",rr["case_results_sha256"])
        native=reader.jsonlines(a.native/"case-results.jsonl");reference=reader.jsonlines(a.reference/"case-results.jsonl")
        processes=reader.jsonfile(a.native/"native-processes.json",nr["native_processes_sha256"])
        need(len(native)==len(reference)==len(processes)==len(plan)==188,"all original case rows")
        for index,(spec,n,r,process_row) in enumerate(zip(plan,native,reference,processes)):
            need(n["index"]==r["index"]==index and n["name"]==r["name"]==spec["name"]
                 and n["family"]==r["family"]==spec["family"],"same exact case identity")
            for key in ("backward_successes","saved_version_refusals","nonempty_bounds_refusals","rounds"):
                need(n[key]==r[key],"case "+str(index)+" "+spec["name"]+" differs in "+key)
            for key in ("accepted_logical_hex","mutated_root_hex","shared_version"):
                need((key in n)==(key in r) and n.get(key)==r.get(key),"same independently observed "+key)
            geometry=geometry_from_frames(reader,ctx["wire"],reader.inside(a.native,process_row["path"]),process_row,spec)
            if geometry is not None:
                need(geometry["view_final"]==r["view_geometry"],"complete native/Torch public final view metadata")
                wanted=dict(r["view_geometry"],version=0)
                need(geometry["view_initial"]==wanted,"complete initial shared-view metadata")
                need(geometry["output"]==r.get("output_geometry"),"complete actual empty activation output metadata")
            rows.append(dict(index=index,name=spec["name"],family=spec["family"],
                backward_successes=n["backward_successes"],saved_version_refusals=n["saved_version_refusals"],
                nonempty_bounds_refusals=n["nonempty_bounds_refusals"],raw_values_and_retained_metadata_exact=True,
                full_view_and_activation_geometry_exact=geometry is not None))
        expected={k:v for k,v in q.fixtures.EXPECTED.items() if k!="stale_handle_refusals"}
        need(rr["counts"]==expected and nr["counts"]==q.fixtures.EXPECTED,"complete preserved independent denominators")
        need(reader.jsonfile(a.reference/"current-case.json")==dict(index=187,case=plan[-1]),"complete actual reference final cursor")
        for path in a.reference.rglob("*"):
            need(not path.is_symlink(),"reference output symlink refused")
            if path.is_file():reader.read(path)
            else:need(path.is_dir(),"reference special file refused")
        need(reader.read(Path(__file__).resolve())==own,"comparison program unchanged")
        dump(a.output/"read-files.json",reader.FILES)
        result=dict(schema="heptatorch.empty-view-native-strict-reference-comparison.v1",
            status="PASS_ALL_188_NATIVE_STRICT_TORCH_AND_PHYSICAL_REPLAY",
            native_report_sha256=a.expected_native_report_sha256,
            native_replay_report_sha256=a.expected_native_replay_report_sha256,
            strict_reference_report_sha256=a.expected_reference_report_sha256,
            comparison_source_sha256=sha(own),source_sha256=q.witness.SOURCE,native_sha256=q.witness.IMAGE,
            counts=q.fixtures.EXPECTED,actual_reference_pid=actual["pid"],native_frames=7794,
            physical_owner_files=1844,physical_owner_bytes=1288301232,
            original_eleven_checks_and_wheel_from_raw=source_receipt,installed_member_custody=installed_receipt,
            all_native_reference_rows_compared=True,all_recorded_native_owner_predicates_replayed=True,
            stale_handle_checks_native_only=752,original_predicates_reimplemented_independently=False,
            new_native_or_Torch_execution=False,complete_archive_verified=False,
            original_failed_runs_reclassified=False,
            files_manifest_sha256=sha((a.output/"read-files.json").read_bytes()),rows=rows)
        dump(a.output/"report.json",result)
        print(json.dumps(dict(status=result["status"],cases=188,reference_pid=actual["pid"],
            report_sha256=sha((a.output/"report.json").read_bytes())),sort_keys=True),flush=True)
    except BaseException as exc:
        dump(a.output/"failure.json",dict(status="FAIL",completed_comparisons=len(rows),
            exception=type(exc).__name__,message=str(exc),traceback=traceback.format_exc(),
            original_native_reference_results_unchanged=True))
        raise

if __name__=="__main__":main()
