"""Compose fixed native fixes for original half/BF16 backward, fill and graph failures.
The original 64-unit/14-limit builder and native SSA checker are unchanged.
All product edits, imports, models and original inputs are exactly bound.
"""
import argparse,ast,copy,hashlib,itertools,json,lzma,os,pathlib,re,stat,sys,time,traceback,types,zlib
P=pathlib.Path
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
RP="tools/current_runtime/source/runtime.hepta"
MP="tools/current_runtime/source/manifest.json"
BP="tools/current_runtime/build.py"
PREFIX="tools/current_runtime/source"
PARENT={"bytes":38749,"sha256":"0fd887340b4783b9b41c4f40eaf902f7184900f8ff682b592e8878e085253770"}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
COMPOSITION={"bytes":158245,"sha256":"716541df076de7341857eedf6c4508f43516495e50f98b542e5ea774772da2b7"}
STATUS="PASS_COMPOSED_HALF_BACKWARD_FILL_AND_OWNED_QUERY_SOURCE_ONLY"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def relative(s):
 p=P(s);need(s and str(p)==s and not p.is_absolute() and ".."not in p.parts,"normalized relative path");return p
def read(path):
 p=P(path);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute nonsymbolic path")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input");b=f.read();c=os.fstat(f.fileno())
 d=p.lstat();need(all(getattr(a,k)==getattr(c,k)==getattr(d,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable whole read");return b
def write(path,b):
 if not isinstance(b,bytes):b=enc(b)
 need(not any(x.is_symlink()for x in(path,*path.parents)),"nonsymbolic output")
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(path)==b,"whole output readback");return dict(path=str(path),**pin(b))

def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("--base-assembly",type=P,required=True);ap.add_argument("--base-index",type=P,required=True);ap.add_argument("--output",type=P,required=True);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated original interpreter")
 here=P(__file__).absolute().parent;base=a.base_assembly.absolute();ip=a.base_index.absolute();out=a.output.absolute()
 need(base.is_dir()and not any(p.is_symlink()for p in(base,*base.parents)),"real base assembly")
 need(not out.exists()and out!=base and out not in base.parents and base not in out.parents and here not in out.parents,"fresh separate output")
 out.mkdir(parents=True)
 R=dict(schema="r47.composed-half-backward-fill-query.source-report.v1",status="STARTING",started_time_ns=time.time_ns(),compiler_executed=False,native_executed=False,Torch_executed=False,actual_cold=None,actual_native=None,full_SOURCE_admission=None,old_native_qualification_transferred=False)
 inputs={}
 def bind(p,e=None):
  p=P(p);b=read(p)
  if e is not None:need(pin(b)==ident(e),"whole fixed input "+str(p))
  need(str(p)not in inputs or inputs[str(p)]==b,"input did not change");inputs[str(p)]=b;return b
 def zwrite(name,obj):
  b=enc(obj);packed=zlib.compress(b,9);need(zlib.decompress(packed)==b,"lossless compressed proof")
  return dict(codec="zlib",file=write(out/name,packed),decoded=pin(b))
 def load_module(name,path,expected=None):
  raw=bind(path,expected);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
  exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
 def no_process(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("source-only gate forbids new processes or network")
 sys.addaudithook(no_process)
 try:
  bind(P(__file__).absolute())
  Q=parse(bind(here/"COMPOSITION.json",COMPOSITION))
  need(Q["schema"]=="r47.fixed-half-backward-fill-query.composition.v1"and Q["parent_index"]==PARENT,"frozen composition")
  I=parse(bind(ip,PARENT));need(I["schema"]=="r47.half-saved-query-and-view-release-source.v1"and I["unit_count"]==64 and len(I["limits"])==14,"exact source0fd/64/14 parent")
  original_specs={role:parse(bind(here/relative(row["file"]),row))for role,row in Q["original_specs"].items()}
  before={}
  for group,directory,count in GROUPS:
   need(len(I[group])==count,"complete original population")
   root=base/directory;actual={p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}
   need(actual==set(I[group]),"exact original member set")
   before[group]={n:bind(root/relative(n),e)for n,e in I[group].items()}
  need(pin(before["source82"][BP])==BUILDER,"original complete builder")
  M=load_module("_fixed_original_builder",base/"source82"/BP,BUILDER)
  need(M.LIMITS==I["limits"],"all14 original limits")
  manifest=parse(before["source82"][MP]);need(enc(manifest)==before["source82"][MP],"canonical original manifest")
  def old_read(path,digest=None):
   b=bind(path)
   if digest is not None:need(pin(b)["sha256"]==digest,"original source digest")
   return b
  runtime,units,parent_summary=M.check_sources(manifest,base/"source82"/PREFIX,old_read)
  need(runtime==before["source82"][RP]and len(units)==64,"complete original source check")
  oldp=M.parse_source(runtime);need(oldp["functions"]==I["functions"]==4453,"all4453 original definitions")
  old_units={PREFIX+"/"+e["path"]:(e,b,u)for e,b,u in units}
  rows=Q["functions"];newrows=Q["added_functions"]
  names=[r["name"]for r in rows];fresh=[r["name"]for r in newrows]
  need(len(names)==len(set(names))and len(fresh)==len(set(fresh))and not(set(names)&set(fresh)),"unique changed/new bodies")
  need(len(rows)==Q["changed_function_count"]and len(newrows)==Q["added_function_count"],"fixed complete function population")
  for r in rows:
   n=r["name"];owner=r["owner"];old=r["before"]["whole_utf8"].encode();new=r["after"]["whole_utf8"].encode()
   need(pin(old)==ident(r["before"])and pin(new)==ident(r["after"]),"complete source body identities")
   need(oldp["definitions"][n]==old and old_units[owner][2]["definitions"][n]==old,"current actual aggregate/unit preimage")
   x=old.decode()
   for e in r["edits"]:need(x.count(e["before"])==1,"unique exact edit");x=x.replace(e["before"],e["after"],1)
   need(x.encode()==new,"full forward body")
   for e in reversed(r["edits"]):need(x.count(e["after"])==1,"unique exact inverse");x=x.replace(e["after"],e["before"],1)
   need(x.encode()==old,"full inverse body")
  for r in newrows:
   need(r["name"]not in oldp["definitions"]and r["owner"]in old_units,"one new declared helper")
   need(pin(r["whole_utf8"].encode())==ident(r),"full new helper body")
  QV=load_module("_composition_model_adapter",here/"VERIFY_MODELS.py",Q["model_adapter"])
  QV.verify_specs(original_specs,Q)
  order_groups=Q["application_groups"]
  need(set(order_groups)=={r["origin"]for r in rows+newrows},"exact origin groups")
  def apply(source,order,reverse=False):
   result=dict(source)
   for origin in order:
    selected=[r for r in rows if r["origin"]==origin]
    if reverse:selected=list(reversed(selected))
    for r in selected:
     x=r["after"if reverse else"before"]["whole_utf8"].encode();y=r["before"if reverse else"after"]["whole_utf8"].encode()
     for p in(RP,r["owner"]):
      need(result[p].count(x)==1,"one complete body in container");prior=result[p];result[p]=prior.replace(x,y,1);need(result[p].replace(y,x,1)==prior,"whole container reverse")
   return result
  product=None;order_proof=[]
  for order in itertools.permutations(order_groups):
   current=apply(before["source82"],order)
   if product is None:product=current
   else:need(current==product,"all group application orders equal")
   need(apply(current,tuple(reversed(order)),True)==before["source82"],"all group inverse orders exact")
   order_proof.append(list(order))
  after={g:dict(v)for g,v in before.items()};after["source82"]=product
  client_spec=original_specs["warnings"];client_methods={}
  need(ident(client_spec["parent_index"])==PARENT and client_spec["native_request_order_unchanged"]is True,"exact warning parent and request contract")
  for group,directory in(("client14","client14"),("canonical_client14","canonical-client14")):
   row=client_spec["edits"][directory];name="heptatorch/_tensor.py";raw=before[group][name]
   need(pin(raw)==ident(row["before"]),"whole original Tensor client")
   changes=row["edits"];need([e["method"]for e in changes]==["from_bytes","to_bytes"],"exact two methods in each client")
   current=raw.decode()
   for edit in changes:
    need(current.count(edit["before_utf8"])==1,"one whole original client method");current=current.replace(edit["before_utf8"],edit["after_utf8"],1)
   final_client=current.encode();need(pin(final_client)==ident(row["after"]),"whole fixed warning client endpoint")
   for edit in reversed(changes):
    need(current.count(edit["after_utf8"])==1,"one whole inverse client method");current=current.replace(edit["after_utf8"],edit["before_utf8"],1)
   need(current.encode()==raw,"whole client exact reverse");after[group][name]=final_client;client_methods[group]=changes
  for row in Q["original_regression_inputs"]:bind(row["path"],row)
  owner_exports={};owner_suffix={};owner_declarations={}
  for owner in sorted({r["owner"]for r in newrows}):
   additions=[r for r in newrows if r["owner"]==owner];u=old_units[owner][2]
   old=("exports("+",".join(u["exports"])+")\n").encode();new=("exports("+",".join(u["exports"]+[r["name"]for r in additions])+")\n").encode()
   need(after["source82"][owner].count(old)==1,"exact original owner exports")
   suffix=b"".join(r["whole_utf8"].encode()for r in additions)
   after["source82"][owner]=after["source82"][owner].replace(old,new,1)+suffix
   owner_exports[owner]=(old,new);owner_suffix[owner]=suffix
  runtime_suffix=b"".join(r["whole_utf8"].encode()for r in newrows);after["source82"][RP]+=runtime_suffix
  newp=M.parse_source(after["source82"][RP])
  need(set(newp["definitions"])==set(oldp["definitions"])|set(fresh),"no undeclared added/removed body")
  replacement={r["name"]:r["after"]["whole_utf8"].encode()for r in rows}
  for n,b in oldp["definitions"].items():
   need(newp["definitions"][n]==replacement.get(n,b),"all untouched original function bytes")
   need(newp["signatures"][n]==oldp["signatures"][n],"all original aggregate ABIs")
  for r in newrows:need(newp["definitions"][r["name"]]==r["whole_utf8"].encode(),"exact new helper bytes")
  for owner,plan in Q["import_changes"].items():
   raw=after["source82"][owner];changes=[]
   if plan.get("replacements"):
    removed=[];added=[]
    for old_text,new_text in plan["replacements"]:
     old=old_text.encode();new=new_text.encode();om=M.HEADER.fullmatch(old);nm=M.HEADER.fullmatch(new)
     need(om is not None and nm is not None and om[5]==nm[5]==b"external()","whole precise import replacement")
     on=om[1].decode();nn=nm[1].decode()
     need(on in old_units[owner][2]["imports"]and nn not in old_units[owner][2]["signatures"]and M.signature(nm)==newp["signatures"][nn],"one existing-to-exact-native import swap")
     need(raw.count(old)==1 and new not in raw,"unique whole declaration swap")
     at=raw.index(old);raw=raw.replace(old,new,1);changes.append(dict(operation="replace",old_name=on,new_name=nn,offset=at,before_utf8=old_text,after_utf8=new_text))
     removed.append(on);added.append(nn)
    need(removed==plan["remove"]and added==plan["add"],"entire declared swap population")
    after["source82"][owner]=raw;owner_declarations[owner]=changes
    continue
   for name in plan["remove"]:
    need(name in old_units[owner][2]["imports"],"explicit existing import removal")
    matches=[m[0]for m in M.HEADER.finditer(raw)if m[1].decode()==name and m[5]==b"external()"]
    need(len(matches)==1 and raw.count(matches[0])==1,"one whole existing declaration")
    declaration=matches[0];at=raw.index(declaration);raw=raw.replace(declaration,b"",1);changes.append(dict(operation="remove",name=name,offset=at,whole_utf8=declaration.decode()))
   for name in plan["add"]:
    need(name not in old_units[owner][2]["signatures"]and name in newp["definitions"],"precisely declared new import")
    h=M.HEADER.match(newp["definitions"][name]);need(h is not None and h[5].startswith(b"entry("),"whole defined native ABI")
    declaration=h[0][:h.start(5)]+b"external()\n"
    hm=M.HEADER.fullmatch(declaration);need(hm is not None and M.signature(hm)==newp["signatures"][name],"exact external ABI")
    at=raw.index(b")\n",raw.index(b"exports("))+2
    raw=raw[:at]+declaration+raw[at:];changes.append(dict(operation="add",name=name,offset=at,whole_utf8=declaration.decode()))
   after["source82"][owner]=raw;owner_declarations[owner]=changes
  for owner in sorted({r["owner"]for r in rows+newrows}|set(Q["import_changes"])):
   parsed=M.parse_source(after["source82"][owner],unit=True);old=old_units[owner][2]
   new_names={r["name"]for r in newrows if r["owner"]==owner};plan=Q["import_changes"].get(owner,dict(add=[],remove=[]))
   need(set(parsed["imports"])==(set(old["imports"])-set(plan["remove"]))|set(plan["add"]),"exact owner import population")
   for n,sig in parsed["imports"].items():need(sig==newp["signatures"][n]if n in newp["signatures"]else sig==old["imports"][n],"every import exact original ABI")
   need(set(parsed["definitions"])==set(old["definitions"])|new_names,"one actual owner for every new helper")
   need(set(parsed["exports"])==set(old["exports"])|new_names,"complete exact owner exports")
  delta=Q["expected_delta"]
  for k in("functions","blocks","instructions"):need(newp[k]==I[k]+delta[k],"exact aggregate delta "+k)
  m=copy.deepcopy(manifest);need("expected_native_sha256"not in m,"no native qualification copied")
  m["name"]="current96_composed_half_backward_fill_query_r47_v1"
  m["runtime"].update(sha256=pin(after["source82"][RP])["sha256"],**{k:newp[k]for k in("functions","blocks","instructions")})
  changed_owners={p for p in old_units if before["source82"][p]!=after["source82"][p]}
  need(changed_owners==set(Q["changed_owners"]),"exact expected changed owners")
  for e in m["units"]:
   p=PREFIX+"/"+e["path"]
   if p in changed_owners:need("expected_object_sha256"not in e,"no reused owner object");e["sha256"]=pin(after["source82"][p])["sha256"]
  after["source82"][MP]=enc(m)
  reversed_manifest=copy.deepcopy(m);reversed_manifest["name"]=manifest["name"];reversed_manifest["runtime"]=copy.deepcopy(manifest["runtime"])
  for e,old in zip(reversed_manifest["units"],manifest["units"]):
   need({k:v for k,v in e.items()if k!="sha256"}=={k:v for k,v in old.items()if k!="sha256"},"only exact owner manifest digest changed")
   if PREFIX+"/"+e["path"]in changed_owners:e["sha256"]=old["sha256"]
  need(enc(reversed_manifest)==before["source82"][MP],"whole manifest reverse")

  candidate=out/"candidate";endpoints={}
  for group,directory,count in GROUPS:
   endpoints[group]={}
   for n,b in after[group].items():
    if group!="source82":
     ast.parse(b,n)
     if n!="heptatorch/_tensor.py":need(b==before[group][n],"other26 original clients unchanged")
    endpoints[group][n]=write(candidate/directory/relative(n),b)
  def current_read(path,digest=None):
   b=read(path)
   if digest is not None:need(pin(b)["sha256"]==digest,"candidate builder source digest")
   return b
  final_runtime,final_units,summary=M.check_sources(m,candidate/"source82"/PREFIX,current_read)
  need(final_runtime==after["source82"][RP]and len(final_units)==64,"all64 original strict unit gate")
  expected_dependencies=copy.deepcopy(parent_summary["module_dependencies"])
  for owner,plan in Q["dependency_changes"].items():
   need(owner in expected_dependencies,"one existing owner dependency projection")
   old=set(expected_dependencies[owner]);need(set(plan["remove"])<=old and not(set(plan["add"])&old),"exact new/removed module edges")
   expected_dependencies[owner]=sorted((old-set(plan["remove"]))|set(plan["add"]))
  need(summary["module_dependencies"]==expected_dependencies,"complete exact original DAG plus declared new edges")
  external=0;old_external=0;unit_proof=[]
  for (be,bb,bu),(ae,ab,au)in zip(units,final_units):
   need(be["name"]==ae["name"]and be["path"]==ae["path"],"complete64 original order")
   p=PREFIX+"/"+be["path"];plan=Q["import_changes"].get(p,dict(add=[],remove=[]))
   added_names={r["name"]for r in newrows if r["owner"]==p}
   need(set(au["signatures"])==(set(bu["signatures"])-set(plan["remove"]))|set(plan["add"])|added_names,"complete declared signature delta")
   for n,sig in bu["signatures"].items():
    if n not in plan["remove"]:need(au["signatures"][n]==sig,"every retained ABI unchanged")
   for n,sig in au["imports"].items():
    if n in bu["imports"]:need(sig==bu["imports"][n],"all original imported ABIs")
   if p not in changed_owners:need(bb==ab,"all other units whole bytes unchanged")
   old_external+=sum(t.decode()in bu["imports"]for t in M.CALL.findall(bb));external+=sum(t.decode()in au["imports"]for t in M.CALL.findall(ab))
   unit_proof.append(dict(name=ae["name"],before=pin(bb),after=pin(ab),before_signatures=len(bu["signatures"]),signatures=len(au["signatures"]),blocks=au["blocks"],instructions=au["instructions"],imports_before=sorted(bu["imports"]),imports_after=sorted(au["imports"]),exports_before=bu["exports"],exports_after=au["exports"],retained_ABIs_unchanged=True))
  need(old_external==I["external_calls"],"actual original external call count")
  sg=Q["ssa"];SG=load_module("_original_native_ssa_guard",here/relative(sg["guard"]["file"]),sg["guard"])
  check=bind(here/relative(sg["checker"]["file"]),sg["checker"]);profile=bind(here/relative(sg["profile"]["file"]),sg["profile"])
  ps=SG.verify(M,runtime,units,check,profile);ns=SG.verify(M,final_runtime,final_units,check,profile)
  need(ps["status"]==ns["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and ps["aggregate_functions"]==4453 and ns["aggregate_functions"]==4453+len(newrows),"all aggregate/functions native SSA bound")
  need(ps["unit_function_instances"]==4481 and ns["unit_function_instances"]==4481+len(newrows)and ns["maximum_highest_slot"]<=2047,"complete64 declarations including multi-results")
  ssa=zwrite("ORIGINAL_NATIVE_SSA_ALL_FUNCTIONS.json.zlib",dict(parent=ps,candidate=ns))
  models=QV.verify_models(original_specs,Q,runtime,final_runtime,here,bind,write,out)
  need(models["status"]=="PASS_EXACT_FIXED_MODEL_AND_SOURCE_BINDINGS_ONLY"and models["native_executed"]is False,"all exact model bindings and source-only scope")
  pp=write(out/"COMPLETE_SOURCE_MODEL_BINDINGS.json",models)
  index=dict(schema="r47.composed-half-backward-fill-query-source.v1",status=STATUS,functions=newp["functions"],blocks=newp["blocks"],instructions=newp["instructions"],external_calls=external,unit_count=64,limits=M.LIMITS,parent_index=dict(path=str(ip),**PARENT),actual_source=True,actual_cold=None,actual_native=None,**endpoints)
  inverse=dict(schema="r47.composed-half-backward-fill-query.complete110-inverse.v1",before_index=I,after_index=index,whole_forward_inverse=True,groups={})
  for group,directory,count in GROUPS:
   inverse["groups"][group]={}
   for n,b in before[group].items():
    a=after[group][n];reverse=a
    if group=="source82":
     if n in owner_declarations:
      for change in reversed(owner_declarations[n]):
       if change["operation"]=="replace":
        old=change["before_utf8"].encode();new=change["after_utf8"].encode();at=change["offset"]
        need(reverse[at:at+len(new)]==new,"whole declaration replacement exact reverse");reverse=reverse[:at]+old+reverse[at+len(new):]
        continue
       declaration=change["whole_utf8"].encode();at=change["offset"]
       if change["operation"]=="add":
        need(reverse[at:at+len(declaration)]==declaration,"complete added declaration exact inverse offset");reverse=reverse[:at]+reverse[at+len(declaration):]
       else:reverse=reverse[:at]+declaration+reverse[at:]
     if n==RP:
      need(reverse.endswith(runtime_suffix)and reverse.count(runtime_suffix)==1,"one whole runtime helper suffix");reverse=reverse[:-len(runtime_suffix)]
     elif n in owner_suffix:
      suffix=owner_suffix[n];need(reverse.endswith(suffix)and reverse.count(suffix)==1,"one whole owner helper suffix");reverse=reverse[:-len(suffix)]
      old,new=owner_exports[n];need(reverse.count(new)==1,"one expanded export");reverse=reverse.replace(new,old,1)
     if n in {RP,*changed_owners}:
      for r in reversed(rows):
       if n in(RP,r["owner"]):
        old=r["before"]["whole_utf8"].encode();new=r["after"]["whole_utf8"].encode();need(reverse.count(new)==1,"one whole changed body inverse");reverse=reverse.replace(new,old,1)
     if n==MP:reverse=enc(reversed_manifest)
    if group!="source82"and n=="heptatorch/_tensor.py":
     text=reverse.decode()
     for edit in reversed(client_methods[group]):
      need(text.count(edit["after_utf8"])==1,"one complete client inverse method");text=text.replace(edit["after_utf8"],edit["before_utf8"],1)
     reverse=text.encode()
    need(reverse==b,"complete110 exact reverse "+group+"/"+n)
    inverse["groups"][group][n]=dict(before=pin(b),after=pin(a),before_utf8=b.decode(),after_utf8=a.decode())
  iv=zwrite("COMPLETE_SOURCE82_CLIENT28_INVERSE.json.zlib",inverse)
  changed={n for n in before["source82"]if before["source82"][n]!=after["source82"][n]}
  need(changed=={RP,MP,*changed_owners},"exact complete source file changes")
  for group,directory,count in GROUPS:
   for n,e in endpoints[group].items():need(read(e["path"])==after[group][n],"final whole110 readback")
  for p,b in inputs.items():need(read(p)==b,"all complete frozen inputs unchanged")
  need(not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"Torch never imported")
  ix=write(out/"STATIC_SOURCE_INDEX.json",index)
  up=write(out/"ORIGINAL64_ABI_AND_DAG_PROOF.json",dict(units=unit_proof,limits=M.LIMITS,before=parent_summary,after=summary,declared_dependencies=Q["dependency_changes"],whole_declaration_changes=owner_declarations))
  sp=write(out/"COMPLETE_COMPOSITION.json",Q)
  R.update(status=STATUS,source_index=ix,assembly=str(candidate),full_source_inverse=iv,composition=sp,model_bindings=pp,unit_proof=up,native_ssa_proof=ssa,
   native_ssa_counts=dict(parent_functions=ps["aggregate_functions"],candidate_functions=ns["aggregate_functions"],parent_unit_instances=ps["unit_function_instances"],candidate_unit_instances=ns["unit_function_instances"],parent_max=ps["maximum_highest_slot"],candidate_max=ns["maximum_highest_slot"]),
   original_native_ssa_limit=2047,all64_original14_passed=True,all_functions_and64_native_ssa_passed=True,complete82_forward_inverse=True,complete28_forward_inverse=True,other26_clients_unchanged=True,changed_client_files=["client14/heptatorch/_tensor.py","canonical_client14/heptatorch/_tensor.py"],
   all_application_orders_identical=True,application_order_scope=Q["application_order_scope"],complete_order_proof=order_proof,changed_functions=names,new_functions=fresh,unchanged_original_function_count=4453-len(names),changed_files=sorted(changed),
   counts_before={k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")},counts_after={k:index[k]for k in("functions","blocks","instructions","external_calls","unit_count")},
   parent_index=dict(path=str(ip),**PARENT),limits=M.LIMITS,all_inputs={p:pin(b)for p,b in inputs.items()},all_inputs_unchanged=True,original_specs=Q["original_specs"])
 except BaseException as e:R.update(status="FAIL_COMPOSED_HALF_BACKWARD_FILL_AND_OWNED_QUERY_SOURCE_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();rp=write(out/"REPORT.json",R)
  hp=write(out/"HANDOFF.json",dict(schema="r47.composed-half-backward-fill-query.source-handoff.v1",status=R["status"],report=rp,source_index=R.get("source_index"),assembly=R.get("assembly"),full_source_inverse=R.get("full_source_inverse"),composition=R.get("composition"),model_bindings=R.get("model_bindings"),unit_proof=R.get("unit_proof"),native_ssa_proof=R.get("native_ssa_proof"),native_ssa_counts=R.get("native_ssa_counts"),actual_cold=None,actual_native=None,full_SOURCE_admission=None))
  print(json.dumps(dict(status=R["status"],handoff=hp,report=rp),sort_keys=True),flush=True)
 return 0 if R["status"]==STATUS else 1
if __name__=="__main__":raise SystemExit(main())
