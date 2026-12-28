"""Replay the complete SOURCE chain with one exact address-reader layer above the combined endpoint."""
import argparse,ast,concurrent.futures,contextlib,copy,hashlib,io,json,pathlib,sys,time,traceback,types,zlib
P=pathlib.Path
PARENT={"bytes":37774,"sha256":"0ebe63569723e6590a866461b47af258ae98168d79350a1cdeade2e9ec287b09"}
COMMON={"bytes":24886,"sha256":"e1392c237a7cd42d98fa8ab545dc222e023a2008d8f268b36b5dedf38e1a8a98"}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
RP="tools/current_runtime/source/runtime.hepta";MP="tools/current_runtime/source/manifest.json";BP="tools/current_runtime/build.py";PREFIX="tools/current_runtime/source"
OWNER="tools/current_runtime/source/units/scan3920v1_28.hepta";TARGET="gradient_get_public"
STATUS="PASS_QUERY96_ADDRESS_COMBINED_COMPLETE_PHYSICAL_SOURCE_AND_EXPLICIT_SEMANTIC_REPLAY_ONLY"
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--base-assembly",required=True,type=P);ap.add_argument("--base-index",required=True,type=P);ap.add_argument("--output",required=True,type=P);a=ap.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize):raise ValueError("isolated interpreter")
 here=P(__file__).absolute().parent;base=a.base_assembly.absolute();ip=a.base_index.absolute();out=a.output.absolute()
 common=(here/"COMMON_SOURCE.original.py").read_bytes()
 if dict(bytes=len(common),sha256=hashlib.sha256(common).hexdigest())!=COMMON:raise ValueError("whole frozen common controller")
 U=types.ModuleType("_integral_source_common");U.__file__=str(here/"COMMON_SOURCE.original.py");sys.modules[U.__name__]=U;exec(compile(common,U.__file__,"exec"),U.__dict__)
 need,pin,ident,enc,parse,relative,read,write=U.need,U.pin,U.ident,U.enc,U.parse,U.relative,U.read,U.write
 need(base.is_dir()and not out.exists()and out!=base and base not in out.parents and out not in base.parents and here not in out.parents,"fresh separate output")
 out.mkdir(parents=True);inputs={}
 R=dict(schema="r47.query96.address-combined.complete-source.report.v1",status="STARTING",started_time_ns=time.time_ns(),compiler_executed=False,native_executed=False,Torch_executed=False,old_native_qualification_transferred=False,actual_cold=None,actual_native=None,full_SOURCE_admission=None)
 def bind(path,expected=None):
  path=P(path);b=read(path)
  if expected is not None:need(pin(b)==ident(expected),"whole fixed input "+str(path))
  need(str(path)not in inputs or inputs[str(path)]==b,"stable source input");inputs[str(path)]=b;return b
 def module(name,path,expected=None):
  raw=bind(path,expected);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
 def zwrite(name,value):
  raw=value if isinstance(value,bytes)else enc(value);packed=zlib.compress(raw,1)
  need(zlib.decompress(packed)==raw,"complete lossless proof")
  return dict(codec="zlib",file=write(out/name,packed),decoded=pin(raw))
 def audit(e,args):
  if e in("subprocess.Popen","os.system","os.fork","os.forkpty")or e.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("source-only process and network boundary")
 sys.addaudithook(audit)
 try:
  bind(P(__file__).absolute());bind(here/"COMMON_SOURCE.original.py",COMMON)
  config=parse(bind(here/"FIXED_INPUTS.json"));fixed={n:bind(here/relative(n),e)for n,e in config["files"].items()}
  I=parse(bind(ip,PARENT));need(I["schema"]=="r47.complex-leaf-unreachable-block-repair.static-source-index.v1"and I["status"]=="PASS_COMPLEX_LEAF_UNREACHABLE_BLOCK_REPAIR_SOURCE_ONLY","exact source parent")
  need(I["unit_count"]==64 and len(I["limits"])==14 and I["actual_source"]is True and I["actual_cold"]is None and I["actual_native"]is None,"source-only parent identity")
  before={}
  for group,directory,count in U.GROUPS:
   root=base/directory;need(root.is_dir()and len(I[group])==count,"complete parent group")
   actual={p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()};need(actual==set(I[group]),"exact parent file membership")
   before[group]={n:bind(root/relative(n),e)for n,e in I[group].items()}
  M=module("_integral_original_builder",base/"source82"/BP,BUILDER);need(M.LIMITS==I["limits"],"all original14 limits")
  manifest=parse(before["source82"][MP]);need(enc(manifest)==before["source82"][MP],"canonical complete parent manifest")
  def original_read(path,digest=None):
   b=bind(path)
   if digest is not None:need(pin(b)["sha256"]==digest,"original source digest")
   return b
  runtime,units,parent_summary=M.check_sources(manifest,base/"source82"/PREFIX,original_read)
  need(runtime==before["source82"][RP]and len(units)==64,"all original parent units")
  oldp=M.parse_source(runtime)
  need({k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")}==dict(functions=4459,blocks=44324,instructions=211195,external_calls=25193,unit_count=64),"fixed parent counts")
  need(parse(fixed["PARENT_SOURCE_INDEX.json"])==I,"complete frozen parent index")
  HIA=module("HIA_APPLY",here/"component/HIA_APPLY.py",config["files"]["component/HIA_APPLY.py"])
  HS=parse(fixed["component/HIA_PATCH_SPEC.json"]);old,new=HIA.function_pair(HS)
  need(oldp["definitions"][TARGET]==old and pin(before["source82"][OWNER])==ident(HS["owner"]),"complete getter and owner preimages")
  after={g:dict(files)for g,files in before.items()}
  after["source82"][RP]=HIA.apply(runtime,"repaired0ebe",HS)
  after["source82"][OWNER]=HIA.apply(before["source82"][OWNER],"owner",HS)
  np=M.parse_source(after["source82"][RP])
  need(np["signatures"]==oldp["signatures"]and np["calls"]==oldp["calls"]and set(np["definitions"])==set(oldp["definitions"]),"all aggregate ABI and ordered calls")
  for name,body in oldp["definitions"].items():need(np["definitions"][name]==(new if name==TARGET else body),"one changed complete HIA definition")
  need({k:np[k]-oldp[k]for k in("functions","blocks","instructions")}==dict(functions=0,blocks=0,instructions=6),"exact six-instruction HIA delta")
  m=copy.deepcopy(manifest);need("expected_native_sha256"not in m,"no old native image transferred")
  m["name"]="current96_integral_leaf_diagnostics_graph_r47_v1"
  m["runtime"].update(sha256=pin(after["source82"][RP])["sha256"],**{k:np[k]for k in("functions","blocks","instructions")})
  changed_entries=[]
  for entry in m["units"]:
   if PREFIX+"/"+entry["path"]==OWNER:
    need("expected_object_sha256"not in entry,"no original owner object identity transferred")
    entry["sha256"]=pin(after["source82"][OWNER])["sha256"];changed_entries.append(entry["name"])
  need(changed_entries==["scan3920v1_28"],"one original native owner")
  after["source82"][MP]=enc(m)
  back_m=copy.deepcopy(m);back_m["name"]=manifest["name"];back_m["runtime"]=copy.deepcopy(manifest["runtime"])
  for current,original in zip(back_m["units"],manifest["units"]):
   if PREFIX+"/"+current["path"]==OWNER:current["sha256"]=original["sha256"]
  need(enc(back_m)==before["source82"][MP],"complete manifest inverse")
  Post=module("_post28_exact_apply",here/"POST28_APPLY.py",config["files"]["POST28_APPLY.py"]);PS=parse(fixed["POST28_SPEC.json"])
  Diag=module("APPLY",here/"component/APPLY.py",config["files"]["component/APPLY.py"]);DS=parse(fixed["component/PATCH_SPEC.json"])
  GS=parse(fixed["GRAPH_SPEC.json"]);gb=GS["whole_before_utf8"].encode();ga=GS["whole_after_utf8"].encode()
  need(pin(gb)==GS["before"]and pin(ga)==GS["after"],"whole original graph request pair")
  def replace_once(body,old,new):
   need(body.count(old)==1,"one exact complete edit");result=body.replace(old,new,1)
   need(result.count(new)==1 and result.replace(new,old,1)==body,"whole unique edit inverse");return result
  def client_parts(body,spec,role,reverse=False):
   names=["backward","physical_backward_metadata"]
   if reverse:names.reverse()
   for name in names:
    pair=spec["clients"][role][name];a=pair["after"if reverse else"before"];b=pair["before"if reverse else"after"]
    need(pin(a["whole_utf8"].encode())==ident(a)and pin(b["whole_utf8"].encode())==ident(b),"complete client function identities")
    body=replace_once(body,a["whole_utf8"].encode(),b["whole_utf8"].encode())
   return body
  middle={};client_order_proof={}
  for group,directory,count in U.GROUPS:
   if group=="source82":continue
   name="heptatorch/_tensor.py";b=before[group][name]
   first=Post.apply(b,group,PS)
   need(first==fixed["component/original/"+group+"/_tensor.py"],"exact b85 client intermediate")
   diagnostic=Diag.apply(first,group,DS)
   need(diagnostic==fixed["component/candidate/"+group+"/_tensor.py"],"exact actual160 modeled client intermediate")
   result=replace_once(diagnostic,gb,ga)
   alternate=client_parts(client_parts(replace_once(b,gb,ga),PS,group),DS,group)
   need(result==alternate,"both complete graph/diagnostic composition orders equal")
   restored=client_parts(client_parts(replace_once(result,ga,gb),DS,group,True),PS,group,True)
   need(restored==b,"entire client three-stage inverse")
   for pair in DS["clients"][group].values():
    if isinstance(pair,dict)and "after"in pair and "whole_utf8"in pair["after"]:need(result.count(pair["after"]["whole_utf8"].encode())==1,"all final diagnostic methods bound")
   classes=[n for n in ast.parse(result).body if isinstance(n,ast.ClassDef)and n.name=="_OwnedGraphNativeSession"];need(len(classes)==1,"one graph session")
   methods=[n for n in classes[0].body if isinstance(n,ast.FunctionDef)and n.name=="request"];need(len(methods)==1,"one request method")
   method=methods[0];need(b"".join(result.splitlines(keepends=True)[method.lineno-1:method.end_lineno])==ga,"complete final graph request body")
   after[group][name]=result;middle[group]=first
   client_order_proof[group]=dict(before=pin(b),post28=pin(first),diagnostics160=pin(diagnostic),after=pin(result),graph_first_final=pin(alternate),whole_forward_inverse=True,both_orders_equal=True)
  def phase(name,**facts):
   print(json.dumps(dict(source_stage=name,monotonic_seconds=time.monotonic(),**facts),sort_keys=True),flush=True)
  phase("complete_ef9b_donor_reconstructed")
  G=module("_getw32_exact_integration",here/"GETW32_INTEGRATION.py",config["files"]["GETW32_INTEGRATION.py"])
  T25=module("_getw32_original_fast25",here/"GETW25_TRANSFORM.py",config["files"]["GETW25_TRANSFORM.py"])
  T7=module("_getw32_original_exact7",here/"GETW7_TRANSFORM.py",config["files"]["GETW7_TRANSFORM.py"])
  revision=parse(fixed["GETW32_SOURCE_CONTROL_INVERSE.json"])
  need(pin(fixed["SOURCE.original.py"])==revision["before"]and pin(fixed["SOURCE.getw32.original.py"])==revision["after"],"whole SOURCE control endpoints")
  replay=fixed["SOURCE.original.py"]
  for e in revision["edits"]:
   a0=e["before_utf8"].encode();b0=e["after_utf8"].encode();need(replay.count(a0)==1,"unique original SOURCE control edit");replay=replay.replace(a0,b0,1)
  need(replay==fixed["SOURCE.getw32.original.py"],"whole SOURCE forward")
  for e in reversed(revision["edits"]):
   a0=e["before_utf8"].encode();b0=e["after_utf8"].encode();need(replay.count(b0)==1,"unique reverse SOURCE control edit");replay=replay.replace(b0,a0,1)
  need(replay==fixed["SOURCE.original.py"],"whole original SOURCE restored")
  core=revision["whole_original_semantic_core"].encode()
  need(pin(core)==revision["semantic_core"]and fixed["SOURCE.original.py"].count(core)==fixed["SOURCE.getw32.original.py"].count(core)==1,"whole original Owner-adjoint-getter4640-client160-graph40 core unchanged")
  C32=G.prepare(U,M,base,after,fixed,T25,T7)
  OriginalQuery=module("_query96_exact_unroll_integration",here/"QUERY96_INTEGRATION.py",config["files"]["QUERY96_INTEGRATION.py"])
  Loop=module("_query96_exact_loop_integration",here/"QUERY96_LOOP_INTEGRATION.py",config["files"]["QUERY96_LOOP_INTEGRATION.py"])
  ParentQuery=module("_query96_original_combined_integration",here/"QUERY96_COMBINED_INTEGRATION.py",config["files"]["QUERY96_COMBINED_INTEGRATION.py"])
  Query=module("_query96_address_combined_integration",here/"QUERY96_ADDRESS_INTEGRATION.py",config["files"]["QUERY96_ADDRESS_INTEGRATION.py"])
  Rebase=module("_query96_original_address_rebase",here/"address/REBASE.py",config["files"]["address/REBASE.py"])
  Inline=module("_query96_original_address_transform",here/"address/ADDRESS_TRANSFORM.original.py",config["files"]["address/ADDRESS_TRANSFORM.original.py"])
  AddressPhysical=module("_query96_address_physical_gate",here/"GETW32_ADDRESS_PHYSICAL_GATE.py",config["files"]["GETW32_ADDRESS_PHYSICAL_GATE.py"])
  Physical=module("_query96_directory_physical_gate",here/"GETW32_DPTR_PHYSICAL_GATE.py",config["files"]["GETW32_DPTR_PHYSICAL_GATE.py"])
  QT=module("_query96_original_transform",here/"unroll/TRANSFORM.py",config["files"]["unroll/TRANSFORM.py"])
  LT=module("_query96_original_loop_transform",here/"loop/TRANSFORM.py",config["files"]["loop/TRANSFORM.py"])
  DT=module("_query96_original_directory_transform",here/"directory/TRANSFORM.py",config["files"]["directory/TRANSFORM.py"])
  CQ=Query.prepare(U,M,G,C32,fixed,QT,OriginalQuery,Loop,LT,DT,Physical,ParentQuery,Rebase,Inline,AddressPhysical)
  after=CQ["after"];m=CQ["manifest"];np=CQ["parsed"]
  composition=write(out/"COMPLETE_GETW32_COMPOSITION.json",C32["composition"])
  direct_refinement=write(out/"COMPLETE25_TYPED_CALL_REFINEMENT.json",T25.structural_proof(C32["S25"],C32["middle"]["source82"][RP],C32["donor"]["source82"][RP]))
  unroll_relation=write(out/"COMPLETE_UNROLL_RELATION.json",dict(source_relation=CQ["unroll"]["relation"],manifest_relation=CQ["unroll"]["manifest_relation"],whole_SOURCE_control_inverse=CQ["unroll"]["control_inverse"],parent_index=OriginalQuery.PARENT,all110_original32_bytes_reconstructed=True,other107_files_and28_clients_unchanged=True))
  loop_relation=write(out/"COMPLETE_QUERY_COMPONENT_RELATIONS.json",dict(source_relation=CQ["relation"],manifest_relation=CQ["manifest_relation"],whole_SOURCE_control_inverse=CQ["control_inverse"],parent_controls=CQ["original_controls"],parent_index=Query.PARENT,all110_original_unroll_bytes_reconstructed=True,other107_files_and28_clients_unchanged=True))
  phase("physical8182_reader_address_and_combined_query_composed",original32_runtime=pin(C32["after"]["source82"][RP]),parent_combined_runtime=pin(CQ["before"]["source82"][RP]),runtime=pin(after["source82"][RP]))
  candidate=out/"candidate";endpoints={g:{}for g,_,_ in U.GROUPS}
  tasks=[]
  for group,directory,count in U.GROUPS:
   for name,b in after[group].items():
    if group!="source82":
     ast.parse(b,name);compile(b,name,"exec")
     if name!="heptatorch/_tensor.py":need(b==before[group][name],"other26 client files unchanged")
    tasks.append((group,name,candidate/directory/relative(name),b))
  need(len(tasks)==110 and len({str(p)for g,n,p,b in tasks})==110,"exact110 unique independent targets")
  phase("physical110_materialization_start",workers=4)
  def materialize(task):
   group,name,path,raw=task;entry=write(path,raw);return entry
  with concurrent.futures.ThreadPoolExecutor(max_workers=4,thread_name_prefix="getw32-output")as executor:
   futures=[executor.submit(materialize,task)for task in tasks]
   for (group,name,path,raw),future in zip(tasks,futures):
    entry=future.result();need(entry["path"]==str(path)and ident(entry)==pin(raw),"ordered whole output identity");endpoints[group][name]=entry
  phase("physical110_materialization_complete")
  def current_read(path,digest=None):
   b=read(path)
   if digest is not None:need(pin(b)["sha256"]==digest,"candidate whole source identity")
   return b
  final_runtime,final_units,summary=M.check_sources(m,candidate/"source82"/PREFIX,current_read)
  need(final_runtime==after["source82"][RP]and len(final_units)==64,"physical all64 original builder result")
  unit_rows,external,physical_abi=Query.physical_gate(CQ,G,C32,M,final_runtime,final_units,summary)
  phase("physical64_original_ABI_DAG_and14_limits_passed")
  SG=module("_integral_original_ssa",here/"NATIVE_SSA_CAPACITY_GUARD.py",config["files"]["NATIVE_SSA_CAPACITY_GUARD.py"])
  DU=module("_integral_declarations",here/"SSA_DECLARATION_UNIQUENESS.py",config["files"]["SSA_DECLARATION_UNIQUENESS.py"])
  CFG=module("_integral_cfg",here/"CFG_EQUIVALENCE.py",config["files"]["CFG_EQUIVALENCE.py"])
  ssa=SG.verify(M,final_runtime,final_units,fixed["SSA_CHECK.original.py"],fixed["SSA_PROFILE.json"])
  need(ssa["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and ssa["maximum_highest_slot"]<=2047 and ssa["aggregate_functions"]==4459 and ssa["unit_function_instances"]==4487,"all original SSA2047 instances")
  declarations=DU.scan(M,final_runtime,final_units);need(declarations["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS","all declarations unique")
  cfg=CFG.all_cfg(M,final_runtime,final_units);need(cfg["status"]=="PASS_ALL_NATIVE_CFG_REACHABILITY"and cfg["aggregate_functions"]==4459 and cfg["unit_function_instances"]==4487,"all native CFGs reachable")
  physical_runtime=final_runtime;physical_parsed=np
  final_runtime,np,model_projection=Query.project(CQ,G,C32,M,physical_runtime)
  projection_entry=write(out/"COMPLETE_ADDRESS_DIRECTORY_LOOP_UNROLL_AND32_MODEL_PROJECTION.json",model_projection)
  phase("original_full_semantic_core_start",physical_runtime=pin(physical_runtime),explicit_projected_runtime=pin(final_runtime))
  parent_report=parse(fixed["PARENT_REPORT.json"])
  need(parent_report["status"]=="PASS_COMPLEX_LEAF_UNREACHABLE_BLOCK_REPAIR_SOURCE_ONLY"and ident(parent_report["source_index"])==PARENT,"original source record")
  model_entry=parent_report["model_proof"];need(pin(fixed["PARENT_MODELS.json.zlib"])==ident(model_entry["file"]),"whole parent model archive")
  parent_model_raw=zlib.decompress(fixed["PARENT_MODELS.json.zlib"]);need(pin(parent_model_raw)==model_entry["decoded"],"whole parent model values")
  parent_models=parse(parent_model_raw);old_om=parent_models["owner"];old_am=parent_models["adjoint"]
  need(TARGET not in enc(old_om).decode()and TARGET not in enc(old_am).decode(),"getter absent from recorded complete model bodies and explicit cutpoints")
  O=parse(fixed["MODEL_OWNER_EFFECTIVE_SPEC.original.json"]);A=parse(fixed["MODEL_ADJOINT_EFFECTIVE_SPEC.original.json"]);dead=parse(fixed["DEAD_BLOCK_SPEC.json"])
  leaf=dead["function"];need(leaf=="native_complex_named_leaf_valid_r47_v1"and O["new_helpers"][leaf]["text"]==dead["before"]["whole_utf8"],"exact recorded parent repair spec projection")
  O["new_helpers"][leaf].update(text=dead["after"]["whole_utf8"],**pin(dead["after"]["whole_utf8"].encode()))
  need(pin(enc(O))==ident(parent_models["owner_effective_spec"]),"whole exact0ebe Owner effective spec")
  need(TARGET not in O["functions"]and TARGET not in O["new_helpers"]and TARGET not in A["functions"],"getter independent from original model patch sites")
  def owner_projection(body,spec):
   baseline=body
   for name,row in spec["functions"].items():baseline=replace_once(baseline,row["after"]["text"].encode(),row["before"]["text"].encode())
   order=sorted(spec["new_helpers"],key=lambda n:body.index(spec["new_helpers"][n]["text"].encode()))
   for name in order:
    body0=spec["new_helpers"][name]["text"].encode();need(baseline.count(body0)==1,"one complete Owner helper removal");baseline=baseline.replace(body0,b"",1)
   reconstructed=baseline
   for row in spec["functions"].values():reconstructed=replace_once(reconstructed,row["before"]["text"].encode(),row["after"]["text"].encode())
   for name in order:reconstructed+=spec["new_helpers"][name]["text"].encode()
   need(reconstructed==body,"whole Owner baseline reconstructs aggregate")
   return baseline
  parent_owner_base=owner_projection(runtime,O);owner_base=owner_projection(final_runtime,O)
  need(pin(parent_owner_base)==ident(O["parent_runtime"])==old_om["runtime"],"original whole Owner baseline")
  need(replace_once(owner_base,new,old)==parent_owner_base,"only getter changes Owner baseline")
  new_o=copy.deepcopy(O);new_o["parent_runtime"]=pin(owner_base);owner_spec_raw=enc(new_o)
  OM=module("_integral_original_owner_model",here/"OWNER_MODEL.py",config["files"]["OWNER_MODEL.py"])
  om=OM.verify(owner_base,owner_spec_raw,fixed["SOURCE_MODEL.original.py"],fixed["ACTUAL_CASE991_SNAPSHOT.json"],fixed["ACTUAL_CASE991_WIRE.json"],fixed["ACTUAL_NAMED_CASES.json"])
  need(om["status"]==old_om["status"]=="PASS_TRACKED_COMPLEX_OWNER_MODEL_DRAFT","complete original Owner model predicates")
  comparable=copy.deepcopy(om);owner_identity=[];serialization=[]
  for field,current,historical in(("runtime",pin(owner_base),pin(parent_owner_base)),("spec",pin(owner_spec_raw),pin(enc(O)))):
   need(comparable[field]==current and old_om[field]==historical and set(current)==set(historical)=={"bytes","sha256"},"exact Owner model identity fields")
   for key in("bytes","sha256"):owner_identity.append(dict(path="/"+field+"/"+key,current=current[key],historical=historical[key]))
   comparable[field]=historical
  need(len(om["lifecycles"])==len(old_om["lifecycles"])==2,"two original lifecycle orders")
  for order in range(2):
   need(len(om["lifecycles"][order]["events"])==len(old_om["lifecycles"][order]["events"])==2,"two original release events")
   for event in range(2):
    current=comparable["lifecycles"][order]["events"][event]["descriptors84"];historical=old_om["lifecycles"][order]["events"][event]["descriptors84"]
    need(set(current)=={3,4}and all(type(k)is int for k in current)and set(historical)=={"3","4"},"exact known JSON dictionary key boundary")
    for node in(3,4):need(type(current[node])is list and len(current[node])==84 and current[node]==historical[str(node)],"all168 descriptor words before key projection")
    converted={str(node):current[node]for node in(3,4)};need(converted==historical,"whole exact key-only projection")
    comparable["lifecycles"][order]["events"][event]["descriptors84"]=converted
    serialization.append(dict(path="/lifecycles/"+str(order)+"/events/"+str(event)+"/descriptors84",all168_values_identical=True))
  need(comparable==old_om,"entire original Owner result unchanged after exact metadata and key projection")
  need(TARGET not in om["complete_real_helpers"],"getter not covered by original Owner model")
  for name,row in om["complete_real_helpers"].items():need(np["definitions"][name]==row["whole_utf8"].encode()and pin(np["definitions"][name])==ident(row),"executed Owner helper bytes equal final runtime")
  def adjoint_projection(body):
   baseline=body
   for row in A["functions"].values():baseline=replace_once(baseline,row["after"]["text"].encode(),row["before"]["text"].encode())
   restored=baseline
   for row in A["functions"].values():restored=replace_once(restored,row["before"]["text"].encode(),row["after"]["text"].encode())
   need(restored==body,"complete adjoint forward inverse");return baseline
  parent_adjoint_base=adjoint_projection(runtime);adjoint_base=adjoint_projection(final_runtime)
  need(pin(parent_adjoint_base)==old_am["runtime"]and replace_once(adjoint_base,new,old)==parent_adjoint_base,"one exact getter change in projected adjoint baseline")
  parent_a=copy.deepcopy(A);parent_a["parent_runtime"]=pin(parent_adjoint_base)
  need(pin(enc(parent_a))==ident(parent_models["adjoint_effective_spec"]),"whole actual0ebe adjoint effective spec")
  new_a=copy.deepcopy(parent_a);new_a["parent_runtime"]=pin(adjoint_base);adjoint_spec_raw=enc(new_a)
  AM=module("_integral_original_adjoint_model",here/"ADJOINT_MODEL.py",config["files"]["ADJOINT_MODEL.py"])
  am=AM.verify(adjoint_base,adjoint_spec_raw,fixed["READ_MODEL.multi.py"])
  need(am["status"]==old_am["status"]=="PASS_ISOLATED_COMPLEX_VIEW_ADJOINT_SOURCE_MODEL"and am["total_controls"]==1115 and am["legacy_complete_trace_matches"]==745,"all original adjoint controls")
  comparable=copy.deepcopy(am);adjoint_identity=[]
  for field,current,historical in(("runtime",pin(adjoint_base),pin(parent_adjoint_base)),("spec",pin(adjoint_spec_raw),pin(enc(parent_a)))):
   need(comparable[field]==current and old_am[field]==historical and set(current)==set(historical)=={"bytes","sha256"},"exact adjoint identity fields")
   for key in("bytes","sha256"):adjoint_identity.append(dict(path="/"+field+"/"+key,current=current[key],historical=historical[key]))
   comparable[field]=historical
  need(comparable==old_am,"entire original adjoint result unchanged except exact source identities")
  need(TARGET not in am["primitives"],"getter outside original adjoint model")
  for name,row in am["primitives"].items():need(np["definitions"][name]==row["whole_utf8"].encode(),"all actual adjoint primitive bytes bound")
  preserved_models=zwrite("COMPLETE_PRESERVED_OWNER_ADJOINT_MODELS.json.zlib",dict(owner=om,adjoint=am,parent_models=pin(parent_model_raw),owner_effective_spec=write(out/"MODEL_OWNER_EFFECTIVE_SPEC.json",owner_spec_raw),adjoint_effective_spec=write(out/"MODEL_ADJOINT_EFFECTIVE_SPEC.json",adjoint_spec_raw),owner_identity_fields=owner_identity,owner_serialization_paths=serialization,adjoint_identity_fields=adjoint_identity,complete_comparison=True,getter_not_executed_by_these_models=True))
  extraction_rows=[]
  for original_name,helper_name,proof_name,core_key,pin_key,transform in (
   ("component/models/HIA_GETTER_MODEL.py","GETTER_SEMANTICS.py","GETTER_SEMANTICS_PROOF.json","whole_original_semantic_core","semantic_core",True),
   ("component/models/CLIENT_MODEL.py","CLIENT_SEMANTICS.py","CLIENT_SEMANTICS_PROOF.json","whole_main_predicate_core","core",False)):
   ep=parse(fixed[proof_name]);core=ep[core_key].encode();orig=fixed[original_name];helper=fixed[helper_name]
   need(pin(orig)==ep["original"] and pin(core)==ep[pin_key],"whole original semantic core identity")
   need(orig.count(core)==1,"unique complete predicate core in original controller")
   replay=b"".join((b" "+line if line.strip()else line)for line in core.splitlines(keepends=True))if transform else core
   need(helper.count(replay)==1,"every original predicate reproduced in callable semantic replay")
   extraction_rows.append(dict(original=pin(orig),helper=pin(helper),core=pin(core),entire_original_core_replayed=True,standalone_resource_wrapper_replaced_by_original_outer_SOURCE_budget=True))
  semantic_extraction=write(out/"SEMANTIC_REPLAY_EXTRACTION.json",dict(cores=extraction_rows,old_execution_reports_unchanged=True,outer_SOURCE_seconds=180,outer_SOURCE_memory_bytes=2147483648))
  def unpack_component(name,transport,compressed,decoded):
   raw=fixed["component/"+name];need(pin(raw)==ident(transport),"complete component transport")
   import base64
   need(raw.endswith(b"\n")and b"\n"not in raw[:-1]and b"\r"not in raw,"canonical base64 transport")
   packed=base64.b64decode(raw[:-1],validate=True)
   if compressed is not None:need(pin(packed)==ident(compressed),"complete component compressed identity")
   z=zlib.decompressobj();result=z.decompress(packed)+z.flush()
   need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(result)==ident(decoded),"complete component decoded stream");return result
  getter_report=parse(fixed["component/actual/HIA_REPORT.json"]);need(getter_report["status"]=="PASS_BOUNDED_GRADIENT_QUERY_DOMAIN_AND_OLD_ROUTES","original actual bounded getter model")
  old_getter_model=unpack_component("actual/HIA_COMPLETE_MODEL.json.zlib.b64",getter_report["transport"],getter_report["compressed"],getter_report["model"])
  Get=module("_integral_complete_getter_replay",here/"GETTER_SEMANTICS.py",config["files"]["GETTER_SEMANTICS.py"])
  getter=Get.verify(fixed["component/HIA_PATCH_SPEC.json"].decode(),fixed["component/FROZEN_HIA_VM.py"].decode())
  need(enc(getter)==old_getter_model,"all4640 getter states and three mutations reproduce exact complete model")
  need(len(getter["states"])==4640 and len(getter["mutations"])==3 and np["definitions"][TARGET]==HS["after"]["whole_utf8"].encode(),"actual changed getter and complete scoped model")
  getter_proof=zwrite("COMPLETE_GETTER_MODEL.json.zlib",old_getter_model)
  prepare=parse(fixed["component/inputs/diagnostics160/REPORT.json"])
  selected=unpack_component("inputs/diagnostics160/SELECTED_ORIGINAL_RECORDS.json.zlib.b64",prepare["SELECTED_ORIGINAL_RECORDS.json"]["transport"],prepare["SELECTED_ORIGINAL_RECORDS.json"]["compressed"],prepare["records"])
  field_raw=unpack_component("inputs/diagnostics160/ORIGINAL_1428_FIELDS.json.zlib.b64",prepare["ORIGINAL_1428_FIELDS.json"]["transport"],prepare["ORIGINAL_1428_FIELDS.json"]["compressed"],prepare["fields"])
  selected_entry=write(out/"client-model-inputs/SELECTED_ORIGINAL_RECORDS.json",selected)
  write(out/"client-model-inputs/ORIGINAL_1428_FIELDS.json",field_raw)
  effective_client_spec=copy.deepcopy(DS);client_metadata_projection=[]
  support_index=copy.deepcopy(I);support_path_projection=[]
  for group,directory,count in U.GROUPS:
   if group=="source82":continue
   for name,e in support_index[group].items():
    original_path=e["path"];new_path=str(base/directory/relative(name))
    need(pin(read(new_path))==ident(e) and read(new_path)==before[group][name],"whole copied original client support")
    e["path"]=new_path;support_path_projection.append(dict(group=group,name=name,before_path=original_path,after_path=new_path,identity=ident(e)))
  support_index_entry=write(out/"CLIENT_MODEL_SUPPORT_INDEX.json",support_index)
  need(len(support_path_projection)==28,"all28 path-only support projections")
  need(pin(fixed["DIAGNOSTICS_SUPPORT_INDEX.original.json"])==ident(DS["parent_source_index"]),"whole frozen original diagnostics support index")
  original_parent_index=parse(fixed["DIAGNOSTICS_SUPPORT_INDEX.original.json"])
  for group,_,count in U.GROUPS:
   if group=="source82":continue
   need({n:ident(e)for n,e in original_parent_index[group].items()}=={n:ident(e)for n,e in I[group].items()},"all original client support bytes match actual parent")
   old_entry=effective_client_spec["clients"][group]["source_file"]
   need(pin(middle[group])==ident(old_entry),"same exact b85 baseline bytes")
   new_entry=write(out/("client-model-inputs/"+group+"/_tensor.py"),middle[group])
   client_metadata_projection.append(dict(path="/clients/"+group+"/source_file",before=old_entry,after=new_entry))
   effective_client_spec["clients"][group]["source_file"]=new_entry
  client_metadata_projection.append(dict(path="/parent_source_index",before=DS["parent_source_index"],after=support_index_entry))
  effective_client_spec["parent_source_index"]=support_index_entry
  Client=module("_integral_complete_client_replay",here/"CLIENT_SEMANTICS.py",config["files"]["CLIENT_SEMANTICS.py"])
  client_raw,client_counts,client_changes=Client.verify(enc(effective_client_spec).decode(),field_raw.decode(),selected_entry,out/"client-diagnostics-model")
  cr=parse(fixed["component/actual/CLIENT_REPORT.json"]);need(cr["status"]=="PASS_BOUNDED_CLIENT_DIAGNOSTICS_MODEL","original actual160 model")
  prior_client_raw=unpack_component("actual/CLIENT_MODEL_COMPLETE.json.zlib.b64",cr["transport"],cr["compressed"],cr["complete_model"])
  need(client_raw==prior_client_raw and client_counts==cr["counts"]and client_changes==cr["changes"],"all160 original cases and complete diagnostics model reproduce exactly")
  for role in("client14","canonical_client14"):need(client_counts[role]["original_backward_calls"]==480 and client_counts[role]["changed_error_fields_since_b85abd37"]==216,"original160 and exact incremental error count")
  client_proof=zwrite("COMPLETE_CLIENT_DIAGNOSTICS_MODEL.json.zlib",client_raw)
  graph_root=out/"graph-model"
  graph_input=dict(schema="r47.integral-composition.graph-model-inputs.v1",source_parent_index=support_index_entry,original_source_parent_index=dict(path=str(ip),**PARENT),client_files={g:endpoints[g]for g in("client14","canonical_client14")},input_binding_only=True,native_executed=False)
  graph_report=write(graph_root/"client-proposal-v1/REPORT.json",graph_input)
  write(graph_root/"client-proposal-v1/HANDOFF.json",dict(report=graph_report,input_binding_only=True))
  graph_program=write(graph_root/"model-controls-v1/MODEL.py",fixed["GRAPH_MODEL.original.py"])
  Graph=module("_integral_original_graph_model",graph_program["path"],graph_program)
  saved_argv=sys.argv;capture=io.StringIO()
  try:
   sys.argv=[graph_program["path"],"--output",str(graph_root/"result")]
   with contextlib.redirect_stdout(capture):Graph.main()
  finally:sys.argv=saved_argv
  graph_raw=read(graph_root/"result/REPORT.json");graph_result=parse(graph_raw)
  need(graph_result["status"]=="PASS_DIFFERENTIAL_CLIENT_LIFECYCLE_MODEL"and graph_result["comparison_count"]==40 and len(graph_result["negative_controls"])==4,"original complete graph lifecycle40/4")
  for key in("all_application_grad_mode_and_finalizer_effects_equal","all_owner_final_states_equal","original_per_frame_sync_unchanged","exact_original_client_methods_used"):need(graph_result[key]is True,"whole original graph model predicate "+key)
  gp=graph_result["proof"];graph_proof=read(gp["path"]);need(pin(graph_proof)==ident(gp),"complete graph lifecycle proof")
  write(graph_root/"OUTPUT.txt",capture.getvalue().encode())
  client_composition=write(out/"COMPLETE_CLIENT_COMPOSITION.json",dict(schema="r47.integral-diagnostics-graph.two-order-client-composition.v1",roles=client_order_proof,other26_files_unchanged=True,graph_original_model=graph_program,graph_model_report=dict(path=str(graph_root/"result/REPORT.json"),**pin(graph_raw)),client_model_metadata_projection=client_metadata_projection,support_path_projection=support_path_projection,all_diagnostic_function_bodies_equal_modeled_candidate=True))
  phase("original_full_semantic_core_passed")
  final_runtime=physical_runtime;np=physical_parsed
  need(final_runtime==after["source82"][RP]and np==M.parse_source(final_runtime),"restore physical final source before all output qualifications")
  seven_model=G.replay7(C32,U,here,out,fixed,write,read)
  seven_model=Query.bind_seven(CQ,C32,G,seven_model)
  seven_model_entry=write(out/"SEVEN_FULL_BODY_REPLAY_BINDING.json",seven_model)
  phase("seven_physical_bodies_full1302_and8_passed")
  QM=module("_query96_original_full_HIA_model",here/"unroll/MODEL.py",config["files"]["unroll/MODEL.py"])
  unroll_model_raw,unroll_model_binding=Query.replay_full_HIA(CQ,U,M,QM,fixed)
  unroll_model=zwrite("UNROLL_COMPLETE202_FULL_HIA_MODEL.json.zlib",unroll_model_raw)
  unroll_model_binding["complete_model_file"]=unroll_model
  unroll_model_entry=write(out/"UNROLL_COMPLETE202_REPLAY_BINDING.json",unroll_model_binding)
  phase("one_unroll_full202_and5_passed",physical_runtime=pin(physical_runtime))
  LM=module("_query96_original_loop_cut_verifier",here/"loop/VERIFY.py",config["files"]["loop/VERIFY.py"])
  loop_model_raw,loop_model_binding=Query.replay_loop(CQ,U,LM,fixed)
  loop_model=zwrite("LOOP_COMPLETE_CUT_MODEL.json.zlib",loop_model_raw)
  loop_model_binding["complete_model_file"]=loop_model
  loop_model_entry=write(out/"LOOP_COMPLETE_CUT_REPLAY_BINDING.json",loop_model_binding)
  phase("nonlease_loop_full4_symbolic2304_concrete6_mutants_passed",physical_runtime=pin(physical_runtime))
  DM=module("_query96_original_directory_full_HIA_model",here/"directory/MODEL.py",config["files"]["directory/MODEL.py"])
  directory_model_raw,directory_model_binding=Query.replay_directory(CQ,U,DM,fixed,unroll_model_raw)
  directory_model=zwrite("DIRECTORY_COMPLETE338_FULL_HIA_MODEL.json.zlib",directory_model_raw)
  directory_model_binding["complete_model_file"]=directory_model
  directory_model_entry=write(out/"DIRECTORY_COMPLETE338_REPLAY_BINDING.json",directory_model_binding)
  phase("projected_original_directory_full338_and6_mutants_passed",physical_runtime=pin(physical_runtime),projected_runtime=ParentQuery.RUNTIME)
  AM=module("_query96_original_address_full_HIA_model",here/"address/ADDRESS_MODEL.original.py",config["files"]["address/ADDRESS_MODEL.original.py"])
  IM=module("_query96_current_address_directory_full_HIA_model",here/"address/DIRECTORY_INLINE_MODEL.py",config["files"]["address/DIRECTORY_INLINE_MODEL.py"])
  address_model_raw,address_model_binding=Query.replay_address(CQ,U,M,AM,IM,fixed,unroll_model_raw,directory_model_raw)
  address_model=zwrite("ADDRESS_COMPLETE202_AND338_FULL_HIA_MODEL.json.zlib",address_model_raw)
  address_model_binding["complete_model_file"]=address_model
  address_model_entry=write(out/"ADDRESS_COMPLETE202_AND338_REPLAY_BINDING.json",address_model_binding)
  phase("current_physical_address202_and10_directory338_and6_passed",physical_runtime=pin(physical_runtime))
  donor_inverse=dict(schema="r47.getw32.complete-original-ef9b-construction-inverse.v1",before_index=I,after_index=C32["donor_index"],groups={},whole_forward_inverse=True,physical_candidate=False,semantic_donor_only=True,client_composition_orders=client_order_proof)
  for group,directory,count in U.GROUPS:
   donor_inverse["groups"][group]={}
   for name,b in before[group].items():
    a0=C32["donor"][group][name];restored=a0
    if group=="source82":
     if name in(RP,OWNER):restored=replace_once(restored,new,old)
     elif name==MP:restored=enc(back_m)
    elif name=="heptatorch/_tensor.py":restored=client_parts(client_parts(replace_once(restored,ga,gb),DS,group,True),PS,group,True)
    need(restored==b,"all110 original ef9b reconstruction inverse")
    donor_inverse["groups"][group][name]=dict(before=pin(b),after=pin(a0),before_utf8=b.decode(),after_utf8=a0.decode())
  donor_changes=sorted(n for n in before["source82"]if before["source82"][n]!=C32["donor"]["source82"][n])
  need(donor_changes==sorted((RP,MP,OWNER)),"original exact ef9b runtime/manifest/one owner construction")
  donor_inverse_entry=zwrite("COMPLETE_ORIGINAL_EF9B_CONSTRUCTION_INVERSE.json.zlib",donor_inverse);del donor_inverse
  index=dict(schema="r47.query96.address-combined.complete-physical-semantic-source.static-source-index.v1",status=STATUS,**{k:np[k]for k in("functions","blocks","instructions")},external_calls=external,unit_count=64,limits=M.LIMITS,parent_index=dict(path=str(here/"COMBINED_ACTUAL_INDEX.original.json"),**Query.PARENT),semantic_donor_index=dict(path=str(here/"GETW32_EF9B_INDEX.original.json"),**G.EF9B),actual25_component_index=dict(path=str(here/"GETW32_ACTUAL25_INDEX.original.json"),**G.I25),construction_parent_index=dict(path=str(ip),**PARENT),actual_source=True,actual_cold=None,actual_native=None,**endpoints)
  need({k:index[k]for k in("functions","blocks","instructions","external_calls","unit_count")}==Query.COUNTS,"exact complete address-combined physical counts")
  inverse=Query.inverse(U,CQ,index);iv=zwrite("COMPLETE_SOURCE82_CLIENT28_INVERSE.json.zlib",inverse);del inverse
  inverse_combined=ParentQuery.inverse(U,CQ["parent_combined"],CQ["parent_index"]);ivc=zwrite("COMPLETE_UNROLL_TO_COMBINED_SOURCE82_CLIENT28_INVERSE.json.zlib",inverse_combined);del inverse_combined
  inverse_unroll=OriginalQuery.inverse(U,CQ["unroll"],CQ["parent_combined"]["parent_index"]);ivu=zwrite("COMPLETE_ORIGINAL32_TO_UNROLL_SOURCE82_CLIENT28_INVERSE.json.zlib",inverse_unroll);del inverse_unroll
  inverse32=G.inverse(U,C32,CQ["unroll"]["parent_index"],"ef9b");iv32=zwrite("COMPLETE_EF9B_TO_ORIGINAL32_SOURCE82_CLIENT28_INVERSE.json.zlib",inverse32);del inverse32
  inverse25=G.inverse(U,C32,CQ["unroll"]["parent_index"],"actual25");iv25=zwrite("COMPLETE_ACTUAL25_TO32_SOURCE82_CLIENT28_INVERSE.json.zlib",inverse25);del inverse25
  source_changes=CQ["changed_files"]
  phase("all_six_complete110_inverse_relations_passed")
  cf=zwrite("COMPLETE_NATIVE_CFG_REACHABILITY.json.zlib",cfg)
  sp=zwrite("ORIGINAL_NATIVE_SSA_ALL_FUNCTIONS.json.zlib",ssa);dp=zwrite("COMPLETE_DECLARATION_UNIQUENESS.json.zlib",declarations)
  up=zwrite("ORIGINAL64_ABI_AND_DAG_PROOF.json.zlib",physical_abi)
  for group,directory,count in U.GROUPS:
   for name,row in endpoints[group].items():need(read(row["path"])==after[group][name],"all110 final readback")
  for path,b in inputs.items():need(read(path)==b,"all fixed inputs unchanged")
  need(not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"no Torch import")
  ix=write(out/"STATIC_SOURCE_INDEX.json",index)
  R.update(status=STATUS,source_index=ix,assembly=str(candidate),full_source_inverse=iv,combined_ancestor_inverse=ivc,address_full_HIA_model=address_model_entry,unroll_ancestor_inverse=ivu,original32_ancestor_inverse=iv32,loop_relation=loop_relation,loop_cut_model=loop_model_entry,directory_full_HIA_model=directory_model_entry,actual25_inverse=iv25,donor_construction_inverse=donor_inverse_entry,composition=composition,direct25_refinement=direct_refinement,model_inline_projection=projection_entry,seven_full_body_model=seven_model_entry,unroll_relation=unroll_relation,unroll_full_HIA_model=unroll_model_entry,unit_proof=up,native_ssa_proof=sp,declaration_uniqueness_proof=dp,cfg_proof=cf,
   preserved_models=preserved_models,getter_model=getter_proof,client_model=client_proof,client_composition=client_composition,semantic_extraction=semantic_extraction,
   graph_model_report=dict(path=str(graph_root/"result/REPORT.json"),**pin(graph_raw)),
   all64_original14_passed=True,all_functions_and64_native_ssa_passed=True,all_declarations_unique=True,all4459_and4487_CFGs_reachable=True,original_native_ssa_limit=2047,
   complete82_forward_inverse=True,complete28_forward_inverse=True,other26_client_files_unchanged=True,all_original_owner_and_adjoint_models_replayed=True,
   owner_and_adjoint_results_identical_except_exact_source_identities=True,all4640_getter_states_and_three_mutations_replayed=True,
   all160_client_cases_and480_calls_per_role_replayed=True,all_original_client_model_outputs_identical=True,graph40_comparisons_and_four_mutations_passed=True,
   both_client_composition_orders_equal=True,all_complete_original_model_helpers_bound_to_explicit_ef9b_projection=True,
   all32_full_bodies_explicitly_projected=True,original32_other4427_complete_bodies_unchanged=True,other4426_complete_bodies_unchanged_from_ef9b=True,entire_ef9b_runtime_reconstructed=True,
   all_physical110_64_ABI_DAG_SSA_CFG_checked_without_projection=True,all1302_full_HIA_controls_and8_mutants_reexecuted=True,
   original_VM_and_original_complete_semantic_core_unchanged=True,all28_clients_unchanged_from_ef9b=True,
   changed_functions=[Query.NAME],unchanged_function_count=4458,changed_files=source_changes,changed_owners=[Query.OWNER],original32_changed_functions=sorted(C32["names"]),original32_unchanged_function_count=4427,original32_changed_files=C32["changed_files"],
   all110_parent_getw32_identities_reconstructed=True,all110_parent_unroll_identities_reconstructed=True,all128_parent_controls_reconstructed=True,one_unroll_whole_body_and_entire_runtime_inverse=True,one_query_whole_body_and_entire_runtime_inverse=True,other31_getter_bodies_unchanged=True,other4458_complete_bodies_unchanged=True,all202_full_HIA_controls_and5_mutants_reexecuted=True,all4_symbolic2304_concrete6_negative_loop_controls_reexecuted=True,loop_cut_call_arguments_order_and_trap_prefixes_preserved=True,all338_directory_full_HIA_controls_and6_mutants_reexecuted=True,all_directory_byte_reads_and_trap_prefixes_preserved=True,both_full110_query_component_orders_equal=True,both_full110_query_component_inverses_verified=True,original32_integration_and_model_predicates_unchanged=True,original_unroll_integration_and_model_predicates_unchanged=True,
   changed_client_files=[],original_donor_changed_client_files=[g+"/heptatorch/_tensor.py"for g in("client14","canonical_client14")],
   counts_before={k:CQ["parent_index"][k]for k in("functions","blocks","instructions","external_calls","unit_count")},counts_after={k:index[k]for k in("functions","blocks","instructions","external_calls","unit_count")},
   all166_parent_combined_controls_reconstructed=True,all110_parent_combined_identities_reconstructed=True,one_address_reader_whole_body_and_entire_runtime_inverse=True,all202_current_address_HIA_controls_and10_mutants_reexecuted=True,all338_current_address_directory_HIA_controls_and6_mutants_reexecuted=True,all_original_models_bound_to_explicit_whole_parent_reader_projection=True,all_new_models_bound_to_current_physical_reader=True,all_six_complete110_inverse_relations_verified=True,complete_original_address_proof_reproduced=True,proof_compression_level=1,proof_compression_whole_controller_inverse=CQ["compression_control"],
   parent_index=dict(path=str(here/"COMBINED_ACTUAL_INDEX.original.json"),**Query.PARENT),semantic_donor_index=dict(path=str(here/"GETW32_EF9B_INDEX.original.json"),**G.EF9B),construction_parent_index=dict(path=str(ip),**PARENT),limits=M.LIMITS,all_inputs={path:pin(b)for path,b in inputs.items()},all_inputs_unchanged=True,
   parent_SOURCE_pass_preserved=True,parent_cold_and_native_records_unchanged=True,new_combination_requires_fresh_cold_and_native=True)
 except BaseException as e:R.update(status="FAIL_QUERY96_ADDRESS_COMBINED_COMPLETE_PHYSICAL_SOURCE_AND_EXPLICIT_SEMANTIC_REPLAY_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();rp=write(out/"REPORT.json",R)
  hp=write(out/"HANDOFF.json",dict(schema="r47.query96.address-combined.complete-source-handoff.v1",status=R["status"],report=rp,
   **{key:R.get(key)for key in("source_index","assembly","full_source_inverse","unit_proof","native_ssa_proof","declaration_uniqueness_proof","cfg_proof","preserved_models","getter_model","client_model","client_composition","semantic_extraction","graph_model_report","counts_before","counts_after","changed_functions","actual25_inverse","donor_construction_inverse","composition","direct25_refinement","model_inline_projection","seven_full_body_model","original32_ancestor_inverse","unroll_ancestor_inverse","unroll_relation","unroll_full_HIA_model","loop_relation","loop_cut_model","directory_full_HIA_model","combined_ancestor_inverse","address_full_HIA_model")},
   actual_cold=None,actual_native=None,full_SOURCE_admission=None))
  print(json.dumps(dict(status=R["status"],handoff=hp,report=rp),sort_keys=True),flush=True)
 return 0 if R["status"]==STATUS else 1
if __name__=="__main__":raise SystemExit(main())
