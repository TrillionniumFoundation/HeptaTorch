"""Apply the frozen three-function retained-gradient delta to exact 41fa source."""
import argparse,ast,copy,hashlib,json,pathlib,sys,time,traceback,types,zlib
P=pathlib.Path
PARENT={"bytes":38745,"sha256":"41fabec959d6eb9a622b35895c9927d1c51a04d32f29ca171c6b5a9e8bb17ee0"}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
COMMON={"bytes":24886,"sha256":"e1392c237a7cd42d98fa8ab545dc222e023a2008d8f268b36b5dedf38e1a8a98"}
RP="tools/current_runtime/source/runtime.hepta";MP="tools/current_runtime/source/manifest.json";BP="tools/current_runtime/build.py";PREFIX="tools/current_runtime/source"
STATUS="PASS_COMPLEX_TOCOPY_RETAINED_GRADIENT_SOURCE_ONLY"
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--base-assembly",type=P,required=True);ap.add_argument("--base-index",type=P,required=True);ap.add_argument("--output",type=P,required=True);a=ap.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize):raise ValueError("isolated Python")
 here=P(__file__).absolute().parent;base=a.base_assembly.absolute();ip=a.base_index.absolute();out=a.output.absolute()
 raw=(here/"COMMON_SOURCE.original.py").read_bytes()
 if len(raw)!=COMMON["bytes"]or hashlib.sha256(raw).hexdigest()!=COMMON["sha256"]:raise ValueError("fixed common input")
 U=types.ModuleType("_retained93_common");U.__file__=str(here/"COMMON_SOURCE.original.py");sys.modules[U.__name__]=U;exec(compile(raw,U.__file__,"exec"),U.__dict__)
 need,pin,ident,enc,parse,relative,read,write=U.need,U.pin,U.ident,U.enc,U.parse,U.relative,U.read,U.write
 need(base.is_dir()and not out.exists()and out!=base and base not in out.parents and out not in base.parents and here not in out.parents,"fresh separate output");out.mkdir(parents=True)
 R=dict(schema="r47.retained93.source-report.v1",status="STARTING",started_time_ns=time.time_ns(),compiler_executed=False,native_executed=False,Torch_executed=False,actual_cold=None,actual_native=None,full_SOURCE_admission=None,old_native_qualification_transferred=False);inputs={}
 def bind(path,expected=None):
  path=P(path);b=read(path)
  if expected is not None:need(pin(b)==ident(expected),"complete input "+str(path))
  need(str(path)not in inputs or inputs[str(path)]==b,"stable input");inputs[str(path)]=b;return b
 def module(name,path,expected=None):
  raw=bind(path,expected);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
 def zwrite(name,value):
  raw=enc(value);packed=zlib.compress(raw,9);need(zlib.decompress(packed)==raw,"complete lossless proof")
  return dict(codec="zlib",file=write(out/name,packed),decoded=pin(raw))
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("source gate forbids children and network")
 sys.addaudithook(audit)
 try:
  bind(P(__file__).absolute());bind(here/"COMMON_SOURCE.original.py",COMMON)
  cfg=parse(bind(here/"FIXED_INPUTS.json"));fixed={n:bind(here/relative(n),e)for n,e in cfg["files"].items()}
  I=parse(bind(ip,PARENT));need(I==parse(fixed["PARENT_SOURCE_INDEX.json"]),"exact complete41fa index")
  need(I["schema"]=="r47.composed-half-query-unique-ssa-source.v1"and I["unit_count"]==64 and len(I["limits"])==14,"original64/14")
  def control(name,file):return module(name,here/file,cfg["files"][file])
  T=control("_retained93_transform","TRANSFORM.py");V=control("_retained93_verify","INDEPENDENT_VERIFY.py");Model=control("_retained93_model","MODEL.py")
  D=control("_retained93_unique","SSA_DECLARATION_UNIQUENESS.py");SG=control("_retained93_ssa","NATIVE_SSA_CAPACITY_GUARD.py")
  S=parse(fixed["PATCH_SPEC.json"]);E=parse(fixed["SOURCE_EVIDENCE.json"]);MD=parse(fixed["PARENT_MODULE_METADATA.json"]);oldproof=parse(fixed["EXPECTED_SOURCE_PROOF.json"])
  need(ident(S["parent_source_index"])==ident(E["parent_source_index"])==ident(MD["parent_source_index"])==PARENT,"complete fixed proposal parent")
  names=[r["name"]for r in S["functions"]]
  need(names==["retained_enable","normalization_cast_assign_r46_v1","normalization_cast_add_into_r46_v1"]and len(S["owners"])==2 and len(S["owner_exact_edits"])==1,"exact frozen three functions")
  vproof=V.verify(S,E);mproof=Model.verify(S,E,fixed["FROZEN_INTERPRETER.py"])
  need(enc(vproof)==fixed["EXPECTED_INDEPENDENT_PROOF.json"]and enc(mproof)==fixed["EXPECTED_BOUNDED_MODEL.json"],"unchanged original model and independent proofs")
  before={}
  for group,directory,count in U.GROUPS:
   root=base/directory;need(len(I[group])==count and {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(I[group]),"original complete110")
   before[group]={n:bind(root/relative(n),e)for n,e in I[group].items()}
  M=module("_retained93_original_builder",base/"source82"/BP,BUILDER);need(M.LIMITS==I["limits"],"all14 unchanged")
  manifest=parse(before["source82"][MP]);need(enc(manifest)==before["source82"][MP],"canonical whole manifest")
  def old_read(path,digest=None):
   b=bind(path)
   if digest is not None:need(pin(b)["sha256"]==digest,"parent source digest")
   return b
  runtime,units,old_summary=M.check_sources(manifest,base/"source82"/PREFIX,old_read);oldp=M.parse_source(runtime)
  need(runtime==before["source82"][RP]and oldp["functions"]==4455 and len(units)==64,"complete4455/64")
  owner_units={PREFIX+"/"+e["path"]:(e,b,u)for e,b,u in units}
  need(set(MD["units"])==set(owner_units),"complete64 fixed metadata membership")
  for owner,row in MD["units"].items():need(pin(owner_units[owner][1])==ident(row["pin"]),"complete64 fixed source identity")
  for owner,row in E["owners"].items():need(before["source82"][owner]==row["whole_before"].encode()and pin(before["source82"][owner])==row["before"],"whole exact evidence owner")
  donor_proof={}
  for name,row in E["donors"].items():
   b=row["whole"].encode();need(pin(b)==row["pin"]and oldp["definitions"][name]==b,"complete actual evidence donor "+name)
   if "owner"in row:need(owner_units[row["owner"]][2]["definitions"][name]==b,"exact donor ownership")
   donor_proof[name]=pin(b)
  after={g:dict(v)for g,v in before.items()};body_inverse={}
  for row in S["functions"]:
   n=row["name"];old=row["whole_before"].encode();new=T.forward_function(n,row["whole_before"],S).encode()
   need(oldp["definitions"][n]==old and owner_units[row["owner"]][2]["definitions"][n]==old,"exact actual function preimage")
   need(T.inverse_function(n,new.decode(),S).encode()==old,"complete body inverse")
   need(after["source82"][RP].count(old)==1,"unique whole aggregate function")
   after["source82"][RP]=after["source82"][RP].replace(old,new,1);body_inverse[n]=dict(before=row["before"],after=row["after"],owner=row["owner"])
  for owner in S["owners"]:
   raw=before["source82"][owner];new=T.forward_owner(owner,raw.decode(),S).encode()
   need(pin(new)==S["owners"][owner]["after"]and T.inverse_owner(owner,new.decode(),S).encode()==raw,"exact whole owner endpoints and inverse")
   after["source82"][owner]=new
  need(pin(after["source82"][RP])==oldproof["runtime_after"],"exact previously modeled whole runtime")
  newp=M.parse_source(after["source82"][RP]);need(newp["signatures"]==oldp["signatures"]and set(newp["definitions"])==set(oldp["definitions"]),"all4455 aggregate ABI and ownership")
  replacement={r["name"]:r["whole_after"].encode()for r in S["functions"]}
  for n,b in oldp["definitions"].items():need(newp["definitions"][n]==replacement.get(n,b),"all4452 unchanged function bytes")
  delta={k:sum(r["counts"]["after"][k]-r["counts"]["before"][k]for r in S["functions"])for k in("blocks","instructions","calls")}
  need(delta==dict(blocks=10,instructions=45,calls=11),"fixed three-function count delta")
  need(newp["functions"]==I["functions"]and newp["blocks"]==I["blocks"]+10 and newp["instructions"]==I["instructions"]+45,"exact aggregate counts")
  m=copy.deepcopy(manifest);need("expected_native_sha256"not in m,"no native transfer")
  m["name"]="current97_complex_tocopy_retained_gradient_r47_v1"
  m["runtime"].update(sha256=pin(after["source82"][RP])["sha256"],**{k:newp[k]for k in("functions","blocks","instructions")})
  for e in m["units"]:
   path=PREFIX+"/"+e["path"]
   if path in S["owners"]:need("expected_object_sha256"not in e,"no object transfer");e["sha256"]=pin(after["source82"][path])["sha256"]
  after["source82"][MP]=enc(m)
  candidate=out/"candidate";endpoints={}
  for group,directory,count in U.GROUPS:
   endpoints[group]={}
   for n,b in after[group].items():
    if group!="source82":need(b==before[group][n],"all28 unchanged");ast.parse(b,n)
    endpoints[group][n]=write(candidate/directory/relative(n),b)
  def new_read(path,digest=None):
   b=read(path)
   if digest is not None:need(pin(b)["sha256"]==digest,"candidate digest")
   return b
  final_runtime,final_units,summary=M.check_sources(m,candidate/"source82"/PREFIX,new_read)
  need(final_runtime==after["source82"][RP]and len(final_units)==64,"all64 actual original builder gate")
  expected_dependencies=copy.deepcopy(old_summary["module_dependencies"]);source_unit="normalization_cast_high_r46_v1";target_unit="complex_ad_high_r46_v1"
  need(source_unit in expected_dependencies and target_unit not in expected_dependencies[source_unit],"exact newly declared module edge")
  expected_dependencies[source_unit]=sorted(expected_dependencies[source_unit]+[target_unit])
  need(summary["module_dependencies"]==expected_dependencies,"complete exact original DAG plus one declared edge")
  old_external=0;external=0;unit_rows=[]
  for (be,bb,bu),(ae,ab,au)in zip(units,final_units):
   need(be["name"]==ae["name"]and be["path"]==ae["path"],"unchanged original64 order")
   path=PREFIX+"/"+be["path"];added={"complex_ad_add_into_r46_v1"}if be["name"]==source_unit else set()
   need(set(au["signatures"])==set(bu["signatures"])|added and set(au["imports"])==set(bu["imports"])|added,"only exact declared import addition")
   for n,sig in bu["signatures"].items():need(au["signatures"][n]==sig,"every original64 ABI unchanged")
   for n in added:need(au["signatures"][n]==newp["signatures"][n],"existing callee ABI exact")
   need(au["exports"]==bu["exports"]and set(au["definitions"])==set(bu["definitions"]),"all exports and function ownership unchanged")
   if path not in S["owners"]:need(ab==bb,"all other62 complete unit bytes unchanged")
   old_external+=sum(t.decode()in bu["imports"]for t in M.CALL.findall(bb));external+=sum(t.decode()in au["imports"]for t in M.CALL.findall(ab))
   if path in S["owners"]:
    c=S["owners"][path];need(len(bu["signatures"])==c["signatures_before"]and len(au["signatures"])==c["signatures_after"],"exact owner signature counts")
    for k in("blocks","instructions"):need(bu[k]==c["counts"]["before"][k]and au[k]==c["counts"]["after"][k],"exact owner counts")
   unit_rows.append(dict(name=be["name"],before=pin(bb),after=pin(ab),signatures_before=len(bu["signatures"]),signatures_after=len(au["signatures"]),blocks=au["blocks"],instructions=au["instructions"],imports_before=sorted(bu["imports"]),imports_after=sorted(au["imports"]),exports=au["exports"],all_retained_ABIs_unchanged=True))
  need(old_external==I["external_calls"]and external==old_external+11,"original external call definition and exact delta")
  ps=SG.verify(M,runtime,units,fixed["SSA_CHECK.original.py"],fixed["SSA_PROFILE.json"]);ns=SG.verify(M,final_runtime,final_units,fixed["SSA_CHECK.original.py"],fixed["SSA_PROFILE.json"])
  need(ps["status"]==ns["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and ns["maximum_highest_slot"]<=2047,"native SSA bound unchanged")
  declarations=D.scan(M,final_runtime,final_units);need(declarations["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS"and declarations["aggregate_functions"]==4455 and declarations["unit_function_instances"]==4483,"full4455/4483 unique declarations")
  index=dict(schema="r47.complex-tocopy-retained-gradient.static-source-index.v1",status=STATUS,**{k:newp[k]for k in("functions","blocks","instructions")},external_calls=external,unit_count=64,limits=M.LIMITS,parent_index=dict(path=str(ip),**PARENT),actual_source=True,actual_cold=None,actual_native=None,**endpoints)
  inverse=dict(schema="r47.complex-tocopy-retained-gradient.complete110-inverse.v1",before_index=I,after_index=index,whole_forward_inverse=True,groups={})
  for group,directory,count in U.GROUPS:
   inverse["groups"][group]={}
   for n,b in before[group].items():
    a=after[group][n];restored=a
    if group=="source82"and n==MP:restored=enc(manifest)
    elif group=="source82"and n in S["owners"]:restored=T.inverse_owner(n,a.decode(),S).encode()
    elif group=="source82"and n==RP:
     for row in reversed(S["functions"]):
      whole=row["whole_after"].encode();need(restored.count(whole)==1,"one whole inverse aggregate body");restored=restored.replace(whole,row["whole_before"].encode(),1)
    need(restored==b,"all110 exact byte inverse")
    inverse["groups"][group][n]=dict(before=pin(b),after=pin(a),before_utf8=b.decode(),after_utf8=a.decode())
  iv=zwrite("COMPLETE_SOURCE82_CLIENT28_INVERSE.json.zlib",inverse)
  sp=zwrite("ORIGINAL_NATIVE_SSA_ALL_FUNCTIONS.json.zlib",dict(parent=ps,candidate=ns));dp=zwrite("COMPLETE_DECLARATION_UNIQUENESS.json.zlib",declarations)
  up=write(out/"ORIGINAL64_ABI_AND_DAG_PROOF.json",dict(units=unit_rows,before=old_summary,after=summary,expected_dependencies=expected_dependencies,limits=M.LIMITS))
  vp=write(out/"INDEPENDENT_PROOF.json",vproof);bp=write(out/"BOUNDED_MODEL.json",mproof)
  ep=write(out/"COMPLETE_MODEL_SOURCE_BINDINGS.json",dict(status="PASS_FIXED_MODEL_AND_COMPLETE_ACTUAL_SOURCE_BINDINGS",fixed_controls=cfg["files"],donors=donor_proof,owners={n:S["owners"][n]for n in S["owners"]},body_inverse=body_inverse,whole_runtime=pin(final_runtime),memory_scope="synthetic caller contract; no native Owner state or numeric test"))
  for group,directory,count in U.GROUPS:
   for n,e in endpoints[group].items():need(read(e["path"])==after[group][n],"all110 output readback")
  for path,b in inputs.items():need(read(path)==b,"all original inputs unchanged")
  need(not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"no Torch")
  changed=sorted(n for n in before["source82"]if before["source82"][n]!=after["source82"][n]);need(set(changed)=={RP,MP,*S["owners"]},"exact four modified source files")
  ix=write(out/"STATIC_SOURCE_INDEX.json",index)
  R.update(status=STATUS,source_index=ix,assembly=str(candidate),parent_index=dict(path=str(ip),**PARENT),full_source_inverse=iv,unit_proof=up,declaration_uniqueness_proof=dp,native_ssa_proof=sp,independent_proof=vp,bounded_model=bp,model_source_bindings=ep,
   native_ssa_counts=dict(parent_functions=ps["aggregate_functions"],candidate_functions=ns["aggregate_functions"],parent_unit_instances=ps["unit_function_instances"],candidate_unit_instances=ns["unit_function_instances"],parent_max=ps["maximum_highest_slot"],candidate_max=ns["maximum_highest_slot"]),
   all64_original14_passed=True,all_functions_and64_native_ssa_passed=True,all_declarations_unique=True,original_native_ssa_limit=2047,complete82_forward_inverse=True,complete28_forward_inverse=True,all28_clients_unchanged=True,all_models_unchanged=True,
   changed_functions=names,new_functions=[],unchanged_function_count=4452,changed_units=sorted(S["owners"]),changed_files=changed,counts_before={k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")},counts_after={k:index[k]for k in("functions","blocks","instructions","external_calls","unit_count")},
   limits=M.LIMITS,all_inputs={p:pin(b)for p,b in inputs.items()},all_inputs_unchanged=True,original318_population_changed=False,original48_retained_coverage=False,estimated_native_size=None)
 except BaseException as e:R.update(status="FAIL_COMPLEX_TOCOPY_RETAINED_GRADIENT_SOURCE_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();rp=write(out/"REPORT.json",R)
  hp=write(out/"HANDOFF.json",dict(schema="r47.retained93.source-handoff.v1",status=R["status"],report=rp,source_index=R.get("source_index"),assembly=R.get("assembly"),full_source_inverse=R.get("full_source_inverse"),unit_proof=R.get("unit_proof"),declaration_uniqueness_proof=R.get("declaration_uniqueness_proof"),native_ssa_proof=R.get("native_ssa_proof"),model_source_bindings=R.get("model_source_bindings"),independent_proof=R.get("independent_proof"),bounded_model=R.get("bounded_model"),counts_before=R.get("counts_before"),counts_after=R.get("counts_after"),changed_functions=R.get("changed_functions"),actual_cold=None,actual_native=None,full_SOURCE_admission=None))
  print(json.dumps(dict(status=R["status"],handoff=hp,report=rp),sort_keys=True),flush=True)
 return 0 if R["status"]==STATUS else 1
if __name__=="__main__":raise SystemExit(main())
