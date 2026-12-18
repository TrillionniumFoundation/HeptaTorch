"""Complete original-chunk/terminal recovery and independent full source joins."""
import base64,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def tool(name):
    raw=(ROOT/name).read_bytes();outer=json.loads(raw)
    need(not outer.get("isError"),"successful original transport "+name)
    texts=[x["text"] for x in outer["content"] if x["type"]=="text"]
    need(len(texts)==1,"one complete original JSON tool body")
    return json.loads(texts[0]),pin(raw)
def main():
    names=["actual-read-coverage0.json","coverage-read-65536.json","coverage-read-131072.json","coverage-read-196608.json"]
    pieces=[];metadata=[];offset=0;version=None
    for name in names:
        j,transport=tool(name);raw=base64.b64decode(j["data_base64"],validate=True)
        need(j["path"]=="/data/heptatorch-family-source-sub3398-r153-v1/source-coverage.json","exact original producer file")
        need(j["offset"]==offset and j["next_offset"]==offset+len(raw) and j["size"]==238567,"contiguous complete chunks")
        need(hashlib.sha256(raw).hexdigest()==j["chunk_sha256"],"every independent chunk SHA256")
        version=version or j["version"];need(j["version"]==version,"single stable original file version")
        offset+=len(raw);need(j["eof"] is (offset==238567),"exact EOF")
        pieces.append(raw);metadata.append(dict(file=name,transport=transport,**{k:v for k,v in j.items() if k!="data_base64"}))
    raw=b"".join(pieces);expected=dict(bytes=238567,sha256="e295994437813548d59b0d2dc9ae01e92385807723d13afc056470ac9e320d0a")
    need(pin(raw)==expected,"entire original source coverage")
    coverage=json.loads(raw)
    local_raw=(ROOT/"local-static-v1/report.json").read_bytes()
    need(pin(local_raw)==dict(bytes=407228,sha256="04873546813f2f9d21980d7d4ba7884152da744f1011cb892a5d540b01ceadef"),"whole independent local source review")
    local=json.loads(local_raw)
    measured_raw=(ROOT/"measured-v1/complete-source-alias-delta.json").read_bytes()
    need(pin(measured_raw)==dict(bytes=1922867,sha256="ee0f730b68d7e58fecc4f2753795b6f58ec62196655e543af1c6640c3fd3dacf"),"whole independent source delta")
    measured=json.loads(measured_raw)
    need(coverage["original_static_review"]["actual_source_inventory"]==measured["new_inventory"]==local["original_static_review"]["actual_source_inventory"],"all complete actual and independent source inventories equal")
    need(coverage["initialization_proof"]==local["fresh_initializer"],"entire independently executed initializer proof equal")
    prior_raw=(ROOT.parent/"sub3398-abi-r153-v1/complete-actual-abi.json").read_bytes()
    need(pin(prior_raw)==dict(bytes=4883,sha256="3377158d8ed1a21be0d8bf922d4d115f8657416ff6955edbc11631ae89bcb4ee"),"complete original ABI execution")
    prior=json.loads(prior_raw);abi=coverage["complete_actual_abi"]
    additions={"bootstrap_bound_inputs","bootstrap_code","debugger_attached","full_pytorch_rewrite_complete","native_or_Torch_executed","original35_qualified"}
    need(set(prior)==set(abi)|additions and not(set(abi)&additions),"exact original wrapper augmentation, no dropped ABI field")
    need({k:v for k,v in prior.items() if k not in additions}==abi,"entire original ABI payload equals fresh actual execution")
    for name in ["debugger_attached","full_pytorch_rewrite_complete","native_or_Torch_executed","original35_qualified"]:
        need(prior[name] is False,"retain each original wrapper scope flag")
    need(prior["bootstrap_code"]==dict(bytes=7685,sha256="af9b94e5e525379ce89008d5e9f66113031b32eb4b6da90ec6aefb260a1c74ec"),"whole originally executed ABI module")
    bound=dict(abi["complete_inputs"])
    bound["/data/heptatorch-sub3398-entry-abi-readonly-r153-v1/inspect_actual_abi.py"]=abi["inspector"]
    need(prior["bootstrap_bound_inputs"]==bound,"all original wrapper whole inputs independently checked")
    need(coverage["clone_and_resize_preserve_family"] is None and coverage["no_intermediate_new_family_for_original_frames"] is False and coverage["runtime_family_trace_required"] is True,"conditional scope unchanged")
    need(coverage["original_static_review"]["status"]=="BLOCKED_ORIGINAL_RESOURCE_FAMILY_INDIRECT_ADDRESS_PROOF" and coverage["static_global_indirect_address_proof_complete"] is False,"global static review remains blocked")
    invocation,invocation_transport=tool("actual-read-report0.json")
    ir=base64.b64decode(invocation["data_base64"],validate=True)
    need(invocation["offset"]==0 and invocation["next_offset"]==invocation["size"]==len(ir)==2685 and invocation["eof"] is True and hashlib.sha256(ir).hexdigest()==invocation["chunk_sha256"],"complete actual invocation report")
    report=json.loads(ir);need(report["source_coverage"]==expected and report["status"]=="PASS_ACTUAL_SUB3398_CONDITIONAL_FAMILY_SOURCE_AND_ABI","actual report joined to entire coverage")
    page,page_pin=tool("actual-pty-final-read.json");stdout=bytes.fromhex(page["bytes_hex"])
    need(page["offset"]==0 and page["next_offset"]==page["available_end"]==len(stdout)==353,"entire exact original stdout")
    need(pin(stdout)["sha256"]==page["chunk_sha256"] and page["output_complete"] is True and not page["truncated_before_offset"] and not page["text_is_lossy"] and not page["utf8_pending"],"whole exact original stdout capture")
    terminal=page["status"]
    need(terminal["state"]=="exited" and terminal["exit_code"]==0 and terminal["capture_error"] is None and terminal["output_complete"] is True,"authoritative actual producer exit zero")
    need(terminal["bytes_seen"]==terminal["bytes_stored"]==len(stdout),"no lost original output")
    launch,_=tool("actual-launch-response.json")
    need(page["session_id"]==launch["session_id"] and terminal["pid"]==launch["status"]["pid"]==report["process"]["pid"] and terminal["boot"]==launch["status"]["boot"],"same launched original task")
    value=json.loads(stdout)
    need(value["source_coverage"]==expected and value["report"]==pin(ir) and value["complete_inputs"]==len(report["complete_inputs"])==10,"complete stdout/report/source join")
    need(report["audit"]==dict(process_attempts=0,network_attempts=0) and report["native_or_Torch_executed"] is False and report["actual_runtime_trace_executed"] is False,"read-only actual scope")
    result=dict(status="PASS_COMPLETE_ACTUAL_SOURCE_ABI_RECOVERY_AND_INDEPENDENT_JOINS",source_coverage=expected,actual_invocation=pin(ir),original_stdout=pin(stdout),original_terminal=terminal,complete_actual_inputs=report["complete_inputs"],complete_source_inventory_equal_to_independent_measurement=True,complete_initialization_proof_equal_to_local_execution=True,complete_ABI_payload_equal_to_prior_independent_execution=True,all_prior_ABI_wrapper_metadata_independently_checked=True,exact_prior_wrapper_additions=sorted(additions),all_original_chunks=metadata,original_invocation_transport=invocation_transport,original_terminal_transport=page_pin,original_task_reexecuted=False,native_or_Torch_executed=False,actual_runtime_trace_executed=False,global_static_proof_complete=False,runtime_family_trace_required=True,numerical_qualification_transferred=False)
    for name,data in [("actual-H-source-coverage.json",raw),("actual-H-invocation-report.json",ir),("actual-H-stdout.txt",stdout),("actual-H-recovery.json",encoded(result))]:
        (ROOT/name).write_bytes(data);need((ROOT/name).read_bytes()==data,"whole recovery output readback")
    print(json.dumps(dict(status=result["status"],source_coverage=expected,recovery=pin(encoded(result)),original_exit_code=terminal["exit_code"],complete_inputs=len(report["complete_inputs"]),global_static_proof_complete=False,actual_runtime_trace_executed=False)))

if __name__=="__main__":main()
