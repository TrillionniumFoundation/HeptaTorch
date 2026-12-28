"""Bind fixed independently checked source/model evidence to one complete candidate."""
import hashlib,json,lzma,re,sys,types
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def select(v,path):
 for key in path:v=v[key]
 return v
def verify_specs(specs,q):
 for role,field in q["parent_fields"].items():
  need(ident(select(specs[role],field))==q["parent_index"],"every fixed proposal uses current0fd")
 for r in q["functions"]:
  spec=specs[r["origin"]];f=r["source_fields"]
  need(select(spec,f["name"])==r["name"] if "name"in f else r["name"]in spec["functions"],"same original function name")
  for which in("before","after"):
   text=select(spec,f[which+"_text"]);expected=ident(select(spec,f[which+"_pin"]))
   need(text==r[which]["whole_utf8"]and pin(text.encode())==expected==ident(r[which]),"whole original proposal endpoint")
  changes=sum((select(spec,p)for p in f["edit_fields"]),[])if"edit_fields"in f else select(spec,f["edits"])
  if f["edit_format"]=="pairs":changes=[dict(before=a,after=b)for a,b in changes]
  else:need(f["edit_format"]=="objects","explicit fixed edit syntax")
  need(changes==r["edits"],"all original exact edits preserved")
 for r in q["added_functions"]:
  spec=specs[r["origin"]];f=r["source_fields"]
  need(select(spec,f["name"])==r["name"]and select(spec,f["text"])==r["whole_utf8"],"exact original added helper")
  need(ident(select(spec,f["pin"]))==ident(r)==pin(r["whole_utf8"].encode()),"original helper identity")
 return True
def functions(raw):
 return {m[1].decode():m[0]for m in re.finditer(rb"^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n",raw,re.M|re.S)}
