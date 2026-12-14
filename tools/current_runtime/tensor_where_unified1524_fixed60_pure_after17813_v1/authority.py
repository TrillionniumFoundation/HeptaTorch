#!/usr/bin/env python3
"""Exact original H verification with retained append-only running polls.
The four closed frame/Owner/evidence decoders remain byte-identical.
"""
import hashlib,json
from pathlib import Path
def need(ok,message):
    if not ok:raise AssertionError(message)
def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)
def digest(raw):return hashlib.sha256(raw).hexdigest()

def complete_h_append_only(status_result,output_results,expected_job_id,E):
    state=E.unpack_raw_tool(status_result)
    need(state["job_id"]==expected_job_id and state["state"]=="succeeded"
         and type(state["exit_code"])is int and state["exit_code"]==0
         and state["output_complete"]is state["output_durable"]is state["terminal_publication_confirmed"]is True
         and state["timed_out"]is state["cancelled"]is False,"actual successful durable H terminal")
    need(type(output_results)is list and output_results,"complete original output page population")
    sizes={}
    for channel in("stdout","stderr"):
        counts=state["log_bytes"][channel]
        need(set(counts)=={"seen","stored"}and type(counts["seen"])is type(counts["stored"])is int
             and counts["seen"]==counts["stored"]and counts["stored"]>=0
             and state["log_synced"][channel]is True and state["log_truncated"][channel]is False
             and state["log_errors"][channel]is None,"complete fixed durable terminal stream sizes")
        sizes[channel]=counts["stored"]
    positions={"stdout":0,"stderr":0};observed={"stdout":0,"stderr":0};parts={"stdout":[],"stderr":[]};final={}
    for index,original in enumerate(output_results):
        need(index==0 or any(positions[ch]<sizes[ch]for ch in positions),"no extra page after both streams reached EOF")
        page=E.unpack_raw_tool(original)
        need(page["job_id"]==expected_job_id,"every output page belongs to the actual job")
        progress=0
        for channel in positions:
            row=page[channel];raw=bytes.fromhex(row["bytes_hex"])
            need(type(row["offset"])is type(row["next_offset"])is type(row["size"])is int
                 and row["offset"]==positions[channel]and observed[channel]<=row["size"]<=sizes[channel]
                 and row["next_offset"]==positions[channel]+len(raw)
                 and 0<=row["offset"]<=row["next_offset"]<=row["size"]
                 and row["text"].encode("utf-8")==raw and type(row["eof"])is bool
                 and row["eof"]is(row["next_offset"]==row["size"]),
                 "full original stream size, exact byte range/text, and contiguous pagination")
            positions[channel]=row["next_offset"];observed[channel]=row["size"];parts[channel].append(raw);final[channel]=row;progress+=len(raw)
        need(progress>0 or any(positions[ch]<sizes[ch]for ch in positions)
             or(index==0 and all(value==0 for value in sizes.values())),
             "prefix polls may be empty while final terminal extents remain unconsumed")
    result={}
    for channel in positions:
        need(positions[channel]==observed[channel]==sizes[channel]and final[channel]["eof"]is True
             and state["log_bytes"][channel]==dict(seen=positions[channel],stored=positions[channel]),
             "entire durable stdout/stderr seen and stored through EOF")
        result[channel]=b"".join(parts[channel])
    return state,result


def actual(value,expected_request,expected_job,report,E,*,expected_stdout_bytes,expected_pages):
    need(type(value)is dict and set(value)=={"schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"},
         "six complete original H fields")
    need(value["schema"]=="heptatorch.original-H-authority.v1"and value["job_id"]==expected_job
         and canonical(value["request"])==canonical(expected_request),"complete actual request and original job")
    need(type(value["output_pages_raw"])is list and len(value["output_pages_raw"])==expected_pages,
         "every retained original page, including empty running polls")
    E.verify_actual_launch(value["launch_raw"],expected_job,expected_request)
    first=E.unpack_raw_tool(value["launch_raw"])
    need(first["reused"]is False and first["job"]["idempotency_key"]==expected_request["idempotency_key"],
         "unique original launch/key")
    status,streams=complete_h_append_only(value["terminal_raw"],value["output_pages_raw"],expected_job,E)
    need(streams["stderr"]==b""and len(streams["stdout"])==expected_stdout_bytes
         and streams["stdout"].endswith(b"\n"),"whole original stdout and empty stderr")
    need(json.loads(streams["stdout"].splitlines()[-1])==report,
         "complete physical report JSON equals terminal report; formatting is not conflated")
    return dict(job_id=expected_job,stdout_bytes=len(streams["stdout"]),stdout_sha256=digest(streams["stdout"]),
                stderr_bytes=0,stderr_sha256=digest(b""),exit_code=0,complete_durable_EOF=True,
                original_pages=len(value["output_pages_raw"]),retained_running_polls=True),streams

