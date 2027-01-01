"""Exact current47 page-cursor SOURCE: complete current physical110, original populations and explicit whole-result relations."""
import argparse,ast,concurrent.futures,copy,gc,hashlib,json,os,resource,stat,sys,time,traceback,types,zlib
from pathlib import Path
COMPOSE={"bytes":26089,"sha256":"89dc4b6e16c0e7d2357304203265211cddd6ef161782985009e0e7fe26235182"}
PARENT={"bytes":38888,"sha256":"ef9b0c8cc9a6d20bef33ce8efd7723c95d0ce69bede922f3af3e8562e31b4243"}
MODEL_CHECK={"bytes":9067,"sha256":"940ab7c98d63b2adf1356c849bdea3a9af4fa372f2d8a1f144f8bc887b328a76"}
MODEL_INPUTS={"bytes":1977,"sha256":"e570ffac0b852f6577f0aac2378274d4c8c53c508fba82a85bfad19cf8a743d7"}
OBLIGATIONS={"bytes":8624,"sha256":"9cc5d2c5f84dcbcd1d8216a1ea99e4310babf437c16cb5389a942ca834c9a3e2"}
PENDING=("owner_complete","adjoint_complete","integer_getter_complete","client_diagnostics_complete","graph_lifecycle_complete")
FULL_CORE={"bytes":50756,"sha256":"648915ea7217d1ca42a07a9c1d54a958622c00f9d5ea050a6628dd659629c36a"}
FULL_INPUTS={"bytes":5535,"sha256":"e91f9f045204dafe70792b91396183de8844971ad25f291a38723659c25766f0"}
FULL_CONTRACT={"bytes":4274,"sha256":"67a5260b02acacbd144a32d767d1011b7f84bcc32167f2d8161b6b854ff9c0d8"}

QUERY_INTEGRATION={"bytes":19167,"sha256":"d86b56eb40830407a451f31c85da2c6b6f936ea24907b29f0ec68efc718f5072"}
QUERY_PHYSICAL_GATE={"bytes":5484,"sha256":"e692b45da2e4972dd649ea9903bf35050e4d07c5d7659bb2e858f4e1aab91d99"}
QUERY_TASK={"bytes":12537,"sha256":"da8406cec21fb5b7f50213cd2bf32d1cdf6cd4629e2641ec0282df290f809901"}
CORE_TASK={"bytes":31594,"sha256":"8103347103c6e6fc004f5204e112629cdcf5e98128f3eed65c702e26ed8fcd60"}
FINAL_READBACK_POOL={"bytes":3999,"sha256":"a829403c2b2e99f43095f0a394449735b096b7792ec588a57b5743bd24aa0e1b"}
QUERY_FIXED_INPUTS={"bytes":25014,"sha256":"354f7bc75043849d5e28565879e8b1ffe6d0807883ec8ce2b1449cdacfaf78f6"}
PHYSICAL_PARENT={"bytes":43784,"sha256":"ba7628698a3aa3e64363cf824a6213aece5bfb2e3333224507f8a26c6a956ff4"}
SOURCE_PARENT={"bytes":44162,"sha256":"c6d8e813b0ee7c6834615cb97a0fff83af4cf5e4dcfe7040a13105224ee2918f"}
ROOT_INTEGRATION={"bytes":25905,"sha256":"7cdf94fdf019cb06039f8bec2f7dc089218bb9b6f9786cec85de4f8d66b09748"}
ROOT_INPUTS={"bytes":2808,"sha256":"d96e6e03d7bcaf0d502f9a4c037ccce1371c5eeb86e9d3089ac6625938a3641d"}
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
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
INITIAL_READ_POPULATIONS={"semantic35":35,"query163":163,"root12":12,"component26":26,"donor_source82":82,"donor_client14":14,"donor_canonical_client14":14,"physical_source82":82,"physical_client14":14,"physical_canonical_client14":14,"candidate110":110}
def initial_read_key(args):
 need(type(args)is tuple and len(args)in(1,2),"original logical read call arity")
 path=Path(args[0]);need(path.is_absolute(),"absolute original logical read path")
 expected=None
 if len(args)==2:
  need(type(args[1])is dict and type(args[1].get("bytes"))is int and args[1]["bytes"]>=0 and type(args[1].get("sha256"))is str,"complete original expected byte identity")
  expected=copy.deepcopy(args[1])
 return dict(path=str(path),arity=len(args),expected=expected)
class OrderedInitialReads:
 def __init__(self,original_read,jobs,scope):
  need(callable(original_read)and type(jobs)is list and type(scope)is str and scope in INITIAL_READ_POPULATIONS and len(jobs)==INITIAL_READ_POPULATIONS[scope],"the original reader and complete fixed initial population")
  self.scope=scope;self.expected_count=INITIAL_READ_POPULATIONS[scope]
  self.original_read=original_read;self.jobs=tuple(tuple(x)for x in jobs)
  self.keys=tuple(initial_read_key(x)for x in self.jobs);self.cursor=0;self.rows=[]
  self.pending={};self.pool=None;self.closed=False;self.completed=False;self.maximum_pending=0
  self.started_ns=time.monotonic_ns();self.started_cpu_ns=time.process_time_ns()
 def _work(self,i):
  args=self.jobs[i];need(initial_read_key(args)==self.keys[i],"unchanged complete scheduled arguments")
  wall=time.monotonic_ns();cpu=time.thread_time_ns()
  value=self.original_read(*args)
  row=dict(index=i,call=self.keys[i],result=pin(value),wall_ns=time.monotonic_ns()-wall,thread_cpu_ns=time.thread_time_ns()-cpu)
  return value,row
 def _submit(self,i):
  need(self.pool is not None and not self.closed and i not in self.pending,"one live scheduled logical read")
  self.pending[i]=self.pool.submit(self._work,i)
  self.maximum_pending=max(self.maximum_pending,len(self.pending))
  need(self.maximum_pending<=4,"at most four pending reads or results")
 def __enter__(self):
  need(self.pool is None and not self.closed,"one four-worker reader scope")
  self.pool=concurrent.futures.ThreadPoolExecutor(max_workers=4)
  try:
   for i in range(4):self._submit(i)
  except BaseException:
   self.pool.shutdown(wait=True,cancel_futures=True);self.closed=True;raise
  return self
 def read(self,*args):
  i=self.cursor
  need(self.pool is not None and not self.closed and i<len(self.jobs),"read only within the complete ordered scope")
  need(initial_read_key(args)==self.keys[i],"same original call order, arity and complete expected argument")
  value,row=self.pending.pop(i).result()
  need(row["index"]==i and row["call"]==self.keys[i],"complete original result belongs to this logical read")
  self.rows.append(row);self.cursor+=1
  if i+4<len(self.jobs):self._submit(i+4)
  return value
 def __exit__(self,kind,error,tb):
  try:
   if kind is None:
    need(self.cursor==len(self.jobs)and len(self.rows)==len(self.jobs)and not self.pending,"all original initial reads and returned results consumed")
    self.completed=True
  finally:
   need(self.pool is not None,"reader pool existed")
   self.pool.shutdown(wait=True,cancel_futures=True);self.closed=True
  return False
 def report(self):
  need(self.closed and self.completed and self.cursor==self.expected_count and len(self.rows)==self.expected_count,"all original reads and workers completed before proof")
  need([r["index"]for r in self.rows]==list(range(self.expected_count))and[self.keys[i]for i in range(self.expected_count)]==[r["call"]for r in self.rows],"complete original logical sequence retained")
  return dict(schema="r47.e09.ordered-initial-stable-readback.v4",status="PASS_ALL_ORIGINAL_INITIAL_STABLE_READS",scope=self.scope,logical_reads=self.expected_count,max_workers=4,maximum_pending=self.maximum_pending,all_workers_joined=True,original_reader_unchanged=True,no_input_or_result_cache=True,all_logical_roles_retained=True,total_read_bytes=sum(r["result"]["bytes"]for r in self.rows),elapsed_ns=time.monotonic_ns()-self.started_ns,cpu_ns=time.process_time_ns()-self.started_cpu_ns,rows=self.rows)
