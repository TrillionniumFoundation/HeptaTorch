import hashlib,json
from pathlib import Path
root=Path("/run/heptatorch-root-rmsprop-public-v1")
reports=root/"repository/reports/owned_rmsprop3532_public_v1"
def obj(name):return json.loads((reports/name).read_bytes())
source=dict(bytes=11464199,sha256="1b6aac54a8684a847a8f016b2459632114e269b09335e8edb0738f6243d07420")
native=dict(bytes=12943360,sha256="8b4f5f6923440b2e0bea4b0b789c24833454a1d1189ad8ece3c31ddacfc8206c")
paired=obj("build/paired-report.json")
assert paired["source"]==source and paired["native"]==native
assert paired["status"]=="PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY"
assert paired["complete_products_identical"] and paired["inputs_unchanged"] and paired["units"]==31 and paired["whole_3532_runtime_built"]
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
assert [comparison[k] for k in ("cases","cycles","snapshots","metadata_fields","f32_words","frames")]==[29,144,1521,16731,5076,6393]
assert comparison["only_public_protocol_used"] and comparison["independent_raw_public_response_decode"] and not comparison["process_memory_accessed"]
assert not comparison["public_F64_scalar_step_qualified"]
result=dict(schema="heptatorch.owned-rmsprop3532.root-public-build-review.v1",status="PASS_ALL_COMPLETE_BUILD_REPORTS_AND_ORIGINAL_TERMINALS",source=source,native=native,units_each=31,identical_product_metadata_each=100,complete_compiler_and_link_processes=process_counts,original_resource_observations=39,original_jobs=durable,all_original_streams_complete=True,full_public_report_counts_verified=True,public_F64_scalar_step_qualified=False,raw_build_products_downloaded_here=False,new_native_executed=False,new_Torch_executed=False,full_pytorch_rewrite_complete=False)
(root/"root-build-review.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps(result,sort_keys=True))
