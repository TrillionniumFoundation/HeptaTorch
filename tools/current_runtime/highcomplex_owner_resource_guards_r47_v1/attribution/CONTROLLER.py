"""One original construction: diagnostic HIA accounting, no product change."""
import ast,base64,collections,copy,hashlib,json,math,os,resource,signal,stat,sys,textwrap,time,traceback,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(60,60))
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
signal.alarm(60)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular input");b=f.read();z=os.fstat(f.fileno())
 t=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(t,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 if e is not None:need(pin(b)=={k:e[k]for k in("bytes","sha256")},"complete input identity "+str(p))
 return b
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"exact Python mode")
need(len(sys.argv)==3,"request and SHA256")
qraw=read(sys.argv[1]);need(pin(qraw)["sha256"]==sys.argv[2],"whole request")
Q=json.loads(qraw);need(Q["schema"]=="r47.highcomplex41.same-construct-hia-profile.v1"and Q["case_id"]==1002 and Q["host"]=="desktop","exact scope")
out=Path(Q["output"]);need(out.is_absolute()and not out.exists(),"fresh output");out.mkdir()
def write(name,data):
 data=data if isinstance(data,bytes)else enc(data);p=out/name
 with p.open("xb")as f:f.write(data);f.flush();os.fsync(f.fileno())
 need(read(p)==data,"whole artifact");return dict(path=str(p),**pin(data))
started=time.monotonic();cpu_start=time.process_time();stages=[]
def stage(name,detail=None):
 row=dict(stage=name,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu_start,detail=detail);stages.append(row)
 print("OWNER41_PROFILE_STAGE="+json.dumps(row,sort_keys=True),flush=True)
