"""Exact physical32+FP8 model binding. No HIA, SOURCE, compiler, or native execution."""
import ast,copy,hashlib,json,os,resource,signal,stat,sys,time,traceback,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def compact(v):return json.dumps(v,separators=(",",":"),ensure_ascii=False,allow_nan=False)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated flags")
Q=json.loads(sys.argv[1]);D=Path(Q["output"]);D.mkdir(exist_ok=False);seen={};began=time.time_ns();cpu=time.process_time_ns();phases=[]
def read(p,e):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute ordinary input")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular input")
  with os.fdopen(fd,"rb",closefd=False)as f:raw=f.read()
  z=os.fstat(fd);keys=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")
  need(all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in keys),"stable complete input")
 finally:os.close(fd)
 need(pin(raw)==ident(e),"whole input identity "+str(p));item=dict(**pin(raw),physical={k:getattr(z,k)for k in keys})
 need(str(p)not in seen or seen[str(p)]==item,"input unchanged");seen[str(p)]=item;return raw
def put(n,raw):
 p=D/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==raw,"whole output readback");return dict(path=str(p),**pin(raw))
def module(n,raw):
 m=types.ModuleType(n);m.__file__=n+".py";exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
def phase(n):
 phases.append(dict(name=n,cpu_ns=time.process_time_ns()-cpu,elapsed_ns=time.time_ns()-began));print(json.dumps(phases[-1],sort_keys=True),flush=True)
def exact_json_edits(before,changes,style):
 original=json.loads(before);value=before;events=[]
 for key,after in changes:
  old=original[key]
  if style=="compact":a=('"'+key+'":'+compact(old)).encode();b=('"'+key+'":'+compact(after)).encode()
  else:
   need(type(old)is str and type(after)is str,"original string locator")
   a=('  "'+key+'": '+json.dumps(old)+',\n').encode();b=('  "'+key+'": '+json.dumps(after)+',\n').encode()
  need(value.count(a)==1 and a!=b,"unique input field "+key);value=value.replace(a,b,1)
  events.append(dict(field=key,before=a.decode(),after=b.decode(),old_value=old,new_value=after))
 expected=copy.deepcopy(original)
 for key,after in changes:expected[key]=after
 need(json.loads(value)==expected,"only declared fields changed");inverse=value
 for e in reversed(events):
  a=e["after"].encode();b=e["before"].encode();need(inverse.count(a)==1,"unique input inverse");inverse=inverse.replace(a,b,1)
 need(inverse==before,"complete original declaration inverse")
 return value,dict(before=pin(before),after=pin(value),whole_before_utf8=before.decode(),whole_after_utf8=value.decode(),exact_edits=events)