def native_value(value,record_report,bindings,E):
    n=bindings["native"]
    need(type(value)is dict and value["request"]==n["request"],"whole reviewed native request")
    E.verify_native_request(value["request"],Path(n["record_directory"]),Path(bindings["producer"]["directory"]),
                            bindings["producer"]["contract"]["sha256"],bindings["image"]["native_sha256"])
    result,streams=actual(value,n["request"],n["job_id"],record_report,E,
                         expected_stdout_bytes=n["stdout_bytes"],expected_pages=n["output_pages"])
    need(result["stdout_sha256"]==n["stdout_sha256"],"all original native log bytes")
    progress=[json.loads(x)for x in streams["stdout"].splitlines()[:-1]]
    indices=[i for i in range(60)if i!=40]
    need(len(progress)==59,"all59 original progress rows")
    for ordinal,(row,index)in enumerate(zip(progress,indices),1):
        need(row["stage"]=="finite_where162"and row["original_index"]==index and row["executed_cases"]==ordinal,
             "all original reference indices and native progress order")
    return result


def native(path,expected_sha,record_report,bindings,E):
    need(expected_sha==bindings["native"]["authority"]["sha256"],"whole original native H SHA")
    value=E.jsonfile(path,expected_sha)
    return native_value(value,record_report,bindings,E)

def producer_source(value,report,bindings,E):
    s=bindings["producer_source"];result,_=actual(value,s["request"],s["job_id"],report,E,
        expected_stdout_bytes=s["stdout_bytes"],expected_pages=s["output_pages"])
    need(report==json.loads(s["expected_report_text"])
         and report["contract_sha256"]==bindings["producer"]["contract"]["sha256"]
         and report["schema"]=="heptatorch.where1524.fixed60.SOURCE-controls.v1"
         and report["status"]=="PASS_SOURCE_ONLY"and report["complete_local_source_files"]==267
         and report["bound_inputs"]==3349 and report["changed_observer_positive"]==114
         and report["changed_observer_refusals"]==18 and report["protocol_plan"]==83
         and report["protocol_refusals_planned"]==82 and report["protocol_acceptances_planned"]==1
         and report["late_failures_included"]==8,"whole actual qualifier SOURCE report and scope")
    need(report["native_executed"]is False and report["Torch_executed"]is False,
         "qualifier SOURCE never transfers numerical execution")
    return result

def pure_source_activation(path,expected_sha,pure_contract_sha,bindings,E):
    value=E.jsonfile(path,expected_sha)
    need(type(value)is dict and set(value)=={"schema","job_id","request","launch_raw","terminal_raw","output_pages_raw"}
         and value["schema"]=="heptatorch.original-H-authority.v1","actual complete separate pure SOURCE authority")
    s=bindings["pure_source"];q=Path(bindings["pure_directory"])
    expected=dict(s["request_template"])
    expected["args"]=["-I","-S","-B",str(q/"source_controls.py"),"--expected-contract-sha256",
                      pure_contract_sha,"--output",s["output"]]
    need(canonical(value["request"])==canonical(expected),"exact separate SOURCE request bound after actual result")
    status,streams=complete_h_append_only(value["terminal_raw"],value["output_pages_raw"],value["job_id"],E)
    need(streams["stderr"]==b""and streams["stdout"].endswith(b"\n"),"whole actual SOURCE streams")
    report=json.loads(streams["stdout"].splitlines()[-1]);physical=Path(s["output"])/"report.json"
    need(E.jsonfile(physical)==report,"whole physical SOURCE report equals complete original H")
    E.verify_actual_launch(value["launch_raw"],value["job_id"],expected)
    need(E.unpack_raw_tool(value["launch_raw"])["reused"]is False,"first separate SOURCE launch")
    need(report["schema"]=="heptatorch.where1524.fixed60-pure-source-controls.v1"
         and report["status"]=="PASS_FIXED60_WHOLE_SOURCE_AUTHORITY_AND_RECORD_FORMAT_ONLY"
         and report["pure_contract_sha256"]==pure_contract_sha
         and report["producer_contract_sha256"]==bindings["producer"]["contract"]["sha256"]
         and report["case_count"]==60 and report["native_processes"]==60
         and report["negative_control_names"]==bindings["negative_control_names"]
         and report["new_negative_controls"]==len(bindings["negative_control_names"]),
         "all exact independent SOURCE controls and finite denominator")
    for flag in("native_executed","Torch_executed","HIA_interpreter_used","subprocess_executed","numerical_records_replayed"):
        need(report[flag]is False,"SOURCE-only execution boundary "+flag)
    return dict(job_id=value["job_id"],authority_sha256=expected_sha,pure_contract_sha256=pure_contract_sha,
                report_sha256=E.FILES[str(physical.absolute())]["sha256"],
                stdout_bytes=len(streams["stdout"]),stdout_sha256=digest(streams["stdout"]),
                stderr_bytes=0,complete_durable_EOF=True)
