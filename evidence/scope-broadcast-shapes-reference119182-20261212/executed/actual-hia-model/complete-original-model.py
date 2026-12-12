#!/usr/bin/env python3
"""Execute exact HIA layout predicates with original integer interpreter and fixed Torch observations."""
from pathlib import Path
import ast,hashlib,importlib.util,json,math,re,stat,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
Q=B/"HeptaTorch/tools/current_runtime/tensor_is_contiguous_memory_format"
D=B/"is-contiguous-native-draft-v1";S=D/"source-v1";O=D/"predicate-model-v2"
SOURCE="a2138b50cf5c30aaf1277fdbf441fc0f94f813518c9d38313f04d737685e8744"
PROJECT="53d5d25a0d2bc5f87545bab71f344f3987efc05ae31ce7b973a52645f5bd0034"
CONTRACT="9f5d78bf677f1bdd1f51e78d4f51dea60a516e912d2c57de560ae28b4af952b7"
PHASE=B/"HeptaTorch/tools/current_runtime/integrated_activation1177_gradfn_mode/phase_model.py"
PHASE_SHA="6c586a52a5897962bcdc1b8107e04bba3d2977cb4c62f58eb8044b337663a6b9"
OBS="e791efc0511f993acf7a826f3be6e98d535911f4beae23fa829bf36be9aef703"
MASK=(1<<64)-1;WATCH={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(x,m):
 if not x:raise AssertionError(m)
def read(p,h=None):
 p=Path(p).resolve();st=p.stat();need(p.is_file()and not p.is_symlink()and st.st_nlink==1,"single-link input")
 raw=p.read_bytes();need(h is None or sha(raw)==h,"whole input "+str(p));need(p not in WATCH or WATCH[p]==raw,"stable input")
 WATCH[p]=raw;return raw
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def emit(name,raw):
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
def dump(name,x):emit(name,enc(x))
def mod(p,h,n):
 raw=read(p,h);m=type(sys)(n);m.__file__=str(p);sys.modules[n]=m;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def parse(raw):
 build=mod(S/"build.py","66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a","is_contiguous_model_complete_builder")
 parsed=build.parse_source(raw)
 need(not parsed["imports"] and not parsed["exports"],"original complete aggregate envelope")
 return parsed["definitions"]
def table(bodies):
 out={}
 for name,body in bodies.items():
  text=body.decode();entry=re.search(r"entry\((\w+)\)",text)[1];blocks={}
  for m in re.finditer(r"^block (\w+)\(([^)]*)\)\n(.*?)(?=^block |^end$)",text,re.M|re.S):
   blocks[m[1]]=([x.split(":")[0]for x in m[2].split(",")]if m[2]else [],[x.strip()for x in m[3].splitlines()if x.strip()])
  need(entry in blocks,"entry block");out[name]=(entry,blocks)
 return out
def closure(bodies):
 todo=["native_is_contiguous_memory_format"];seen=set()
 while todo:
  name=todo.pop()
  if name in seen:continue
  need(name in bodies,"complete call closure "+name);seen.add(name)
  if name in ("getw","putw"):continue
  todo.extend(x.decode()for x in re.findall(rb'\{"function":"(\w+)"\}',bodies[name]))
 return {n:bodies[n]for n in sorted(seen)}
class Words(dict):
 def __init__(self,words):super().__init__(words);self.reads=[];self.writes=[]
 def __getitem__(self,k):self.reads.append(k);return super().__getitem__(k)
 def __setitem__(self,k,v):self.writes.append([k,v]);super().__setitem__(k,v)
def engine(bodies,run_ast):
 namespace=dict(FUNCTIONS=table(bodies),MASK=MASK,json=json,re=re)
 exec(compile(ast.fix_missing_locations(ast.Module(body=[run_ast],type_ignores=[])),str(PHASE),"exec",dont_inherit=True,optimize=0),namespace)
 original=namespace["run"];counts={}
 def dispatch(name,args,memory):
  counts[name]=counts.get(name,0)+1
  if name=="putw":
   need(args[0]==0 and args[1]in memory and args[1]%8==0 and 0<=args[2]<=MASK,"bounded exact word store")
   memory[args[1]]=args[2];return args[2]
  return original(name,args,memory)
 namespace["run"]=dispatch
 return dispatch,counts
def descriptor(row):
 spec=row["spec"];before=row["before"];p=8192+672
 need(before["shape"]==spec["shape"]and before["strides"]==spec["strides"],"actual reference geometry")
 words={p+i*8:0x1122334455660000+i for i in range(84)}
 words.update({0:0,4096:8192,p:len(spec["shape"]),p+8:before["numel"],p+576:spec["dtype"]})
 for i in range(4):
  words[p+96+i*8]=spec["shape"][i]if i<len(spec["shape"])else 0
  words[p+128+i*8]=spec["strides"][i]if i<len(spec["strides"])else 0
 return words
def observe(run,row,repetition):
 memory=Words(descriptor(row));before=dict(memory);spec=row["spec"]
 actual=run("native_is_contiguous_memory_format",(0,1,spec["wire_format"]),memory)
 expected=row["observations"][repetition];status=dict(memory)[0]
 if expected["status"]=="SUCCESS":
  need(type(expected["value"])is bool,"fixed query bool")
  need(status==0 and actual==int(expected["value"]),"query value/status matches fixed Torch")
  need(dict(memory)==before and not memory.writes,"successful predicate has zero memory writes")
 else:
  need(expected["error_type"]=="TypeError"and spec["memory_format"]=="none","exact fixed refusal domain")
  need(status==7 and actual==0,"explicit None argument refusal")
  wanted=dict(before);wanted[0]=7
  need(dict(memory)==wanted and memory.writes==[[0,7]],"only transaction-local error header changed")
 need(expected["after"]==row["before"]and expected["same_gradient_tensor"]is True and expected["same_storage"]is True,"full independent query unchanged reference")
 return dict(index=spec["index"],repetition=repetition,format=spec["memory_format"],actual=actual,status=status,
  reads=memory.reads,writes=memory.writes,descriptor_before=before,descriptor_after=dict(memory),fixed_observation=expected)
def main():
 started=time.monotonic();O.mkdir(parents=True,exist_ok=False)
 raw=read(S/"aggregate.hepta",SOURCE);bodies=parse(raw);need(len(bodies)==1304,"complete actual 1304")
 project=mod(Q/"project.py",PROJECT,"query_model_project");read(Q/"source-contract.json",CONTRACT)
 for path,data in project.verify_inputs().items():need(read(path,sha(data))==data,"whole source contract input")
 proof=project.verify_source(raw);need(proof["whole_parent_byte_inverse"]is True,"whole 3b inverse")
 source_report=json.loads(read(S/"report.json","d422573999b2ec20654a77c715f515cc26ef63154789ec7f916e56d236a2dbf3"))
 need(source_report["physical_units"]==26 and source_report["source_refusals"]==22,"original source gates")
 authority=json.loads(read(S/"actual-authority-raw-v1.json","224ad42adeec5dd31b46a102d8d4bdfaa7d1e30209a0afd3bdd16138a7e206d5"))
 st=json.loads(authority["status_raw"]["content"][0]["text"]);need(st["state"]=="succeeded"and st["exit_code"]==0 and st["output_complete"]and st["output_durable"],"actual SOURCE terminal")
 ref_report=json.loads(read(D/"reference-v1/report.json","f304a8357781ac36570d9ff9962678cf2106d24ebb1931b115cb02fbe9fa869d"))
 rows=[json.loads(x)for x in read(D/"reference-v1/observations.jsonl",OBS).splitlines()]
 cases=mod(Q/"cases.py","3a0824f7d27ad80ebd752db8bdf7951c798ca7d4137bebf46b597971bc65c663","query_model_cases")
 need(len(rows)==2730 and [r["spec"]for r in rows]==cases.rows(),"all original fixed cases unchanged")
 need(ref_report["counts"]==dict(success=2275,rejected=455,query_calls=5460),"fixed reference denominators")
 phase=read(PHASE,PHASE_SHA);tree=ast.parse(phase);run_ast=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="run")
 segment=ast.get_source_segment(phase.decode(),run_ast)
 emit("complete-original-phase-model.py",phase);emit("complete-original-run.py",segment.encode()+b"\n")
 closed=closure(bodies)
 need(set(closed)=={"native_is_contiguous_memory_format","native_is_contiguous_channels_last","is_contiguous","dptr","terror","getw","putw"},"exact reachable original arithmetic/control closure")
 for name,body in closed.items():emit("actual-bodies/"+name+".hepta",body)
 run,counts=engine(closed,run_ast);success=refused=0
 with(O/"results.jsonl").open("x")as f:
  for row in rows:
   for rep in range(2):
    record=observe(run,row,rep);f.write(json.dumps(record,sort_keys=True,allow_nan=False)+"\n")
    if record["status"]==0:success+=1
    else:refused+=1
 need((success,refused)==(4550,910),"every fixed query including repeats")
 controls=[]
 variants=[
 ("skip-zero-channel-dimension","native_is_contiguous_channels_last",b"compare.ne(v42,v43)",b"compare.gt(v42,v43)"),
 ("wrong-channel-rank","native_is_contiguous_channels_last",b'v4:u64 = const() {"value":4}',b'v4:u64 = const() {"value":3}'),
 ("preserve-wrong-branch","native_is_contiguous_memory_format",b"compare.lt(v10,v11)",b"compare.gt(v10,v11)"),
 ("rank0to4-channels3d-true","native_is_contiguous_memory_format",b'v24:u64 = const() {"value":0}',b'v24:u64 = const() {"value":1}'),
 ("accept-explicit-none","native_is_contiguous_memory_format",b'v3:u64 = const() {"value":3}',b'v3:u64 = const() {"value":4}')]
 for label,name,old,new in variants:
  need(closed[name].count(old)==1,"unique complete HIA mutation")
  mutated=dict(closed);mutated[name]=closed[name].replace(old,new)
  altered,_=engine(mutated,run_ast);first=None
  for row in rows:
   try:observe(altered,row,0)
   except AssertionError as e:first=dict(index=row["spec"]["index"],reason=str(e));break
  need(first is not None,"fixed reference detects semantic mutation "+label)
  emit("semantic-controls/"+label+".hepta",mutated[name]);controls.append(dict(label=label,sha256=sha(mutated[name]),first_counterexample=first))
 dump("semantic-controls.json",dict(status="PASS_FIVE_ACTUAL_HIA_SEMANTIC_REFUSALS",controls=controls))
 for path,data in list(WATCH.items()):need(read(path,sha(data))==data,"all complete original inputs unchanged")
 dump("input-inventory.json",{str(p):dict(bytes=len(r),sha256=sha(r),mode=stat.S_IMODE(p.stat().st_mode))for p,r in WATCH.items()})
 observed=(O/"results.jsonl").read_bytes()
 report=dict(status="PASS_ALL_FIXED_IS_CONTIGUOUS_PREDICATE_HIA_MODELS_ONLY",source_sha256=SOURCE,functions=1304,cases=2730,query_calls=5460,success_calls=success,refusal_calls=refused,semantic_refusals=len(controls),
  actual_function_calls=counts,actual_bodies={n:dict(bytes=len(x),sha256=sha(x))for n,x in closed.items()},
  original_interpreter_sha256=PHASE_SHA,original_run_ast_sha256=sha(ast.dump(run_ast,include_attributes=False).encode()),
  original_run_AST_unchanged=True,memory_primitives_only=["getw","putw"],dptr_terror_and_layout_control_executed_from_HIA=True,
  successful_predicates_zero_memory_writes=True,whole_result_bytes=len(observed),whole_result_sha256=sha(observed),
  candidate_entry_executed=False,full_physical_Owner_transaction_not_modeled=True,compiler_executed=False,native_executed=False,Torch_reexecuted=False,
  all_original_cases_expectations_and_inputs_unchanged=True,seconds=time.monotonic()-started)
 dump("report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if O.exists()and not(O/"failure.json").exists():dump("failure.json",dict(status="FAIL_QUERY_PREDICATE_MODEL",traceback=traceback.format_exc()))
  raise