def verify_models(specs,q,runtime,final_runtime,here,bind,write,out):
 original=functions(runtime);final=functions(final_runtime);need(len(original)==4453,"full original model population")
 def get(row):return bind(here/row["file"],row)if"file"in row else bind(row["path"],row)
 def module(name,row):
  raw=get(row);m=types.ModuleType(name);m.__file__=str(here/row["file"]);sys.modules[name]=m
  exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
 settings=q["models"];result={}
 # Re-execute all exact actual-Owner routing controls for the renamed helper.
 c=settings["identity8"]
 prior_raw=get(c["original_spec"]);prior=json.loads(prior_raw);rename=json.loads(get(c["name_inverse"]))
 need(pin(prior_raw)==ident(rename["original_spec"])and ident(q["original_specs"]["identity8"])==ident(rename["new_spec"]),"fixed old/new selector specification")
 need({k:v for k,v in prior.items()if k!="new_function"}=={k:v for k,v in specs["identity8"].items()if k!="new_function"},"all three original body changes and scope unchanged")
 text=rename["before"]["whole_utf8"]
 need(pin(text.encode())==ident(rename["before"])and text==prior["new_function"]["whole_utf8"],"whole original selector")
 for e in rename["edits"]:
  need(text.count(e["before"])==1,"one helper token edit");text=text.replace(e["before"],e["after"],1)
 need(text==rename["after"]["whole_utf8"]==specs["identity8"]["new_function"]["whole_utf8"]and pin(text.encode())==ident(rename["after"]),"whole selector local-name projection")
 for e in reversed(rename["edits"]):
  need(text.count(e["after"])==1,"one helper token inverse");text=text.replace(e["after"],e["before"],1)
 need(text==rename["before"]["whole_utf8"],"selector exact reverse")
 vm_inverse=json.loads(get(c["vm_inverse"]));old_vm=get(c["original_vm"]);new_vm=get(c["vm"])
 need(old_vm==vm_inverse["before_utf8"].encode()and new_vm==vm_inverse["after_utf8"].encode(),"whole bounded VM before/after")
 text=old_vm.decode()
 for e in vm_inverse["edits"]:
  need(text.count(e["before"])==1,"one VM extension");text=text.replace(e["before"],e["after"],1)
 need(text.encode()==new_vm,"complete VM forward")
 for e in reversed(vm_inverse["edits"]):
  need(text.count(e["after"])==1,"one VM inverse");text=text.replace(e["after"],e["before"],1)
 need(text.encode()==old_vm,"complete VM reverse")
 M=module("_identity8_read_vm_fixed",c["vm"]);V=module("_identity8_model_fixed",c["entry"])
 records=json.loads(get(c["owners"]))["records"]
 proof=V.verify(M,runtime.decode(),specs["identity8"],records,lambda e:bind(e["path"],e))
 need(proof["status"]=="PASS_ORIGINAL_EIGHT_OWNER_ROUTING_SOURCE_MODEL"and proof["control_count"]==584 and len(proof["actual_rows"])==8,"all584 original raw routing controls")
 for n,row in proof["executed_original_helpers"].items():need(pin(final[n])==ident(row)and final[n]==row["whole_utf8"].encode(),"every executed original routing helper unchanged in final")
 for n,row in proof["numerical_continuations"].items():need(pin(final[n])==ident(row)and final[n]==row["whole_utf8"].encode(),"all unchanged numerical continuation bodies in final")
 need(final[specs["identity8"]["new_function"]["name"]]==specs["identity8"]["new_function"]["whole_utf8"].encode(),"renamed selector exactly final")
 result["identity8"]=dict(kind="actual_source_model_reexecuted",proof=write(out/"IDENTITY8_SOURCE_MODEL_PROOF.json",proof),control_count=584,native_executed=False,gradient_execution_qualification=None)
 # The root's complete write-capable model already ran. Bind its whole original
 # inputs, result and all 213 executed helper bodies, without replaying a native.
 c=settings["mutation"];raw=get(c["report"]);report=json.loads(raw);code=get(c["entry"])
 need(report["status"]=="PASS_COMPLETE_RAW_MODEL_CONTROLS_ONLY"and len(report["controls"])==48 and len(report["executed_helper_bodies"])==213,"actual fixed48 fill-model results")
 need(report["inputs"]["spec"]==specs["mutation"]and report["runtime_before"]==pin(runtime),"exact model source proposal")
 model_runtime=runtime
 for row in specs["mutation"]["functions"]:
  old=row["before"].encode();new=row["after"].encode();need(model_runtime.count(old)==1,"one root model preimage");model_runtime=model_runtime.replace(old,new,1)
 model_runtime+=specs["mutation"]["added_function"]["whole_utf8"].encode()
 need(pin(model_runtime)==report["runtime_candidate"],"whole model-only aggregate endpoint")
 for n,e in report["executed_helper_bodies"].items():need(pin(final[n])==ident(e),"every fixed fill-model helper exactly final")
 observed_inputs=[]
 for k in("runtime","builder","model"):
  row=report["inputs"][k];data=bind(row["path"],row);observed_inputs.append(dict(role=k,**row))
 for row in report["inputs"]["cases"]:
  packed=bind(row["raw_file"]["path"],row["raw_file"]);census=bind(row["census_file"]["path"],row["census_file"])
  decoded=lzma.decompress(packed);need(pin(decoded)==dict(bytes=row["record"]["length"],sha256=row["record"]["sha256"]),"whole fixed actual raw Owner")
  need(json.loads(census)["next_node"]>row["node"],"actual modeled descriptor within original census")
  observed_inputs.append(dict(case_id=row["id"],raw=row["raw_file"],census=row["census_file"],decoded=pin(decoded)))
 post=json.loads(get(c["post_fill_report"]))
 need(post["status"]=="PASS_PRIVATE_MODEL_POST_FILL_AUDIT_AND_GRAPH_ONLY"and post["compiler_executed"]is False and post["native_executed"]is False,"fixed post-fill model boundary")
 need(ident(post["inputs"]["report"])==ident(c["report"])and ident(post["inputs"]["runtime"])==pin(runtime),"same original fill model and aggregate")
 bind(post["inputs"]["model"]["path"],post["inputs"]["model"])
 need([row["id"]for row in post["cases"]]==[2827,2850],"both original post-fill cases")
 for row in post["cases"]:
  need(row["fill_return"]==1 and [(v["function"],v["result"],v["full_memory_unchanged"])for v in row["checks"]]==[("so_audit",0,True),("normalization_cast_graph_r46_v1",2,True)],"unchanged complete post-fill audit and graph state")
  for check_row in row["checks"]:
   for n in check_row["calls"]:
    need(n in final and (pin(final[n])==ident(report["executed_helper_bodies"][n])if n in report["executed_helper_bodies"]else final[n]==original[n]),"every post-fill helper exactly fixed candidate")
 result["mutation"]=dict(kind="fixed_actual_model_evidence_and_whole_body_binding",report=c["report"],controller=c["entry"],post_fill_report=c["post_fill_report"],whole_inputs=observed_inputs,controls=48,executed_helpers=213,all_helper_bodies_exact_final=True,native_executed=False)
 # The query projection has its own complete exact bodies and bounded model.
 result["owned_query"]=verify_query_models(specs,q,original,final,here,bind,write,out,module,get)
 result["warnings"]=verify_warning_models(specs,q,here,bind,write,out,get)
 return dict(schema="r47.composed-half-exact-model-bindings.v1",status="PASS_EXACT_FIXED_MODEL_AND_SOURCE_BINDINGS_ONLY",models=result,native_executed=False,Torch_executed=False,source_models_do_not_transfer_native_qualification=True)

