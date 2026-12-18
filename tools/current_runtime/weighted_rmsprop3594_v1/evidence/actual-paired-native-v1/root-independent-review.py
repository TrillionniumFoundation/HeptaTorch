import hashlib,json
from pathlib import Path
root=Path("/run/heptatorch-root-weighted-rmsprop3594-v1")
texts=json.loads((root/"native-evidence-inputs.json").read_bytes())
def obj(name):return json.loads(texts[name])
def sdk(name):
    x=obj(name)
    if x.get("structuredContent"):return x["structuredContent"]
    return json.loads("".join(v["text"] for v in x["content"] if v["type"]=="text"))
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
source=dict(bytes=11612293,sha256="6cc916fe3375d1b7d43e7c87e7088b847d7c9868319283d096b804df9deb9d11")
native=dict(bytes=13119488,sha256="1be27dd0aa53b7665b00c164e3d8865c23cc59ccae42ecdf9b21bed6298e7889")
outer,pair=obj("report.json"),obj("build/report.json")
assert pair["status"]=="PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY"
assert pair["source"]==source and pair["native"]==native and pair["functions"]==3594
assert pair["whole_3594_runtime_built"] and pair["complete_products_identical"] and pair["inputs_unchanged"]
assert pair["units"]==31 and pair["native_limits_unchanged"] and not pair["public_RMSprop_API_qualified"]
first,second=obj("build/native-first-products.json"),obj("build/native-second-products.json")
assert first==second and len(first)==100
assert {k:first["heptatorch"][k] for k in ("bytes","sha256")}==native
assert all(set(x)=={"bytes","sha256","mode"} for x in first.values())
counts=[]
for label in ("native-first","native-second"):
    build=obj("build/"+label+"/build.json")
    assert build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["source_sha256"]==source["sha256"]
    assert build["native_sha256"]==native["sha256"] and build["native_bytes"]==native["bytes"]
    assert len(build["units"])==31 and len(build["processes"])==32
    assert all(u["compiler_exit"]==0 and u["compiler_stderr_bytes"]==0 for u in build["units"])
    assert build["link_exit"]==0 and not build["objects_reused"] and build["all_inputs_unchanged"]
    counts.append(len(build["processes"]))
assert outer["status"]=="PASS_RESOURCE_OBSERVED_PAIRED_PUBLIC_RUNTIME_BUILD_ONLY"
assert outer["source"]==source and outer["native"]==native and outer["sample_count"]==46
assert outer["whole_3594_runtime_built"] and outer["all_inputs_unchanged"]
assert outer["paired_report"]==pin(texts["build/report.json"].encode())
assert outer["resource_report"]==pin(texts["control/resource-report.json"].encode())
assert outer["all_original_resource_limits_preserved"] and outer["whole_original_resource_implementation_unchanged"] and outer["whole_original_supervisor_unchanged"]
resources=obj("control/resource-report.json")
assert resources["sample_count"]==46 and resources["final_resource_violation"] is None and resources["actual_process_resource_violation"] is None
terminal=obj("control/terminal.json");assert terminal==outer["process"]
assert terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"]==0
for field in ("timed_out","error","execution_error","resource_violation","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"):assert not terminal.get(field)
for phase in pair["processes"]:
    t=phase["terminal"]
    assert t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and t["timeout_seconds"]==1200
authority=sdk("authority-sdk.json");streams=sdk("complete-streams-sdk.json")
assert authority["job_id"]==streams["job_id"]=="1a289a0174a-774e-5a11" and authority["state"]=="succeeded" and authority["exit_code"]==0
assert not authority["timed_out"] and not authority["cancelled"] and authority["output_complete"] and authority["output_durable"]
for channel,total in (("stdout",2133),("stderr",0)):
    s=streams[channel];raw=bytes.fromhex(s["bytes_hex"])
    assert s["offset"]==0 and s["next_offset"]==s["size"]==len(raw)==total and s["eof"]
    assert authority["log_bytes"][channel]["stored"]==authority["log_bytes"][channel]["seen"]==total
    assert authority["log_synced"][channel] and not authority["log_truncated"][channel]
report=dict(schema="heptatorch.weighted-rmsprop3594.root-paired-review.v1",status="PASS_COMPLETE_PAIRED_BUILD_REPORTS_AND_ORIGINAL_TERMINALS",source=source,native=native,units_each=31,identical_product_metadata_each=100,compiler_link_processes_each=counts,resource_observations=46,all_complete_reviewed_reports=8,root_durable_job=authority["job_id"],original_stdout_bytes=2133,original_stderr_bytes=0,original_streams_complete=True,raw_product_files_downloaded_here=False,numerical_qualification_granted=False,known_parent_numerical_blocker="The full 3582 RMSprop63 strict comparison retained two observations of one F64 momentum word differing by one ULP. A separate successor must bind the corrected public sqrt profile and rerun the original matrix.",whole_pytorch_rewrite_complete=False)
(root/"root-native-review.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True))
