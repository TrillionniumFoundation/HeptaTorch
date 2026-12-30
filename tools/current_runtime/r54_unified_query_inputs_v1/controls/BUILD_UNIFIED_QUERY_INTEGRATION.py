import ast,base64,copy,hashlib,json,pathlib,types
P=pathlib.Path("/tmp/heptatorch-d5c0a953b5f8-unified-source-bridge");O=P/"query-parent-v5/prepared";D=P/"query-unified-v1";E=D/"prepared";E.mkdir(parents=True,exist_ok=True)
H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
ROOT=H+"/r54-unified-matching-copy-phase64-query-source-controls-v1";NAME="r54-unified-matching-copy-phase64-source-v1";UNIT="heptatorch-r47-c188-"+NAME+"-followupv2.service"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def module(n,b):
 m=types.ModuleType(n);m.__file__="/immutable/unified/query/"+n;exec(compile(b,m.__file__,"exec"),m.__dict__);return m
def assign(raw,name):
 s=raw.decode()
 for n in ast.parse(s).body:
  if isinstance(n,ast.Assign)and any(isinstance(x,ast.Name)and x.id==name for x in n.targets):return ast.get_source_segment(s,n)
 raise KeyError(name)
def fn(raw,name):
 s=raw.decode()
 return next(ast.get_source_segment(s,n)for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name)
def step(raw,a,b,label,edits):
 a,b=a.encode(),b.encode();assert a!=b and raw.count(a)==1,(label,raw.count(a))
 at=raw.index(a);out=raw[:at]+b+raw[at+len(a):];assert out.count(b)==1 and out.replace(b,a,1)==raw,label
 edits.append(dict(label=label,offset=at,before=a.decode(),after=b.decode(),whole_before=pin(raw),whole_after=pin(out)));return out
def inv(a,b,edits):
 r=dict(before=dict(pin(a),whole_utf8=a.decode()),after=dict(pin(b),whole_utf8=b.decode()),edits=edits)
 value=b
 for e in reversed(edits):
  old,new=e.get("before",e.get("before_utf8")).encode(),e.get("after",e.get("after_utf8")).encode()
  assert pin(value)==e["whole_after"]and value.count(new)==1
  value=value.replace(new,old,1);assert pin(value)==e["whole_before"]
 assert value==a
 return r
def cumulative(name,b,edits):
 q=json.loads((O/name).read_bytes());before=q["before"]["whole_utf8"].encode()
 q["after"]=dict(pin(b),whole_utf8=b.decode());q["edits"]+=edits
 inv(before,b,q["edits"]);return q
