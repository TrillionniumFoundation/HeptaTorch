import ast,copy,hashlib,json,pathlib
P=pathlib.Path("/tmp/heptatorch-d5c0a953b5f8-unified-source-bridge");O=P/"query-parent-v5/prepared";D=P/"query-unified-v1";E=D/"prepared"
H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1";BOOT=H+"/r54-unified-matching-copy-phase64-query-source-v1"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def step(raw,a,b,label,edits):
 a,b=a.encode(),b.encode();assert a!=b and raw.count(a)==1,(label,raw.count(a))
 at=raw.index(a);out=raw[:at]+b+raw[at+len(a):];assert out.count(b)==1 and out.replace(b,a,1)==raw,label
 edits.append(dict(label=label,offset=at,before=a.decode(),after=b.decode(),whole_before=pin(raw),whole_after=pin(out)));return out
def inverse(a,b,edits):
 value=b
 for e in reversed(edits):
  assert pin(value)==e["whole_after"]and value.count(e["after"].encode())==1
  value=value.replace(e["after"].encode(),e["before"].encode(),1);assert pin(value)==e["whole_before"]
 assert value==a
 return dict(before=dict(pin(a),whole_utf8=a.decode()),after=dict(pin(b),whole_utf8=b.decode()),edits=edits)
prep=json.loads((D/"INTEGRATION_PREPARATION.json").read_bytes());ROOT=prep["query_root"];NAME=prep["stage_name"];UNIT=prep["unit"]
oldcontract=json.loads((O/"PRODUCER_CONTRACT.json").read_bytes());oldroot=oldcontract["query_root"]
asset=json.loads((E/"QUERY_ASSETS.json").read_bytes());extra=json.loads((E/"QUERY_ANCILLARY.json").read_bytes());packet=json.loads((E/"PAGE_CURSOR_QUERY_INPUTS.json").read_bytes())
rows={r["name"]:{k:r[k]for k in("path","bytes","sha256")}for r in asset["files"]+extra["files"]}
def move(v):
 if isinstance(v,dict):return {k:move(x)for k,x in v.items()}
 if isinstance(v,list):return [move(x)for x in v]
 if isinstance(v,str):return v.replace(oldroot,ROOT)
 return v
def repin(v):
 if isinstance(v,dict):
  if set(v)=={"path","bytes","sha256"}and v["path"].startswith(ROOT+"/"):return rows[v["path"][len(ROOT)+1:]]
  return {k:repin(x)for k,x in v.items()}
 if isinstance(v,list):return [repin(x)for x in v]
 return v
