"""Exact one-result alpha rename with unchanged original64/14 and SSA gates."""
import argparse,ast,copy,hashlib,json,os,pathlib,sys,time,traceback,types,zlib
P=pathlib.Path
STATUS="PASS_COMPOSED_HALF_QUERY_UNIQUE_SSA_SOURCE_ONLY"
SCHEMA="r47.composed-half-query-unique-ssa-source.v1"
PARENT={"bytes":38870,"sha256":"8c3bd408437fe67d37460dbdda74be4b3c4cff4e46b176f1683b03f753f8c8af"}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
COMMON={"bytes":24886,"sha256":"e1392c237a7cd42d98fa8ab545dc222e023a2008d8f268b36b5dedf38e1a8a98"}
RP="tools/current_runtime/source/runtime.hepta"
MP="tools/current_runtime/source/manifest.json"
BP="tools/current_runtime/build.py"
PREFIX="tools/current_runtime/source"
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("--base-assembly",required=True,type=P);ap.add_argument("--base-index",required=True,type=P);ap.add_argument("--output",required=True,type=P);a=ap.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize):raise ValueError("use -I -S -B without optimization")
 here=P(__file__).absolute().parent;base=a.base_assembly.absolute();ip=a.base_index.absolute();out=a.output.absolute()
 raw=(here/"COMMON_SOURCE.original.py").read_bytes()
 if len(raw)!=COMMON["bytes"]or hashlib.sha256(raw).hexdigest()!=COMMON["sha256"]:raise ValueError("unchanged common source controller")
 U=types.ModuleType("_fixed_common_source");U.__file__=str(here/"COMMON_SOURCE.original.py");sys.modules[U.__name__]=U;exec(compile(raw,U.__file__,"exec"),U.__dict__)
 need,pin,ident,enc,parse,relative,read,write=U.need,U.pin,U.ident,U.enc,U.parse,U.relative,U.read,U.write
 need(base.is_dir()and not any(p.is_symlink()for p in(base,*base.parents)),"real parent assembly")
 need(not out.exists()and out!=base and base not in out.parents and out not in base.parents and here not in out.parents,"fresh separate output")
 out.mkdir(parents=True)
 R=dict(schema="r47.composed-half-query-unique-ssa.source-report.v1",status="STARTING",started_time_ns=time.time_ns(),compiler_executed=False,native_executed=False,Torch_executed=False,actual_cold=None,actual_native=None,full_SOURCE_admission=None,old_native_qualification_transferred=False)
 inputs={}
 def bind(path,expected=None):
  path=P(path);b=read(path)
  if expected is not None:need(pin(b)==ident(expected),"whole fixed input "+str(path))
  need(str(path)not in inputs or inputs[str(path)]==b,"stable input");inputs[str(path)]=b;return b
 def module(name,path,expected=None):
  raw=bind(path,expected);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
 def zwrite(name,value):
  raw=enc(value);packed=zlib.compress(raw,9);need(zlib.decompress(packed)==raw,"lossless complete proof")
  return dict(codec="zlib",file=write(out/name,packed),decoded=pin(raw))
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("source-only gate forbids child processes and network")
 sys.addaudithook(audit)
 try:
  bind(P(__file__).absolute());bind(here/"COMMON_SOURCE.original.py",COMMON)
  cfg=parse(bind(here/"FIXED_INPUTS.json",{"bytes":1065,"sha256":"cf35ba72e000c31f0c2f3310b15ae7e5d7c77591de7a04c28b08cd0c3ea3b83e"}));fixed={n:bind(here/relative(n),e)for n,e in cfg["files"].items()}
  S=parse(fixed["PATCH_SPEC.json"]);I=parse(bind(ip,PARENT))
  need(I["schema"]=="r47.composed-half-backward-fill-query-source.v1"and I["unit_count"]==64 and len(I["limits"])==14,"fixed8c source parent")
  need(ident(S["parent_source_index"])==PARENT,"exact patch parent")
  def control(name,file):return module(name,here/file,cfg["files"][file])
  T=control("_rename_transform","TRANSFORM.py");V=control("_rename_verifier","INDEPENDENT_VERIFY.py")
  D=control("_declaration_guard","SSA_DECLARATION_UNIQUENESS.py");SG=control("_original_ssa_guard","NATIVE_SSA_CAPACITY_GUARD.py")
  proof=V.verify(S);negative=D.negative_controls()
  need(proof["status"]=="PASS_EXACT_LOCAL_ALPHA_RENAME_AND_COMPLETE_DECLARATION_SOURCE_PROOF_ONLY"and negative["status"]=="PASS_DECLARATION_CONTROLS","independent controls")
  before={}
  for group,directory,count in U.GROUPS:
   need(len(I[group])==count,"original110 population");root=base/directory
   need({p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(I[group]),"exact base members")
   before[group]={n:bind(root/relative(n),e)for n,e in I[group].items()}
  M=module("_original_builder",base/"source82"/BP,BUILDER);need(M.LIMITS==I["limits"],"all14 unchanged limits")
  manifest=parse(before["source82"][MP]);need(enc(manifest)==before["source82"][MP],"whole manifest encoding")
  def old_read(path,digest=None):
   b=bind(path)
   if digest is not None:need(pin(b)["sha256"]==digest,"parent digest")
   return b
  runtime,units,old_summary=M.check_sources(manifest,base/"source82"/PREFIX,old_read)
  oldp=M.parse_source(runtime);name=S["name"];owner=S["owner"]
  need(oldp["functions"]==4455 and len(units)==64,"complete4455/64")
  oldbody=S["whole_before"].encode();newbody=S["whole_after"].encode()
  need(oldp["definitions"][name]==oldbody and pin(oldbody)==S["before"]and pin(newbody)==S["after"],"whole exact body")
  need(T.forward(oldbody,S)==newbody and T.inverse(newbody,S)==oldbody,"complete function inverse")
  olddecl=D.scan(M,runtime,units)
  need(olddecl["aggregate_functions"]==4455 and olddecl["unit_function_instances"]==4483 and len(olddecl["violations"])==2,"complete failed-parent census")
  for row in olddecl["violations"]:
   need(row["function"]==name and row["scope"]in("aggregate","scan3920v1_28")and len(row["duplicates"])==1,"only frozen duplicate")
   du=row["duplicates"][0];need(du["first"]["name"]==du["second"]["name"]=="ck_at"and du["first"]["block"]=="conj_candidate_kind"and du["second"]["block"]=="cast_query_kind","exact old collision")
  after={g:dict(v)for g,v in before.items()}
  for path in(RP,owner):
   raw=before["source82"][path];need(raw.count(oldbody)==1,"one complete function")
   new=raw.replace(oldbody,newbody,1);need(new.count(newbody)==1 and new.replace(newbody,oldbody,1)==raw,"whole source inverse")
   after["source82"][path]=new
  need(T.forward_owner(before["source82"][owner],S)==after["source82"][owner]and T.inverse_owner(after["source82"][owner],S)==before["source82"][owner],"whole owner independent inverse")
  newp=M.parse_source(after["source82"][RP])
  need(newp["signatures"]==oldp["signatures"]and newp["calls"]==oldp["calls"],"all ABIs and callee sets")
  need(set(newp["definitions"])==set(oldp["definitions"]),"no added/removed function")
  for n,b in oldp["definitions"].items():need(newp["definitions"][n]==(newbody if n==name else b),"other4454 whole bodies unchanged")
  for key in("functions","blocks","instructions"):need(newp[key]==oldp[key]==I[key],"unchanged counts")
  m=copy.deepcopy(manifest);need("expected_native_sha256"not in m,"no inherited native qualification")
  m["name"]="current96_composed_half_query_unique_ssa_r47_v1";m["runtime"]["sha256"]=pin(after["source82"][RP])["sha256"]
  changed_unit=0
  for e in m["units"]:
   if PREFIX+"/"+e["path"]==owner:
    need("expected_object_sha256"not in e,"no inherited object qualification");e["sha256"]=pin(after["source82"][owner])["sha256"];changed_unit+=1
  need(changed_unit==1,"one owner");after["source82"][MP]=enc(m)
  reverse_manifest=copy.deepcopy(m);reverse_manifest["name"]=manifest["name"];reverse_manifest["runtime"]=manifest["runtime"]
  for e,old in zip(reverse_manifest["units"],manifest["units"]):
   need({k:v for k,v in e.items()if k!="sha256"}=={k:v for k,v in old.items()if k!="sha256"},"only owner manifest digest")
   if PREFIX+"/"+e["path"]==owner:e["sha256"]=old["sha256"]
  need(enc(reverse_manifest)==before["source82"][MP],"whole manifest inverse")
  candidate=out/"candidate";endpoints={}
  for group,directory,count in U.GROUPS:
   endpoints[group]={}
   for n,b in after[group].items():
    if group!="source82":need(b==before[group][n],"all28 clients unchanged");ast.parse(b,n)
    endpoints[group][n]=write(candidate/directory/relative(n),b)
  def new_read(path,digest=None):
   b=read(path)
   if digest is not None:need(pin(b)["sha256"]==digest,"candidate source digest")
   return b
  final_runtime,final_units,summary=M.check_sources(m,candidate/"source82"/PREFIX,new_read)
  need(final_runtime==after["source82"][RP]and summary["module_dependencies"]==old_summary["module_dependencies"],"whole64 unchanged DAG")
  unit_rows=[];external=0
  for (oe,ob,ou),(ne,nb,nu)in zip(units,final_units):
   need(oe["name"]==ne["name"]and oe["path"]==ne["path"],"original64 order")
   for field in("signatures","imports","exports","calls"):need(ou[field]==nu[field],"complete unchanged64 "+field)
   if PREFIX+"/"+oe["path"]!=owner:need(ob==nb,"other63 units unchanged")
   external+=sum(t.decode()in nu["imports"]for t in M.CALL.findall(nb))
   unit_rows.append(dict(name=ne["name"],before=pin(ob),after=pin(nb),signatures=len(nu["signatures"]),functions=nu["functions"],blocks=nu["blocks"],instructions=nu["instructions"],complete_ABIs_imports_exports_callees_unchanged=True))
  need(external==I["external_calls"],"original external calls")
  ps=SG.verify(M,runtime,units,fixed["SSA_CHECK.original.py"],fixed["SSA_PROFILE.json"])
  ns=SG.verify(M,final_runtime,final_units,fixed["SSA_CHECK.original.py"],fixed["SSA_PROFILE.json"])
  need(ps["status"]==ns["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and ns["aggregate_functions"]==4455 and ns["unit_function_instances"]==4483 and ns["maximum_highest_slot"]<=2047,"all original native SSA capacity")
  newdecl=D.scan(M,final_runtime,final_units)
  need(newdecl["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS"and newdecl["aggregate_functions"]==4455 and newdecl["unit_function_instances"]==4483 and not newdecl["violations"],"all4455/4483 declarations unique")
  dp=zwrite("COMPLETE_DECLARATION_UNIQUENESS.json.zlib",dict(before=olddecl,after=newdecl,controls=negative))
  sp=zwrite("ORIGINAL_NATIVE_SSA_ALL_FUNCTIONS.json.zlib",dict(parent=ps,candidate=ns))
  fp=write(out/"COMPLETE_FUNCTION_ALPHA_RENAME_PROOF.json",dict(specification=dict(path=str(here/"PATCH_SPEC.json"),**cfg["files"]["PATCH_SPEC.json"]),proof=proof,all4454_other_bodies_unchanged=True))
  up=write(out/"ORIGINAL64_ABI_AND_DAG_PROOF.json",dict(units=unit_rows,before=old_summary,after=summary,limits=M.LIMITS))
  index=dict(schema=SCHEMA,status=STATUS,**{k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count","limits")},parent_index=dict(path=str(ip),**PARENT),actual_source=True,actual_cold=None,actual_native=None,**endpoints)
  inverse=dict(schema="r47.composed-half-query-unique-ssa.complete110-inverse.v1",before_index=I,after_index=index,whole_forward_inverse=True,groups={})
  for group,directory,count in U.GROUPS:
   inverse["groups"][group]={}
   for n,b in before[group].items():
    a=after[group][n];restored=a
    if group=="source82"and n in(RP,owner):restored=a.replace(newbody,oldbody,1)
    elif group=="source82"and n==MP:restored=enc(reverse_manifest)
    need(restored==b,"whole110 reverse")
    inverse["groups"][group][n]=dict(before=pin(b),after=pin(a),before_utf8=b.decode(),after_utf8=a.decode())
  iv=zwrite("COMPLETE_SOURCE82_CLIENT28_INVERSE.json.zlib",inverse)
  changed=sorted(n for n in before["source82"]if before["source82"][n]!=after["source82"][n]);need(set(changed)=={RP,MP,owner},"exact three files")
  for group,directory,count in U.GROUPS:
   for n,e in endpoints[group].items():need(read(e["path"])==after[group][n],"final whole110 readback")
  for path,b in inputs.items():need(read(path)==b,"all original inputs unchanged")
  need(not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"no Torch")
  ix=write(out/"STATIC_SOURCE_INDEX.json",index)
  R.update(status=STATUS,source_index=ix,assembly=str(candidate),parent_index=dict(path=str(ip),**PARENT),full_source_inverse=iv,source_body_proof=fp,unit_proof=up,
   declaration_uniqueness_proof=dp,native_ssa_proof=sp,native_ssa_counts=dict(parent_functions=ps["aggregate_functions"],candidate_functions=ns["aggregate_functions"],parent_unit_instances=ps["unit_function_instances"],candidate_unit_instances=ns["unit_function_instances"],parent_max=ps["maximum_highest_slot"],candidate_max=ns["maximum_highest_slot"]),
   all64_original14_passed=True,all_functions_and64_native_ssa_passed=True,all_declarations_unique=True,original_native_ssa_limit=2047,complete82_forward_inverse=True,complete28_forward_inverse=True,all28_clients_unchanged=True,
   changed_functions=[name],new_functions=[],unchanged_original_function_count=4454,changed_files=changed,counts_before={k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")},counts_after={k:index[k]for k in("functions","blocks","instructions","external_calls","unit_count")},
   limits=M.LIMITS,all_inputs={p:pin(b)for p,b in inputs.items()},all_inputs_unchanged=True,parent_duplicate_preserved_as_failure=True,failed_cold=S["failed_cold"])
 except BaseException as e:R.update(status="FAIL_COMPOSED_HALF_QUERY_UNIQUE_SSA_SOURCE_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();rp=write(out/"REPORT.json",R)
  hp=write(out/"HANDOFF.json",dict(schema="r47.composed-half-query-unique-ssa.source-handoff.v1",status=R["status"],report=rp,source_index=R.get("source_index"),assembly=R.get("assembly"),full_source_inverse=R.get("full_source_inverse"),source_body_proof=R.get("source_body_proof"),unit_proof=R.get("unit_proof"),declaration_uniqueness_proof=R.get("declaration_uniqueness_proof"),native_ssa_proof=R.get("native_ssa_proof"),native_ssa_counts=R.get("native_ssa_counts"),actual_cold=None,actual_native=None,full_SOURCE_admission=None))
  print(json.dumps(dict(status=R["status"],handoff=hp,report=rp),sort_keys=True),flush=True)
 return 0 if R["status"]==STATUS else 1
if __name__=="__main__":raise SystemExit(main())
