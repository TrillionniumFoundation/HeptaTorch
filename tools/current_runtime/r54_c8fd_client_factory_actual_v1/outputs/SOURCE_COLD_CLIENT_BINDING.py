"""Bind current c8fd SOURCE and supervised original65 to the unchanged original3043 clients."""
import hashlib,json,types,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def need(v,m):
 if not v:raise AssertionError(m)
def module(read,e,name):
 raw=read(e);m=types.ModuleType(name);m.__file__=e["path"];exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
def complete_positive(read,B,row):
 n=row["decoded"]["bytes"]
 need(type(n)is int and 0<=n<=134217728,"original32 bounded complete positive size")
 raw=read(row["compressed"]);need(pin(raw)==ident(row["compressed"]),"whole original32 compressed positive")
 decoder=zlib.decompressobj();result=decoder.decompress(raw,n+1)
 need(len(result)==n and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
      and decoder.flush()==b""and pin(result)==row["decoded"],"whole original32 positive stream and exact decoded bytes")
 need(B.encode(B.parse(result))==result,"canonical complete original32 positive without numeric loss")
 return result
def cold_report_value(endpoint,fact):
 return dict(schema="r54.c8fd.complete-source-original65-client-cold-report.v1",
  status="PASS_CURRENT_C8FD_COMPLETE_SOURCE_ORIGINAL65_BINDING_ONLY",
  source_index=fact["source_index"],native=fact["native"],
  source_binding=endpoint["binding"],source_binding_request=endpoint["binding_request"],
  source_contract=endpoint["source_contract"],original32_positive=endpoint["original32_positive"],
  original32_report=endpoint["original32_report"],original32_complete_result=endpoint["original32_complete_result"],
  original65_report=fact["machine"]["cold_report"],original65_build=fact["machine"]["original_build"],
  cold_authority=fact["cold_authority"],all65_record_bytes_checked=fact["all65_record_bytes_checked"],
  all_stack_paths_recomputed=fact["all_stack_paths_recomputed"],
  original14_limits_unchanged=fact["original14_limits_unchanged"],
  all110_source_and_cold_member_bytes_equal=fact["all110_source_and_cold_member_bytes_equal"],
  full_SOURCE_admission=fact["full_SOURCE_admission"],additional_process_started=False,
  numerical_qualification=None,full3043_qualification=None,full_PyTorch_qualification=None)