R=dict(schema="r47.highcomplex41.hia-profile-actual.v1",status="STARTING",host="desktop",pid=os.getpid(),request=dict(path=sys.argv[1],**pin(qraw)),limits=Q["limits"],inputs=Q["inputs"],started_time_ns=time.time_ns(),full196_executed=False,product_edits=[],SOURCE_executed=False,compiler_executed=False,native_executed=False,qualification=None)
proof=dict(schema="r47.highcomplex41.hia-profile-proof.v1",scope=Q["scope"])
M=None;ctx=None;VM=None;original_vm_call=None;original_vm_class=None;lexical=None;raw={}
try:
 raw={k:read(e["path"],e)for k,e in Q["inputs"].items()};stage("all-complete-inputs-read")
 S=json.loads(raw["specification"]);S3=json.loads(raw["forwarder_spec"]);projected=copy.deepcopy(S)
 need(len(S["functions"])==41,"whole41 specification")
 for name,e in S3["functions"].items():
  row=projected["functions"].pop(name)
  need(row["before"]["text"]==e["before"]["whole_utf8"]and row["after"]["text"]==e["after"]["whole_utf8"],"three exact whole bodies")
 del projected["equivalent_read_component"]
 need((json.dumps(projected,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()==raw["feature_specification38"],"whole inverse to original38")
 def module(name,source):
  value=types.ModuleType(name);value.__file__=name+".py";exec(compile(source,value.__file__,"exec"),value.__dict__);return value
 V=module("_original_getter3_verify",raw["forwarder_verify"]);proof["component_relation"]=V.verify(S3)
 M=module("_original_full41_model",raw["model"])
 ctx=M.factory(raw["runtime"],raw["specification"],raw["owner_model"],raw["vm"],raw["snapshot"],raw["wire"])
 need(len(ctx["new"])==4459 and all(ctx["new"][n]==e["after"]["text"]for n,e in S["functions"].items()),"all41 complete postimages")
 lexical=M.install_lexical_cache(ctx);VM=ctx["VM"];original_vm_call=VM.call;original_vm_class=dict(VM.__dict__)
 need(set(ctx["C"].PRIMITIVES)=={"dptr","getw","so_uget"},"same primitive whitelist")
 stage("factory-and-original-lexer-bound")
 prior_raw=zlib.decompress(raw["previous_complete_proof"]);need(pin(prior_raw)==Q["previous_decoded"],"complete previous proof")
 previous=json.loads(prior_raw)["construction_comparison"]
 rows=[x for x in previous["observations"]if x["variant"]==Q["previous_observation"]];need(len(rows)==1,"exact recorded postimage");prior=rows[0]
 records=json.loads(raw["original_records"]);need(len(records["rows"])==196,"entire original196")
 chosen=[r for r in records["rows"]if json.loads(r["plan"]["whole_utf8"])["id"]==Q["case_id"]];need(len(chosen)==1,"one original member")
 case=json.loads(chosen[0]["plan"]["whole_utf8"]);need(case["source"]=="complex64"and len(case["base_shape"])==5 and math.prod(case["base_shape"])==6,"fixed construct")
 need(previous["original_plan"]==dict(whole_utf8=chosen[0]["plan"]["whole_utf8"],**pin(chosen[0]["plan"]["whole_utf8"].encode()))and previous["original_reference"]==chosen[0].get("reference"),"complete original case/reference")
 source=raw["model"].decode();source_lines=source.splitlines(keepends=True);tree=ast.parse(source)
 parent=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="_verify_with_lexical_cache");fragments={}
 for name in("check","call","readonly","dense","geometry","construct"):
  matches=[n for n in parent.body if isinstance(n,ast.FunctionDef)and n.name==name];need(len(matches)==1,"one complete original helper");node=matches[0]
  whole="".join(source_lines[node.lineno-1:node.end_lineno]);dedented=textwrap.dedent(whole)
  need("".join(" "+line if line.strip()else line for line in dedented.splitlines(keepends=True))==whole,"only indentation projected")
  fragments[name]=dict(whole_before_utf8=whole,whole_extracted_utf8=dedented,before=pin(whole.encode()),after=pin(dedented.encode()),only_indentation_changed=True)
 need(fragments==previous["helper_projection"],"all six exact nested helper bodies")
 ns=dict(M.__dict__);ns.update(VM=VM,new=ctx["new"],raw=ctx["raw"],dtype={"complex64":7,"complex128":8},all_calls=collections.Counter(),results=[],fixtures=[],model_started=time.monotonic(),lexical=lexical)
 for name,e in fragments.items():exec(compile(e["whole_extracted_utf8"],"original-nested-"+name+".py","exec"),ns)
 frames=[];totals={};edges=collections.Counter();roots=[]
 def counted_call(self,name,args):
  t0=time.process_time_ns();row=[self,name,self.steps,self.reads,0,0,t0,0]
  if frames:need(frames[-1][0]is self,"one VM per HIA root");edges[(frames[-1][1],name)]+=1
  frames.append(row)
  try:return original_vm_call(self,name,args)
  finally:
   t1=time.process_time_ns();need(frames and frames[-1]is row,"exact diagnostic stack")
   frames.pop();blocks=self.steps-row[2];reads=self.reads-row[3];cpu=t1-t0
   own_blocks=blocks-row[4];own_reads=reads-row[5];own_cpu=cpu-row[7]
   need(min(blocks,reads,own_blocks,own_reads,cpu,own_cpu)>=0,"nonnegative exact nested accounting")
   dest=totals.setdefault(name,dict(calls=0,inclusive_blocks=0,exclusive_blocks=0,inclusive_reads=0,exclusive_reads=0,inclusive_cpu_ns=0,exclusive_cpu_ns=0))
   for key,value in(("calls",1),("inclusive_blocks",blocks),("exclusive_blocks",own_blocks),("inclusive_reads",reads),("exclusive_reads",own_reads),("inclusive_cpu_ns",cpu),("exclusive_cpu_ns",own_cpu)):dest[key]+=value
   if frames:frames[-1][4]+=blocks;frames[-1][5]+=reads;frames[-1][7]+=cpu
   else:roots.append(dict(name=name,blocks=blocks,reads=reads,cpu_ns=cpu))
 VM.call=counted_call
 stage("single-original-construction-start")
 wall=time.monotonic();cpu=time.process_time()
 try:v,fixture,root_state,named_state=ns["construct"](case,Q["view_kind"])
 finally:
  VM.call=original_vm_call
  need(dict(VM.__dict__)==original_vm_class,"complete original subclass namespace restored")
 elapsed=time.monotonic()-wall;used=time.process_time()-cpu
 stage("single-original-construction-end",dict(cpu_seconds=used,elapsed_seconds=elapsed,checks=len(ns["results"])))
 need(not frames and v.depth==0 and not v.stack and v.physical(0)==0,"complete original and diagnostic stacks unwind")
 memory=bytes(v.memory);output=bytes(v.output);request=v.request_body
 need(len(ns["results"])==39 and ns["results"]==prior["strict_original_checks"],"all complete original39 controls")
 need(fixture==prior["record"],"entire fixture and original call/step records")
 need({name:x["calls"]for name,x in totals.items()}==dict(v.calls),"every original HIA call counted")
 state=dict(calls=dict(v.calls),steps=v.steps,reads=v.reads,request_reads=list(v.request_reads),depth=v.depth,stack=list(v.stack),error_word=v.physical(0))
 need(state==prior["counters"],"all original state/call/step/read counters")
 prior_memory=zlib.decompress(base64.b64decode(prior["whole_memory"]["data"],validate=True))
 need(pin(prior_memory)=={k:prior["whole_memory"][k]for k in("bytes","sha256")}and memory==prior_memory,"entire final Owner equals recorded postimage")
 need(output.hex()==prior["whole_output"]["data"]and request.hex()==prior["request_hex"],"complete output and request")
 need(pin(root_state)==prior["root_state"]and pin(named_state)==prior["named_state"],"complete intermediate Owner identities")
 top_blocks=sum(x["blocks"]for x in roots);exclusive_blocks=sum(x["exclusive_blocks"]for x in totals.values())
 need(top_blocks==exclusive_blocks==v.steps,"all dynamic blocks partition exactly")
 top_reads=sum(x["reads"]for x in roots);exclusive_reads=sum(x["exclusive_reads"]for x in totals.values())
 need(top_reads==exclusive_reads and top_reads<=v.reads,"HIA reads partition; original checks outside")
 function_rows=[dict(name=name,**row,body=pin(ctx["new"][name].encode()),whole_utf8=ctx["new"][name])for name,row in totals.items()]
 function_rows.sort(key=lambda x:(-x["exclusive_blocks"],x["name"]))
 def memory_record(b):return dict(**pin(b),encoding="zlib-base64",data=base64.b64encode(zlib.compress(b,6)).decode())
 proof.update(whole_original_plan=previous["original_plan"],whole_original_reference=previous["original_reference"],helper_projection=fragments,complete_original_controls=ns["results"],record=fixture,counters=state,roots=roots,functions=function_rows,edges=[dict(parent=p,callee=c,calls=n)for(p,c),n in sorted(edges.items())],whole_memory=memory_record(memory),whole_root_memory=memory_record(root_state),whole_named_memory=memory_record(named_state),whole_output_hex=output.hex(),request_hex=request.hex(),instrumentation=dict(kind="Temporary subclass VM.call wrapper; original body unchanged",all_calls_exact=True,all39_complete_controls_equal=True,all_whole_memory_identities_equal=True,all_counters_equal=True,model_reads_outside_HIA=v.reads-top_reads,product_functions_unchanged=True))
 R.update(status="PASS_SAME_CONSTRUCT_HIA_ATTRIBUTION_ONLY",construction=dict(case_id=case["id"],checks=39,elapsed_seconds=elapsed,cpu_seconds=used,steps=v.steps,reads=v.reads,functions=len(totals)),block_partition=exclusive_blocks,original_model_reads_outside_HIA=v.reads-top_reads,top_exclusive_functions=[{k:x[k]for k in("name","calls","exclusive_blocks","exclusive_reads","exclusive_cpu_ns","body")}for x in function_rows[:40]],top_HIA_roots=roots)
except BaseException as error:R.update(status="FAIL_SAME_CONSTRUCT_HIA_ATTRIBUTION_ONLY",error=dict(type=type(error).__name__,text=str(error),traceback=traceback.format_exc()))
finally:
 if VM is not None and original_vm_call is not None:
  VM.call=original_vm_call;R["original_subclass_namespace_restored"]=dict(VM.__dict__)==original_vm_class
 if M is not None:
  restore=M.__dict__.pop("_ACTIVE_LEXICAL_RESTORE",None)
  if restore is not None:
   try:restore();R["original_interpreter_restored"]=True
   except BaseException as error:R.update(status="FAIL_SAME_CONSTRUCT_HIA_ATTRIBUTION_ONLY",restoration_error=dict(type=type(error).__name__,text=str(error),traceback=traceback.format_exc()))
 if lexical is not None:proof["complete_lexical_binding_and_restoration"]=lexical["proof"]
 R["elapsed_seconds"]=time.monotonic()-started;R["cpu_seconds"]=time.process_time()-cpu_start;R["finished_time_ns"]=time.time_ns();R["stages"]=stages
 R["limits_actual"]=dict(cpu=list(resource.getrlimit(resource.RLIMIT_CPU)),address_space=list(resource.getrlimit(resource.RLIMIT_AS)),alarm_seconds=60)
 raw_proof=enc(proof);R["proof"]=dict(file=write("PROOF.json.zlib",zlib.compress(raw_proof,9)),decoded=pin(raw_proof))
 R["all_inputs_unchanged"]=len(raw)==len(Q["inputs"])and all(read(e["path"],e)==raw[k]for k,e in Q["inputs"].items())
 report=write("REPORT.json",R);hand=write("HANDOFF.json",dict(schema="r47.highcomplex41.hia-profile-handoff.v1",status=R["status"],report=report,proof=R["proof"],qualification=None))
 print("OWNER41_PROFILE_FINAL="+json.dumps(dict(status=R["status"],report=report,handoff=hand),sort_keys=True),flush=True)
sys.exit(0 if R["status"]=="PASS_SAME_CONSTRUCT_HIA_ATTRIBUTION_ONLY"and R.get("all_inputs_unchanged")else 1)