def verify_warning_models(specs,q,here,bind,write,out,get):
 c=q["models"]["warnings"];report=json.loads(get(c["report"]));handoff=json.loads(get(c["handoff"]));actual=json.loads(get(c["actual"]))
 request=json.loads(bind(actual["request"]["path"],actual["request"]))
 need(report["status"]==handoff["status"]=="PASS_CLIENT_SOURCE_AND_FROZEN_WARNING_MODEL","fixed warning model terminal")
 need(report["native_executed"]is False and report["torch_executed"]is False and actual["native_executed"]is False and actual["Torch_executed"]is False,"original warning scope")
 need(actual["exit_code"]==0 and actual["output_complete"]is True and actual["timed_out"]is False and actual["pid"]>0,"actual complete warning model")
 need(request["limit_kind"]=="POSIX_RLIMIT_AS"and request["memory_limit_bytes"]==2147483648 and request["timeout_seconds"]==180,"original model POSIX resource declaration")
 get(c["entry"]);iq=json.loads(get(c["inputs"]))
 need(request["command"]==["/usr/bin/python3","-I","-S","-B",c["entry"]["path"],c["inputs"]["path"],c["original_output"]],"exact model command")
 need(iq["edits"]==specs["warnings"]["edits"]and ident(iq["parent_index"])==q["parent_index"],"whole original warning methods and parent")
 streams={k:bind(actual[k]["path"],actual[k])for k in("stdout","stderr")}
 need(streams["stderr"]==b"","complete original empty stderr")
 printed=json.loads(streams["stdout"]);need(ident(printed["report"])==ident(c["report"])and printed["roles"]==report["roles"],"actual stdout binds final report and complete roles")
 need(report["changed_client_files"]==2 and report["unchanged_client_files"]==26 and report["client28_complete_inverse"]is True and report["numerical_functions_and_comparer_unchanged"]is True,"exact original client model scope")
 for role,row in report["roles"].items():
  need(role in("matching","canonical")and row["literal_calls"]==1128 and row["logical_exports"]==10469 and row["full_warning_fields"]==122 and row["boundary_controls"]==36,"all fixed client model controls")
  fields=json.loads(bind(row["field_replay"]["path"],row["field_replay"]));boundaries=json.loads(bind(row["boundary_report"]["path"],row["boundary_report"]))
  need(fields["all_original_cases"]==318 and fields["actual_native_observation_unchanged"]is True and fields["native_execution"]is False,"unchanged observed population")
  need(len(fields["fields"])==122 and all(f["candidate_model"]==f["expected"]for f in fields["fields"]),"all122 exact original warning fields")
  need(sum("/seed/warnings"in f["path"]for f in fields["fields"])==74 and sum("/output/warnings"in f["path"]for f in fields["fields"])==48,"complete seed/output population")
  need(len(boundaries)==36 and row["native_request_serialization_equal"]is True and row["original_values_calls_equal"]is True,"all36 boundaries and unchanged native requests")
  directory="client14"if role=="matching"else"canonical-client14"
  need(pin(bind(out/"candidate"/directory/"heptatorch/_tensor.py"))==ident(specs["warnings"]["edits"][directory]["after"]),"whole modeled Tensor is actual final client")
 custody=json.loads(bind(iq["custody"]["path"],iq["custody"]))
 common=bind(c["common"]["path"],c["common"]);strict=bind(c["strict"]["path"],c["strict"])
 need(custody["whole_common"].encode()==common and strict.count(custody["whole_original_diff"].encode())==1,"unchanged entire observation/filter and strict comparison")
 need(custody["numeric_fallback"]is False and custody["numeric_or_diagnostic_normalization"]is False,"no normalization or numerical fallback")
 original_inputs={}
 for name in("cases","expected","differences","reference_controller","custody"):
  row=iq[name];bind(row["path"],row);original_inputs[name]=row
 for role,row in iq["observations"].items():bind(row["path"],row);original_inputs["observation_"+role]=row
 inverse=report["full_client_inverse"];packed=bind(inverse["file"]["path"],inverse["file"])
 import zlib
 need(pin(zlib.decompress(packed))==ident(inverse["decoded"]),"complete original client28 inverse archive")
 return dict(kind="fixed_actual_client_model_and_complete_method_binding",report=c["report"],handoff=c["handoff"],controller=c["entry"],actual=c["actual"],resources=request,roles=report["roles"],original_inputs=original_inputs,original_filter_and_comparer_unchanged=True,all_two_final_clients_equal_modeled_bytes=True,other26_clients_unchanged=True,new_native_execution=False,new_native_qualification=None)

