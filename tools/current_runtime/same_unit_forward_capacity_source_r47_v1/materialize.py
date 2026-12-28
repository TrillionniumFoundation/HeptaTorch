"""Materialize the fixed7f855 same-unit forwarding capacity increment.
Run inside an independently observed180-second/2-GiB source stage.
No compiler, linker, native process or Torch is started.
"""
import argparse,ast,concurrent.futures,copy,hashlib,itertools,json,pathlib,re,sys,time,traceback,types,zlib
P=pathlib.Path
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
RP="tools/current_runtime/source/runtime.hepta";MP="tools/current_runtime/source/manifest.json";BP="tools/current_runtime/build.py";PREFIX="tools/current_runtime/source"
STATUS="PASS_PORTABLE_TWO_SAME_UNIT_FORWARD_CAPACITY_SOURCE_ONLY"
PINS={
  "PATCH_SPEC.json": {
    "bytes": 126953,
    "sha256": "a5f0736f86642ab7d4df20c58cb9fd0b291f9b68a7068beea2cac7ff68e69379"
  },
  "TRANSFORM.py": {
    "bytes": 2481,
    "sha256": "b63b39c30841290f7e2107916b3b191acfecc7b3692aa74725384b52ce0daafd"
  },
  "VERIFY.py": {
    "bytes": 6218,
    "sha256": "07d783cdeca5796df0ab7bc95cc46d02d904b60938aa92d74b37e87a0cf6e1ee"
  },
  "CONTROLS.py": {
    "bytes": 3113,
    "sha256": "d90911659b080e62c5a878bba9aa5b3c0e094cc82858c971748acee7ce79f81f"
  },
  "STACK.py": {
    "bytes": 5704,
    "sha256": "5b63fd64c8d1544104116d8bdaeef640a63a00ecac57bbaef472866d32df77df"
  },
  "BLOCK_ALPHA.original.py": {
    "bytes": 4644,
    "sha256": "3fd45e6cb0a659f329536ee48f93b6afced92fb73c518009e4838f3e50617cad"
  },
  "PARENT_SOURCE_INDEX.json": {
    "bytes": 37315,
    "sha256": "7f8557622802f924098f5339b9ac6d6c0826083cea0bd9c01609ea8f8beae238"
  },
  "PARENT_ACTUAL_COLD.json": {
    "bytes": 105689,
    "sha256": "cf52352e8f2e58a8effa878a4f2fdfc127fb355ecd25a1feea779b6139459f85"
  },
  "COMMON_SOURCE.original.py": {
    "bytes": 24886,
    "sha256": "e1392c237a7cd42d98fa8ab545dc222e023a2008d8f268b36b5dedf38e1a8a98"
  },
  "NATIVE_SSA_CAPACITY_GUARD.py": {
    "bytes": 3996,
    "sha256": "20480b5205a4bbce56182b97c389f8fe8dec176e60716b6f47e0229c9cb9337f"
  },
  "SSA_CHECK.original.py": {
    "bytes": 3762,
    "sha256": "512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"
  },
  "SSA_PROFILE.json": {
    "bytes": 12361,
    "sha256": "c09ea156d0c5f52c4e71ed2dd8d5457acb34339575b174fcb8ca993d633bbcd3"
  },
  "SSA_DECLARATION_UNIQUENESS.py": {
    "bytes": 6089,
    "sha256": "327c9000da85b879589a2553f80bb96a3050bfa881950228797c2a94cfa99ba3"
  },
  "records/ROOT_RELATION_CONTROLS.stdout.json": {
    "bytes": 5149,
    "sha256": "1b05a900f366c3758c7f7cd2d6bde9b0008dd32145dd6975887337548a92a845"
  },
  "records/ROOT_RELATION_CONTROLS_RUNNER.py": {
    "bytes": 1669,
    "sha256": "4c6790b0826846f364785388547bb61e96dee5ac51323ef999441bceb94bbd26"
  },
  "ENTRY_CONTRACT.json": {
    "bytes": 4289,
    "sha256": "13d256253e32a84704903b00360d70d6daf811195682cf8635b40c545d5221e4"
  },
  "README.md": {
    "bytes": 3869,
    "sha256": "07754f28827c60f1ec9c6b9807eae080254c080e0dc9ab591971aa924df09155"
  }
}
def main():
 ap=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 ap.add_argument("--base-assembly",type=P,required=True);ap.add_argument("--base-index",type=P,required=True);ap.add_argument("--output",type=P,required=True);a=ap.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize):raise ValueError("use Python -I -S -B without -O")
 here=P(__file__).absolute().parent;base=a.base_assembly.absolute();ip=a.base_index.absolute();out=a.output.absolute()
 raw=(here/"COMMON_SOURCE.original.py").read_bytes()
 if dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())!=PINS["COMMON_SOURCE.original.py"]:raise ValueError("complete common source")
 U=types.ModuleType("_two_forward_original_common");U.__file__=str(here/"COMMON_SOURCE.original.py");exec(compile(raw,U.__file__,"exec"),U.__dict__)
 need,pin,ident,enc,parse,relative,read,write=U.need,U.pin,U.ident,U.enc,U.parse,U.relative,U.read,U.write
 need(base.is_dir()and not any(p.is_symlink()for p in(base,*base.parents)),"complete ordinary base")
 need(not out.exists()and out!=base and base not in out.parents and out not in base.parents and here not in out.parents,"fresh isolated output")
 out.mkdir(parents=True);inputs={}
 R=dict(schema="r47.two-forward-capacity.source-report.v1",status="STARTING",started_time_ns=time.time_ns(),compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,actual_cold=None,actual_native=None,old_native_qualification_transferred=False)
 def bind(path,expected=None):
  path=P(path);raw=read(path)
  if expected is not None:need(pin(raw)==ident(expected),"entire fixed input "+str(path))
  need(str(path)not in inputs or inputs[str(path)]==raw,"unchanged full input");inputs[str(path)]=raw;return raw
 def module(name,path,expected):
  raw=bind(path,expected);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
 def packed(name,value):
  decoded=enc(value);raw=zlib.compress(decoded,9);need(zlib.decompress(raw)==decoded,"lossless full proof")
  return dict(codec="zlib",file=write(out/name,raw),decoded=pin(decoded))
 def no_process(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("source-only stage prohibits processes and network")
 sys.addaudithook(no_process)
 try:
  bind(P(__file__).absolute())
  for name,p in PINS.items():bind(here/relative(name),p)
  fixed=parse(bind(here/"PARENT_SOURCE_INDEX.json",PINS["PARENT_SOURCE_INDEX.json"]));parent_raw=bind(ip);I=parse(parent_raw);projected=copy.deepcopy(I);relocations=[]
  need(set(I)==set(fixed),"all original index fields")
  for role,directory,count in GROUPS:
   need(set(I[role])==set(fixed[role])and len(I[role])==count,"complete parent membership "+role)
   for name,e in I[role].items():
    need(set(e)==set(fixed[role][name])and ident(e)==ident(fixed[role][name]),"full content identity "+role+"/"+name)
    need(P(e["path"]).is_absolute(),"explicit parent index path")
    relocations.append(dict(role=role,name=name,recorded=fixed[role][name]["path"],provided=e["path"],read_from=str(base/directory/relative(name)),identity=ident(e)))
    projected[role][name]["path"]=fixed[role][name]["path"]
  need(set(I["parent_index"])==set(fixed["parent_index"]),"original provenance fields")
  need(P(I["parent_index"]["path"]).is_absolute(),"explicit ancestor path")
  projected["parent_index"]["path"]=fixed["parent_index"]["path"]
  need(projected==fixed,"only110 paths and ancestor locator may project")
  S=parse(bind(here/"PATCH_SPEC.json",PINS["PATCH_SPEC.json"]));need(S["parent_index"]==pin(enc(fixed)),"fixed parent exact JSON")
  B=module("_two_forward_block_alpha",here/"BLOCK_ALPHA.original.py",PINS["BLOCK_ALPHA.original.py"])
  V=module("_two_forward_verify",here/"VERIFY.py",PINS["VERIFY.py"]);T=module("_two_forward_transform",here/"TRANSFORM.py",PINS["TRANSFORM.py"])
  C=module("_two_forward_controls",here/"CONTROLS.py",PINS["CONTROLS.py"]);ST=module("_two_forward_stack",here/"STACK.py",PINS["STACK.py"])
  relation=V.verify_spec(S,B);controls=C.run(S,B,V,T)
  actual_controls=parse(bind(here/"records/ROOT_RELATION_CONTROLS.stdout.json",PINS["records/ROOT_RELATION_CONTROLS.stdout.json"]))
  need(actual_controls["status"]=="PASS_TWO_FORWARDING_RELATIONS_AND_ORIGINAL_MUTATIONS","actual component controls status")
  need(actual_controls["spec"]==PINS["PATCH_SPEC.json"],"actual component spec")
  for name,p in actual_controls["modules"].items():need(PINS[name]==p,"actual component complete control source")
  need(pin(enc(relation))==actual_controls["whole_relation_proof"]and controls==actual_controls["controls"],"entire original actual relation/control outputs reproduced")
  before={}
  for role,directory,count in GROUPS:
   root=base/directory;actual={p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}
   need(actual==set(I[role]),"exact directory membership")
   before[role]={name:bind(root/relative(name),e)for name,e in I[role].items()}
  need(pin(before["source82"][BP])==dict(bytes=18797,sha256="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"),"original18797 builder")
  M=module("_two_forward_original_builder",base/"source82"/BP,pin(before["source82"][BP]))
  need(M.LIMITS==I["limits"]and len(M.LIMITS)==14,"all14 original limits")
  manifest=parse(before["source82"][MP]);need(enc(manifest)==before["source82"][MP],"canonical complete manifest")
  def original_read(p,digest=None):
   b=bind(p)
   if digest is not None:need(pin(b)["sha256"]==digest,"original builder source identity")
   return b
  runtime,units,parent_summary=M.check_sources(manifest,base/"source82"/PREFIX,original_read)
  need(runtime==before["source82"][RP]and len(units)==64,"complete parent64")
  oldp=M.parse_source(runtime);old_units={PREFIX+"/"+e["path"]:(e,b,u)for e,b,u in units}
  for k in("functions","blocks","instructions"):need(oldp[k]==I[k]==S["parent_counts"][k],"fixed parent counts")
  for r in S["pairs"]:
   owner=r["owner"];e,b,u=old_units[owner]
   need(pin(b)==r["unit_before"],"entire fixed original owner")
   need(u["definitions"][r["name"]]==oldp["definitions"][r["name"]]==r["before"]["whole_utf8"].encode(),"same whole aggregate/unit preimage")
   need(u["definitions"][r["canonical"]["name"]]==oldp["definitions"][r["canonical"]["name"]]==r["canonical"]["whole_utf8"].encode(),"same entire canonical owner")
   need(sorted(u["imports"])==r["original_imports"]and u["exports"]==r["original_exports"],"all original imports/exports")
  def apply_rows(source,order,reverse=False):
   result=dict(source)
   for index in order:
    r=S["pairs"][index];one=dict(S,pairs=[r])
    for p in(RP,r["owner"]):result[p],proof=T.apply_container(result[p],one,owner=None if p==RP else p,reverse=reverse)
   return result
  product=None;orders=[]
  for order in itertools.permutations(range(2)):
   current=apply_rows(before["source82"],order)
   if product is None:product=current
   else:need(current==product,"both complete82 forward orders equal")
   need(apply_rows(current,tuple(reversed(order)),True)==before["source82"],"both complete82 inverse orders exact")
   orders.append(list(order))
  after={role:dict(files)for role,files in before.items()};after["source82"]=product;newp=M.parse_source(product[RP])
  need(set(newp["definitions"])==set(oldp["definitions"]),"no added/removed runtime function")
  replacements={r["name"]:r["after"]["whole_utf8"].encode()for r in S["pairs"]}
  for name,b in oldp["definitions"].items():
   need(newp["definitions"][name]==replacements.get(name,b),"all other complete function bodies unchanged")
   need(newp["signatures"][name]==oldp["signatures"][name],"all original aggregate ABIs/effects")
  for k in("functions","blocks","instructions"):need(newp[k]==I[k]+S["expected_delta"][k],"exact aggregate delta "+k)
  need(len(M.CALL.findall(product[RP]))-len(M.CALL.findall(runtime))==S["expected_delta"]["static_calls"],"complete static call reduction")
  local=[]
  for r in S["pairs"]:
   p=r["owner"];need(pin(product[p])==r["unit_after"],"entire expected owner after")
   local.extend(T.local_closure(product[p],S,p))
  changed_owners={r["owner"]for r in S["pairs"]}
  m=copy.deepcopy(manifest);need("expected_native_sha256"not in m,"no inherited native digest")
  m["name"]="current96_two_same_unit_forward_capacity_r47_v1"
  m["runtime"].update(sha256=pin(product[RP])["sha256"],**{k:newp[k]for k in("functions","blocks","instructions")})
  for e in m["units"]:
   p=PREFIX+"/"+e["path"]
   if p in changed_owners:need("expected_object_sha256"not in e,"no inherited changed object");e["sha256"]=pin(product[p])["sha256"]
  after["source82"][MP]=enc(m)
  reversed_manifest=copy.deepcopy(m);reversed_manifest["name"]=manifest["name"];reversed_manifest["runtime"]=copy.deepcopy(manifest["runtime"])
  for e,old in zip(reversed_manifest["units"],manifest["units"]):
   need({k:v for k,v in e.items()if k!="sha256"}=={k:v for k,v in old.items()if k!="sha256"},"unit manifest preserves all other fields")
   if PREFIX+"/"+e["path"]in changed_owners:e["sha256"]=old["sha256"]
  need(enc(reversed_manifest)==before["source82"][MP],"whole manifest reverse")
  candidate=out/"candidate";endpoints={role:{}for role,directory,count in GROUPS};tasks=[]
  for role,directory,count in GROUPS:
   for name,b in after[role].items():
    if role!="source82":need(b==before[role][name],"all28 clients byte-identical");ast.parse(b,name)
    tasks.append((role,name,candidate/directory/relative(name),b))
  need(len(tasks)==110 and len({str(t[2])for t in tasks})==110,"110 distinct exclusive output files")
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   futures=[pool.submit(write,path,b)for role,name,path,b in tasks]
   for task,future in zip(tasks,futures):
    role,name,path,b=task;endpoints[role][name]=future.result()
  def final_read(path,digest=None):
   b=read(path)
   if digest is not None:need(pin(b)["sha256"]==digest,"candidate original builder digest")
   return b
  final_runtime,final_units,summary=M.check_sources(m,candidate/"source82"/PREFIX,final_read)
  need(final_runtime==after["source82"][RP]and len(final_units)==64,"candidate original64 complete gate")
  need(summary["module_dependencies"]==parent_summary["module_dependencies"],"entire module DAG unchanged")
  external=0;old_external=0;unit_proof=[]
  for (be,bb,bu),(ae,ab,au)in zip(units,final_units):
   need(be["name"]==ae["name"]and be["path"]==ae["path"],"entire64 unit order")
   need(bu["signatures"]==au["signatures"]and bu["imports"]==au["imports"]and bu["exports"]==au["exports"],"all complete ABI/import/export identities")
   p=PREFIX+"/"+be["path"]
   if p not in changed_owners:need(bb==ab,"other62 units complete bytes unchanged")
   old_external+=sum(t.decode()in bu["imports"]for t in M.CALL.findall(bb));external+=sum(t.decode()in au["imports"]for t in M.CALL.findall(ab))
   unit_proof.append(dict(name=ae["name"],path=p,before=pin(bb),after=pin(ab),signatures=len(au["signatures"]),imports=sorted(au["imports"]),exports=au["exports"],blocks=au["blocks"],instructions=au["instructions"],all_ABIs_unchanged=True))
  need(old_external==I["external_calls"]and external==I["external_calls"]+S["expected_delta"]["external_calls"],"original external-call definition")
  SG=module("_two_forward_ssa_guard",here/"NATIVE_SSA_CAPACITY_GUARD.py",PINS["NATIVE_SSA_CAPACITY_GUARD.py"])
  checker=bind(here/"SSA_CHECK.original.py",PINS["SSA_CHECK.original.py"]);profile=bind(here/"SSA_PROFILE.json",PINS["SSA_PROFILE.json"])
  ps=SG.verify(M,runtime,units,checker,profile);ns=SG.verify(M,final_runtime,final_units,checker,profile)
  need(ps["status"]==ns["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and ns["maximum_highest_slot"]<=2047,"original full SSA limit")
  DU=module("_two_forward_declaration_unique",here/"SSA_DECLARATION_UNIQUENESS.py",PINS["SSA_DECLARATION_UNIQUENESS.py"])
  dcontrol=DU.negative_controls();du=DU.scan(M,final_runtime,final_units)
  need(du["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS","complete formal/block/result declaration uniqueness")
  inspector=before["source82"]["tools/stack_budget/inspect_stack.py"];cold=parse(bind(here/"PARENT_ACTUAL_COLD.json",PINS["PARENT_ACTUAL_COLD.json"]))
  need(cold["source_sha256"]==pin(runtime)["sha256"]and cold["manifest_sha256"]==pin(before["source82"][MP])["sha256"],"recorded parent whole source identities")
  stack=ST.verify(M,units,final_units,S,inspector,cold)
  index=dict(schema="r47.two-same-unit-forward-capacity.static-source-index.v1",status=STATUS,functions=newp["functions"],blocks=newp["blocks"],instructions=newp["instructions"],external_calls=external,unit_count=64,limits=M.LIMITS,
   parent_index=dict(path=str(ip),**pin(parent_raw)),fixed_parent_index=PINS["PARENT_SOURCE_INDEX.json"],actual_source=True,actual_cold=None,actual_native=None,**endpoints)
  inverse=dict(schema="r47.two-same-unit-forward-capacity.complete110-inverse.v1",before_index=I,after_index=index,whole_forward_inverse=True,application_orders=orders,groups={})
  restored=apply_rows(after["source82"],(1,0),True);restored[MP]=enc(reversed_manifest);need(restored==before["source82"],"complete82 source inverse")
  for role,directory,count in GROUPS:
   inverse["groups"][role]={}
   for name,b in before[role].items():
    a=after[role][name];need(read(endpoints[role][name]["path"])==a,"final entire110 readback")
    inverse["groups"][role][name]=dict(before=pin(b),after=pin(a),before_utf8=b.decode(),after_utf8=a.decode())
  need({n for n in before["source82"]if before["source82"][n]!=after["source82"][n]}=={RP,MP,*changed_owners},"exact four changed source files")
  for p,b in inputs.items():need(read(p)==b,"all fixed input bytes unchanged")
  need(not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"Torch not imported")
  iv=packed("COMPLETE_SOURCE82_CLIENT28_INVERSE.json.zlib",inverse)
  tp=packed("COMPLETE_TYPED_FUNCTION_RELATIONS.json.zlib",relation);sp=packed("COMPLETE64_SOURCE_STACK_BOUND.json.zlib",stack)
  sg=packed("COMPLETE_NATIVE_SSA_AND_DECLARATIONS.json.zlib",dict(parent=ps,candidate=ns,uniqueness=du,negative_controls=dcontrol))
  cp=write(out/"NEGATIVE_CONTROLS.json",controls);up=write(out/"ORIGINAL64_ABI_AND_DAG_PROOF.json",dict(units=unit_proof,limits=M.LIMITS,before=parent_summary,after=summary,local_closures=local))
  iproj=write(out/"PARENT_LOCATOR_PROJECTION.json",dict(fixed=PINS["PARENT_SOURCE_INDEX.json"],actual=dict(path=str(ip),**pin(parent_raw)),paths=relocations,original_parent_provenance=fixed["parent_index"],actual_parent_provenance=I["parent_index"],all_other_fields_identical=True))
  ix=write(out/"STATIC_SOURCE_INDEX.json",index)
  R.update(status=STATUS,assembly=str(candidate),source_index=ix,full_source_inverse=iv,typed_relations=tp,negative_controls=cp,stack_bound=sp,native_ssa_proof=sg,unit_proof=up,locator_projection=iproj,
   original64_and14_passed=True,all_functions_original_ssa_bound_passed=True,all_declarations_unique=True,all110_forward_inverse=True,both_application_orders=orders,
   changed_functions=list(replacements),canonical_functions=[r["canonical"]["name"]for r in S["pairs"]],unchanged_functions=I["functions"]-2,all28_clients_unchanged=True,all_getw_aliases_unchanged=True,
   counts_before={k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")},counts_after={k:index[k]for k in("functions","blocks","instructions","external_calls","unit_count")},
   stack_source_upper_bound=stack["source_candidate_bound"]["maximum"],new_native_stack_decoded=None,all_inputs={p:pin(b)for p,b in inputs.items()},all_inputs_unchanged=True)
 except BaseException as e:R.update(status="FAIL_TWO_SAME_UNIT_FORWARD_CAPACITY_SOURCE_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();rp=write(out/"REPORT.json",R)
  h=write(out/"HANDOFF.json",dict(schema="r47.two-same-unit-forward-capacity.handoff.v1",status=R["status"],report=rp,assembly=R.get("assembly"),source_index=R.get("source_index"),full_source_inverse=R.get("full_source_inverse"),
   typed_relations=R.get("typed_relations"),negative_controls=R.get("negative_controls"),stack_bound=R.get("stack_bound"),unit_proof=R.get("unit_proof"),native_ssa_proof=R.get("native_ssa_proof"),actual_cold=None,actual_native=None))
  print(json.dumps(dict(status=R["status"],handoff=h,report=rp),sort_keys=True),flush=True)
 return int(R["status"]!=STATUS)
if __name__=="__main__":raise SystemExit(main())
