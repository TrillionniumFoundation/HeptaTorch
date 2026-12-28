"""Three exact HIA getter forwarders, original lexer boundaries, and two fresh executions of one complete original construction. No full Owner/SOURCE/native qualification."""
import ast,base64,collections,copy,cProfile,hashlib,json,math,os,pstats,resource,signal,stat,statistics,sys,textwrap,time,traceback,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
resource.setrlimit(resource.RLIMIT_CPU,(60,60));signal.alarm(60)
A=Path("/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1")
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,e=None):
 p=Path(path);need(p.is_absolute()and not any(q.is_symlink()for q in(p,*p.parents)),"absolute ordinary input")
 with p.open("rb")as f:
  x=os.fstat(f.fileno());need(stat.S_ISREG(x.st_mode)and x.st_nlink==1,"single regular file");b=f.read();y=os.fstat(f.fileno())
 q=p.lstat();need(all(getattr(x,k)==getattr(y,k)==getattr(q,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 if e is not None:need(pin(b)=={k:e[k]for k in("bytes","sha256")},"exact input "+str(p))
 return b
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original Python flags")
qraw=read(A/"GETTER3_FORWARD_INPUTS.json",dict(bytes=34975,sha256="cf419f76eb4e05594b12ad8b7c6d437f51da1f0656d91d8dccf3e29e57e7f05a"));Q=json.loads(qraw)
need(Q["schema"]=="r47.highcomplex196.three-getter-forward-boundary-preparation.v1"and Q["host"]=="desktop","explicit desktop task")
out=Path(Q["output"]);need(out==A/"three-getter-forward-boundary-v1"and not out.exists(),"fresh output");out.mkdir()
def write(name,b):
 b=b if isinstance(b,bytes)else enc(b);p=out/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"complete new artifact");return dict(path=str(p),**pin(b))
start=time.monotonic();M=None;ctx=None;lexical=None;component_inputs={}
R=dict(schema="r47.highcomplex196.three-getter-forward-boundary-actual.v1",host="desktop",status="STARTING",pid=os.getpid(),python=sys.executable,python_version=sys.version,started_time_ns=time.time_ns(),limits=Q["limits"],request=dict(path=str(A/"GETTER3_FORWARD_INPUTS.json"),**pin(qraw)),inputs=Q["inputs"],full_Owner_model_executed=False,numerical_rerun=False,SOURCE_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False,original196_qualification=None)
proof=dict(schema="r47.highcomplex196.three-getter-forward-boundary-proof.v1",controls=[],definition_pin_controls=[],scope="Original 28+3 lexical controls retained. Three real HIA body forwarders: full-HIA physical read traces without primitives, exact 64-unit relationships, then two fresh executions of the same complete original construct. Not full196 or physical SOURCE qualification.")
stages=[];stage_cpu_start=time.process_time()
def stage(label,detail=None):
 row=dict(stage=label,wall_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-stage_cpu_start,detail=detail);stages.append(row)
 print("GETTER3_STAGE="+json.dumps(row,sort_keys=True),flush=True)
try:
 raw={};stage("load-inputs-start")
 for key,e in Q["inputs"].items():
  raw[key]=read(e["path"],e);stage("loaded-input",dict(key=key,bytes=len(raw[key])))
 oldS=json.loads(raw["specification36"]);S=copy.deepcopy(oldS);O=Q["specification_overlay"]
 need(pin(raw["specification36"])==O["before"]and len(oldS["functions"])==36,"complete original36")
 for name,row in O["new_functions"].items():need(name not in S["functions"],"new lifetime function");S["functions"][name]=row
 S["scope"]=O["scope"];S["release_lifecycle_correction"]=O["release_lifecycle_correction"];S["private_graph_lifecycle_correction"]=O["private_graph_lifecycle_correction"]
 spec=(json.dumps(S,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode();need(pin(spec)==O["after"]and len(S["functions"])==38,"exact whole38")
 restored=copy.deepcopy(S)
 for name in O["new_functions"]:del restored["functions"][name]
 restored["scope"]=oldS["scope"];del restored["release_lifecycle_correction"];del restored["private_graph_lifecycle_correction"]
 need(restored==oldS,"all original36 and clients preserved")
 F={name:read(e["path"],e)for name,e in Q["files"].items()}
 for name,b in F.items():
  need(pin(b)=={k:Q["files"][name][k]for k in("bytes","sha256")}and Path(name).name==name,"whole control "+name)
  if name.endswith(".py"):ast.parse(b,filename=name);compile(b,name,"exec")
 I=json.loads(F["OWNER_MODEL_LEXICAL_COMPLETE_INVERSE.json"]);t=I["before"]["whole_utf8"]
 for e in I["exact_edits"]:need(t.count(e["before"])==1,"one forward");t=t.replace(e["before"],e["after"],1)
 need(t==I["after"]["whole_utf8"]and t.encode()==F["OWNER_MODEL.py"],"whole forward model")
 for e in reversed(I["exact_edits"]):need(t.count(e["after"])==1,"one inverse");t=t.replace(e["after"],e["before"],1)
 need(t==I["before"]["whole_utf8"],"whole inverse model")
 need(F["OWNER_MODEL.py"].count(F["LEXICAL_CACHE.py"])==1,"whole embedded lexical helper")
 stage("control-identity-and-AST-complete")
 for name,b in F.items():write("inputs/"+name,b)
 write("inputs/SPEC.json",spec);stage("control-artifacts-persisted")
 M=types.ModuleType("_small_highcomplex_lexical_boundary");M.__file__=str(out/"inputs/OWNER_MODEL.py");sys.modules[M.__name__]=M;exec(compile(F["OWNER_MODEL.py"],M.__file__,"exec"),M.__dict__)
 # Read all original64 units and bind the complete physical map to the exact original index.
 S3=json.loads(F["GETTER3_SPEC.json"])
 def module(name,raw,filename):
  value=types.ModuleType(name);value.__file__=filename;exec(compile(raw,filename,"exec"),value.__dict__);return value
 T=module("_getw3_transform",F["GETTER3_TRANSFORM.py"],"GETTER3_TRANSFORM.py")
 V=module("_getw3_verifier",F["GETTER3_VERIFY.py"],"GETTER3_VERIFY.py")
 G=module("_getw3_full_HIA_model",F["GETTER3_FULL_HIA_MODEL.py"],"GETTER3_FULL_HIA_MODEL.py")
 L=module("_getw3_structure",F["GETTER3_STRUCTURE.py"],"GETTER3_STRUCTURE.py")
 B=module("_unchanged_original_builder",raw["builder"],Q["inputs"]["builder"]["path"])
 proof["typed_whole_body_refinement"]=V.verify(S3)
 proof["component_structural_negatives"]=V.negative_controls(S3)
 original_index=json.loads(raw["parent_index"]);physical_map=json.loads(raw["physical_map"])["files"]
 for group in("source82","client14","canonical_client14"):
  need(set(physical_map[group])==set(original_index[group]),"all exact original mapped keys")
  for path,e in physical_map[group].items():need({k:e[k]for k in("bytes","sha256")}=={k:original_index[group][path][k]for k in("bytes","sha256")},"all110 non-locator identities")
 units={}
 for path,e in physical_map["source82"].items():
  if path.startswith("tools/current_runtime/source/units/")and path.endswith(".hepta"):
   units[path]=read(e["path"],e);component_inputs[e["path"]]=e
 need(len(units)==64,"all64 physical units read")
 source_root=Path(Q["inputs"]["runtime"]["path"]).parent
 proof["source_relationship"],optimized_functions=L.verify(B,T,S3,S,raw["runtime"],units,json.loads(raw["manifest"]),source_root)
 need(proof["source_relationship"]["all38_postimages_unchanged"],"all original38 feature bodies preserved")
 stage("whole-source-relationship-complete",dict(functions=4459,physical_units=64,component_changed_units=3,signatures_added=1))
 proof["full_HIA_equivalence"]=G.verify(S3,raw["vm"])
 stage("full-HIA-read-equivalence-complete",dict(controls=len(proof["full_HIA_equivalence"]["controls"]),negatives=len(proof["full_HIA_equivalence"]["mutation_controls"])))
 stage("complete-product-factory-start")
 ctx=M.factory(raw["runtime"],spec,raw["owner_model"],raw["vm"],raw["snapshot"],raw["wire"]);stage("complete-product-factory-end")
 original_call=ctx["C"].VM.call;lexical=M.install_lexical_cache(ctx);VM=ctx["VM"];owner=ctx["raw"];new=ctx["new"];request=ctx["readbuf"]
 need(set(optimized_functions)==set(new)and {n for n in new if optimized_functions[n]!=new[n]}==set(S3["functions"]),"exactly three complete function-map postimages")
 for name,e in S3["functions"].items():need(new[name]==e["before"]["whole_utf8"]and optimized_functions[name]==e["after"]["whole_utf8"],"full executed component endpoints")
 need(ctx["C"].VM.call is not original_call,"explicit evaluator rebinding");stage("line-evaluator-bound")
 cases=[]
 for offset in(0,8,120,4096,len(owner)-8,len(owner)-7):cases.append(dict(label="actual-getw-offset-"+str(offset),function="getw",args=[1,offset],expected_error="AssertionError"if offset==len(owner)-7 else None))
 for value in(0,9,18446744073709551615):cases.append(dict(label="read-after-value-"+str(value),function="getw",args=[1,0],word=(0,value)))
 for offset in(0,16,128):cases.append(dict(label="owner-table-read-"+str(offset),function="so_uget",args=[1,offset]))
 for node in(0,3,65536):cases.append(dict(label="dptr-node-"+str(node),function="dptr",args=[1,node],expected_error="AssertionError"if node==65536 else None))
 for target in("native_complex_named_leaf_valid_r47_v1","normalization_cast_graph_r46_v1"):cases.append(dict(label="actual-leaf-"+target,function=target,args=[1,3]))
 for offset,value in((32,0),(224,0),(320,0)):cases.append(dict(label="leaf-corruption-"+str(offset),function="native_complex_named_leaf_valid_r47_v1",args=[1,3],node_word=(3,offset,value)))
 cases.append(dict(label="original-HIA-step-bound",function="normalization_cast_graph_r46_v1",args=[1,3],initial_steps=2500000,expected_error="AssertionError"))
 header="fn lexical_negative(s:mutbuf) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf)\n"
 negatives=[("unknown-op",'  z:u64 = opcode.unknown()\n  ret(z)\n'),("duplicate-SSA",'  z:u64 = const() {"value":0}\n  z:u64 = const() {"value":1}\n  ret(z)\n'),("bad-bool",'  z:bool = const() {"value":17}\n  ret(z)\n'),("bad-u8",'  z:u8 = const() {"value":256}\n  ret(z)\n'),("bad-jump",'  jump invalid\n'),("missing-terminator",'  z:u64 = const() {"value":0}\n'),("return-arity",'  z:u64 = const() {"value":0}\n  ret(z,z)\n')]
 for label,body in negatives:cases.append(dict(label="parser-refusal-"+label,function="lexical_negative",args=[1],test_body=header+body+"end\n",expected_error="AssertionError"))
 for case in cases:
  records=[];states=[]
  for accelerated in(False,True):
   lexical["set_mode"](accelerated);functions=new if "test_body"not in case else dict(new,lexical_negative=case["test_body"]);v=VM(functions,owner,request)
   if "word"in case:v.word(*case["word"])
   if "node_word"in case:
    node,offset,value=case["node_word"];v.word(v.node_pointer(node)+offset,value)
   if "initial_steps"in case:v.steps=case["initial_steps"]
   before=bytes(v.memory);vstart=time.monotonic();answer=None;error=None
   try:answer=v.call(case["function"],case["args"])
   except BaseException as e:error=dict(type=type(e).__name__,text=str(e),hia_stack=getattr(e,"hia_stack",None))
   finally:lexical["set_mode"](True)
   need((None if error is None else error["type"])==case.get("expected_error"),"explicit outcome "+case["label"])
   semantic=dict(answer=answer,error=error,calls=v.calls,steps=v.steps,reads=v.reads,request_reads=v.request_reads,depth=v.depth,stack=v.stack,error_word=v.physical(0))
   records.append(dict(mode="cached"if accelerated else"original",elapsed_seconds=time.monotonic()-vstart,semantic=semantic,whole_before=pin(before),whole_after=pin(bytes(v.memory)),whole_output=pin(bytes(v.output))))
   states.append((semantic,bytes(v.memory),bytes(v.output)))
  need(states[0]==states[1],"whole state/result/calls/steps/reads/output "+case["label"])
  proof["controls"].append(dict(case=case,records=records,whole_state_equal=True,all_original_counters_equal=True));stage("boundary-control",dict(index=len(proof["controls"]),label=case["label"]))
 globals_fast=ctx["C"].VM.call.__globals__
 for name,e in lexical["proof"]["complete_immutable_definition_domain"].items():
  definition=e["whole_utf8"].encode();x=globals_fast["pin"](definition);y=globals_fast["pin"](definition)
  need(x==y=={k:e[k]for k in("bytes","sha256")}and x is not y,"new pin dictionary "+name);x["sha256"]="explicit local mutation"
  need(globals_fast["pin"](definition)=={k:e[k]for k in("bytes","sha256")},"isolated pin mutation "+name)
  changed=definition+b"\n";need(globals_fast["pin"](changed)==pin(changed),"unknown definition hashing "+name)
  proof["definition_pin_controls"].append(dict(name=name,whole_definition=e,fresh_dictionary=True,mutation_isolated=True,changed_definition_uncached=True))
 # Close the original lexical-boundary binding before the two fresh construction observations.
 need(len(proof["controls"])==28 and len(proof["definition_pin_controls"])==3,"complete original 28+3 boundaries")
 restore=M.__dict__.pop("_ACTIVE_LEXICAL_RESTORE");restore()
 proof["original_boundary_lexical_cache"]=lexical["proof"];lexical=None
 stage("original-boundaries-complete",dict(controls=28,definition_controls=3))
 # A single exact original high-rank case creates the observed graph for a small profile.
 # Extract full nested construction helpers, changing indentation only, and bind their
 # original free variables explicitly. No construction, Owner or graph return is mocked.
 stage("original-population-parse-start")
 records=json.loads(raw["original_records"]);need(len(records["rows"])==196,"complete fixed population");stage("original-population-parse-end")
 chosen=[r for r in records["rows"]if json.loads(r["plan"]["whole_utf8"])["id"]==Q["profile"]["case_id"]]
 need(len(chosen)==1,"one complete original selected case")
 plan_raw=chosen[0]["plan"]["whole_utf8"].encode();case=json.loads(plan_raw)
 need(case["source"]=="complex64"and len(case["base_shape"])==5 and math.prod(case["base_shape"])==6,"exact original highcomplex fixture")
 source=F["OWNER_MODEL.py"].decode();tree=ast.parse(source);parent=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="_verify_with_lexical_cache")
 wanted=("check","call","readonly","dense","geometry","construct");fragments={}
 source_lines=source.splitlines(keepends=True)
 for name in wanted:
  matches=[n for n in parent.body if isinstance(n,ast.FunctionDef)and n.name==name];need(len(matches)==1,"one complete nested helper "+name);node=matches[0]
  whole="".join(source_lines[node.lineno-1:node.end_lineno]);dedented=textwrap.dedent(whole)
  need("".join(" "+line if line.strip()else line for line in dedented.splitlines(keepends=True))==whole,"exact indentation-only extraction "+name)
  fragments[name]=dict(whole_before_utf8=whole,whole_extracted_utf8=dedented,before=pin(whole.encode()),after=pin(dedented.encode()),only_indentation_changed=True)
 # Each variant has a fresh original VM, Owner bytearray, environment and cold lexical cache.
 # The only changed executable input is the three complete HIA bodies fixed in S3.
 observations=[];memories=[];outputs=[];requests=[];strict_checks=[];semantic_records=[];phase_states=[]
 for label,functions in(("original38",new),("original38_plus_three_forwarders",optimized_functions)):
  lexical=M.install_lexical_cache(ctx)
  ns=dict(M.__dict__);ns.update(VM=ctx["VM"],new=functions,raw=ctx["raw"],dtype={"complex64":7,"complex128":8},all_calls=collections.Counter(),results=[],fixtures=[],model_started=time.monotonic(),lexical=lexical)
  for name in wanted:exec(compile(fragments[name]["whole_extracted_utf8"],"original-nested-"+name+".py","exec"),ns)
  stage("exact-original-construction-start",dict(variant=label,case_id=case["id"],view_kind=Q["profile"]["view_kind"]))
  fixture_start=time.monotonic();fixture_cpu=time.process_time()
  try:
   v,fixture,root_state,named_state=ns["construct"](case,Q["profile"]["view_kind"])
   wall=time.monotonic()-fixture_start;cpu=time.process_time()-fixture_cpu
   memory=bytes(v.memory);output=bytes(v.output);request_body=v.request_body
   need(v.physical(0)==0 and v.depth==0 and not v.stack,"complete construction no error and whole call stack unwound")
   need(len(ns["results"])==39 and all(x["actual"]==x["expected"]for x in ns["results"]),"all39 original expectations preserved")
   state=dict(calls=dict(v.calls),steps=v.steps,reads=v.reads,request_reads=list(v.request_reads),depth=v.depth,stack=list(v.stack),error_word=v.physical(0))
   observations.append(dict(variant=label,record=fixture,strict_original_checks=ns["results"],elapsed_seconds=wall,cpu_seconds=cpu,counters=state,whole_memory=dict(**pin(memory),encoding="zlib-base64",data=base64.b64encode(zlib.compress(memory,6)).decode()),whole_output=dict(**pin(output),encoding="hex",data=output.hex()),request_hex=request_body.hex(),root_state=pin(root_state),named_state=pin(named_state),fresh_VM_and_memory=True,cold_immutable_lexical_cache=True))
   memories.append(memory);outputs.append(output);requests.append(request_body);strict_checks.append(ns["results"]);semantic_records.append(fixture);phase_states.append((root_state,named_state))
   stage("exact-original-construction-end",dict(variant=label,checks=39,steps=v.steps,reads=v.reads,cpu_seconds=cpu))
  finally:
   restore=M.__dict__.pop("_ACTIVE_LEXICAL_RESTORE",None)
   if restore is not None:restore()
   if observations and observations[-1]["variant"]==label:observations[-1]["lexical_cache"]=lexical["proof"]
   lexical=None
 need(memories[0]==memories[1]and outputs[0]==outputs[1]and requests[0]==requests[1]and phase_states[0]==phase_states[1],"whole final/intermediate Owner memory, request and output exact")
 need(strict_checks[0]==strict_checks[1],"all39 complete original control records equal")
 baseline=observations[0]["counters"];candidate=observations[1]["counters"]
 before_calls=baseline["calls"];after_calls=candidate["calls"]
 names=tuple(S3["functions"]);n=sum(before_calls.get(name,0)for name in names)
 need(n==14855 and all(before_calls.get(name,0)==after_calls.get(name,0)for name in names),"all14855 original getter invocations retained")
 pooled=before_calls.get("so_data_base",0)-after_calls.get("so_data_base",0)
 need(0<=pooled<=n,"explicit pooled address-domain count")
 expected_calls=dict(before_calls)
 for name,delta in(("getw",n),("object_address",-n),("so_data_base",-pooled),("so_uget",-pooled)):
  expected_calls[name]=expected_calls.get(name,0)+delta
  need(expected_calls[name]>=0,"nonnegative exact call projection")
  if expected_calls[name]==0:del expected_calls[name]
 need(after_calls==expected_calls,"exact complete canonical-call refinement; no other calls omitted")
 need(candidate["steps"]==baseline["steps"]-20*n-pooled,"whole dynamic block accounting")
 need(candidate["reads"]==baseline["reads"]-7*n-pooled,"original unchanged primitive read accounting")
 for key in("request_reads","depth","stack","error_word"):need(candidate[key]==baseline[key],"all other runtime counters "+key)
 normalized=copy.deepcopy(semantic_records[1]);normalized["calls"]=semantic_records[0]["calls"];normalized["steps"]=semantic_records[0]["steps"]
 need(normalized==semantic_records[0],"only exact calls/steps diagnostics differ in complete fixture")
 previous_raw=zlib.decompress(raw["previous_proof"]);need(pin(previous_raw)==Q["previous_proof_decoded"],"complete historical original-line proof identity")
 previous=json.loads(previous_raw)["profile_fixture"]
 previous_memory=zlib.decompress(base64.b64decode(previous["whole_memory"]["data"],validate=True))
 need(pin(previous_memory)=={k:previous["whole_memory"][k]for k in("bytes","sha256")}and memories[0]==previous_memory,"full baseline Owner equals original recorded construct")
 need(semantic_records[0]==previous["record"]and strict_checks[0]==previous["strict_original_checks"],"complete baseline original39 and call/block records")
 need(fragments==previous["helper_projection"]and requests[0].hex()==previous["request_hex"],"original nested helper bodies and request bytes")
 identity=dict(**pin(plan_raw),whole_utf8=plan_raw.decode())
 need(identity==previous["original_plan"]and chosen[0].get("reference")==previous["original_reference"],"original selected case and reference identity")
 proof["construction_comparison"]=dict(original_plan=identity,original_reference=chosen[0].get("reference"),whole_original_input=Q["inputs"]["original_records"],helper_projection=fragments,observations=observations,full_intermediate_and_final_Owner_memory_equal=True,full_output_and_request_equal=True,all39_original_controls_equal=True,explicit_counter_refinement=dict(total_forwarded_calls=n,pooled_forwarded_calls=pooled,block_reduction=20*n+pooled,read_counter_reduction=7*n+pooled,call_deltas={k:after_calls.get(k,0)-before_calls.get(k,0)for k in sorted(set(before_calls)|set(after_calls))if after_calls.get(k,0)!=before_calls.get(k,0)},physical_byte_reads_unchanged_proven_by_full_HIA_model=True,unchanged_original_primitive_whitelist=True),original_record_comparison=dict(previous_proof=Q["inputs"]["previous_proof"],decoded=Q["previous_proof_decoded"],whole_memory_and_complete39_records_equal=True))
 R["construction_observation"]=dict(case_id=case["id"],construct_repetitions=2,one_fresh_run_per_source=True,original_checks_per_run=39,before_steps=baseline["steps"],after_steps=candidate["steps"],before_reads=baseline["reads"],after_reads=candidate["reads"],before_CPU_seconds=observations[0]["cpu_seconds"],after_CPU_seconds=observations[1]["cpu_seconds"],CPU_ratio=observations[0]["cpu_seconds"]/observations[1]["cpu_seconds"],complete_memory_equal=True,interpretation="One original construction per source with fresh VM and cold immutable lexical cache. Not full196 or native performance qualification.")
 R.update(status="PASS_THREE_GETTER_SOURCE_REFINEMENT_AND_ONE_CONSTRUCT_ONLY",model_ast=True,whole_control_inverse=True,original38_postimages_unchanged=True,original_controls=28,definition_controls=3,full_HIA_controls=558,component_structural_negatives=len(proof["component_structural_negatives"]),component_dynamic_negatives=len(proof["full_HIA_equivalence"]["mutation_controls"]),all_original_VM_primitive_names_and_definition_pins_unchanged=True,source_relationship=proof["source_relationship"]["combined38_plus3_runtime"])
except BaseException as e:R.update(status="FAIL_THREE_GETTER_SOURCE_REFINEMENT_AND_ONE_CONSTRUCT_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
finally:
 if M is not None:
  restore=M.__dict__.pop("_ACTIVE_LEXICAL_RESTORE",None)
  if restore is not None:
   try:restore();R["original_interpreter_restored"]=True
   except BaseException as e:R.update(status="FAIL_THREE_GETTER_SOURCE_REFINEMENT_AND_ONE_CONSTRUCT_ONLY",restoration_error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
  elif ctx is not None:R["original_interpreter_restored"]=ctx["C"].VM.call is original_call
 if lexical is not None:proof["terminal_lexical_cache"]=lexical["proof"]
 changed=[]
 for key,e in Q["inputs"].items():
  try:read(e["path"],e)
  except BaseException as e2:changed.append(dict(key=key,error=str(e2)))
 for key,e in Q["files"].items():
  try:read(e["path"],e)
  except BaseException as e2:changed.append(dict(control_file=key,error=str(e2)))
 for path,e in component_inputs.items():
  try:read(path,e)
  except BaseException as e2:changed.append(dict(unit_file=path,error=str(e2)))
 R["all_inputs_unchanged"]=not changed;R["changed_inputs"]=changed
 if changed:R["status"]="FAIL_THREE_GETTER_SOURCE_REFINEMENT_AND_ONE_CONSTRUCT_ONLY"
 proof["process_time_stages"]=stages;proof["complete64_physical_inputs"]=component_inputs
 R["elapsed_seconds"]=time.monotonic()-start;R["finished_time_ns"]=time.time_ns()
 R["resource_limits_actual"]=dict(cpu=list(resource.getrlimit(resource.RLIMIT_CPU)),address_space=list(resource.getrlimit(resource.RLIMIT_AS)),alarm_seconds_declared=60)
 rb=enc(proof);packed=zlib.compress(rb,6);need(zlib.decompress(packed)==rb,"whole proof inverse")
 R["proof"]=dict(file=write("COMPLETE_PROOF.json.zlib",packed),decoded=pin(rb))
 rp=write("REPORT.json",R)
 hp=write("HANDOFF.json",dict(status=R["status"],report=rp,proof=R["proof"],component_spec=Q["files"]["GETTER3_SPEC.json"],full_Owner_model_executed=False,source_gate_qualification=None,native_qualification=None))
 print(json.dumps(dict(status=R["status"],report=rp,handoff=hp,elapsed_seconds=R["elapsed_seconds"]),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"]=="PASS_THREE_GETTER_SOURCE_REFINEMENT_AND_ONE_CONSTRUCT_ONLY"else 1)
