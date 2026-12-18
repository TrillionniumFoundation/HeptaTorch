import base64,gzip,hashlib,json,zlib
from pathlib import Path
P=Path("/tmp/heptatorch-e891-source-reports-c10d-v37")
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
packet=json.loads((P/"intake.json").read_bytes());actual={};compressed={};proofs=[]
for row in packet["expected"]["files"]:
 name=row["name"];chunks=sorted((x for x in packet["chunks"] if x["name"]==name),key=lambda x:x["offset"]);joined=bytearray();chunk_rows=[]
 for n,item in enumerate(chunks):
  raw=item["raw_mcp"];assert raw.get("isError") is False;d=json.loads(raw["content"][0]["text"])
  assert d["path"]==row["gzip_path"] and d["version"]==packet["versions"][name]
  assert type(d["offset"]) is int and d["offset"]==len(joined)==item["offset"]
  b=base64.b64decode(d["data_base64"],validate=True);assert hashlib.sha256(b).hexdigest()==d["chunk_sha256"]
  assert len(b)==d["next_offset"]-d["offset"] and d["size"]==row["gzip"]["bytes"]
  assert d["eof"] is (n==len(chunks)-1)
  joined.extend(b);chunk_rows.append({"offset":d["offset"],"bytes":len(b),"sha256":d["chunk_sha256"]})
 joined=bytes(joined);assert pin(joined)==row["gzip"]
 z=zlib.decompressobj(31);decoded=z.decompress(joined)+z.flush()
 assert z.eof and not z.unused_data and not z.unconsumed_tail and pin(decoded)==row["original"]
 assert gzip.decompress(joined)==decoded
 (P/(name+".gz")).write_bytes(joined);(P/name).write_bytes(decoded)
 actual[name]=json.loads(decoded);compressed[name]=joined
 proofs.append({"name":name,"complete_gzip":pin(joined),"complete_original":pin(decoded),"immutable_version":packet["versions"][name],"chunks":chunk_rows,"full_crc_eof_sha256":True})
parent=actual["parent77-report.json"];source=actual["source-report.json"];replay=actual["independent-replay.json"]
assert source["complete_original_parent_source_replay"]["complete_original_result"]==parent
assert replay["complete_original_result"]==source
assert parent["status"]=="PASS_COMPLETE_PORTABLE3478_SOURCE_ONLY"
assert source["status"]=="PASS_COMPLETE_PORTABLE3478_INT64_SUCCESSOR_SOURCE_ONLY"
assert replay["status"]=="PASS_COMPLETE_E891_SOURCE_REPLAY_ONLY"
assert source["source"]=={"bytes":11523263,"sha256":"e8910472b0e8d32a9881ddd00184fcbb93196810ffcd6bb592bcb814c4c8a921"}
assert source["parent_source"]=={"bytes":11522765,"sha256":"a7d96720b8d61387df347ca8c3508c64512d99fe0d51430f5ed802adddf595a1"}
for k,v in (("functions",3478),("units",30),("complete_parent_source_input_count",77),("original_direct_source_roles",33),("actual_admission_callees",193)):
 assert type(source[k]) is int and source[k]==v
assert source["consumer_lock_sha256"]=="2d340982d5728954448d6bcba73c882a38ed605c60d112e52b4669e0d377f828"
assert source["parent_inputs_before"]==source["parent_inputs_after"] and source["consumer_inputs_before"]==source["consumer_inputs_after"]
stages=source["source_processes"];assert set(stages)=={"parent-source-replay","parent-compose","successor-compose","partition"}
for name,t in stages.items():
 assert type(t["exit_code"]) is int and t["exit_code"]==0 and t["stderr"]["bytes"]==0
 assert all(t[k] is True for k in ("started","stdout_EOF","stderr_EOF","cleanup_completed"))
 assert all(t[k] is False for k in ("timed_out","kill_requested","kill_succeeded"))
assert len(replay["original_producer_readback"]["all_five_complete_outputs_compared"])==5
assert replay["original_producer_readback"]["original_all193_callee_gates_reexecuted"] is True
assert replay["all_original_fields_and_physical_identities_equal"] is True
for r in (source,replay):
 for k in ("compiler_executed","native_application_executed","Torch_executed","historical_qualification_transferred","runtime_qualified","full_argument_domain_qualification","full_pytorch_rewrite_complete"):assert r[k] is False
result={"schema":"heptatorch.e891.root-complete-actual-source-reports-readback.v1","status":"PASS_COMPLETE_ACTUAL_PARENT77_E891_AND_INDEPENDENT_SOURCE_REPORTS_READBACK_ONLY","full_original_reports":proofs,"complete_fields_equal_between_actual_stages":True,"all_3478_functions":True,"all_193_admission_callees":True,"all_30_units":True,"all_four_actual_source_children_exit0_dual_EOF":True,"independent_original_producer_all_five_outputs_reexecuted":True,"all_original_inputs_preserved":True,"native_built_by_this_evidence":False,"numerical_qualification_transferred":False,"full_pytorch_rewrite_complete":False}
raw=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode();(P/"root-readback.json").write_bytes(raw)
print(json.dumps({"status":result["status"],"files":len(proofs),"gzip_bytes":sum(x["complete_gzip"]["bytes"] for x in proofs),"raw_bytes":sum(x["complete_original"]["bytes"] for x in proofs),"root_readback":pin(raw)},sort_keys=True),flush=True)
