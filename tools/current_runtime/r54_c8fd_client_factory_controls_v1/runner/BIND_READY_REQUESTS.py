"""Pure binding of factory requests after the real full original32 success report.
This function reads pinned small metadata only; it neither runs the factory nor
promotes original32 evidence to fresh SOURCE, machine or numerical qualification.
"""
import copy,hashlib,json,re
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique(items):
 result={}
 for k,v in items:need(k not in result,"unique complete JSON key");result[k]=v
 return result
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def full_row(r):
 need(type(r)is dict and set(r)=={"path","bytes","sha256"}and type(r["path"])is str and type(r["bytes"])is int and r["bytes"]>=0 and type(r["sha256"])is str and re.fullmatch("[0-9a-f]{64}",r["sha256"])is not None,"exact whole input row")
 p=Path(r["path"]);need(p.is_absolute()and str(p)==r["path"]and ".."not in p.parts,"ordinary absolute locator")
 return r
def transition(before,after,fields):
 old,new=parse(before),parse(after);restored=copy.deepcopy(new)
 need(set(old)==set(new)and len(set(fields))==len(fields),"closed metadata keys and declared unique changes")
 for name in fields:restored[name]=old[name]
 need(restored==old and all(old[k]!=new[k]for k in fields),"exact complete changed fields")
 return dict(schema="r54.c8fd.client-factory.complete-metadata-inverse.v1",before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),fields=fields,whole_forward_equal=True,whole_reverse_equal=True)
def derive(read,q):
 need(type(q)is dict and set(q)=={"schema","ready","original32_report","resource_profile"}and q["schema"]=="r54.c8fd.client-factory.bind-ready-inputs.v1","closed request binding input")
 need(q["ready"]is True,"unbound metadata request rejected before read")
 need(q["resource_profile"]in FIXED["profiles"],"explicit selection of an existing resource boundary")
 full_row(q["original32_report"]);seen={}
 def take(r):
  full_row(r);raw=read(r);need(type(raw)is bytes and pin(raw)=={k:r[k]for k in("bytes","sha256")},"entire pinned metadata")
  prior=seen.get(r["path"]);need(prior is None or prior==r,"one metadata identity");seen[r["path"]]=dict(r);return raw
 caller_raw=take(FIXED["caller_template"]);launch_raw=take(FIXED["launch_template"]);factory_raw=take(FIXED["factory_template"]);report_raw=take(q["original32_report"])
 caller,launch,factory,report=map(parse,(caller_raw,launch_raw,factory_raw,report_raw))
 need(caller["ready"]is False and caller["factory_request"]is None and caller["request_inverse"]is None and caller["resource_profile"]is None and caller["resource"]is None,"complete unbound caller remains unchanged until binding")
 need(factory["ready"]is False and factory["original32_report"]is None and factory["original32_executor"]==FIXED["original32_executor"],"final fixed-v2 factory request")
 need(report["schema"]=="r47.source-original65.original32-caller-actual.v1"and report["status"]=="PASS_ALL32_GENUINE_CALLER"and report["executor_status"]=="PASS_ALL32_ORIGINAL_CONTROLS_WITH_GENUINE_COMPLETE_POSITIVE"and report["controls_executed"]==report["controls_passed"]==32,"real all32 successful report required")
 need(report["original_executor"]==FIXED["original32_executor"]and report["binding"]==FIXED["source_binding"]and report["actual_request"]==FIXED["binding_request"],"same exact v2 executor and current source binding")
 need(report["resource"]==FIXED["profiles"]["original32_full_result"]and report["cpu_limit"]==[900,900],"unchanged original32 runtime resource")
 need(all(report[k]is None for k in("full_SOURCE_admission","full3043_qualification","full_PyTorch_qualification")),"no inherited end-to-end qualification")
 need(launch["stdin"].encode()==caller_raw and launch["ready"]is False and launch["timeout_seconds"]is None and launch["memory_max_bytes"]is None and launch["selected_for_execution"]is False,"whole unbound launch and caller")
 files={}
 def emit(name,raw):
  need(name not in files and Path(name).name==name,"unique complete bound payload")
  row=dict(path=FIXED["controls"]+"/"+name,**pin(raw));files[name]=dict(**row,whole_utf8=raw.decode());return row
 factory.update(ready=True,original32_report=q["original32_report"]);ready_factory=enc(factory)
 fr=emit("FACTORY_REQUEST.ready.json",ready_factory)
 fi=emit("FACTORY_REQUEST_READY_WHOLE_INVERSE.json",enc(transition(factory_raw,ready_factory,["ready","original32_report"])))
 caller.update(ready=True,factory_request=fr,request_inverse=fi,resource_profile=q["resource_profile"],resource=FIXED["profiles"][q["resource_profile"]])
 ready_caller=enc(caller);cr=emit("CALLER_REQUEST.ready.json",ready_caller)
 ci=emit("CALLER_REQUEST_READY_WHOLE_INVERSE.json",enc(transition(caller_raw,ready_caller,["ready","factory_request","request_inverse","resource_profile","resource"])))
 launch.update(ready=True,status="PREPARED_FULL_ORIGINAL32_RECORDED_FACTORY_RUN_NOT_EXECUTED",stdin=ready_caller.decode(),timeout_seconds=caller["resource"]["timeout_seconds"],memory_max_bytes=caller["resource"]["memory_max_bytes"])
 lr=emit("LAUNCH.ready.json",enc(launch))
 li=emit("LAUNCH_READY_WHOLE_INVERSE.json",enc(transition(launch_raw,enc(launch),["ready","status","stdin","timeout_seconds","memory_max_bytes"])))
 for path in sorted(seen):take(seen[path])
 tool_fields=("host","executable","args","stdin","cwd","env","timeout_seconds","memory_max_bytes","nice","cpu_quota_percent","idempotency_key")
 projection={k:launch[k]for k in tool_fields}
 proof=dict(schema="r54.c8fd.client-factory.bound-requests-proof.v1",status="PREPARED_FULL32_BOUND_METADATA_ONLY",original32_report=q["original32_report"],resource_profile=q["resource_profile"],resource=caller["resource"],complete_input_rows=[seen[p]for p in sorted(seen)],all_input_bytes_reread=True,actual_factory_execution=False,actual_wrapper_execution=False,actual_PREPARE_execution=False,full3043_qualification=None,full_PyTorch_qualification=None,files=dict(factory_request=fr,factory_inverse=fi,caller_request=cr,caller_inverse=ci,launch=lr,launch_inverse=li),execution_tool_fields=list(tool_fields),execution_tool_arguments=projection,launch_metadata_excluded_from_tool_arguments=True)
 emit("BOUND_REQUESTS_PROOF.json",enc(proof))
 return dict(schema="r54.c8fd.client-factory.bound-metadata-payloads.v1",files=[files[k]for k in sorted(files)],proof=proof)