binding=repin(move(json.loads((O/"QUERY_ASSET_UNIT_BINDING.json").read_bytes())))
binding.update(complete_decoded_bytes=prep["asset_total_bytes"],page_inputs=packet["page_inputs"],current_endpoint=packet["current_endpoint"],stage_name=NAME,unit=UNIT)
binding_raw=enc(binding);(E/"QUERY_ASSET_UNIT_BINDING.json").write_bytes(binding_raw)
rows["QUERY_ASSET_UNIT_BINDING.json"]=dict(path=ROOT+"/QUERY_ASSET_UNIT_BINDING.json",**pin(binding_raw))
old=(O/"MATERIALIZE.py").read_bytes();current=old;edits=[]
current=step(current,'sum(f["bytes"]for f in asset["files"])==592130','sum(f["bytes"]for f in asset["files"])=='+str(prep["asset_total_bytes"]),"complete22 current payload bytes",edits)
current=step(current,'asset_count=22,complete_decoded_bytes=592130','asset_count=22,complete_decoded_bytes='+str(prep["asset_total_bytes"]),"exact whole binding byte count",edits)
current=step(current,'"PAGE_CURSOR_QUERY_INTEGRATION.py":("WHOLE_INTEGRATION_INVERSE.json",30)','"PAGE_CURSOR_QUERY_INTEGRATION.py":("WHOLE_INTEGRATION_INVERSE.json",36)',"all36 integration source edits",edits)
current=step(current,'"PAGE_CURSOR_QUERY_GROUP_TASK.py":("WHOLE_TASK_INVERSE.json",14)','"PAGE_CURSOR_QUERY_GROUP_TASK.py":("WHOLE_TASK_INVERSE.json",18)',"all18 task source edits",edits)
current=step(current,"packet[\"stage_name\"]=='r54-matching-inspection-source-v5'","packet[\"stage_name\"]=="+repr(NAME),"fresh SOURCE stage name",edits)
current=step(current,"I.K[\"unit\"]=='heptatorch-r47-c188-r54-matching-inspection-source-v5-followupv2.service'","I.K[\"unit\"]=="+repr(UNIT),"same original service-name convention",edits)
current=step(current,"r54.matching-inspection.complete110-path-and-byte-relation.v1","r54.unified-matching-copy-phase64.complete110-path-and-byte-relation.v1","exact unified collection map declaration",edits)
anchor=" old_count=0;same=0\n"
addition=' factory_inverse=parse(values["WHOLE_MODEL_INVERSE.json"])["factory_source_inverse"]\n need(len(factory_inverse["edits"])==7,"all seven exact current factory edits")\n factory_before,factory_after=full_inverse(factory_inverse)\n need(pin(factory_before)==dict(bytes=7914,sha256="2d49d8971eb5c7297a011786958b23b98d791944918c4c3c468c63008f8a5786")\n  and factory_after==values[inputs+"CURRENT_QUERY_SSA_FACTORY.py"],"whole original-to-current source factory inverse")\n'+anchor
current=step(current,anchor,addition,"complete nested factory source inverse before any output creation",edits)
before="need(pin(enc(manifest))=="+repr(dict(bytes=17765,sha256="c1ab27ca5c0371795815378d38ad2fbca090d3436e5555e6b17be844367ce7a9"))+',\"entire expected current Query binding\")'
after="need(pin(enc(manifest))=="+repr(pin(binding_raw))+',\"entire expected current Query binding\")'
current=step(current,before,after,"whole exact expected current binding",edits)
def functions(b):
 s=b.decode();return {n.name:ast.get_source_segment(s,n)for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
a,b=functions(old),functions(current);assert set(a)==set(b)and all(a[k]==b[k]for k in a if k!="main")
compile(ast.parse(current),BOOT+".MATERIALIZE.py","exec")
(E/"MATERIALIZE.py").write_bytes(current)
q=json.loads((O/"REQUEST.json").read_bytes());q["output"]=ROOT
for key,name,suffix in [("controller","MATERIALIZE.py",".MATERIALIZE.py"),("asset_bundle","QUERY_ASSETS.json",".ASSETS.json"),("ancillary_bundle","QUERY_ANCILLARY.json",".ANCILLARY.json")]:q[key]=dict(path=BOOT+suffix,**pin((E/name).read_bytes()))
qraw=enc(q);(E/"REQUEST.json").write_bytes(qraw)
delivery0=json.loads((O.parent/"EXACT_MATERIALIZATION_DELIVERY.json").read_bytes())
launch=copy.deepcopy(delivery0["launch"]);launch["args"]=["-I","-S","-B",q["controller"]["path"],"--request",BOOT+".REQUEST.json","--request-sha256",pin(qraw)["sha256"]];launch["idempotency_key"]="r54-unified-matching-copy-phase64-query-source-materialization-v1"
launch_raw=enc(launch);(E/"LAUNCH.json").write_bytes(launch_raw)
delivery=dict(schema="r54.unified-query.exact-four-control-delivery.v1",create_only=True,H_created=False,files=[dict(name=n,path=BOOT+suffix,**pin((E/n).read_bytes()),whole_utf8=(E/n).read_text())for n,suffix in[("MATERIALIZE.py",".MATERIALIZE.py"),("QUERY_ASSETS.json",".ASSETS.json"),("QUERY_ANCILLARY.json",".ANCILLARY.json"),("REQUEST.json",".REQUEST.json")]],launch=launch)
(E/"EXACT_MATERIALIZATION_DELIVERY.json").write_bytes(enc(delivery))
(D/"MATERIALIZER_WHOLE_INVERSE.json").write_bytes(enc(inverse(old,current,edits)))
for name,before_raw,after_raw in [("BINDING",(O/"QUERY_ASSET_UNIT_BINDING.json").read_bytes(),binding_raw),("REQUEST",(O/"REQUEST.json").read_bytes(),qraw),("LAUNCH",enc(delivery0["launch"]),launch_raw),("ASSETS",(O/"QUERY_ASSETS.json").read_bytes(),(E/"QUERY_ASSETS.json").read_bytes()),("ANCILLARY",(O/"QUERY_ANCILLARY.json").read_bytes(),(E/"QUERY_ANCILLARY.json").read_bytes()),("PACKET",(O/"PAGE_CURSOR_QUERY_INPUTS.json").read_bytes(),(E/"PAGE_CURSOR_QUERY_INPUTS.json").read_bytes())]:
 r=dict(schema="r54.unified-query.whole-metadata-before-after.v1",before=dict(pin(before_raw),whole_utf8=before_raw.decode()),after=dict(pin(after_raw),whole_utf8=after_raw.decode()),forward_json=json.loads(after_raw),inverse_json=json.loads(before_raw),full_whole_bytes_preserved=True)
 (D/(name+"_WHOLE_METADATA_RELATION.json")).write_bytes(enc(r))
contract=repin(move(oldcontract));endpoint=json.loads((D/"ENDPOINT_LOCAL_CHECK.json").read_bytes());readrows=endpoint["complete_read_set"]
contract.update(schema="r54.unified-query.complete-producer-contract.v1",query_root=ROOT,stage_name=NAME,unit=UNIT,current_endpoint=packet["current_endpoint"],asset_total_bytes=prep["asset_total_bytes"],modules=dict(query=rows["query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py"],query_task=rows["query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py"]),query_inputs=rows["PAGE_CURSOR_QUERY_INPUTS.json"],query_asset_manifest=dict(path=ROOT+"/QUERY_ASSET_UNIT_BINDING.json",**pin(binding_raw)),factory_proof=prep["factory_proof"],runtime_after=json.loads((D/"factory/PREPARATION.json").read_bytes())["runtime"],runtime_before=json.loads((D/"factory/PREPARATION.json").read_bytes())["baseline"],matching_source_lineage=json.loads((D/"MATCHING_SOURCE_LINEAGE.json").read_bytes()),endpoint_read_rows=readrows,endpoint_metadata_rows=[r for r in readrows if "/candidate/"not in r["path"]],endpoint_pure=True,endpoint_model_or_native_execution=False,changes_from_prior22=[n for n in rows if n in {r["name"]for r in asset["files"]}and (E/n).read_bytes()!=(O/n).read_bytes()],all26_control_rows=[rows[r["path"][len(ROOT)+1:]]for r in contract["all26_control_rows"]],actual_materialization=None,full_SOURCE_admission=None)
contract["all26_total_bytes"]=sum(r["bytes"]for r in contract["all26_control_rows"])
contract["endpoint_check"]=pin((D/"ENDPOINT_LOCAL_CHECK.json").read_bytes());contract["complete_source110_actual_report"]=json.loads((D/"UNIFIED_BINDING.json").read_bytes())["source110_actual_report"]
contract["original_materialization_resource"]=q["resource"];contract["original_outer_materialization_resource"]={k:launch[k]for k in("timeout_seconds","memory_max_bytes","nice")}
(E/"PRODUCER_CONTRACT.json").write_bytes(enc(contract))
report=dict(schema="r54.unified-query.materializer-preparation.v1",controller=pin(current),source_edits=len(edits),all_original_helper_names=[k for k in a if k!="main"],all_original_helper_bodies_unchanged=True,binding=pin(binding_raw),launch=pin(launch_raw),delivery=pin(enc(delivery)),payload_files=27,assets=22,asset_bytes=prep["asset_total_bytes"],complete_endpoint_inputs=len(readrows),complete_endpoint_reads=endpoint["complete_ordered_read_count"],AST=True,filesystem_main_executed=False,H_executed=False,full_SOURCE_admission=None)
(D/"MATERIALIZER_PREPARATION.json").write_bytes(enc(report))
print(json.dumps(report,sort_keys=True))
