"""Materialize high-rank half AD inner and outer bodies with exact four-client changes."""
import argparse,ast,copy,hashlib,json,os,pathlib,sys,time,traceback,types,zlib
P=pathlib.Path
STATUS="PASS_HIGH196_COMPLETE_SOURCE_ONLY"
SCHEMA="r47.high196-complete-source.v1"
RP="tools/current_runtime/source/runtime.hepta"
MP="tools/current_runtime/source/manifest.json"
BP="tools/current_runtime/build.py"
PREFIX="tools/current_runtime/source"
PARENT={"bytes":38745,"sha256":"41fabec959d6eb9a622b35895c9927d1c51a04d32f29ca171c6b5a9e8bb17ee0"}
SPEC={"bytes":401019,"sha256":"1df34eedd70f005145c83efc9670738cd80d0de1e4f5e378489f3f4fa5e2bffa"}
MODEL={"bytes":26329,"sha256":"e9cdc346542522a4ba09e3cd4d5a0976cedc0db2737c756360cd3b52e783604f"}
READ_MODEL={"bytes":15125,"sha256":"0429a8987d7aee1c3d97bb74dad0a46fc2df0138abfab3dba062fdab04783dcb"}
COMMON={"bytes":24886,"sha256":"e1392c237a7cd42d98fa8ab545dc222e023a2008d8f268b36b5dedf38e1a8a98"}
OUTER={"bytes":663551,"sha256":"64dbc0e391d35a73bd056e33f31db5517f1a2327c7c0238e6a9e63c7827bcd6f"}
CLIENT={"bytes":716279,"sha256":"c1f3f27a1d118b077627da02bcb78fcff0f58bb1f9d44324c7b9d26edc7645ab"}
OUTER_MODEL={"bytes":33624,"sha256":"bfd46262ca774b3294aecc20153cb2d03b6e4cc5360b00c5642b744f87d1c1df"}
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--base-assembly",type=P,required=True);ap.add_argument("--base-index",type=P,required=True);ap.add_argument("--output",type=P,required=True);a=ap.parse_args()
 assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
 here=P(__file__).absolute().parent;base=a.base_assembly.absolute();ip=a.base_index.absolute();out=a.output.absolute()
 common=(here/"COMMON_SOURCE.original.py").read_bytes()
 assert len(common)==COMMON["bytes"] and hashlib.sha256(common).hexdigest()==COMMON["sha256"]
 U=types.ModuleType("_original_source_utilities");U.__file__=str(here/"COMMON_SOURCE.original.py");sys.modules[U.__name__]=U;exec(compile(common,U.__file__,"exec"),U.__dict__)
 need,pin,ident,enc,parse,relative,read,write=U.need,U.pin,U.ident,U.enc,U.parse,U.relative,U.read,U.write
 need(base.is_dir()and not any(p.is_symlink()for p in(base,*base.parents)),"actual base assembly")
 need(not out.exists()and out!=base and base not in out.parents and out not in base.parents and here not in out.parents,"new separate output")
 out.mkdir(parents=True);inputs={}
 R=dict(schema="r47.high196-complete-source.report.v1",status="STARTING",compiler_executed=False,native_executed=False,Torch_executed=False,old_native_qualification_transferred=False,high196_qualification=None,outer_high_half_layer_included=True,full_owner_model_executed=False,started_time_ns=time.time_ns())
 def bind(path,expected=None):
  path=P(path);raw=read(path)
  if expected is not None:need(pin(raw)==ident(expected),"whole fixed input "+str(path))
  need(str(path)not in inputs or inputs[str(path)]==raw,"input immutable");inputs[str(path)]=raw;return raw
 def module(name,path):
  b=bind(path);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(b,str(path),"exec"),m.__dict__);return m
 def packed(name,obj):
  b=enc(obj);z=zlib.compress(b,9);need(zlib.decompress(z)==b,"lossless proof")
  return dict(codec="zlib",file=write(out/name,z),decoded=pin(b))
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("source-only stage forbids compiler/native/process/network")
 sys.addaudithook(audit)
 try:
  bind(P(__file__).absolute());inner_raw=bind(here/"PATCH_SPEC.json",SPEC);outer_raw=bind(here/"OUTER_SPEC.json",OUTER);client_raw=bind(here/"CLIENT_SPEC.json",CLIENT)
  Inner=parse(inner_raw);Outer=parse(outer_raw);Client=parse(client_raw);S=copy.deepcopy(Inner);I=parse(bind(ip,PARENT))
  need(not set(Inner["functions"])&set(Outer["functions"])and not Outer["new_functions"],"independent complete inner/outer endpoints")
  need(Outer["parent_source_index"]==Inner["parent_source_index"]==Client["parent_source_index"],"one actual41fa parent")
  S["functions"].update(Outer["functions"])
  for owner,names in Outer["import_additions"].items():S["import_additions"][owner]=sorted(set(S["import_additions"].get(owner,[]))|set(names))
  S["scope"]=dict(inner_and_outer_completed_by="r46_precision_continue",source_models_executed_here=True,original196_case_count=196,original196_backward_count=588,actual_owner_model=False,synthetic_resource_cutpoints_explicit=True,original196_native_qualification=None,original318_native_qualification=None,client_changes=sorted(Client["files"]),historical_inner_scope_preserved=Inner["scope"])
  need(S["parent_source_index"]==dict(path=str(ip),**PARENT),"exact parent declaration")
  need(I["unit_count"]==64 and len(I["limits"])==14,"original64/14")
  before={}
  for group,directory,count in U.GROUPS:
   need(len(I[group])==count,"all original members")
   root=base/directory;need({p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(I[group]),"exact original member names")
   before[group]={n:bind(root/relative(n),e)for n,e in I[group].items()}
  M=module("_original_hia_builder",base/"source82"/BP)
  need(pin(before["source82"][BP])==U.BUILDER and M.LIMITS==I["limits"],"original builder and limits")
  manifest=parse(before["source82"][MP]);need(enc(manifest)==before["source82"][MP],"original manifest bytes")
  def oldread(path,digest=None):
   b=bind(path)
   if digest is not None:need(pin(b)["sha256"]==digest,"original digest")
   return b
  oldruntime,oldunits,oldsummary=M.check_sources(manifest,base/"source82"/PREFIX,oldread);oldp=M.parse_source(oldruntime)
  oldmap={PREFIX+"/"+e["path"]:(e,b,u)for e,b,u in oldunits}
  after={g:dict(v)for g,v in before.items()};functions=S["functions"];fresh=S["new_functions"]
  need(len(functions)==35 and len(fresh)==1 and len(Client["files"])==4,"exact complete196 source and four-client scope")
  for n,row in functions.items():
   old=row["before"]["text"].encode();new=row["after"]["text"].encode();owner=row["owner"]
   need(pin(old)==ident(row["before"])and pin(new)==ident(row["after"]),"whole endpoints")
   need(oldp["definitions"][n]==old and oldmap[owner][2]["definitions"][n]==old,"actual complete runtime and unit preimage")
   x=old.decode()
   for e in row["exact_edits"]:need(x.count(e["before"])==1,"one forward fragment");x=x.replace(e["before"],e["after"],1)
   need(x.encode()==new,"complete function forward")
   for e in reversed(row["exact_edits"]):need(x.count(e["after"])==1,"one inverse fragment");x=x.replace(e["after"],e["before"],1)
   need(x.encode()==old,"complete function inverse")
   for name in(RP,owner):
    need(after["source82"][name].count(old)==1,"one whole function per source")
    after["source82"][name]=after["source82"][name].replace(old,new,1)
   write(out/"functions"/"before"/(n+".hepta"),old);write(out/"functions"/"after"/(n+".hepta"),new)
  appended={}
  for n,row in fresh.items():
   body=row["body"].encode();owner=row["owner"];need(pin(body)==ident(row)and n not in oldp["definitions"],"new exact helper")
   u=oldmap[owner][2];old=("exports("+",".join(u["exports"])+")\n").encode();new=("exports("+",".join(u["exports"]+[n])+")\n").encode()
   need(after["source82"][owner].count(old)==1,"whole original exports")
   after["source82"][owner]=after["source82"][owner].replace(old,new,1)+body;after["source82"][RP]+=body
   appended[owner]=dict(exports_before_utf8=old.decode(),exports_after_utf8=new.decode(),body_utf8=body.decode())
   write(out/"functions"/"after"/(n+".hepta"),body)
  np=M.parse_source(after["source82"][RP]);need(set(np["definitions"])==set(oldp["definitions"])|set(fresh),"complete original body population plus helper")
  for n,b in oldp["definitions"].items():
   expected=functions[n]["after"]["text"].encode()if n in functions else b
   need(np["definitions"][n]==expected and np["signatures"][n]==oldp["signatures"][n],"all original bodies and ABI")
  declarations={};already_imported={}
  for owner,names in S["import_additions"].items():
   declarations[owner]=[]
   for n in names:
    if n in oldmap[owner][2]["signatures"]:
     need(n in oldmap[owner][2]["imports"]and oldmap[owner][2]["signatures"][n]==np["signatures"][n],"existing imported ABI exact")
     already_imported.setdefault(owner,[]).append(n);continue
    h=M.HEADER.match(np["definitions"][n]);declaration=h[0][:h.start(5)]+b"external()\n";hm=M.HEADER.fullmatch(declaration)
    need(hm is not None and M.signature(hm)==np["signatures"][n],"exact complete existing ABI")
    raw=after["source82"][owner];at=raw.index(b")\n",raw.index(b"exports("))+2
    after["source82"][owner]=raw[:at]+declaration+raw[at:];declarations[owner].append(dict(name=n,offset=at,text=declaration.decode()))
  changed_owners=sorted(p for p in oldmap if before["source82"][p]!=after["source82"][p])
  m=copy.deepcopy(manifest);need("expected_native_sha256"not in m,"no inherited native")
  m["name"]="current96_high196_complete_r47_v1";m["runtime"].update(sha256=pin(after["source82"][RP])["sha256"],**{k:np[k]for k in("functions","blocks","instructions")})
  for e in m["units"]:
   p=PREFIX+"/"+e["path"]
   if p in changed_owners:need("expected_object_sha256"not in e,"no inherited owner object");e["sha256"]=pin(after["source82"][p])["sha256"]
  after["source82"][MP]=enc(m);candidate=out/"candidate";endpoints={}
  for key,row in Client["files"].items():
   g,n=row["group"],row["name"];b=before[g][n];a=row["after"]["text"].encode()
   need(key==g+"/"+n and b==row["before"]["text"].encode()and pin(b)==ident(row["before"])and pin(a)==ident(row["after"]),"complete actual client endpoints")
   x=b.decode()
   for e in row["exact_edits"]:need(x.count(e["before"])==1,"client forward unique");x=x.replace(e["before"],e["after"],1)
   need(x.encode()==a,"client whole forward")
   for e in reversed(row["exact_edits"]):need(x.count(e["after"])==1,"client reverse unique");x=x.replace(e["after"],e["before"],1)
   need(x.encode()==b,"client whole reverse");after[g][n]=a
  need(sum(before[g][n]!=after[g][n]for g in("client14","canonical_client14")for n in before[g])==4,"exact four client files")
  for group,directory,count in U.GROUPS:
   endpoints[group]={}
   for n,b in after[group].items():
    if group!="source82":
     if group+"/"+n not in Client["files"]:need(b==before[group][n],"other24 clients exact")
     ast.parse(b,n)
    endpoints[group][n]=write(candidate/directory/relative(n),b)
  def newread(path,digest=None):
   b=read(path)
   if digest is not None:need(pin(b)["sha256"]==digest,"new exact source digest")
   return b
  nr,nu,summary=M.check_sources(m,candidate/"source82"/PREFIX,newread)
  need(nr==after["source82"][RP]and len(nu)==64,"complete new source gate")
  unit_proof=[];external=0;old_external=0
  for (oe,ob,ou),(ne,nb,un)in zip(oldunits,nu):
   need(oe["name"]==ne["name"]and oe["path"]==ne["path"],"original unit order")
   p=PREFIX+"/"+oe["path"];adds=set(S["import_additions"].get(p,[]))-set(ou["imports"]);newnames={n for n,r in fresh.items()if r["owner"]==p}
   need(set(un["imports"])==set(ou["imports"])|adds,"only explicit complete import additions")
   need(set(un["definitions"])==set(ou["definitions"])|newnames,"no owner movement")
   need(set(un["exports"])==set(ou["exports"])|newnames,"only explicit helper export")
   for n,abi in ou["signatures"].items():need(un["signatures"][n]==abi,"all retained unit signatures")
   if p not in changed_owners:need(ob==nb,"every other unit exact")
   ec=sum(c.decode()in un["imports"]for c in M.CALL.findall(nb));oc=sum(c.decode()in ou["imports"]for c in M.CALL.findall(ob))
   external+=ec;old_external+=oc
   unit_proof.append(dict(owner=p,before=pin(ob),after=pin(nb),before_metrics={k:ou[k]for k in("functions","blocks","instructions")},after_metrics={k:un[k]for k in("functions","blocks","instructions")},before_signatures=len(ou["signatures"]),after_signatures=len(un["signatures"]),before_external_calls=oc,after_external_calls=ec,imports_added=sorted(adds),functions_added=sorted(newnames)))
  need(old_external==I["external_calls"],"original external call definition")
  for n,dependencies in summary["module_dependencies"].items():
   old=oldsummary["module_dependencies"][n]
   if n!="normalization_cast_high_r46_v1":need(dependencies==old,"all other owner DAG edges exact")
   else:need(set(old)<=set(dependencies),"retain original high owner dependencies")
  reversed_source=dict(after["source82"])
  for owner,rows in declarations.items():
   for row in reversed(rows):
    b=row["text"].encode();need(reversed_source[owner].count(b)==1,"one explicit reverse import");reversed_source[owner]=reversed_source[owner].replace(b,b"",1)
  for owner,row in appended.items():
   body=row["body_utf8"].encode();need(reversed_source[owner].endswith(body)and reversed_source[RP].endswith(body),"exact helper suffix")
   reversed_source[owner]=reversed_source[owner][:-len(body)];reversed_source[RP]=reversed_source[RP][:-len(body)]
   reversed_source[owner]=reversed_source[owner].replace(row["exports_after_utf8"].encode(),row["exports_before_utf8"].encode(),1)
  for n,row in reversed(list(functions.items())):
   old=row["before"]["text"].encode();new=row["after"]["text"].encode()
   for p in(RP,row["owner"]):need(reversed_source[p].count(new)==1,"one inverse whole body");reversed_source[p]=reversed_source[p].replace(new,old,1)
  reverse_manifest=copy.deepcopy(m);reverse_manifest["name"]=manifest["name"];reverse_manifest["runtime"]=copy.deepcopy(manifest["runtime"])
  for e,original in zip(reverse_manifest["units"],manifest["units"]):
   need({k:v for k,v in e.items()if k!="sha256"}=={k:v for k,v in original.items()if k!="sha256"},"only expected manifest fields changed")
   e["sha256"]=original["sha256"]
  need(enc(reverse_manifest)==before["source82"][MP],"whole manifest inverse");reversed_source[MP]=enc(reverse_manifest)
  need(reversed_source==before["source82"],"complete82 reverse")
  reversed_clients={g:dict(after[g])for g in("client14","canonical_client14")}
  for key,row in Client["files"].items():
   g,n=row["group"],row["name"];need(reversed_clients[g][n]==row["after"]["text"].encode(),"exact client inverse endpoint")
   reversed_clients[g][n]=row["before"]["text"].encode()
  need(all(reversed_clients[g]==before[g]for g in reversed_clients),"complete28 reverse")
  SG=module("_fixed_native_ssa_guard",here/"NATIVE_SSA_CAPACITY_GUARD.py");ssa=SG.verify(M,nr,nu,bind(here/"SSA_CHECK.original.py"),bind(here/"SSA_PROFILE.json"))
  need(ssa["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and ssa["limit_highest_slot"]==2047,"original native SSA limit")
  DG=module("_fixed_declaration_guard",here/"SSA_DECLARATION_UNIQUENESS.py");declarations_proof=DG.scan(M,nr,nu)
  need(declarations_proof["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS","whole source declaration uniqueness")
  model_raw=bind(here/"SOURCE_MODEL.py",MODEL);read_model_raw=bind(here/"READ_MODEL.multi.py",READ_MODEL)
  HM=types.ModuleType("_bounded_high_half_source_model");HM.__file__=str(here/"SOURCE_MODEL.py");sys.modules[HM.__name__]=HM;exec(compile(model_raw,HM.__file__,"exec"),HM.__dict__)
  modeled=HM.verify(before["source82"][RP],bind(here/"PATCH_SPEC.json",SPEC),read_model_raw)
  need(modeled["status"]=="PASS_BOUNDED_HIGH_HALF_SOURCE_GEOMETRY_FINITE_MODEL"and modeled["full_actual_owner_model"]is False and modeled["native_population196_qualification"]is None,"bounded synthetic model scope")
  need(modeled["controls"]==1755 and pin(enc(modeled))==dict(bytes=974589,sha256="9a3dbf3441ab5c6a5177076a1ae0fa8ba760abbfbd18012970bfff5d0a4af2a9"),"original inner1755 exact model proof")
  modelproof=packed("BOUNDED_LAYOUT_FINITE_SOURCE_MODEL.json.zlib",modeled)
  OM=module("_bounded_complete_high196_model",here/"OUTER_SOURCE_MODEL.py")
  need(pin(bind(here/"OUTER_SOURCE_MODEL.py"))==OUTER_MODEL,"complete fixed outer model")
  data=parse(bind(here/"MODEL_DATA.json"));population=bind(data["population"]["path"],data["population"]);reference=bind(data["reference"]["path"],data["reference"])
  outer_modeled=OM.verify(before["source82"][RP],inner_raw,outer_raw,model_raw,read_model_raw,population,reference,client_raw)
  need(outer_modeled["status"]=="PASS_BOUNDED_HIGH196_OUTER_SOURCE_MODEL"and outer_modeled["controls"]==6613 and outer_modeled["case_count"]==196 and outer_modeled["backward_count"]==588,"all fixed196 numeric and client controls")
  need(outer_modeled["actual_owner_model"]is False and outer_modeled["original196_native_qualification"]is None and outer_modeled["client_protocol"]["controls"]==2144,"precise source-only model boundary")
  need(pin(enc(outer_modeled))==dict(bytes=13960407,sha256="3facdea48cc86d242945d9ccc2a82fe9a0d8fe7435424fd74b678e60f74fe55f"),"original outer6613 exact model proof")
  for n,row in outer_modeled["executed_whole_functions"].items():
   need(np["definitions"][n]==row["whole_utf8"].encode()and pin(np["definitions"][n])==row["identity"],"whole model body equals final source "+n)
  outerproof=packed("BOUNDED_COMPLETE_HIGH196_MODEL.json.zlib",outer_modeled)
  model_binding=write(out/"COMPLETE_MODEL_SOURCE_BINDING.json",enc(dict(inner=SPEC,outer=OUTER,clients=CLIENT,inner_model=MODEL,outer_model=OUTER_MODEL,inner1755=modelproof,outer6613=outerproof,final_runtime=pin(nr),model_body_bindings={n:row["identity"]for n,row in outer_modeled["executed_whole_functions"].items()},source_only=True,actual_owner_model=False,original196_native_qualification=None)))
  for group,directory,count in U.GROUPS:
   for n,b in before[group].items():need(read(base/directory/relative(n))==b,"frozen parent full readback")
  for p,b in list(inputs.items()):need(read(p)==b,"all original controls remain exact")
  index=dict(schema=SCHEMA,status=STATUS,parent_index=dict(path=str(ip),**PARENT),unit_count=64,limits=I["limits"],**{k:np[k]for k in("functions","blocks","instructions")},external_calls=external,**endpoints,actual_source=True,actual_cold=None,actual_native=None,high196_qualification=None)
  ix=write(out/"STATIC_SOURCE_INDEX.json",enc(index))
  inverse=dict(schema="r47.high196-complete-source.whole110-inverse.v1",before_index=I,after_index=index,groups={g:{n:dict(before=pin(before[g][n]),after=pin(after[g][n]),before_utf8=before[g][n].decode(),after_utf8=after[g][n].decode())for n in before[g]}for g in before},functions=functions,new_functions=fresh,import_declarations=declarations,exports=appended,already_imported=already_imported,client_functions=Client["files"],complete82_reverse=True,complete28_reverse=True,all28_unchanged=False,other24_unchanged=True)
  inv=packed("COMPLETE_SOURCE82_CLIENT28_INVERSE.json.zlib",inverse)
  sp=packed("ORIGINAL_NATIVE_SSA_ALL_FUNCTIONS.json.zlib",ssa);dp=packed("COMPLETE_DECLARATION_UNIQUENESS.json.zlib",declarations_proof)
  up=write(out/"ORIGINAL64_ABI_AND_DAG_PROOF.json",enc(dict(units=unit_proof,before_dependencies=oldsummary["module_dependencies"],after_dependencies=summary["module_dependencies"],limits=I["limits"])))
  R.update(status=STATUS,source_index=ix,assembly=str(candidate),counts={k:index[k]for k in("functions","blocks","instructions","external_calls","unit_count")},delta={k:index[k]-I[k]for k in("functions","blocks","instructions","external_calls")},changed_functions=list(functions),new_functions=list(fresh),changed_owners=changed_owners,all64_original14_passed=True,complete82_forward_inverse=True,complete28_forward_inverse=True,all28_clients_unchanged=False,other24_clients_unchanged=True,changed_clients=sorted(Client["files"]),full_source_inverse=inv,original64_abi_dag=up,original_ssa_proof=sp,declaration_uniqueness=dp,all_declarations_unique=True,all_functions_and64_native_ssa_passed=True,original_native_ssa_limit=2047,unchanged_original_function_count=len(oldp["definitions"])-len(functions),native_ssa_counts=dict(candidate_functions=ssa["aggregate_functions"],candidate_unit_instances=ssa["unit_function_instances"]),all_inputs={p:pin(b)for p,b in inputs.items()},bounded_layout_model=modelproof,bounded_layout_model_controls=modeled["controls"],bounded_layout_model_groups=modeled["groups"],bounded_outer_model=outerproof,bounded_outer_model_controls=outer_modeled["controls"],bounded_outer_model_groups=outer_modeled["groups"],complete_model_source_binding=model_binding,already_existing_imports=already_imported,semantic_scope=S["scope"],original196_case_count=196,original196_backward_count=588)
 except BaseException as e:R.update(status="FAIL_HIGH196_COMPLETE_SOURCE_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();rp=write(out/"REPORT.json",enc(R))
  hp=write(out/"HANDOFF.json",enc(dict(status=R["status"],source_index=R.get("source_index"),assembly=R.get("assembly"),report=rp,full_source_inverse=R.get("full_source_inverse"),original64_abi_dag=R.get("original64_abi_dag"),bounded_layout_model=R.get("bounded_layout_model"),bounded_outer_model=R.get("bounded_outer_model"),complete_model_source_binding=R.get("complete_model_source_binding"),changed_clients=R.get("changed_clients"),source_only=True,high196_qualification=None,outer_high_half_layer_included=True,actual_cold=None,actual_native=None)))
  print(json.dumps(dict(status=R["status"],handoff=hp,counts=R.get("counts"),error=R.get("error")),sort_keys=True),flush=True)
 return 0 if R["status"]==STATUS else 1
if __name__=="__main__":raise SystemExit(main())
