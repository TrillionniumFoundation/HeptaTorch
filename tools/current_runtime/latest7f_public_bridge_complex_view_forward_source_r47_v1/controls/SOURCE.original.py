"""Compose tracked C64/C128 view ownership, graph metadata and adjoint fixes.
Use the frozen41fa source, original64/14 and SSA limits. No native execution.
"""
import argparse,ast,copy,hashlib,itertools,json,pathlib,re,sys,time,traceback,types,zlib,concurrent.futures
P=pathlib.Path
PARENT={"bytes":38745,"sha256":"41fabec959d6eb9a622b35895c9927d1c51a04d32f29ca171c6b5a9e8bb17ee0"}
COMMON={"bytes":24886,"sha256":"e1392c237a7cd42d98fa8ab545dc222e023a2008d8f268b36b5dedf38e1a8a98"}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
RP="tools/current_runtime/source/runtime.hepta";MP="tools/current_runtime/source/manifest.json";BP="tools/current_runtime/build.py";PREFIX="tools/current_runtime/source"
STATUS="PASS_TRACKED_COMPLEX_VIEW_CLOSURE_SOURCE_ONLY"
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--base-assembly",required=True,type=P);ap.add_argument("--base-index",required=True,type=P);ap.add_argument("--output",required=True,type=P);a=ap.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize):raise ValueError("isolated Python")
 here=P(__file__).absolute().parent;base=a.base_assembly.absolute();ip=a.base_index.absolute();out=a.output.absolute()
 raw=(here/"COMMON_SOURCE.original.py").read_bytes()
 if len(raw)!=COMMON["bytes"]or hashlib.sha256(raw).hexdigest()!=COMMON["sha256"]:raise ValueError("whole original common controller")
 U=types.ModuleType("_tracked_complex_common");U.__file__=str(here/"COMMON_SOURCE.original.py");sys.modules[U.__name__]=U;exec(compile(raw,U.__file__,"exec"),U.__dict__)
 need,pin,ident,enc,parse,relative,read,write=U.need,U.pin,U.ident,U.enc,U.parse,U.relative,U.read,U.write
 need(base.is_dir()and not out.exists()and out!=base and base not in out.parents and out not in base.parents and here not in out.parents,"fresh separate output")
 out.mkdir(parents=True);inputs={}
 R=dict(schema="r47.tracked-complex-view-closure.source-report.v1",status="STARTING",started_time_ns=time.time_ns(),compiler_executed=False,native_executed=False,Torch_executed=False,old_native_qualification_transferred=False,actual_cold=None,actual_native=None,full_SOURCE_admission=None,original100_native_qualification=None)
 def bind(path,expected=None):
  path=P(path);b=read(path)
  if expected is not None:need(pin(b)==ident(expected),"complete input "+str(path))
  need(str(path)not in inputs or inputs[str(path)]==b,"stable original input");inputs[str(path)]=b;return b
 def module(name,path,expected=None):
  b=bind(path,expected);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(b,m.__file__,"exec"),m.__dict__);return m
 def zwrite(name,value):
  b=enc(value);packed=zlib.compress(b,9);need(zlib.decompress(packed)==b,"lossless complete proof")
  return dict(codec="zlib",file=write(out/name,packed),decoded=pin(b))
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("source-only stage forbids processes and network")
 sys.addaudithook(audit)
 try:
  bind(P(__file__).absolute());bind(here/"COMMON_SOURCE.original.py",COMMON)
  cfg=parse(bind(here/"FIXED_INPUTS.json"));fixed={n:bind(here/relative(n),e)for n,e in cfg["files"].items()}
  I=parse(bind(ip,PARENT));need(I==parse(fixed["PARENT_SOURCE_INDEX.json"])and I["unit_count"]==64 and len(I["limits"])==14,"whole frozen41fa parent")
  O=parse(fixed["OWNER_QUERY_SPEC.json"]);A=parse(fixed["ADJOINT_SPEC.json"]);C=parse(fixed["RETAINED93_SPEC.json"]);plan=parse(fixed["RELOCATION_PLAN.json"])
  need(len(O["functions"])==9 and len(O["new_helpers"])==3 and len(A["functions"])==2 and len(C["functions"])==3 and len(plan["relocation"])==9,"fixed closure population")
  need(ident(C["parent_source_index"])==PARENT,"published93 same parent")
  before={}
  for group,directory,count in U.GROUPS:
   root=base/directory;need(len(I[group])==count and {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(I[group]),"complete110 member set")
   before[group]={n:bind(root/relative(n),e)for n,e in I[group].items()}
  M=module("_tracked_complex_original_builder",base/"source82"/BP,BUILDER);need(M.LIMITS==I["limits"],"all14 original limits")
  manifest=parse(before["source82"][MP]);need(enc(manifest)==before["source82"][MP],"canonical parent manifest")
  def old_read(path,digest=None):
   b=bind(path)
   if digest is not None:need(pin(b)["sha256"]==digest,"parent source digest")
   return b
  runtime,units,old_summary=M.check_sources(manifest,base/"source82"/PREFIX,old_read);oldp=M.parse_source(runtime)
  need(runtime==before["source82"][RP]and oldp["functions"]==4455 and len(units)==64,"original4455/64")
  for S in(O,A):need(ident(S["parent_runtime"])==pin(runtime),"whole model source parent")
  owners={PREFIX+"/"+e["path"]:(e,b,u)for e,b,u in units};providers={n:p for p,(_,_,u)in owners.items()for n in u["exports"]}
  rows=[]
  for component,S in(("owner",O),("adjoint",A)):
   for n,r in S["functions"].items():rows.append(dict(name=n,owner=providers[n],component=component,before=r["before"]["text"],after=r["after"]["text"],before_pin=ident(r["before"]),after_pin=ident(r["after"]),edits=r["exact_edits"]))
  for r in C["functions"]:rows.append(dict(name=r["name"],owner=r["owner"],component="retained",before=r["whole_before"],after=r["whole_after"],before_pin=r["before"],after_pin=r["after"],edits=r["exact_edits"]))
  names=[r["name"]for r in rows];fresh=O["new_helpers"]
  need(len(set(names))==len(names)==14 and not(set(names)&set(fresh))and not(set(fresh)&set(oldp["definitions"])),"fourteen bodies and three new helpers")
  for r in rows:
   n=r["name"];old=r["before"].encode();new=r["after"].encode()
   need(pin(old)==r["before_pin"]and pin(new)==r["after_pin"],"whole body pins")
   need(oldp["definitions"][n]==owners[r["owner"]][2]["definitions"][n]==old,"actual original body owner")
   text=r["before"]
   for e in r["edits"]:need(e["before"]and text.count(e["before"])==1,"unique body edit");text=text.replace(e["before"],e["after"],1)
   need(text==r["after"],"whole body forward")
   for e in reversed(r["edits"]):need(e["after"]and text.count(e["after"])==1,"unique body inverse");text=text.replace(e["after"],e["before"],1)
   need(text==r["before"],"whole body inverse")
  T=module("_published93_transform",here/"RETAINED93_TRANSFORM.py",cfg["files"]["RETAINED93_TRANSFORM.py"]);published93=[]
  for owner,ends in C["owners"].items():
   old=before["source82"][owner].decode();isolated=T.forward_owner(owner,old,C)
   need(pin(old.encode())==ends["before"]and pin(isolated.encode())==ends["after"]and T.inverse_owner(owner,isolated,C)==old,"whole published93 projection")
   published93.append(dict(owner=owner,before=ends["before"],after=ends["after"],whole_inverse=True))
  orders=[]
  for order in itertools.permutations(("owner","adjoint","retained")):
   text=runtime.decode()
   for component in order:
    for r in rows:
     if r["component"]==component:need(text.count(r["before"])==1,"component order");text=text.replace(r["before"],r["after"],1)
   orders.append(dict(order=list(order),runtime=pin(text.encode())))
  need(len({r["runtime"]["sha256"]for r in orders})==1,"six component orders equal")
  after={g:dict(v)for g,v in before.items()};ops={}
  def edit(path,start,end,replacement):
   data=after["source82"][path];need(0<=start<=end<=len(data),"edit range");changed=data[:start]+replacement+data[end:];context=32
   while True:
    left=max(0,start-context);right=min(len(data),end+context);a=data[left:right];b=data[left:start]+replacement+data[end:right]
    if a and b and data.count(a)==1 and changed.count(b)==1:break
    context*=2;need(context<=2*(len(data)+len(replacement)+1),"unique reversible span")
   need(data.replace(a,b,1)==changed and changed.replace(b,a,1)==data,"whole span inverse")
   ops.setdefault(path,[]).append(dict(before=a.decode(),after=b.decode()));after["source82"][path]=changed
  def replace(path,a,b):
   if isinstance(a,str):a=a.encode()
   if isinstance(b,str):b=b.encode()
   data=after["source82"][path];need(a and data.count(a)==1,"one full body or span "+path);at=data.index(a);edit(path,at,at+len(a),b)
  def append(path,b):
   if isinstance(b,str):b=b.encode()
   size=len(after["source82"][path]);edit(path,size,size,b)
  for r in rows:
   for path in(RP,r["owner"]):replace(path,r["before"],r["after"])
  for e in C["owner_exact_edits"]:replace(e["owner"],e["before"],e["after"])
  definitions={p:set(u["definitions"])for p,(_,_,u)in owners.items()};exports={p:list(u["exports"])for p,(_,_,u)in owners.items()};moved=set();relocation=[]
  for r in plan["relocation"]:
   n,src,dst=r["name"],r["from"],r["to"];body=r["body"]["whole_utf8"].encode()
   need(n not in moved and n not in names and src!=dst,"unmodified unique relocation")
   need(oldp["definitions"][n]==owners[src][2]["definitions"][n]==body and pin(body)==ident(r["body"]),"whole original relocation")
   need(n in exports[src]and n not in definitions[dst],"unique exported owner")
   replace(src,body,b"");append(dst,body);definitions[src].remove(n);definitions[dst].add(n);exports[src].remove(n);exports[dst].append(n);moved.add(n)
   relocation.append(dict(name=n,from_owner=src,to_owner=dst,body=pin(body),whole_body_unchanged=True))
  for r in plan["new_helpers"]:
   n=r["name"];owner=r["owner"];body=fresh[n]["text"].encode();need(pin(body)==ident(r)==ident(fresh[n]),"new helper placement")
   append(RP,body);append(owner,body);definitions[owner].add(n);exports[owner].append(n)
  for owner,(_,body,u)in owners.items():
   if exports[owner]!=list(u["exports"]):
    marker=re.search(rb"^exports\([^\n]*\)\n",after["source82"][owner],re.M);need(marker is not None,"exports header")
    replace(owner,marker[0],("exports("+",".join(exports[owner])+")\n").encode())
  additions=[]
  for r in plan["imports_added"]:
   owner=r["owner"];decl=r["declaration"].encode();name=r["name"]
   if decl in after["source82"][owner]:
    need(owner.endswith("/normalization_cast_high_r46_v1.hepta")and name=="complex_ad_add_into_r46_v1"and after["source82"][owner].count(decl)==1,"only exact published93 import already inserted")
   else:
    marker=re.search(rb"^exports\([^\n]*\)\n",after["source82"][owner],re.M);need(marker is not None,"import anchor");edit(owner,marker.end(),marker.end(),decl)
   additions.append(dict(owner=owner,name=name,provider=r["provider"],declaration=decl.decode()))
  newp=M.parse_source(after["source82"][RP]);need(set(newp["definitions"])==set(oldp["definitions"])|set(fresh),"all original and new definitions")
  for n,body in oldp["definitions"].items():
   expected=next((r["after"].encode()for r in rows if r["name"]==n),body)
   need(newp["definitions"][n]==expected and newp["signatures"][n]==oldp["signatures"][n],"all existing bodies and ABIs")
  need({k:newp[k]for k in("functions","blocks","instructions")}=={"functions":4458,"blocks":44759,"instructions":211914},"exact aggregate counts")
  m=copy.deepcopy(manifest);need("expected_native_sha256"not in m,"no native qualification transfer")
  m["name"]="current_tracked_complex_view_closure_r47_v1";m["runtime"].update(sha256=pin(after["source82"][RP])["sha256"],**{k:newp[k]for k in("functions","blocks","instructions")});changed_owners=[]
  for e in m["units"]:
   path=PREFIX+"/"+e["path"]
   if after["source82"][path]!=before["source82"][path]:
    need("expected_object_sha256"not in e,"no object qualification transfer");e["sha256"]=pin(after["source82"][path])["sha256"];changed_owners.append(path)
  need(len(changed_owners)==9,"exact nine owners");replace(MP,after["source82"][MP],enc(m));candidate=out/"candidate";endpoints={}
  write_jobs=[]
  for group,directory,count in U.GROUPS:
   endpoints[group]={}
   for n,b in after[group].items():
    if group!="source82":need(b==before[group][n],"all28 unchanged");ast.parse(b,n)
    write_jobs.append((group,n,candidate/directory/relative(n),b))
  need(len(write_jobs)==110 and len({str(row[2])for row in write_jobs})==110,"110 disjoint original output paths")
  print(json.dumps(dict(source_phase="candidate110_durable_write_begin",time_ns=time.time_ns()),sort_keys=True),flush=True)
  # Only scheduling changes. Each original write still uses xb/write/flush/fsync and stable complete readback.
  # All four workers remain in this same180s/2GiB process and cgroup.
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   pending=[pool.submit(write,path,b)for group,n,path,b in write_jobs]
   for(group,n,path,b),future in zip(write_jobs,pending):endpoints[group][n]=future.result()
  need(all(future.done()for future in pending),"all110 original writes completed")
  print(json.dumps(dict(source_phase="candidate110_durable_write_and_readback",time_ns=time.time_ns()),sort_keys=True),flush=True)
  def new_read(path,digest=None):
   b=read(path)
   if digest is not None:need(pin(b)["sha256"]==digest,"candidate source digest")
   return b
  final_runtime,final_units,summary=M.check_sources(m,candidate/"source82"/PREFIX,new_read);need(final_runtime==after["source82"][RP]and len(final_units)==64,"original complete64 gate")
  actual_edges={};unit_rows=[];external=0;old_external=0;newproviders={n:PREFIX+"/"+e["path"]for e,b,u in final_units for n in u["exports"]}
  for(be,bb,bu),(ae,ab,au)in zip(units,final_units):
   path=PREFIX+"/"+be["path"];need(be["name"]==ae["name"]and be["path"]==ae["path"],"original64 order")
   need(set(au["definitions"])==definitions[path]and list(au["exports"])==exports[path],"exact function placement")
   need(set(au["imports"])==set(bu["imports"])|{r["name"]for r in additions if r["owner"]==path},"complete original and explicit added imports")
   support=be["name"]in M.SUPPORT
   if support:need(ab==bb and au==bu,"whole pinned support unit and complete original symbols")
   private=set(au["definitions"])-set(au["exports"])if support else set()
   for n,sig in au["signatures"].items():
    if n in private:need(n in bu["signatures"]and sig==bu["signatures"][n],"exact original support-private ABI")
    elif n in oldp["signatures"]:need(sig==oldp["signatures"][n],"existing ABI")
    elif n in fresh:need(sig==newp["signatures"][n],"new ABI")
    else:need(n in bu["signatures"]and sig==bu["signatures"][n],"unchanged private support ABI")
   for n,body in au["definitions"].items():
    if n in private:need(n in bu["definitions"]and body==bu["definitions"][n],"exact original support-private body")
    elif n in newp["definitions"]:need(body==newp["definitions"][n],"whole aggregate/unit body")
    else:need(n in bu["definitions"]and body==bu["definitions"][n],"whole unchanged private support body")
   if path not in changed_owners:need(ab==bb,"other55 whole units")
   edge=sorted({newproviders[n]for n in au["imports"]});need(edge==plan["edges_after"][path],"fixed complete64 DAG");actual_edges[path]=edge
   old_external+=sum(t.decode()in bu["imports"]for t in M.CALL.findall(bb));external+=sum(t.decode()in au["imports"]for t in M.CALL.findall(ab))
   unit_rows.append(dict(name=be["name"],before=pin(bb),after=pin(ab),signatures_before=len(bu["signatures"]),signatures_after=len(au["signatures"]),instructions=au["instructions"],blocks=au["blocks"],imports_before=sorted(bu["imports"]),imports_after=sorted(au["imports"]),exports_before=bu["exports"],exports_after=au["exports"]))
  need(old_external==I["external_calls"],"original external call census")
  SG=module("_tracked_complex_ssa",here/"NATIVE_SSA_CAPACITY_GUARD.py",cfg["files"]["NATIVE_SSA_CAPACITY_GUARD.py"]);D=module("_tracked_complex_declarations",here/"SSA_DECLARATION_UNIQUENESS.py",cfg["files"]["SSA_DECLARATION_UNIQUENESS.py"])
  ps=SG.verify(M,runtime,units,fixed["SSA_CHECK.original.py"],fixed["SSA_PROFILE.json"]);ns=SG.verify(M,final_runtime,final_units,fixed["SSA_CHECK.original.py"],fixed["SSA_PROFILE.json"])
  need(ps["status"]==ns["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and ns["maximum_highest_slot"]<=2047,"original SSA2047")
  declarations=D.scan(M,final_runtime,final_units);need(declarations["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS"and declarations["aggregate_functions"]==4458 and declarations["unit_function_instances"]==4486,"all4458/4486 declarations")
  OM=module("_tracked_complex_owner_model",here/"OWNER_MODEL.py",cfg["files"]["OWNER_MODEL.py"])
  om=OM.verify(runtime,fixed["OWNER_QUERY_SPEC.json"],fixed["SOURCE_MODEL.original.py"],fixed["ACTUAL_CASE991_SNAPSHOT.json"],fixed["ACTUAL_CASE991_WIRE.json"],fixed["ACTUAL_NAMED_CASES.json"])
  need(om["status"]=="PASS_TRACKED_COMPLEX_OWNER_MODEL_DRAFT"and len(om["graph_lifecycles"])==5 and len(om["named_cases"])==4,"all actual-Owner-derived model populations")
  need(len(om["readonly_controls"])==29 and len(om["view_controls"])==36 and all(len(r["saved_axes_controls"])==13 for r in om["named_cases"]),"existing and55 new controls")
  for n,e in om["complete_real_helpers"].items():need(newp["definitions"][n]==e["whole_utf8"].encode()and pin(newp["definitions"][n])==ident(e),"executed helpers equal final source")
  AM=module("_tracked_complex_adjoint_model",here/"ADJOINT_MODEL.py",cfg["files"]["ADJOINT_MODEL.py"]);am=AM.verify(runtime,fixed["ADJOINT_SPEC.json"],fixed["READ_MODEL.multi.py"])
  need(am["status"]=="PASS_ISOLATED_COMPLEX_VIEW_ADJOINT_SOURCE_MODEL"and am["total_controls"]==1115 and am["legacy_complete_trace_matches"]==745,"full adjoint model")
  for n,r in A["functions"].items():need(newp["definitions"][n]==r["after"]["text"].encode(),"modeled final loop bodies")
  model_proof=zwrite("COMPLETE_OWNER_AND_ADJOINT_MODELS.json.zlib",dict(owner=om,adjoint=am,published93_exact_source_projection=published93,all_executed_owner_helpers_bound_to_final_runtime=True,retained93_native_qualification_transferred=False))
  index=dict(schema="r47.tracked-complex-view-closure.static-source-index.v1",status=STATUS,**{k:newp[k]for k in("functions","blocks","instructions")},external_calls=external,unit_count=64,limits=M.LIMITS,parent_index=dict(path=str(ip),**PARENT),actual_source=True,actual_cold=None,actual_native=None,**endpoints)
  inverse=dict(schema="r47.tracked-complex-view-closure.complete110-inverse.v1",before_index=I,after_index=index,groups={},file_edits=ops,whole_forward_inverse=True)
  for group,directory,count in U.GROUPS:
   inverse["groups"][group]={}
   for n,b in before[group].items():
    a=after[group][n];restored=a
    if group=="source82":
     for e in reversed(ops.get(n,[])):
      aa=e["before"].encode();bb=e["after"].encode();need(restored.count(bb)==1,"unique complete file inverse");restored=restored.replace(bb,aa,1)
    need(restored==b,"complete110 reverse")
    inverse["groups"][group][n]=dict(before=pin(b),after=pin(a),before_utf8=b.decode(),after_utf8=a.decode())
  iv=zwrite("COMPLETE_SOURCE82_CLIENT28_INVERSE.json.zlib",inverse)
  up=write(out/"ORIGINAL64_ABI_AND_DAG_PROOF.json",dict(units=unit_rows,before=old_summary,after=summary,actual_edges=actual_edges,limits=M.LIMITS,relocations=relocation,imports_added=additions,all_moved_bodies_byte_identical=True))
  sp=zwrite("ORIGINAL_NATIVE_SSA_ALL_FUNCTIONS.json.zlib",dict(parent=ps,candidate=ns));dp=zwrite("COMPLETE_DECLARATION_UNIQUENESS.json.zlib",declarations)
  cp=write(out/"COMPLETE_COMPONENT_AND_RELOCATION_BINDING.json",dict(component_orders=orders,models_parent_runtime=pin(runtime),final_runtime=pin(final_runtime),components={k:pin(fixed[n])for k,n in(("owner","OWNER_QUERY_SPEC.json"),("adjoint","ADJOINT_SPEC.json"),("retained","RETAINED93_SPEC.json"))},new_helpers={n:ident(r)for n,r in fresh.items()},relocated_functions=relocation,existing_modified_functions=[dict(name=r["name"],owner=r["owner"],before=r["before_pin"],after=r["after_pin"])for r in rows],unchanged_existing_functions=4441,published93_whole_owner_inverses=published93,aggregate_unchanged_by_ownership_relocation=True))
  for group,directory,count in U.GROUPS:
   for n,e in endpoints[group].items():need(read(e["path"])==after[group][n],"all110 output readback")
  for path,b in inputs.items():need(read(path)==b,"all inputs unchanged")
  need(not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"no Torch")
  changed_files=sorted(n for n in before["source82"]if before["source82"][n]!=after["source82"][n]);need(set(changed_files)=={RP,MP,*changed_owners},"exact11 source files")
  ix=write(out/"STATIC_SOURCE_INDEX.json",index)
  R.update(status=STATUS,source_index=ix,assembly=str(candidate),parent_index=dict(path=str(ip),**PARENT),full_source_inverse=iv,unit_proof=up,native_ssa_proof=sp,declaration_uniqueness_proof=dp,component_proof=cp,model_proof=model_proof,
   all64_original14_passed=True,all_functions_and64_native_ssa_passed=True,all_declarations_unique=True,original_native_ssa_limit=2047,complete82_forward_inverse=True,complete28_forward_inverse=True,all28_clients_unchanged=True,complete_models_passed=True,all_inputs_unchanged=True,
   changed_functions=names,new_functions=sorted(fresh),relocated_functions=sorted(moved),unchanged_function_count=4441,changed_owners=changed_owners,changed_files=changed_files,limits=M.LIMITS,counts_before={k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")},counts_after={k:index[k]for k in("functions","blocks","instructions","external_calls","unit_count")},
   model_summary=dict(owner_readonly_controls=29,view_controls=36,saved_axes_controls=52,complete_actual_owner_graph_lifecycles=5,adjoint_controls=1115,old_adjoint_complete_trace_matches=745),all_inputs={p:pin(b)for p,b in inputs.items()},original100_execution_not_performed=True,lowrank_complex_dispatch_requires_separate_published_component=True)
 except BaseException as e:R.update(status="FAIL_TRACKED_COMPLEX_VIEW_CLOSURE_SOURCE_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();rp=write(out/"REPORT.json",R)
  keys=("source_index","assembly","full_source_inverse","unit_proof","native_ssa_proof","declaration_uniqueness_proof","component_proof","model_proof","model_summary","counts_before","counts_after","changed_functions","new_functions","relocated_functions")
  hp=write(out/"HANDOFF.json",dict(schema="r47.tracked-complex-view-closure.source-handoff.v1",status=R["status"],report=rp,**{k:R.get(k)for k in keys},actual_cold=None,actual_native=None,full_SOURCE_admission=None,original100_native_qualification=None))
  print(json.dumps(dict(status=R["status"],handoff=hp,report=rp),sort_keys=True),flush=True)
 return 0 if R["status"]==STATUS else 1
if __name__=="__main__":raise SystemExit(main())