CP=put("PREPARE_MODELS.py",sys.orig_argv[sys.orig_argv.index("-c")+1].encode());QP=put("INPUTS.json",sys.argv[1].encode())
try:
 ir=read(Q["physical_index"]["path"],Q["physical_index"]);I=json.loads(ir)
 need(pin(ir)==dict(bytes=38349,sha256="2a148553d4d925146e56cccc91a7ca5412483406753d17883c23fc85269cbf0f"),"new physical index")
 need(I["schema"]=="r47.getw32-fp8.physical-structural-index.v1"and I["actual_structure"]is True and all(I[k]is None for k in("actual_source","actual_model","actual_cold","actual_native")),"structure-only input")
 component=Path(Q["component"]);fixed={};cr=read(component/"COMPOSE.py",Q["compose"]);C=module("UNCHANGED_EXACT_COMPOSE",cr)
 for name,e in C.CONTROL_PINS.items():fixed[name]=read(component/"controls"/name,e)
 PI=json.loads(fixed["GETW32_EF9B_INDEX.original.json"]);need(ident(I["parent_index"])==C.PARENT and len(I["limits"])==14,"parent and original14")
 groups={};parent={}
 for name,folder,count in(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14)):
  need(len(I[name])==len(PI[name])==count and set(I[name])==set(PI[name]),"all logical members");groups[name]={};parent[name]={}
  for logical,e in I[name].items():
   p=Path(logical);need(not p.is_absolute()and all(x not in("..","",".")for x in p.parts),"safe logical path")
   actual=Path(Q["physical_candidate"])/folder/logical;need(str(actual)==e["path"],"exact physical locator")
   groups[name][logical]=read(actual,e);parent[name][logical]=read(Path(Q["parent_candidate"])/folder/logical,PI[name][logical])
 SR=json.loads(read(Q["structure_report"]["path"],Q["structure_report"]))
 need(SR["status"]=="PASS_EXACT_110_COMPOSITION_STRUCTURE_ONLY"and SR["resource"]==dict(memory_max_bytes=2147483648,timeout_seconds=180)and SR["structural_index"]==Q["physical_index"],"actual structure binding")
 composition=json.loads(read(Q["composition"]["path"],Q["composition"]))
 need(composition["before_files"]==C.describe(parent)and composition["after_files"]==C.describe(groups),"full110 composition endpoints")
 need(composition["both_complete110_orders_equal"]and composition["both_complete110_inverses_equal_parent"],"both original orders and inverses")
 receipt=json.loads(read(Q["structure_receipt"]["path"],Q["structure_receipt"]))
 need(receipt["exit_code"]==0 and receipt["error"]is None and receipt["output_complete"]and not receipt["supervisor_timeout"]and receipt["observation_check"],"actual structural success")
 need(receipt["timeout_seconds"]==180 and receipt["memory_max_bytes"]==2147483648,"original structural resource")
 for k in("request","launch","observed_cgroup","unit_before","unit_after","stdout","stderr"):read(receipt[k]["path"],receipt[k])
 phase("all110_physical_and_parent")
 M=module("UNCHANGED_ORIGINAL_BUILDER",parent["source82"][C.BP]);need(pin(parent["source82"][C.BP])==C.BUILDER and I["limits"]==M.LIMITS,"original builder and all14")
 T25=module("UNCHANGED_25_TRANSFORM",fixed["GETW25_TRANSFORM.py"]);S25=T25.validate_spec(fixed["GETW25_SPEC.json"])
 T7=module("UNCHANGED_7_TRANSFORM",fixed["GETW7_TRANSFORM.py"]);S7=T7.validate_spec(fixed["GETW7_SPEC.json"])
 T=module("UNCHANGED_FP8_TRANSFORM",fixed["FP8_TRANSFORM.py"]);S=json.loads(fixed["FP8_SPEC.json"]);T.verify(S)
 parent_parsed=M.parse_source(parent["source82"][C.RP]);physical_parsed=M.parse_source(groups["source82"][C.RP])
 fp8_runtime=T.transform_container(parent["source82"][C.RP],S,[e["name"]for e in S["functions"]],add_helper=True)
 need(pin(fp8_runtime)==composition["fp8_corner"]["source82"][C.RP],"independent full FP8 runtime corner")
 c=dict(M=M,T25=T25,T7=T7,S25=S25,S7=S7,S=S,after=groups,fp8={"source82":{C.RP:fp8_runtime}},getw={"donor_parsed":parent_parsed},physical_parsed=physical_parsed,getter_names=set(S25["functions"])|set(S7["functions"]))
 semantic,relation=C.model_view(c,fixed,groups["source82"][C.RP])
 pr=Q["original_projection"];zraw=read(pr["compressed"]["path"],pr["compressed"]);z=zlib.decompressobj();zbytes=z.decompress(zraw,pr["decoded"]["bytes"]+1)+z.flush()
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(zbytes)==pr["decoded"]and enc(relation)==zbytes,"whole original32 relation reproduced")
 negatives=C.projection_negative_controls(c,fixed)
 need(enc(negatives)==read(Q["projection_negatives"]["path"],Q["projection_negatives"]),"all four original projection rejections")
 sem=M.parse_source(semantic);defs=dict(parent_parsed["definitions"])
 for e in S["functions"]:defs[e["name"]]=T.transform_function(defs[e["name"]],S,e["name"])
 for e in S["new_functions"]:need(e["name"]not in defs,"fresh helper");defs[e["name"]]=e["whole_after"].encode()
 need(defs==sem["definitions"],"all4460 V10 reconstructed functions equal physical projection")
 unchanged=[]
 for name,body in physical_parsed["definitions"].items():
  if name not in c["getter_names"]:
   need(body==sem["definitions"][name]and physical_parsed["calls"][name]==sem["calls"][name],"all4428 ordinary bodies/calls")
   unchanged.append(dict(name=name,pin=pin(body),call_count=len(physical_parsed["calls"][name])))
 need(len(unchanged)==4428 and len(c["getter_names"])==32,"complete model population");support=[]
 for logical in parent["source82"]:
  if logical.endswith(("/owners.hepta","/rng03.hepta")):
   need(groups["source82"][logical]==parent["source82"][logical],"support full bytes unchanged");support.append(dict(logical=logical,pin=pin(groups["source82"][logical])))
 need(len(support)==2,"both support units");phase("exact32_projection_and_all4460_functions")
 semantic_pin=put("getter7-reference/candidate/source82/"+C.RP,semantic)
 index_pin=put("getter7-reference/MODEL_REFERENCE_INDEX.json",enc(dict(schema="r47.getw32-fp8.getter7-model-reference-index.v1",physical_index=Q["physical_index"],source82={C.RP:semantic_pin},purpose="Only a reference runtime for the unchanged seven-body model. Not physical SOURCE or compiler input.",source_gate_qualification=None,native_qualification=None)))
 model_rows={}
 for name,row in Q["model_controls"].items():
  raw=read(row["path"],row);need(name.endswith(".py"),"exact model code");compile(raw,row["path"],"exec");model_rows[name]=raw
 need(pin(model_rows["GETTER7_MODEL.original.py"])==dict(bytes=12271,sha256="d33a7e109ae1c228b30ea047fdbbf46b46793801decd9d33e01491a7608f0b4e"),"unchanged seven model")
 need(pin(model_rows["FP8_RUN_MODEL.original.py"])==dict(bytes=14160,sha256="2e5fce8f6f88e3bbc7f4efc0b74df66ac618102ccf02a32c0e7552777870641c"),"unchanged V10 driver")
 need(pin(model_rows["OBSERVE_FP8.original.py"])==dict(bytes=4421,sha256="34ea15897b15e1de123b255cbd17916368ec61a6a7df222f26fa55047d763898"),"unchanged V10 observer")
 X=json.loads(read(Q["getter_observer_inverse"]["path"],Q["getter_observer_inverse"]))
 need(X["whole_before"].encode()==model_rows["OBSERVE_FP8.original.py"]and X["whole_after"].encode()==model_rows["OBSERVE_GETTER7.py"],"observer endpoints");v=X["whole_before"]
 for e in X["exact_edits"]:need(v.count(e["before"])==1,"unique observer edit");v=v.replace(e["before"],e["after"],1)
 need(v==X["whole_after"],"observer complete forward")
 for e in reversed(X["exact_edits"]):need(v.count(e["after"])==1,"unique observer inverse");v=v.replace(e["after"],e["before"],1)
 need(v==X["whole_before"],"observer complete inverse")
 getter_original=read(Q["getter_original_inputs"]["path"],Q["getter_original_inputs"]);g=json.loads(getter_original)
 need(compact(g).encode()==getter_original,"original compact declaration")
 need(g["original_vm"]["whole_utf8"].encode()==fixed["SOURCE_MODEL.original.py"],"full original VM unchanged")
 need(ident(g["spec"])==pin(fixed["GETW7_SPEC.json"]),"exact seven spec");read(g["spec"]["path"],g["spec"]);read(g["owner_inverse"]["transport"]["path"],g["owner_inverse"]["transport"])
 getter_raw,getter_inverse=exact_json_edits(getter_original,[("root",Q["getter_output"]),("basis",str(D/"getter7-reference")),("index",index_pin)],"compact");put("GETTER7_INPUTS.json",getter_raw)
 fp8_original=read(Q["fp8_original_inputs"]["path"],Q["fp8_original_inputs"]);f=json.loads(fp8_original);need(enc(f)==fp8_original,"original V10 canonical declaration")
 need(ident(f["source_index"])==C.PARENT and ident(f["runtime"])==pin(parent["source82"][C.RP])and ident(f["source_spec"])==pin(fixed["FP8_SPEC.json"]),"V10 exact full parent/source")
 for name in("transform","vm","lexical_cache","transaction","model","primitive_projection_original","primitive_projection","instruction_plan"):
  row=f[name];raw=read(row["path"],row)if"path"in row else row["whole_utf8"].encode();need(pin(raw)==(ident(row)if"path"in row else row["pin"]),"unchanged full model module "+name)
 need(f["primitive_projection"]["whole_utf8"].encode()==fixed["NAMESPACE_PRIMITIVES_V8.original.py"],"entire original P8 code and table")
 for name in("builder","source_index","runtime","references","source_spec","instruction_plan_original","instruction_plan_spec","primitive_projection_inverse","single_guard_diagnostic"):read(f[name]["path"],f[name])
 for row in f["instruction_plan_control_inverses"]:read(row["path"],row)
 read(f["constructor_proof"]["compressed"]["path"],f["constructor_proof"]["compressed"])
 fp8_raw,fp8_inverse=exact_json_edits(fp8_original,[("output",Q["fp8_output"])],"canonical");put("FP8_INPUTS.json",fp8_raw)
 launches={}
 for key,controller,decl,limits,out in(("getter7","GETTER7_MODEL.original.py",getter_raw,dict(cpu_seconds=20,address_space_limit_bytes=536870912,alarm_seconds=60),Q["getter_output"]),("fp8","FP8_RUN_MODEL.original.py",fp8_raw,dict(cpu_seconds=30,address_space_limit_bytes=1073741824,alarm_seconds=90),Q["fp8_output"])):
  code=model_rows[controller].decode();args=["-I","-S","-B","-c",code,decl.decode()]
  if key=="getter7":args.append(code)
  L=dict(schema="r47."+("getw7"if key=="getter7"else"fp8")+".exact-model-child-launch.v1",executable="/usr/bin/python3",args=args,cwd="/home/qian-qi/HeptaTorch-work",env={},controller=pin(model_rows[controller]),model_inputs=pin(decl),child_limits=limits,child_output=out)
  launches[key]=put(key.upper()+"_LAUNCH.json",enc(L))
 requests={}
 for key,out in(("getter7",Q["getter_observer_output"]),("fp8",Q["fp8_observer_output"])):requests[key]=put(key.upper()+"_OBSERVER_INPUTS.json",enc(dict(launch=launches[key],output=out)))
 input_inverse=put("COMPLETE_INPUT_DECLARATION_INVERSES.json",enc(dict(schema="r47.getw32-fp8.bound-model-input-inverses.v1",getter7=getter_inverse,fp8=fp8_inverse,original_models_unchanged=True,original_budgets_unchanged=True)));phase("original_inputs_and_launches_frozen")
 for path,e in list(seen.items()):read(path,e)
 bound=dict(schema="r47.getw32-fp8.full-physical-model-binding.v1",physical_index=Q["physical_index"],physical_runtime=pin(groups["source82"][C.RP]),parent_index=I["parent_index"],all110_physical_files=C.describe(groups),all110_parent_files=C.describe(parent),composition_source=Q["composition"],structural_report=Q["structure_report"],structural_receipt=Q["structure_receipt"],projection=relation,all4428_ordinary_function_bindings=unchanged,support=support,all4460_V10_reconstructed_functions_equal=True,original_P8_code_and_36_entries_unchanged=True,model_reference_index=index_pin,model_reference_runtime=semantic_pin,reference_index_is_not_physical_SOURCE=True,input_declaration_inverse=input_inverse,launches=launches,observer_inputs=requests,model_controls=Q["model_controls"],complete_control_inputs=seen,model_execution_pending=True,source_gate_executed=False,compiler_executed=False,native_executed=False)
 binding=put("MODEL_BINDING.json",enc(bound))
 R=dict(schema="r47.getw32-fp8.model-binding-preparation.v1",status="PASS_EXACT_PHYSICAL_MODEL_BINDING_ONLY",controller=CP,inputs=QP,physical_index=Q["physical_index"],binding=binding,launches=launches,observer_inputs=requests,original_getter7_population=dict(functions=7,controls=1302,mutations=8),original_FP8_population=dict(original_cases=4,original_repeat_steps=8,negative_controls=130,helper_mutations=4,rollback_states=32,rollback_mutations=6),model_executed=False,source_gate_executed=False,compiler_executed=False,native_executed=False,started_ns=began,finished_ns=time.time_ns(),cpu_ns=time.process_time_ns()-cpu,phases=phases,limits=dict(cpu_seconds=30,address_space_bytes=2147483648,alarm_seconds=90))
 rp=put("REPORT.json",enc(R));print(json.dumps(dict(status=R["status"],report=rp,binding=binding,launches=launches,observer_inputs=requests),sort_keys=True),flush=True)
except BaseException as e:
 put("FAILURE.json",enc(dict(schema="r47.getw32-fp8.model-binding-preparation-failure.v1",type=type(e).__name__,message=str(e),traceback=traceback.format_exc(),phases=phases,started_ns=began,finished_ns=time.time_ns(),cpu_ns=time.process_time_ns()-cpu,inputs=seen,model_executed=False,source_gate_executed=False,compiler_executed=False,native_executed=False)));raise