def relative(n):
 p=Path(n);need(n and str(p)==n and not p.is_absolute()and all(x not in(".","..","")for x in p.parts),"normalized relative name");return p
def put(p,value):
 b=value if type(value)is bytes else enc(value);p=Path(p)
 need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary independent output")
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"complete durable output readback");return dict(path=str(p),**pin(b))
def packed(p,value):
 raw=enc(value);data=zlib.compress(raw,1);z=zlib.decompressobj();back=z.decompress(data,len(raw)+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and back==raw,"complete compressed inverse")
 return dict(compressed=put(p,data),decoded=pin(raw))
def scope_relations(document,context):
 need(document["schema"]=="r47.getw32-fp8.source-obligations.v1"and document["gate_scope"]=="PHYSICAL_SOURCE_WITH_BOUND_EXISTING_GETTER7_AND_FP8_MODELS","explicit scoped SOURCE obligations")
 need(document["full_original_semantic_core_reexecuted"]is False and document["full_SOURCE_admission"]is None and document["historical_qualification_transferred"]is False,"historical semantic qualifications remain pending")
 need(tuple(r["id"]for r in document["historical_semantic_groups"])==PENDING,"all five original semantic obligations retained")
 need(all(r["reexecuted_here"]is False and r["current_joint_semantic_qualification"]is None and r["required_for_full_original_semantic_core_reexecution"]is True for r in document["historical_semantic_groups"]),"no historical semantic group discharged by local identity")
 old=context["getw"]["donor_parsed"];new=context["physical_parsed"]
 changed={n for n,b in old["definitions"].items()if new["definitions"][n]!=b}
 need(changed==context["getter_names"]|set(context["fp8_names"])and len(changed)==39,"all39 complete changed bodies")
 need(len(old["definitions"])==4459 and len(new["definitions"])==4460 and len(old["definitions"])-len(changed)==4420,"complete original and new function populations")
 target="gradient_get_public"
 need(target not in changed and new["definitions"][target]==old["definitions"][target]and new["signatures"][target]==old["signatures"][target],"unchanged complete integer getter and ABI")
 def method(raw):
  tree=ast.parse(raw);classes=[n for n in tree.body if isinstance(n,ast.ClassDef)and n.name=="_OwnedGraphNativeSession"]
  need(len(classes)==1,"one complete graph session class")
  rows=[n for n in classes[0].body if isinstance(n,ast.FunctionDef)and n.name=="request"]
  need(len(rows)==1,"one complete graph request method")
  n=rows[0];return b"".join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
 methods={}
 for group in("client14","canonical_client14"):
  before=method(context["parent"][group]["heptatorch/_tensor.py"]);after=method(context["after"][group]["heptatorch/_tensor.py"])
  need(before==after,"complete original graph request method unchanged")
  methods[group]=dict(before=pin(before),after=pin(after),full_method_identity=True,lifecycle_reexecuted=False)
 return dict(schema="r47.getw32-fp8.scoped-source-obligation-relations.v1",obligations=OBLIGATIONS,
  scope=document["gate_scope"],changed_functions=sorted(changed),new_helper=context["S"]["new_functions"][0]["name"],
  unchanged_old_function_count=4420,ordinary_model_functions_physical=4428,
  integer_getter=dict(name=target,before=pin(old["definitions"][target]),after=pin(new["definitions"][target]),full_body_identity=True,complete4640_model_reexecuted=False),
  graph_request_methods=methods,exact32_projection_restores_entire_ef9b_runtime=False,
  pending_historical_semantic_groups=list(PENDING),full_original_semantic_core_reexecuted=False,full_SOURCE_admission=None,
  local_identity_is_not_complete_call_closure_proof=True,model_replayed=False,HIA_interpreter_executed=False,native_executed=False)
def final_readback(read,q,here,root_dir,root_program,root_input_raw,root_fixed,root_input,core_program,core_input_raw,core_contract_raw,core_task_program,core_root,core_fixed,core_config,query_root,query_fixed,query_input,query_program,query_gate_program,query_task_program,query_input_raw,physical_parent_raw,seen,ix,model_code,model_input_raw,model_inputs,fixed_model_index,obligation_raw,obligation,historical,blobs,package,after_rows,root_joint):
 need(read(here/"ROOT_INTEGRATION.py",ROOT_INTEGRATION)==root_program and read(here/"ROOT_INPUTS.json",ROOT_INPUTS)==root_input_raw,"complete current root controls unchanged")
 for n,b in root_fixed.items():need(read(root_dir/relative(n),root_input["files"][n])==b,"every complete root input unchanged")
 need(read(here/"FULL_SEMANTIC_CORE.py",FULL_CORE)==core_program and read(here/"FULL_SEMANTIC_INPUTS.json",FULL_INPUTS)==core_input_raw and read(here/"FULL_SEMANTIC_CONTRACT.json",FULL_CONTRACT)==core_contract_raw,"complete new semantic controls unchanged")
 need(read(here/"CORE_GROUP_TASK.py",CORE_TASK)==core_task_program,"whole early-Core controller unchanged")
 for n,b in core_fixed.items():need(read(core_root/relative(n),core_config["files"][n])==b,"all complete original model and population bytes unchanged")
 for n,b in query_fixed.items():need(read(query_root/relative(n),query_input["files"][n])==b,"all163 complete original query inputs unchanged")
 need(read(here/"FP8_QUERY_INTEGRATION.py",QUERY_INTEGRATION)==query_program and read(here/"QUERY_PHYSICAL_GATE.py",QUERY_PHYSICAL_GATE)==query_gate_program and read(here/"QUERY_GROUP_TASK.py",QUERY_TASK)==query_task_program and read(here/"QUERY_FIXED_INPUTS.json",QUERY_FIXED_INPUTS)==query_input_raw,"all complete query controls unchanged")
 need(read(q.physical_parent_index.absolute(),PHYSICAL_PARENT)==physical_parent_raw,"complete actual FP8 parent index unchanged")
 for path,p in seen.items():read(path,p)
 need(read(q.base_index.absolute(),PARENT)==ix,"final original whole parent index")
 need(read(here/"MODEL_BINDING_CHECK.py",MODEL_CHECK)==model_code and read(here/"MODEL_SOURCE_INPUTS.json",MODEL_INPUTS)==model_input_raw,"new complete binding controls unchanged")
 need(read(here/"MODELED_PHYSICAL_INDEX.original.json",model_inputs["physical_index"])==fixed_model_index==read(model_inputs["physical_index"]["path"],model_inputs["physical_index"]),"original modeled index remains unchanged")
 need(read(here/"SEMANTIC_OBLIGATIONS.json",OBLIGATIONS)==obligation_raw,"whole source obligation declaration unchanged")
 for name,row in obligation["historical_source_evidence"].items():need(read(here/relative(row["file"]),row)==historical[name],"complete original semantic SOURCE evidence unchanged")
 for n,b in blobs.items():need(read(package/relative(n))==b,"all28 original component files unchanged")
 for g,_,count in GROUPS:
  need(len(after_rows[g])==count,"all110 final membership")
  for n,r in after_rows[g].items():need(read(r["path"],r)==root_joint["after"][g][n],"complete110 final current target readback")
