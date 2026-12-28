"""Retain validated high-rank half views in the exact22c combined runtime.
Run original source/ABI/SSA limits, complete models and all110 inverses.
This stage neither compiles nor executes a native image.
"""
import argparse,ast,copy,hashlib,json,pathlib,sys,time,traceback,types,zlib
P=pathlib.Path
PARENT={"bytes":37656,"sha256":"22c589de7e408a5e3ba8a7ecae91a0d354e0eef40ff7c4e9a953725305474ac5"}
FIXED_INPUTS={"bytes": 1640, "sha256": "7f30aa0a7db49100aea838e45afcfbba15c6397d29888c9fd38eb4bd226b3fe8"}
COMMON={"bytes":24886,"sha256":"e1392c237a7cd42d98fa8ab545dc222e023a2008d8f268b36b5dedf38e1a8a98"}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
RP="tools/current_runtime/source/runtime.hepta";MP="tools/current_runtime/source/manifest.json";BP="tools/current_runtime/build.py";PREFIX="tools/current_runtime/source"
NAMES=("unifiedhalf2876_previous_tensor_row_release",)
STATUS="PASS_HIGH_HALF_VIEW_RELEASE_SOURCE_ONLY"
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--base-assembly",type=P,required=True);ap.add_argument("--base-index",type=P,required=True);ap.add_argument("--output",type=P,required=True);a=ap.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize):raise ValueError("isolated Python")
 here=P(__file__).absolute().parent;base=a.base_assembly.absolute();ip=a.base_index.absolute();out=a.output.absolute()
 raw=(here/"COMMON_SOURCE.original.py").read_bytes()
 if len(raw)!=COMMON["bytes"]or hashlib.sha256(raw).hexdigest()!=COMMON["sha256"]:raise ValueError("fixed common source controller")
 U=types.ModuleType("_release_common");U.__file__=str(here/"COMMON_SOURCE.original.py");sys.modules[U.__name__]=U;exec(compile(raw,U.__file__,"exec"),U.__dict__)
 need,pin,ident,enc,parse,relative,read,write=U.need,U.pin,U.ident,U.enc,U.parse,U.relative,U.read,U.write
 need(base.is_dir()and not out.exists()and out!=base and base not in out.parents and out not in base.parents and here not in out.parents,"fresh separate output");out.mkdir(parents=True)
 R=dict(schema="r47.high-half-view-release.source-report.v1",status="STARTING",started_time_ns=time.time_ns(),compiler_executed=False,native_executed=False,Torch_executed=False,actual_cold=None,actual_native=None,full_SOURCE_admission=None,old_native_qualification_transferred=False);inputs={}
 def bind(path,expected=None):
  path=P(path);b=read(path)
  if expected is not None:need(pin(b)==ident(expected),"complete input "+str(path))
  need(str(path)not in inputs or inputs[str(path)]==b,"stable input");inputs[str(path)]=b;return b
 def module(name,path,expected=None):
  raw=bind(path,expected);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
 def zwrite(name,value):
  raw=enc(value);packed=zlib.compress(raw,9);need(zlib.decompress(packed)==raw,"lossless complete proof");return dict(codec="zlib",file=write(out/name,packed),decoded=pin(raw))
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("source stage forbids native processes and network")
 sys.addaudithook(audit)
 try:
  bind(P(__file__).absolute());bind(here/"COMMON_SOURCE.original.py",COMMON)
  cfg=parse(bind(here/"FIXED_INPUTS.json",FIXED_INPUTS));need(cfg["schema"]=="r47.high-half-view-release.fixed-inputs.v1"and cfg["parent_index"]==PARENT,"exact frozen release inputs");fixed={n:bind(here/relative(n),e)for n,e in cfg["files"].items()}
  I=parse(bind(ip,PARENT));need(I==parse(fixed["PARENT_SOURCE_INDEX.json"]),"fixed complete22c index")
  need(I["schema"]=="r47.retained93-high196-selected267.static-source-index.v1"and I["unit_count"]==64 and len(I["limits"])==14,"original64/14")
  S=parse(fixed["PATCH_SPEC.json"]);need(ident(S["parent_source_index"])==PARENT,"patch parent");need(set(S["functions"])==set(NAMES)and not S["new_functions"]and not S["import_additions"],"one complete release function")
  def control(name,file):return module(name,here/file,cfg["files"][file])
  D=control("_release_declarations","SSA_DECLARATION_UNIQUENESS.py");SG=control("_release_ssa","NATIVE_SSA_CAPACITY_GUARD.py");Model=control("_release_model","MODEL.py")
  before={}
  for group,directory,count in U.GROUPS:
   root=base/directory;need(len(I[group])==count and {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(I[group]),"exact110 parent members")
   before[group]={n:bind(root/relative(n),e)for n,e in I[group].items()}
  M=module("_release_original_builder",base/"source82"/BP,BUILDER);need(M.LIMITS==I["limits"],"all14 unchanged")
  manifest=parse(before["source82"][MP]);need(enc(manifest)==before["source82"][MP],"canonical whole manifest")
  def old_read(path,digest=None):
   b=bind(path)
   if digest is not None:need(pin(b)["sha256"]==digest,"parent digest")
   return b
  runtime,units,old_summary=M.check_sources(manifest,base/"source82"/PREFIX,old_read);oldp=M.parse_source(runtime)
  need(runtime==before["source82"][RP]and oldp["functions"]==4456 and len(units)==64,"complete original4456/64")
  owner_units={PREFIX+"/"+e["path"]:(e,b,u)for e,b,u in units};after={g:dict(rows)for g,rows in before.items()};body_inverse={}
  def once(text,old,new):
   need(old and text.count(old)==1,"unique exact function edit");return text.replace(old,new,1)
  for name in NAMES:
   row=S["functions"][name];owner=row["owner"];old=row["before"]["text"].encode();new=row["after"]["text"].encode()
   need(pin(old)==ident(row["before"])and pin(new)==ident(row["after"]),"complete function endpoint")
   need(oldp["definitions"][name]==old and owner_units[owner][2]["definitions"][name]==old,"actual complete preimage and owner")
   need(old.splitlines()[0]==new.splitlines()[0],"function signature and entry unchanged")
   composed=old.decode()
   for e in row["exact_edits"]:composed=once(composed,e["before"],e["after"])
   need(composed.encode()==new,"complete forward exact edits")
   restored=composed
   for e in reversed(row["exact_edits"]):restored=once(restored,e["after"],e["before"])
   need(restored.encode()==old,"complete function inverse")
   for path in(RP,owner):need(after["source82"][path].count(old)==1,"unique whole function");after["source82"][path]=after["source82"][path].replace(old,new,1)
   body_inverse[name]=dict(owner=owner,before=pin(old),after=pin(new),whole_inverse=True)
  need(set(S["owners"])=={r["owner"]for r in S["functions"].values()},"one owner set")
  for owner,e in S["owners"].items():need(pin(before["source82"][owner])==e["before"]and pin(after["source82"][owner])==e["after"],"whole owner endpoints")
  newp=M.parse_source(after["source82"][RP]);need(newp["signatures"]==oldp["signatures"]and set(newp["definitions"])==set(oldp["definitions"]),"all4456 ABI and functions")
  for name,body in oldp["definitions"].items():need(newp["definitions"][name]==(S["functions"][name]["after"]["text"].encode()if name in NAMES else body),"every unchanged function body")
  need(newp["functions"]==4456 and newp["blocks"]==oldp["blocks"]+2 and newp["instructions"]==oldp["instructions"]+16,"exact release count delta")
  m=copy.deepcopy(manifest);need("expected_native_sha256"not in m,"no image qualification transfer");m["name"]="current103_high_half_view_release_r47_v1";m["runtime"].update(sha256=pin(after["source82"][RP])["sha256"],**{k:newp[k]for k in("functions","blocks","instructions")})
  for e in m["units"]:
   path=PREFIX+"/"+e["path"]
   if path in S["owners"]:need("expected_object_sha256"not in e,"no object qualification transfer");e["sha256"]=pin(after["source82"][path])["sha256"]
  after["source82"][MP]=enc(m);candidate=out/"candidate";endpoints={}
  for group,directory,count in U.GROUPS:
   endpoints[group]={}
   for name,b in after[group].items():
    if group!="source82":need(b==before[group][name],"all28 unchanged");ast.parse(b,name)
    endpoints[group][name]=write(candidate/directory/relative(name),b)
  def new_read(path,digest=None):
   b=read(path)
   if digest is not None:need(pin(b)["sha256"]==digest,"candidate digest")
   return b
  final_runtime,final_units,summary=M.check_sources(m,candidate/"source82"/PREFIX,new_read)
  need(final_runtime==after["source82"][RP]and len(final_units)==64,"complete original builder gate")
  need(summary["module_dependencies"]==old_summary["module_dependencies"],"full original module DAG unchanged")

  old_external=0;external=0;unit_rows=[]
  for(be,bb,bu),(ae,ab,au)in zip(units,final_units):
   need(be["name"]==ae["name"]and be["path"]==ae["path"],"original64 order");path=PREFIX+"/"+be["path"]
   need(au["signatures"]==bu["signatures"]and au["imports"]==bu["imports"]and au["exports"]==bu["exports"]and set(au["definitions"])==set(bu["definitions"]),"all64 imports exports ABI and ownership")
   if path not in S["owners"]:need(ab==bb,"other63 whole units unchanged")
   old_external+=sum(t.decode()in bu["imports"]for t in M.CALL.findall(bb));external+=sum(t.decode()in au["imports"]for t in M.CALL.findall(ab))
   unit_rows.append(dict(name=be["name"],before=pin(bb),after=pin(ab),signatures_before=len(bu["signatures"]),signatures_after=len(au["signatures"]),blocks=au["blocks"],instructions=au["instructions"],imports_before=sorted(bu["imports"]),imports_after=sorted(au["imports"]),exports=au["exports"],all_ABIs_unchanged=True))
  need(old_external==I["external_calls"]and external==old_external+S["external_call_delta"],"exact external call delta")
  ps=SG.verify(M,runtime,units,fixed["SSA_CHECK.original.py"],fixed["SSA_PROFILE.json"]);ns=SG.verify(M,final_runtime,final_units,fixed["SSA_CHECK.original.py"],fixed["SSA_PROFILE.json"])
  need(ps["status"]==ns["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and ns["maximum_highest_slot"]<=2047,"original native SSA bound")
  declarations=D.scan(M,final_runtime,final_units);need(declarations["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS"and declarations["aggregate_functions"]==4456 and declarations["unit_function_instances"]==4484,"all4456/4484 unique declarations")
  mproof=Model.verify(S,oldp,newp);need(mproof["status"]=="PASS_HIGH_HALF_RELEASE_ROUTING_MODEL_ONLY","complete bounded caller models")
  index=dict(schema="r47.high-half-view-release.static-source-index.v1",status=STATUS,**{k:newp[k]for k in("functions","blocks","instructions")},external_calls=external,unit_count=64,limits=M.LIMITS,parent_index=dict(path=str(ip),**PARENT),actual_source=True,actual_cold=None,actual_native=None,**endpoints)
  inverse=dict(schema="r47.high-half-view-release.complete110-inverse.v1",before_index=I,after_index=index,whole_forward_inverse=True,groups={})
  for group,directory,count in U.GROUPS:
   inverse["groups"][group]={}
   for name,b in before[group].items():
    a=after[group][name];restored=a
    if group=="source82"and name==MP:restored=enc(manifest)
    elif group=="source82"and(name in S["owners"]or name==RP):
     for fn in reversed(NAMES):
      row=S["functions"][fn]
      if name==RP or row["owner"]==name:
       old=row["before"]["text"].encode();new=row["after"]["text"].encode();need(restored.count(new)==1,"one whole inverse body");restored=restored.replace(new,old,1)
    need(restored==b,"all110 exact inverse")
    inverse["groups"][group][name]=dict(before=pin(b),after=pin(a),before_utf8=b.decode(),after_utf8=a.decode())
  iv=zwrite("COMPLETE_SOURCE82_CLIENT28_INVERSE.json.zlib",inverse)
  sp=zwrite("ORIGINAL_NATIVE_SSA_ALL_FUNCTIONS.json.zlib",dict(parent=ps,candidate=ns));dp=zwrite("COMPLETE_DECLARATION_UNIQUENESS.json.zlib",declarations)
  up=write(out/"ORIGINAL64_ABI_AND_DAG_PROOF.json",dict(units=unit_rows,before=old_summary,after=summary,limits=M.LIMITS,all_dependencies_unchanged=True))
  bp=zwrite("BOUNDED_MODEL.json.zlib",mproof)
  ep=write(out/"COMPLETE_MODEL_SOURCE_BINDINGS.json",dict(status="PASS_COMPLETE_ACTUAL_RELEASE_MODEL_BINDINGS",fixed_controls=cfg["files"],body_inverse=body_inverse,whole_runtime=pin(final_runtime),all_other4455_functions_byte_identical=True,scope="Complete release/selectors with fixed explicit validator return boundaries; native Owner and wire validation require separate actual execution."))
  for group,directory,count in U.GROUPS:
   for name,e in endpoints[group].items():need(read(e["path"])==after[group][name],"all110 output readback")
  for path,b in inputs.items():need(read(path)==b,"all original inputs unchanged")
  need(not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"no Torch")
  changed=sorted(n for n in before["source82"]if before["source82"][n]!=after["source82"][n]);need(set(changed)=={RP,MP,*S["owners"]},"exact three source changes")
  ix=write(out/"STATIC_SOURCE_INDEX.json",index)
  R.update(status=STATUS,source_index=ix,assembly=str(candidate),parent_index=dict(path=str(ip),**PARENT),full_source_inverse=iv,unit_proof=up,declaration_uniqueness_proof=dp,native_ssa_proof=sp,bounded_model=bp,model_source_bindings=ep,
   native_ssa_counts=dict(parent_functions=ps["aggregate_functions"],candidate_functions=ns["aggregate_functions"],parent_unit_instances=ps["unit_function_instances"],candidate_unit_instances=ns["unit_function_instances"],parent_max=ps["maximum_highest_slot"],candidate_max=ns["maximum_highest_slot"]),
   all64_original14_passed=True,all_functions_and64_native_ssa_passed=True,all_declarations_unique=True,original_native_ssa_limit=2047,complete82_forward_inverse=True,complete28_forward_inverse=True,all28_clients_unchanged=True,complete_bounded_model_passed=True,
   model_summary={key:mproof[key]for key in("status","branch_cases","mutants","cutpoints_complete_bodies_unchanged","unchanged_success_traces")},
   changed_functions=list(NAMES),new_functions=[],unchanged_function_count=4455,changed_units=sorted(S["owners"]),changed_files=changed,counts_before={k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")},counts_after={k:index[k]for k in("functions","blocks","instructions","external_calls","unit_count")},
   limits=M.LIMITS,all_inputs={p:pin(b)for p,b in inputs.items()},all_inputs_unchanged=True,original3043_population_changed=False,original196_population_changed=False,original318_population_changed=False,original196_native_qualification=None,original318_native_qualification=None,estimated_native_size=None)
 except BaseException as e:R.update(status="FAIL_HIGH_HALF_VIEW_RELEASE_SOURCE_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();rp=write(out/"REPORT.json",R)
  hp=write(out/"HANDOFF.json",dict(schema="r47.high-half-view-release.source-handoff.v1",status=R["status"],report=rp,source_index=R.get("source_index"),assembly=R.get("assembly"),full_source_inverse=R.get("full_source_inverse"),unit_proof=R.get("unit_proof"),declaration_uniqueness_proof=R.get("declaration_uniqueness_proof"),native_ssa_proof=R.get("native_ssa_proof"),model_source_bindings=R.get("model_source_bindings"),bounded_model=R.get("bounded_model"),model_summary=R.get("model_summary"),counts_before=R.get("counts_before"),counts_after=R.get("counts_after"),changed_functions=R.get("changed_functions"),actual_cold=None,actual_native=None,full_SOURCE_admission=None))
  print(json.dumps(dict(status=R["status"],handoff=hp,report=rp),sort_keys=True),flush=True)
 return 0 if R["status"]==STATUS else 1
if __name__=="__main__":raise SystemExit(main())
