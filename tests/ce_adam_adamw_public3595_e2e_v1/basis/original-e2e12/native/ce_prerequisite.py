"""Check the complete CE numerical prerequisite for this exact training image."""
import json
from pathlib import Path
SCHEMA="heptatorch.class-index-ce.complete-physical-pure-join.v1"
STATUS="PASS_COMPLETE_203_NATIVE_12_ROLLBACK_PHYSICAL_REPLAY_AND_FIXED_REFERENCE"
COMPARISON_SCHEMA="heptatorch.class-index-ce.original-fourteen-field-comparison.v1"
COMPARISON_STATUS="PASS_ALL_ORIGINAL_FIELDS_AND_NATIVE_CONTRACTS"
FIELDS=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex")
COMPARISONS=(("actual_original_fourteen_field_comparison","actual-original-fourteen-field-comparison.json"),("replayed_original_fourteen_field_comparison","replayed-original-fourteen-field-comparison.json"))
def need(value,message):
    if not value:raise ValueError(message)
def identity(value,expected,label):
    need(type(value) is dict and set(value)=={"bytes","sha256"},"complete identity: "+label)
    need(type(value["bytes"]) is int and value["bytes"]>0,"whole byte count: "+label)
    digest=value["sha256"]
    need(type(digest) is str and len(digest)==64 and all(c in "0123456789abcdef" for c in digest),"full SHA256: "+label)
    need(value==expected,"same actual training image: "+label)
def integer(record,name,expected):
    need(type(record.get(name)) is int and record[name]==expected,"complete CE population: "+name)
def admit(q,source,native,paired,directory,get,pin):
    """Read both complete numerical comparisons through the caller's input ledger."""
    need(type(q) is dict and q.get("schema")==SCHEMA and q.get("status")==STATUS,"exact original numerical CE schema and status")
    for name,expected in (("source",source),("native",native),("pair",paired)):identity(q.get(name),expected,name)
    need(q.get("numerical_qualification_granted") is True,"CE reader itself granted numerical qualification")
    need(q.get("parent_numerical_qualification_transferred") is False,"this exact image has its own numerical qualification")
    for name,expected in (("cases",203),("rejection_cases",12),("snapshots",2667),("backward_cycles",387),("compared_snapshots",2667),("compared_fields",37338)):integer(q,name,expected)
    for name in ("all_original_fourteen_fields","all_original_frames_and_physical_Owner_replayed","all_original_resources_and_process_gates"):need(q.get(name) is True,"complete original CE prerequisite: "+name)
    for name in ("native_executed","Torch_executed","reference_recollected"):need(q.get(name) is False,"original pure-join execution contract: "+name)
    audit=q.get("audit")
    need(type(audit) is dict and set(audit)=={"process_attempts","Torch_import_attempts"} and all(type(v) is int and v==0 for v in audit.values()),"complete original zero-attempt pure-join audit")
    need(type(q.get("frames")) is int and q["frames"]>0 and type(q.get("complete_Owner_endpoints")) is int and q["complete_Owner_endpoints"]==2*q["frames"],"both original observations for every CE frame")
    raw_comparisons=[];observed={}
    for name,filename in COMPARISONS:
        raw=get(Path(directory)/filename);identity(q.get(name),pin(raw),"complete numerical comparison: "+name)
        record=json.loads(raw)
        need(record.get("schema")==COMPARISON_SCHEMA and record.get("status")==COMPARISON_STATUS,"original complete fourteen-field numerical result")
        for field,expected in (("cases",203),("rejection_cases",12),("compared_snapshots",2667),("compared_fields",37338),("reference_cycles",387),("reference_snapshots",2667)):integer(record,field,expected)
        need(record.get("all_fourteen_fields")==list(FIELDS),"all original tensor fields in order")
        for field in ("differences","failed_native_cases","failed_native_rejections"):need(type(record.get(field)) is list and not record[field],"no incomplete or differing CE trajectories: "+field)
        for field in ("native_executed","Torch_executed","host_expected_numeric_values_computed","numerical_tolerance_used","NaN_payloads_normalized","signed_zero_normalized"):need(record.get(field) is False,"unchanged original CE numerical contract: "+field)
        need(record.get("complete_physical_replay_separately_required") is True,"complete original replay obligation")
        raw_comparisons.append(raw);observed[filename]=pin(raw)
    need(raw_comparisons[0]==raw_comparisons[1],"actual and independently replayed complete CE reports are byte-identical")
    return dict(schema="heptatorch.ce-optimizer-e2e.exact-CE-prerequisite.v1",status="PASS_EXACT_IMAGE_CE_NUMERICAL_PREREQUISITE",source=source,native=native,pair=paired,comparisons=observed,cases=203,rejection_cases=12,snapshots=2667,compared_fields=37338,native_executed=False,Torch_executed=False)
