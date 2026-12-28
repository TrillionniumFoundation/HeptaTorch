"""Compose real224, high120 and the published narrow complex increment over0aac.
Three dependency-respecting110 orders/inverses preserve the root release,
original344 population and original64/14. Source-only; no native execution.
"""
import argparse,ast,copy,hashlib,json,pathlib,re,sys,time,traceback,types,zlib,concurrent.futures
P=pathlib.Path
PARENT={"bytes":36965,"sha256":"0aac865e408dde80301878c9be97fefab128288d3b78c9fc2514208161855d3b"}
COMMON={"bytes":24886,"sha256":"e1392c237a7cd42d98fa8ab545dc222e023a2008d8f268b36b5dedf38e1a8a98"}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
RP="tools/current_runtime/source/runtime.hepta";MP="tools/current_runtime/source/manifest.json";BP="tools/current_runtime/build.py";PREFIX="tools/current_runtime/source"
STATUS="PASS_REAL224_HIGH120_COMPLEX_0AAC_THREE_ORDER_SOURCE_ONLY"
RX=re.compile(rb"^fn (\w+)\([^\n]*\) -> [^\n]* entry\([^\n]*\)\n[\s\S]*?^end\n",re.M)
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--base-assembly",type=P,required=True);ap.add_argument("--base-index",type=P,required=True);ap.add_argument("--output",type=P,required=True);ap.add_argument("--input-map",type=P);a=ap.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize):raise ValueError("isolated Python required")
 here=P(__file__).absolute().parent;base=a.base_assembly.absolute();ip=a.base_index.absolute();out=a.output.absolute()
 raw=(here/"COMMON_SOURCE.original.py").read_bytes()
 if len(raw)!=COMMON["bytes"]or hashlib.sha256(raw).hexdigest()!=COMMON["sha256"]:raise ValueError("fixed complete common")
 U=types.ModuleType("_real344_original_common");U.__file__=str(here/"COMMON_SOURCE.original.py");sys.modules[U.__name__]=U;exec(compile(raw,U.__file__,"exec"),U.__dict__)
 need,pin,ident,enc,parse,relative,read,write=U.need,U.pin,U.ident,U.enc,U.parse,U.relative,U.read,U.write
 need(base.is_dir()and not any(p.is_symlink()for p in(base,*base.parents)),"ordinary base")
 need(not out.exists()and out!=base and base not in out.parents and out not in base.parents and here not in out.parents,"new separate output");out.mkdir(parents=True)
 inputs={};R=dict(schema="r47.real344.complex.three-order-source-report.v4",status="STARTING",started_time_ns=time.time_ns(),source_only=True,compiler_executed=False,native_executed=False,Torch_executed=False,actual_cold=None,actual_native=None)
 def bind(path,expected=None):
  path=P(path);b=read(path)
  if expected is not None:need(pin(b)==ident(expected),"whole input "+str(path))
  need(str(path)not in inputs or inputs[str(path)]==b,"stable input");inputs[str(path)]=b;return b
 def module(name,path,expected=None):
  b=bind(path,expected);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(b,m.__file__,"exec"),m.__dict__);return m
 def packed(name,value):
  b=enc(value);z=zlib.compress(b,9);need(zlib.decompress(z)==b,"lossless proof");return dict(codec="zlib",file=write(out/name,z),decoded=pin(b))
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("source-only excludes process/network")
 phase_start=time.monotonic();cpu_start=time.process_time();phases=[]
 def phase(name):
  row=dict(phase=name,elapsed_seconds=time.monotonic()-phase_start,cpu_seconds=time.process_time()-cpu_start);phases.append(row);print("SOURCE_PHASE="+json.dumps(row,sort_keys=True),flush=True)
 sys.addaudithook(audit)
 try:
  phase("start")
  bind(P(__file__).absolute());cfg=parse(bind(here/"INPUTS.json"));need(cfg["parent_index"]==PARENT,"fixed parent")
  fixed={n:bind(here/relative(n),p)for n,p in cfg["files"].items()}
  def control(name,n):return module(name,here/relative(n),cfg["files"][n])
  I=parse(bind(ip,PARENT));need(I==parse(fixed["PARENT_SOURCE_INDEX.json"])and I["unit_count"]==64 and len(I["limits"])==14,"whole0aac/64/14")
  before={}
  for g,d,count in U.GROUPS:
   root=base/d;need(len(I[g])==count and {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(I[g]),"exact110 membership")
   before[g]={n:bind(root/relative(n),p)for n,p in I[g].items()}
  M=module("_real344_builder",base/"source82"/BP,BUILDER);need(M.LIMITS==I["limits"],"all14 exact")
  def rd(p,digest=None):
   b=bind(p)
   if digest is not None:need(pin(b)["sha256"]==digest,"manifest digest")
   return b
  mf=parse(before["source82"][MP]);runtime,units,summary=M.check_sources(mf,base/"source82"/PREFIX,rd);old=M.parse_source(runtime)
  need(runtime==before["source82"][RP]and old["functions"]==4456 and len(units)==64,"whole0aac4456/64")
  need({k:old[k]for k in("functions","blocks","instructions")}=={k:I[k]for k in("functions","blocks","instructions")},"parent measured counts")
  phase("parent110_original64_bound")
  L=parse(fixed["LOW224_SPEC.json"]);H=parse(fixed["HIGH120_SPEC.json"]);S=parse(fixed["COMPOSITION_SPEC.json"]);Release=parse(fixed["RELEASE_SPEC.json"]);C=parse(fixed["COMPLEX_PROFILE_HIGH.json"]);CS=parse(fixed["complex_original/PATCH_SPEC.json"])
  CT=control("_real344_exact_complex_transform","complex_original/TRANSFORM.py");complex_structure=CT.verify(CS)
  need(C["profile"]=="high"and not C["new_functions"]and not C["import_additions"],"strict HIGH196 complex profile")
  for family in("cast","audit"):
   name=CS[family]["name"];row=C["functions"][name]
   need(row["family"]==family and CT.transform_function(row["before"]["text"].encode(),CS,family,profile="high")==row["after"]["text"].encode(),"complete complex profile endpoints")
  need(ident(S["parent_source_index"])==PARENT and pin(runtime)==ident(S["parent_runtime"]),"composition parent")
  need(len(L["functions"])==2 and len(H["functions"])==3 and set(L["functions"])&set(H["functions"])=={"normalization_cast_real_gradient_layout_r47_v1"},"one intersection")
  need(not L["new_functions"]and not H["new_functions"]and not L["import_additions"]and not H["import_additions"]and not H["client_changes"],"no helper/import/client extension")
  for n in("LOW224_SPEC.json","HIGH120_SPEC.json","RELEASE_SPEC.json","COMPLEX_PROFILE_HIGH.json"):need(pin(fixed[n])==S["components"][n],"frozen component")
  need(pin(fixed["complex_original/PATCH_SPEC.json"])==S["components"]["COMPLEX_SPEC.original.json"],"whole original complex spec")
  release_name="unifiedhalf2876_previous_tensor_row_release";release=Release["functions"][release_name]["after"]["text"].encode()
  need(old["definitions"][release_name]==release and pin(release)==ident(S["root_release"]),"exact root release")
  owners={PREFIX+"/"+e["path"]:(e,b,u)for e,b,u in units};changed_names=set(L["functions"])|set(H["functions"])|set(C["functions"])
  need(changed_names==set(S["functions"])and len(changed_names)==5 and release_name not in changed_names,"only five names")
  for n,r in S["functions"].items():
   need(old["definitions"][n]==r["before"]["text"].encode()and owners[r["owner"]][2]["definitions"][n]==old["definitions"][n],"whole preimage/owner")
   need(pin(old["definitions"][n])==ident(r["before"])and pin(r["after"]["text"].encode())==ident(r["after"]),"whole endpoints")
  def change_text(text,rows,reverse=False):
   for e in(reversed(rows)if reverse else rows):
    a,b=(e["after"],e["before"])if reverse else(e["before"],e["after"]);need(text.count(a)==1,"one exact edit");text=text.replace(a,b,1)
   return text
  def transform(groups,component,reverse=False):
   result={g:dict(v)for g,v in groups.items()};fs={m[1].decode():m[0]for m in RX.finditer(result["source82"][RP])}
   for n,r in component["functions"].items():
    x=fs[n];y=change_text(x.decode(),r["exact_edits"],reverse).encode();owner=S["functions"][n]["owner"]
    need(x.splitlines()[0]==y.splitlines()[0],"function ABI/entry unchanged")
    if component is C:need(CT.transform_function(x,CS,r["family"],profile="high",reverse=reverse)==y,"original complex whole-body transform")
    for path in(RP,owner):need(result["source82"][path].count(x)==1,"one entire current body");result["source82"][path]=result["source82"][path].replace(x,y,1)
   return result
  components={"low224":L,"high120":H,"complex":C};orders=[["low224","high120","complex"],["low224","complex","high120"],["high120","low224","complex"]];results=[];order_records=[]
  for order in orders:
   state={g:dict(v)for g,v in before.items()};steps=[]
   for name in order:
    prior=state;state=transform(state,components[name]);steps.append(dict(component=name,before_runtime=pin(prior["source82"][RP]),after_runtime=pin(state["source82"][RP])))
   final=state;back=state
   for name in reversed(order):back=transform(back,components[name],True)
   need(back==before,"all110 inverse "+"/".join(order));results.append(final);order_records.append(dict(order=order,steps=steps,all110_before={g:{n:pin(b)for n,b in rows.items()}for g,rows in before.items()},all110_after={g:{n:pin(b)for n,b in rows.items()}for g,rows in final.items()},all110_inverse=True))
  need(results[0]==results[1]==results[2],"all three orders all110 byte equal");after=results[0];nr=after["source82"][RP];new=M.parse_source(nr)
  phase("three_complete110_orders_and_inverses")
  need(new["signatures"]==old["signatures"]and set(new["definitions"])==set(old["definitions"]),"4456 ABI/ownership unchanged")
  for n,b in old["definitions"].items():need(new["definitions"][n]==(S["functions"][n]["after"]["text"].encode()if n in changed_names else b),"every complete function endpoint")
  need(new["definitions"][release_name]==release,"release unchanged")
  need(new["functions"]==I["functions"]and new["blocks"]==I["blocks"]+2 and new["instructions"]==I["instructions"]+63,"exact63 instructions/two blocks")
  changed_units={p for p in owners if after["source82"][p]!=before["source82"][p]};need(changed_units=={r["owner"]for r in S["functions"].values()}and len(changed_units)==5,"five complete owners")
  manifest=copy.deepcopy(mf);need("expected_native_sha256"not in manifest,"no inherited image");manifest["name"]="current99_real344_complex_low_high_cast_r47_v2";manifest["runtime"].update(sha256=pin(nr)["sha256"],**{k:new[k]for k in("functions","blocks","instructions")})
  for e in manifest["units"]:
   path=PREFIX+"/"+e["path"]
   if path in changed_units:need(e["name"]not in M.SUPPORT and "expected_object_sha256"not in e,"support/object boundary");e["sha256"]=pin(after["source82"][path])["sha256"]
  after["source82"][MP]=enc(manifest);candidate=out/"candidate";endpoints={}
  write_jobs=[]
  for g,d,count in U.GROUPS:
   endpoints[g]={}
   for n,b in after[g].items():
    if g!="source82":ast.parse(b,n);need(b==before[g][n],"all28 byte exact")
    write_jobs.append((g,n,candidate/d/relative(n),b))
  need(len(write_jobs)==110 and len({str(row[2])for row in write_jobs})==110,"110 disjoint original output paths")
  phase("candidate110_durable_write_begin")
  # Independent fresh paths only; unchanged write includes fsync/full readback.
  # All four workers remain inside this same180s/2GiB process and cgroup.
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   pending=[pool.submit(write,path,b)for g,n,path,b in write_jobs]
   for(g,n,path,b),future in zip(write_jobs,pending):endpoints[g][n]=future.result()
  need(all(future.done()for future in pending),"all110 original writes completed")
  phase("candidate110_durable_write_and_readback")
  nr,nu,ns=M.check_sources(manifest,candidate/"source82"/PREFIX,rd);need(nr==after["source82"][RP]and len(nu)==64,"original candidate64/14")
  need(ns["module_dependencies"]==summary["module_dependencies"],"full module DAG unchanged")
  unit_proof=[];external=0;old_external=0
  for(oe,ob,op),(ne,nb,np)in zip(units,nu):
   need(oe["name"]==ne["name"]and oe["path"]==ne["path"],"original64 order")
   need(op["imports"]==np["imports"]and op["exports"]==np["exports"]and op["signatures"]==np["signatures"]and set(op["definitions"])==set(np["definitions"]),"all64 ABI/export/import/ownership")
   path=PREFIX+"/"+oe["path"];need(path in changed_units or nb==ob,"other59 units byte exact")
   ec=sum(c.decode()in np["imports"]for c in M.CALL.findall(nb));oc=sum(c.decode()in op["imports"]for c in M.CALL.findall(ob));external+=ec;old_external+=oc
   unit_proof.append(dict(name=oe["name"],path=path,before=pin(ob),after=pin(nb),counts_before={k:op[k]for k in("functions","blocks","instructions")},counts_after={k:np[k]for k in("functions","blocks","instructions")},imports=sorted(op["imports"]),exports=op["exports"],signature_count=len(op["signatures"]),external_calls_before=oc,external_calls_after=ec))
  need(old_external==I["external_calls"]and external==old_external+4,"exact four external calls")
  SG=control("_real344_native_ssa","NATIVE_SSA_CAPACITY_GUARD.py");DG=control("_real344_unique_ssa","SSA_DECLARATION_UNIQUENESS.py")
  ss=SG.verify(M,nr,nu,fixed["SSA_CHECK.original.py"],fixed["SSA_PROFILE.json"]);declarations=DG.scan(M,nr,nu);negative=DG.negative_controls()
  need(ss["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and ss["maximum_highest_slot"]<=2047 and declarations["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS","full SSA/uniqueness")
  V=control("_real344_exact_high_spec","HIGH120_VERIFY.original.py");structural=V.check_spec(H);need(structural["added_instructions"]==24 and structural["added_blocks"]==0 and structural["added_calls"]==0,"original high verifier")
  phase("candidate_original64_DAG_ABI_SSA_complete")
  Model=control("_real344_model_composition","MODEL_COMPOSITION.py");relocations={}if a.input_map is None else parse(bind(a.input_map))
  need(set(relocations)<=set(cfg["model_inputs"])and not set(relocations)&{"base22c_raw","spec_raw"},"explicit auxiliary relocations")
  high_args={}
  for key,p in cfg["model_inputs"].items():
   if key=="base22c_raw":high_args[key]=runtime;need(pin(runtime)==ident(p),"explicit model base0aac pin")
   elif key=="spec_raw":high_args[key]=fixed["HIGH120_SPEC.json"];need(pin(high_args[key])==ident(p),"exact high spec")
   else:high_args[key]=bind(P(relocations.get(key,p["path"])),p)
  population=bind(P(cfg["population"]["path"]),cfg["population"]);reference=bind(P(cfg["reference"]["path"]),cfg["reference"])
  bounded=Model.verify(runtime,nr,fixed["COMPOSITION_SPEC.json"],fixed["LOW224_SPEC.json"],fixed["HIGH120_SPEC.json"],fixed["LOW224_MODEL.original.py"],fixed["HIGH120_MODEL.original.py"],population,reference,fixed["ORIGINAL344_CENSUS.json"],high_args,fixed["complex_original/PATCH_SPEC.json"],fixed["complex_original/TRANSFORM.py"])
  need(bounded["status"]=="PASS_EXACT344_IDENTITIES_AND_SEPARATE_LOW_HIGH_BOUNDED_MODELS"and bounded["case_count"]==344 and bounded["low224_dispatch_case_count"]==224 and bounded["high120_backward_count"]==360,"exact344/scoped models")
  need(set(bounded["source_bindings"])==set(new["definitions"])and all(bounded["source_bindings"][n]["after"]==pin(b)for n,b in new["definitions"].items()),"all4456 actual model bindings")
  phase("complete344_and_original_low_high_models")
  CModel=control("_real344_original_complex_model","complex_original/MODEL.py");saved_argv=sys.argv
  try:
   sys.argv=[CModel.__file__,"--output",str(out/"complex-model")];need(CModel.main()==0,"complete original complex selector models")
  finally:sys.argv=saved_argv
  complex_model=parse(read(out/"complex-model"/"REPORT.json"))
  need(complex_model["status"]=="PASS_EXACT_DISPATCH_AND_AUDIT_SELECTOR_MODEL_ONLY"and complex_model["dispatch"]["states"]==29800 and complex_model["audit_states"]==13644,"exact original complex bounded populations")
  for k in("dispatch_complete","audit_complete"):
   p=complex_model[k];b=read(p["path"]);need(pin(b)==ident(p)and pin(zlib.decompress(b))==ident(p["decoded"]),"complete complex model archive")
  for family in("cast","audit"):
   name=CS[family]["name"];row=CS[family]["after"]if family=="cast"else CS[family]["corners"]["combined"]
   need(new["definitions"][name]==row["text"].encode(),"all original complex model postimages are actual final bodies")
  phase("complete_original_complex_models")
  reverse_rows=[]
  for order in orders:
   restored={g:dict(v)for g,v in after.items()}
   for name in reversed(order):restored=transform(restored,components[name],True)
   rm=copy.deepcopy(manifest);rm["name"]=mf["name"];rm["runtime"]=copy.deepcopy(mf["runtime"])
   for a0,b0 in zip(rm["units"],mf["units"]):need({k:v for k,v in a0.items()if k!="sha256"}=={k:v for k,v in b0.items()if k!="sha256"},"manifest only hashes");a0["sha256"]=b0["sha256"]
   restored["source82"][MP]=enc(rm);need(restored==before,"final110 inverse "+"/".join(order));reverse_rows.append(dict(order=order,whole110_inverse=True,manifest_inverse=pin(restored["source82"][MP])))
  index=dict(schema="r47.real344.low-high-complex.static-source-index.v1",status=STATUS,parent_index=dict(path=str(ip),**PARENT),unit_count=64,limits=M.LIMITS,**{k:new[k]for k in("functions","blocks","instructions")},external_calls=external,actual_source=True,actual_cold=None,actual_native=None,**endpoints)
  iv=packed("COMPLETE_SOURCE82_CLIENT28_TWO_ORDER_INVERSE.json.zlib",dict(schema="r47.real344.three-order-complete110-inverse.v1",before_index=I,after_index=index,orders=order_records,final_inverses=reverse_rows,groups={g:{n:dict(before=pin(b),after=pin(after[g][n]),before_utf8=b.decode(),after_utf8=after[g][n].decode())for n,b in rows.items()}for g,rows in before.items()},all110_three_orders_equal=True,all110_three_inverses_equal=True))
  model_proof=packed("COMPLETE344_SCOPED_SOURCE_MODELS.json.zlib",bounded);sp=packed("ORIGINAL_SSA_AND_UNIQUENESS.json.zlib",dict(ssa=ss,declarations=declarations,negative_controls=negative))
  up=write(out/"ORIGINAL64_ABI_DAG.json",dict(units=unit_proof,module_dependencies=ns["module_dependencies"],limits=M.LIMITS))
  complex_proof=write(out/"COMPLEX_ORIGINAL_MODEL_BINDINGS.json",dict(structural=complex_structure,model=complex_model,actual_complete_postimages=bounded["complex_source_bindings"],numeric_conversion_executed=False,actual_original302_cases_executed=0))
  composition_proof=write(out/"EXACT_COMPONENT_COMPOSITION_PROOF.json",dict(spec=pin(fixed["COMPOSITION_SPEC.json"]),whole_component_pins={n:pin(fixed[n])for n in("LOW224_SPEC.json","HIGH120_SPEC.json","RELEASE_SPEC.json","COMPLEX_PROFILE_HIGH.json","complex_original/PATCH_SPEC.json")},three_orders=orders,full110_inverse=iv,root_release=pin(release),high120_structural=structural,complex_structure=complex_structure,all28_clients_unchanged=True))
  for g,d,count in U.GROUPS:
   for n,p in endpoints[g].items():need(read(p["path"])==after[g][n],"all110 readback")
  for p,b in inputs.items():need(read(p)==b,"all inputs unchanged")
  need(not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"no Torch")
  phase("complete_proofs_written_and_inputs_rechecked")
  ix=write(out/"STATIC_SOURCE_INDEX.json",index)
  R.update(status=STATUS,source_index=ix,assembly=str(candidate),counts_before={k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")},counts_after={k:index[k]for k in("functions","blocks","instructions","external_calls","unit_count")},changed_functions=sorted(changed_names),changed_units=sorted(changed_units),changed_clients=[],all28_clients_unchanged=True,durable_output_write=dict(workers=4,files=110,original_writer_unchanged=True,per_file_fsync=True,per_file_full_readback=True,all_writes_inside_same_bounded_unit=True),root_release_unchanged=pin(release),all_original64_14_passed=True,all_original_DAG_ABI_unchanged=True,all110_three_orders_equal=True,all110_three_inverses_equal=True,full_source_inverse=iv,bounded_models=model_proof,complex_model=complex_proof,all64_abi_dag=up,all_ssa_declarations=sp,composition_proof=composition_proof,original344_cases=344,low224_dispatch_cases=224,low224_numerical_qualification=None,high120_backward_model_count=360,high120_model_controls=4733,whole344_numerical_qualification=None,all_inputs={p:pin(b)for p,b in inputs.items()},old_native_qualification_transferred=False)
 except BaseException as e:R.update(status="FAIL_REAL344_COMPLEX_THREE_ORDER_SOURCE_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["source_phase_timings"]=phases;R["finished_time_ns"]=time.time_ns();rp=write(out/"REPORT.json",R);hp=write(out/"HANDOFF.json",dict(status=R["status"],report=rp,source_index=R.get("source_index"),assembly=R.get("assembly"),counts_after=R.get("counts_after"),full_source_inverse=R.get("full_source_inverse"),bounded_models=R.get("bounded_models"),complex_model=R.get("complex_model"),all64_abi_dag=R.get("all64_abi_dag"),all_ssa_declarations=R.get("all_ssa_declarations"),composition_proof=R.get("composition_proof"),root_release_unchanged=R.get("root_release_unchanged"),actual_cold=None,actual_native=None));print(json.dumps(dict(status=R["status"],handoff=hp,error=R.get("error")),sort_keys=True),flush=True)
 return 0 if R["status"]==STATUS else 1
if __name__=="__main__":raise SystemExit(main())
