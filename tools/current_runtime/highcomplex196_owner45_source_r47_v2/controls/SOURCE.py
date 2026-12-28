"""Complete physical45 SOURCE with the five unchanged original semantic populations.
The separately completed196 Owner gate is bound by every original record, not rerun.
"""
import argparse,ast,concurrent.futures,hashlib,json,os,resource,stat,sys,time,traceback,types,zlib
from pathlib import Path
COMPONENT={"bytes":14580,"sha256":"7789537ee4eaeba9ab5d2839641e16d6dff472f4e7fb2b19ebe266e148f05676"}
PARENT={"bytes":38888,"sha256":"ef9b0c8cc9a6d20bef33ce8efd7723c95d0ce69bede922f3af3e8562e31b4243"}
SPEC45={"bytes":1241749,"sha256":"fd39e39096f6ebd3145678fa1fc51223061e103f134841304f68ed34f62832e9"}
SPEC38={"bytes":1170396,"sha256":"71818e9d2fdb0ea6c07e2c12d02ceebc318de2256fe4183eb016fb8d81f1d06d"}
FULL_CORE={"bytes":54620,"sha256":"c1a60fa7117fbfb574f80e7a5f12efc58a66256cdc09bcf1277caca5c161b96c"}
FULL_INPUTS={"bytes":5535,"sha256":"e91f9f045204dafe70792b91396183de8844971ad25f291a38723659c25766f0"}
CONTRACT={"bytes":2347,"sha256":"f28b70358928a332f2bfd3aa53af8fd87471f6655432eadcb150df9b9386fdc5"}
OWNER_BINDING={"bytes":10268,"sha256":"42d6578f065cc06f69d92d6f87eb0922b34217a1b4cf3ab638e9a71a6089661c"}
OWNER_INPUTS={"bytes":67489,"sha256":"c6e379e1bdd85a64e28215e2643b37f3ce88485c08324bcda5af714139331126"}
OWNER_ARCHIVE_REPORT={"bytes":8828,"sha256":"a28f23647b7268a6a1735a87856991a13045e5ec71b41f8a3e6b6018dd2e2ca6"}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
RP="tools/current_runtime/source/runtime.hepta"
MP="tools/current_runtime/source/manifest.json"
BP="tools/current_runtime/build.py"
PREFIX="tools/current_runtime/source"
STATUS="PASS_PHYSICAL_OWNER45_AND_FIVE_ORIGINAL_SEMANTIC_GROUPS"
PENDING=("owner_complete","adjoint_complete","integer_getter_complete","client_diagnostics_complete","graph_lifecycle_complete")
UNIT="heptatorch-r47-c188-highcomplex196-owner45-source-v2-followupv2.service"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 need(type(b)is bytes,"complete bytes");return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,expected=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute ordinary file")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);c=p.lstat()
  need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 finally:os.close(fd)
 if expected is not None:need(pin(b)==ident(expected),"complete byte identity "+str(p))
 return b
def relative(n):
 p=Path(n);need(n and str(p)==n and not p.is_absolute()and all(x not in(".","..","")for x in p.parts),"normalized relative name");return p
def put(p,value):
 b=value if type(value)is bytes else enc(value);p=Path(p)
 need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary independent output")
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"complete durable output readback");return dict(path=str(p),**pin(b))
def packed(p,value):
 raw=enc(value);data=zlib.compress(raw,6);z=zlib.decompressobj();back=z.decompress(data,len(raw)+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and back==raw,"complete compressed inverse")
 return dict(compressed=put(p,data),decoded=pin(raw))