FIXED=json.loads("{\"controls\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1\",\"caller_template\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/CALLER_REQUEST.unbound.json\",\"bytes\":3635,\"sha256\":\"35f13272802b6b1b4aad8639f368d735c1e288936d674e219349429283e72bd8\"},\"launch_template\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-client-factory-runner-controls-v1/LAUNCH.unbound.json\",\"bytes\":4632,\"sha256\":\"0de542979e38d5d72c49b26e01040239118d125810fba778c20bac99cfad1363\"},\"factory_template\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-client-binding-controls-v1/FACTORY_REQUEST.unbound.json\",\"bytes\":3198,\"sha256\":\"af6b9d8887e06d349e7e757543082bc808444e02f4fde104f749d7bf14d07e40\"},\"profiles\":{\"existing_collect_only\":{\"cpu_seconds\":15,\"alarm_seconds\":30,\"timeout_seconds\":35,\"memory_max_bytes\":536870912},\"original32_full_result\":{\"cpu_seconds\":900,\"alarm_seconds\":1200,\"timeout_seconds\":1210,\"memory_max_bytes\":2147483648}},\"original32_executor\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/original32-r54-c8fd-source-v5-controls-v2/EXECUTOR.source-v5.py\",\"bytes\":33010,\"sha256\":\"43f7c3b205daf39e786b2b3ba8c879113e3ba218469736d7378a54e123b6229c\"},\"source_binding\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-binding-controls-v1/SOURCE_COLD_BINDING.py\",\"bytes\":56755,\"sha256\":\"b588e2df42dd459f341db1c6f9a1c357967354c76408401011bcede85d8b84c5\"},\"binding_request\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-binding-actual-v1/BINDING_REQUEST_READY.json\",\"bytes\":369,\"sha256\":\"b62663fc744e1236b62a69f73eb245b7310eea97496de7d77f15d0597f7a09c0\"}}")
