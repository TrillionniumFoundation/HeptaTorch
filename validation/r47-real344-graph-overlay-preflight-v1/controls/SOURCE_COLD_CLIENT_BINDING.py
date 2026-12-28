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
 need(ident(q["parent_binding"])=={"bytes":114519,"sha256":"388d4b1d22f8132ef4760ebaa17b0a75a497f7616d1acd84bf7dfaa16fa10bd0"},"unchanged complete original binding")
 m=types.ModuleType("_real344_source_cold_binding");m.__file__=q["parent_binding"]["path"];exec(compile(raw,m.__file__,"exec"),m.__dict__)
 A,fact=m.verify(read,parent)
 need(parent["source_index"]==q["cold_source_index"]and A==json.loads(read(q["cold_source_index"])),"complete unchanged cold source")
 need(parent["native"]==q["native"]and parent["cold_report"]==q["cold_report"],"same linked native and actual cold")
 need(fact["status"]=="PASS_COMPLETE_SOURCE_COLD_CLIENT_BINDING_ONLY"and fact["source82_and_both14_full_read"]and fact["all65_record_bytes_checked"]and fact["all_stack_paths_recomputed"],"all original parent source/cold/stack predicates")
 I,change=overlay(read,q,A)
 return I,{**fact,"source_index":q["source_index"],"cold_source_index":q["cold_source_index"],"explicit_client_overlay":change,"new196_qualification":None,"prior196_qualification_inherited":False,"new318_qualification":None,"prior318_qualification_inherited":False,"new344_qualification":None,"prior344_qualification_inherited":False}
FROZEN_ENDPOINT=json.loads('{"actual_receipts":[{"bytes":3136,"path":"/home/qq/HeptaTorch-work/r47-real344-graph-owner-sync-numeric-v1/actual-materialize-v1/receipts/real344-graph-sync-materialize-v1/RECEIPT.json","sha256":"f714e964ce2430815c8008d6bf9156ca227fe5895f1dbf3bb0aea402f953ad3f"},{"bytes":2840,"path":"/home/qq/HeptaTorch-work/r47-real344-graph-owner-sync-numeric-v1/actual-model-v1/receipts/real344-graph-sync-lifecycle-v1/RECEIPT.json","sha256":"994003e80f973ea27fc0f9498d230e4a350c24427a1f4d86d4d9fb357e616a7c"}],"cold_report":{"bytes":875266,"path":"/home/qq/HeptaTorch-work/r47-real344-complex-original64-numeric-v1/original-cold-v1/REPORT.json","sha256":"3a664534f635fd975505144c70a0d2307094bcf9effd30fcc942636a1866aef0"},"cold_source_index":{"bytes":37315,"path":"/home/qq/HeptaTorch-work/r47-real344-cast-composition-cast-v1/proposal-v4/STATIC_SOURCE_INDEX.json","sha256":"7f8557622802f924098f5339b9ac6d6c0826083cea0bd9c01609ea8f8beae238"},"materialization":{"bytes":10036,"path":"/home/qq/HeptaTorch-work/r47-real344-graph-owner-sync-numeric-v1/client-proposal-v1/REPORT.json","sha256":"a4fa8baefcb458258fa987e00ab641c4b08bb1b1b0349a780c47c6975f3050f1"},"model_report":{"bytes":1296,"path":"/home/qq/HeptaTorch-work/r47-real344-graph-owner-sync-numeric-v1/lifecycle-model-v1/REPORT.json","sha256":"26732cd0ac71d4cfe4a79e502c1d8182d81074a115e40d9a84fb9df5815a43d8"},"native":{"bytes":16748544,"path":"/home/qq/HeptaTorch-work/r47-real344-complex-original64-numeric-v1/original-cold-v1/cold/heptatorch","sha256":"82b33d85b2a0803c0cb61e197baaa53011b2730212b184973f1804a85b149aa5"},"new196_qualification":null,"new344_qualification":null,"parent_binding":{"bytes":114519,"path":"/home/qq/HeptaTorch-work/r47-real344-graph-owner-sync-numeric-v1/parent-prepared-v1/SOURCE_COLD_BINDING.py","sha256":"388d4b1d22f8132ef4760ebaa17b0a75a497f7616d1acd84bf7dfaa16fa10bd0"},"parent_endpoint":{"bytes":15481,"path":"/home/qq/HeptaTorch-work/r47-real344-graph-owner-sync-numeric-v1/parent-prepared-v1/ENDPOINT.json","sha256":"f017c9dc7f6d898fe09517b2ddc81038c21011c46c42da21e4d1421a82cb09e6"},"patch_spec":{"bytes":2065,"path":"/home/qq/HeptaTorch-work/r47-real344-graph-owner-sync-numeric-v1/controls-v1/PATCH_SPEC.json","sha256":"5220557c180865589f353cfdaed9436390ee6d84bc68af7adf15c06dc1327fda"},"prior196_qualification_inherited":false,"prior344_qualification_inherited":false,"schema":"r47.graph-owner-request-sync.source-cold-client-endpoint.v1","source_index":{"bytes":37587,"path":"/home/qq/HeptaTorch-work/r47-real344-graph-owner-sync-numeric-v1/overlay-prepared-v1/STATIC_SOURCE_INDEX.json","sha256":"edd1c6aadc2e75b5594a143b8d9c1ad21823f7669183b26616ec1ab8269e0642"}}')
