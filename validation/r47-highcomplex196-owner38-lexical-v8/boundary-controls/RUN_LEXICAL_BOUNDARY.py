"""Small desktop lexer AST and boundary checks; no full Owner/SOURCE/native execution."""
import ast,copy,hashlib,json,os,resource,signal,stat,sys,time,traceback,types,zlib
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
qraw=read(A/"LEXICAL_BOUNDARY_INPUTS.json",dict(bytes=514423,sha256="3383ac3e985534b889d863b9d143f590cda4b60f4ce63ea71733df70419c7382"));Q=json.loads(qraw)
need(Q["schema"]=="r47.highcomplex196.desktop-lexical-boundary-preparation.v1"and Q["host"]=="desktop","explicit desktop task")
out=Path(Q["output"]);need(out==A/"lexical-boundary-v1"and not out.exists(),"fresh output");out.mkdir()
def write(name,b):
 b=b if isinstance(b,bytes)else enc(b);p=out/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"complete new artifact");return dict(path=str(p),**pin(b))
start=time.monotonic();M=None;ctx=None;lexical=None
R=dict(schema="r47.highcomplex196.desktop-lexical-boundary-actual.v1",host="desktop",status="STARTING",pid=os.getpid(),python=sys.executable,python_version=sys.version,started_time_ns=time.time_ns(),limits=Q["limits"],request=dict(path=str(A/"LEXICAL_BOUNDARY_INPUTS.json"),**pin(qraw)),inputs=Q["inputs"],full_Owner_model_executed=False,numerical_rerun=False,SOURCE_executed=False,compiler_executed=False,native_executed=False,Torch_executed=False,original196_qualification=None)
proof=dict(schema="r47.highcomplex196.desktop-lexical-boundary-proof.v1",controls=[],definition_pin_controls=[],scope="Original interpreter versus immutable lexer cache over fixed Owner bytes and explicit malformed parser controls. Not full Owner qualification.")
try:
 raw={k:read(e["path"],e)for k,e in Q["inputs"].items()}
 oldS=json.loads(raw["specification36"]);S=copy.deepcopy(oldS);O=Q["specification_overlay"]
 need(pin(raw["specification36"])==O["before"]and len(oldS["functions"])==36,"complete original36")
 for name,row in O["new_functions"].items():need(name not in S["functions"],"new lifetime function");S["functions"][name]=row
 S["scope"]=O["scope"];S["release_lifecycle_correction"]=O["release_lifecycle_correction"];S["private_graph_lifecycle_correction"]=O["private_graph_lifecycle_correction"]
 spec=(json.dumps(S,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode();need(pin(spec)==O["after"]and len(S["functions"])==38,"exact whole38")
 restored=copy.deepcopy(S)
 for name in O["new_functions"]:del restored["functions"][name]
 restored["scope"]=oldS["scope"];del restored["release_lifecycle_correction"];del restored["private_graph_lifecycle_correction"]
 need(restored==oldS,"all original36 and clients preserved")
 F={name:e["whole_utf8"].encode()for name,e in Q["files"].items()}
 for name,b in F.items():
  need(pin(b)=={k:Q["files"][name][k]for k in("bytes","sha256")}and Path(name).name==name,"whole control "+name)
  if name.endswith(".py"):ast.parse(b,filename=name);compile(b,name,"exec")
 I=json.loads(F["OWNER_MODEL_LEXICAL_COMPLETE_INVERSE.json"]);t=I["before"]["whole_utf8"]
 for e in I["exact_edits"]:need(t.count(e["before"])==1,"one forward");t=t.replace(e["before"],e["after"],1)
 need(t==I["after"]["whole_utf8"]and t.encode()==F["OWNER_MODEL.py"],"whole forward model")
 for e in reversed(I["exact_edits"]):need(t.count(e["after"])==1,"one inverse");t=t.replace(e["after"],e["before"],1)
 need(t==I["before"]["whole_utf8"],"whole inverse model")
 need(F["OWNER_MODEL.py"].count(F["LEXICAL_CACHE.py"])==1,"whole embedded lexical helper")
 for name,b in F.items():write("inputs/"+name,b)
 write("inputs/SPEC.json",spec)
 M=types.ModuleType("_small_highcomplex_lexical_boundary");M.__file__=str(out/"inputs/OWNER_MODEL.py");sys.modules[M.__name__]=M;exec(compile(F["OWNER_MODEL.py"],M.__file__,"exec"),M.__dict__)
 ctx=M.factory(raw["runtime"],spec,raw["owner_model"],raw["vm"],raw["snapshot"],raw["wire"])
 original_call=ctx["C"].VM.call;lexical=M.install_lexical_cache(ctx);VM=ctx["VM"];owner=ctx["raw"];new=ctx["new"];request=ctx["readbuf"]
 need(ctx["C"].VM.call is not original_call,"explicit evaluator rebinding")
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
  proof["controls"].append(dict(case=case,records=records,whole_state_equal=True,all_original_counters_equal=True))
 globals_fast=ctx["C"].VM.call.__globals__
 for name,e in lexical["proof"]["complete_immutable_definition_domain"].items():
  definition=e["whole_utf8"].encode();x=globals_fast["pin"](definition);y=globals_fast["pin"](definition)
  need(x==y=={k:e[k]for k in("bytes","sha256")}and x is not y,"new pin dictionary "+name);x["sha256"]="explicit local mutation"
  need(globals_fast["pin"](definition)=={k:e[k]for k in("bytes","sha256")},"isolated pin mutation "+name)
  changed=definition+b"\n";need(globals_fast["pin"](changed)==pin(changed),"unknown definition hashing "+name)
  proof["definition_pin_controls"].append(dict(name=name,whole_definition=e,fresh_dictionary=True,mutation_isolated=True,changed_definition_uncached=True))
 R.update(status="PASS_LEXICAL_BOUNDARY_ONLY",controls=len(proof["controls"]),definition_pin_controls=len(proof["definition_pin_controls"]),model_ast=True,whole_control_inverse=True,product38_unchanged=True)
except BaseException as e:R.update(status="FAIL_LEXICAL_BOUNDARY_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
finally:
 if M is not None:
  restore=M.__dict__.pop("_ACTIVE_LEXICAL_RESTORE",None)
  if restore is not None:
   try:restore();R["original_interpreter_restored"]=True
   except BaseException as e:R.update(status="FAIL_LEXICAL_BOUNDARY_ONLY",restoration_error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 if lexical is not None:proof["lexical_cache"]=lexical["proof"];proof["cache_statistics"]=lexical["statistics"]()
 changed=[]
 for key,e in Q["inputs"].items():
  try:read(e["path"],e)
  except BaseException as e2:changed.append(dict(key=key,error=str(e2)))
 R["all_inputs_unchanged"]=not changed;R["changed_inputs"]=changed
 if changed:R["status"]="FAIL_LEXICAL_BOUNDARY_ONLY"
 R["elapsed_seconds"]=time.monotonic()-start;R["finished_time_ns"]=time.time_ns();R["resource_limits_actual"]=dict(cpu=list(resource.getrlimit(resource.RLIMIT_CPU)),address_space=list(resource.getrlimit(resource.RLIMIT_AS)),alarm_seconds_declared=60)
 rb=enc(proof);packed=zlib.compress(rb,6);need(zlib.decompress(packed)==rb,"whole proof inverse");R["proof"]=dict(file=write("LEXICAL_PROOF.json.zlib",packed),decoded=pin(rb))
 rp=write("REPORT.json",R);hp=write("HANDOFF.json",dict(status=R["status"],report=rp,proof=R["proof"],full_Owner_model_executed=False,source_gate_qualification=None,native_qualification=None))
 print(json.dumps(dict(status=R["status"],report=rp,handoff=hp,controls=R.get("controls"),elapsed_seconds=R["elapsed_seconds"]),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"]=="PASS_LEXICAL_BOUNDARY_ONLY"else 1)
