"""Bind the actual getter32 source and original65 build to fresh original344 runs."""
import hashlib,json,types
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def need(v,m):
 if not v:raise AssertionError(m)
def module(read,e,name):
 raw=read(e);m=types.ModuleType(name);m.__file__=e["path"];exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
def verify(read,q):
 need(q==FROZEN_ENDPOINT,"complete frozen getter32 endpoint")
 source_cold=json.loads(read(q["source_cold_endpoint"]))
 need(source_cold["binding"]==q["source_cold_binding"],"same complete SOURCE/cold binding")
 need(ident(q["source_cold_binding"])=={"bytes":23450,"sha256":"59091da679d9d7ac27774c1b5286c46fb439549900f053e320f70b34896ad26c"},"original complete SOURCE/cold verifier")
 for key in("source_index","cold_report","native"):need(source_cold[key]==q[key],"exact current endpoint "+key)
 need(q["source_index"]==q["cold_source_index"],"clients and machine code belong to the same admitted source")
 need(ident(q["source_index"])=={"bytes":43784,"sha256":"ba7628698a3aa3e64363cf824a6213aece5bfb2e3333224507f8a26c6a956ff4"},"whole new source index")
 need(ident(q["native"])=={"bytes":16744448,"sha256":"c3103d6d9b875deed38cad502cfc4c6fe33ec63ffbfb89cfffa7f6c356b3187f"},"whole freshly linked getter32 image")
 B=module(read,q["source_cold_binding"],"_getw32_original65_binding")
 M,I,source_cold_fact=B.verify(read,source_cold)
 need(source_cold_fact["status"]=="PASS_RECORDED_CUMULATIVE_SOURCE_AND_ACTUAL65_ONLY","full original SOURCE and65 records")
 need(I==json.loads(read(q["source_index"])),"complete current index")
 groups={}
 for key,count in(("source82",82),("client14",14),("canonical_client14",14)):
  need(len(I[key])==count,"complete physical source and both clients")
  groups[key]={name:read(e)for name,e in I[key].items()}
 need(I["source82"]["tools/stack_budget/inspect_stack.py"]==q["stack_inspector"],"same original stack inspector")
 need(ident(q["stack_inspector"])=={"bytes":4962,"sha256":"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"},"original stack inspector complete bytes")
 S=module(read,q["stack_inspector"],"_getw32_original_stack_inspector")
 H=json.loads(read(source_cold["cold_handoff"]));J=json.loads(read(H["original65"]));root=Path(H["original65"]["path"]).parent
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
 return I,dict(status="PASS_GETW32_COMPLETE_SOURCE_COLD_CLIENT_BINDING_ONLY",source_index=q["source_index"],cold_source_index=q["cold_source_index"],native=q["native"],source82_and_both14_full_read=True,all65_record_bytes_checked=True,all_stack_paths_recomputed=True,stack={k:v for k,v in budget.items()if k!="per_function_path_bytes"},complete_current_clients=clients,complete_source_and_cold=source_cold_fact,new196_qualification=None,prior196_qualification_inherited=False,new318_qualification=None,prior318_qualification_inherited=False,new344_qualification=None,prior344_qualification_inherited=False)
FROZEN_ENDPOINT=json.loads("{\"schema\":\"r47.getw32-fp8.original344.source-cold-client-endpoint.v1\",\"source_cold_endpoint\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-getw32-fp8-exact-composition-cast-v1/original344-v1/controls/RECORDED_SOURCE_COLD_ENDPOINT.json\",\"bytes\":14039,\"sha256\":\"570cf8844da8b510c153fae8850c36316a36e226755b738af917872570209022\"},\"source_cold_binding\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-getw32-fp8-exact-composition-cast-v1/fp8-original65-controls-v3/SOURCE_COLD_BINDING.py\",\"bytes\":23450,\"sha256\":\"59091da679d9d7ac27774c1b5286c46fb439549900f053e320f70b34896ad26c\"},\"source_index\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-getw32-fp8-exact-composition-cast-v1/full-semantic-source-proposal-v4/STATIC_SOURCE_INDEX.json\",\"bytes\":43784,\"sha256\":\"ba7628698a3aa3e64363cf824a6213aece5bfb2e3333224507f8a26c6a956ff4\"},\"cold_source_index\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-getw32-fp8-exact-composition-cast-v1/full-semantic-source-proposal-v4/STATIC_SOURCE_INDEX.json\",\"bytes\":43784,\"sha256\":\"ba7628698a3aa3e64363cf824a6213aece5bfb2e3333224507f8a26c6a956ff4\"},\"cold_report\":{\"bytes\":316583,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-getw32-fp8-exact-composition-cast-v1/fp8-original-cold-v3/REPORT.json\",\"sha256\":\"049170833526f406c54478a1f9b69ddadc198ed27935ce42a872364f7a197195\"},\"native\":{\"bytes\":16744448,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-getw32-fp8-exact-composition-cast-v1/fp8-original-cold-v3/cold/heptatorch\",\"sha256\":\"c3103d6d9b875deed38cad502cfc4c6fe33ec63ffbfb89cfffa7f6c356b3187f\"},\"stack_inspector\":{\"bytes\":4962,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-getw32-fp8-exact-composition-cast-v1/full-semantic-source-proposal-v4/candidate/source82/tools/stack_budget/inspect_stack.py\",\"sha256\":\"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92\"},\"new344_qualification\":null,\"prior344_qualification_inherited\":false}")
