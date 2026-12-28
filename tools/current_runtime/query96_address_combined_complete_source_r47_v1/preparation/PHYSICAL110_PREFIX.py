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
  index=dict(schema="r47.query96.address-combined-physical-prefix.index.v1",actual_SOURCE=False,actual_cold=None,actual_native=None,**Query.COUNTS,**endpoints)
  complete_inverse=Query.inverse(U,CQ,index)
  inverse_raw=enc(complete_inverse)
  need(complete_inverse["whole_forward_inverse"]is True and complete_inverse["both_full110_composition_orders_equal"]is True,"whole new110 reader inverse and both orders")
  parent_inverse=ParentQuery.inverse(U,CQ["parent_combined"],CQ["parent_index"])
  need(parent_inverse["whole_forward_inverse"]is True and parent_inverse["both_full110_component_inverses_verified"]is True and parent_inverse["both_full110_composition_orders_equal"]is True,"both whole original110 query component orders and inverses")
  parent_inverse_entry=zwrite("COMPLETE_ORIGINAL_COMBINED_PREFIX110_INVERSE.json.zlib",parent_inverse);del parent_inverse
  need(sum(len(v)for v in complete_inverse["groups"].values())==110,"complete physical prefix inverse population")
  inverse_entry=zwrite("COMPLETE_PHYSICAL_PREFIX110_INVERSE.json.zlib",inverse_raw)
  for group,directory,count in U.GROUPS:
   need(len(endpoints[group])==count,"complete physical output population")
   for name,e in endpoints[group].items():need(read(e["path"])==after[group][name],"all110 physical output postread")
  for path,body in list(inputs.items()):need(read(path)==body,"all complete prefix inputs unchanged")
  R.update(schema="r47.query96.address-combined-physical-prefix.v1",status="PASS_COMPLETE_PHYSICAL110_TWO_ORDERS_INVERSES_AND64_STRUCTURE_PREFLIGHT_ONLY",physical_runtime=pin(physical_runtime),physical_owner=pin(after["source82"][Query.OWNER]),counts=Query.COUNTS,physical_summary=summary,all110_output_files=endpoints,complete110_inverse=inverse_entry,complete64_ABI_DAG=write(out/"ORIGINAL64_ABI_DAG.json",physical_abi),complete_SSA=zwrite("NATIVE_SSA.json.zlib",ssa),complete_declaration_uniqueness=zwrite("DECLARATIONS.json.zlib",declarations),complete_CFG=zwrite("CFG.json.zlib",cfg),explicit_model_projection=projection_entry,parent_combined_complete110_inverse=parent_inverse_entry,all110_constructed_and_read=True,both_complete110_component_orders_and_inverses=True,all_original64_and14_limits_passed=True,all4459_and4487_SSA_CFG_checked=True,all_inputs_unchanged=True,all_inputs={p:pin(b)for p,b in inputs.items()},SOURCE_qualification=None,semantic_models_executed=False,native_executed=False,compiler_executed=False,Torch_executed=False)
 except BaseException as e:R.update(schema="r47.query96.address-combined-physical-prefix.v1",status="FAIL_COMBINED_PHYSICAL_PREFIX_PREFLIGHT",SOURCE_qualification=None,semantic_models_executed=False,error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();rp=write(out/"REPORT.json",R)
  print(json.dumps(dict(physical_preflight_status=R["status"],report=rp),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_COMPLETE_PHYSICAL110_TWO_ORDERS_INVERSES_AND64_STRUCTURE_PREFLIGHT_ONLY"else 1
