"""Compose the public cast bridge, exact Owner/view fixes and two local forwards.
The frozen7f source is read in full. All original64/14/SSA limits remain unchanged.
Bridge whole-owner endpoints are consumed first; local forwarding is applied last.
"""
import argparse,ast,copy,hashlib,itertools,json,lzma,pathlib,re,sys,time,traceback,types,zlib,concurrent.futures
P=pathlib.Path
PARENT={"bytes":37315,"sha256":"7f8557622802f924098f5339b9ac6d6c0826083cea0bd9c01609ea8f8beae238"}
COMMON={"bytes":24886,"sha256":"e1392c237a7cd42d98fa8ab545dc222e023a2008d8f268b36b5dedf38e1a8a98"}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
RP="tools/current_runtime/source/runtime.hepta";MP="tools/current_runtime/source/manifest.json";BP="tools/current_runtime/build.py";PREFIX="tools/current_runtime/source"
STATUS="PASS_LATEST7F_PUBLIC_BRIDGE_COMPLEX_VIEW_AND_FORWARD_SOURCE_ONLY"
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
 R=dict(schema="r47.latest7f-public-bridge-complex-view-forward.source-report.v1",status="STARTING",started_time_ns=time.time_ns(),compiler_executed=False,native_executed=False,Torch_executed=False,old_native_qualification_transferred=False,actual_cold=None,actual_native=None,full_SOURCE_admission=None,original100_native_qualification=None)
 def bind(path,expected=None):
  path=P(path);b=read(path)
  if expected is not None:need(pin(b)==ident(expected),"complete input "+str(path))
  need(str(path)not in inputs or inputs[str(path)]==b,"stable original input");inputs[str(path)]=b;return b
 def module(name,path,expected=None):
  b=bind(path,expected);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(b,m.__file__,"exec"),m.__dict__);return m
 def zwrite(name,value):
  b=value if isinstance(value,bytes)else enc(value);packed=zlib.compress(b,9);need(zlib.decompress(packed)==b,"lossless complete proof")
  return dict(codec="zlib",file=write(out/name,packed),decoded=pin(b))
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("source-only stage forbids processes and network")
 sys.addaudithook(audit)
 try:
  bind(P(__file__).absolute());bind(here/"COMMON_SOURCE.original.py",COMMON)
  cfg=parse(bind(here/"FIXED_INPUTS.json"));fixed={n:bind(here/relative(n),e)for n,e in cfg["files"].items()}
  I=parse(bind(ip,PARENT));need(I==parse(fixed["PARENT_SOURCE_INDEX.json"])and I["unit_count"]==64 and len(I["limits"])==14,"whole frozen7f parent")
  O0=parse(fixed["OWNER_QUERY_SPEC.json"]);O=copy.deepcopy(O0);A=parse(fixed["ADJOINT_SPEC.json"]);C=parse(fixed["RETAINED93_SPEC.json"]);plan=parse(fixed["RELOCATION_PLAN.json"])
  union=parse(fixed["OVERLAP_UNION_SPEC.json"]);bridge=parse(fixed["BRIDGE_PATCH_SPEC.json"]);adapt=parse(fixed["BRIDGE_ADAPTATION.json"]);live=parse(fixed["OWNER_FILL_SPEC.json"]);W=parse(fixed["WRAPPER_SPEC.json"])
  need(len(O["functions"])==9 and len(O["new_helpers"])==3 and len(A["functions"])==2 and len(C["functions"])==3 and len(plan["relocation"])==9,"fixed closure population")
  need(ident(union["parent_index"])==PARENT and ident(union["original_owner_query_spec"])==pin(fixed["OWNER_QUERY_SPEC.json"]),"explicit whole overlap projection")
  need(set(union["functions"])=={"normalization_cast_local_r46_v1","capacity_graph_classification_shared_r46_v1","native_f32_owned_graph_query_r46_v1"},"only three overlapping bodies")
  for name,row in union["functions"].items():
   need(ident(row["original_component_before"])==ident(O0["functions"][name]["before"])and ident(row["original_component_after"])==ident(O0["functions"][name]["after"]),"original component corner")
   O["functions"][name]={key:copy.deepcopy(row[key])for key in("before","after","exact_edits")}
  need(ident(C["parent_source_index"])=={"bytes":38745,"sha256":"41fabec959d6eb9a622b35895c9927d1c51a04d32f29ca171c6b5a9e8bb17ee0"},"original93 provenance retained")
  BT=module("_fixed_public_bridge_transform",here/"BRIDGE_TRANSFORM.py",cfg["files"]["BRIDGE_TRANSFORM.py"])
  BV=module("_fixed_public_bridge_verify",here/"BRIDGE_VERIFY.py",cfg["files"]["BRIDGE_VERIFY.py"])
  LF=module("_fixed_live_owner_apply",here/"OWNER_FILL_APPLY.py",cfg["files"]["OWNER_FILL_APPLY.py"])
  WT=module("_fixed_two_forward_transform",here/"WRAPPER_TRANSFORM.py",cfg["files"]["WRAPPER_TRANSFORM.py"])
  WB=module("_fixed_whole_block_alpha",here/"WRAPPER_BLOCK_ALPHA.py",cfg["files"]["WRAPPER_BLOCK_ALPHA.py"])
  WV=module("_fixed_two_forward_verify",here/"WRAPPER_VERIFY.py",cfg["files"]["WRAPPER_VERIFY.py"])
  WC=module("_fixed_two_forward_controls",here/"WRAPPER_CONTROLS.py",cfg["files"]["WRAPPER_CONTROLS.py"])
  WS=module("_fixed_two_forward_stack",here/"WRAPPER_STACK.py",cfg["files"]["WRAPPER_STACK.py"])
  wrapper_relation=WV.verify_spec(W,WB);wrapper_controls=WC.run(W,WB,WV,WT)
  need(wrapper_relation["status"]=="PASS_TWO_COMPLETE_FORWARDING_RELATIONS_SOURCE_ONLY"and wrapper_controls["positive_count"]==3 and wrapper_controls["negative_count"]==15,"exact wrapper relation and controls")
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
  need(runtime==before["source82"][RP]and oldp["functions"]==4456 and len(units)==64,"current4456/64")
  need(pin(runtime)==ident(union["parent_runtime"]),"actual current overlap parent")
  original_model_parents={key:copy.deepcopy(S["parent_runtime"])for key,S in(("owner",O0),("adjoint",A))}
  for S in(O,A):S["parent_runtime"]=pin(runtime)
  def updated_manifest(files,name):
   result=copy.deepcopy(manifest);p=M.parse_source(files[RP]);need("expected_native_sha256"not in result,"no native qualification transfer")
   result["name"]=name;result["runtime"].update(sha256=pin(files[RP])["sha256"],**{k:p[k]for k in("functions","blocks","instructions")})
   for entry in result["units"]:
    path=PREFIX+"/"+entry["path"]
    if files[path]!=before["source82"][path]:
     need("expected_object_sha256"not in entry,"no object qualification transfer");entry["sha256"]=pin(files[path])["sha256"]
   return result
  def memory_gate(files,metadata,label):
   # An explicit complete byte map is used for intermediate source-only checks.
   # No virtual file is represented as a new physical output.
   root=base/"source82"/PREFIX
   def memory_read(path,digest=None):
    relative_path=PREFIX+"/"+P(path).relative_to(root).as_posix()
    need(relative_path in files,"declared intermediate source path");data=files[relative_path]
    if digest is not None:need(pin(data)["sha256"]==digest,"intermediate source identity")
    return data
   rr,uu,ss=M.check_sources(metadata,root,memory_read)
   need(rr==files[RP]and len(uu)==64,"complete intermediate64 "+label);return rr,uu,ss
  bridge82=BT.apply(before["source82"],bridge,adapt)
  need(BT.apply(bridge82,bridge,adapt,reverse=True)==before["source82"],"entire bridge82 inverse")
  bridge_manifest=updated_manifest(bridge82,"current_public60018_bridge_intermediate_r47_v1");bridge82[MP]=enc(bridge_manifest)
  bridge_runtime,bridge_units,bridge_summary=memory_gate(bridge82,bridge_manifest,"public bridge")
  bridge_proof=BV.verify(M,before["source82"],bridge82,bridge,adapt,units,bridge_units,old_summary,bridge_summary,parse(fixed["BRIDGE_EVIDENCE.json"]))
  owners={PREFIX+"/"+e["path"]:(e,b,u)for e,b,u in units};providers={n:p for p,(_,_,u)in owners.items()for n in u["exports"]}
  rows=[]
  for component,S in(("owner",O),("adjoint",A)):
   for n,r in S["functions"].items():rows.append(dict(name=n,owner=providers[n],component=component,before=r["before"]["text"],after=r["after"]["text"],before_pin=ident(r["before"]),after_pin=ident(r["after"]),edits=r["exact_edits"]))
  complex_names=[r["name"]for r in rows]
  live_row=live["functions"][0]
  need(len(live["functions"])==1 and live_row["name"]=="native_half_cast_fill_audit_r47_v1","one existing F16 Owner selector")
  rows.append(dict(name=live_row["name"],owner=live_row["owner"],component="live_owner",before=live_row["whole_before"],after=live_row["whole_after"],before_pin=live_row["before"],after_pin=live_row["after"],edits=[{"before":live_row["whole_before"],"after":live_row["whole_after"]}]))
  bridge_row=bridge["functions"][0]
  names=[r["name"]for r in rows]+[bridge_row["name"]]+[r["name"]for r in W["pairs"]];fresh=O["new_helpers"]
  need(len(complex_names)==11 and len(set(names))==len(names)==15 and not(set(names)&set(fresh))and not(set(fresh)&set(oldp["definitions"])),"fifteen existing bodies and three new helpers")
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
  for r in C["functions"]:
   name=r["name"];actual=oldp["definitions"][name].decode()
   need(actual==r["whole_after"]and pin(actual.encode())==r["after"]and owners[r["owner"]][2]["definitions"][name].decode()==actual,"existing exact93 endpoint")
   earlier=T.inverse_function(name,actual,C);need(earlier==r["whole_before"]and T.forward_function(name,earlier,C)==actual,"full original93 body inverse")
   published93.append(dict(name=name,owner=r["owner"],original_before=r["before"],actual_after=r["after"],already_exact_after=True,whole_body_inverse=True,whole_original_owner_pins=C["owners"][r["owner"]]))
  for e in C["owner_exact_edits"]:need(e["after"].encode()in before["source82"][e["owner"]],"existing complete93 import")
  live_corner,live_apply_proof=LF.apply({p:body.decode()for p,(_,body,u)in owners.items()},live)
  need(live_apply_proof["function_after"]==live_row["after"]and live_corner[live_row["owner"]].count(live_row["whole_after"])==1,"exact published Owner apply")
  orders=[]
  for order in itertools.permutations(("owner","adjoint","live_owner")):
   text=bridge_runtime.decode()
   for component in order:
    for r in rows:
     if r["component"]==component:need(text.count(r["before"])==1,"dependency-respecting component order");text=text.replace(r["before"],r["after"],1)
   for r in plan["new_helpers"]:text+=fresh[r["name"]]["text"]
   final_text,proof=WT.apply_container(text.encode(),W)
   orders.append(dict(order=["public_bridge",*order,"exact_helpers","two_wrappers_last"],runtime=pin(final_text)))
  need(len({r["runtime"]["sha256"]for r in orders})==1,"six dependency-respecting component orders equal")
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
  # The bridge consumes the frozen whole23/24 before either owner can change.
  for path,data in bridge82.items():
   if data!=before["source82"][path]:replace(path,before["source82"][path],data)
  for r in rows:
   for path in(RP,r["owner"]):replace(path,r["before"],r["after"])
  definitions={PREFIX+"/"+e["path"]:set(u["definitions"])for e,b,u in bridge_units}
  exports={PREFIX+"/"+e["path"]:list(u["exports"])for e,b,u in bridge_units}
  expected_imports={PREFIX+"/"+e["path"]:set(u["imports"])for e,b,u in bridge_units}
  moved=set();relocation=[]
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
   existing=name in expected_imports[owner]
   if existing:
    need(after["source82"][owner].count(decl)==1 and before["source82"][owner].count(decl)==1,"entire exact existing ABI declaration")
   else:
    need(decl not in after["source82"][owner],"fresh named declaration")
    marker=re.search(rb"^exports\([^\n]*\)\n",after["source82"][owner],re.M);need(marker is not None,"import anchor");edit(owner,marker.end(),marker.end(),decl);expected_imports[owner].add(name)
   additions.append(dict(owner=owner,name=name,provider=r["provider"],declaration=decl.decode(),already_present_in_parent=existing))
  # The functional intermediate is checked in full before applying capacity.
  functional_manifest=updated_manifest(after["source82"],"current_bridge_owner_complex_before_forwards_r47_v1")
  replace(MP,after["source82"][MP],enc(functional_manifest))
  functional82=dict(after["source82"]);functional_runtime,functional_units,functional_summary=memory_gate(functional82,functional_manifest,"complete functional composition")
  wrapper_container_proofs=[]
  for path in[RP]+[r["owner"]for r in W["pairs"]]:
   original=after["source82"][path];changed,proof=WT.apply_container(original,W,None if path==RP else path)
   restored,reverse_proof=WT.apply_container(changed,W,None if path==RP else path,True)
   need(restored==original,"complete forwarding-container inverse")
   if path!=RP:proof["local_closure"]=WT.local_closure(changed,W,path)
   wrapper_container_proofs.append(dict(path=path,forward=proof,reverse=reverse_proof));replace(path,original,changed)
  newp=M.parse_source(after["source82"][RP]);need(set(newp["definitions"])==set(oldp["definitions"])|set(fresh),"all original and new definitions")
  expected_bodies={r["name"]:r["after"].encode()for r in rows}
  expected_bodies[bridge_row["name"]]=bridge_row["whole_after"].encode()
  expected_bodies.update({r["name"]:r["after"]["whole_utf8"].encode()for r in W["pairs"]})
  need(set(expected_bodies)==set(names)and len(expected_bodies)==15,"exact fifteen changed existing bodies")
  for n,body in oldp["definitions"].items():
   need(newp["definitions"][n]==expected_bodies.get(n,body)and newp["signatures"][n]==oldp["signatures"][n],"all existing bodies and ABIs")
  need({k:newp[k]for k in("functions","blocks","instructions")}=={"functions":4459,"blocks":44325,"instructions":211196},"exact aggregate counts")
  need(pin(after["source82"][RP])==orders[0]["runtime"],"actual aggregate equals all six permitted orders")
  m=updated_manifest(after["source82"],"current_7f_public_bridge_complex_view_forward_r47_v1");changed_owners=[]
  for e in m["units"]:
   path=PREFIX+"/"+e["path"]
   if after["source82"][path]!=before["source82"][path]:changed_owners.append(path)
  expected_changed_owners={r["owner"]for r in rows}|{r["owner"]for r in W["pairs"]}|{r["path"]for r in adapt["owners"]}|{r["from"]for r in plan["relocation"]}|{r["to"]for r in plan["relocation"]}|{r["owner"]for r in plan["imports_added"]}|{r["owner"]for r in plan["new_helpers"]}
  need(set(changed_owners)==expected_changed_owners,"exact composed owner population")
  replace(MP,after["source82"][MP],enc(m));candidate=out/"candidate";endpoints={}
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
  expected_providers={n:p for p,nn in exports.items()for n in nn};need(newproviders==expected_providers,"all exact export providers")
  for r in additions:need(newproviders[r["name"]]==r["provider"],"exact relocated/new import provider")
  for r in C["functions"]:need(newp["definitions"][r["name"]]==r["whole_after"].encode(),"all three existing93 bodies unchanged")
  for(be,bb,bu),(ae,ab,au)in zip(units,final_units):
   path=PREFIX+"/"+be["path"];need(be["name"]==ae["name"]and be["path"]==ae["path"],"original64 order")
   need(set(au["definitions"])==definitions[path]and list(au["exports"])==exports[path],"exact function placement")
   need(set(au["imports"])==expected_imports[path],"complete bridge and explicit additional imports")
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
   if path not in changed_owners:need(ab==bb,"all unmodified whole units")
   edge=sorted({newproviders[n]for n in au["imports"]})
   need(edge==sorted({expected_providers[n]for n in expected_imports[path]}),"complete current-parent derived64 DAG");actual_edges[path]=edge
   old_external+=sum(t.decode()in bu["imports"]for t in M.CALL.findall(bb));external+=sum(t.decode()in au["imports"]for t in M.CALL.findall(ab))
   unit_rows.append(dict(name=be["name"],before=pin(bb),after=pin(ab),signatures_before=len(bu["signatures"]),signatures_after=len(au["signatures"]),instructions=au["instructions"],blocks=au["blocks"],imports_before=sorted(bu["imports"]),imports_after=sorted(au["imports"]),exports_before=bu["exports"],exports_after=au["exports"]))
  need(old_external==I["external_calls"],"original external call census")
  stack_proof=WS.verify(M,functional_units,final_units,W,before["source82"]["tools/stack_budget/inspect_stack.py"],parent_cold=None)
  need(stack_proof["status"]=="PASS_COMPLETE64_SOURCE_STACK_UPPER_BOUND_ONLY"and stack_proof["new_native_qualification"]is None,"new exact source stack bound without old cold transfer")
  SG=module("_tracked_complex_ssa",here/"NATIVE_SSA_CAPACITY_GUARD.py",cfg["files"]["NATIVE_SSA_CAPACITY_GUARD.py"]);D=module("_tracked_complex_declarations",here/"SSA_DECLARATION_UNIQUENESS.py",cfg["files"]["SSA_DECLARATION_UNIQUENESS.py"])
  ps=SG.verify(M,runtime,units,fixed["SSA_CHECK.original.py"],fixed["SSA_PROFILE.json"]);ns=SG.verify(M,final_runtime,final_units,fixed["SSA_CHECK.original.py"],fixed["SSA_PROFILE.json"])
  need(ps["status"]==ns["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and ns["maximum_highest_slot"]<=2047,"original SSA2047")
  declarations=D.scan(M,final_runtime,final_units);need(declarations["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS"and declarations["aggregate_functions"]==4459 and declarations["unit_function_instances"]==4487,"all4459/4487 declarations")
  # Recorded component models retain their model-only scopes.
  br=parse(fixed["BRIDGE_MODEL_REPORT.json"]);ba=parse(fixed["BRIDGE_MODEL_ACTUAL.json"])
  need(br["status"]=="PASS_BOUNDED_COMPLETE_COMMAND_DISPATCH_AND_PUBLICATION_MODEL_ONLY"and ba["status"]=="PASS_ORIGINAL80232_640_22_COMMAND_MODEL_ONLY","recorded bridge model terminals")
  need(ident(ba["report"])==pin(fixed["BRIDGE_MODEL_REPORT.json"])and ba["counts"]=={"wire_descriptor_states":80232,"callee_contract_states":640,"negative_controls":22},"complete bridge recorded population")
  need(br["wire_descriptor_states"]==80232 and br["callee_contract_states"]==640 and len(br["negative_controls"])==22,"full bridge model counts")
  need(br["inputs"]["PATCH_SPEC.json"]==pin(fixed["BRIDGE_PATCH_SPEC.json"])and br["inverse"]["complete_function_after"]==bridge_row["after"],"same exact modeled command")
  bridge_trace=zlib.decompress(fixed["BRIDGE_MODEL_TRACE.zlib"])
  need(pin(fixed["BRIDGE_MODEL_TRACE.zlib"])==br["transcript"]["compressed"]and pin(bridge_trace)==br["transcript"]["uncompressed"]and bridge_trace.count(b"\n")==br["transcript"]["rows"],"entire original80894 bridge transcript")
  del bridge_trace
  lr=parse(fixed["OWNER_FILL_MODEL_REPORT.json"]);la=parse(fixed["OWNER_FILL_MODEL_ACTUAL.json"])
  need(lr["status"]=="PASS_BOUNDED_COMPLETE_SELECTOR_AND_CALL_TRACE_MODEL_ONLY"and lr["states"]==39672 and len(lr["mutations"])==16 and len(lr["apply_negative_controls"])==8,"complete recorded Owner selector model")
  need(ident(la["files"]["model-report"])==pin(fixed["OWNER_FILL_MODEL_REPORT.json"])and ident(la["files"]["PATCH_SPEC.json"])==pin(fixed["OWNER_FILL_SPEC.json"])and ident(la["files"]["APPLY.py"])==pin(fixed["OWNER_FILL_APPLY.py"]),"recorded exact Owner model inputs")
  need(lr["actual_apply"]["function_after"]==live_row["after"]and lr["actual_parent"]["sha256"]==PARENT["sha256"]and lr["high_branch_and_tail_byte_preserved"]is True,"same current-parent Owner predicate")
  live_trace=lzma.decompress(fixed["OWNER_FILL_MODEL_COMPLETE.xz"])
  need(pin(fixed["OWNER_FILL_MODEL_COMPLETE.xz"])==ident(lr["complete_model_xz"])and pin(live_trace)==ident(lr["complete_model"])==lr["full_records"],"entire original39672 Owner model")
  del live_trace
  for record in(br,ba,lr,la):
   need(record["compiler_executed"]is False and record["native_executed"]is False,"recorded models retain their execution boundary")
  recorded_models=dict(bridge_report=pin(fixed["BRIDGE_MODEL_REPORT.json"]),bridge_actual=pin(fixed["BRIDGE_MODEL_ACTUAL.json"]),bridge_complete_trace=br["transcript"],live_owner_report=pin(fixed["OWNER_FILL_MODEL_REPORT.json"]),live_owner_actual=pin(fixed["OWNER_FILL_MODEL_ACTUAL.json"]),live_owner_complete_trace=lr["complete_model"],both_model_reports_preserved_without_reexecution=True,native_qualification_transferred=False)
  DM=module("_latest_half_complex_domain_model",here/"DOMAIN_MODEL.py",cfg["files"]["DOMAIN_MODEL.py"])
  domain_report,domain_records=DM.verify(runtime,fixed["OVERLAP_UNION_SPEC.json"],fixed["OWNER_QUERY_SPEC.json"],fixed["SOURCE_MODEL.original.py"])
  need(domain_report["status"]=="PASS_EXACT_BLOCK_DOMAIN_AND_TRACE_MODEL_ONLY"and len(domain_report["negative_controls"])==8 and domain_report["old_half_domain_outputs_and_read_traces_preserved"]is True and domain_report["high_complex_view_domain_not_added"]is True,"whole actual old-half/new-lowcomplex domain proof")
  need(pin(domain_records)==domain_report["full_records"],"complete domain records")
  domain_records_pin=zwrite("COMPLETE_HALF_AND_LOW_COMPLEX_DOMAIN_RECORDS.json.zlib",domain_records)
  domain_pin=write(out/"HALF_AND_LOW_COMPLEX_DOMAIN_MODEL.json",domain_report)
  # Explicit model-specific baselines retain every other final function.
  # Neither is represented as an actual historical source endpoint.
  owner_baseline=final_runtime
  for name,row in O["functions"].items():
   need(owner_baseline.count(row["after"]["text"].encode())==1,"exact modeled Owner inverse")
   owner_baseline=owner_baseline.replace(row["after"]["text"].encode(),row["before"]["text"].encode(),1)
  for name,row in fresh.items():
   need(owner_baseline.count(row["text"].encode())==1,"exact fresh model helper removal");owner_baseline=owner_baseline.replace(row["text"].encode(),b"",1)
  model_owner=copy.deepcopy(O);model_owner["parent_runtime"]=pin(owner_baseline);model_owner_raw=enc(model_owner)
  reconstructed=owner_baseline
  for name,row in model_owner["functions"].items():reconstructed=reconstructed.replace(row["before"]["text"].encode(),row["after"]["text"].encode(),1)
  for row in plan["new_helpers"]:reconstructed+=fresh[row["name"]]["text"].encode()
  need(reconstructed==final_runtime,"complete final runtime reconstructed from Owner model projection")
  X=parse(fixed["OWNER_MODEL_CONTROL_INVERSE.json"]);oc=fixed["OWNER_MODEL.original.py"];nc=fixed["OWNER_MODEL.py"]
  need(X["before"]["whole_utf8"].encode()==oc and X["after"]["whole_utf8"].encode()==nc and ident(X["before"])==pin(oc)and ident(X["after"])==pin(nc),"whole model population control inverse")
  text=oc.decode()
  for e in X["edits"]:need(text.count(e["before"])==1,"unique model control edit");text=text.replace(e["before"],e["after"],1)
  need(text.encode()==nc,"whole model forward")
  for e in reversed(X["edits"]):need(text.count(e["after"])==1,"unique model control inverse");text=text.replace(e["after"],e["before"],1)
  need(text.encode()==oc and len(X["edits"])==1,"whole original model restored")
  OM=module("_tracked_complex_owner_model",here/"OWNER_MODEL.py",cfg["files"]["OWNER_MODEL.py"])
  om=OM.verify(owner_baseline,model_owner_raw,fixed["SOURCE_MODEL.original.py"],fixed["ACTUAL_CASE991_SNAPSHOT.json"],fixed["ACTUAL_CASE991_WIRE.json"],fixed["ACTUAL_NAMED_CASES.json"])
  need(om["status"]=="PASS_TRACKED_COMPLEX_OWNER_MODEL_DRAFT"and len(om["graph_lifecycles"])==5 and len(om["named_cases"])==4,"all actual-Owner-derived model populations")
  need(len(om["readonly_controls"])==29 and len(om["view_controls"])==36 and all(len(r["saved_axes_controls"])==13 for r in om["named_cases"]),"existing and55 new controls")
  for n,e in om["complete_real_helpers"].items():need(newp["definitions"][n]==e["whole_utf8"].encode()and pin(newp["definitions"][n])==ident(e),"executed helpers equal final source")
  adjoint_baseline=final_runtime
  for name,row in A["functions"].items():
   need(adjoint_baseline.count(row["after"]["text"].encode())==1,"exact adjoint model inverse");adjoint_baseline=adjoint_baseline.replace(row["after"]["text"].encode(),row["before"]["text"].encode(),1)
  model_adjoint=copy.deepcopy(A);model_adjoint["parent_runtime"]=pin(adjoint_baseline);model_adjoint_raw=enc(model_adjoint)
  reconstructed=adjoint_baseline
  for name,row in A["functions"].items():reconstructed=reconstructed.replace(row["before"]["text"].encode(),row["after"]["text"].encode(),1)
  need(reconstructed==final_runtime,"complete final runtime reconstructed from adjoint model projection")
  AM=module("_tracked_complex_adjoint_model",here/"ADJOINT_MODEL.py",cfg["files"]["ADJOINT_MODEL.py"]);am=AM.verify(adjoint_baseline,model_adjoint_raw,fixed["READ_MODEL.multi.py"])
  need(am["status"]=="PASS_ISOLATED_COMPLEX_VIEW_ADJOINT_SOURCE_MODEL"and am["total_controls"]==1115 and am["legacy_complete_trace_matches"]==745,"full adjoint model")
  for n,r in A["functions"].items():need(newp["definitions"][n]==r["after"]["text"].encode(),"modeled final loop bodies")
  for n,r in am["primitives"].items():need(newp["definitions"][n]==r["whole_utf8"].encode(),"each explicit primitive body bound to final source")
  projections=dict(original_model_parents=original_model_parents,owner_baseline=pin(owner_baseline),owner_effective_spec=write(out/"MODEL_OWNER_EFFECTIVE_SPEC.json",model_owner_raw),adjoint_baseline=pin(adjoint_baseline),adjoint_effective_spec=write(out/"MODEL_ADJOINT_EFFECTIVE_SPEC.json",model_adjoint_raw),complete_final_runtime=pin(final_runtime),both_projected_baselines_reconstruct_final_runtime=True,projections_are_not_observed_historical_endpoints=True,all_executed_helpers_bound_to_final_runtime=True)
  model_proof=zwrite("COMPLETE_OWNER_AND_ADJOINT_MODELS.json.zlib",dict(owner=om,adjoint=am,model_projections=projections,published93_exact_source_projection=published93,domain_model=domain_pin,domain_records=domain_records_pin,previous_exact_component_models=recorded_models,all_executed_owner_helpers_bound_to_final_runtime=True,retained93_native_qualification_transferred=False))
  index=dict(schema="r47.latest7f-public-bridge-complex-view-forward.static-source-index.v1",status=STATUS,**{k:newp[k]for k in("functions","blocks","instructions")},external_calls=external,unit_count=64,limits=M.LIMITS,parent_index=dict(path=str(ip),**PARENT),actual_source=True,actual_cold=None,actual_native=None,**endpoints)
  inverse=dict(schema="r47.latest7f-public-bridge-complex-view-forward.complete110-inverse.v1",before_index=I,after_index=index,groups={},file_edits=ops,whole_forward_inverse=True)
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
  bridge_pin=zwrite("PUBLIC_BRIDGE_COMPLETE64_PROOF.json.zlib",bridge_proof)
  wrapper_pin=zwrite("TWO_FORWARD_RELATION_AND_STACK.json.zlib",dict(relation=wrapper_relation,controls=wrapper_controls,containers=wrapper_container_proofs,stack=stack_proof,complete_before_functional_runtime=pin(functional_runtime),complete_after_runtime=pin(final_runtime),source_before_summary=functional_summary,source_after_summary=summary,parent_cold_not_reused=True))
  up=write(out/"ORIGINAL64_ABI_AND_DAG_PROOF.json",dict(units=unit_rows,before=old_summary,after=summary,actual_edges=actual_edges,limits=M.LIMITS,complex_relocations=relocation,bridge_relocation=bridge["relocations"][0],imports_added=additions,all_moved_bodies_byte_identical=True,bridge_intermediate=bridge_pin,forwarding_source_proof=wrapper_pin))
  sp=zwrite("ORIGINAL_NATIVE_SSA_ALL_FUNCTIONS.json.zlib",dict(parent=ps,candidate=ns));dp=zwrite("COMPLETE_DECLARATION_UNIQUENESS.json.zlib",declarations)
  modified_records=[dict(name=name,owner=providers[name],before=pin(oldp["definitions"][name]),after=pin(newp["definitions"][name]))for name in names]
  cp=write(out/"COMPLETE_COMPONENT_AND_RELOCATION_BINDING.json",dict(component_orders=orders,order_constraints=["public bridge precedes mutations of its fixed whole owners","both forwarding wrappers follow all functional edits"],actual_parent_runtime=pin(runtime),final_runtime=pin(final_runtime),components={key:pin(fixed[n])for key,n in(("owner","OWNER_QUERY_SPEC.json"),("overlap_union","OVERLAP_UNION_SPEC.json"),("adjoint","ADJOINT_SPEC.json"),("retained","RETAINED93_SPEC.json"),("live_owner","OWNER_FILL_SPEC.json"),("public_bridge","BRIDGE_PATCH_SPEC.json"),("bridge_adaptation","BRIDGE_ADAPTATION.json"),("wrappers","WRAPPER_SPEC.json"))},new_helpers={n:ident(r)for n,r in fresh.items()},complex_relocated_functions=relocation,bridge_relocated_function=bridge["relocations"][0],existing_modified_functions=modified_records,unchanged_existing_functions=4441,existing93_body_inverses=published93,live_owner_original_apply=live_apply_proof,model_projections=projections,recorded_component_models=recorded_models,domain_model=domain_pin,domain_records=domain_records_pin,bridge_intermediate=bridge_pin,forwarding_proof=wrapper_pin,aggregate_unchanged_by_ownership_relocation=True))
  for group,directory,count in U.GROUPS:
   for n,e in endpoints[group].items():need(read(e["path"])==after[group][n],"all110 output readback")
  for path,b in inputs.items():need(read(path)==b,"all inputs unchanged")
  need(not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"no Torch")
  changed_files=sorted(n for n in before["source82"]if before["source82"][n]!=after["source82"][n]);need(set(changed_files)=={RP,MP,*changed_owners},"exact composed source file population")
  ix=write(out/"STATIC_SOURCE_INDEX.json",index)
  R.update(status=STATUS,source_index=ix,assembly=str(candidate),parent_index=dict(path=str(ip),**PARENT),full_source_inverse=iv,unit_proof=up,native_ssa_proof=sp,declaration_uniqueness_proof=dp,component_proof=cp,model_proof=model_proof,
   public_bridge_proof=bridge_pin,forwarding_proof=wrapper_pin,domain_proof=domain_pin,domain_records=domain_records_pin,recorded_component_models=recorded_models,permitted_component_orders=orders,existing93_identified_without_reapplication=True,all64_original14_passed=True,all_functions_and64_native_ssa_passed=True,all_declarations_unique=True,original_native_ssa_limit=2047,complete82_forward_inverse=True,complete28_forward_inverse=True,all28_clients_unchanged=True,complete_models_passed=True,all_inputs_unchanged=True,
   changed_functions=names,new_functions=sorted(fresh),relocated_functions=sorted(moved|{bridge["relocations"][0]["name"]}),complex_relocated_functions=sorted(moved),unchanged_function_count=4441,changed_owners=changed_owners,changed_files=changed_files,limits=M.LIMITS,counts_before={k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")},counts_after={k:index[k]for k in("functions","blocks","instructions","external_calls","unit_count")},
   model_summary=dict(owner_readonly_controls=29,view_controls=36,saved_axes_controls=52,complete_actual_owner_graph_lifecycles=5,adjoint_controls=1115,old_adjoint_complete_trace_matches=745,exact_domain_controls=domain_report["total_controls"],exact_domain_negative_controls=8,previous_bridge_states=80232,previous_bridge_contract_states=640,previous_bridge_negative_controls=22,previous_owner_states=39672,wrapper_positive_controls=3,wrapper_negative_controls=15),all_inputs={p:pin(b)for p,b in inputs.items()},original100_execution_not_performed=True,lowrank_complex_dispatch_present_in_fixed_parent=True,public60018_bridge_applied=True,all_new_native_scores=None)
 except BaseException as e:R.update(status="FAIL_LATEST7F_PUBLIC_BRIDGE_COMPLEX_VIEW_AND_FORWARD_SOURCE_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();rp=write(out/"REPORT.json",R)
  keys=("source_index","assembly","full_source_inverse","unit_proof","native_ssa_proof","declaration_uniqueness_proof","component_proof","model_proof","public_bridge_proof","forwarding_proof","domain_proof","domain_records","model_summary","counts_before","counts_after","changed_functions","new_functions","relocated_functions")
  hp=write(out/"HANDOFF.json",dict(schema="r47.latest7f-public-bridge-complex-view-forward.source-handoff.v1",status=R["status"],report=rp,**{k:R.get(k)for k in keys},actual_cold=None,actual_native=None,full_SOURCE_admission=None,original100_native_qualification=None))
  print(json.dumps(dict(status=R["status"],handoff=hp,report=rp),sort_keys=True),flush=True)
 return 0 if R["status"]==STATUS else 1
if __name__=="__main__":raise SystemExit(main())
