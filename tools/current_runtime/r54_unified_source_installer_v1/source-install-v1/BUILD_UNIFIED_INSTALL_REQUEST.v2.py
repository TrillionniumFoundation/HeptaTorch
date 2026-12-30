from pathlib import Path
import ast,copy,hashlib,json,types,sys
P=Path(sys.argv[1])if len(sys.argv)>1 else Path("/tmp/heptatorch-d5c0a953b5f8-unified-source-bridge")
OUT=P/"source-install-v1";H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def full(path,b):return dict(path=path,**pin(b))
def save(path,b):
 b=b if type(b)is bytes else enc(b);path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():need(path.read_bytes()==b,"existing exact local output "+str(path))
 else:
  with path.open("xb")as f:f.write(b)
 need(path.read_bytes()==b,"entire local output");return b
bundle=json.loads((OUT/"BUNDLE.json").read_bytes());files={n:s.encode()for n,s in bundle["stage"].items()}
io=json.loads(files["IO_BINDINGS.json"]);ci=json.loads(files["CURRENT_INPUTS.json"]);run=json.loads(files["RUN_SOURCE_INPUTS.json"]);decl=json.loads(bundle["stage_declaration"])
contract=json.loads(bundle["query_contract"]);component=json.loads(bundle["component_contract"]);bundle_pin=json.loads((OUT/"BUNDLE_IDENTITIES.json").read_bytes())
resource=dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456)
cache={};local={};fixed={};keep=set()
def add(row,path=None,body=None,cached=False):
 need(set(row)=={"path","bytes","sha256"},"one exact input row")
 if row["path"]in fixed:need(fixed[row["path"]]==row,"stable input identity "+row["path"])
 fixed[row["path"]]=row
 if cached:keep.add(row["path"])
 if path is not None:body=Path(path).read_bytes();local[row["path"]]=str(path)
 if body is not None:
  need(pin(body)=={k:row[k]for k in("bytes","sha256")},"entire known input "+row["path"])
  if cached:cache[row["path"]]=body
 return row
aliases=json.loads((OUT/"original/READ_ALIASES.json").read_bytes());directories=json.loads((OUT/"original/DIRECTORY_ALIASES.json").read_bytes())
add(io["read_aliases"],OUT/"original/READ_ALIASES.json",cached=True);add(io["directory_aliases"],OUT/"original/DIRECTORY_ALIASES.json",cached=True)
map_alias={r["logical"]["path"]:r for r in aliases["aliases"]};current_actual=[]
for r in io["current_inputs"]:
 if r["path"]in map_alias:need(map_alias[r["path"]]["logical"]==r,"complete fixed logical input");r=map_alias[r["path"]]["actual"]
 current_actual.append(r);add(r)
original_actual=sorted((r["actual"]for r in aliases["aliases"]),key=lambda r:r["path"])
for r in original_actual:add(r)
definitions={
"source110_report":("source110-v1/SOURCE110_REPORT.actual.json","r54-unified-matching-copy-phase64-source110-v1/REPORT.json"),
"source110_handoff":("source110-v1/SOURCE110_HANDOFF.actual.json","r54-unified-matching-copy-phase64-source110-v1/HANDOFF.json"),
"client_report":("client/REPORT.actual.json","r54-unified-matching-copy-phase64-client-inputs-v1/REPORT.json"),
"client_handoff":("client/HANDOFF.actual.json","r54-unified-matching-copy-phase64-client-inputs-v1/HANDOFF.json"),
"query_report":("query-unified-v1/MATERIALIZATION_REPORT.actual.json","r54-unified-matching-copy-phase64-query-source-controls-v1/MATERIALIZATION_REPORT.json"),
"owner_adjoint_report":("owner-adjoint-materialization-v1/REPORT.actual.json","r54-unified-owner134-relation-controls-v1-materialization/REPORT.json"),
"previous_install_report":("source-parent-v5/REPORT.actual.json","r54-matching-inspection-source-materialization-v5/REPORT.json")}
actual={};docs={}
for name,(rel,target)in definitions.items():
 body=(P/rel).read_bytes();actual[name]=add(full(H+"/"+target,body),P/rel,cached=True);docs[name]=json.loads(body)
