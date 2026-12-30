import ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
PREPARED=HERE.parent/"type54-static"/"prepared-route"
TRANSPORT=HERE.parent/"type54-reference-transport"
H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def check_inverse(value):
 before=value["before"]["whole_utf8"].encode();after=value["after"]["whole_utf8"].encode()
 need(pin(before)=={k:value["before"][k]for k in("bytes","sha256")}and pin(after)=={k:value["after"][k]for k in("bytes","sha256")},"whole original inverse endpoint pins")
 if "edits"in value:
  current=before
  for e in value["edits"]:
   a=e["before"].encode();b=e["after"].encode();at=e["offset"];need(pin(current)==e["whole_before"]and current[at:at+len(a)]==a,"complete inverse forward preimage");current=current[:at]+b+current[at+len(a):];need(pin(current)==e["whole_after"],"complete inverse forward pin")
  need(current==after,"complete inverse forward endpoint")
  for e in value["edits"][::-1]:
   a=e["before"].encode();b=e["after"].encode();at=e["offset"];need(current[at:at+len(b)]==b,"complete inverse reverse preimage");current=current[:at]+a+current[at+len(b):];need(pin(current)==e["whole_before"],"complete inverse reverse pin")
  need(current==before,"complete inverse original restored");return dict(kind="whole_source_edits",steps=len(value["edits"]))
 a,b=json.loads(before),json.loads(after);restored=dict(b)
 for name in value["fields"]:
  if name in a:restored[name]=a[name]
  else:restored.pop(name,None)
 need(enc(restored)==before,"whole original metadata restored")
 return dict(kind="whole_metadata_fields",steps=len(value["fields"]))
def changed_source(before,changes):
 current=before;edits=[]
 for why,a,b in changes:
  a=a.encode();b=b.encode();need(current.count(a)==1,"unique source edit "+why);at=current.index(a);after=current[:at]+b+current[at+len(a):]
  edits.append(dict(reason=why,offset=at,before=a.decode(),after=b.decode(),whole_before=pin(current),whole_after=pin(after)));current=after
 value=dict(schema="r54.c8fd.puretype-reference-stage-whole-source-inverse.v1",before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(current),whole_utf8=current.decode()),edits=edits)
 check_inverse(value);value.update(whole_forward_equal=True,whole_reverse_equal=True);return current,value