def verify(read,q):
 need(q==FROZEN_ENDPOINT and q["ready"]is True,"complete frozen ready current c8fd endpoint")
 source_cold=json.loads(read(q["source_cold_endpoint"]))
 need(source_cold["schema"]=="r54.c8fd.recorded-complete-source-original65-endpoint.v1"
      and source_cold["ready"]is True,"complete current SOURCE/original65 bridge")
 need(source_cold["binding"]==q["source_cold_binding"],"same complete SOURCE/cold binding")
 need(ident(q["source_cold_binding"])=={"bytes":56755,"sha256":"b588e2df42dd459f341db1c6f9a1c357967354c76408401011bcede85d8b84c5"},"complete current SOURCE/cold verifier")
 for key in("source_index","cold_report","native"):need(source_cold[key]==q[key],"exact current endpoint "+key)
 need(q["source_index"]==q["cold_source_index"],"clients and machine code belong to the same admitted source")
 need(ident(q["source_index"])=={"bytes":41463,"sha256":"e04b67b7dacf2ccb79d0c651e6be942b0d3a00c0db2690d82da5201fb602a672"},"whole new source index")
 need(ident(q["native"])=={"bytes":16773120,"sha256":"a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef"},"whole actual supervised current image")
 B=module(read,q["source_cold_binding"],"_getw32_original65_binding")
 source_request=B.parse(read(source_cold["binding_request"]))
 need(source_request["schema"]=="r47.page-cursor.complete-source-original65-binding.v1"
      and source_request["ready"]is True and source_request["source_contract"]==source_cold["source_contract"],
      "actual genuine complete SOURCE request and contract")
 contract=B.parse(read(source_cold["source_contract"]))
 need(contract["ready"]is True and contract["current_endpoint"]["source_index"]==q["source_index"]
      and contract["native"]==q["native"]and contract["limits"]==source_cold["limits"],
      "same current SOURCE/cold complete endpoint and original limits")
 M,I,source_cold_fact=B.verify(read,source_request)
 recorded_positive=complete_positive(read,B,source_cold["original32_positive"])
 need(B.encode(source_cold_fact)==recorded_positive,"entire fresh SOURCE/machine result equals genuine original32 positive bytes")
 need(source_cold["original65_build"]==source_cold_fact["machine"]["original_build"]
      and source_cold["original65_report"]==source_cold_fact["machine"]["cold_report"]
      and B.encode(source_cold["cold_authority"])==B.encode(source_cold_fact["cold_authority"]),
      "same fully reverified original65 build and actual runtime authority")
 cold_raw=read(q["cold_report"])
 need(cold_raw==B.encode(cold_report_value(source_cold,source_cold_fact)),"entire current cold report independently reconstructs from fresh full binding")
 need(source_cold_fact["status"]=="PASS_RECORDED_CUMULATIVE_SOURCE_AND_ACTUAL65_ONLY","full original SOURCE and65 records")
 need(I==json.loads(read(q["source_index"])),"complete current index")
 groups={}
 for key,count in(("source82",82),("client14",14),("canonical_client14",14)):
  need(len(I[key])==count,"complete physical source and both clients")
  groups[key]={name:read(e)for name,e in I[key].items()}
 need(I["source82"]["tools/stack_budget/inspect_stack.py"]==q["stack_inspector"],"same original stack inspector")
 need(ident(q["stack_inspector"])=={"bytes":4962,"sha256":"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"},"original stack inspector complete bytes")
 S=module(read,q["stack_inspector"],"_getw32_original_stack_inspector")
 J=json.loads(read(source_cold["original65_build"]));root=Path(source_cold["original65_build"]["path"]).parent
 need(len(J["units"])==64 and len(J["processes"])==65,"original64+link")
 views=[]
 for row in J["units"]:
  name=row["name"];src=groups["source82"]["tools/current_runtime/source/units/"+name+".hepta"]
  need(pin(src)["sha256"]==row["source_sha256"],"same physical unit")
  obj=read(dict(path=str(root/(name+".o")),bytes=row["object_bytes"],sha256=row["object_sha256"]))
  views.append(S.inspect(src,obj))
 budget=S.longest(views)
 need({k:v for k,v in budget.items()if k!="per_function_path_bytes"}==J["stack"],"all native stack paths independently recomputed")
 need(budget["maximum_path_bytes"]<=M.LIMITS["stack_path_bytes"]and budget["required_stack_bytes"]<=M.LIMITS["stack_bytes"],"original native stack limits")
 clients=dict(mode="same_complete_SOURCE_endpoint",source_index=q["source_index"],cold_source_index=q["cold_source_index"],client14=I["client14"],canonical_client14=I["canonical_client14"],all28_whole_files_checked=True,separate_post_cold_overlay=False)
 return I,dict(status="PASS_CURRENT_C8FD_COMPLETE_SOURCE_COLD_CLIENT_BINDING_ONLY",source_index=q["source_index"],cold_source_index=q["cold_source_index"],native=q["native"],source82_and_both14_full_read=True,all65_record_bytes_checked=True,all_stack_paths_recomputed=True,stack={k:v for k,v in budget.items()if k!="per_function_path_bytes"},complete_current_clients=clients,complete_source_and_cold=source_cold_fact,new196_qualification=None,prior196_qualification_inherited=False,new318_qualification=None,prior318_qualification_inherited=False,new344_qualification=None,prior344_qualification_inherited=False,full3043_qualification=None,full_PyTorch_qualification=None)
FROZEN_ENDPOINT=json.loads("{\"schema\":\"r54.c8fd.original3043.source-cold-client-endpoint.v1\",\"source_cold_endpoint\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-client-binding-prepared-v1/SOURCE_COLD_ENDPOINT.json\",\"bytes\":9763,\"sha256\":\"200c6994c376cc54d86962577d06f4f6b7b11001ffd0ee04ceb1dc8fabfdbe09\"},\"source_cold_binding\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-binding-controls-v1/SOURCE_COLD_BINDING.py\",\"bytes\":56755,\"sha256\":\"b588e2df42dd459f341db1c6f9a1c357967354c76408401011bcede85d8b84c5\"},\"source_index\":{\"bytes\":41463,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/CANONICAL_SOURCE_INDEX.json\",\"sha256\":\"e04b67b7dacf2ccb79d0c651e6be942b0d3a00c0db2690d82da5201fb602a672\"},\"cold_source_index\":{\"bytes\":41463,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/CANONICAL_SOURCE_INDEX.json\",\"sha256\":\"e04b67b7dacf2ccb79d0c651e6be942b0d3a00c0db2690d82da5201fb602a672\"},\"cold_report\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-client-binding-prepared-v1/CURRENT_SOURCE_COLD_REPORT.json\",\"bytes\":9559,\"sha256\":\"32e08788461de65ea0cd0c5febb2b5abc33962715a57c9c57e3869697ee7cd26\"},\"native\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-supervised65-actual-v2/cold/heptatorch\",\"bytes\":16773120,\"sha256\":\"a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef\"},\"stack_inspector\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/candidate/source82/tools/stack_budget/inspect_stack.py\",\"bytes\":4962,\"sha256\":\"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92\"},\"new344_qualification\":null,\"prior344_qualification_inherited\":false,\"ready\":true}")