def module(name,raw,path):
 ast.parse(raw,str(path));compile(raw,str(path),"exec")
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def load_inputs(package,base,index,manifest_sha256):
 package=Path(package).absolute();base=Path(base).absolute();index=Path(index).absolute()
 need(package.is_dir()and base.is_dir(),"existing complete input directories")
 raw=read(package/"CONTROL_MANIFEST.json");need(pin(raw)["sha256"]==manifest_sha256,"explicit complete control manifest")
 manifest=parse(raw);need(manifest["schema"]=="r47.owner45.complete-source-control-manifest.v1","one complete current control closure")
 rows=manifest["files"];need(type(rows)is dict and "SOURCE.py"in rows and "CONTROL_MANIFEST.json"not in rows,"closed manifest without self cycle")
 observed=set()
 for f in package.rglob("*"):
  need(not f.is_symlink()and(stat.S_ISREG(f.lstat().st_mode)or stat.S_ISDIR(f.lstat().st_mode)),"ordinary complete control files")
  if f.is_file():observed.add(f.relative_to(package).as_posix())
 need(observed==set(rows)|{"CONTROL_MANIFEST.json"},"no missing or unlisted physical control")
 inputs={str(package/"CONTROL_MANIFEST.json"):pin(raw)};fixed={}
 for n,row in rows.items():
  path=package/relative(n);value=read(path,row);fixed[n]=value;inputs[str(path)]=pin(value)
  if n.endswith(".py"):ast.parse(value,n);compile(value,n,"exec")
 for n,expected in (("COMPONENT.py",COMPONENT),("SPEC45.json",SPEC45),("SPEC38.json",SPEC38),("FULL_SEMANTIC_CORE.py",FULL_CORE),("FULL_SEMANTIC_INPUTS.json",FULL_INPUTS),("FULL_SEMANTIC_CONTRACT.json",CONTRACT),("OWNER196_BINDING.py",OWNER_BINDING),("OWNER196_ARCHIVE_INPUTS.json",OWNER_INPUTS),("OWNER196_ARCHIVE_REPORT.json",OWNER_ARCHIVE_REPORT)):
  need(pin(fixed[n])==expected,"complete frozen control "+n)
 need(read(Path(__file__).absolute())==fixed["SOURCE.py"],"this full SOURCE executable is the frozen control")
 ix=read(index,PARENT);inputs[str(index)]=pin(ix);I=parse(ix)
 core_config=parse(fixed["FULL_SEMANTIC_INPUTS.json"]);contract=parse(fixed["FULL_SEMANTIC_CONTRACT.json"])
 need(core_config["original_outer_resource"]==contract["outer_resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648),"unchanged one total SOURCE budget")
 need(tuple(contract["original_semantic_groups"])==PENDING and contract["parent"]==PARENT and contract["spec45"]==SPEC45 and contract["spec38"]==SPEC38,"all original populations and exact functional lineage")
 core_fixed={n:fixed["semantic_core/"+n]for n in core_config["files"]}
 need(len(core_fixed)==35 and {n[len("semantic_core/"):]for n in fixed if n.startswith("semantic_core/")}==set(core_config["files"]),"complete original35 semantic input closure")
 for n,expected in core_config["files"].items():need(pin(core_fixed[n])==ident(expected),"unchanged original model input "+n)
 for n,expected in contract["unchanged_original_verifiers"].items():need(pin(core_fixed[n])==expected,"complete original verifier body "+n)
 groups={};locators={}
 for g,directory,count in GROUPS:
  need(len(I[g])==count,"complete parent population");groups[g]={};locators[g]={}
  for n,row in I[g].items():
   path=base/directory/relative(n);value=read(path,row);groups[g][n]=value;inputs[str(path)]=pin(value)
   locators[g][n]=dict(original_path=row["path"],physical_path=str(path),**pin(value))
 need(pin(groups["source82"][BP])==BUILDER,"whole original builder")
 M=module("_owner45_original_native_builder",groups["source82"][BP],base/"source82"/BP)
 C=module("_owner45_exact_function_component",fixed["COMPONENT.py"],package/"COMPONENT.py")
 context=C.assemble(groups,ix,fixed["SPEC45.json"],fixed["SPEC38.json"],M,base/"source82"/PREFIX)
 need(context["composition"]["physical_runtime"]==contract["physical_runtime"]and context["composition"]["semantic_runtime"]==contract["semantic_runtime"],"complete physical and semantic runtime identities")
 return dict(package=package,base=base,index=index,index_raw=ix,manifest_raw=raw,manifest=manifest,fixed=fixed,inputs=inputs,locators=locators,core_fixed=core_fixed,contract=contract,context=context,C=C,M=M)
def original_physical_checks(prepared,candidate=None):
 C=prepared["context"];M=prepared["M"];fixed=prepared["fixed"];package=prepared["package"]
 if candidate is None:runtime=C["after"]["source82"][RP];units=C["units"];summary=C["summary"]
 else:
  root=Path(candidate)/"source82"/PREFIX
  def actual(path,digest=None):
   data=read(path)
   if digest is not None:need(pin(data)["sha256"]==digest,"complete original physical source digest")
   return data
  runtime,units,summary=M.check_sources(C["manifest"],root,actual)
  need(runtime==C["after"]["source82"][RP]and len(units)==64,"all complete physical units equal the fixed logical candidate")
  prior={e["name"]:(raw,u)for e,raw,u in C["units"]}
  for e,raw,u in units:need((raw,u)==prior[e["name"]],"every physical unit byte and full namespace")
 parsed=M.parse_source(runtime);need(parsed==C["physical_parsed"],"complete physical aggregate parse")
 SG=module("_owner45_original_ssa_capacity",fixed["guards/NATIVE_SSA_CAPACITY_GUARD.py"],package/"guards/NATIVE_SSA_CAPACITY_GUARD.py")
 DU=module("_owner45_original_declaration_guard",fixed["guards/SSA_DECLARATION_UNIQUENESS.py"],package/"guards/SSA_DECLARATION_UNIQUENESS.py")
 CFG=module("_owner45_original_cfg_guard",fixed["guards/CFG_EQUIVALENCE.py"],package/"guards/CFG_EQUIVALENCE.py")
 ssa=SG.verify(M,runtime,units,fixed["guards/SSA_CHECK.original.py"],fixed["guards/SSA_PROFILE.json"])
 need(ssa["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and ssa["maximum_highest_slot"]<=2047 and ssa["aggregate_functions"]==4459 and ssa["unit_function_instances"]==4487,"all original native SSA2047 complete function instances")
 declarations=DU.scan(M,runtime,units)
 need(declarations["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS","all complete original SSA declarations")
 cfg=CFG.all_cfg(M,runtime,units)
 need(cfg["status"]=="PASS_ALL_NATIVE_CFG_REACHABILITY"and cfg["aggregate_functions"]==4459 and cfg["unit_function_instances"]==4487,"all original branch/jump CFGs reachable")
 need(M.LIMITS==C["I"]["limits"]and len(M.LIMITS)==14,"all original14 limits preserved")
 C["ssa"]=ssa;C["declarations"]=declarations;C["cfg"]=cfg;C["units"]=units
 return dict(summary=summary,native_ssa=ssa,complete_declarations=declarations,complete_cfg=cfg,all64_and_original14_passed=True,native_compiler_executed=False,native_executed=False)
def bind_completed_owner196(prepared):
 fixed=prepared["fixed"];module_path=prepared["package"]/"OWNER196_BINDING.py"
 B=module("_owner45_completed_original196_binding",fixed["OWNER196_BINDING.py"],module_path)
 def record_read(path,expected=None):
  value=read(path,expected);prepared["inputs"][str(Path(path).absolute())]=pin(value);return value
 result=B.verify(prepared["context"],fixed["OWNER196_ARCHIVE_INPUTS.json"],fixed["OWNER196_RECORD_MAP.json"],fixed["OWNER196_ARCHIVE_REPORT.json"],record_read)
 need(result["status"]=="PASS_BOUND_EXISTING_COMPLETE_OWNER196_MODEL_SAME45"and result["model_reexecuted_here"]is False,"same exact45 actual196 model bound separately")
 return result
def actual_source_envelope():
 text=Path("/proc/self/cgroup").read_text();rows=[r[3:]for r in text.splitlines()if r.startswith("0::")]
 need(len(rows)==1 and rows[0].endswith("/"+UNIT),"one intended whole SOURCE cgroup")
 root=Path("/sys/fs/cgroup")/rows[0].lstrip("/");memory=(root/"memory.max").read_text()
 need(memory.strip()=="2147483648","live original total2GiB memory")
 return dict(cgroup=rows[0],memory_max=memory,cpu_max=(root/"cpu.max").read_text(),unit=UNIT,timeout_seconds=180,memory_max_bytes=2147483648,one_total_budget_for_all_five_groups=True)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original isolated strict interpreter flags")
 ap=argparse.ArgumentParser();ap.add_argument("--package",type=Path,required=True);ap.add_argument("--control-manifest-sha256",required=True);ap.add_argument("--base-assembly",type=Path,required=True);ap.add_argument("--base-index",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);q=ap.parse_args()
 package=q.package.absolute();base=q.base_assembly.absolute();out=q.output.absolute()
 need(base.is_dir()and package.is_dir()and not out.exists()and base not in out.parents and out not in base.parents and package not in out.parents,"new independent physical SOURCE output")
 out.mkdir(parents=True);started=time.time_ns();clock=time.monotonic();cpu=time.process_time_ns();monotonic_start=time.monotonic_ns();phases=[];phase="fixed inputs"
 def mark(name):
  row=dict(name=name,elapsed_ns=time.monotonic_ns()-monotonic_start,cpu_ns=time.process_time_ns()-cpu);phases.append(row);print(json.dumps(dict(source_phase=row),sort_keys=True),flush=True)
 R=dict(schema="r47.highcomplex196.owner45.complete-source.v1",status="STARTING",scope="PHYSICAL45_AND_ALL_FIVE_ORIGINAL_SEMANTIC_GROUPS",started_ns=started,resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),source_gate_executed=True,source_gate_qualification=None,full_SOURCE_admission=None,full_original_semantic_core_reexecuted=False,pending_original_semantic_groups=list(PENDING),model196_reexecuted=False,model196_added_to_SOURCE_budget=False,HIA_interpreter_executed=False,compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,cold_qualification=None,native_qualification=None,prior_native_qualification_transferred=False)
 try:
  envelope=actual_source_envelope();R["actual_resource_envelope"]=envelope
  pre=load_inputs(package,base,q.base_index.absolute(),q.control_manifest_sha256)
  C=pre["C"];context=pre["context"];fixed=pre["fixed"];M=pre["M"]
  self_pin=put(out/"SOURCE.py",fixed["SOURCE.py"]);put(out/"INPUTS.json",dict(package=str(package),control_manifest=dict(path=str(package/"CONTROL_MANIFEST.json"),**pin(pre["manifest_raw"])),base_assembly=str(base),base_index=str(q.base_index.absolute()),output=str(out),controller=self_pin))
  put(out/"PARENT_SOURCE_INDEX.original.json",pre["index_raw"]);put(out/"INPUT_LOCATOR_PROJECTION.json",dict(parent_index=PARENT,raw_original_index_unchanged=True,complete110=pre["locators"],only_file_locations_selected=True))
  mark("all110_and_complete_controls_read_both45_orders_and_inverses")
  phase="all original190 actual196 records bound"
  owner_binding=bind_completed_owner196(pre);owner_binding_pin=put(out/"COMPLETE_ORIGINAL196_MODEL_BINDING.json",owner_binding)
  mark("all190_original196_records_and43_compressed_proofs_bound_no_reexecution")
  phase="complete physical110 durable materialization"
  todo=[(g,d,n,value)for g,d,_ in GROUPS for n,value in context["after"][g].items()]
  need(len(todo)==110 and len({str(out/"candidate"/d/relative(n))for _,d,n,_ in todo})==110,"all110 independent candidate paths")
  def one(row):
   g,d,n,value=row;return g,n,put(out/"candidate"/d/relative(n),value)
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   futures=[pool.submit(one,row)for row in todo];written=[future.result()for future in futures]
  endpoints={g:{}for g,_,_ in GROUPS};physical={g:{}for g,_,_ in GROUPS}
  for g,n,row in written:endpoints[g][n]=row;physical[g][n]=read(row["path"],row)
  need(physical==context["after"],"all110 literal physical readbacks")
  context["after"]=physical;mark("all110_original_write_fsync_and_whole_readback_joined")
  phase="original64_14_SSA_CFG_physical_checks"
  shape=original_physical_checks(pre,out/"candidate")
  structural_pin=packed(out/"COMPLETE_PHYSICAL64_14_SSA_CFG.json.zlib",shape)
  mark("all64_original14_SSA2047_and4459_4487_CFGs")
  phase="all five complete original semantic groups"
  R["HIA_interpreter_executed"]=True
  Core=module("_owner45_five_original_semantic_groups",fixed["FULL_SEMANTIC_CORE.py"],package/"FULL_SEMANTIC_CORE.py")
  core=Core.verify(context,context["semantic"],endpoints,pre["core_fixed"],package/"semantic_core",out/"full-semantic-core",read,put,packed,mark)
  need(core["status"]=="PASS_ALL_FIVE_COMPLETE_ORIGINAL_SEMANTIC_GROUPS"and core["all_original_populations_retained"]is True and core["all_verifier_callables_original"]is True,"all five unchanged original semantic populations actually completed")
  core_pin=put(out/"COMPLETE_ORIGINAL_SEMANTIC_CORE.json",core)
  contract_pin=put(out/"FULL_SEMANTIC_CONTRACT.json",fixed["FULL_SEMANTIC_CONTRACT.json"])
  core_inputs_pin=put(out/"FULL_SEMANTIC_INPUTS.json",fixed["FULL_SEMANTIC_INPUTS.json"])
  R.update(full_original_semantic_core_reexecuted=True,pending_original_semantic_groups=[],historical_semantic_core=core_pin,full_semantic_contract=contract_pin,full_semantic_inputs=core_inputs_pin)
  index=dict(schema="r47.highcomplex196.owner45.complete-source-index.v1",status=STATUS,**context["counts"],limits=dict(M.LIMITS),**endpoints,parent_index=dict(path=str(q.base_index.absolute()),**PARENT),specification=SPEC45,original38_specification=SPEC38,whole_runtime=context["composition"]["physical_runtime"],semantic_runtime=context["composition"]["semantic_runtime"],actual_source=True,source_gate_qualification="PASS_ORIGINAL64_14_AND_FIVE_COMPLETE_ORIGINAL_SEMANTIC_GROUPS",actual_model=dict(original196=owner_binding_pin,original196_reexecuted_here=False,five_original_semantic_groups=core_pin),actual_cold=None,actual_native=None,full_original_semantic_core_reexecuted=True,original196_native_qualification=None)
  phase="all110 full inverse and complete proof preservation"
  inverse=C.full_inverse(context,index)
  inverse_pin=packed(out/"COMPLETE_110_INVERSE.json.zlib",inverse)
  component_pin=put(out/"COMPLETE_110_COMPOSITION.json",context["composition"])
  projection_pin=packed(out/"COMPLETE_45_TO38_SEMANTIC_PROJECTION.json.zlib",dict(schema="r47.owner45.seven-exact-full-body-projection.v1",physical=dict(pin(physical["source82"][RP]),whole_utf8=physical["source82"][RP].decode()),semantic=dict(pin(context["semantic"]),whole_utf8=context["semantic"].decode()),original38_specification=SPEC38,all_original38_complete_rows_unchanged=True,all4452_nonprojected_complete_bodies_and_calls_unchanged=True,full_seven_body_relations=context["composition"]["whole_seven_body_projection"],original196_physical45_binding=owner_binding_pin,five_original_semantic_groups=core_pin,whole_forward_inverse=True))
  phase="complete final input and physical output verification"
  for path,row in pre["inputs"].items():read(path,row)
  for g,_,count in GROUPS:
   need(len(endpoints[g])==count,"all110 final membership")
   for n,row in endpoints[g].items():need(read(row["path"],row)==context["after"][g][n],"all110 final complete literal bytes")
  need(not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"no Torch imported")
  index_pin=put(out/"STATIC_SOURCE_INDEX.json",index)
  changed_source=[n for n,v in physical["source82"].items()if v!=context["parent"]["source82"][n]]
  changed_clients=[g+"/"+n for g in("client14","canonical_client14")for n,v in physical[g].items()if v!=context["parent"][g][n]]
  need(set(changed_clients)==set(context["S"]["clients"])and len(changed_clients)==2,"only the two exact rank-N constructor guards")
  proof_rows=dict(component=component_pin,physical64_14_SSA_CFG=structural_pin,full_source_inverse=inverse_pin,complete_seven_body_semantic_projection=projection_pin,original196_model_binding=owner_binding_pin,five_original_semantic_groups=core_pin,full_semantic_contract=contract_pin,full_semantic_inputs=core_inputs_pin)
  mark("all_complete_proofs_and_final110_identity")
  R.update(status=STATUS,controller=self_pin,source_index=index_pin,assembly=str(out/"candidate"),source_gate_qualification="PASS_ORIGINAL64_14_AND_FIVE_COMPLETE_ORIGINAL_SEMANTIC_GROUPS",full_SOURCE_admission="PASS_ORIGINAL64_14_AND_FIVE_COMPLETE_ORIGINAL_SEMANTIC_GROUPS",full_source_inverse=inverse_pin,proofs=proof_rows,parent_index=PARENT,component=COMPONENT,specification=SPEC45,original38_specification=SPEC38,counts=context["counts"],limits=M.LIMITS,changed_old_functions=45,new_functions=0,other4414_complete_functions_unchanged=True,all_original_function_ABI_preserved=True,existing_provider_imports=context["added_imports"],changed_source_files=changed_source,changed_client_files=changed_clients,other26_client_files_unchanged=True,all110_both_function_orders_equal=True,all110_complete_inverse_equal_parent=True,all64_original14_passed=True,all4459_and4487_SSA2047_unique_and_CFG_reachable=True,all_inputs=pre["inputs"],all_inputs_unchanged=True,original196_model_bound_to_same_complete45=owner_binding_pin,original196_full_proof_decompression_reexecuted_here=False,requires_new_original65_and_native=True)
 except BaseException as e:
  R.update(status="FAIL_PHYSICAL_OWNER45_AND_FIVE_ORIGINAL_SEMANTIC_GROUPS",phase=phase,error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 finally:
  R.update(finished_ns=time.time_ns(),elapsed_seconds=time.monotonic()-clock,cpu_nanoseconds=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,phases=phases)
  rp=put(out/"REPORT.json",R)
  hp=put(out/"HANDOFF.json",dict(schema="r47.highcomplex196.owner45.complete-source-handoff.v1",status=R["status"],report=rp,source_index=R.get("source_index"),assembly=R.get("assembly"),full_source_inverse=R.get("full_source_inverse"),proofs=R.get("proofs"),parent_index=PARENT,specification=SPEC45,original38_specification=SPEC38,actual_source=R.get("source_gate_qualification"),actual_model=R.get("original196_model_bound_to_same_complete45"),full_original_semantic_core_reexecuted=R["full_original_semantic_core_reexecuted"],pending_original_semantic_groups=R["pending_original_semantic_groups"],original196_reexecuted_here=False,original196_native_qualification=None,actual_cold=None,actual_native=None))
  print(json.dumps(dict(status=R["status"],handoff=hp),sort_keys=True),flush=True)
 return 0 if R["status"]==STATUS else 1
if __name__=="__main__":raise SystemExit(main())
