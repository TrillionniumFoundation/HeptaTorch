"""Read-only exact materialized e09 controls and bounded structural/interface preflight.
This preparation does not execute SOURCE, HIA models, compiler, or native code.
"""
import argparse,ast,concurrent.futures,copy,hashlib,json,os,resource,signal,stat,sys,time,traceback,types,zlib
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pairs(rows):
 d={}
 for k,v in rows:need(k not in d,"unique JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def rel(n):
 p=Path(n);need(type(n)is str and n and not p.is_absolute()and str(p)==n and all(x not in(".","..","")for x in p.parts),"normalized relative path");return p
WATCH={}
def read(p,expected=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute ordinary input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link");b=f.read();z=os.fstat(f.fileno())
 c=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable entire input")
 if expected is not None:need(pin(b)==ident(expected),"full input identity "+str(p))
 WATCH[str(p)]=pin(b);return b
PREPARATION_READ_POPULATIONS={"original408":408,"transport6":6,"base_source82":82,"base_client14":14,"base_canonical_client14":14,"physical_source82":82,"physical_client14":14,"physical_canonical_client14":14}
PREPARATION_READ_RECORDS=[]
def preparation_read_key(args):
 need(type(args)is tuple and len(args)==2 and Path(args[0]).is_absolute()and type(args[1])is dict,"complete original preparation read arguments")
 need(type(args[1].get("bytes"))is int and args[1]["bytes"]>=0 and type(args[1].get("sha256"))is str,"whole expected preparation identity")
 return dict(path=str(Path(args[0])),expected=copy.deepcopy(args[1]))
def bounded_preparation_reads(scope,jobs):
 need(scope in PREPARATION_READ_POPULATIONS and type(jobs)is list and len(jobs)==PREPARATION_READ_POPULATIONS[scope],"entire fixed original preparation read population")
 jobs=tuple(tuple(args)for args in jobs);keys=tuple(preparation_read_key(args)for args in jobs);pending={};values=[];rows=[];maximum=0
 started=time.monotonic_ns();cpu=time.process_time_ns()
 def work(i):
  args=jobs[i];need(preparation_read_key(args)==keys[i],"unchanged full original preparation read call")
  wall=time.monotonic_ns();thread_cpu=time.thread_time_ns();value=read(*args)
  return value,dict(index=i,call=keys[i],result=pin(value),wall_ns=time.monotonic_ns()-wall,thread_cpu_ns=time.thread_time_ns()-thread_cpu)
 with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
  def submit(i):
   nonlocal maximum
   need(i not in pending,"one original preparation read");pending[i]=pool.submit(work,i);maximum=max(maximum,len(pending));need(maximum<=4,"four bounded original preparation reads or results")
  for i in range(4):submit(i)
  for i,args in enumerate(jobs):
   value,row=pending.pop(i).result();need(row["index"]==i and row["call"]==preparation_read_key(args)==keys[i],"original preparation read order and exact call")
   values.append(value);rows.append(row)
   if i+4<len(jobs):submit(i+4)
  need(len(values)==len(jobs)and len(rows)==len(jobs)and not pending,"all original preparation results consumed")
 PREPARATION_READ_RECORDS.append(dict(scope=scope,logical_reads=len(jobs),max_workers=4,maximum_pending=maximum,all_workers_joined=True,original_read_function_unchanged=True,all_original_arguments_and_order_retained=True,no_input_cache=True,elapsed_ns=time.monotonic_ns()-started,cpu_ns=time.process_time_ns()-cpu,rows=rows))
 return values
def put(p,b):
 p=Path(p);b=b if type(b)is bytes else enc(b);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute ordinary new output")
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"durable full readback");return dict(path=str(p),**pin(b))
def module(name,b,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(b,str(path),"exec"),m.__dict__);return m
def inverse_record(b):
 x=parse(b);before=x["before"]["whole_utf8"].encode();after=x["after"]["whole_utf8"].encode();need(pin(before)==ident(x["before"])and pin(after)==ident(x["after"]),"whole inverse endpoints")
 if "edits"in x:
  now=before
  for row in x["edits"]:
   a=row["before_utf8"].encode();z=row["after_utf8"].encode();at=row["offset"]
   need(now[at:at+len(a)]==a and pin(now)==row["whole_before"],"whole forward offset and identity")
   now=now[:at]+z+now[at+len(a):];need(pin(now)==row["whole_after"],"full intermediate identity")
  need(now==after,"whole forward")
  for row in reversed(x["edits"]):
   a=row["before_utf8"].encode();z=row["after_utf8"].encode();at=row["offset"]
   need(now[at:at+len(z)]==z,"whole reverse offset");now=now[:at]+a+now[at+len(z):]
  need(now==before,"whole inverse")
 return dict(before=pin(before),after=pin(after),edits=len(x.get("edits",[])),both_whole_endpoints=True)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated strict Python")
 a=argparse.ArgumentParser();a.add_argument("--inputs",type=Path,required=True);q=a.parse_args();Qraw=read(q.inputs.absolute());Q=parse(Qraw)
 need(Q["schema"]=="r47.e09.early-core-controls-preparation-inputs.v1","exact preparation schema")
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
 out=Path(Q["output"]);dest=Path(Q["controls"]);old=Path(Q["original_controls"])
 need(not out.exists()and not dest.exists()and all(p.is_absolute()for p in(out,dest,old)),"independent create-only preparation")
 out.mkdir(parents=True);start=time.monotonic_ns();cpu=time.process_time_ns();phase="inputs";stages=[]
 def mark(n):
  row=dict(name=n,elapsed_ns=time.monotonic_ns()-start,cpu_ns=time.process_time_ns()-cpu);stages.append(row);print(json.dumps(dict(preparation_phase=row),sort_keys=True),flush=True)
 R=dict(schema="r47.e09.complete-controls-preparation.v1",status="STARTING",resource=dict(cpu_seconds=60,memory_max_bytes=2147483648,alarm_seconds=90),SOURCE_executed=False,HIA_model_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None,host=dict(uname=list(os.uname()),uid=os.getuid(),gid=os.getgid(),python=sys.version,flags=str(sys.flags)))
 try:
  put(out/"REQUEST.json",Qraw);put(out/"PREPARE.py",read(Path(__file__).absolute(),Q["controller"]))
  put(out/"OBSERVED_LIMITS.json",dict(cpu=list(resource.getrlimit(resource.RLIMIT_CPU)),address_space=list(resource.getrlimit(resource.RLIMIT_AS)),proc_limits=Path("/proc/self/limits").read_text(),pid=os.getpid(),cpu_seconds=60,alarm_seconds=90))
  OL=parse(read(Q["original_ledger"]["path"],Q["original_ledger"]));need(len(OL["files"])==408,"all408 frozen SOURCE V1 control files")
  old_items=list(OL["files"].items());old_values=bounded_preparation_reads("original408",[(old/rel(n),r)for n,r in old_items]);old_bytes={n:b for(n,r),b in zip(old_items,old_values)}
  old_manifest=parse(old_bytes["CONTROL_MANIFEST.json"]);need(set(old_bytes)==set(old_manifest["files"])|{"CONTROL_MANIFEST.json"},"original exact control closure")
  for n,r in old_manifest["files"].items():need(pin(old_bytes[n])==r,"every original manifest input")
  chunks=bounded_preparation_reads("transport6",[(e["path"],e)for e in Q["parts"]]);payload=b"".join(chunks);need(pin(payload)==Q["transport"],"whole ordered transport");P=parse(payload)
  new={}
  for n,r in P["files"].items():
   rel(n);b=r["whole_utf8"].encode();need(pin(b)==ident(r),"all complete new control text");new[n]=b
  desired=dict(old_bytes);desired.update(new);manifest=parse(desired["CONTROL_MANIFEST.json"])
  need(pin(desired["CONTROL_MANIFEST.json"])==Q["control_manifest"]and set(desired)==set(manifest["files"])|{"CONTROL_MANIFEST.json"},"entire new control closure")
  for n,r in manifest["files"].items():need(pin(desired[n])==r,"every current control identity")
  prior_report=parse(read(Q["prior_preparation"]["report"]["path"],Q["prior_preparation"]["report"]))
  need(prior_report["status"]=="PASS_COMPLETE_E09_CONTROLS_AND_FACTORY_ONLY"and prior_report["controls"]==408 and prior_report["current_control_manifest"]==pin(old_bytes["CONTROL_MANIFEST.json"]),"fixed actual V1 control bytes only; no SOURCE qualification")
  jobs=list(desired.items());need(len({str(dest/rel(n))for n,b in jobs})==len(jobs),"one independent new path per complete control")
  def materialize(job):
   n,b=job;return put(dest/rel(n),b)
  with concurrent.futures.ThreadPoolExecutor(max_workers=16)as pool:
   written=list(pool.map(materialize,jobs))
  need(len(written)==len(jobs),"every complete write/fsync/readback collected in original order")
  need({p.relative_to(dest).as_posix()for p in dest.rglob("*")if p.is_file()}==set(desired),"exact actual control membership")
  ast_rows={}
  for n,b in desired.items():
   if n.endswith(".py"):ast.parse(b,n);compile(b,n,"exec");ast_rows[n]=pin(b)
  inv={}
  for n in Q["control_inverses"]:inv[n]=inverse_record(desired[n])
  put(out/"COMPLETE_CONTROL_INVERSES.json",inv);put(out/"ALL_PYTHON_AST.json",ast_rows);put(out/"MATERIALIZED_CONTROLS.json",written)
  mark("all_original408_current_controls_durable_AST_and_whole_inverses")
  EC=module("_early_core_exact_control_check",desired["EARLY_CORE_CONTROL_CHECK.py"],dest/"EARLY_CORE_CONTROL_CHECK.py")
  FC=module("_final_read_exact_control_check",desired["FINAL_READBACK_CONTROL_CHECK.py"],dest/"FINAL_READBACK_CONTROL_CHECK.py")
  IC=module("_initial_read_exact_control_check",desired["INITIAL_READS_CONTROL_CHECK.py"],dest/"INITIAL_READS_CONTROL_CHECK.py")
  WC=module("_wait_overlap_exact_control_check",desired["WAIT_OVERLAP_CONTROL_CHECK.py"],dest/"WAIT_OVERLAP_CONTROL_CHECK.py")
  wait_check=WC.verify(desired,old_bytes,EC,FC,IC,out)
  need(wait_check["status"]=="PASS_EXACT_ORIGINAL_PROOFS_AND77_COLLECTION_READS"and len(wait_check["collection_protocol"]["negative"])==12 and len(wait_check["mutations"])==8,"all current wait-overlap and complete original collection controls")
  wait_pin=put(out/"WAIT_OVERLAP_CONTROL_CHECK.json",wait_check);R["wait_overlap_control_check"]=wait_pin
  collection_fixtures={row["call"]["path"]:row["result"]for row in wait_check["collection_protocol"]["positive"]["rows"]}
  for path,expected in collection_fixtures.items():read(path,expected)
  captured_row=wait_check["captured_original_current_collector"]["readback"];captured=parse(read(captured_row["path"],captured_row))
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   captured_reads=list(pool.map(lambda row:read(row["call"]["path"],row["result"]),captured["rows"]))
  need(len(captured_reads)==77,"all actual captured collector input watches")
  read("/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/proposal-v4b/COMPLETE_INITIAL_READBACK.json",dict(bytes=440598,sha256="60c388ca6b595710bc3e9fd6b86168d3a474a3c000132455c0bc4a087748eca0"))
  initial_check=wait_check["original_v4b"]
  need(initial_check["status"]=="PASS_ALL566_ORIGINAL_INITIAL_READS_AND_ORIGINAL_V3_CONTROLS"and len(initial_check["reader_protocol"]["negative"])==13 and len(initial_check["source_mutations"])==6,"all new complete initial-read controls and original V3 predicates")
  initial_check_pin=put(out/"INITIAL_READS_CONTROL_CHECK.json",initial_check);R["initial_readback_control_check"]=initial_check_pin
  initial_fixtures={row["call"]["path"]:row["result"]for batch in initial_check["reader_protocol"]["positive"]for row in batch["rows"]}
  need(len(initial_fixtures)==4,"four complete independent initial-read fixtures")
  for path,expected in initial_fixtures.items():read(path,expected)
  final_check=initial_check["original_v3"]
  need(final_check["status"]=="PASS_COMPLETE_ORIGINAL_EARLY_CORE_AND_FINAL_READ_CONTROLS"and len(final_check["tail_mutations"])==8 and len(final_check["reader_protocol"]["negative"])==8,"all original and new exact final-read controls")
  final_check_pin=put(out/"FINAL_READBACK_CONTROL_CHECK.json",final_check);R["final_readback_control_check"]=final_check_pin
  fixture_rows={row["call"]["path"]:row["result"]for row in final_check["reader_protocol"]["positive"]["rows"]}
  need(len(fixture_rows)==4,"four complete independent reader fixtures")
  for path,expected in fixture_rows.items():read(path,expected)
  early=final_check["original_early_core"]
  ep=put(out/"EARLY_CORE_CONTROL_CHECK.json",early);R["early_core_control_check"]=ep
  need(early["status"]=="PASS_FULL_CONTROL_INVERSES_DEPENDENCIES_AND_ISOLATED_PROTOCOL"and len(early["dependency_negatives"])==8 and len(early["protocol"]["negative_controls"])==17 and len(early["protocol"]["pipe_positive"])==3,"all new control/protocol predicates without HIA")
  mark("all_original_predicates_and_new_dependency_pipe_boundaries")
  phase="complete source interface construction"
  SC=module("_exact_e09_source_preparation",desired["SOURCE.py"],dest/"SOURCE.py")
  C=module("_exact_e09_original_component",desired["component/COMPOSE.py"],dest/"component/COMPOSE.py")
  RC=module("_exact_e09_root_component",desired["ROOT_INTEGRATION.py"],dest/"ROOT_INTEGRATION.py")
  JI=module("_exact_e09_original_query",desired["FP8_QUERY_INTEGRATION.py"],dest/"FP8_QUERY_INTEGRATION.py")
  root_input=parse(desired["ROOT_INPUTS.json"]);root_fixed={n:desired["root_component/"+n]for n in root_input["files"]};S,I,D=RC.fixed_inputs(root_fixed)
  fixed={n[len("component/controls/"):]:b for n,b in desired.items()if n.startswith("component/controls/")}
  index=read(Q["base_index"]["path"],Q["base_index"]);PI=parse(index);groups={}
  for g,d,count in SC.GROUPS:
   need(len(PI[g])==count,"complete original source population");base_items=list(PI[g].items());base_values=bounded_preparation_reads("base_"+g,[(Path(Q["base_assembly"])/d/rel(n),r)for n,r in base_items]);groups[g]={n:b for(n,r),b in zip(base_items,base_values)}
  original_modules=C.load_modules(fixed,groups);M=original_modules["M"]
  header=groups["source82"][C.RP].split(b"\n",1)[0]+b"\n";function_rows=[]
  for row in S["functions"]:
   before=M.parse_source(header+row["whole_before"].encode());after=M.parse_source(header+row["whole_after"].encode())
   need(before["signatures"]==after["signatures"]and before["definitions"][row["name"]]==row["whole_before"].encode()and after["definitions"][row["name"]]==row["whole_after"].encode(),"entire function envelope and original ABI")
   need(after["blocks"]-before["blocks"]==row["block_delta"]and after["instructions"]-before["instructions"]==row["instruction_delta"],"original parser exact body deltas")
   function_rows.append(dict(name=row["name"],before=pin(row["whole_before"].encode()),after=pin(row["whole_after"].encode()),blocks_delta=row["block_delta"],instructions_delta=row["instruction_delta"]))
  negatives=[]
  for label,mut in(("wrong_diagnostic_scalar",("E09_DIAGNOSTIC_SOURCE_INDEX.original.json",b"{}\n")),("missing_original_count_correction",("DIAGNOSTIC_COUNT_CORRECTION.json",b"{}\n")),("changed_complete_source_spec",("PATCH_SPEC.json",root_fixed["PATCH_SPEC.json"]+b" ")),("changed_to_tensor_original",("WHOLE_TO_TENSOR_INVERSE.json",root_fixed["WHOLE_TO_TENSOR_INVERSE.json"]+b" "))):
   bad=dict(root_fixed);bad[mut[0]]=mut[1]
   try:RC.fixed_inputs(bad)
   except AssertionError:negatives.append(dict(name=label,rejected=True))
   else:raise AssertionError("unbound component metadata accepted")
  body=S["functions"][0]["whole_before"].encode()
  for label,raw in(("bare_function_without_aggregate_header",body),("duplicate_complete_definition",header+body+body)):
   try:M.parse_source(raw)
   except ValueError:negatives.append(dict(name=label,rejected=True))
   else:raise AssertionError("invalid original source parser input accepted")
  need(len(negatives)==6,"six complete input/envelope controls")
  mark("all_four_complete_functions_original_parser_and_six_rejections")
  context=C.assemble(groups,fixed,Path(Q["base_assembly"]));mark("original_FP8_getter32_assemble")
  physical_raw=read(Q["physical_parent_index"]["path"],Q["physical_parent_index"]);physical_index=parse(physical_raw)
  physical={}
  for g,d,count in SC.GROUPS:
   need(len(physical_index[g])==count,"complete original FP8 parent")
   physical_items=list(physical_index[g].items());physical_values=bounded_preparation_reads("physical_"+g,[(Path(Q["physical_parent_assembly"])/d/rel(n),r)for n,r in physical_items]);physical[g]={n:b for(n,r),b in zip(physical_items,physical_values)}
  need(context["after"]==physical,"all110 exact actual ba source interface")
  query_input=desired["QUERY_FIXED_INPUTS.json"];query_config=parse(query_input);query_fixed={n:desired["query_core/"+n]for n in query_config["files"]}
  J=JI.prepare(C,context,query_fixed,query_input,physical_raw);mark("original_query8106_complete_interface")
  E=RC.prepare(C,JI,context,J,root_fixed,fixed);mark("e09_all110_component_interface")
  current=E["after"];metadata=parse(current["source82"][C.MP]);unit_rows=[];imported=0;local=0
  for row in metadata["units"]:
   path=C.PREFIX+row["path"];raw=current["source82"][path];u=M.parse_source(raw,unit=True);calls=[x.decode()for x in M.CALL.findall(raw)]
   ex=sum(n in u["imports"]for n in calls);lo=len(calls)-ex;imported+=ex;local+=lo
   unit_rows.append(dict(owner=row["name"],path=path,source=pin(raw),imports=len(u["imports"]),signatures=len(u["signatures"]),blocks=u["blocks"],instructions=u["instructions"],imported_calls=ex,local_calls=lo))
  need(len(unit_rows)==64 and imported==25246 and local==26701 and imported+local==51947,"complete original64 imported/local occurrence recount")
  semantic,projection=RC.project(C,JI,E,fixed,current["source82"][C.RP]);Core=module("_exact_e09_factory_core",desired["FULL_SEMANTIC_CORE.py"],dest/"FULL_SEMANTIC_CORE.py")
  core_input=parse(desired["FULL_SEMANTIC_INPUTS.json"]);core_fixed={n:desired["semantic_core/"+n]for n in core_input["files"]}
  O=parse(core_fixed["MODEL_OWNER_EFFECTIVE_SPEC.original.json"]);dead=parse(core_fixed["DEAD_BLOCK_SPEC.json"]);leaf=dead["function"]
  need(O["new_helpers"][leaf]["text"]==dead["before"]["whole_utf8"],"entire original dead-block endpoint")
  O["new_helpers"][leaf].update(text=dead["after"]["whole_utf8"],**pin(dead["after"]["whole_utf8"].encode()))
  F=E["feature"]["S"];frows={r["name"]:r for r in F["functions"]};fresh=F["new_functions"][0]
  need(len(O["functions"])==9 and len(O["new_helpers"])==3 and len(frows)==10 and len(F["new_functions"])==1 and not(set(O["functions"])&set(frows)),"exact Owner9 plus feature10 and unchanged helpers")
  owner_base=Core.inverse_functions(groups["source82"][C.RP],O,True);baseline=M.parse_source(owner_base);now=M.parse_source(semantic)
  combined=copy.deepcopy(O);combined["parent_runtime"]=pin(owner_base)
  for n,row in frows.items():combined["functions"][n]=dict(before=dict(text=row["whole_before"],**row["before"]),after=dict(text=row["whole_after"],**row["after"]),exact_edits=copy.deepcopy(row["edits"]))
  combined["new_helpers"][fresh["name"]]=dict(text=fresh["whole_after"],**fresh["after"])
  need(len(combined["functions"])==19 and len(combined["new_helpers"])==4 and len(baseline["definitions"])==4456,"complete19/four/4456 factory population")
  need(Core.apply_dictionary(baseline["definitions"],combined)==now["definitions"]and len(now["definitions"])==4460,"entire original model factory reconstructs current4460 dictionary")
  need(Core.inverse_functions(semantic,combined,True)==owner_base,"whole current model runtime reverse to4456 baseline")
  factory=put(out/"OWNER19_FACTORY_SPEC.json",combined)
  proof=dict(component=E["composition"],model_composition=E["model_relation"],semantic_projection=projection,all64_unit_rows=unit_rows,complete_owner_factory_spec=factory)
  full=enc(proof);compressed=zlib.compress(full,1);need(zlib.decompress(compressed)==full,"whole preparation proof compression")
  pp=dict(compressed=put(out/"COMPLETE_PREPARATION_RELATIONS.json.zlib",compressed),decoded=pin(full))
  mark("all64_original_parser_and_exact19_owner_factory")
  final_watch=dict(WATCH)
  final_jobs=[(dest/rel(n),None,b,"all current input bytes unchanged")for n,b in desired.items()]
  final_jobs.extend((old/rel(n),None,b,"all408 original control bytes unchanged")for n,b in old_bytes.items())
  need(all(str(path)in final_watch and final_watch[str(path)]==pin(b)for path,expected,b,label in final_jobs),"all original logical control reads already in complete watch")
  final_jobs.extend((path,expected,None,None)for path,expected in final_watch.items())
  def final_read(job):
   path,expected,whole,label=job
   value=read(path,expected)
   if whole is not None:need(value==whole,label)
   return dict(path=str(path),**pin(value))
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   final_futures=[pool.submit(final_read,job)for job in final_jobs]
   final_rows=[future.result()for future in final_futures]
  need(len(final_rows)==len(final_jobs)and WATCH==final_watch,"all original reads joined with complete unchanged watch")
  R["complete_final_readback"]=dict(workers=4,logical_items=len(final_jobs),unique_paths=len(final_watch),results_in_original_order=final_rows,full_original_read_function_unchanged=True)
  need([r["scope"]for r in PREPARATION_READ_RECORDS]==list(PREPARATION_READ_POPULATIONS)and sum(r["logical_reads"]for r in PREPARATION_READ_RECORDS)==634,"all634 original preparation reads in all eight original ordered roles")
  R["initial_bounded_reads"]=put(out/"COMPLETE_PREPARATION_INITIAL_READS.json",dict(batches=PREPARATION_READ_RECORDS,logical_reads=634,all_original_roles_retained=True,all_original_reads_executed_fresh=True))
  R.update(status="PASS_COMPLETE_E09_CONTROLS_AND_FACTORY_ONLY",controls=len(desired),original_controls=408,AST=len(ast_rows),control_inverses=inv,function_rows=function_rows,input_negatives=negatives,all110_exact_target=True,all64_imported_calls=imported,all64_local_calls=local,owner_factory_rows=19,owner_factory_helpers=4,whole_original_baseline_functions=4456,whole_current_functions=4460,complete_proof=pp,current_control_manifest=pin(desired["CONTROL_MANIFEST.json"]),all_original_inputs_unchanged=True)
 except BaseException as e:R.update(status="FAIL_COMPLETE_E09_CONTROLS_AND_FACTORY_ONLY",phase=phase,error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 finally:
  R.update(elapsed_ns=time.monotonic_ns()-start,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,phases=stages)
  wp=put(out/"WATCHED_INPUTS.json",WATCH);R["watched_inputs"]=wp
  rp=put(out/"REPORT.json",R);actual=put(out/"ACTUAL.json",dict(report=rp,status=R["status"],exit_code=0 if R["status"]=="PASS_COMPLETE_E09_CONTROLS_AND_FACTORY_ONLY"else 1,pid=os.getpid(),host=R["host"],resource=R["resource"],elapsed_ns=R["elapsed_ns"],cpu_ns=R["cpu_ns"],maxrss_kib=R["maxrss_kib"]))
  hp=put(out/"HANDOFF.json",dict(status=R["status"],report=rp,actual=actual,watched_inputs=wp,SOURCE_actual=None,native_actual=None))
  print(json.dumps(dict(status=R["status"],handoff=hp,actual=actual),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_COMPLETE_E09_CONTROLS_AND_FACTORY_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