def main():
 install_raw=(PREPARED/"INSTALL.py").read_bytes();install_request_raw=(PREPARED/"INSTALL_REQUEST.ready.json").read_bytes();install_request=json.loads(install_request_raw)
 need(pin(install_raw)==dict(bytes=52279,sha256="5657d523867ead3b1e7ff5471fb388dcea07a907d30b1523c107fc464291dfe9")and pin(install_request_raw)==dict(bytes=7437,sha256="6e6124012912364f702e27f3dfb81d4922e63d5c433bed9c32ad2763a12c1d9c"),"whole original installation controls")
 assignment=next(n for n in ast.parse(install_raw).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="FIXED"for t in n.targets));fixed=json.loads(ast.literal_eval(assignment.value.args[0]));root=fixed["root"]
 files={};syntax=[];inverse_results={};sources={};inputs={}
 for doc in install_request["documents"]:
  whole=b"".join(json.loads((PREPARED/(Path(row["path"]).name+".json")).read_bytes())["whole_utf8"].encode()for row in doc["parts"])
  need(pin(whole)==doc["whole"]==fixed["document_pins"][doc["name"]],"whole original aggregate")
  value=json.loads(whole);sources[doc["filename"]]=whole
  for row in doc["parts"]:inputs[row["path"]]=row
  for row in value["files"]:
   path=row["path"];raw=row["whole_utf8"].encode();need(pin(raw)=={k:fixed["files"][path][k]for k in("bytes","sha256")},"whole original installed source")
   files[path]=dict(path=path,**pin(raw))
   if path.endswith(".py"):ast.parse(raw);compile(raw,path,"exec");syntax.append(path)
   elif path.endswith(".json"):
    obj=json.loads(raw)
    if type(obj)is dict and all(type(obj.get(k))is dict and"whole_utf8"in obj[k]for k in("before","after"))and("edits"in obj or"fields"in obj):inverse_results[path]=check_inverse(obj)
 need(len(files)==128 and len(syntax)==63 and len(inverse_results)==11,"entire original installation population")
 for copy in install_request["copy_files"]:
  row=copy["source"];files[copy["destination"]]=dict(path=copy["destination"],**{k:row[k]for k in("bytes","sha256")});inputs[row["path"]]=row
 for name,raw in sources.items():files[root+"/"+name]=dict(path=root+"/"+name,**pin(raw))
 request_row=dict(path=root+"/INSTALL_REQUEST.ready.json",**pin(install_request_raw));files[request_row["path"]]=request_row
 inputs.update(files);need(len(files)==133 and len(inputs)==153,"entire installed and complete input populations")
 fields=["schema","status","root","files","request","python_AST_and_compile","whole_inverse_results","complete_inputs","materialization_resource","all_original75_sources_retained","installed_fixed_files","paired_copies","all_launches_unbound","every_input_reread","native_executed","full_contract_qualified","registry_changed"]
 expectations=dict(schema="r54.c8fd.puretype-reference-original-installation-expectations.v1",original_INSTALL=pin(install_raw),original_installation_request=pin(install_request_raw),root=root,report_fields=fields,files=files,request=request_row,python_AST_and_compile=syntax,whole_inverse_results=inverse_results,complete_input_rows=inputs,materialization_resource=fixed["resource"])
 expected_raw=enc(expectations);request_raw=(TRANSPORT/"REQUEST.unbound.json").read_bytes();launch_raw=(TRANSPORT/"LAUNCH.unbound.json").read_bytes();oldq=json.loads(request_raw)
 rf_fixed=dict(root=root,report_path=root+"/MATERIALIZATION_REPORT.json",receiver_path=oldq["controller"]["path"],expectations=pin(expected_raw),original_request=pin(request_raw),original_launch=pin(launch_raw))
 factory=b"import hashlib,json,stat\n"+("RF_FIXED=json.loads("+repr(json.dumps(rf_fixed,sort_keys=True,separators=(",",":")))+")\n").encode()+(HERE/"FACTORY_BODY.py").read_bytes()
 stage_fixed=dict(parent=H,root=H+"/r54-c8fd-puretype-reference-transport-controls-v1",output=H+"/r54-c8fd-puretype-reference-bind-actual-v1",contract_root=root,resource=dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_bytes=268435456,nice=19),files={})
 controls=[]
 for key,name in[("sender","SEND_ORIGINAL_REFERENCE.py"),("controller","TRANSFER_ORIGINAL_REFERENCE.py")]:
  raw=(TRANSPORT/name).read_bytes();need(pin(raw)=={k:oldq[key][k]for k in("bytes","sha256")},"whole unchanged transport script")
  stage_fixed["files"][name]=pin(raw);controls.append(dict(path=stage_fixed["root"]+"/"+name,**pin(raw),whole_utf8=raw.decode()))
 original=(HERE.parent/"type54-preloader"/"ORIGINAL_MATERIALIZER.py").read_bytes();raw=original.decode();tail=raw[raw.index("resource.setrlimit(resource.RLIMIT_CPU,"):]
 new_tail=factory.decode()+"\nSTAGE_FIXED=json.loads("+repr(json.dumps(stage_fixed,sort_keys=True,separators=(",",":")))+")\n\n"+(HERE/"STAGER_BODY.py").read_text()
 control,whole_inverse=changed_source(original,[("Declare actual INSTALL gated two-control staging",'"""Create only byte-exact frozen control inputs; AST/compile only, never exec their code."""','"""Bind actual installation and stage two exact transport controls; do not run SSH or create reference-input."""'),("Add syntax-only checks","from pathlib import Path\n","from pathlib import Path\nimport ast\n"),("Exact actual-report guarded staging and complete data inverses",tail,new_tail)])
 before_defs={n.name:ast.get_source_segment(original.decode(),n)for n in ast.parse(original).body if isinstance(n,ast.FunctionDef)};after_defs={n.name:ast.get_source_segment(control.decode(),n)for n in ast.parse(control).body if isinstance(n,ast.FunctionDef)}
 need(len(before_defs)==9 and all(after_defs.get(k)==v for k,v in before_defs.items()),"all nine original helpers unchanged")
 whole_inverse["original_helpers_whole_equal"]={k:pin(v.encode())for k,v in before_defs.items()}
 q=dict(schema="r54.c8fd.puretype-reference-binding-stage-request.v1",ready=False,controller=pin(control),root=stage_fixed["root"],output=stage_fixed["output"],installation_report=None,expectations_utf8=expected_raw.decode(),templates=dict(request=request_raw.decode(),launch=launch_raw.decode()),files=controls,resource=stage_fixed["resource"])
 qraw=enc(q);launch=dict(host="ai395",executable="/usr/bin/python3",args=["-I","-S","-B","-c",control.decode()],cwd=H,env={},idempotency_key="r54-c8fd-puretype-reference-control-bind-1",memory_max_bytes=268435456,nice=19,timeout_seconds=35,stdin=qraw.decode())
 outputs={"INSTALL_EXPECTATIONS.json":expected_raw,"BIND_REFERENCE_TRANSPORT.py":factory,"STAGE_REFERENCE_CONTROLS.py":control,"STAGER_WHOLE_INVERSE.json":enc(whole_inverse),"STAGE_REQUEST.unbound.json":qraw,"STAGE_LAUNCH.unbound.json":enc(launch),"ORIGINAL_REQUEST.unbound.json":request_raw,"ORIGINAL_LAUNCH.unbound.json":launch_raw,"ORIGINAL_MATERIALIZER.py":original}
 for name,data in outputs.items():(HERE/name).write_bytes(data)
 need(len(qraw)<=1048576,"complete bounded staging request")
 manifest=dict(schema="r54.c8fd.puretype-reference-installation-gated-binding-prepared.v1",files={k:pin(v)for k,v in outputs.items()},factory_API="derive(installation_raw, installation_row, expectations_raw, request_raw, launch_raw) -> five complete artifact byte strings",roots=stage_fixed,original_transport_control_pins=stage_fixed["files"],report_required=rf_fixed["report_path"],actual_installation_report=None,ready=False,request_binding_fields=["ready","installation_report"],launch_binding_fields=["stdin"],original_transport_data_inverse_fields=dict(request=["ready","installation_report"],launch=["stdin"]),original_helpers_retained=9,stage_source_inverse_steps=3,whole_original_inputs_verified=True,installed_rows=133,complete_input_rows=153,AST=63,inverse_results=11,H_process_executed=False,SSH_executed=False,main_changed=False)
 (HERE/"PREPARED_CONTRACT.json").write_bytes(enc(manifest));print(json.dumps({k:manifest[k]for k in("files","ready","installed_rows","complete_input_rows","AST","inverse_results")},sort_keys=True))
if __name__=="__main__":main()
