"""Existing free-row tail unroll: exact ordered reads, traps and one paired original construction.
Original41 feature/getter and3 resource guard postimages, assertions and196 remain unchanged."""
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
def module(name,raw):
 m=types.ModuleType(name);m.__file__=name+".py";exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"exact original Python mode")
need(len(sys.argv)==3,"request and SHA256")
qraw=read(sys.argv[1]);need(pin(qraw)["sha256"]==sys.argv[2],"whole request")
Q=json.loads(qraw);need(Q["schema"]=="r47.owner-free-tail.boundary-and-construct.v1"and Q["host"]=="desktop"and Q["case_id"]==1002,"fixed scope")
out=Path(Q["output"]);need(out.is_absolute()and not out.exists(),"fresh output");out.mkdir()
def write(name,b):
 b=b if isinstance(b,bytes)else enc(b);p=out/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"whole artifact");return dict(path=str(p),**pin(b))
started=time.monotonic();cpu_start=time.process_time();stages=[];raw={};unit_inputs={};M=None;ctx=None;lexical=None
def stage(name,detail=None):
 row=dict(stage=name,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu_start,detail=detail);stages.append(row)
 print("FREE_TAIL_STAGE="+json.dumps(row,sort_keys=True),flush=True)
R=dict(schema="r47.owner-free-tail.actual.v1",status="STARTING",host="desktop",pid=os.getpid(),python=sys.executable,python_version=sys.version,request=dict(path=sys.argv[1],**pin(qraw)),inputs=Q["inputs"],limits=Q["limits"],started_time_ns=time.time_ns(),full196_executed=False,numerical_rerun=False,SOURCE_executed=False,compiler_executed=False,native_executed=False,qualification=None)
proof=dict(schema="r47.owner-free-tail.complete-proof.v1",scope=Q["scope"])
try:
 raw={k:read(e["path"],e)for k,e in Q["inputs"].items()};stage("complete-inputs-read")
 for key in("transform","verify","full_hia_model","structure","model"):
  ast.parse(raw[key],filename=key);compile(raw[key],key,"exec")
 S=json.loads(raw["tail_spec"]);guards=json.loads(raw["guard_spec"]);S41=json.loads(raw["specification"]);S3=json.loads(raw["forwarder_spec"]);projection=copy.deepcopy(S41)
 need(set(guards["functions"]).isdisjoint(S["functions"])and guards["dependencies"]==S["dependencies"],"disjoint frozen refinements and exact shared dependencies")
 S4=dict(schema="r47.owner-three-guards-and-free-tail.composed.v1",parent_index=guards["parent_index"],parent_41_runtime=guards["parent_41_runtime"],functions={**copy.deepcopy(guards["functions"]),**copy.deepcopy(S["functions"])},dependencies=copy.deepcopy(guards["dependencies"]),original_units={"tools/current_runtime/source/units/scan3920v1_00.hepta":guards["original_unit"],S["original_unit"]["path"]:S["original_unit"]},components=dict(three_guards=pin(raw["guard_spec"]),free_tail=pin(raw["tail_spec"])),preserved_feature_bodies=41,expected_static_deltas=dict(functions=0,blocks=-10,instructions=22,imports=0,exports=0,ABI_changes=0,external_call_sites=5),scope="Four exact refinements over ef9b and both orders with the original41 aggregate. Original three-guard specification remains byte-identical separately. No physical45 SOURCE, complete196 or native qualification.")
 proof["four_function_source_specification"]=S4
 for name,e in S3["functions"].items():
  row=projection["functions"].pop(name);need(row["before"]["text"]==e["before"]["whole_utf8"]and row["after"]["text"]==e["after"]["whole_utf8"],"exact original three getter endpoints")
 del projection["equivalent_read_component"]
 need((json.dumps(projection,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()==raw["feature_specification38"],"complete inverse to original38 including two clients")
 T=module("_guard_transform",raw["transform"]);V=module("_guard_independent_verify",raw["verify"])
 G=module("_guard_full_original_HIA_model",raw["full_hia_model"]);L=module("_guard_structure",raw["structure"])
 B=module("_guard_unchanged_builder",raw["builder"])
 proof["symbolic_relation"]=V.verify(S);proof["symbolic_negative_controls"]=proof["symbolic_relation"]["negative_controls"]
 need(len(proof["symbolic_negative_controls"])==6,"all six relation mutations")
 stage("complete-symbolic-relation",dict(assignments=64,trap_prefixes=6,negative_controls=6))
 I=json.loads(raw["parent_index"]);P=json.loads(raw["physical_map"])["files"]
 need(B.LIMITS==I["limits"],"all14 original hard limits")
 for group in("source82","client14","canonical_client14"):
  need(set(P[group])==set(I[group]),"all110 exact physical-map domains")
  for path,e in P[group].items():need({k:e[k]for k in("bytes","sha256")}=={k:I[group][path][k]for k in("bytes","sha256")},"only physical locator projection")
 units={}
 for path,e in P["source82"].items():
  if path.startswith("tools/current_runtime/source/units/")and path.endswith(".hepta"):
   units[path]=read(e["path"],e);unit_inputs[e["path"]]=e
 proof["source_relation"],combined=L.verify(B,T,S4,S41,raw["runtime"],units,json.loads(raw["manifest"]),Path(Q["inputs"]["runtime"]["path"]).parent)
 stage("complete64-and-both-aggregate-orders",dict(definitions=4459,feature_bodies_preserved=41,guard_bodies_preserved=3,free_tail_bodies=1))
 previous_raw=zlib.decompress(raw["previous_complete_proof"]);need(pin(previous_raw)==Q["previous_decoded"],"whole previous complete proof")
 previous_all=json.loads(previous_raw);previous=previous_all["construction_comparison"]
 selected=[x for x in previous["observations"]if x["variant"]==Q["previous_observation"]];need(len(selected)==1,"one fixed complete41 observation")
 prior=selected[0];fixture=base64.b64decode(prior["whole_memory"]["data"],validate=True);fixture=zlib.decompress(fixture)
 need(pin(fixture)=={k:prior["whole_memory"][k]for k in("bytes","sha256")},"full actual modeled Owner fixture")
 proof["full_HIA_equivalence"]=G.verify(S,raw["vm"],fixture)
 stage("complete-full-HIA-read-boundaries",dict(controls=len(proof["full_HIA_equivalence"]["controls"]),negative_controls=5))
 history=previous_all["historical_lexer_boundary_binding"]
 need(len(history["original_controls"])==28 and len(history["definition_controls"])==3,"full original28+3 evidence retained")
 proof["historical_lexer_boundary_binding"]=dict(previous_complete_proof=Q["inputs"]["previous_complete_proof"],decoded=Q["previous_decoded"],original_controls=history["original_controls"],definition_controls=history["definition_controls"],scope="Unchanged original lexical implementation and complete historical28+3 evidence; not rerun here.")
 M=module("_unchanged_original41_line_model",raw["model"])
 ctx=M.factory(raw["runtime"],raw["specification"],raw["owner_model"],raw["vm"],raw["snapshot"],raw["wire"])
 original=dict(ctx["new"])
 for n,e in guards["functions"].items():
  need(original[n]==e["before"]["whole_utf8"],"exact frozen guard before");original[n]=e["after"]["whole_utf8"]
 runtime41=L.apply_features(T,raw["runtime"],S41["functions"]);runtime44,_=T.apply_container(runtime41,guards)
 need(pin(runtime44)==S["logical_parent_44_runtime"],"exact original44 logical runtime")
 need(original=={n:body.decode()for n,(_,_,body)in T.index(runtime44).items()},"complete baseline44 dictionary")
 need(set(original)==set(combined)and {n for n in original if original[n]!=combined[n]}==set(S["functions"]),"only one complete executed audit body changes")
 need(all(original[n]==e["after"]["text"]and combined[n]==original[n]for n,e in S41["functions"].items()),"all original41 complete feature bodies preserved")
 need(set(ctx["C"].PRIMITIVES)=={"dptr","getw","so_uget"},"unchanged original primitive whitelist")
 for name,e in S["dependencies"].items():need(original[name]==combined[name]==e["whole_utf8"],"whole original callee dependencies")
 need(all(original[n]==combined[n]==e["after"]["whole_utf8"]for n,e in guards["functions"].items()),"all three frozen guard postimages preserved")
 records=json.loads(raw["original_records"]);need(len(records["rows"])==196,"original196 whole population")
 chosen=[r for r in records["rows"]if json.loads(r["plan"]["whole_utf8"])["id"]==Q["case_id"]];need(len(chosen)==1,"one exact original member")
 case=json.loads(chosen[0]["plan"]["whole_utf8"])
 need(case["source"]=="complex64"and len(case["base_shape"])==5 and math.prod(case["base_shape"])==6,"fixed original construct")
 identity=dict(whole_utf8=chosen[0]["plan"]["whole_utf8"],**pin(chosen[0]["plan"]["whole_utf8"].encode()))
 need(identity==previous["original_plan"]and chosen[0].get("reference")==previous["original_reference"],"whole original case and reference unchanged")
 source=raw["model"].decode();source_lines=source.splitlines(keepends=True);tree=ast.parse(source)
 parent=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="_verify_with_lexical_cache");fragments={}
 for name in("check","call","readonly","dense","geometry","construct"):
  matches=[n for n in parent.body if isinstance(n,ast.FunctionDef)and n.name==name];need(len(matches)==1,"one original helper");node=matches[0]
  whole="".join(source_lines[node.lineno-1:node.end_lineno]);dedented=textwrap.dedent(whole)
  need("".join(" "+line if line.strip()else line for line in dedented.splitlines(keepends=True))==whole,"indentation-only projection")
  fragments[name]=dict(whole_before_utf8=whole,whole_extracted_utf8=dedented,before=pin(whole.encode()),after=pin(dedented.encode()),only_indentation_changed=True)
 need(fragments==previous["helper_projection"],"all six full original nested helpers")
 stage("same-original-construct-ready")
 observations=[];memories=[];phase_states=[];outputs=[];requests=[]
 for label,functions in(("original44",original),("original44_plus_free_tail_unroll",combined)):
  lexical=M.install_lexical_cache(ctx)
  ns=dict(M.__dict__);ns.update(VM=ctx["VM"],new=functions,raw=ctx["raw"],dtype={"complex64":7,"complex128":8},all_calls=collections.Counter(),results=[],fixtures=[],model_started=time.monotonic(),lexical=lexical)
  for name,e in fragments.items():exec(compile(e["whole_extracted_utf8"],"original-nested-"+name+".py","exec"),ns)
  stage("original-construction-start",dict(variant=label,case_id=case["id"],view_kind=Q["view_kind"]))
  wall=time.monotonic();cpu=time.process_time()
  try:
   v,record,root_state,named_state=ns["construct"](case,Q["view_kind"])
   elapsed=time.monotonic()-wall;used=time.process_time()-cpu
   need(v.depth==0 and not v.stack and v.physical(0)==0,"full original stack and error state")
   need(len(ns["results"])==39 and all(x["actual"]==x["expected"]for x in ns["results"]),"all original39 expectations")
   state=dict(calls=dict(v.calls),steps=v.steps,reads=v.reads,request_reads=list(v.request_reads),depth=v.depth,stack=list(v.stack),error_word=v.physical(0))
   memory=bytes(v.memory);output=bytes(v.output);request=v.request_body
   observations.append(dict(variant=label,record=record,strict_original_checks=ns["results"],counters=state,elapsed_seconds=elapsed,cpu_seconds=used,whole_memory=dict(**pin(memory),encoding="zlib-base64",data=base64.b64encode(zlib.compress(memory,6)).decode()),whole_output=dict(**pin(output),encoding="hex",data=output.hex()),request_hex=request.hex(),root_state=pin(root_state),named_state=pin(named_state),fresh_VM_and_memory=True,cold_immutable_lexical_cache=True))
   memories.append(memory);outputs.append(output);requests.append(request);phase_states.append((root_state,named_state))
   stage("original-construction-end",dict(variant=label,controls=39,steps=v.steps,reads=v.reads,cpu_seconds=used))
  finally:
   restore=M.__dict__.pop("_ACTIVE_LEXICAL_RESTORE",None)
   if restore is not None:restore()
   if observations and observations[-1]["variant"]==label:observations[-1]["lexical_cache"]=lexical["proof"]
   lexical=None
 baseline,candidate=observations
 need(memories[0]==memories[1]==fixture and outputs[0]==outputs[1]and requests[0]==requests[1]and phase_states[0]==phase_states[1],"all full intermediate/final Owner, output and request identical")
 need(baseline["strict_original_checks"]==candidate["strict_original_checks"]==prior["strict_original_checks"],"every complete original39 assertion record")
 need(baseline["record"]==prior["record"]and baseline["counters"]==prior["counters"],"whole baseline diagnostics match original actual41")
 need(baseline["whole_output"]==prior["whole_output"]and baseline["request_hex"]==prior["request_hex"]and baseline["root_state"]==prior["root_state"]and baseline["named_state"]==prior["named_state"],"full baseline all recorded states")
 old=baseline["counters"];new=candidate["counters"]
 need(old["calls"]==new["calls"],"all original dynamic HIA calls exactly retained")
 need(old["calls"]["so_audit_records"]==3,"exact three complete audit calls")
 free_census=[]
 for label,mem in zip(("root","named","copy"),(*phase_states[0],memories[0])):
  def word(at):need(0<=at<=len(mem)-8,"complete actual Owner census word");return int.from_bytes(mem[at:at+8],"little")
  slots=word(139264+16);free=[]
  for kind in range(1,9):
   for index in range(1,slots+1):
    at=139264+128+((kind-1)*slots+index-1)*64;generation=word(at);live=word(at+8)
    need(generation<=4294967295 and live in(0,1),"actual complete row flags")
    if live==0:need(all(word(at+off)==0 for off in range(16,64,8)),"every actual free-row tail zero");free.append([kind,index])
  free_census.append(dict(phase=label,memory=pin(mem),slots=slots,complete_free_rows=free,count=len(free)))
 reduction=14*sum(x["count"]for x in free_census)
 need(old["steps"]==281359 and new["steps"]==old["steps"]-reduction,"exact complete dynamic reduction from three actual whole snapshots")
 for key in("reads","request_reads","depth","stack","error_word"):need(old[key]==new[key],"all other dynamic counters unchanged "+key)
 normalized=copy.deepcopy(candidate["record"]);normalized["steps"]=baseline["record"]["steps"]
 need(normalized==baseline["record"],"only exact step diagnostic differs in entire fixture")
 proof["construction_comparison"]=dict(original_plan=identity,original_reference=chosen[0].get("reference"),whole_original_input=Q["inputs"]["original_records"],helper_projection=fragments,observations=observations,all39_original_controls_equal=True,full_intermediate_and_final_Owner_equal=True,full_output_and_request_equal=True,exact_block_refinement=dict(per_successful_free_row=14,complete_original_Owner_census=free_census,reduction=reduction,before=old["steps"],after=new["steps"],all_dynamic_calls_and_reads_unchanged=True),original_record_comparison=dict(complete_proof=Q["inputs"]["previous_complete_proof"],decoded=Q["previous_decoded"],all_baseline_records_equal=True))
 R["construction_observation"]=dict(case_id=case["id"],one_fresh_run_per_source=True,controls_each=39,before_blocks=old["steps"],after_blocks=new["steps"],unchanged_reads=old["reads"],unchanged_all_calls=True,before_CPU_seconds=baseline["cpu_seconds"],after_CPU_seconds=candidate["cpu_seconds"],CPU_ratio=baseline["cpu_seconds"]/candidate["cpu_seconds"],interpretation="One original construction per source, fresh buffers and cold immutable lexical caches. Not full196/native performance.")
 R.update(status="PASS_FREE_TAIL_RELATION_AND_ONE_ORIGINAL_CONSTRUCT_ONLY",symbolic_assignments=64,symbolic_trap_prefixes=6,symbolic_negative_controls=6,full_HIA_controls=len(proof["full_HIA_equivalence"]["controls"]),dynamic_negative_controls=5,all41_postimages_preserved=True,all3_guard_postimages_preserved=True,original_primitive_whitelist_unchanged=True,full_source_relation=proof["source_relation"]["combined45_runtime"])
except BaseException as e:
 R.update(status="FAIL_FREE_TAIL_RELATION_AND_ONE_ORIGINAL_CONSTRUCT_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
finally:
 if M is not None:
  restore=M.__dict__.pop("_ACTIVE_LEXICAL_RESTORE",None)
  if restore is not None:
   try:restore();R["original_interpreter_restored"]=True
   except BaseException as e:R.update(status="FAIL_FREE_TAIL_RELATION_AND_ONE_ORIGINAL_CONSTRUCT_ONLY",restoration_error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
  elif ctx is not None:R["original_interpreter_restored"]=True
 if lexical is not None:proof["terminal_lexical_binding"]=lexical["proof"]
 changed=[]
 for key,e in Q["inputs"].items():
  try:read(e["path"],e)
  except BaseException as e2:changed.append(dict(input=key,error=str(e2)))
 for path,e in unit_inputs.items():
  try:read(path,e)
  except BaseException as e2:changed.append(dict(unit=path,error=str(e2)))
 R["all_inputs_unchanged"]=not changed;R["changed_inputs"]=changed
 if changed:R["status"]="FAIL_FREE_TAIL_RELATION_AND_ONE_ORIGINAL_CONSTRUCT_ONLY"
 R["elapsed_seconds"]=time.monotonic()-started;R["CPU_seconds"]=time.process_time()-cpu_start;R["finished_time_ns"]=time.time_ns();R["stages"]=stages
 R["resource_limits_actual"]=dict(cpu=list(resource.getrlimit(resource.RLIMIT_CPU)),address_space=list(resource.getrlimit(resource.RLIMIT_AS)),alarm_seconds_declared=60)
 proof["complete64_physical_inputs"]=unit_inputs;proof["stages"]=stages
 rb=enc(proof);packed=zlib.compress(rb,6);need(zlib.decompress(packed)==rb,"whole proof compressed inverse")
 R["proof"]=dict(file=write("COMPLETE_PROOF.json.zlib",packed),decoded=pin(rb))
 rp=write("REPORT.json",R);hp=write("HANDOFF.json",dict(schema="r47.owner-free-tail.handoff.v1",status=R["status"],report=rp,proof=R["proof"],component_spec=Q["inputs"]["tail_spec"],qualification=None))
 print("FREE_TAIL_FINAL="+json.dumps(dict(status=R["status"],report=rp,handoff=hp),sort_keys=True),flush=True)
sys.exit(0 if R["status"]=="PASS_FREE_TAIL_RELATION_AND_ONE_ORIGINAL_CONSTRUCT_ONLY"else 1)