def verify_query_models(specs,q,original,final,here,bind,write,out,module,get):
 c=q["models"]["owned_query"];S=specs["owned_query"];T=module("_fixed_query_transform",c["transform"]);V=module("_fixed_query_verifier",c["verifier"]);M=module("_fixed_query_model",c["model"])
 report=json.loads(get(c["report"]));request=json.loads(get(c["request"]));get(c["controller"])
 need(report["status"]=="PASS_READONLY_TWO_STAGE_DISPATCH_SOURCE_MODEL_ONLY"and report["source_gate"]is None and report["cold"]is None and report["native"]is None,"fixed source-model scope")
 need(T.forward(original[S["name"]],S)==final[S["name"]]and T.inverse(final[S["name"]],S)==original[S["name"]],"entire two-stage native body")
 need(T.forward(S["whole_before"],S,from_stage="mode7")==S["whole_after"]and T.inverse(S["whole_after"],S,to_stage="mode7")==S["whole_before"],"frozen mode7 lineage")
 parent_owner=bind(S["owner_before"]["path"],S["owner_before"]);final_owner=bind(out/"candidate"/"source82"/S["owner"])
 need(T.forward_owner(parent_owner,S)==final_owner and T.inverse_owner(final_owner,S)==parent_owner,"whole owner exact import substitution and inverse")
 need(pin(final_owner)==report["whole_owner_after"]and pin(parent_owner)==report["whole_owner_before"],"exact independently checked complete owner endpoint")
 for name,e in report["controls"].items():bind(e["path"],e)
 E=json.loads(get(c["evidence"]));need(ident(E["parent_index"])==q["parent_index"],"same model parent")
 for row in(E["runtime"],E["owner_call_census"],E["graph_effect_census"],E["failed_v1_model"]):bind(row["path"],row)
 for name,key in(("mode0_bridge","mode0_bridge"),("strict_graph","strict_graph")):
  row=S[key];need(final[row["name"]]==row["whole"].encode()and pin(final[row["name"]])==row["pin"],"whole original bridge and graph validator")
 need(pin(final[S["unchanged_query"]["name"]])==ident(S["unchanged_query"]),"whole owned graph query unchanged")
 proof=V.verify(S);saved=json.loads(bind(report["source_proof"]["path"],report["source_proof"]))
 need(proof==saved,"same complete independent source proof")
 bounded=M.verify(S,E,bind(request["original_model"]["path"],request["original_model"]),bind(request["wire"]["path"],request["wire"]))
 saved_bounded=json.loads(bind(report["bounded_dispatch_proof"]["path"],report["bounded_dispatch_proof"]))
 need(bounded==saved_bounded,"all exact bounded dispatch results reexecuted")
 op=json.loads(bind(report["unchanged_graph_owner_proof"]["path"],report["unchanged_graph_owner_proof"]))
 need(op["status"]=="PASS_RECORDED_OWNER_CUTPOINT_AND_ERROR_ROLLBACK_SOURCE_MODEL_ONLY"and op["control_count"]==len(op["controls"])==9 and op["full_owner_rollback_count"]==len(op["full_owner_rollback_controls"])==195,"complete original Owner controls")
 for n,row in op["helper_bodies"].items():need(final[n]==row["whole"].encode()and pin(final[n])==row["pin"],"every actual Owner helper exactly final")
 closure=M._write_cut_proof({n:b.decode()for n,b in final.items()},S)
 need(closure==op["transitive_write_cut"],"complete final transitive write cut equals actual model")
 bind(request["owner_vm"]["path"],request["owner_vm"]);owner_inputs=[]
 for row in request["owners"]:
  packed=bind(row["raw"]["path"],row["raw"]);raw=lzma.decompress(packed);census=bind(row["census"]["path"],row["census"])
  need(pin(raw)==ident(row["decoded"]),"whole original modeled Owner")
  owner_inputs.append(dict(case_id=row["case_id"],raw=row["raw"],decoded=row["decoded"],census=row["census"],targets=row["targets"]))
 return dict(kind="independent_source_and_bounded_model_reexecuted_and_fixed_actual_owner_bound",source_proof=write(out/"QUERY_SOURCE_PROOF.json",proof),bounded_proof=write(out/"QUERY_BOUNDED_DISPATCH_MODEL.json",bounded),recorded_owner_proof=report["unchanged_graph_owner_proof"],owner_inputs=owner_inputs,whole_final_helper_bodies_equal=True,whole_final_owner_equal=True,original_mode7_preserved=True,native_executed=False,native_qualification=None)
