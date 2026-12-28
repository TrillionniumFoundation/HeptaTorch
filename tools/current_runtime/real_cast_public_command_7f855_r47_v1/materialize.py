#!/usr/bin/env python3
"""Materialize the fixed7f855 public60018 bridge under the original source gates."""
import argparse,ast,concurrent.futures,copy,hashlib,json,os,pathlib,sys,time,traceback,types,zlib
P=pathlib.Path
G=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
RP="tools/current_runtime/source/runtime.hepta";MP="tools/current_runtime/source/manifest.json";BP="tools/current_runtime/build.py";PREFIX="tools/current_runtime/source"
STATUS="PASS_EXACT7F855_PUBLIC60018_BRIDGE_SOURCE_ONLY"
COMMON={"bytes":24886,"sha256":"e1392c237a7cd42d98fa8ab545dc222e023a2008d8f268b36b5dedf38e1a8a98"}
DEPENDENCIES={"bytes":2967,"sha256":"316fce1fc9a4579fe2a512bfe34ddb49c119760319bc6d762f0dfbebe13c4c43"}
def main():
 ap=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 for n in("base-assembly","base-index","output"):ap.add_argument("--"+n,type=P,required=True)
 a=ap.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize):raise ValueError("use Python -I -S -B without -O")
 here=P(__file__).absolute().parent;base=a.base_assembly.absolute();ip=a.base_index.absolute();out=a.output.absolute()
 raw=(here/"COMMON_SOURCE.original.py").read_bytes()
 if dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())!=COMMON:raise ValueError("original common source")
 U=types.ModuleType("_public60018_common");U.__file__=str(here/"COMMON_SOURCE.original.py");exec(compile(raw,U.__file__,"exec"),U.__dict__)
 need,pin,ident,enc,parse,relative,read,write=U.need,U.pin,U.ident,U.enc,U.parse,U.relative,U.read,U.write
 need(base.is_dir()and not any(p.is_symlink()for p in(base,*base.parents)),"ordinary base directory")
 need(not out.exists()and out!=base and base not in out.parents and out not in base.parents and here not in out.parents,"fresh isolated output")
 need(not any(p.is_symlink()for p in(out,*out.parents)),"ordinary output");out.mkdir(parents=True)
 inputs={};R=dict(schema="r47.public60018.bridge.source-report.v1",status="STARTING",started_time_ns=time.time_ns(),compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,actual_cold=None,actual_native=None,old_native_qualification_transferred=False)
 def bind(path,expected=None):
  path=P(path);b=read(path)
  if expected is not None:need(pin(b)==ident(expected),"whole fixed input "+str(path))
  need(str(path)not in inputs or inputs[str(path)]==b,"stable input");inputs[str(path)]=b;return b
 def module(name,path,expected):
  b=bind(path,expected);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(b,m.__file__,"exec"),m.__dict__);return m
 def packed(name,value):
  b=enc(value);z=zlib.compress(b,9);need(zlib.decompress(z)==b,"whole lossless proof");return dict(codec="zlib",file=write(out/name,z),decoded=pin(b))
 def no_process(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("source-only gate prohibits processes/network")
 sys.addaudithook(no_process)
 try:
  self_raw=bind(P(__file__).absolute());D=parse(bind(here/"DEPENDENCIES.json",DEPENDENCIES))
  for n,e in D["files"].items():bind(here/relative(n),e)
  def dep(n):return D["files"][n]
  fixed_raw=bind(here/"PARENT_SOURCE_INDEX.json",dep("PARENT_SOURCE_INDEX.json"));fixed=parse(fixed_raw)
  parent_raw=bind(ip);I=parse(parent_raw);projected=copy.deepcopy(I);locators=[]
  need(set(I)==set(fixed),"complete original index fields")
  for role,directory,count in G:
   need(set(I[role])==set(fixed[role])and len(I[role])==count,"complete110 membership")
   for n,e in I[role].items():
    need(set(e)==set(fixed[role][n])and ident(e)==ident(fixed[role][n])and P(e["path"]).is_absolute(),"complete110 identity")
    locators.append(dict(role=role,name=n,recorded=fixed[role][n]["path"],provided=e["path"],actual=str(base/directory/relative(n)),identity=ident(e)))
    projected[role][n]["path"]=fixed[role][n]["path"]
  need(set(I["parent_index"])==set(fixed["parent_index"])and P(I["parent_index"]["path"]).is_absolute(),"original parent locator")
  projected["parent_index"]["path"]=fixed["parent_index"]["path"];need(projected==fixed,"only110 paths and parent locator may differ")
  S=parse(bind(here/"PATCH_SPEC.json",dep("PATCH_SPEC.json")));A=parse(bind(here/"ADAPTATION.json",dep("ADAPTATION.json")));E=parse(bind(here/"SOURCE_EVIDENCE.json",dep("SOURCE_EVIDENCE.json")))
  need(A["fixed_parent"]==E["parent"]==pin(fixed_raw)and A["original_patch"]==dep("PATCH_SPEC.json"),"fixed component parent/spec")
  T=module("_public60018_transform",here/"TRANSFORM.py",dep("TRANSFORM.py"));T.validate(S,A)
  V=module("_public60018_verify",here/"VERIFY.py",dep("VERIFY.py"));before={}
  for role,directory,count in G:
   root=base/directory;need(root.is_dir()and not any(p.is_symlink()for p in root.rglob("*")),"ordinary whole tree")
   need({p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(I[role]),"exact tree membership")
   before[role]={n:bind(root/relative(n),e)for n,e in I[role].items()}
  for role,row in E["clients"].items():
   b=before[role][row["file"]];need(pin(b)==row["whole_file"]and pin(row["method_utf8"].encode())==row["method"]and b.count(row["method_utf8"].encode())==1,"full unchanged Tensor.to")
  B=dict(bytes=18797,sha256="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46")
  need(pin(before["source82"][BP])==B,"original complete builder");M=module("_public60018_builder",base/"source82"/BP,B)
  need(M.LIMITS==I["limits"]==A["pinned_original14_limits"]and len(M.LIMITS)==14,"all14 original limits")
  manifest=parse(before["source82"][MP]);need(enc(manifest)==before["source82"][MP],"whole canonical manifest")
  def old_read(path,digest=None):
   b=bind(path);need(digest is None or pin(b)["sha256"]==digest,"original parent source identity");return b
  runtime,old_units,old_summary=M.check_sources(manifest,base/"source82"/PREFIX,old_read)
  need(runtime==before["source82"][RP]and len(old_units)==64,"all64 original source")
  after={role:dict(files)for role,files in before.items()};after["source82"]=T.apply(before["source82"],S,A)
  need(T.apply(after["source82"],S,A,reverse=True)==before["source82"],"complete82 transform reverse")
  for row in A["owners"]:
   need(bind(here/relative(row["before_file"]),row["before"])==before["source82"][row["path"]],"whole packaged preimage")
   need(bind(here/relative(row["after_file"]),row["after"])==after["source82"][row["path"]],"whole packaged postimage")
  p=M.parse_source(after["source82"][RP]);m=copy.deepcopy(manifest);owners={r["path"]for r in A["owners"]}
  need("expected_native_sha256"not in m and all("expected_object_sha256"not in r for r in m["units"]),"no inherited object/image qualification")
  m["name"]="current_public60018_bridge_exact7f855_r47_v1";m["runtime"].update(sha256=pin(after["source82"][RP])["sha256"],**{k:p[k]for k in("functions","blocks","instructions")})
  for row in m["units"]:
   path=PREFIX+"/"+row["path"]
   if path in owners:row["sha256"]=pin(after["source82"][path])["sha256"]
  after["source82"][MP]=enc(m);backm=copy.deepcopy(m);backm["name"]=manifest["name"];backm["runtime"]=copy.deepcopy(manifest["runtime"])
  for row,old in zip(backm["units"],manifest["units"]):
   need({k:v for k,v in row.items()if k!="sha256"}=={k:v for k,v in old.items()if k!="sha256"},"all other manifest fields")
   if PREFIX+"/"+row["path"]in owners:row["sha256"]=old["sha256"]
  need(enc(backm)==before["source82"][MP],"complete manifest inverse")
  candidate=out/"candidate";endpoints={role:{}for role,directory,count in G};tasks=[]
  for role,directory,count in G:
   for n,b in after[role].items():
    if role!="source82":need(b==before[role][n],"all28 clients unchanged");ast.parse(b,n)
    tasks.append((role,n,candidate/directory/relative(n),b))
  need(len(tasks)==110 and len({str(t[2])for t in tasks})==110,"110 distinct fresh files")
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   futures=[pool.submit(write,path,b)for role,n,path,b in tasks]
   for (role,n,path,b),future in zip(tasks,futures):endpoints[role][n]=future.result()
  def final_read(path,digest=None):
   b=read(path);need(digest is None or pin(b)["sha256"]==digest,"original candidate identity");return b
  final_runtime,units,summary=M.check_sources(m,candidate/"source82"/PREFIX,final_read)
  need(final_runtime==after["source82"][RP],"complete candidate source readback")
  abi=V.verify(M,before["source82"],after["source82"],S,A,old_units,units,old_summary,summary,E)
  SG=module("_public60018_ssa",here/"NATIVE_SSA_CAPACITY_GUARD.py",dep("NATIVE_SSA_CAPACITY_GUARD.py"))
  checker=bind(here/"SSA_CHECK.original.py",dep("SSA_CHECK.original.py"));profile=bind(here/"SSA_PROFILE.json",dep("SSA_PROFILE.json"))
  oldssa=SG.verify(M,runtime,old_units,checker,profile);newssa=SG.verify(M,final_runtime,units,checker,profile)
  need(oldssa["status"]==newssa["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and newssa["maximum_highest_slot"]<=2047,"native SSA limit unchanged")
  DU=module("_public60018_unique",here/"SSA_DECLARATION_UNIQUENESS.py",dep("SSA_DECLARATION_UNIQUENESS.py"))
  dc=DU.negative_controls();uniq=DU.scan(M,final_runtime,units);need(uniq["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS","all formal/block/result declarations")
  model=module("_public60018_model",here/"MODEL.py",dep("MODEL.py"))
  trace_path=out/"COMPLETE_COMMAND_MODEL.jsonl.zlib";compressor=zlib.compressobj(9);digest=hashlib.sha256();trace_bytes=trace_rows=0
  with trace_path.open("xb")as stream:
   def emit(row):
    nonlocal trace_bytes,trace_rows
    b=model.encoded(row);digest.update(b);trace_bytes+=len(b);trace_rows+=1;stream.write(compressor.compress(b))
   mr=model.verify(S,emit);stream.write(compressor.flush());stream.flush();os.fsync(stream.fileno())
  z=read(trace_path);de=zlib.decompressobj();check=hashlib.sha256();actual_bytes=actual_rows=0
  for offset in range(0,len(z),1048576):
   b=de.decompress(z[offset:offset+1048576]);check.update(b);actual_bytes+=len(b);actual_rows+=b.count(b"\n")
  b=de.flush();check.update(b);actual_bytes+=len(b);actual_rows+=b.count(b"\n")
  need(de.eof and not de.unused_data and not de.unconsumed_tail and actual_bytes==trace_bytes and actual_rows==trace_rows and check.hexdigest()==digest.hexdigest(),"whole model trace exact readback")
  need(mr["wire_descriptor_states"]==80232 and mr["callee_contract_states"]==640 and len(mr["negative_controls"])==22 and all(r["detected"]for r in mr["negative_controls"]),"complete original model population")
  tr=dict(codec="zlib",file=dict(path=str(trace_path),**pin(z)),decoded=dict(bytes=trace_bytes,sha256=digest.hexdigest()),rows=trace_rows)
  mr["transcript"]=tr;model_report=write(out/"COMMAND_MODEL_REPORT.json",mr)
  PM=module("_public60018_population",here/"POPULATION_MODEL.py",dep("POPULATION_MODEL.py"))
  population=PM.verify(model,S,parse(bind(here/"evidence/ORIGINAL344_CASES.json",dep("evidence/ORIGINAL344_CASES.json"))),parse(bind(here/"evidence/CANONICAL344_CLASSIFICATION.json",dep("evidence/CANONICAL344_CLASSIFICATION.json"))))
  inverse_source=T.apply(after["source82"],S,A,reverse=True);inverse_source[MP]=enc(backm);need(inverse_source==before["source82"],"complete82 plus manifest inverse")
  index=dict(schema="r47.public60018.bridge.exact7f855.static-source-index.v1",status=STATUS,**A["expected_counts"],limits=M.LIMITS,parent_index=dict(path=str(ip),**pin(parent_raw)),fixed_parent_index=dep("PARENT_SOURCE_INDEX.json"),actual_source=True,actual_cold=None,actual_native=None,**endpoints)
  inverse=dict(schema="r47.public60018.bridge.complete110-inverse.v1",before_index=I,after_index=index,whole_forward_inverse=True,groups={})
  for role,directory,count in G:
   inverse["groups"][role]={}
   for n,b in before[role].items():
    a=after[role][n];need(read(endpoints[role][n]["path"])==a,"all110 final readback")
    inverse["groups"][role][n]=dict(before=pin(b),after=pin(a),before_utf8=b.decode(),after_utf8=a.decode())
  need({n for n in before["source82"]if before["source82"][n]!=after["source82"][n]}==set(A["changed_source_paths"]),"exact4 source files")
  for path,b in inputs.items():need(read(path)==b,"all complete inputs unchanged")
  need(not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"Torch not imported")
  iv=packed("COMPLETE_SOURCE82_CLIENT28_INVERSE.json.zlib",inverse);av=packed("COMPLETE64_ABI_DAG_PROOF.json.zlib",abi)
  sv=packed("COMPLETE_SSA_AND_DECLARATION_PROOF.json.zlib",dict(parent=oldssa,candidate=newssa,uniqueness=uniq,controls=dc));pv=packed("COMPLETE_ORIGINAL344_COMMAND_PROJECTION.json.zlib",population)
  lp=write(out/"PARENT_LOCATOR_PROJECTION.json",dict(fixed=dep("PARENT_SOURCE_INDEX.json"),actual=dict(path=str(ip),**pin(parent_raw)),locators=locators,original_ancestor=fixed["parent_index"],actual_ancestor=I["parent_index"],all_other_fields_identical=True));ix=write(out/"STATIC_SOURCE_INDEX.json",index)
  R.update(status=STATUS,assembly=str(candidate),source_index=ix,full_source_inverse=iv,complete_abi_dag=av,complete_ssa=sv,command_model=model_report,command_model_trace=tr,original344_projection=pv,locator_projection=lp,all64_original14_passed=True,all110_exact_inverse=True,all28_clients_unchanged=True,counts_before=A["parent_counts"],counts_after=A["expected_counts"],changed_functions=A["aggregate_changed_functions"],relocated_unchanged_function=A["relocated_unchanged_function"],changed_source_paths=A["changed_source_paths"],all_inputs={path:pin(b)for path,b in inputs.items()},all_inputs_unchanged=True,entry=pin(self_raw),scope="Source and bounded command contracts only. No new conversion/gradient/Owner/native qualification.")
 except BaseException as e:R.update(status="FAIL_EXACT7F855_PUBLIC60018_BRIDGE_SOURCE_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();rp=write(out/"REPORT.json",R)
  h=write(out/"HANDOFF.json",dict(schema="r47.public60018.bridge.exact7f855.handoff.v1",status=R["status"],report=rp,assembly=R.get("assembly"),source_index=R.get("source_index"),full_source_inverse=R.get("full_source_inverse"),complete_abi_dag=R.get("complete_abi_dag"),command_model=R.get("command_model"),command_model_trace=R.get("command_model_trace"),original344_projection=R.get("original344_projection"),complete_ssa=R.get("complete_ssa"),actual_cold=None,actual_native=None))
  print(json.dumps(dict(status=R["status"],handoff=h,report=rp),sort_keys=True),flush=True)
 return 0 if R["status"]==STATUS else 1
if __name__=="__main__":raise SystemExit(main())
