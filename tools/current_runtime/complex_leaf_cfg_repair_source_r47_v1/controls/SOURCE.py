"""Repair one unreachable block after the recorded11000d cold failure.
The original builder, all64 units, all14 limits and original models remain fixed.
No compiler, linker, native, Torch or network execution is permitted.
"""
import argparse,ast,concurrent.futures,copy,hashlib,json,pathlib,re,sys,time,traceback,types,zlib
P=pathlib.Path
PARENT={"bytes":39233,"sha256":"11000d06719f6961d5d699b543d90e2094b69ce25b20a8eb4b3ac58c59302b0c"}
COMMON={"bytes":24886,"sha256":"e1392c237a7cd42d98fa8ab545dc222e023a2008d8f268b36b5dedf38e1a8a98"}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
RP="tools/current_runtime/source/runtime.hepta";MP="tools/current_runtime/source/manifest.json";BP="tools/current_runtime/build.py";PREFIX="tools/current_runtime/source"
STATUS="PASS_COMPLEX_LEAF_UNREACHABLE_BLOCK_REPAIR_SOURCE_ONLY"
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--base-assembly",required=True,type=P);ap.add_argument("--base-index",required=True,type=P);ap.add_argument("--output",required=True,type=P);a=ap.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize):raise ValueError("isolated Python")
 here=P(__file__).absolute().parent;base=a.base_assembly.absolute();ip=a.base_index.absolute();out=a.output.absolute()
 raw=(here/"COMMON_SOURCE.original.py").read_bytes()
 if len(raw)!=COMMON["bytes"]or hashlib.sha256(raw).hexdigest()!=COMMON["sha256"]:raise ValueError("whole original common controller")
 U=types.ModuleType("_cfg_repair_common");U.__file__=str(here/"COMMON_SOURCE.original.py");sys.modules[U.__name__]=U;exec(compile(raw,U.__file__,"exec"),U.__dict__)
 need,pin,ident,enc,parse,relative,read,write=U.need,U.pin,U.ident,U.enc,U.parse,U.relative,U.read,U.write
 need(base.is_dir()and not out.exists()and out!=base and base not in out.parents and out not in base.parents and here not in out.parents,"fresh separate output")
 out.mkdir(parents=True);inputs={}
 R=dict(schema="r47.complex-leaf-cfg-repair.source-report.v1",status="STARTING",started_time_ns=time.time_ns(),compiler_executed=False,native_executed=False,Torch_executed=False,old_native_qualification_transferred=False,actual_cold=None,actual_native=None,full_SOURCE_admission=None)
 def bind(path,expected=None):
  path=P(path);b=read(path)
  if expected is not None:need(pin(b)==ident(expected),"complete fixed input "+str(path))
  need(str(path)not in inputs or inputs[str(path)]==b,"stable input");inputs[str(path)]=b;return b
 def module(name,path,expected=None):
  b=bind(path,expected);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(b,m.__file__,"exec"),m.__dict__);return m
 def zwrite(name,obj):
  raw=obj if isinstance(obj,bytes)else enc(obj);packed=zlib.compress(raw,9)
  need(zlib.decompress(packed)==raw,"lossless complete proof")
  return dict(codec="zlib",file=write(out/name,packed),decoded=pin(raw))
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("source-only stage forbids processes and network")
 sys.addaudithook(audit)
 try:
  bind(P(__file__).absolute());bind(here/"COMMON_SOURCE.original.py",COMMON)
  cfg=parse(bind(here/"FIXED_INPUTS.json"));fixed={n:bind(here/relative(n),e)for n,e in cfg["files"].items()}
  I=parse(bind(ip,PARENT));need(I==parse(fixed["PARENT_SOURCE_INDEX.json"])and I["schema"]=="r47.latest7f-public-bridge-complex-view-forward.static-source-index.v1"and I["unit_count"]==64 and len(I["limits"])==14,"frozen11000d source parent")
  S=parse(fixed["SPEC.json"]);need(ident(S["parent_source_index"])==PARENT,"repair exact parent")
  E=module("_cfg_repair_equivalence",here/"CFG_EQUIVALENCE.py",cfg["files"]["CFG_EQUIVALENCE.py"]);equivalence=E.verify(S);negative=E.negative_controls(S)
  need(equivalence["status"]=="PASS_COMPLETE_UNREACHABLE_BLOCK_REMOVAL_EQUIVALENCE"and negative["count"]==5,"whole repair and five mutations")
  before={}
  for group,directory,count in U.GROUPS:
   root=base/directory;need(root.is_dir()and len(I[group])==count,"whole parent population")
   actual={p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()};need(actual==set(I[group]),"exact parent membership")
   before[group]={name:bind(root/relative(name),row)for name,row in I[group].items()}
  need(pin(before["source82"][BP])==BUILDER,"original whole builder")
  M=module("_cfg_repair_original_builder",base/"source82"/BP,BUILDER);need(M.LIMITS==I["limits"],"all14 original limits")
  manifest=parse(before["source82"][MP]);need(enc(manifest)==before["source82"][MP],"canonical parent manifest")
  def bound_read(path,digest=None):
   b=bind(path)
   if digest is not None:need(pin(b)["sha256"]==digest,"whole builder input digest")
   return b
  runtime,units,parent_summary=M.check_sources(manifest,base/"source82"/PREFIX,bound_read)
  need(runtime==before["source82"][RP]and pin(runtime)==S["runtime_before"]and len(units)==64,"complete original64 source")
  oldp=M.parse_source(runtime);target=S["function"];owner=S["owner"];old=S["before"]["whole_utf8"].encode();new=S["after"]["whole_utf8"].encode()
  need(oldp["definitions"][target]==old and oldp["functions"]==I["functions"]==4459,"one fixed original function")
  need(pin(before["source82"][owner])==S["owner_before"],"whole failed native owner preimage")
  parent_cfg=E.all_cfg(M,runtime,units)
  expected_bad=[dict(scope="aggregate",unit=None,function=target,unreachable=["good"]),dict(scope="unit",unit="f64_normalization_low_r46_v1",function=target,unreachable=["good"])]
  need(parent_cfg["violations"]==expected_bad and parent_cfg["aggregate_functions"]==4459 and parent_cfg["unit_function_instances"]==4487,"only known parent CFG violation")
  after={g:dict(files)for g,files in before.items()}
  for name in(RP,owner):
   need(after["source82"][name].count(old)==1,"one whole target in aggregate and owner")
   after["source82"][name]=after["source82"][name].replace(old,new,1)
   need(after["source82"][name].count(new)==1 and after["source82"][name].replace(new,old,1)==before["source82"][name],"whole container inverse")
  need(pin(after["source82"][owner])==S["owner_after"],"whole fixed repaired owner")
  np=M.parse_source(after["source82"][RP])
  need(np["signatures"]==oldp["signatures"]and np["calls"]==oldp["calls"]and set(np["definitions"])==set(oldp["definitions"]),"all aggregate ABI/callees retained")
  for name,body in oldp["definitions"].items():need(np["definitions"][name]==(new if name==target else body),"all4459 exact body identities")
  need({k:np[k]-oldp[k]for k in("functions","blocks","instructions")}=={k:S["expected_delta"][k]for k in("functions","blocks","instructions")},"one dead block and constant")
  m=copy.deepcopy(manifest);need("expected_native_sha256"not in m,"no native identity inherited")
  m["name"]="current96_complex_leaf_cfg_repair_r47_v1"
  m["runtime"].update(sha256=pin(after["source82"][RP])["sha256"],**{k:np[k]for k in("functions","blocks","instructions")})
  changed_entries=[]
  for entry in m["units"]:
   if PREFIX+"/"+entry["path"]==owner:
    need("expected_object_sha256"not in entry,"no old native owner object")
    entry["sha256"]=S["owner_after"]["sha256"];changed_entries.append(entry["name"])
  need(changed_entries==["f64_normalization_low_r46_v1"],"one original native owner")
  after["source82"][MP]=enc(m)
  back_m=copy.deepcopy(m);back_m["name"]=manifest["name"];back_m["runtime"]=copy.deepcopy(manifest["runtime"])
  for current,original in zip(back_m["units"],manifest["units"]):
   if PREFIX+"/"+current["path"]==owner:current["sha256"]=original["sha256"]
  need(enc(back_m)==before["source82"][MP],"complete manifest inverse")
  candidate=out/"candidate";endpoints={g:{}for g,_,_ in U.GROUPS};jobs=[]
  for group,directory,count in U.GROUPS:
   for name,body in after[group].items():
    if group!="source82":need(body==before[group][name],"all28 unchanged clients");ast.parse(body,name)
    jobs.append((group,name,candidate/directory/relative(name),body))
  need(len(jobs)==110 and len({str(j[2])for j in jobs})==110,"all110 independent output paths")
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   futures=[pool.submit(write,path,body)for group,name,path,body in jobs]
   for (group,name,path,body),future in zip(jobs,futures):endpoints[group][name]=future.result()
  def current_read(path,digest=None):
   b=read(path)
   if digest is not None:need(pin(b)["sha256"]==digest,"whole candidate digest")
   return b
  final_runtime,final_units,summary=M.check_sources(m,candidate/"source82"/PREFIX,current_read)
  need(final_runtime==after["source82"][RP]and len(final_units)==64 and summary["module_dependencies"]==parent_summary["module_dependencies"],"original64/14 and entire original DAG")
  rows=[];external=0;old_external=0
  for (be,bb,bu),(ae,ab,au)in zip(units,final_units):
   need(be["name"]==ae["name"]and be["path"]==ae["path"],"original64 unit order")
   need(bu["signatures"]==au["signatures"]and bu["imports"]==au["imports"]and bu["exports"]==au["exports"]and bu["calls"]==au["calls"],"all64 exact ABI/import/export/callees")
   path=PREFIX+"/"+be["path"]
   if path!=owner:need(bb==ab and bu==au,"other63 whole units and private namespaces unchanged")
   else:
    need(pin(bb)==S["owner_before"]and pin(ab)==S["owner_after"],"whole repaired native unit")
    need(bu["definitions"][target]==old and au["definitions"][target]==new,"one native owner definition")
    for name,body in bu["definitions"].items():need(au["definitions"][name]==(new if name==target else body),"all owner definitions exact")
   old_external+=sum(t.decode()in bu["imports"]for t in M.CALL.findall(bb));external+=sum(t.decode()in au["imports"]for t in M.CALL.findall(ab))
   rows.append(dict(name=ae["name"],before=pin(bb),after=pin(ab),signatures=len(au["signatures"]),blocks=au["blocks"],instructions=au["instructions"],imports=sorted(au["imports"]),exports=au["exports"],all_ABIs_unchanged=True))
  need(external==old_external==I["external_calls"]==25193,"all original external calls")
  candidate_cfg=E.all_cfg(M,final_runtime,final_units);need(candidate_cfg["status"]=="PASS_ALL_NATIVE_CFG_REACHABILITY"and candidate_cfg["aggregate_functions"]==4459 and candidate_cfg["unit_function_instances"]==4487,"complete native CFG supplement")
  SG=module("_cfg_repair_ssa",here/"NATIVE_SSA_CAPACITY_GUARD.py",cfg["files"]["NATIVE_SSA_CAPACITY_GUARD.py"])
  DU=module("_cfg_repair_declarations",here/"SSA_DECLARATION_UNIQUENESS.py",cfg["files"]["SSA_DECLARATION_UNIQUENESS.py"])
  ps=SG.verify(M,runtime,units,fixed["SSA_CHECK.original.py"],fixed["SSA_PROFILE.json"]);ns=SG.verify(M,final_runtime,final_units,fixed["SSA_CHECK.original.py"],fixed["SSA_PROFILE.json"])
  need(ps["status"]==ns["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and ns["maximum_highest_slot"]<=2047 and ns["aggregate_functions"]==4459 and ns["unit_function_instances"]==4487,"original native SSA2047 all4459/4487")
  declarations=DU.scan(M,final_runtime,final_units);need(declarations["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS","all named declarations remain unique")
  # Replay the unchanged full original models using one explicitly recorded helper projection.
  parent_report=parse(fixed["PARENT_REPORT.json"]);need(parent_report["status"]=="PASS_LATEST7F_PUBLIC_BRIDGE_COMPLEX_VIEW_AND_FORWARD_SOURCE_ONLY"and ident(parent_report["source_index"])==PARENT,"recorded parent source terminal")
  packed=fixed["PARENT_COMPLETE_MODELS.json.zlib"];need(pin(packed)==ident(parent_report["model_proof"]["file"]),"whole original model archive")
  model_raw=zlib.decompress(packed);need(pin(model_raw)==parent_report["model_proof"]["decoded"],"whole original model records")
  original_models=parse(model_raw);old_om=original_models["owner"];old_am=original_models["adjoint"];projection=original_models["model_projections"]
  O=parse(fixed["MODEL_OWNER_EFFECTIVE_SPEC.original.json"]);A=parse(fixed["MODEL_ADJOINT_EFFECTIVE_SPEC.original.json"])
  need(pin(fixed["MODEL_OWNER_EFFECTIVE_SPEC.original.json"])==ident(projection["owner_effective_spec"])and pin(fixed["MODEL_ADJOINT_EFFECTIVE_SPEC.original.json"])==ident(projection["adjoint_effective_spec"]),"whole original model projections")
  need(O["new_helpers"][target]["text"].encode()==old,"exact original model leaf")
  adjusted=copy.deepcopy(O);adjusted["new_helpers"][target].update(text=new.decode(),**pin(new))
  owner_baseline=final_runtime
  for name,row in adjusted["functions"].items():
   a=row["after"]["text"].encode();b=row["before"]["text"].encode();need(owner_baseline.count(a)==1,"complete Owner model inverse")
   owner_baseline=owner_baseline.replace(a,b,1)
  helper_order=sorted(O["new_helpers"],key=lambda name:runtime.index(O["new_helpers"][name]["text"].encode()))
  for name in helper_order:
   body=adjusted["new_helpers"][name]["text"].encode();need(owner_baseline.count(body)==1,"complete model helper removal");owner_baseline=owner_baseline.replace(body,b"",1)
  need(pin(owner_baseline)==ident(O["parent_runtime"])==projection["owner_baseline"]==old_om["runtime"],"old complete Owner model baseline unchanged")
  reconstructed=owner_baseline
  for row in adjusted["functions"].values():reconstructed=reconstructed.replace(row["before"]["text"].encode(),row["after"]["text"].encode(),1)
  for name in helper_order:reconstructed+=adjusted["new_helpers"][name]["text"].encode()
  need(reconstructed==final_runtime,"new model reconstructs entire actual final runtime")
  owner_raw=enc(adjusted);OM=module("_cfg_repair_original_owner_model",here/"OWNER_MODEL.py",cfg["files"]["OWNER_MODEL.py"])
  om=OM.verify(owner_baseline,owner_raw,fixed["SOURCE_MODEL.original.py"],fixed["ACTUAL_CASE991_SNAPSHOT.json"],fixed["ACTUAL_CASE991_WIRE.json"],fixed["ACTUAL_NAMED_CASES.json"])
  need(om["status"]==old_om["status"]=="PASS_TRACKED_COMPLEX_OWNER_MODEL_DRAFT","complete original Owner models pass")
  comparable=copy.deepcopy(om);identity_projections=[];serialization_projections=[]
  def project_identity(path,expected_current,expected_historical):
   current=comparable;historical=old_om
   for key in path[:-1]:current=current[key];historical=historical[key]
   key=path[-1];need(current[key]==expected_current and historical[key]==expected_historical,"exact identity field "+" / ".join(path))
   identity_projections.append(dict(path="/"+"/".join(path),current_value=current[key],historical_value=historical[key]))
   current[key]=historical[key]
  need(set(om["spec"])==set(old_om["spec"])=={"bytes","sha256"},"exact model-spec identity shape")
  need(set(om["new_helpers"][target])==set(old_om["new_helpers"][target])=={"bytes","sha256"},"exact helper identity shape")
  need(set(om["complete_real_helpers"][target])==set(old_om["complete_real_helpers"][target])=={"bytes","sha256","whole_utf8"},"complete modeled helper identity shape")
  for key in("bytes","sha256"):
   project_identity(["spec",key],pin(owner_raw)[key],pin(fixed["MODEL_OWNER_EFFECTIVE_SPEC.original.json"])[key])
   project_identity(["new_helpers",target,key],pin(new)[key],pin(old)[key])
   project_identity(["complete_real_helpers",target,key],pin(new)[key],pin(old)[key])
  project_identity(["complete_real_helpers",target,"whole_utf8"],new.decode(),old.decode())
  need(len(om["lifecycles"])==len(old_om["lifecycles"])==2,"exact two original lifecycle orders")
  for order in range(2):
   need(len(om["lifecycles"][order]["events"])==len(old_om["lifecycles"][order]["events"])==2,"exact two original release events")
   for event in range(2):
    current=comparable["lifecycles"][order]["events"][event]["descriptors84"]
    historical=old_om["lifecycles"][order]["events"][event]["descriptors84"]
    need(set(current)=={3,4}and all(type(k)is int for k in current)and set(historical)=={"3","4"},"only exact integer-key serialization boundary")
    for node in(3,4):
     need(type(current[node])is list and len(current[node])==84 and current[node]==historical[str(node)],"all84 descriptor values exact before key projection")
    converted={str(node):current[node]for node in(3,4)}
    need(converted==historical,"exact entire descriptor dictionary after key-only projection")
    serialization_projections.append(dict(path="/lifecycles/"+str(order)+"/events/"+str(event)+"/descriptors84",current_keys=[dict(type="int",value=n)for n in(3,4)],historical_keys=[dict(type="str",value=str(n))for n in(3,4)],all168_word_values_identical=True))
    comparable["lifecycles"][order]["events"][event]["descriptors84"]=converted
  need(comparable==old_om,"entire original Owner model outputs/steps/calls/state bytes unchanged except declared source identities")
  for name,row in om["complete_real_helpers"].items():need(np["definitions"][name]==row["whole_utf8"].encode()and pin(np["definitions"][name])==ident(row),"every executed Owner helper equals final runtime")
  adjoint_baseline=final_runtime;old_adjoint_baseline=runtime
  for row in A["functions"].values():
   a=row["after"]["text"].encode();b=row["before"]["text"].encode()
   need(adjoint_baseline.count(a)==old_adjoint_baseline.count(a)==1,"entire original adjoint projection")
   adjoint_baseline=adjoint_baseline.replace(a,b,1);old_adjoint_baseline=old_adjoint_baseline.replace(a,b,1)
  need(pin(old_adjoint_baseline)==projection["adjoint_baseline"]==old_am["runtime"],"original adjoint baseline")
  adjusted_adjoint=copy.deepcopy(A);adjusted_adjoint["parent_runtime"]=pin(adjoint_baseline);adjoint_raw=enc(adjusted_adjoint)
  reconstructed=adjoint_baseline
  for row in adjusted_adjoint["functions"].values():reconstructed=reconstructed.replace(row["before"]["text"].encode(),row["after"]["text"].encode(),1)
  need(reconstructed==final_runtime,"adjoint projected baseline reconstructs entire final runtime")
  AM=module("_cfg_repair_original_adjoint",here/"ADJOINT_MODEL.py",cfg["files"]["ADJOINT_MODEL.py"])
  am=AM.verify(adjoint_baseline,adjoint_raw,fixed["READ_MODEL.multi.py"])
  need(am["status"]==old_am["status"]=="PASS_ISOLATED_COMPLEX_VIEW_ADJOINT_SOURCE_MODEL"and am["total_controls"]==1115 and am["legacy_complete_trace_matches"]==745,"original complete adjoint model")
  comparable=copy.deepcopy(am);comparable["runtime"]=old_am["runtime"];comparable["spec"]=old_am["spec"]
  need(comparable==old_am,"entire original adjoint numeric/trace/mutation outputs identical")
  for name,row in am["primitives"].items():need(np["definitions"][name]==row["whole_utf8"].encode(),"all actual adjoint primitive bodies")
  model_proof=zwrite("COMPLETE_UNCHANGED_MODELS.json.zlib",dict(owner=om,adjoint=am,original_models=pin(model_raw),owner_effective_spec=write(out/"MODEL_OWNER_EFFECTIVE_SPEC.json",owner_raw),adjoint_effective_spec=write(out/"MODEL_ADJOINT_EFFECTIVE_SPEC.json",adjoint_raw),owner_source_identity_projections=identity_projections,owner_integer_key_serialization_projections=serialization_projections,whole_owner_results_identical_after_exact_identity_and_key_projection=True,whole_adjoint_results_identical_after_explicit_identity_projection=True,all_reachable_bytes_identical=True,all_executed_helpers_bound_to_final_runtime=True,old_native_qualification_transferred=False))
  index=dict(schema="r47.complex-leaf-unreachable-block-repair.static-source-index.v1",status=STATUS,**{k:np[k]for k in("functions","blocks","instructions")},external_calls=external,unit_count=64,limits=M.LIMITS,parent_index=dict(path=str(ip),**PARENT),actual_source=True,actual_cold=None,actual_native=None,**endpoints)
  inverse=dict(schema="r47.complex-leaf-cfg-repair.complete110-inverse.v1",before_index=I,after_index=index,groups={},whole_forward_inverse=True,repair_spec=pin(fixed["SPEC.json"]),deleted_block_equivalence=equivalence)
  for group,directory,count in U.GROUPS:
   inverse["groups"][group]={}
   for name,b in before[group].items():
    a=after[group][name];restored=a
    if group=="source82":
     if name in(RP,owner):need(restored.count(new)==1,"one complete function inverse");restored=restored.replace(new,old,1)
     elif name==MP:restored=enc(back_m)
    need(restored==b,"complete110 exact inverse")
    inverse["groups"][group][name]=dict(before=pin(b),after=pin(a),before_utf8=b.decode(),after_utf8=a.decode())
  changed={name for name in before["source82"]if before["source82"][name]!=after["source82"][name]};need(changed=={RP,MP,owner},"exactly runtime/manifest/one owner changed")
  iv=zwrite("COMPLETE_SOURCE82_CLIENT28_INVERSE.json.zlib",inverse)
  cf=zwrite("COMPLETE_NATIVE_CFG_REACHABILITY.json.zlib",dict(parent=parent_cfg,candidate=candidate_cfg))
  ep=write(out/"COMPLETE_DEAD_BLOCK_EQUIVALENCE.json",dict(relation=equivalence,controls=negative,source_contract=pin(fixed["COMPILER_CONTRACT.json"])))
  up=write(out/"ORIGINAL64_ABI_AND_DAG_PROOF.json",dict(units=rows,before=parent_summary,after=summary,limits=M.LIMITS,all_imports_exports_ABIs_and_DAG_unchanged=True))
  sp=zwrite("ORIGINAL_NATIVE_SSA_ALL_FUNCTIONS.json.zlib",dict(parent=ps,candidate=ns));dp=zwrite("COMPLETE_DECLARATION_UNIQUENESS.json.zlib",declarations)
  for group,directory,count in U.GROUPS:
   for name,row in endpoints[group].items():need(read(row["path"])==after[group][name],"all110 final readback")
  for path,b in inputs.items():need(read(path)==b,"all fixed inputs unchanged")
  need(not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"no Torch import")
  ix=write(out/"STATIC_SOURCE_INDEX.json",index)
  R.update(status=STATUS,source_index=ix,assembly=str(candidate),full_source_inverse=iv,unit_proof=up,native_ssa_proof=sp,declaration_uniqueness_proof=dp,cfg_proof=cf,equivalence_proof=ep,model_proof=model_proof,repair_spec=pin(fixed["SPEC.json"]),
   all64_original14_passed=True,all_functions_and64_native_ssa_passed=True,all_declarations_unique=True,all4459_and4487_CFGs_reachable=True,original_native_ssa_limit=2047,complete82_forward_inverse=True,complete28_forward_inverse=True,all28_clients_unchanged=True,complete_original_models_replayed=True,complete_model_results_equal_except_explicit_source_identity=True,contextual_end_identifiers_unchanged=True,
   changed_functions=[target],unchanged_function_count=4458,changed_files=sorted(changed),changed_owners=[owner],counts_before={k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")},counts_after={k:index[k]for k in("functions","blocks","instructions","external_calls","unit_count")},parent_index=dict(path=str(ip),**PARENT),limits=M.LIMITS,all_inputs={path:pin(b)for path,b in inputs.items()},all_inputs_unchanged=True,parent_SOURCE_pass_preserved=True,parent_cold_failure_not_overwritten=True)
 except BaseException as e:R.update(status="FAIL_COMPLEX_LEAF_UNREACHABLE_BLOCK_REPAIR_SOURCE_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();rp=write(out/"REPORT.json",R)
  hp=write(out/"HANDOFF.json",dict(schema="r47.complex-leaf-cfg-repair.source-handoff.v1",status=R["status"],report=rp,**{key:R.get(key)for key in("source_index","assembly","full_source_inverse","unit_proof","native_ssa_proof","declaration_uniqueness_proof","cfg_proof","equivalence_proof","model_proof","repair_spec","counts_before","counts_after","changed_functions")},actual_cold=None,actual_native=None,full_SOURCE_admission=None))
  print(json.dumps(dict(status=R["status"],handoff=hp,report=rp),sort_keys=True),flush=True)
 return 0 if R["status"]==STATUS else 1
if __name__=="__main__":raise SystemExit(main())