def final_readback_plan(q,here,root_dir,root_program,root_input_raw,root_fixed,root_input,core_program,core_input_raw,core_contract_raw,core_task_program,core_root,core_fixed,core_config,query_root,query_fixed,query_input,query_program,query_gate_program,query_task_program,query_input_raw,physical_parent_raw,seen,ix,model_code,model_input_raw,model_inputs,fixed_model_index,obligation_raw,obligation,historical,blobs,package,after_rows,root_joint):
 jobs=[(here/"ROOT_INTEGRATION.py",ROOT_INTEGRATION),(here/"ROOT_INPUTS.json",ROOT_INPUTS)]
 jobs.extend((root_dir/relative(n),root_input["files"][n])for n,b in root_fixed.items())
 jobs.extend([(here/"FULL_SEMANTIC_CORE.py",FULL_CORE),(here/"FULL_SEMANTIC_INPUTS.json",FULL_INPUTS),(here/"FULL_SEMANTIC_CONTRACT.json",FULL_CONTRACT),(here/"CORE_GROUP_TASK.py",CORE_TASK)])
 jobs.extend((core_root/relative(n),core_config["files"][n])for n,b in core_fixed.items())
 jobs.extend((query_root/relative(n),query_input["files"][n])for n,b in query_fixed.items())
 jobs.extend([(here/"FP8_QUERY_INTEGRATION.py",QUERY_INTEGRATION),(here/"QUERY_PHYSICAL_GATE.py",QUERY_PHYSICAL_GATE),(here/"QUERY_GROUP_TASK.py",QUERY_TASK),(here/"QUERY_FIXED_INPUTS.json",QUERY_FIXED_INPUTS),(q.physical_parent_index.absolute(),PHYSICAL_PARENT)])
 jobs.extend((path,p)for path,p in seen.items())
 jobs.extend([(q.base_index.absolute(),PARENT),(here/"MODEL_BINDING_CHECK.py",MODEL_CHECK),(here/"MODEL_SOURCE_INPUTS.json",MODEL_INPUTS),(here/"MODELED_PHYSICAL_INDEX.original.json",model_inputs["physical_index"]),(model_inputs["physical_index"]["path"],model_inputs["physical_index"]),(here/"SEMANTIC_OBLIGATIONS.json",OBLIGATIONS)])
 jobs.extend((here/relative(row["file"]),row)for name,row in obligation["historical_source_evidence"].items())
 jobs.extend((package/relative(n),)for n,b in blobs.items())
 for g,_,count in GROUPS:
  jobs.extend((r["path"],r)for n,r in after_rows[g].items())
 need(len(jobs)==587,"all original final logical reads including repeated roles")
 return jobs