sr=docs["source110_report"];cr=docs["client_report"];qr=docs["query_report"];ow=docs["owner_adjoint_report"];previous=docs["previous_install_report"];original=previous["output_rows"]
for n,r in original.items():add(r,P/"source-parent-v5/stage"/n,cached=True)
for r in sr["output_rows"].values():add(r)
for r in cr["output_rows"].values():add(r)
for n,r in qr["written_files"].items():add(r,P/"query-unified-v1/prepared"/n,cached=True)
query_binding=add(qr["asset_binding"],P/"query-unified-v1/QUERY_ASSET_UNIT_BINDING.actual.json",cached=True)
for n,r in ow["written_files"].items():add(r,P/"precision/prepared"/("OWNER134_CHAIN_RELATION.py"if n.startswith("OWNER")else"ADJOINT_CURRENT_RELATION.py"))
add(ow["request"])
source_request=(P/"source110-v1/PACKET.json").read_bytes();add(full(H+"/r54-unified-matching-copy-phase64-source110-v1/REQUEST.original.json",source_request),P/"source110-v1/PACKET.json")
client_contract=json.loads((P/"client/PRODUCER_CONTRACT.json").read_bytes());add(dict(path=H+"/r54-unified-matching-copy-phase64-client-inputs-v1/REQUEST.original.json",**client_contract["request"]))
closed={s["actual"]:s["expected_relative_files"]for s in directories["closed_scopes"]};closed[str(Path(original["CONTROL_MANIFEST.json"]["path"]).parent)]=sorted(original)
source_root=H+"/r54-unified-matching-copy-phase64-source110-v1";client_root=H+"/r54-unified-matching-copy-phase64-client-inputs-v1";query_root=contract["query_root"]
closed[source_root]=sorted(set(sr["output_rows"])|{"REPORT.json","REQUEST.original.json","HANDOFF.json"})
closed[client_root]=sorted(set(cr["output_rows"])|{"REPORT.json","REQUEST.original.json","HANDOFF.json"})
closed[query_root]=sorted(set(qr["written_files"])|{"QUERY_ASSET_UNIT_BINDING.json","MATERIALIZATION_REPORT.json"})
closed[ow["directory"]]=ow["closed_names"];closed[str(Path(ow["request"]["path"]).parent)]=["REPORT.json","REQUEST.original.json"]
preloads=[]
for i,r in enumerate(bundle_pin["parts"]):
 name=Path(r["path"]).name;add(r,OUT/"preloads"/name,cached=True);directory=str(Path(r["path"]).parent);closed[directory]=[name]
 request=(OUT/"preloads"/("part%02d.REQUEST.json"%i)).read_bytes();request_row=full(directory+"-materialization/REQUEST.original.json",request);add(request_row,OUT/"preloads"/("part%02d.REQUEST.json"%i),cached=True)
 closed[directory+"-materialization"]=["REPORT.json","REQUEST.original.json"]
 report_path=OUT/"preload-actual"/("part%02d.REPORT.json"%i);report=report_path.read_bytes();report_row=full(directory+"-materialization/REPORT.json",report);add(report_row,report_path,cached=True);preloads.append(dict(request=request_row,report=report_row,part=r))
