"""Verify the unchanged native/source endpoint and an exact two-client ownership-sync overlay."""
import ast,hashlib,json,types
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def need(v,m):
 if not v:raise ValueError(m)
def method(b):
 rows=[n for n in ast.parse(b).body if isinstance(n,ast.ClassDef)and n.name=="_OwnedGraphNativeSession"];need(len(rows)==1,"one owned session")
 methods=[n for n in rows[0].body if isinstance(n,ast.FunctionDef)and n.name=="request"];need(len(methods)==1,"one request")
 n=methods[0];return b"".join(b.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
def overlay(read,q,A):
 need(q==FROZEN_ENDPOINT,"complete frozen client-overlay endpoint")
 I=json.loads(read(q["source_index"]));mr=json.loads(read(q["materialization"]));spec=json.loads(read(q["patch_spec"]))
 need(mr["status"]=="PASS_EXACT_TWO_CLIENT_REQUEST_SYNC_CORRECTION"and mr["source_parent_index"]==q["cold_source_index"],"exact materialization parent")
 need(mr["files"]==28 and mr["other26_byte_identical"]and mr["original_graph_probe_and_sync_unchanged"]and mr["original_native_transport_unchanged"],"full client and transport scope")
 need(mr["patch_spec"]==q["patch_spec"],"same exact patch")
 expected={**A,"schema":"r47.graph-owner-request-sync.static-source-index.v1","status":"PASS_EXACT_TWO_CLIENT_REQUEST_SYNC_SOURCE_ONLY","parent_index":q["cold_source_index"],**mr["client_files"]}
 need(I==expected,"only explicit 28 client locators and overlay metadata changed")
 need(len(I["source82"])==82 and I["source82"]==A["source82"],"all82 native source declarations identical")
 before=spec["whole_before_utf8"].encode();after=spec["whole_after_utf8"].encode()
 need(pin(before)==spec["before"]and pin(after)==spec["after"],"complete request bodies")
 inv=json.loads(read(mr["whole_file_inverse"]));need(set(inv["files"])=={"client14","canonical_client14"}and inv["original_other26_files_byte_identical"],"complete two-file inverse")
 changed=[]
 for group in("client14","canonical_client14"):
  need(len(I[group])==14 and set(I[group])==set(A[group]),"same complete 14 client members")
  for name,e in I[group].items():
   old=read(A[group][name]);new=read(e)
   if name=="heptatorch/_tensor.py":
    x=inv["files"][group]
    need(x["member"]==name and x["before"]==pin(old)and x["after"]==pin(new),"whole file pins")
    need(x["whole_before_utf8"].encode()==old and x["whole_after_utf8"].encode()==new,"whole file inverse custody")
    need(method(old)==before and method(new)==after,"exact named method boundary")
    need(old.count(before)==new.count(after)==1 and old.replace(before,after,1)==new and new.replace(after,before,1)==old,"unique bidirectional method splice")
    changed.append(dict(group=group,member=name,before=A[group][name],after=e))
   else:need(old==new,"remaining26 whole bytes unchanged")
   compile(new,name,"exec")
 need(len(changed)==2,"only two changed files")
 model=json.loads(read(q["model_report"]));read(model["proof"])
 need(model["status"]=="PASS_DIFFERENTIAL_CLIENT_LIFECYCLE_MODEL"and model["comparison_count"]==40,"complete differential lifecycle model")
 need(model["transport_modeled"]and model["native_executed"]is False and model["native_equivalence_not_yet_qualified"],"model is not native qualification")
 need(model["all_application_grad_mode_and_finalizer_effects_equal"]and model["all_owner_final_states_equal"]and model["original_per_frame_sync_unchanged"],"owner lifecycle and per-frame observation")
 need(len(model["negative_controls"])==4 and all(x["rejected"]for x in model["negative_controls"]),"actual bad-cleanup and lock-order mutations")
 actual=[]
 for entry in q["actual_receipts"]:
  r=json.loads(read(entry))
  need(r["exit_code"]==0 and r["output_complete"]and r["observation_check"]is True and not r["supervisor_timeout"]and r["error"]is None,"actual original source-profile completion")
  need(r["timeout_seconds"]==180 and r["memory_max_bytes"]==2147483648,"original180s2GiB profile")
  for k in("request","launch","unit_before","unit_after","stdout","stderr","observed_cgroup"):read(r[k])
  need(not read(r["stderr"]),"empty actual stderr")
  o=json.loads(read(r["observed_cgroup"]))
  need(o["actual_command"]==r["command"]and o["unit"]==r["unit"]and o["memory_max"]=="2147483648"and o["runtime_max_seconds"]==180,"observed original resource limits")
  actual.append(entry)
 return I,dict(schema="r47.graph-owner-request-sync.explicit-client-overlay.v1",parent_source_index=q["cold_source_index"],source_index=q["source_index"],changed_files=changed,all28_whole_files_checked=True,all82_native_source_descriptors_unchanged=True,whole_two_file_forward_inverse=True,original_transport_and_graph_probe_unchanged=True,original_per_frame_sync_unchanged=True,model_report=q["model_report"],actual_materialization_and_model=actual,new196_qualification=None)
def verify(read,q):
 need(q==FROZEN_ENDPOINT,"frozen endpoint")
 parent=json.loads(read(q["parent_endpoint"]));raw=read(q["parent_binding"])
 need(ident(q["parent_binding"])=={"bytes":95932,"sha256":"4e2a66a1182b120d2b9048b22f80589fc53598deca64610ce149afc73aae36df"},"unchanged complete original binding")
 m=types.ModuleType("_original196_source_cold_binding");m.__file__=q["parent_binding"]["path"];exec(compile(raw,m.__file__,"exec"),m.__dict__)
 A,fact=m.verify(read,parent)
 need(parent["source_index"]==q["cold_source_index"]and A==json.loads(read(q["cold_source_index"])),"complete unchanged cold source")
 need(parent["native"]==q["native"]and parent["cold_report"]==q["cold_report"],"same linked native and actual cold")
 need(fact["status"]=="PASS_COMPLETE_SOURCE_COLD_CLIENT_BINDING_ONLY"and fact["source82_and_both14_full_read"]and fact["all65_record_bytes_checked"]and fact["all_stack_paths_recomputed"],"all original parent source/cold/stack predicates")
 I,change=overlay(read,q,A)
 return I,{**fact,"source_index":q["source_index"],"cold_source_index":q["cold_source_index"],"explicit_client_overlay":change,"new196_qualification":None,"prior196_qualification_inherited":False,"new318_qualification":None,"prior318_qualification_inherited":False}
FROZEN_ENDPOINT=json.loads("{\"schema\":\"r47.graph-owner-request-sync.source-cold-client-endpoint.v1\",\"parent_binding\":{\"bytes\":95932,\"path\":\"/home/qq/HeptaTorch-work/r47-highrank-half-release-original196-numeric-v1/prepared-v1/SOURCE_COLD_BINDING.py\",\"sha256\":\"4e2a66a1182b120d2b9048b22f80589fc53598deca64610ce149afc73aae36df\"},\"parent_endpoint\":{\"bytes\":14831,\"path\":\"/home/qq/HeptaTorch-work/r47-highrank-half-release-original196-numeric-v1/prepared-v1/ENDPOINT.json\",\"sha256\":\"2e3e0d9f9fc2f75e5ab9f50e89adc0349e416576ea0593118b0c254a377547b4\"},\"source_index\":{\"path\":\"/home/qq/HeptaTorch-work/r47-graph-owner-sync-root-v1/overlay-prepared-v1/STATIC_SOURCE_INDEX.json\",\"bytes\":37030,\"sha256\":\"f545ccc94a7c127e2dc63365c37a3ec50330335db287c1cf2f98930c23d3d67b\"},\"cold_source_index\":{\"bytes\":36965,\"path\":\"/home/qq/HeptaTorch-work/r47-highrank-half-release-root-v1/proposal-v1/STATIC_SOURCE_INDEX.json\",\"sha256\":\"0aac865e408dde80301878c9be97fefab128288d3b78c9fc2514208161855d3b\"},\"native\":{\"bytes\":16744448,\"path\":\"/home/qq/HeptaTorch-work/r47-highrank-half-release-original64-numeric-v1/original-cold-v1/cold/heptatorch\",\"sha256\":\"1584719963245818486c21d042dfe0d3cb281083babb8e392beda00fb9316a71\"},\"cold_report\":{\"bytes\":803525,\"path\":\"/home/qq/HeptaTorch-work/r47-highrank-half-release-original64-numeric-v1/original-cold-v1/REPORT.json\",\"sha256\":\"882dea632124662a8208bd1bbba71cde0c3f53ba1b2e538214fba4743bb29653\"},\"materialization\":{\"path\":\"/home/qq/HeptaTorch-work/r47-graph-owner-sync-root-v1/client-proposal-v1/REPORT.json\",\"bytes\":9703,\"sha256\":\"7bdf0adb120a8107bcef2adea26d108419b4d175b3015456318004b90eb413b0\"},\"patch_spec\":{\"path\":\"/home/qq/HeptaTorch-work/r47-graph-owner-sync-root-v1/controls-v1/PATCH_SPEC.json\",\"bytes\":2065,\"sha256\":\"5220557c180865589f353cfdaed9436390ee6d84bc68af7adf15c06dc1327fda\"},\"model_report\":{\"path\":\"/home/qq/HeptaTorch-work/r47-graph-owner-sync-root-v1/lifecycle-model-v1/REPORT.json\",\"bytes\":1285,\"sha256\":\"c6cf8241ee3f600037f12c7083da37dee888638e5eaa88187d557d9cb48c41d9\"},\"actual_receipts\":[{\"path\":\"/home/qq/HeptaTorch-work/r47-graph-owner-sync-root-v1/actual-model-v1/receipts/graph-request-sync-lifecycle-c210-v1/RECEIPT.json\",\"bytes\":2776,\"sha256\":\"73f9c59f57d11ae112bb41c20909586075beece4b9ec2f850c8ad87af9e146a2\"},{\"path\":\"/home/qq/HeptaTorch-work/r47-graph-owner-sync-root-v1/actual-materialize-v1/receipts/graph-request-sync-materialize-c210-v1/RECEIPT.json\",\"bytes\":3067,\"sha256\":\"385a619c5255486fc0a3a8c4f302e158d3e92d07a6f30138ee82087e3d17a6cc\"}],\"new196_qualification\":null,\"prior196_qualification_inherited\":false}")
