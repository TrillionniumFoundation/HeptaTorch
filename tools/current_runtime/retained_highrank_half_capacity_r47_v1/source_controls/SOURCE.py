"""Compose exact41fa retained93, complete high196 and the selected267 block relations.
This is a source-only materializer. The original64-unit/14-limit builder,
native SSA bound, both feature models, and complete110 inverse are retained.
"""
import argparse,ast,copy,hashlib,itertools,json,pathlib,sys,time,traceback,types,zlib
P=pathlib.Path
PARENT={"bytes":38745,"sha256":"41fabec959d6eb9a622b35895c9927d1c51a04d32f29ca171c6b5a9e8bb17ee0"}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
COMMON={"bytes":24886,"sha256":"e1392c237a7cd42d98fa8ab545dc222e023a2008d8f268b36b5dedf38e1a8a98"}
FIXED_INPUTS={"bytes":8943,"sha256":"61facf7662458c1d39ba1f383e67c25964b149270171188ebfdf5e1b03f71548"}
STATUS="PASS_COMPOSED_RETAINED93_HIGH196_SELECTED267_SOURCE_ONLY"
RP="tools/current_runtime/source/runtime.hepta";MP="tools/current_runtime/source/manifest.json"
BP="tools/current_runtime/build.py";PREFIX="tools/current_runtime/source"
ORIGINS=("retained93","high196","capacity267")
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("--base-assembly",type=P,required=True);ap.add_argument("--base-index",type=P,required=True);ap.add_argument("--output",type=P,required=True);a=ap.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize):raise ValueError("isolated Python required")
 here=P(__file__).absolute().parent;base=a.base_assembly.absolute();ip=a.base_index.absolute();out=a.output.absolute()
 common=(here/"COMMON_SOURCE.original.py").read_bytes()
 if len(common)!=COMMON["bytes"]or hashlib.sha256(common).hexdigest()!=COMMON["sha256"]:raise ValueError("complete original common control")
 U=types.ModuleType("_combined267_original_utilities");U.__file__=str(here/"COMMON_SOURCE.original.py");sys.modules[U.__name__]=U;exec(compile(common,U.__file__,"exec"),U.__dict__)
 need,pin,ident,enc,parse,relative,read,write=U.need,U.pin,U.ident,U.enc,U.parse,U.relative,U.read,U.write
 need(base.is_dir()and not any(p.is_symlink()for p in(base,*base.parents)),"complete nonsymbolic base")
 need(not out.exists()and out!=base and base not in out.parents and out not in base.parents and here not in out.parents,"fresh separate output");out.mkdir(parents=True)
 R=dict(schema="r47.retained93-high196-selected267.source-report.v1",status="STARTING",started_time_ns=time.time_ns(),compiler_executed=False,native_executed=False,Torch_executed=False,actual_cold=None,actual_native=None,high196_native_qualification=None,retained93_native_qualification=None,full_SOURCE_admission=None,old_native_qualification_transferred=False)
 inputs={}
 def bind(path,expected=None):
  path=P(path);raw=read(path)
  if expected is not None:need(pin(raw)==ident(expected),"complete pinned input "+str(path))
  need(str(path)not in inputs or inputs[str(path)]==raw,"stable original input");inputs[str(path)]=raw;return raw
 def module(name,path,expected=None):
  raw=bind(path,expected);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
 def packed(name,value):
  raw=enc(value);z=zlib.compress(raw,9);need(zlib.decompress(z)==raw,"lossless complete proof")
  return dict(codec="zlib",file=write(out/name,z),decoded=pin(raw))
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("source-only composition forbids children and network")
 sys.addaudithook(audit)
 try:
  bind(P(__file__).absolute());bind(here/"COMMON_SOURCE.original.py",COMMON)
  cfg=parse(bind(here/"FIXED_INPUTS.json",FIXED_INPUTS))
  need(cfg["schema"]=="r47.retained93-high196-selected267.fixed-inputs.v1"and cfg["parent_index"]==PARENT,"frozen composition input contract")
  fixed={n:bind(here/relative(n),e)for n,e in cfg["files"].items()}
  def control(name,file):return module(name,here/relative(file),cfg["files"][file])
  I=parse(bind(ip,PARENT))
  need(I==parse(fixed["PARENT_SOURCE_INDEX.json"])and I["unit_count"]==64 and len(I["limits"])==14,"exact complete41fa/64/14 parent")
  before={}
  for group,directory,count in U.GROUPS:
   root=base/directory
   need(len(I[group])==count and {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(I[group]),"complete exact110 member set")
   before[group]={n:bind(root/relative(n),e)for n,e in I[group].items()}
  M=module("_combined267_original_builder",base/"source82"/BP,BUILDER)
  need(M.LIMITS==I["limits"],"all14 original limits")
  manifest=parse(before["source82"][MP]);need(enc(manifest)==before["source82"][MP],"complete canonical parent manifest")
  def oldread(path,digest=None):
   b=bind(path)
   if digest is not None:need(pin(b)["sha256"]==digest,"original manifest digest")
   return b
  runtime,units,oldsummary=M.check_sources(manifest,base/"source82"/PREFIX,oldread);oldp=M.parse_source(runtime)
  need(runtime==before["source82"][RP]and oldp["functions"]==4455 and len(units)==64,"complete4455/64 common parent")
  oldowners={PREFIX+"/"+e["path"]:(e,b,u)for e,b,u in units}
  X=control("_exact267_composition","EXACT_COMPOSE.py")
  RC=control("_retained93_component","RETAINED93_COMPONENT.py")
  RT=control("_retained93_transform","retained93/TRANSFORM.py");RV=control("_retained93_verifier","retained93/INDEPENDENT_VERIFY.py");RM=control("_retained93_model","retained93/MODEL.py")
  HC=control("_high196_component","HIGH196_COMPONENT.py")
  CC=control("_selected267_component","CAPACITY_COMPONENT.py")
  CB=control("_original_block_alpha","capacity/BLOCK_ALPHA.py");CT=control("_original_block_transform","capacity/BLOCK_TRANSFORM.py");CM=control("_original_block_controls","capacity/BLOCK_CONTROLS.py")
  rr,ri,rc=RC.prepare(U,M,runtime,units,fixed,RT,RV,RM)
  hr,helpers,hi,client_rows,hc=HC.prepare(U,M,runtime,units,before,fixed,control)
  need(all(r["origin"]=="high196"for r in hr),"all high196 rows explicitly identified")
  need(len(hr)==cfg["high196_function_count"] and len(helpers)==cfg["high196_new_function_count"],"complete frozen high196 function and helper population")
  feature_rows=rr+hr;cr,cp=CC.prepare(U,M,runtime,units,feature_rows,fixed,CB,CT,CM)
  rows=feature_rows+cr
  need(len(rr)==3 and len(cr)==267 and len(client_rows)==4,"fixed three retained functions, selected267 and four client files")
  expected_clients={(r["group"],r["path"])for r in cfg["high196_client_files"]}
  need(len(expected_clients)==4 and {(r["group"],r["path"])for r in client_rows}==expected_clients,"only fixed four client paths")
  merged,orders,_,owner_map=X.compose_rows(M,before["source82"],runtime,units,rows,helpers,ORIGINS)
  merged,helper_ops=X.append_helpers(M,merged,owner_map,helpers)
  import_plans={};import_origins={}
  for role,plans in(("high196",hi),("retained93",ri)):
   for owner,plan in plans.items():
    need(set(plan)=={"add","remove","replace"}and owner in oldowners,"whole explicit component import plan")
    target=import_plans.setdefault(owner,dict(add=[],remove=[],replace=[]))
    origins=import_origins.setdefault(owner,[])
    for kind in("add","remove","replace"):
     for item in plan[kind]:
      target[kind].append(copy.deepcopy(item));origins.append(dict(component=role,operation=kind,entry=item))
  # The import engine rejects duplicates, unlisted removals and conflicting
  # replacements. It never infers ABI additions from a permissive name scan.
  merged,import_ops=X.imports(M,merged,owner_map,import_plans,merged[RP])
  container_ops=helper_ops+import_ops
  after={g:dict(v)for g,v in before.items()};after["source82"]=merged
  clients,clientproof=X.clients({g:before[g]for g in("client14","canonical_client14")},client_rows)
  for g in clients:after[g]=clients[g]
  actual_changed_clients={(g,n)for g in clients for n in clients[g]if before[g][n]!=clients[g][n]}
  need(actual_changed_clients==expected_clients,"exact four actual client modifications; other24 remain byte-identical")
  newp=M.parse_source(after["source82"][RP]);fresh={r["name"]:r for r in helpers};replacements={r["name"]:r for r in rows}
  need(len(fresh)==len(helpers)and len(replacements)==len(rows)and set(newp["definitions"])==set(oldp["definitions"])|set(fresh),"complete exact function population")
  for n,b in oldp["definitions"].items():
   expected=replacements[n]["after"]["whole_utf8"].encode()if n in replacements else b
   need(newp["definitions"][n]==expected and newp["signatures"][n]==oldp["signatures"][n],"every original complete body and ABI")
  for n,r in fresh.items():need(newp["definitions"][n]==X.body(r),"every added complete helper")
  counts_delta={k:0 for k in("blocks","instructions")}
  for r in rows:
   a=X.body(r["before"]);b=X.body(r["after"])
   counts_delta["blocks"]+=sum(x.startswith(b"block ")for x in b.splitlines())-sum(x.startswith(b"block ")for x in a.splitlines())
   counts_delta["instructions"]+=b.count(b" = ")-a.count(b" = ")
  for r in helpers:
   b=X.body(r);counts_delta["blocks"]+=sum(x.startswith(b"block ")for x in b.splitlines());counts_delta["instructions"]+=b.count(b" = ")
  need(newp["functions"]==I["functions"]+len(helpers)and all(newp[k]==I[k]+v for k,v in counts_delta.items()),"whole component count arithmetic agrees with original parser")
  changed_units=sorted(p for p in oldowners if before["source82"][p]!=after["source82"][p])
  m=copy.deepcopy(manifest);need("expected_native_sha256"not in m,"no native qualification transfer")
  m["name"]="current97_retained93_high196_selected267_r47_v1"
  m["runtime"].update(sha256=pin(after["source82"][RP])["sha256"],**{k:newp[k]for k in("functions","blocks","instructions")})
  for e in m["units"]:
   p=PREFIX+"/"+e["path"]
   if p in changed_units:
    need(e["name"]not in M.SUPPORT and "expected_object_sha256"not in e,"fixed supports and no object transfer");e["sha256"]=pin(after["source82"][p])["sha256"]
  after["source82"][MP]=enc(m)
  endpoints={};candidate=out/"candidate"
  for group,directory,count in U.GROUPS:
   endpoints[group]={}
   for n,b in after[group].items():
    if group!="source82":ast.parse(b,n)
    endpoints[group][n]=write(candidate/directory/relative(n),b)
  def newread(path,digest=None):
   b=read(path)
   if digest is not None:need(pin(b)["sha256"]==digest,"combined manifest digest")
   return b
  nr,nu,summary=M.check_sources(m,candidate/"source82"/PREFIX,newread)
  need(nr==after["source82"][RP]and len(nu)==64,"complete final original64/14 source gate")
  unit_proof=[];external=0;old_external=0;allowners={}
  for e,b,u in nu:
   for n in u["exports"]:need(n not in allowners,"unique final exported provider");allowners[n]=e["name"]
  expected_dependencies={}
  def import_names(plan):
   additions={x if isinstance(x,str)else x["name"]for x in plan["add"]}
   removed=set(plan["remove"])
   for x in plan["replace"]:
    a=M.HEADER.fullmatch(x["before_utf8"].encode());b=M.HEADER.fullmatch(x["after_utf8"].encode())
    need(a is not None and b is not None,"complete declared import replacement")
    removed.add(a[1].decode());additions.add(b[1].decode())
   return additions,removed
  for(be,bb,bu),(ae,ab,au)in zip(units,nu):
   need(be["name"]==ae["name"]and be["path"]==ae["path"],"original64 exact unit order")
   p=PREFIX+"/"+be["path"];plan=import_plans.get(p,dict(add=[],remove=[],replace=[]));adds,removes=import_names(plan)
   newnames=[r["name"]for r in helpers if r["owner"]==p]
   need(set(au["imports"])==(set(bu["imports"])-removes)|adds,"exact explicit final import set")
   need(set(au["definitions"])==set(bu["definitions"])|set(newnames),"complete retained function ownership plus explicit helpers")
   need(au["exports"]==bu["exports"]+newnames,"original export order plus explicit helper exports")
   need(set(au["signatures"])==(set(bu["signatures"])-removes)|adds|set(newnames),"complete exact signature population")
   for n,sig in bu["signatures"].items():
    if n not in removes:need(au["signatures"][n]==sig,"all retained native ABIs")
   for n in adds|set(newnames):need(au["signatures"][n]==newp["signatures"][n],"exact new native ABIs")
   if p not in changed_units or be["name"]in M.SUPPORT:need(bb==ab,"all untouched units and support bodies exact")
   ec=sum(c.decode()in au["imports"]for c in M.CALL.findall(ab));oc=sum(c.decode()in bu["imports"]for c in M.CALL.findall(bb));external+=ec;old_external+=oc
   dependencies=sorted({allowners[n]for n in au["imports"]});need(be["name"]not in dependencies,"no self external dependency")
   expected_dependencies[be["name"]]=dependencies
   unit_proof.append(dict(name=be["name"],path=p,before=pin(bb),after=pin(ab),before_metrics={k:bu[k]for k in("functions","blocks","instructions")},after_metrics={k:au[k]for k in("functions","blocks","instructions")},signatures_before=len(bu["signatures"]),signatures_after=len(au["signatures"]),external_calls_before=oc,external_calls_after=ec,imports_before=sorted(bu["imports"]),imports_after=sorted(au["imports"]),exports_before=bu["exports"],exports_after=au["exports"],complete_headers_before={h[1].decode():h[0].decode("ascii")for h in M.HEADER.finditer(bb)},complete_headers_after={h[1].decode():h[0].decode("ascii")for h in M.HEADER.finditer(ab)},all_retained_ABIs_unchanged=True))
  need(old_external==I["external_calls"]and summary["module_dependencies"]==expected_dependencies,"original external call definition and exact complete DAG")
  final_units_by_path={PREFIX+"/"+e["path"]:u for e,b,u in nu}
  component_deltas={origin:dict(functions=0,blocks=0,instructions=0,external_calls=0)for origin in ORIGINS}
  for row in rows:
   origin=row["origin"];owner=row["owner"];a=X.body(row["before"]);b=X.body(row["after"])
   d=component_deltas[origin];d["blocks"]+=sum(t.startswith(b"block ")for t in b.splitlines())-sum(t.startswith(b"block ")for t in a.splitlines())
   d["instructions"]+=b.count(b" = ")-a.count(b" = ")
   d["external_calls"]+=sum(c.decode()in final_units_by_path[owner]["imports"]for c in M.CALL.findall(b))-sum(c.decode()in oldowners[owner][2]["imports"]for c in M.CALL.findall(a))
  for row in helpers:
   b=X.body(row);d=component_deltas["high196"];d["functions"]+=1;d["blocks"]+=sum(t.startswith(b"block ")for t in b.splitlines());d["instructions"]+=b.count(b" = ")
   d["external_calls"]+=sum(c.decode()in final_units_by_path[row["owner"]]["imports"]for c in M.CALL.findall(b))
  for key in("functions","blocks","instructions","external_calls"):
   current=external if key=="external_calls"else newp[key]
   need(sum(d[key]for d in component_deltas.values())==current-I[key],"exact original-parser component delta "+key)
  SG=control("_combined_original_ssa","NATIVE_SSA_CAPACITY_GUARD.py");DG=control("_combined_unique_declarations","SSA_DECLARATION_UNIQUENESS.py")
  parent_ssa=SG.verify(M,runtime,units,fixed["SSA_CHECK.original.py"],fixed["SSA_PROFILE.json"])
  final_ssa=SG.verify(M,nr,nu,fixed["SSA_CHECK.original.py"],fixed["SSA_PROFILE.json"])
  need(parent_ssa["status"]==final_ssa["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and final_ssa["maximum_highest_slot"]<=2047,"unchanged original SSA limit for all functions")
  declarations=DG.scan(M,nr,nu);need(declarations["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS","all complete declarations unique")
  need(declarations["aggregate_functions"]==newp["functions"]and declarations["unit_function_instances"]==sum(len(u["definitions"])for _,_,u in nu),"complete aggregate and64-unit declaration population")
  capacity_final=CC.bind_final(U,M,nr,feature_rows,cr,cp,CB,CT)
  retained_final=RC.bind_final(U,M,nr,rows,fixed,RV,RM,rc)
  high_final=HC.bind_final(U,M,nr,nu,after,rows,helpers,fixed,control,hc)
  need(high_final["status"]=="PASS_HIGH196_MODELS_AND_COMPLETE_FINAL_BODY_BINDINGS_ONLY","all fixed high196 controls bound to final source")
  # Invert header/export/suffix edits first, then every component order. The
  # common explicit header plan is identical for each of the six body orders.
  no_containers=X.inverse_container_ops(after["source82"],container_ops);no_containers[MP]=before["source82"][MP]
  need(no_containers==X.apply_rows(M,before["source82"],rows,ORIGINS),"complete explicit container reverse")
  six_proof=[]
  for order in itertools.permutations(ORIGINS):
   restored=X.apply_rows(M,no_containers,rows,tuple(reversed(order)),True)
   need(restored==before["source82"],"whole82 inverse for every component ordering")
   forward=X.apply_rows(M,before["source82"],rows,order)
   forward,op1=X.append_helpers(M,forward,owner_map,helpers);forward,op2=X.imports(M,forward,owner_map,import_plans,forward[RP])
   forward[MP]=enc(m)
   need(forward==after["source82"]and op1+op2==container_ops,"six complete82 orders with exact common ABI plan")
   six_proof.append(dict(order=list(order),complete82_forward_equal=True,complete82_inverse_equal=True,explicit_container_operations_equal=True))
  reverse_manifest=copy.deepcopy(m);reverse_manifest["name"]=manifest["name"];reverse_manifest["runtime"]=copy.deepcopy(manifest["runtime"])
  for new,old in zip(reverse_manifest["units"],manifest["units"]):
   need({k:v for k,v in new.items()if k!="sha256"}=={k:v for k,v in old.items()if k!="sha256"},"only allowed unit digest fields")
   new["sha256"]=old["sha256"]
  need(enc(reverse_manifest)==before["source82"][MP],"complete manifest inverse")
  crows={(r["group"],r["path"]):r for r in client_rows}
  for group in("client14","canonical_client14"):
   for n,b in after[group].items():
    r=crows.get((group,n))
    if r is None:need(b==before[group][n],"all other24 clients exact")
    else:need(b==X.body(r["after"])and X.body(r["before"])==before[group][n],"complete changed client endpoint inverse")
  index=dict(schema="r47.retained93-high196-selected267.static-source-index.v1",status=STATUS,parent_index=dict(path=str(ip),**PARENT),unit_count=64,limits=M.LIMITS,**{k:newp[k]for k in("functions","blocks","instructions")},external_calls=external,actual_source=True,actual_cold=None,actual_native=None,**endpoints)
  normalized=dict(schema="r47.retained93-high196-selected267.complete-composition.v1",parent_index=dict(path=str(ip),**PARENT),functions=rows,new_functions=helpers,imports=import_plans,import_component_origins=import_origins,client_files=client_rows,explicit_container_operations=container_ops,six_orders=six_proof,excluded_capacity=cp["excluded_functions"],original_capacity_function_count=272,selected_capacity_function_count=267)
  normalized_file=packed("COMPLETE_FUNCTIONS_CLIENTS_AND_COMPOSITION.json.zlib",normalized)
  inverse=dict(schema="r47.retained93-high196-selected267.complete110-inverse.v1",before_index=I,after_index=index,groups={g:{n:dict(before=pin(b),after=pin(after[g][n]),before_utf8=b.decode(),after_utf8=after[g][n].decode())for n,b in before[g].items()}for g in before},complete82_forward_inverse=True,complete28_forward_inverse=True,changed_client_files=[dict(group=g,path=n)for g,n in sorted(expected_clients)],unchanged_client_files=24,composition=normalized_file)
  iv=packed("COMPLETE_SOURCE82_CLIENT28_INVERSE.json.zlib",inverse)
  sf=packed("ORIGINAL_NATIVE_SSA_ALL_FUNCTIONS.json.zlib",dict(parent=parent_ssa,candidate=final_ssa))
  df=packed("COMPLETE_DECLARATION_UNIQUENESS.json.zlib",declarations)
  uf=write(out/"ORIGINAL64_ABI_AND_DAG_PROOF.json",dict(units=unit_proof,before_dependencies=oldsummary["module_dependencies"],after_dependencies=summary["module_dependencies"],expected_dependencies=expected_dependencies,limits=M.LIMITS))
  cf=packed("SELECTED267_COMPLETE_TYPED_BLOCK_RELATIONS.json.zlib",dict(original_and_selected=cp,final_binding=capacity_final))
  rf=packed("RETAINED93_FINAL_MODEL_SOURCE_BINDINGS.json.zlib",retained_final)
  hf=packed("HIGH196_FINAL_MODEL_SOURCE_BINDINGS.json.zlib",high_final)
  for group,directory,count in U.GROUPS:
   for n,e in endpoints[group].items():need(read(e["path"])==after[group][n],"all110 complete candidate readback")
  for path,raw in inputs.items():need(read(path)==raw,"all original parents and controls unchanged")
  need(not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"no Torch execution")
  ix=write(out/"STATIC_SOURCE_INDEX.json",index)
  R.update(status=STATUS,source_index=ix,assembly=str(candidate),parent_index=dict(path=str(ip),**PARENT),counts_before={k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")},counts_after={k:index[k]for k in("functions","blocks","instructions","external_calls","unit_count")},component_deltas=component_deltas,changed_functions=[r["name"]for r in rows],new_functions=[r["name"]for r in helpers],unchanged_original_functions=4455-len(rows),changed_units=changed_units,changed_client_files=[dict(group=g,path=n)for g,n in sorted(expected_clients)],unchanged_client_files=24,all28_clients_unchanged=False,complete82_forward_inverse=True,complete28_forward_inverse=True,original272_package_unchanged=True,selected_capacity_functions=267,excluded_capacity_functions=cp["excluded_functions"],full_source_inverse=iv,complete_composition=normalized_file,six_complete_source_orders=six_proof,original64_abi_dag=uf,original_ssa_proof=sf,declaration_uniqueness_proof=df,capacity_typed_relations=cf,retained93_model_bindings=rf,high196_model_bindings=hf,all64_original14_passed=True,all_functions_and64_native_ssa_passed=True,all_declarations_unique=True,original_native_ssa_limit=2047,native_ssa_counts=dict(parent_functions=parent_ssa["aggregate_functions"],candidate_functions=final_ssa["aggregate_functions"],parent_unit_instances=parent_ssa["unit_function_instances"],candidate_unit_instances=final_ssa["unit_function_instances"],parent_max=parent_ssa["maximum_highest_slot"],candidate_max=final_ssa["maximum_highest_slot"]),all_inputs={p:pin(raw)for p,raw in inputs.items()},all_inputs_unchanged=True,original196_population_changed=False,original318_population_changed=False,estimated_native_size=None)
 except BaseException as e:R.update(status="FAIL_COMPOSED_RETAINED93_HIGH196_SELECTED267_SOURCE_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();rp=write(out/"REPORT.json",R)
  hp=write(out/"HANDOFF.json",dict(schema="r47.retained93-high196-selected267.source-handoff.v1",status=R["status"],report=rp,source_index=R.get("source_index"),assembly=R.get("assembly"),counts_before=R.get("counts_before"),counts_after=R.get("counts_after"),full_source_inverse=R.get("full_source_inverse"),complete_composition=R.get("complete_composition"),original64_abi_dag=R.get("original64_abi_dag"),original_ssa_proof=R.get("original_ssa_proof"),declaration_uniqueness_proof=R.get("declaration_uniqueness_proof"),capacity_typed_relations=R.get("capacity_typed_relations"),retained93_model_bindings=R.get("retained93_model_bindings"),high196_model_bindings=R.get("high196_model_bindings"),actual_cold=None,actual_native=None,high196_native_qualification=None,retained93_native_qualification=None,full_SOURCE_admission=None))
  print(json.dumps(dict(status=R["status"],handoff=hp,report=rp,error=R.get("error")),sort_keys=True),flush=True)
 return 0 if R["status"]==STATUS else 1
if __name__=="__main__":raise SystemExit(main())