def bind_ai_io(strict,stage,settings_path):
 stage=Path(stage).absolute();settings_path=Path(settings_path).absolute()
 helper_row={'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v14/AI_SOURCE_IO.py', 'bytes': 56084, 'sha256': 'be36e51c713616628f7b28533dfcf8fffa239eaac4306b88f4c05268f738f6db'}
 settings_row={'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v14/IO_BINDINGS.json', 'bytes': 422194, 'sha256': 'ac0ffc76384e08087f211e17a99f9afa7cd2d2e9e00815c438c6800ae8c6ce24'}
 need(stage==Path("/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v14")and settings_path==Path(settings_row["path"]),"explicit new AI stage and fixed IO bindings")
 manifest_raw=strict(stage/"CONTROL_MANIFEST.json");manifest=parse(manifest_raw)
 need(set(manifest["files"])=={"SOURCE_CURRENT.py","RUN_SOURCE_CURRENT.py","AI_SOURCE_IO.py","IO_BINDINGS.json","ORIGINAL_SOURCE_SUPERVISOR.py","SOURCE_SUPERVISOR_CPU_WEIGHT.py","LOCAL_STAGE_ENTRY.py","CURRENT_INPUTS.json","RUN_SOURCE_INPUTS.json","MODEL_ENTITY_RELOCATION.py","CHECK_MODELS_RELOCATED.py","MODEL_BINDING_CHECK_RELOCATED.py","MODEL_ENTITY_BINDING.json","ORIGINAL_POSTCHECK_WHOLE_INVERSE.json","ORIGINAL_BINDING_WHOLE_INVERSE.json","CURRENT_ASSETS.json","FULL_SEMANTIC_CORE_CURRENT.py","CORE_GROUP_TASK_CURRENT.py","CURRENT_SOURCE_SUPPORT.py","PAGE_CURSOR_QUERY_INTEGRATION.py","PAGE_CURSOR_QUERY_GROUP_TASK.py","PAGE_CURSOR_QUERY_INPUTS.json","QUERY_ASSET_UNIT_BINDING.json","CURRENT_TARGET_INTEGRATION.py","CURRENT_STATIC_REQUEST.json","CURRENT_PHYSICAL_GATE.py"},"all23 original roles plus three exact shared controls and complete manifest")
 need(manifest["resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648)
  and manifest["files"]["AI_SOURCE_IO.py"]=={k:helper_row[k]for k in("bytes","sha256")}
  and manifest["files"]["IO_BINDINGS.json"]=={k:settings_row[k]for k in("bytes","sha256")},"fixed original budget and whole new IO controls")
 helper_raw=strict(helper_row["path"],helper_row);settings_raw=strict(settings_path,settings_row)
 helper=types.ModuleType("_explicit_ai_source_locations");helper.__file__=helper_row["path"]
 exec(compile(helper_raw,helper.__file__,"exec"),helper.__dict__)
 return helper.load(strict,settings_raw,settings_row,manifest,dict(path=str(stage/"CONTROL_MANIFEST.json"),**pin(manifest_raw)))
def main():
 global read
 need(gc.get_freeze_count()==0,"isolated SOURCE owns its previously empty GC permanent generation")
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original isolated strict flags")
 a=argparse.ArgumentParser();a.add_argument("--package",type=Path,required=True);a.add_argument("--base-assembly",type=Path,required=True);a.add_argument("--base-index",type=Path,required=True);a.add_argument("--physical-parent-assembly",type=Path,required=True);a.add_argument("--physical-parent-index",type=Path,required=True);a.add_argument("--output",type=Path,required=True);a.add_argument("--current-inputs",type=Path,required=True);a.add_argument("--io-bindings",type=Path,required=True);q=a.parse_args()
 package=q.package.absolute();base=q.base_assembly.absolute();physical_base=q.physical_parent_assembly.absolute();out=q.output.absolute()
 AIIO=bind_ai_io(read,Path(__file__).absolute().parent,q.io_bindings)
 need(out==AIIO.output_roots[0],"explicit independently owned AI SOURCE output")
 read=AIIO.read
 need(AIIO.directory(base).is_dir()and AIIO.directory(physical_base).is_dir()and AIIO.directory(package).is_dir()and not out.exists()and all(p not in out.parents and out not in p.parents for p in(base,physical_base)),"fresh isolated structural candidate")
 out.mkdir(parents=True);started=time.time_ns();clock=time.monotonic();cpu=time.process_time_ns();monotonic_start=time.monotonic_ns();phases=[]
 def mark(name):
  r=dict(name=name,elapsed_ns=time.monotonic_ns()-monotonic_start,cpu_ns=time.process_time_ns()-cpu);phases.append(r)
  print(json.dumps(dict(structure_phase=r),sort_keys=True),flush=True)
 memory_names=("core_legacy_projection_complete_before_release","core_legacy_projection_released","core_current_construction_complete_before_release","core_current_construction_released","parent_actual_gate_complete_before_release","parent_redundant_contexts_released")
 def memory_mark(name):
  need(name in memory_names,"fixed side-only memory observation")
  row=dict(schema="r47.current47.source-lifetime-memory-observation.v1",phase=name,source_elapsed_ns=time.monotonic_ns()-monotonic_start,self_cpu_ns=time.process_time_ns(),process_id=os.getpid(),self_maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,cgroup=CTASK.source_memory(CTASK.source_cgroup()),resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),diagnostic_only=True,full_SOURCE_admission=None)
  return put(out/"memory-lifetime"/(name+".json"),row)
 R=dict(schema="r54.c8fd.complete-source.v1",status="STARTING",started_ns=started,resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),source_gate_qualification=None,model_qualification=None,cold_qualification=None,native_qualification=None,source_gate_executed=True,HIA_interpreter_executed=False,model_replayed=False,compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,prior_qualification_transferred=False)
 R.update(scope="PHYSICAL_CURRENT110_OWNER147_AND_COMPLETE_ORIGINAL_POPULATIONS",full_original_semantic_core_reexecuted=False,full_SOURCE_admission=None,pending_historical_semantic_groups=list(PENDING))
 phase="fixed inputs";query_task=None;core_task=None
 try:
  self_raw=read(Path(__file__).absolute());self_pin=put(out/"SOURCE.py",self_raw);put(out/"INPUTS.json",dict(package=str(package),base_assembly=str(base),base_index=str(q.base_index.absolute()),output=str(out),controller=self_pin,physical_parent_assembly=str(physical_base),physical_parent_index=str(q.physical_parent_index.absolute())))
  current_input_raw=read(q.current_inputs.absolute());current_input_row=dict(path=str(q.current_inputs.absolute()),**pin(current_input_raw));current_inputs=parse(current_input_raw)
  support_row=current_inputs["support"];support_raw=read(support_row["path"],support_row)
  SUP=types.ModuleType("_current_source_complete_binding");SUP.__file__=support_row["path"];exec(compile(support_raw,SUP.__file__,"exec"),SUP.__dict__)
  current=SUP.load_inputs(current_inputs,current_input_row,Path(__file__).absolute(),self_raw,read);here=current["legacy"]
  CT=current["modules"]["helper"];PC=current["modules"]["query"];current_static=current["static"];current_counts=dict(CT.K["counts"])
  current_core_program=current["raw_modules"]["core"];current_core_task_program=current["raw_modules"]["core_task"];current_query_task_program=current["raw_modules"]["query_task"]
  R["current_input_manifest"]=current_input_row
  initial_read_records=[]
  def initial_values(scope,jobs):
   with OrderedInitialReads(read,jobs,scope)as batch:
    values=[batch.read(*args)for args in jobs]
   initial_read_records.append(batch.report())
   return values
  core_program=read(here/"FULL_SEMANTIC_CORE.py",FULL_CORE);core_input_raw=read(here/"FULL_SEMANTIC_INPUTS.json",FULL_INPUTS);core_contract_raw=read(here/"FULL_SEMANTIC_CONTRACT.json",FULL_CONTRACT)
  core_config=parse(core_input_raw);core_contract=parse(core_contract_raw);core_root=here/"semantic_core"
  need(core_config["original_outer_resource"]==R["resource"]==core_contract["outer_resource"],"all original semantic populations share unchanged180s/2GiB")
  need({p.relative_to(AIIO.directory(core_root)).as_posix()for p in AIIO.directory(core_root).rglob("*")if p.is_file()}==set(core_config["files"])and len(core_config["files"])==35,"closed complete original semantic input set")
  core_fixed=dict(zip(core_config["files"],initial_values("semantic35",[(core_root/relative(n),r)for n,r in core_config["files"].items()])))
  for n,b in core_fixed.items():
   if n.endswith(".py"):ast.parse(b,n);compile(b,n,"exec")
  ast.parse(core_program,"FULL_SEMANTIC_CORE.py");compile(core_program,"FULL_SEMANTIC_CORE.py","exec")
  query_program=read(here/"FP8_QUERY_INTEGRATION.py",QUERY_INTEGRATION)
  query_gate_program=read(here/"QUERY_PHYSICAL_GATE.py",QUERY_PHYSICAL_GATE)
  query_task_program=read(here/"QUERY_GROUP_TASK.py",QUERY_TASK)
  core_task_program=read(here/"CORE_GROUP_TASK.py",CORE_TASK)
  query_input_raw=read(here/"QUERY_FIXED_INPUTS.json",QUERY_FIXED_INPUTS);query_input=parse(query_input_raw);query_root=here/"query_core"
  need(len(query_input["files"])==163 and {p.relative_to(AIIO.directory(query_root)).as_posix()for p in AIIO.directory(query_root).rglob("*")if p.is_file()}==set(query_input["files"]),"complete closed original163 query controls")
  query_fixed=dict(zip(query_input["files"],initial_values("query163",[(query_root/relative(n),r)for n,r in query_input["files"].items()])))
  def new_module(name,b,path):
   m=types.ModuleType(name);m.__file__=str(path);exec(compile(b,str(path),"exec"),m.__dict__);return m
  JI=new_module("_fp8_query_exact_integration",query_program,here/"FP8_QUERY_INTEGRATION.py")
  PG=new_module("_fp8_query_physical_gate",query_gate_program,here/"QUERY_PHYSICAL_GATE.py")
  QTASK=current["modules"]["query_task"];CTASK=current["modules"]["core_task"]
  final_reader_program=read(here/"FINAL_READBACK_POOL.py",FINAL_READBACK_POOL)
  FINAL_READS=new_module("_e09_original_final_readback",final_reader_program,here/"FINAL_READBACK_POOL.py")
  root_program=read(here/"ROOT_INTEGRATION.py",ROOT_INTEGRATION);root_input_raw=read(here/"ROOT_INPUTS.json",ROOT_INPUTS);root_input=parse(root_input_raw);root_dir=here/"root_component"
  need({p.relative_to(AIIO.directory(root_dir)).as_posix()for p in AIIO.directory(root_dir).rglob("*")if p.is_file()}==set(root_input["files"])and len(root_input["files"])==12,"all twelve complete root inputs")
  root_fixed=dict(zip(root_input["files"],initial_values("root12",[(root_dir/relative(n),r)for n,r in root_input["files"].items()])))
  RC=new_module("_e09_exact_root_integration",root_program,here/"ROOT_INTEGRATION.py");RC.fixed_inputs(root_fixed)
  need(root_input["parent_index"]==SOURCE_PARENT and root_input["target_counts"]==RC.COUNTS,"explicit exact root source and counts; no diagnostic qualification")
  obligation_raw=read(here/"SEMANTIC_OBLIGATIONS.json",OBLIGATIONS);obligation=parse(obligation_raw)
  need(obligation["fixed_parent_index"]==PARENT and obligation["original_resources"]==R["resource"],"unchanged source identity and original budget")
  historical={}
  for name,row in obligation["historical_source_evidence"].items():historical[name]=read(here/relative(row["file"]),row)
  need(set(historical)=={"ef9b","getter32"},"both complete historical SOURCE programs")
  for row in obligation["historical_semantic_groups"]:
   for anchor in row["original_source_anchors"]:need(historical["ef9b"].count(anchor.encode())==1,"unique complete original semantic invocation")
  model_code=read(here/"MODEL_BINDING_CHECK.py",MODEL_CHECK);model_input_raw=read(here/"MODEL_SOURCE_INPUTS.json",MODEL_INPUTS);model_inputs=parse(model_input_raw)
  fixed_model_index=read(here/"MODELED_PHYSICAL_INDEX.original.json",model_inputs["physical_index"])
  need(fixed_model_index==read(model_inputs["physical_index"]["path"],model_inputs["physical_index"]),"frozen original modeled physical index")
  lkraw=read(package/"LOCK.json");lk=parse(lkraw);mr=read(package/"MANIFEST.json",lk["manifest"]);manifest=parse(mr);rows=manifest["files"]
  need(type(rows)is dict,"original component manifest maps relative names to complete pins")
  expected=set(rows)|{"LOCK.json","MANIFEST.json"}
  need(expected==set(lk["members"])and len(expected)==28,"closed original component")
  observed=set()
  for p in AIIO.directory(package).rglob("*"):
   need(not p.is_symlink()and(stat.S_ISREG(p.lstat().st_mode)or stat.S_ISDIR(p.lstat().st_mode)),"ordinary component members")
   if p.is_file():observed.add(p.relative_to(AIIO.directory(package)).as_posix())
  need(observed==expected,"exact component physical membership")
  blobs=dict(zip(rows,initial_values("component26",[(package/relative(n),r)for n,r in rows.items()])));blobs["LOCK.json"]=lkraw;blobs["MANIFEST.json"]=mr
  need(pin(blobs["COMPOSE.py"])==COMPOSE,"frozen original composition entry")
  C=types.ModuleType("_getw32_fp8_structure_component");C.__file__=str(package/"COMPOSE.py");exec(compile(blobs["COMPOSE.py"],C.__file__,"exec"),C.__dict__)
  fixed={n[len("controls/"):]:b for n,b in blobs.items()if n.startswith("controls/")}
  ix=read(q.base_index.absolute(),PARENT);need(ix==fixed["GETW32_EF9B_INDEX.original.json"],"original whole parent index unchanged");I=parse(ix)
  groups={};locators={};seen={}
  for g,directory,count in GROUPS:
   need(len(I[g])==count,"complete parent membership");groups[g]={};locators[g]={}
   donor_reads=initial_values("donor_"+g,[(base/directory/relative(n),r)for n,r in I[g].items()])
   for (n,r),b in zip(I[g].items(),donor_reads):
    p=base/directory/relative(n);groups[g][n]=b;seen[str(p)]=pin(b)
    locators[g][n]=dict(original_path=r["path"],physical_path=str(p),bytes=len(b),sha256=pin(b)["sha256"])
  put(out/"PARENT_SOURCE_INDEX.original.json",ix);put(out/"INPUT_LOCATOR_PROJECTION.json",dict(parent_index=PARENT,raw_parent_index_unchanged=True,complete110=locators,only_file_locations_selected=True))
  physical_parent_raw=read(q.physical_parent_index.absolute(),PHYSICAL_PARENT);physical_parent_index=parse(physical_parent_raw)
  physical_parent={};physical_parent_rows={};physical_parent_locators={}
  for g,directory,count in GROUPS:
   need(len(physical_parent_index[g])==count,"complete actual FP8 parent membership");physical_parent[g]={};physical_parent_rows[g]={};physical_parent_locators[g]={}
   actual_members={p.relative_to(AIIO.directory(physical_base/directory)).as_posix()for p in AIIO.directory(physical_base/directory).rglob("*")if p.is_file()}
   need(actual_members==set(physical_parent_index[g]),"exact physical parent file membership")
   parent_reads=initial_values("physical_"+g,[(physical_base/directory/relative(n),r)for n,r in physical_parent_index[g].items()])
   for (n,r),b in zip(physical_parent_index[g].items(),parent_reads):
    p=physical_base/directory/relative(n);physical_parent[g][n]=b;seen[str(p)]=pin(b)
    physical_parent_rows[g][n]=dict(path=str(p),**pin(b))
    physical_parent_locators[g][n]=dict(original_path=r["path"],physical_path=str(p),**pin(b))
  put(out/"ACTUAL_FP8_PARENT_INDEX.original.json",physical_parent_raw)
  put(out/"ACTUAL_FP8_PARENT_LOCATORS.json",dict(parent=PHYSICAL_PARENT,whole110=physical_parent_locators,only_locator_changes=True))
  mark("all220_and28component_and163query_inputs_complete")
  phase="both complete110 composition orders"
  context=C.assemble(groups,fixed,base)
  need(context["after"]==physical_parent,"complete reconstructed original FP8 parent equals all actual110 files")
  physical_parent={g:dict(rows)for g,rows in context["after"].items()}
  joint=JI.prepare(C,context,query_fixed,query_input_raw,physical_parent_raw)
  need(pin(root_fixed["C6D8_SOURCE_INDEX.original.json"])==SOURCE_PARENT,"complete fixed c6d8 source parent")
  root_joint=RC.prepare(C,JI,context,joint,root_fixed,fixed);feature_context=root_joint["feature"]
  mark("all110_original_FP8_query_and_current_root_orders_and_inverses")
  current["legacy_programs"]=dict(query=query_program,root=root_program)
  legacy=SUP.bind_legacy(current,C,JI,RC,context,joint,root_joint,fixed,query_fixed,root_fixed,physical_parent,blobs,base,q.base_index.absolute(),physical_base,q.physical_parent_index.absolute(),package,here,query_root,root_dir,ix,physical_parent_raw,query_input_raw,root_input_raw)
  prepared=CT.prepare_physical_binding(current_static,read,legacy)
  mark("complete_current110_canonical_origin_mapping_and_exact_function_union")
  phase="physical candidate durable writes"
  todo=[(g,directory,n,b)for g,directory,_ in GROUPS for n,b in prepared["endpoint"]["after"][g].items()]
  need(len(todo)==110 and len({str(out/"candidate"/d/relative(n))for _,d,n,_ in todo})==110,"one independent path per output")
  def one(row):
   g,d,n,b=row;p=out/"candidate"/d/relative(n);return g,n,put(p,b)
  with concurrent.futures.ThreadPoolExecutor(max_workers=16)as pool:
   futures=[pool.submit(one,r)for r in todo]
   written=[future.result()for future in futures]
  after_rows={g:{}for g,_,_ in GROUPS};actual_groups={g:{}for g,_,_ in GROUPS}
  candidate_reads=initial_values("candidate110",[(row["path"],row)for g,n,row in written])
  for (g,n,row),b in zip(written,candidate_reads):after_rows[g][n]=row;actual_groups[g][n]=b
  need(actual_groups==prepared["endpoint"]["after"],"complete durable current physical110 bytes")
  prepared["endpoint"]["after"]=actual_groups;prepared["physical_context"]["after"]=actual_groups
  written_member_map=SUP.written_member_map(prepared["endpoint"],after_rows)
  written_member_map_pin=put(out/"CURRENT_SOURCE_WRITTEN_MEMBER_MAP.json",written_member_map)
  del todo,futures,written,candidate_reads,donor_reads,parent_reads
  feature_context["current_after"]=actual_groups
  feature_context["current_prior47_after"]=prepared["prior47"]["endpoint"]["after"]
  feature_context["current_controls"]=dict(schema="r47.current47.core-control-binding.v1",manifest=current_inputs["core_assets"],source=current_inputs["source"],core=current_inputs["modules"]["core"],source_unit=SUP.UNIT)
  mark("complete110_fsync_readback")
  need([row["scope"]for row in initial_read_records]==list(INITIAL_READ_POPULATIONS)and sum(row["logical_reads"]for row in initial_read_records)==566,"all eleven original initial populations in original order")
  initial_record=dict(schema="r47.e09.complete-original-initial-readback.v4",status="PASS_ALL566_ORIGINAL_INITIAL_READS",controller=pin(self_raw),original_reader=dict(bytes=620,sha256="744b93c21d68ba8da03cfb66b61ed84c0a51971415923ecba715410a0f369bb1"),logical_reads=566,batches=initial_read_records,original_predicates_retained=True,no_input_or_result_cache=True,all_workers_joined=True)
  R["initial_readback"]=put(out/"COMPLETE_INITIAL_READBACK.json",initial_record)
  physical_context=prepared["physical_context"]
  AIIO.bind_current_query_context(physical_context)
  child_context=dict(parent=joint["after"],counts=dict(current_counts))
  page_cursor=dict(current_endpoint=current_inputs["current_endpoint"],page_inputs=current["query"]["page_inputs"])
  def query_work(child_mark):
   with AIIO.query_scope(PC,current["raw_modules"]["query"],current_inputs["modules"]["query"],physical_context)as io_scope:
    result=PC.replay(C,context,root_joint["query"],query_fixed,query_root,out/"query-models",read,put,packed,child_mark,current_inputs["current_endpoint"],actual_groups,prepared["parsed"],current["query"]["page_inputs"],physical_context)
   put(out/"AI_QUERY_IO.json",io_scope.report())
   return result
  gc.freeze()
  query_task=QTASK.QueryGroupTask(query_work,
    child_context,actual_groups["source82"][C.RP],after_rows,query_fixed,query_root,out,read,put,mark,page_cursor=page_cursor)
  phase="completed query collection and model-independent inverse work"
  query_result=query_task.complete()
  need(query_result["schema"]=="r54.c8fd.complete-query-layers.v1"and query_result["status"]=="PASS_FOUR_ORIGINAL_QUERY_GROUPS_AND_CURRENT_WHOLE_SSA"
       and query_result["original_query"]["status"]=="PASS_ALL_ORIGINAL_QUERY_AND_SEVEN_POPULATIONS","all original query groups and complete actual current page-cursor model layer")
  query_result_pin=put(out/"COMPLETE_CURRENT_QUERY_MODELS.json",query_result)
  query_actual_pin=put(out/"QUERY_GROUP_RECEIPT.json",query_task.receipt)
  query_io_path=out/"AI_QUERY_IO.json";query_io_raw=read(query_io_path);query_io=parse(query_io_raw)
  AIIO.verify_query_record(query_io,query_io["request"])
  AIIO.ci147_query_context=None
  Core=current["modules"]["core"];semantic=prepared["fixed"]["semantic_reference"]
  core_context=dict(feature_context)
  def core_work(child_mark,barrier):
   nonlocal prepared,physical_context
   prepared={name:prepared[name]for name in('Factory', 'Prior', 'current_function_delta', 'endpoint', 'expected_semantic', 'expected_union_raw', 'expected_client_relation_raw', 'legacy', 'prior47', 'prior47_function_delta', 'q')}
   physical_context=None
   legacy_semantic,legacy_projection=RC.project(C,JI,root_joint,fixed,root_joint["after"]["source82"][C.RP])
   need(legacy_semantic==feature_context["fp8"]["source82"][C.RP],"entire original e09 projection retained as a separate reference")
   packed(out/"EXACT32_P8_MODEL_VIEW.json.zlib",legacy_projection)
   memory_mark("core_legacy_projection_complete_before_release")
   del legacy_semantic,legacy_projection
   memory_mark("core_legacy_projection_released")
   construction=CT.verify_semantic_construction(prepared,put,out/"current-static"/"construction")
   current_semantic=construction["semantic"];need(current_semantic==semantic,"complete current4470 physical projection and147plus14 inverse produce exact current semantic bytes")
   projection_pin=construction["proof"]
   memory_mark("core_current_construction_complete_before_release")
   current_semantic=semantic
   del construction
   prepared=None
   memory_mark("core_current_construction_released")
   child_mark("exact_current4470_projection_and147plus14_inverse_complete")
   def before_models():
    counts=barrier()
    need(counts==current_counts,"only the actual successful current physical gate supplies model counts")
    core_context["counts"]=dict(counts)
   result=Core.verify(core_context,current_semantic,after_rows,core_fixed,core_root,out/"full-semantic-core",read,put,packed,child_mark,before_models)
   return dict(core_result=result,projection=projection_pin,semantic_runtime=pin(current_semantic))
  gc.freeze()
  core_task=CTASK.CoreGroupTask(core_work,dict(feature=feature_context,expected_counts=current_counts,M=context["M"]),semantic,actual_groups["source82"][C.RP],after_rows,core_fixed,core_root,out,read,put,mark,monotonic_start,current_core_program,self_raw)
  prepared=dict(endpoint=prepared["endpoint"],legacy=prepared["legacy"],physical_context=prepared["physical_context"],q=prepared["q"],fixed=dict(e09_index=prepared["fixed"]["e09_index"]))
  phase="owned Core preparation before parent physical gate"
  need(core_task.parent_pid==os.getpid()and type(core_task.pid)is int and core_task.pid>0 and not core_task.collected and not core_task.authorized and not core_task.closed_write,"wait only for the same owned uncollected unauthorized Core child")
  while not(core_task.root/"READY.json").is_file():
   ready_exit=os.waitid(os.P_PID,core_task.pid,os.WEXITED|os.WNOHANG|os.WNOWAIT)
   need(ready_exit is None,"owned Core exited before preparation readiness; original cleanup must collect it")
   time.sleep(0.005)
  phase="original64_14_SSA_CFG_current110"
  shape=CT.run_physical_gate(prepared,read,current_static["physical_base"])
  need(physical_context["counts"]==current_counts,"complete current physical aggregate and external counts")
  mark("all64_current_original14_SSA_CFG")
  physical_gate_proof=packed(out/"PHYSICAL_64_ABI_DAG_SSA_CFG.json.zlib",CTASK.gate_values(shape,physical_context,current_counts,dict(context["M"].LIMITS)))
  core_gate=core_task.authorize(shape,physical_context,physical_gate_proof)
  mark("actual_parent_physical_gate_authorized_early_prepared_core")
  memory_mark("parent_actual_gate_complete_before_release")
  physical_context={name:physical_context[name]for name in(*CTASK.GATE_FIELDS,"pure_parser_reuse")}
  prepared=dict(endpoint=prepared["endpoint"],fixed=dict(e09_index=prepared["fixed"]["e09_index"]))
  memory_mark("parent_redundant_contexts_released")
  phase="exact P8 relation and negative boundaries"
  negative=RC.negatives(C,JI,root_joint,fixed)
  need(negative["actual_negative_controls"]==8 and all(r["rejected"]for r in negative["query_negative_controls"]),"all four new and four original exact-input rejection controls")
  mark("eight_original_projection_rejections_complete_core_projection_collected_later")
  scope_proof=scope_relations(obligation,context)
  obligation_pin=put(out/"SEMANTIC_OBLIGATIONS.json",obligation_raw);scope_pin=put(out/"SEMANTIC_OBLIGATION_RELATIONS.json",scope_proof)
  phase="complete original model records and identical physical110"
  V=types.ModuleType("_getw32_fp8_complete_source_model_binding");V.__file__=str(here/"MODEL_BINDING_CHECK.py");exec(compile(model_code,V.__file__,"exec"),V.__dict__)
  model_binding=AIIO.verify_model_records(model_code,model_inputs,here/"model_records",context["after"],context,out,read,put,parse,enc)
  need(model_binding["status"]=="PASS_EXISTING_MODELS_BOUND_TO_IDENTICAL_PHYSICAL110"and model_binding["original_models_replayed"]is False,"actual original models bound without replay")
  model_binding_pin=put(out/"COMPLETED_ORIGINAL_MODEL_BINDING.json",model_binding)
  mark("original_model_records_reverified_at_exact_root_then_query_inverse_corner_no_model_replay")
  root_relation_pin=packed(out/"COMPLETE_ROOT110_COMPOSITION.json.zlib",root_joint["composition"])
  root_model_relation_pin=packed(out/"COMPLETE_ROOT_OWNER19_CLIENT_RELATION.json.zlib",root_joint["model_relation"])
  root_inputs_pin=put(out/"ROOT_INPUTS.json",root_input_raw)
  inverse=C.full_inverse(context,physical_parent_index)
  query_inverse=JI.inverse(joint,root_joint["parent_index"])
  inverse_pin=packed(out/"COMPLETE_110_INVERSE.json.zlib",inverse)
  query_inverse_pin=packed(out/"COMPLETE_QUERY110_INVERSE.json.zlib",query_inverse)
  del inverse,query_inverse
  index={g:after_rows[g]for g,_,_ in GROUPS}
  need(set(index)=={"source82","client14","canonical_client14"},"early inverse has only actual physical rows and no SOURCE qualification")
  root_inverse=RC.inverse(C,root_joint,parse(prepared["fixed"]["e09_index"]))
  root_inverse_pin=packed(out/"COMPLETE_ROOT110_INVERSE.json.zlib",root_inverse)
  del root_inverse
  composition_pin=put(out/"COMPLETE_110_COMPOSITION.json",dict(original_FP8=context["composition"],query8106=joint["composition"],root_composition=root_relation_pin,root_model_relation=root_model_relation_pin))
  projection_negative_pin=put(out/"PROJECTION_NEGATIVE_CONTROLS.json",negative)
  mark("completed_query_and_all_original_static_inverse_work_before_core_collection")
  phase="all five complete original semantic populations"
  R.update(HIA_interpreter_executed=True,model_replayed=True)
  feature_context["counts"]=dict(physical_context["counts"])
  core_result,projection_pin=core_task.complete()
  core_actual_pin=put(out/"CORE_GROUP_RECEIPT.json",core_task.receipt)
  mark("five_original_groups_and_complete_early_core_child_collected")
  memory_rows={}
  for name in memory_names:
   memory_path=out/"memory-lifetime"/(name+".json");memory_raw=read(memory_path);memory_value=parse(memory_raw)
   need(memory_value["schema"]=="r47.current47.source-lifetime-memory-observation.v1"and memory_value["phase"]==name and memory_value["resource"]==R["resource"]and memory_value["diagnostic_only"]is True and memory_value["full_SOURCE_admission"]is None,"complete original-budget side observation only")
   memory_rows[name]=dict(path=str(memory_path),**pin(memory_raw))
  R["memory_lifetime_observations"]=memory_rows
  need(core_result["status"]=="PASS_ALL_FIVE_CURRENT_SOURCE_ORIGINAL_POPULATIONS"and core_result["all_original_populations_retained"]is True
       and core_result["all_original_population_results_compared"]is True and core_result["all_verifier_callables_original"]is False
       and core_result["original_owner_adjoint_getter_graph_callables_unchanged"]is True
       and core_result["current_function_count"]==4470 and core_result["owner_function_rows"]==147 and core_result["owner_helper_rows"]==14,
       "all five complete original populations actually executed with full current source and declared client adaptation")
  core_result_pin=put(out/"COMPLETE_ORIGINAL_SEMANTIC_CORE.json",core_result);core_input_pin=put(out/"FULL_SEMANTIC_INPUTS.json",core_input_raw);core_contract_pin=put(out/"FULL_SEMANTIC_CONTRACT.json",core_contract_raw)
  R.update(full_original_semantic_core_reexecuted=True,pending_historical_semantic_groups=[],historical_semantic_core=core_result_pin,full_semantic_contract=core_contract_pin,full_semantic_inputs=core_input_pin)
  legacy_projection_pin,legacy_projection=SUP.packed_existing(out/"EXACT32_P8_MODEL_VIEW.json.zlib",read)
  legacy_reference=SUP.legacy_reference(legacy,current_static,dict(full_source_inverse=root_inverse_pin,root_component=ROOT_INTEGRATION,
   root_inputs=root_inputs_pin,root_composition=root_relation_pin,root_model_relation=root_model_relation_pin,
   original_FP8_inverse=inverse_pin,original_query_inverse=query_inverse_pin,original_projection=legacy_projection_pin),legacy_projection)
  legacy_reference_pin=put(out/"LEGACY_E09_CONSTRUCTION_REFERENCE.json",legacy_reference)
  projection_scope=put(out/"COMPLETE_MODEL_CORNERS.json",dict(
   schema="r54.c8fd.complete-model-corners.v1",
   current_endpoint=current_inputs["current_endpoint"],physical_runtime=pin(actual_groups["source82"][C.RP]),
   semantic_runtime=pin(semantic),complete_current_physical_semantic_union=projection_pin,
   complete_legacy_e09_reference=legacy_reference_pin,original_model_record_binding=model_binding_pin,
   original_model_record_runtime=pin(context["after"]["source82"][C.RP]),original_model_record110=JI.describe(physical_parent),
   five_original_populations_reexecuted_on_complete_current_semantic_endpoint=True,
   all_original_population_results_compared=True,all_verifier_callables_original=False,
   original_owner_adjoint_getter_graph_callables_unchanged=True,
   current_client_verifier=core_result["current_client_verifier"],
   query_component_models=query_result_pin,physical_all110_never_projected_for_gate=True,
   query_group_actual=query_actual_pin,core_group_actual=core_actual_pin,actual_physical_gate_grant=core_gate,
   source_written_member_map=written_member_map_pin,canonical_index_unmodified=True,
   diagnostic_source_native_qualification_transferred=False,historical_native_qualification_transferred=False))
  mark("all_original_query_and_current_page_cursor_models_and_complete_children_collected")
  index.update(dict(schema="r54.c8fd.actual-local-source-index.v1",
   status="PASS_CURRENT_C8FD_FULL_PHYSICAL_SOURCE_AND_ORIGINAL_POPULATIONS",
   **physical_context["counts"],counts=dict(physical_context["counts"]),limits=dict(context["M"].LIMITS),
   **current_inputs["current_endpoint"],source_written_member_map=written_member_map_pin,
   actual_structure=True,actual_source=True,actual_cold=None,actual_native=None,
   scope=R["scope"],historical_semantic_core=core_result_pin,query_models=query_result_pin,
   complete_model_corners=projection_scope,legacy_e09_reference=legacy_reference_pin,
   full_original_semantic_core_reexecuted=True,all_original_population_results_compared=True,
   full_SOURCE_admission="PASS_ORIGINAL64_14_CURRENT4470_CLIENT_OWNER_ADJOINT_ALL_QUERY"))
  proof_rows={
   "COMPLETE_110_COMPOSITION.json":composition_pin,
   "COMPLETE_ROOT110_COMPOSITION.json.zlib":root_relation_pin,
   "COMPLETE_ROOT_OWNER19_CLIENT_RELATION.json.zlib":root_model_relation_pin,
   "COMPLETE_ROOT110_INVERSE.json.zlib":root_inverse_pin,
   "ROOT_INPUTS.json":root_inputs_pin,
   "COMPLETE_QUERY110_INVERSE.json.zlib":query_inverse_pin,
   "COMPLETE_CURRENT_QUERY_MODELS.json":query_result_pin,
   "QUERY_GROUP_RECEIPT.json":query_actual_pin,
   "CORE_GROUP_RECEIPT.json":core_actual_pin,
   "ACTUAL_PHYSICAL_GATE_GRANT.json":core_gate,
   "COMPLETE_MODEL_CORNERS.json":projection_scope,
   "PHYSICAL_64_ABI_DAG_SSA_CFG.json.zlib":physical_gate_proof,
   "COMPLETE_110_INVERSE.json.zlib":inverse_pin,
   "EXACT32_P8_MODEL_VIEW.json.zlib":legacy_projection_pin,
   "COMPLETE_CURRENT_STATIC_CONSTRUCTION.json.zlib":projection_pin,
   "LEGACY_E09_CONSTRUCTION_REFERENCE.json":legacy_reference_pin,
   "CURRENT_SOURCE_WRITTEN_MEMBER_MAP.json":written_member_map_pin,
   "PROJECTION_NEGATIVE_CONTROLS.json":projection_negative_pin,
   "COMPLETED_ORIGINAL_MODEL_BINDING.json":model_binding_pin,
   "SEMANTIC_OBLIGATIONS.json":obligation_pin,
   "SEMANTIC_OBLIGATION_RELATIONS.json":scope_pin,
   "COMPLETE_ORIGINAL_SEMANTIC_CORE.json":core_result_pin,
   "FULL_SEMANTIC_INPUTS.json":core_input_pin,
   "FULL_SEMANTIC_CONTRACT.json":core_contract_pin}
  query_io_pin=dict(path=str(query_io_path),**pin(query_io_raw));proof_rows["AI_QUERY_IO.json"]=query_io_pin
  phase="final complete input/output readback"
  mark("all_three_complete110_inverse_proofs_durable")
  final_values=dict(q=q,here=here,root_dir=root_dir,root_program=root_program,root_input_raw=root_input_raw,root_fixed=root_fixed,root_input=root_input,core_program=core_program,core_input_raw=core_input_raw,core_contract_raw=core_contract_raw,core_task_program=core_task_program,core_root=core_root,core_fixed=core_fixed,core_config=core_config,query_root=query_root,query_fixed=query_fixed,query_input=query_input,query_program=query_program,query_gate_program=query_gate_program,query_task_program=query_task_program,query_input_raw=query_input_raw,physical_parent_raw=physical_parent_raw,seen=seen,ix=ix,model_code=model_code,model_input_raw=model_input_raw,model_inputs=model_inputs,fixed_model_index=fixed_model_index,obligation_raw=obligation_raw,obligation=obligation,historical=historical,blobs=blobs,package=package,after_rows=after_rows,root_joint=dict(root_joint,after=actual_groups))
  final_jobs=final_readback_plan(**final_values)
  mark("original587_final_readback_start")
  with FINAL_READS.OrderedFinalReads(read,final_jobs)as final_reads:
   final_readback(final_reads.read,**final_values)
  final_readback_record=final_reads.report()
  final_readback_record.update(original_complete_tail_returned=True,all_original_byte_comparisons_executed=True,original_tail=dict(bytes=2662,sha256="2dc132dcaa820add2b962097047119646443e5e220797413531fc5c7c6e2f26e"),scheduler=FINAL_READBACK_POOL)
  need(read(here/"FINAL_READBACK_POOL.py",FINAL_READBACK_POOL)==final_reader_program,"complete final-read scheduler unchanged")
  final_readback_pin=put(out/"COMPLETE_FINAL_READBACK.json",final_readback_record)
  proof_rows["COMPLETE_FINAL_READBACK.json"]=final_readback_pin
  R.update(final_readback=final_readback_pin,final_readback_original_logical_reads=587,final_readback_maximum_pending=final_readback_record["maximum_pending"],all_original_final_comparisons_executed=True)
  mark("all587_original_final_reads_and_comparisons_complete")
  need(final_readback_record["total_read_bytes"]==111588297,"all original587 final roles with only the current110 byte difference")
  extra_readback=SUP.final_extra_reads(current,prepared["endpoint"],final_readback_record,read)
  extra_readback_pin=put(out/"COMPLETE_ADDITIONAL_FINAL_READBACK.json",extra_readback)
  mark("all_added_current_inputs_freshly_reread_after_complete_original587")
  static=CT.finalize_static_endpoint(current_static,prepared["endpoint"],CT.physical_proof_value(shape,physical_context),
    projection_pin,extra_readback["complete_static_final_input_rows"],put,out/"current-static")
  need(static["canonical_index"]==prepared["endpoint"]["index"]and static["original_index"]==prepared["endpoint"]["origin"],
       "same complete unmodified canonical and origin index objects")
  complete_input_pin=put(out/"COMPLETE_SOURCE_INPUTS.json",dict(schema="r54.c8fd.complete-source-input-output-read-inventory.v1",
   current_endpoint=current_inputs["current_endpoint"],inputs=extra_readback["all_complete_input_output_rows"],
   current_inputs=extra_readback["complete_current_inputs"],original_final_readback=final_readback_pin,
   additional_final_readback=extra_readback_pin,all_reads_after_models_collection_and_comparison=True))
  proof_rows.update({"COMPLETE_ADDITIONAL_FINAL_READBACK.json":extra_readback_pin,
   "COMPLETE_SOURCE_INPUTS.json":complete_input_pin,"CURRENT_STATIC_VERIFICATION.json":static["report"],
   "COMPLETE_STATIC_INPUTS.json":static["fact"]["complete_static_inputs"],
   "COMPLETE_CURRENT_PHYSICAL_GATE.json.zlib":static["fact"]["complete_current_physical_gate"]})
  index["current_static_verification"]=static["report"]
  index["current_static_inputs"]=static["fact"]["complete_static_inputs"]
  ai_io_readback=put(out/"AI_COMPLETE_INPUT_READBACK.json",AIIO.final_readback())
  ai_io_binding=dict(settings=AIIO.settings_row,complete_readback=ai_io_readback,query_binding=query_io_pin)
  proof_rows["AI_COMPLETE_INPUT_READBACK.json"]=ai_io_readback
  index["explicit_ai_io_binding"]=ai_io_binding;R["explicit_ai_io_binding"]=ai_io_binding
  index_pin=put(out/"ACTUAL_LOCAL_SOURCE_INDEX.json",index);mark("complete_current_static_proofs_and_final110_readback")
  R.update(core_group_actual=core_actual_pin,actual_physical_gate_grant=core_gate,early_core_preparation_only_before_gate=True,all_seven_original_context_outputs_retained=True)
  R.update(status="PASS_CURRENT_C8FD_FULL_PHYSICAL_SOURCE_AND_ORIGINAL_POPULATIONS",controller=self_pin,
   **current_inputs["current_endpoint"],actual_local_source_index=index_pin,
   qualification="PASS_ORIGINAL64_14_CURRENT4470_CLIENT_OWNER_ADJOINT_ALL_QUERY",
   source_gate_qualification="PASS_ORIGINAL64_14_CURRENT4470_CLIENT_OWNER_ADJOINT_ALL_QUERY",
   full_SOURCE_admission="PASS_ORIGINAL64_14_CURRENT4470_CLIENT_OWNER_ADJOINT_ALL_QUERY",
   model_qualification=core_result_pin,actual_cold=None,actual_native=None,
   current_static_verification=static["report"],current_static_inputs=static["fact"]["complete_static_inputs"],
   current_input_manifest=current_input_row,final_extra_readback=extra_readback_pin,complete_source_inputs=complete_input_pin,
   source_written_member_map=written_member_map_pin,full_source_inverse=projection_pin,legacy_e09_reference=legacy_reference_pin,
   original_model_record_binding=model_binding_pin,model_records_reverified=True,
   semantic_obligations=obligation_pin,semantic_obligation_relations=scope_pin,
   query_models=query_result_pin,query_group_actual=query_actual_pin,complete_model_corners=projection_scope,
   counts=dict(physical_context["counts"]),all64_original14_structural_checks=True,
   all_SSA2047_and_declarations_unique=True,all_CFGs_reachable=True,
   all_query_original_populations_reexecuted=True,current_page_cursor_whole_SSA_reexecuted=True,
   all_original_population_results_compared=True,all_verifier_callables_original=False,
   original_owner_adjoint_getter_graph_callables_unchanged=True,
   current_function_count=4470,current_owner_function_rows=147,current_owner_helper_rows=14,
   current_ordinary_functions=4437,all_inputs_unchanged=True,canonical_index_unmodified=True,
   all_current110_physical_members_bound=True,proofs=proof_rows)
 except BaseException as e:
  R.update(status="FAIL_CURRENT_C8FD_FULL_PHYSICAL_SOURCE_AND_ORIGINAL_POPULATIONS",phase=phase,error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()),source_gate_qualification=None,full_SOURCE_admission=None,qualification=None)
 finally:
  cleanup_errors=[]
  for task in(core_task,query_task):
   if task is not None:
    try:task.cleanup()
    except BaseException as e:cleanup_errors.append(dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
  if cleanup_errors:R.update(status="FAIL_CURRENT_C8FD_FULL_PHYSICAL_SOURCE_AND_ORIGINAL_POPULATIONS",cleanup_errors=cleanup_errors,source_gate_qualification=None,full_SOURCE_admission=None,qualification=None)
  gc.unfreeze()
  R.update(finished_ns=time.time_ns(),elapsed_seconds=time.monotonic()-clock,cpu_nanoseconds=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,phases=phases)
  rp=put(out/"REPORT.json",R);hp=put(out/"HANDOFF.json",dict(schema="r54.c8fd.complete-source-handoff.v1",
   status=R["status"],report=rp,source_index=R.get("source_index"),original_index=R.get("original_index"),
   member_path_map=R.get("member_path_map"),actual_local_source_index=R.get("actual_local_source_index"),
   proofs=R.get("proofs"),full_source_inverse=R.get("full_source_inverse"),
   legacy_e09_reference=R.get("legacy_e09_reference"),current_static_verification=R.get("current_static_verification"),
   current_static_inputs=R.get("current_static_inputs"),current_input_manifest=R.get("current_input_manifest"),
   explicit_ai_io_binding=R.get("explicit_ai_io_binding"),
   complete_source_inputs=R.get("complete_source_inputs"),final_extra_readback=R.get("final_extra_readback"),
   actual_source=R.get("source_gate_qualification"),actual_model=R.get("model_qualification"),scope=R["scope"],
   full_original_semantic_core_reexecuted=R["full_original_semantic_core_reexecuted"],
   full_SOURCE_admission=R["full_SOURCE_admission"],pending_historical_semantic_groups=R["pending_historical_semantic_groups"],
   historical_semantic_core=R.get("historical_semantic_core"),full_semantic_contract=R.get("full_semantic_contract"),
   actual_cold=None,actual_native=None))
  print(json.dumps(dict(status=R["status"],handoff=hp),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_CURRENT_C8FD_FULL_PHYSICAL_SOURCE_AND_ORIGINAL_POPULATIONS"else 1
def run_explicit_ai_source():
 global read
 original=read
 try:return main()
 finally:read=original
if __name__=="__main__":raise SystemExit(run_explicit_ai_source())
