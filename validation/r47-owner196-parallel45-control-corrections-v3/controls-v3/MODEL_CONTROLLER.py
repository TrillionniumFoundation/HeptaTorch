"""Execute one explicit high-complex source model under an external fixed budget.
This controller neither compiles HIA nor launches a native test.
"""
import argparse,ast,base64,copy,hashlib,json,os,stat,sys,time,traceback,types,zlib
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pairs(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON key "+k);d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def read(path,e=None):
 p=Path(path);need(p.is_absolute()and not any(q.is_symlink()for q in(p,*p.parents)),"absolute ordinary input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link regular input");raw=f.read();b=os.fstat(f.fileno())
 c=p.lstat();need(all(getattr(a,k)==getattr(b,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input")
 if e is not None:need(pin(raw)=={k:e[k]for k in("bytes","sha256")},"whole input identity "+str(p))
 return raw
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--request",required=True,type=Path);ap.add_argument("--request-sha256",required=True);ap.add_argument("--output",required=True,type=Path);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"python3 -I -S -B without optimization")
 qraw=read(a.request);need(pin(qraw)["sha256"]==a.request_sha256,"exact model request");q=parse(qraw)
 need(q["schema"]=="r47.highcomplex196.source-model-request.v1"and q["mode"]in("numerical","owner"),"explicit source model mode")
 need(q["timeout_seconds"]==180 and q["memory_max_bytes"]==2147483648 and q["compiler_executed"]is False and q["native_executed"]is False,"original model declaration")
 out=a.output.absolute();need(str(out)==q["output"]and not out.exists()and not any(p.is_symlink()for p in(out,*out.parents)),"fresh declared model output")
 need(all(out!=Path(e["path"])and out not in Path(e["path"]).parents for e in q["inputs"].values()),"separate model output")
 out.mkdir(parents=True)
 def write(name,data):
  b=data if isinstance(data,bytes)else enc(data);p=out/name;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
  need(read(p)==b,"complete written output");return dict(path=str(p),**pin(b))
 def compressed(name,value):
  raw=enc(value);packed=zlib.compress(raw,6);need(zlib.decompress(packed)==raw,"complete compressed proof round trip")
  return dict(file=write(name,packed),decoded=pin(raw),encoding="zlib-json-utf8")
 M=None;data={};result=None;start=time.time_ns()
 R=dict(schema="r47.highcomplex196.actual-source-model-report.v1",mode=q["mode"],status="STARTING",started_time_ns=start,request=dict(path=str(a.request),**pin(qraw)),inputs=q["inputs"],compiler_executed=False,native_executed=False,Torch_executed=False,original196_qualification=None,source_gate_qualification=None)
 try:
  data={k:read(e["path"],e)for k,e in q["inputs"].items()}
  complete_specification=parse(data["specification"]);S=parse(data["specification41"]);guards=parse(data["guard_spec"]);tail=parse(data["free_tail_spec"])
  need(pin(data["specification41"])==dict(bytes=1179391,sha256="e4bce413a3fc2994f04011851d45ee3c3ca3c896ae06525770138239da78639f"),"whole original41 specification")
  need(pin(data["guard_spec"])==dict(bytes=26570,sha256="07a18a2aacb91669e6521a522f3efca31c1a3d58002d33d6467ed7bd6c69ac6f")and pin(data["free_tail_spec"])==dict(bytes=42601,sha256="d7212df64430b1d94efa243b6208e10ea4600ce78c4964a16332255e82428898"),"two complete previously validated resource components")
  components={**guards["functions"],**tail["functions"]};need(set(components)=={"so_slot_lookup","so_storage_live","private_hold","so_audit_records"}and not set(components)&set(S["functions"]),"four disjoint explicit resource refinements")
  projected=copy.deepcopy(complete_specification)
  for name,e in components.items():
   changes=[dict(before=x.get("before",x.get("before_utf8")),after=x.get("after",x.get("after_utf8")))for x in e["exact_edits"]]
   expected=dict(before=dict(**{k:e["before"][k]for k in("bytes","sha256")},text=e["before"]["whole_utf8"]),after=dict(**{k:e["after"][k]for k in("bytes","sha256")},text=e["after"]["whole_utf8"]),exact_edits=changes,reason="Separately verified whole-HIA read/trap-preserving resource refinement; no original38 feature or three getter body is changed.")
   need(projected["functions"].pop(name)==expected,"whole fixed resource body "+name)
   text=e["before"]["whole_utf8"];locations=[]
   for change in changes:
    need(text.count(change["before"])==1,"unique resource forward");at=text.index(change["before"]);locations.append((at,change));text=text[:at]+change["after"]+text[at+len(change["before"]):]
   need(text==e["after"]["whole_utf8"],"whole resource forward "+name)
   for at,change in reversed(locations):
    need(0<=at<=len(text)and text[at:at+len(change["after"])]==change["after"],"exact resource inverse at verified forward offset");text=text[:at]+change["before"]+text[at+len(change["after"]):]
   need(text==e["before"]["whole_utf8"],"whole resource inverse "+name)
  declaration=projected.pop("equivalent_resource_refinements")
  need(declaration==q["resource_refinements"]and declaration["restores_to_original41"]==pin(data["specification41"])and declaration["three_guards"]==pin(data["guard_spec"])and declaration["free_tail"]==pin(data["free_tail_spec"])and declaration["original41_and_two_clients_unchanged"]is True,"explicit resource component declaration")
  need((json.dumps(projected,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()==data["specification41"],"complete45-to41 specification inverse")
  logical=data["runtime"]
  for name,e in complete_specification["functions"].items():
   before=e["before"]["text"].encode();after=e["after"]["text"].encode();need(logical.count(before)==1,"exact logical function before "+name);logical=logical.replace(before,after,1)
  need(pin(logical)==dict(bytes=15672525,sha256="0a443694174c789a575462f856725e81815b27f967b1038935282f273657b844")==declaration["logical45_runtime"],"same complete logical45 endpoint as frozen resource proof")
  for name,e in reversed(list(complete_specification["functions"].items())):
   before=e["before"]["text"].encode();after=e["after"]["text"].encode();need(logical.count(after)==1,"unique logical45 full inverse");logical=logical.replace(after,before,1)
  need(logical==data["runtime"],"whole45 inverse to original ef9b aggregate")
  FV=types.ModuleType("_owner_factory_metadata_verifier");exec(compile(data["factory_verify"],q["inputs"]["factory_verify"]["path"],"exec"),FV.__dict__)
  original_parallel_model,factory_relation=FV.restore(data["model"],data["factory_model_inverse"])
  P=types.ModuleType("_owner42_static_verifier");exec(compile(data["parallel_verify"],q["inputs"]["parallel_verify"]["path"],"exec"),P.__dict__)
  static=P.verify(data["parallel_model_original"],original_parallel_model,data["parallel_model_inverse"],data["phase_audit"],data["scheduler_helper"])
  static=dict(static,actual_model=pin(data["model"]),factory_metadata_projection=factory_relation)
  need(static["status"]=="PASS_WHOLE_CONTROL_INVERSE_AND_ORIGINAL42_BODY_AST"and len(static["jobs"])==42,"complete original42 fixture body and scheduling inverse")
  need(q["parallel"]["max_workers"]==4 and q["parallel"]["total_wall_seconds"]==180 and q["parallel"]["total_memory_bytes"]==2147483648 and q["parallel"]["model"]==pin(data["model"])and q["parallel"]["jobs"]==static["jobs"],"fixed full task/resource declaration")
  R["explicit_four_resource_refinements"]=dict(specification=pin(data["specification"]),restores_to_original41=pin(data["specification41"]),components={k:pin(data[k])for k in("guard_spec","free_tail_spec")},logical_runtime=declaration["logical45_runtime"],whole_inverse=True,original41_and_two_clients_unchanged=True,physical_source_qualification=None,native_qualification=None)
  R["parallel_control_relation"]=static
  F3=parse(data["forwarder_spec"])
  need(pin(data["feature_specification38"])==dict(bytes=1170396,sha256="71818e9d2fdb0ea6c07e2c12d02ceebc318de2256fe4183eb016fb8d81f1d06d"),"exact original38 feature specification")
  need(pin(data["forwarder_spec"])==dict(bytes=16473,sha256="a5789d73625d6c8b94951145ef0011a5d1dceb49a5cea045bc25f0682eb2c6f4")and pin(data["forwarder_verify"])==dict(bytes=4644,sha256="079bce483cea26f46dab17dc0ab5efb2ffc0fce37701f7798183e0a8687c9d7b"),"exact three-getter complete refinement controls")
  V=types.ModuleType("_fixed_three_getter_refinement");exec(compile(data["forwarder_verify"],q["inputs"]["forwarder_verify"]["path"],"exec"),V.__dict__);relation=V.verify(F3)
  restored=copy.deepcopy(S)
  for name,e in F3["functions"].items():
   expected=dict(before=dict(bytes=e["before"]["bytes"],sha256=e["before"]["sha256"],text=e["before"]["whole_utf8"]),after=dict(bytes=e["after"]["bytes"],sha256=e["after"]["sha256"],text=e["after"]["whole_utf8"]),exact_edits=[dict(before=e["before"]["whole_utf8"],after=e["after"]["whole_utf8"])],reason="Exact whole-body forwarding to the unchanged canonical getw; the original primitive whitelist is unchanged.")
   need(restored["functions"].pop(name)==expected,"exact added whole HIA forwarder "+name)
  declaration=restored.pop("equivalent_read_component")
  need(declaration==q["equivalent_read_component"]and declaration["component_specification"]==pin(data["forwarder_spec"])and declaration["original_feature38_specification"]==pin(data["feature_specification38"])and declaration["original38_functions_and_two_clients_unchanged"]is True and declaration["primitive_whitelist_unchanged"]is True and declaration["full196_owner_qualification"]is None and declaration["native_qualification"]is None,"explicit separate source refinement")
  need((json.dumps(restored,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()==data["feature_specification38"],"complete inverse to original38 specification and two clients")
  need(data["runtime"].count(F3["canonical"]["whole_utf8"].encode())==1,"unchanged complete canonical getw")
  R["explicit_HIA_refinement"]=dict(specification=pin(data["forwarder_spec"]),original_feature38_specification=pin(data["feature_specification38"]),complete_inverse=True,structural_relation=relation,original38_functions_and_two_clients_unchanged=True,primitive_whitelist_unchanged=True,native_qualification=None)
  need(q["mode"]=="owner"and S["schema"]=="r47.highrank-complex196.complete-source-proposal.v1"and set(S["functions"])==set(["backward_command","capacity_graph_classification_shared_r46_v1","complex_fill_v1","f32_grad_fill_previous_tensor_v1","leaf_requires_grad","native_f32_nograd_fill_admit_v1","native_f32_owned_graph_query_r46_v1","native_half_cast_fill_audit_r47_v1","native_half_owned_graph_type_admit_r47_v1","normalization_cast_backward_r46_v1","normalization_cast_selected_r46_v1","r41_rankn_strided_header","r43_view_edge_epoch_valid","rank_transition_scatter_body_cast_r46_v1","rank_transition_zero_fresh_cast_r46_v1","rankn_cast_ad_header_r46_v1","rankn_clone_ad_identity_fill","rankn_to_copy_tensor","rankn_views_tensor","ranknf64suffix_geometry","retainedlayout_gradient_valid","retainedlayout_leaf_valid","scanad3845_basic","strided60015_add_gradient","strided60015_allocate_gradient","strided60015_gradient_structure","strided60015_header","strided60015_scatter","strided60015_shape_equal","strided60015_span","stridedlayout60021_gather","stridedlayout60021_raw_scatter","stridedlayout60021_reduce","stridedretain60025_readonly_root_structure","stridedretain60025_root_structure","u1542_rankn_adview_geometry_valid","ua2019_tensor_row_release","unifiedhalf2876_previous_tensor_row_release","r45_leaf_view_getw","f64selection_state_word_v1","f64selection_low_state_word_r43_v1"])and len(S["clients"])==2 and not S["new_functions"],"exact original38 feature bodies plus three equivalent getter forwarders and two-client Owner proposal")
  need(S["release_lifecycle_correction"]["previous_specification"]==dict(bytes=1142688,sha256="3940a9c759de09fa499dde32655e1c0b44a056e5d8f990dd1bbf3ce105f3076c")and S["release_lifecycle_correction"]["modified_function"]=="ua2019_tensor_row_release"and S["release_lifecycle_correction"]["original36_and_clients_unchanged"]is True,"exact previous36 specification lineage")
  release=S["functions"]["ua2019_tensor_row_release"];need(pin(release["before"]["text"].encode())==dict(bytes=5096,sha256="b80a87fde77f60ebc0a2d4e5d7848124c0f740431ad994b99e59286aae702288")and pin(release["after"]["text"].encode())==dict(bytes=6286,sha256="8ba912b1aef5a214524a545bc85e56711dea60eda309dad604250d1b468be33f"),"exact complete release pre/postimage")
  need(S["private_graph_lifecycle_correction"]["previous_specification"]==dict(bytes=1158245,sha256="58c267c9f2a85e44f4cceb8157cc182a2196a29e23c878a8954c7fd0334f1553")and S["private_graph_lifecycle_correction"]["modified_function"]=="unifiedhalf2876_previous_tensor_row_release"and S["private_graph_lifecycle_correction"]["original37_and_clients_unchanged"]is True,"exact prior37 whole specification")
  private=S["functions"]["unifiedhalf2876_previous_tensor_row_release"];need(pin(private["before"]["text"].encode())==dict(bytes=2826,sha256="5cfa653a8de276d7c677e2e90faf778a938f8ef8ee47386ab428c2d582d795ad")and pin(private["after"]["text"].encode())==dict(bytes=5109,sha256="695b9da6dd1351818b33341990db59411b3e7f87911297383b54ee922404dc57"),"exact private-row lifetime complete pre/postimage")
  need(pin(data["runtime"])==S["parent_runtime"]and pin(data["original_records"])==S["original_records"],"exact frozen parent and original population")
  for group in("functions","clients"):
   for name,row in S[group].items():
    before=row["before"]["text"];after=row["after"]["text"];need(pin(before.encode())=={k:row["before"][k]for k in("bytes","sha256")}and pin(after.encode())=={k:row["after"][k]for k in("bytes","sha256")},"whole product body "+name)
    text=before
    for e in row["exact_edits"]:need(text.count(e["before"])==1,"unique forward "+name);text=text.replace(e["before"],e["after"],1)
    need(text==after,"complete forward "+name)
    for e in reversed(row["exact_edits"]):need(text.count(e["after"])==1,"unique inverse "+name);text=text.replace(e["after"],e["before"],1)
    need(text==before,"complete inverse "+name)
    if group=="clients":ast.parse(after,filename=name)
  model=data["model"];ast.parse(model,filename=q["inputs"]["model"]["path"])
  M=types.ModuleType("_new_highcomplex196_"+q["mode"]);M.__file__=q["inputs"]["model"]["path"];sys.modules[M.__name__]=M
  exec(compile(model,M.__file__,"exec"),M.__dict__)
  need(q["parallel"]["output"]==str(out/"parallel-workers")and q["parallel"]["unit"]=="heptatorch-r47-c188-highcomplex196-desktop-owner-parallel45-v3-followupv2.service","one new fixed original-resource model stage")
  M._OWNER_PARALLEL_CONFIG=copy.deepcopy(q["parallel"])
  if q["mode"]=="numerical":
   expected={"model","runtime","specification","original_records","inner_model","outer_model","read_vm"};need(set(data)==expected,"complete numerical model input membership")
   result=M.verify(data["runtime"],data["specification"],data["inner_model"],data["outer_model"],data["read_vm"],data["original_records"])
   need(result["status"]=="PASS_HIGHCOMPLEX196_FINITE_NUMERICAL_SOURCE_MODEL"and result["counts"]==dict(cases=196,backwards=588,success=496,expected_error=92),"all original196 numerical results")
   need(result["synthetic_resources"]is True and result["actual_owner_model"]is False,"explicit synthetic resource boundary")
  else:
   expected={"model","runtime","specification","original_records","owner_model","vm","snapshot","wire","release_contract","feature_specification38","forwarder_spec","forwarder_verify","specification41","guard_spec","free_tail_spec","parallel_verify","parallel_model_original","parallel_model_inverse","phase_audit","scheduler_helper","factory_model_inverse","factory_verify"};need(set(data)==expected,"complete Owner model input membership")
   result=M.verify(data["runtime"],data["specification"],data["owner_model"],data["vm"],data["snapshot"],data["wire"],data["original_records"],data["release_contract"])
   need(result["status"]=="PASS_COMPLETE_HIGHCOMPLEX_OWNER_GRAPH_ADDRESS_SCATTER_AND_FILL_MODEL"and result["all_original_tables_and_descriptors_exact"]is True,"complete actual Owner source-model results")
   need(result["actual_native_execution"]is False and result["modeled_new_requests"]is True,"explicit full Owner model boundary")
   fp=result["factory_projection"]["resource_component_metadata_projection"];need(fp["whole_inverse"]is True and fp["original41_rows_unchanged"]is True and fp["HIA_bodies_unchanged"]is True and fp["input_specification"]==pin(data["specification"])and set(fp["functions"])==set(components),"complete explicit factory metadata projection in actual proof")
   need(result["parallel_execution"]["completed"]==42 and result["parallel_execution"]["max_simultaneous_workers"]<=4 and not result["parallel_execution"]["errors"],"all42 original whole fixtures within one parent budget")
   for name,e in components.items():need(result["source_functions"][name]["whole_utf8"]==e["after"]["whole_utf8"],"actual complete fixed resource postimage "+name)
   for name,e in F3["functions"].items():need(result["source_functions"][name]["whole_utf8"]==e["after"]["whole_utf8"],"actual complete forwarded HIA body executed "+name)
  for key in("compiler_executed","native_executed","Torch_executed"):need(result[key]is False,"source-model scope "+key)
  need(result["original196_qualification"]is None,"no native population qualification transfer")
  proof=compressed("COMPLETE_MODEL_PROOF.json.zlib",result)
  R.update(status="PASS_HIGHCOMPLEX196_"+q["mode"].upper()+"_SOURCE_MODEL_ONLY",proof=proof,model_status=result["status"],model_schema=result["schema"],controls=result["controls"],counts=result.get("counts"),source_function_count=len(result["source_functions"]),scope=result["scope"])
 except BaseException as e:
  R.update(status="FAIL_HIGHCOMPLEX196_"+q["mode"].upper()+"_SOURCE_MODEL_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc(),hia_stack=getattr(e,"hia_stack",None)))
  if M is not None:
   partial=getattr(M,"PARTIAL_RESULTS",None)
   if partial is not None:R["partial_model_results"]=compressed("FAILED_PARTIAL_MODEL_RESULTS.json.zlib",partial)
   R["last_progress"]=getattr(M,"PROGRESS",None);v=getattr(M,"LAST_VM",None)
   if v is not None:
    snapshot=dict(class_name=type(v).__name__,fields={})
    for name in("steps","error","report","calls","executed","data_events","ordered_data_calls","writes"):
     value=getattr(v,name,None)
     if isinstance(value,set):value=sorted(value)
     if isinstance(value,(str,int,float,bool,list,tuple,dict))or value is None:
      try:enc(value);snapshot["fields"][name]=value
      except (TypeError,ValueError):snapshot["fields"][name]=dict(repr=repr(value),diagnostic_only=True)
    memory=getattr(v,"memory",None)
    if isinstance(memory,(bytes,bytearray)):
     raw=bytes(memory);packed=zlib.compress(raw,6);need(zlib.decompress(packed)==raw,"exact failed model memory")
     snapshot["memory"]=dict(file=write("FAILED_MODEL_MEMORY.bin.zlib",packed),decoded=pin(raw),encoding="zlib")
    R["failed_model_state"]=compressed("FAILED_MODEL_STATE.json.zlib",snapshot)
 finally:
  changed=[]
  for key,e in q["inputs"].items():
   try:read(e["path"],e)
   except BaseException as e2:changed.append(dict(input=key,type=type(e2).__name__,text=str(e2)))
  R["all_inputs_unchanged"]=not changed;R["changed_inputs"]=changed
  if M is not None:R["parallel_execution"]=getattr(M,"PARALLEL_EXECUTION",None)
  if changed:R["status"]="FAIL_HIGHCOMPLEX196_"+q["mode"].upper()+"_SOURCE_MODEL_ONLY"
  R["finished_time_ns"]=time.time_ns();R["elapsed_seconds"]=(R["finished_time_ns"]-start)/1e9
  rp=write("REPORT.json",R)
  entries={p.relative_to(out).as_posix():dict(path=str(p),**pin(read(p)))for p in sorted(out.rglob("*"))if p.is_file()}
  ip=write("ALL_ARTIFACTS.json",dict(files=entries,files_count=len(entries),bytes=sum(e["bytes"]for e in entries.values())))
  hp=write("HANDOFF.json",dict(schema="r47.highcomplex196.source-model-handoff.v1",status=R["status"],mode=q["mode"],report=rp,artifacts=ip,proof=R.get("proof"),compiler_executed=False,native_executed=False,Torch_executed=False,original196_qualification=None,source_gate_qualification=None))
  print(json.dumps(dict(status=R["status"],handoff=hp,controls=R.get("controls"),counts=R.get("counts")),sort_keys=True),flush=True)
 return 0 if R["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
