import hashlib,json
from pathlib import Path
root=Path("/run/heptatorch-root-rmsprop-default-public-v1")
reports=Path("/var/tmp/heptatorch-rmsprop-default-f64-v1/evidence-repository/reports/owned_rmsprop_default3542_public_v1")
def obj(name):return json.loads((reports/name).read_bytes())
source=dict(bytes=11479796,sha256="e2585890eb2a43c5ad64e7f37384c2dea48f57c90725b1a0c5adedfebc4fce9d")
native=dict(bytes=12963840,sha256="266cb8e34ee4a0c676731d37447022e346daf30238bed7c68ca4d582cf1ae881")
paired=obj("build/paired-report.json")
assert paired["source"]==source and paired["native"]==native
assert paired["status"]=="PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY"
assert paired["complete_products_identical"] and paired["inputs_unchanged"] and paired["units"]==31 and paired["whole_3542_runtime_built"]
a=obj("build/first-products.json");b=obj("build/second-products.json")
assert a==b and len(a)==100
assert {k:a["heptatorch"][k] for k in ("bytes","sha256")}==native
for product in a.values():assert set(product)=={"bytes","sha256","mode"} and product["bytes"]>=0
process_counts=[]
for name in ("first","second"):
    build=obj("build/"+name+"-build.json")
    assert build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["source_sha256"]==source["sha256"]
    assert build["native_sha256"]==native["sha256"] and build["native_bytes"]==native["bytes"]
    assert len(build["units"])==31 and all(u["compiler_exit"]==0 and u["compiler_stderr_bytes"]==0 for u in build["units"])
    assert build["link_exit"]==0 and not build["objects_reused"] and build["all_inputs_unchanged"]
    process_counts.append(len(build["processes"]))
resource=obj("build/resource-report.json")
assert resource["source"]==source and resource["native"]==native and resource["sample_count"]==39
assert resource["all_inputs_unchanged"] and resource["all_original_resource_limits_preserved"] and resource["whole_original_resource_implementation_unchanged"] and resource["whole_original_supervisor_unchanged"]
durable={}
for phase in ("build","native","reference","comparison"):
    end=obj("durable/"+phase+"/exit.json")
    assert end["exit_code"]==0 and not end["timed_out"] and not end["cancelled"] and end["output_complete"] and end["output_durable"]
    for channel in ("stdout","stderr"):
        data=(reports/("durable/"+phase+"/"+channel+".log")).read_bytes()
        assert len(data)==end["log_bytes"][channel]["stored"]==end["log_bytes"][channel]["seen"]
        assert end["log_synced"][channel] and not end["log_truncated"][channel] and end["log_errors"][channel] is None
    durable[phase]=end["job_id"]
comparison=obj("comparison-report.json")
assert comparison["source"]==source and comparison["native"]==native
assert comparison["status"]=="PASS_ALL_PUBLIC_EXACT_AND_TRANSCRIPTS" and comparison["difference_count"]==0 and comparison["differences"]==[]
assert [comparison[k] for k in ("cases","cycles","snapshots","metadata_fields","f32_words","f64_words","frames")]==[31,154,1740,19140,5488,16,7691]
assert comparison["only_public_protocol_used"] and comparison["independent_raw_public_response_decode"] and not comparison["process_memory_accessed"]
assert comparison["public_F64_scalar_step_qualified"] and not comparison["complete_torch_set_default_dtype_coverage"]
result=dict(schema="heptatorch.owned-rmsprop-default3542.root-public-build-review.v1",status="PASS_ALL_COMPLETE_BUILD_REPORTS_AND_ORIGINAL_TERMINALS",source=source,native=native,units_each=31,identical_product_metadata_each=100,complete_compiler_and_link_processes=process_counts,original_resource_observations=39,original_jobs=durable,all_original_streams_complete=True,full_public_report_counts_verified=True,public_F64_scalar_step_qualified=True,raw_build_products_downloaded_here=False,new_native_executed=False,new_Torch_executed=False,full_pytorch_rewrite_complete=False)
(root/"root-build-review.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps(result,sort_keys=True))
