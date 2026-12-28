"""Apply only the three high-rank real-source cast guards to complete22c.
Original64/14, ABI/DAG, SSA2047, complete110 inverse and exact original120
bounded model are rechecked. This program cannot execute compiler or native.
"""
import argparse,ast,copy,hashlib,itertools,json,pathlib,sys,time,traceback,types,zlib
P=pathlib.Path
PARENT={"bytes":37656,"sha256":"22c589de7e408a5e3ba8a7ecae91a0d354e0eef40ff7c4e9a953725305474ac5"}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
COMMON={"bytes":24886,"sha256":"e1392c237a7cd42d98fa8ab545dc222e023a2008d8f268b36b5dedf38e1a8a98"}
RP="tools/current_runtime/source/runtime.hepta";MP="tools/current_runtime/source/manifest.json";BP="tools/current_runtime/build.py";PREFIX="tools/current_runtime/source"
STATUS="PASS_REAL_HIGH120_THREE_BODY_SOURCE_ONLY"
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--base-assembly",type=P,required=True);ap.add_argument("--base-index",type=P,required=True);ap.add_argument("--output",type=P,required=True);ap.add_argument("--input-map",type=P)
 a=ap.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize):raise ValueError("isolated Python required")
 here=P(__file__).absolute().parent;base=a.base_assembly.absolute();ip=a.base_index.absolute();out=a.output.absolute()
 raw=(here/"COMMON_SOURCE.original.py").read_bytes()
 if len(raw)!=COMMON["bytes"]or hashlib.sha256(raw).hexdigest()!=COMMON["sha256"]:raise ValueError("whole original common")
 U=types.ModuleType("_high120_original_common");U.__file__=str(here/"COMMON_SOURCE.original.py");sys.modules[U.__name__]=U;exec(compile(raw,U.__file__,"exec"),U.__dict__)
 need,pin,ident,enc,parse,relative,read,write=U.need,U.pin,U.ident,U.enc,U.parse,U.relative,U.read,U.write
 need(base.is_dir()and not any(p.is_symlink()for p in(base,*base.parents)),"physical source root")
 need(not out.exists()and out!=base and base not in out.parents and out not in base.parents and here not in out.parents,"fresh separate output");out.mkdir(parents=True)
 inputs={};R=dict(schema="r47.real-high120.source-report.v1",status="STARTING",started_time_ns=time.time_ns(),source_only=True,compiler_executed=False,native_executed=False,Torch_executed=False,actual_cold=None,actual_native=None)
 def bind(path,expected=None):
  b=read(path)
  if expected is not None:need(pin(b)==ident(expected),"whole fixed input "+str(path))
  need(str(path)not in inputs or inputs[str(path)]==b,"stable input");inputs[str(path)]=b;return b
 def module(name,path,expected=None):
  b=bind(path,expected);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(b,m.__file__,"exec"),m.__dict__);return m
 def packed(name,value):
  b=enc(value);z=zlib.compress(b,9);need(zlib.decompress(z)==b,"lossless whole proof");return dict(codec="zlib",file=write(out/name,z),decoded=pin(b))
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("source-only excludes process/network")
 sys.addaudithook(audit)
 try:
  bind(P(__file__).absolute());cfg=parse(bind(here/"INPUTS.json"))
  need(cfg["parent_index"]==PARENT and set(cfg["model_inputs"])=={"parent41fa_raw","base22c_raw","spec_raw","population_raw","reference_raw","inner_spec_raw","outer_spec_raw","inner_model_raw","outer_model_raw","read_vm_raw","client_spec_raw"},"exact parent and model closure")
  fixed={n:bind(here/relative(n),p)for n,p in cfg["files"].items()}
  def control(name,n):return module(name,here/relative(n),cfg["files"][n])
  I=parse(bind(ip,PARENT));need(I==parse(fixed["PARENT_SOURCE_INDEX.json"])and I["unit_count"]==64 and len(I["limits"])==14,"fixed22c index/limits")
  before={}
  for g,d,count in U.GROUPS:
   root=base/d;need(len(I[g])==count and {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(I[g]),"complete110 membership")
   before[g]={n:bind(root/relative(n),p)for n,p in I[g].items()}
  M=module("_high120_original_builder",base/"source82"/BP,BUILDER);need(M.LIMITS==I["limits"],"all14 unchanged")
  def rd(p,digest=None):
   b=bind(p)
   if digest is not None:need(pin(b)["sha256"]==digest,"original manifest member")
   return b
  manifest=parse(before["source82"][MP]);runtime,units,summary=M.check_sources(manifest,base/"source82"/PREFIX,rd);old=M.parse_source(runtime)
  need(runtime==before["source82"][RP]and old["functions"]==4456 and len(units)==64,"original complete22c")
  T=control("_high120_exact_transform","TRANSFORM.py");V=control("_high120_independent_verifier","VERIFY.py");S=parse(fixed["PATCH_SPEC.json"]);model=control("_high120_bounded_model","MODEL.py")
  structural=V.check_spec(S);need(structural["added_instructions"]==24 and structural["added_blocks"]==0 and structural["added_calls"]==0,"fixed pure increment")
  need(S["parent_source_index"]==dict(path=cfg["model_parent_path"],**PARENT),"one exact source ancestry")
  after={g:dict(v)for g,v in before.items()};newruntime=T.forward(runtime.decode(),S).encode();need(T.inverse(newruntime.decode(),S).encode()==runtime,"complete aggregate inverse")
  after["source82"][RP]=newruntime;owner_map={PREFIX+"/"+e["path"]:(e,b,u)for e,b,u in units};expected_units=set()
  for n,r in S["functions"].items():
   owner=r["owner"];expected_units.add(owner);need(owner in owner_map and old["definitions"][n]==r["before"]["text"].encode()==owner_map[owner][2]["definitions"][n],"complete body and actual owner")
   b=after["source82"][owner];x=r["before"]["text"].encode();y=r["after"]["text"].encode()
   need(b.count(x)==1,"unique owner body");after["source82"][owner]=b.replace(x,y,1)
  new=M.parse_source(newruntime)
  need(set(new["definitions"])==set(old["definitions"])and new["signatures"]==old["signatures"],"all original function ABI/ownership")
  for n,b in old["definitions"].items():need(new["definitions"][n]==(S["functions"][n]["after"]["text"].encode()if n in S["functions"]else b),"only three complete body changes")
  need(new["functions"]==I["functions"]and new["blocks"]==I["blocks"]and new["instructions"]==I["instructions"]+24,"exact native source counts")
  changed_units={p for p in owner_map if after["source82"][p]!=before["source82"][p]};need(changed_units==expected_units and len(changed_units)==3,"exact three owners")
  mf=copy.deepcopy(manifest);need("expected_native_sha256"not in mf,"no inherited native claim")
  mf["name"]="current98_real_high120_cast_r47_v1";mf["runtime"].update(sha256=pin(newruntime)["sha256"],**{k:new[k]for k in("functions","blocks","instructions")})
  for e in mf["units"]:
   p=PREFIX+"/"+e["path"]
   if p in changed_units:need(e["name"]not in M.SUPPORT and "expected_object_sha256"not in e,"fixed support/tool boundaries");e["sha256"]=pin(after["source82"][p])["sha256"]
  after["source82"][MP]=enc(mf);candidate=out/"candidate";endpoints={}
  for g,d,count in U.GROUPS:
   endpoints[g]={}
   for n,b in after[g].items():
    if g!="source82":ast.parse(b,n);need(b==before[g][n],"all28 clients byte exact")
    endpoints[g][n]=write(candidate/d/relative(n),b)
  nr,nu,ns=M.check_sources(mf,candidate/"source82"/PREFIX,rd);need(nr==newruntime and len(nu)==64,"complete candidate original64/14")
  proof=[];external=0;old_external=0
  for (oe,ob,op),(ne,nb,np)in zip(units,nu):
   need(oe["name"]==ne["name"]and oe["path"]==ne["path"],"original64 order")
   need(op["imports"]==np["imports"]and op["exports"]==np["exports"]and op["signatures"]==np["signatures"]and set(op["definitions"])==set(np["definitions"]),"all per-owner imports/exports/ABI/definitions unchanged")
   p=PREFIX+"/"+oe["path"];need(p in changed_units or ob==nb,"all61 remaining units byte exact")
   ec=sum(c.decode()in np["imports"]for c in M.CALL.findall(nb));oc=sum(c.decode()in op["imports"]for c in M.CALL.findall(ob));external+=ec;old_external+=oc;need(ec==oc,"all original external calls")
   proof.append(dict(name=oe["name"],path=p,before=pin(ob),after=pin(nb),counts_before={k:op[k]for k in("functions","blocks","instructions")},counts_after={k:np[k]for k in("functions","blocks","instructions")},imports=sorted(op["imports"]),exports=op["exports"],signature_count=len(op["signatures"]),external_calls=ec))
  need(external==old_external==I["external_calls"]and ns["module_dependencies"]==summary["module_dependencies"],"original complete DAG/external calls")
  SG=control("_high120_native_ssa","NATIVE_SSA_CAPACITY_GUARD.py");DG=control("_high120_declaration_uniqueness","SSA_DECLARATION_UNIQUENESS.py")
  ss=SG.verify(M,nr,nu,fixed["SSA_CHECK.original.py"],fixed["SSA_PROFILE.json"]);decl=DG.scan(M,nr,nu);neg=DG.negative_controls()
  need(ss["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and ss["maximum_highest_slot"]<=2047 and decl["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS","all aggregate/64 original SSA and declaration uniqueness")
  overrides={}if a.input_map is None else parse(bind(a.input_map))
  need(set(overrides)<=set(cfg["model_inputs"])and not set(overrides)&{"base22c_raw","spec_raw"},"only explicit relocations of fixed auxiliary inputs")
  args={}
  for key,p in cfg["model_inputs"].items():
   if key=="base22c_raw":args[key]=runtime;need(pin(runtime)==ident(p),"exact model base")
   elif key=="spec_raw":args[key]=fixed["PATCH_SPEC.json"];need(pin(args[key])==ident(p),"exact model product")
   else:args[key]=bind(P(overrides.get(key,p["path"])),p)
  bounded=model.verify(**args);need(bounded["status"]=="PASS_BOUNDED_REAL_HIGH120_SOURCE_MODEL"and bounded["case_count"]==120 and bounded["backward_count"]==360 and bounded["controls"]==4733,"all original120 bounded controls")
  for n,r in bounded["whole_source_bindings"].items():need(pin(new["definitions"][n])==r["after"],"model executes every actual final function")
  modelproof=packed("COMPLETE120_BOUNDED_SOURCE_MODEL.json.zlib",bounded)
  # Full low224 compatibility is a source-only two-order proof, not applied here.
  L=parse(fixed["REAL224_PATCH_SPEC.json"])["functions"]["normalization_cast_real_gradient_layout_r47_v1"];H=S["functions"]["normalization_cast_real_gradient_layout_r47_v1"];basebody=H["before"]["text"]
  def edits(x,es,rev=False):
   for e in(reversed(es)if rev else es):
    a,b=(e["after"],e["before"])if rev else(e["before"],e["after"]);need(x.count(a)==1,"unique low/high compatibility span");x=x.replace(a,b,1)
   return x
  lh=edits(edits(basebody,L["exact_edits"]),H["exact_edits"]);hl=edits(edits(basebody,H["exact_edits"]),L["exact_edits"]);need(lh==hl,"two orders complete shared layout")
  need(edits(edits(lh,H["exact_edits"],True),L["exact_edits"],True)==basebody and edits(edits(hl,L["exact_edits"],True),H["exact_edits"],True)==basebody,"both whole shared layout inverses")
  compat=packed("LOW224_HIGH120_LAYOUT_COMPATIBILITY.json.zlib",dict(low_whole_spec=L,high_whole_spec=H,common_actual22c=H["before"],complete_combined_body=lh,combined=pin(lh.encode()),two_orders_equal=True,both_inverses_equal=True,applied_to_candidate=False,native=None))
  reverse={g:dict(v)for g,v in after.items()};reverse["source82"][RP]=T.inverse(nr.decode(),S).encode()
  for n,r in reversed(list(S["functions"].items())):
   p=r["owner"];x=r["after"]["text"].encode();need(reverse["source82"][p].count(x)==1,"unique owner inverse");reverse["source82"][p]=reverse["source82"][p].replace(x,r["before"]["text"].encode(),1)
  rm=copy.deepcopy(mf);rm["name"]=manifest["name"];rm["runtime"]=copy.deepcopy(manifest["runtime"])
  for a,b in zip(rm["units"],manifest["units"]):need({k:v for k,v in a.items()if k!="sha256"}=={k:v for k,v in b.items()if k!="sha256"},"manifest only owner digest changes");a["sha256"]=b["sha256"]
  reverse["source82"][MP]=enc(rm);need(reverse==before,"full110 inverse")
  index=dict(schema="r47.real-high120.static-source-index.v1",status=STATUS,parent_index=dict(path=str(ip),**PARENT),unit_count=64,limits=M.LIMITS,**{k:new[k]for k in("functions","blocks","instructions")},external_calls=external,actual_source=True,actual_cold=None,actual_native=None,**endpoints)
  iv=packed("COMPLETE_SOURCE82_CLIENT28_INVERSE.json.zlib",dict(schema="r47.real-high120.complete110-inverse.v1",before_index=I,after_index=index,groups={g:{n:dict(before=pin(b),after=pin(after[g][n]),before_utf8=b.decode(),after_utf8=after[g][n].decode())for n,b in before[g].items()}for g in before},complete82_forward_inverse=True,complete28_forward_inverse=True))
  for g,d,count in U.GROUPS:
   for n,p in endpoints[g].items():need(read(p["path"])==after[g][n],"all110 candidate readback")
  for p,b in inputs.items():need(read(p)==b,"all fixed inputs unchanged")
  need(not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"no Torch")
  ix=write(out/"STATIC_SOURCE_INDEX.json",index);up=write(out/"ORIGINAL64_ABI_DAG.json",dict(units=proof,module_dependencies=ns["module_dependencies"],limits=M.LIMITS));sp=packed("ORIGINAL_SSA_AND_UNIQUENESS.json.zlib",dict(ssa=ss,declarations=decl,negative_controls=neg))
  R.update(status=STATUS,source_index=ix,assembly=str(candidate),counts_before={k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")},counts_after={k:index[k]for k in("functions","blocks","instructions","external_calls","unit_count")},changed_functions=sorted(S["functions"]),changed_units=sorted(changed_units),changed_clients=[],all28_clients_unchanged=True,all_original64_14_passed=True,all_original_DAG_ABI_unchanged=True,full_source_inverse=iv,structural_proof=write(out/"STRUCTURAL_PROOF.json",structural),bounded_model=modelproof,low224_compatibility=compat,all64_abi_dag=up,all_ssa_declarations=sp,original120_cases=120,original_backward_count=360,model_controls=4733,all_inputs={p:pin(b)for p,b in inputs.items()},old_native_qualification_transferred=False)
 except BaseException as e:R.update(status="FAIL_REAL_HIGH120_SOURCE_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();rp=write(out/"REPORT.json",R);hp=write(out/"HANDOFF.json",dict(status=R["status"],report=rp,source_index=R.get("source_index"),assembly=R.get("assembly"),counts_after=R.get("counts_after"),full_source_inverse=R.get("full_source_inverse"),bounded_model=R.get("bounded_model"),low224_compatibility=R.get("low224_compatibility"),all64_abi_dag=R.get("all64_abi_dag"),all_ssa_declarations=R.get("all_ssa_declarations"),actual_cold=None,actual_native=None));print(json.dumps(dict(status=R["status"],handoff=hp,error=R.get("error")),sort_keys=True),flush=True)
 return 0 if R["status"]==STATUS else 1
if __name__=="__main__":raise SystemExit(main())