prefix="query-page-cursor-v1/";inputs=prefix+"inputs/"
oldI=(O/prefix/"PAGE_CURSOR_QUERY_INTEGRATION.py").read_bytes();oldT=(O/prefix/"PAGE_CURSOR_QUERY_GROUP_TASK.py").read_bytes()
Prior=module("previous_query",oldI)
oldc=json.loads((O/"PRODUCER_CONTRACT.json").read_bytes())
sc=json.loads((P/"source110-v1/PRODUCER_CONTRACT.json").read_bytes())
sr=(P/"source110-v1/SOURCE110_REPORT.actual.json").read_bytes();sh=(P/"source110-v1/SOURCE110_HANDOFF.actual.json").read_bytes();report=json.loads(sr);rows=report["output_rows"]
source=(P/"source110-v1/MATERIALIZE_UNIFIED_SOURCE110.v1.py").read_bytes();sourcepacket=(P/"source110-v1/PACKET.json").read_bytes()
newendpoint=dict(source_index=report["source_index"],original_index=report["origin_index"],member_path_map=report["member_path_map"])
sroot=sc["source_root"]
U=dict(schema="r54.unified-query.complete-endpoint-authority.v1",current_endpoint=newendpoint,previous_matching_endpoint=oldc["current_endpoint"],previous_query_integration=pin(oldI),whole_source110_producer=pin(source),source110_packet=dict(path=sroot+"/REQUEST.original.json",**pin(sourcepacket)),source110_actual_report=dict(path=sroot+"/REPORT.json",**pin(sr)),source110_actual_handoff=dict(path=sroot+"/HANDOFF.json",**pin(sh)))
fp=json.loads((D/"factory/PREPARATION.json").read_bytes())
K=copy.deepcopy(Prior.K);K.update(newendpoint);K.update(unit=UNIT,current_counts=sc["physical_counts"],baseline_counts=dict(zip(("functions","blocks","instructions"),fp["baseline_counts"])),runtime_after=fp["runtime"],runtime_before=fp["baseline"],factory=fp["factory"],model_controller=fp["model"],factory_proof=fp["deterministic_proof"],current_composition=rows["COMPLETE110_DERIVATION.json"],current_parent_index=sc["original_numeric_endpoint"]["source_index"],matching_patch_inverse=rows["CLIENT_PATCH_WHOLE_INVERSE.json"],matching_patch_manifest=rows["MATCHING_CLIENT_CANDIDATE.json"],matching_client_before=sc["complete_client_inverse"]["before"],matching_client_after=sc["complete_client_inverse"]["after"])
lineage=dict(schema="r54.unified-matching-copy-phase64.query-complete110-lineage.v1",current_endpoint=newendpoint,current_physical_runtime=fp["runtime"],previous_matching_endpoint=U["previous_matching_endpoint"],previous_matching_endpoint_all_original_predicates_reexecuted=True,numeric_parent_endpoint=sc["original_numeric_endpoint"],current_source_materialization=U["source110_actual_report"],current_source_handoff=U["source110_actual_handoff"],current_complete_derivation=rows["COMPLETE110_DERIVATION.json"],complete_client_inverse=rows["CLIENT_PATCH_WHOLE_INVERSE.json"],complete_client_manifest=rows["MATCHING_CLIENT_CANDIDATE.json"],all115_original_producer_inputs_rederived=True,all345_actual_materialization_reads_checked=True,all120_actual_payloads_reread=True,numeric_to_unified_changed_members=["client14/heptatorch/_tensor.py"],numeric_to_unified_unchanged_members=109,all28_clients_unchanged_scope="current_target_only_model_inverse",original395_whole_body_graph_unchanged=True,all_original_model_populations_retained=True,qualification_transferred=False)
def declaration(name,value):return name+"=json.loads("+repr(json.dumps(value,sort_keys=True,separators=(",",":")))+")"
I=oldI;ie=[]
I=step(I,assign(I,"K"),declaration("K",K),"complete current endpoint and source identity",ie)
I=step(I,assign(I,"MATCHING_SOURCE_LINEAGE"),declaration("MATCHING_SOURCE_LINEAGE",lineage),"explicit full-source lineage scope",ie)
I=step(I,fn(I,"endpoint"),(D/"UNIFIED_ENDPOINT.body.v2.py").read_text().rstrip(),"whole original endpoint plus exact new source derivation",ie)
old=fn(I,"full_inverse");new=old.replace('(b\'"blocks": 44361\',b\'"blocks": 44358\')','(b\'"blocks": 44359\',b\'"blocks": 44356\')');assert new!=old
I=step(I,old,new,"exact target-only complete current manifest counts",ie)
old=fn(I,"program_relation");new=old.replace("(4470,44361,211340)","(4470,44359,211317)").replace("(4470,44358,211340)","(4470,44356,211317)");assert new!=old
I=step(I,old,new,"exact current and complete target-before source counts",ie)
group=assign(I,"GROUPS");added=declaration("UNIFIED_BINDING",U)+"\nPRIOR_QUERY_SOURCE="+repr(oldI.decode())+"\nSOURCE110_SOURCE="+repr(source.decode())+"\n"+group
I=step(I,group,added,"entire immutable producer and prior predicate sources",ie)
T=oldT;te=[]
T=step(T,assign(T,"MATCHING_SOURCE_LINEAGE"),declaration("MATCHING_SOURCE_LINEAGE",lineage),"same complete source lineage",te)
T=step(T,oldc["unit"],UNIT,"fresh original-budget SOURCE service",te)
T=step(T,'dict(bytes=485072,sha256="c6b8792bc80a622aaa32d51e3d975aad43ddda295c3ab0f0bc7d5bbf32a63bdc")','dict(bytes=485072,sha256="19051075d85651d46be5a2fe717860f291edd6c4d309620f3398e6b4947dca15")',"exact freshly derived current complete controller proof",te)
newmap=json.loads((P/"source110-v1/expected/MEMBER_PATH_MAP.prepared.json").read_bytes())["schema"]
T=step(T,"r54.matching-inspection.complete110-path-and-byte-relation.v1",newmap,"explicit whole unified path map schema",te)
def definitions(b):
 s=b.decode();return {n.name:ast.get_source_segment(s,n)for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
before,after=definitions(oldI),definitions(I);assert set(before)==set(after)
changed=sorted(k for k in before if before[k]!=after[k]);assert changed==["endpoint","full_inverse","program_relation"]
for b in(I,T):compile(ast.parse(b),"/immutable/unified/query/prepared.py","exec")
values={}
for bundle in ["QUERY_ASSETS.json","QUERY_ANCILLARY.json"]:
 for r in json.loads((O/bundle).read_bytes())["files"]:values[r["name"]]=(O/r["name"]).read_bytes()
values[prefix+"PAGE_CURSOR_QUERY_INTEGRATION.py"]=I;values[prefix+"PAGE_CURSOR_QUERY_GROUP_TASK.py"]=T
for name in ["CURRENT_QUERY_SSA_FACTORY.py","PAGE_CURSOR_WHOLE_SSA_CONTROL.py"]:values[inputs+name]=(D/"factory"/name).read_bytes()
values["WHOLE_MODEL_INVERSE.json"]=(D/"factory/WHOLE_MODEL_INVERSE.json").read_bytes()
values["WHOLE_INTEGRATION_INVERSE.json"]=enc(cumulative("WHOLE_INTEGRATION_INVERSE.json",I,ie))
values["WHOLE_TASK_INVERSE.json"]=enc(cumulative("WHOLE_TASK_INVERSE.json",T,te))
oldroot=oldc["query_root"]
def move(v):
 if isinstance(v,dict):return {k:move(x)for k,x in v.items()}
 if isinstance(v,list):return [move(x)for x in v]
 if isinstance(v,str):return v.replace(oldroot,ROOT)
 return v
def repin(v):
 if isinstance(v,dict):
  if set(v)=={"path","bytes","sha256"}and v["path"].startswith(ROOT+"/"):
   n=v["path"][len(ROOT)+1:];return dict(path=v["path"],**pin(values[n]))
  return {k:repin(x)for k,x in v.items()}
 if isinstance(v,list):return [repin(x)for x in v]
 return v
packet=move(json.loads(values["PAGE_CURSOR_QUERY_INPUTS.json"]));packet["current_endpoint"]=newendpoint;packet["stage_name"]=NAME;packet["unit"]=UNIT
packet=repin(packet);values["PAGE_CURSOR_QUERY_INPUTS.json"]=enc(packet)
bundles={}
for name in ["QUERY_ASSETS.json","QUERY_ANCILLARY.json"]:
 bundle=move(json.loads((O/name).read_bytes()));bundle["output"]=ROOT
 for r in bundle["files"]:
  b=values[r["name"]];r.update(pin(b))
  if "utf8"in r:r["utf8"]=b.decode()
  else:r["data_base64"]=base64.b64encode(b).decode()
 if "complete_decoded_bytes"in bundle:bundle["complete_decoded_bytes"]=sum(r["bytes"]for r in bundle["files"])
 bundles[name]=bundle;(E/name).write_bytes(enc(bundle))
for n,b in values.items():
 p=E/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
outputs={"DIRECT_INTEGRATION_WHOLE_INVERSE.json":enc(inv(oldI,I,ie)),"DIRECT_TASK_WHOLE_INVERSE.json":enc(inv(oldT,T,te)),"UNIFIED_BINDING.json":enc(U),"MATCHING_SOURCE_LINEAGE.json":enc(lineage)}
for n,b in outputs.items():(D/n).write_bytes(b)
report=dict(schema="r54.unified-query.integration-preparation.v1",integration=pin(I),task=pin(T),factory=fp["factory"],model=fp["model"],factory_proof=fp["deterministic_proof"],direct_edits=dict(integration=len(ie),task=len(te)),cumulative_edits=dict(integration=len(json.loads(values["WHOLE_INTEGRATION_INVERSE.json"])["edits"]),task=len(json.loads(values["WHOLE_TASK_INVERSE.json"])["edits"]),model=3),integration_functions_changed=changed,all_other_complete_functions_unchanged=True,source_endpoint=newendpoint,unit=UNIT,stage_name=NAME,query_root=ROOT,asset_count=22,asset_total_bytes=sum(r["bytes"]for r in bundles["QUERY_ASSETS.json"]["files"]),payloads={n:dict(path=ROOT+"/"+n,**pin(b))for n,b in values.items()},H_executed=False,model_executed=False,endpoint_executed=False,full_SOURCE_admission=None)
(D/"INTEGRATION_PREPARATION.json").write_bytes(enc(report))
print(json.dumps({k:report[k]for k in("integration","task","direct_edits","cumulative_edits","asset_count","asset_total_bytes","integration_functions_changed")},sort_keys=True))