outer=(P/"source-unified-v1/SOURCE_EXECUTION_ARGS.json").read_bytes();stage=io["stage_root"]
q=dict(schema="r54.unified.complete-source27.install-request.v1",ready=True,parent=H,stage=stage,staging=stage+".staging",audit=H+"/r54-unified-matching-copy-phase64-source-materialization-v1",actual_output=run["actual_output"],proposal_output=run["proposal_output"],
 stage_name=run["stage"]["name"],unit=run["stage"]["unit"],resource=resource,SOURCE_resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),outer_resource=dict(timeout_seconds=420,memory_max_bytes=2147483648,nice=19),
 current_endpoint=ci["current_endpoint"],physical_counts=decl["physical_counts"],output_pins={n:pin(b)for n,b in sorted(files.items())},
 original_stage=original,actual_reports=actual,source110_outputs=sr["output_rows"],client_outputs=cr["output_rows"],query_written=qr["written_files"],owner_adjoint_outputs=ow["written_files"],query_binding=query_binding,query_root=query_root,
 client_extra_runtime_reads=[r["input"]for r in cr["runtime_input_readback"][1528:1533]],aliases=io["read_aliases"],directories=io["directory_aliases"],
 current_input_actual_identity=pin(enc(current_actual)),original_alias_actual_identity=pin(enc(original_actual)),complete_bundle=bundle_pin,bundle_parts=bundle_pin["parts"],
 proofs_pins={n:pin(s.encode())for n,s in bundle["proofs"].items()},producer_proofs_pins={n:pin(s.encode())for n,s in bundle["producer_proofs"].items()},
 query_contract=pin(bundle["query_contract"].encode()),component_contract=pin(bundle["component_contract"].encode()),stage_declaration=pin(bundle["stage_declaration"].encode()),
 actual_preloads=preloads,closed_directories=closed,fixed_inputs=[fixed[k]for k in sorted(fixed)],fixed_input_count=len(fixed),fixed_input_bytes=sum(r["bytes"]for r in fixed.values()),cache_paths=sorted(keep),
 outer_args=json.loads(outer),outer_launch=full(H+"/r54-unified-matching-copy-phase64-source-materialization-v1/SOURCE_EXECUTION_ARGS.json",outer),
 full_SOURCE_admission=None,cold_qualification=None,original32_qualification=None,full3043_qualification=None)
packet=enc(dict(request=q));save(OUT/"REQUEST.ready.json",packet);need(len(packet)<1048576,"complete real stdin bound")
save(OUT/"LOCAL_CACHE_BINDINGS.ready.json",{k:dict(row=fixed[k],local_path=local[k])for k in sorted(keep)if k in local})
save(OUT/"CURRENT_INPUT_ACTUAL_ROWS.json",current_actual);save(OUT/"ORIGINAL_ALIAS_ACTUAL_ROWS.json",original_actual)
module=types.ModuleType("_unified_complete_source_install_local");exec(compile((P/"source-parent-v5/MATERIALIZE_SOURCE27.v5.py").read_bytes(),"<whole_original_install>","exec"),module.__dict__)
addition=(P/"UNIFIED_INSTALLER_ADDITION.v3.py").read_bytes();exec(compile(addition,"<unified_install_addition>","exec"),module.__dict__)
stage_review=module.unified_validate_stage(q,files,bundle,cache);alias_review=module.unified_validate_aliases(q,files,cache);actual_review=module.unified_validate_actual(q,files,cache);preload_review=module.unified_validate_preloads(q,cache)
result=dict(schema="r54.unified.complete-source-install.actual-local-control-validation.v1",status="PASS_FULL18_DIRECT_AND8_PRODUCER_INVERSES_AND_ALL_BOUND_METADATA",complete_stage_controls=stage_review,complete_alias_relation=alias_review,complete_actual_predecessor_reports=actual_review,complete_actual_preloads=preload_review,
 local_source_payloads_and_metadata_genuine=True,fixed_physical_input_count=q["fixed_input_count"],fixed_physical_input_bytes=q["fixed_input_bytes"],full_physical_input_read_loop_locally_executed=False,H_executed=False,full_SOURCE_admission=None)
save(OUT/"LOCAL_COMPLETE_CONTROL_CHECK.ready.json",result)
print(json.dumps(dict(status=result["status"],request=pin(packet),fixed_inputs=len(fixed),fixed_bytes=q["fixed_input_bytes"],cached=len(keep),closed_directories=len(closed),direct=len(stage_review["direct"]),producer_checks=len(stage_review["producer"])),sort_keys=True))
