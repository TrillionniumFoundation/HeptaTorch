"""Prepare the complete unified Client input producer from exact prior and current whole bytes."""
import ast,base64,copy,hashlib,json,pathlib,types,zlib
P=pathlib.Path(__file__).resolve().parent;B=P/"client-inputs-parent";D=P/"client-inputs-v1";SROOT=P/"source110-v1"
H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(name,b):
 p=D/name;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b,str(p)
 else:p.write_bytes(b)
 assert p.read_bytes()==b;return p
def assigned(s,name):
 for n in ast.parse(s).body:
  if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets):return ast.get_source_segment(s,n)
 raise AssertionError(name)
def whole_inverse(before,after,edits):return dict(before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),edits=edits,whole_forward_equal=True,whole_reverse_equal=True)
def main():
 prior_raw=(B/"prepared/CLIENT_INPUT_FACTORY.pure.v1.py").read_bytes();assert pin(prior_raw)==dict(bytes=62580,sha256="cb29c094e2b7cd112156b2c60afe61f1da38cf747429da195557776543089b58")
 prior_q_raw=(B/"prepared/CLIENT_INPUT_REQUEST.v1.json").read_bytes();prior_q=json.loads(prior_q_raw)
 parent_actual_raw=(B/"actual-readback/REPORT.json").read_bytes();parent_actual=json.loads(parent_actual_raw)
 current_source_raw=(SROOT/"MATERIALIZE_UNIFIED_SOURCE110.v1.py").read_bytes();S=types.ModuleType("_frozen_unified110");exec(compile(current_source_raw,"unified110","exec"),S.__dict__)
 source_q=json.loads((SROOT/"REQUEST.json").read_bytes());source_proof=json.loads((SROOT/"DERIVATION_PROOF.local.json").read_bytes())
 registry=json.loads((B/"reconstructed/INPUT_REGISTRY.json").read_bytes());cache={};data={}
 def add(e,p):
  p=pathlib.Path(p)
  if str(p)not in cache:cache[str(p)]=p.read_bytes()
  b=cache[str(p)];assert pin(b)=={k:e[k]for k in("bytes","sha256")},e["path"]
  if e["path"]in registry:assert registry[e["path"]]["input"]==e
  else:registry[e["path"]]=dict(input=e,local_path=str(p))
  data[e["path"]]=b
 for entry in list(registry.values()):add(entry["input"],entry["local_path"])
 prior_client=dict(request=dict(path=prior_q["output"]+"/REQUEST.original.json",**pin(prior_q_raw)),
  report=dict(path=prior_q["output"]+"/REPORT.json",**pin(parent_actual_raw)),
  handoff=dict(path=prior_q["output"]+"/HANDOFF.json",**pin((B/"actual-readback/HANDOFF.json").read_bytes())))
 add(prior_client["request"],B/"prepared/CLIENT_INPUT_REQUEST.v1.json");add(prior_client["report"],B/"actual-readback/REPORT.json");add(prior_client["handoff"],B/"actual-readback/HANDOFF.json")
 for name,row in parent_actual["output_rows"].items():add(row,B/"reconstructed/client-derived"/name)
 newsource=json.loads((P/"inputs/NUMERIC_SOURCE_INDEX.actual.json").read_bytes())
 numeric_paths={source_q[key]["path"]:P/"inputs"/name for key,name in(("source_index","NUMERIC_SOURCE_INDEX.actual.json"),("origin_index","NUMERIC_ORIGIN_INDEX.actual.json"),("member_map","NUMERIC_MEMBER_MAP.actual.json"),("parent_materialization","NUMERIC_MATERIALIZATION_REPORT.actual.json"),("parent_source_relation","NUMERIC_SOURCE_RELATION.actual.json"))}
 for g,d,c in S.GROUPS:
  for name,row in newsource[g].items():numeric_paths[row["path"]]=pathlib.Path("/tmp/heptatorch-numeric-copy-phase64-v1/candidate")/d/name
 for e in source_proof["whole_input_rows"]:add(e,numeric_paths[e["path"]])
 current_report_raw=(P/"inputs/SOURCE110_REPORT.actual.json").read_bytes();current_report=json.loads(current_report_raw)
 current_handoff_raw=(P/"inputs/SOURCE110_HANDOFF.actual.json").read_bytes()
 for name,row in current_report["output_rows"].items():
  local=P/"client-bridge-v1"/name if name.startswith("candidate/")else SROOT/"expected"/name
  add(row,local)
 sqout=source_q["output"]
 src_rows=dict(source110_packet=dict(path=sqout+"/REQUEST.original.json",**pin((SROOT/"PACKET.json").read_bytes())),
  source110_report=dict(path=sqout+"/REPORT.json",**pin(current_report_raw)),
  source110_handoff=dict(path=sqout+"/HANDOFF.json",**pin(current_handoff_raw)))
 for key,name in(("source110_packet","PACKET.json"),):add(src_rows[key],SROOT/name)
 add(src_rows["source110_report"],P/"inputs/SOURCE110_REPORT.actual.json");add(src_rows["source110_handoff"],P/"inputs/SOURCE110_HANDOFF.actual.json")
 q=copy.deepcopy(prior_q);q.update(schema="r54.unified-matching-copy-phase64.complete-client-input-request.v1",output=H+"/r54-unified-matching-copy-phase64-client-inputs-v1",staging=H+"/r54-unified-matching-copy-phase64-client-inputs-v1.staging",prior_client=prior_client)
 q["inputs"].update(src_rows)
 prior_fact=json.loads((B/"reconstructed/client-derived/CLIENT_INPUT_DERIVATION.json").read_bytes())
 for key,fact in(("spec","current_client_spec"),("support","model_support_index"),("result_relation","current_result_relation")):q["inputs"][key]=prior_fact[fact]
 q["inputs"]["factory_report"]=parent_actual["output_rows"]["CLIENT_INPUT_DERIVATION.json"]
 for key,fact in(("source_relation","current_source_relation"),("two_client_inverse","complete_two_client_inverse"),("expected_model","expected_current")):
  q["inputs"][key]=prior_fact[fact]["compressed"];q["decoded"][key]=prior_fact[fact]["decoded"]
 q["input_plan"]=[registry[p]["input"]for p in sorted(registry)];qraw=enc(q);assert len(qraw)<1048576
 assert len(registry)==505 and q["resources"]==prior_q["resources"]
 source=prior_raw.decode();edits=[]
 def edit(label,a,b):
  nonlocal source
  assert a!=b and source.count(a)==1,label
  old=source.encode();at=len(source[:source.index(a)].encode());source=source.replace(a,b,1);edits.append(dict(label=label,before=a,after=b,offset=at,whole_before=pin(old),whole_after=pin(source.encode())))
 adapter={};exec(compile((P/"ADAPT_UNIFIED_CLIENT_DERIVE.py").read_bytes(),"explicit_adapter","exec"),adapter)
 derive=next(ast.get_source_segment(source,n)for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)and n.name=="derive")
 newderive,derive_edits=adapter["adapt"](derive);edit("explicit complete original/current Client bridge",derive,newderive)
 edit("complete frozen unified Client request",assigned(source,"FROZEN_REQUEST_PIN"),"FROZEN_REQUEST_PIN="+repr(pin(qraw)))
 edit("exact current source110 verifier identity",assigned(source,"SOURCE110_PIN"),"SOURCE110_PIN="+repr(pin(current_source_raw)))
 text_assignment="SOURCE110_TEXT="+repr(current_source_raw.decode())
 text_assignment+="\nPRIOR_CLIENT_FACTORY_PIN="+repr(pin(prior_raw))+"\nPRIOR_CLIENT_FACTORY_TEXT="+repr(prior_raw.decode())
 edit("complete current source verifier and immutable original client verifier",assigned(source,"SOURCE110_TEXT"),text_assignment)
 pure=source.encode();ast.parse(pure);m=types.ModuleType("_unified_client_factory");exec(compile(pure,"unified_client_factory","exec"),m.__dict__)
 guard={};exec(compile((B/"prepared/originals/NO_EFFECTS.py").read_bytes(),"original_no_effects","exec"),guard);effects=guard["NoEffects"]()
 with effects:files,verification=m.derive(lambda row:data[row["path"]],q)
 assert effects.events==[]and effects.stdout.getvalue()==effects.stderr.getvalue()==""
 assert len(files)==17 and len(verification["whole_input_rows"])==505
 expected={name:pin(body)for name,body in sorted(files.items())}
 inverse=whole_inverse(prior_raw,pure,edits);assert S.inverse(inverse,pure)==dict(before=pin(prior_raw),after=pin(pure),edits=len(edits))
 original=(B/"prepared/MATERIALIZE_CLIENT_INPUTS.v1.py").read_bytes();assert original.startswith(prior_raw)
 materializer=original.decode();install_edits=[]
 def iedit(label,a,b):
  nonlocal materializer
  assert a!=b and materializer.count(a)==1,label
  old=materializer.encode();at=len(materializer[:materializer.index(a)].encode());materializer=materializer.replace(a,b,1);install_edits.append(dict(label=label,before=a,after=b,offset=at,whole_before=pin(old),whole_after=pin(materializer.encode())))
 iedit("complete frozen pure producer prefix",prior_raw.decode(),pure.decode())
 iedit("entire expected17 Client payloads",assigned(materializer,"EXPECTED_OUTPUTS"),"EXPECTED_OUTPUTS="+json.dumps(expected,sort_keys=True,separators=(",",":")))
 a=' need([R.rows[p]for p in sorted(R.rows)]==q["input_plan"],"exact closed original and current input set")'
 b=''' prior_request=S.parse(R.read(q["prior_client"]["request"]))
 prior_report=S.parse(R.read(q["prior_client"]["report"]))
 Prior=module("_prior_client_definitions_for_inventory",PRIOR_CLIENT_FACTORY_TEXT.encode(),"<immutable-prior-client>")
 PriorSource=module("_prior_source_definitions_for_inventory",Prior.SOURCE110_TEXT.encode(),"<immutable-prior-source>")
 prior_original_index=S.parse(R.read(PriorSource.FROZEN["source_index"]))
 prior_original_root=Path(PriorSource.FROZEN["source_index"]["path"]).parent/"candidate"
 prior_original_names=[str(Path(entry["path"]).relative_to(prior_original_root))for g,d,c in GROUPS for entry in prior_original_index[g].values()]
 need(len(prior_original_names)==110,"all110 historical source members retained")
 prior_source_root=Path(prior_request["inputs"]["source110_report"]["path"]).parent
 prior_source_names=set(PriorSource.EXPECTED_OUTPUTS)|{"REPORT.json","HANDOFF.json","REQUEST.original.json"}
 prior_client_root=Path(q["prior_client"]["report"]["path"]).parent
 prior_client_names=set(prior_report["output_rows"])|{"REPORT.json","HANDOFF.json","REQUEST.original.json"}
 historical_closed=[(prior_original_root,prior_original_names),(prior_source_root,prior_source_names),(prior_client_root,prior_client_names)]
 historical_inventory=[S.closed_tree(root,names)for root,names in historical_closed]
 need([R.rows[p]for p in sorted(R.rows)]==q["input_plan"],"exact closed original and current input set")'''
 iedit("retain all three historical closed directories before creation",a,b)
 a='  need(S.closed_tree(source_input,source_names)==source_inventory and S.closed_tree(original_root,original_names)==original_inventory,"both whole source directories unchanged")'
 b=a+'\n  need([S.closed_tree(root,names)for root,names in historical_closed]==historical_inventory,"all three complete historical directories unchanged")'
 iedit("retain all three historical closed directories after final reread",a,b)
 for oldschema in("r54.matching-inspection.client-input-materialization-actual.v1","r54.matching-inspection.client-input-materialization-handoff.v1"):
  iedit("fresh unified actual schema "+oldschema,oldschema,oldschema.replace("r54.matching-inspection.","r54.unified-matching-copy-phase64."))
 after=materializer.encode();ast.parse(after);compile(after,"unified_materializer","exec")
 install_inverse=whole_inverse(original,after,install_edits);assert S.inverse(install_inverse,after)==dict(before=pin(original),after=pin(after),edits=len(install_edits))
 olddefs={n.name:ast.get_source_segment(prior_raw.decode(),n)for n in ast.parse(prior_raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 newdefs={n.name:ast.get_source_segment(pure.decode(),n)for n in ast.parse(pure).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 helpers=[name for name in olddefs if name!="derive"];assert len(helpers)==9 and all(olddefs[name]==newdefs[name]for name in helpers)
 # SOURCE110 contains all17 unmodified original filesystem/byte-level helpers.
 model_old=(B/"reconstructed/client-derived/CURRENT_CLIENT_RESULT_RELATION.py").read_text();model_new=files["CURRENT_CLIENT_RESULT_RELATION.py"].decode()
 fa={n.name:ast.get_source_segment(model_old,n)for n in ast.parse(model_old).body if isinstance(n,ast.FunctionDef)}
 fb={n.name:ast.get_source_segment(model_new,n)for n in ast.parse(model_new).body if isinstance(n,ast.FunctionDef)}
 assert len(fa)==7 and fa==fb
 for name,body in files.items():
  put("expected/"+name,body)
  if name.endswith(".zlib"):
   decoded=zlib.decompress(body);envelope=enc(dict(encoding="base64+zlib",compressed=pin(body),decoded=pin(decoded),data_base64=base64.b64encode(body).decode()))
   put("transport/"+name+"_base64.json",envelope)
 for name,body in(
  ("CLIENT_INPUT_REQUEST.json",qraw),("CLIENT_INPUT_FACTORY.pure.py",pure),("MATERIALIZE_CLIENT_INPUTS.py",after),
  ("EXPECTED_CLIENT_OUTPUTS.json",enc(expected)),("CLIENT_FACTORY_WHOLE_INVERSE.json",enc(inverse)),
  ("CLIENT_MATERIALIZER_WHOLE_INVERSE.json",enc(install_inverse)),("DERIVE_EXPLICIT_CHANGES.json",enc(derive_edits)),
  ("DERIVATION_VERIFICATION.local.json",enc(verification)),("INPUT_REGISTRY.local.json",enc(registry)),
  ("REQUEST_WHOLE_METADATA_INVERSE.json",enc(S.metadata_inverse(prior_q_raw,qraw)))):
  put(name,body)
 summary=dict(schema="r54.unified-client.local-preparation.v1",status="PASS_COMPLETE_LOCAL_PURE_DERIVATION_ONLY",whole_inputs=len(registry),whole_input_bytes=sum(x["input"]["bytes"]for x in registry.values()),pure_reads=verification["whole_reads"],expected_actual_runtime_reads=verification["whole_reads"]+5+len(registry),outputs=len(files),expected_atomic_outputs=len(files)+3,unchanged_pure_helpers=helpers,unchanged_result_comparison_functions=sorted(fa),pure_controller=pin(pure),materializer=pin(after),request=pin(qraw),pure_inverse_steps=len(edits),materializer_inverse_steps=len(install_edits),source_actual_report=q["inputs"]["source110_report"],original_resources=q["resources"],H_operations=0,model_executed=False,full_SOURCE_admission=None)
 put("LOCAL_PREPARATION_REPORT.json",enc(summary));print(json.dumps(summary,sort_keys=True))
if __name__=="__main__":main()

