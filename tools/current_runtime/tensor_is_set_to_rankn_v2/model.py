#!/usr/bin/env python3
"""Real fixed-HIA query and offset interpretation; descriptor-only scope, no native shortcut."""
from pathlib import Path
import argparse,ast,hashlib,json,re,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");HERE=Path(__file__).resolve().parent
OLD=B/"continuation-inputs/model-is-contiguous1304-fixed2730-v2.py";OLD_SHA="103c27d42911cf9f1da7bbe00d6bcb3ecc8be513d09780662c469849966f919c"
PHASE=B/"HeptaTorch/tools/current_runtime/integrated_activation1177_gradfn_mode/phase_model.py";PHASE_SHA="6c586a52a5897962bcdc1b8107e04bba3d2977cb4c62f58eb8044b337663a6b9"
MASK=(1<<64)-1
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise AssertionError(m)
def load(p,h,name):
 raw=p.read_bytes();need(sha(raw)==h,"whole source "+str(p));m=type(sys)(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def descriptor(row):
 pair=row["before"];words={0:0,4096:8192};codes={"torch.float32":0,"torch.bool":1,"torch.int64":2,"torch.float64":4,"torch.float16":5,"torch.bfloat16":6};widths={0:4,1:1,2:8,4:8,5:2,6:2}
 for which,label in ((1,"left"),(2,"right")):
  snap=pair[label];dtype=codes[snap["dtype"]];offset=snap["storage_offset"];p=8192+which*672
  words.update({p+i*8:(which<<48)+0x11220000+i for i in range(84)})
  raw=(1<<63)|offset if dtype==4 and offset>(1<<27)else offset*widths[dtype]
  need(0<=raw<=MASK,"actual public encoded-offset representation")
  words.update({p:len(snap["shape"]),p+8:snap["numel"],p+216:101 if which==1 or pair["same_storage"]else 202,p+224:which+300,p+232:raw,p+576:dtype})
  for i in range(4):
   words[p+96+i*8]=snap["shape"][i]if i<len(snap["shape"])else 0
   words[p+128+i*8]=snap["strides"][i]if i<len(snap["strides"])else 0
 return words
def observe(q,parent,run,row,rep):
 words=descriptor(row);memory=parent.Words(words);before=dict(memory)
 for which,label in ((1,"left"),(2,"right")):
  actual=run("native_tensor_is_set_to_offset",(0,8192+which*672),memory)
  need(actual==row["before"][label]["storage_offset"],"entire actual logical offset decoding")
 direction=row["observations"][rep]["direction"];left,right=(1,2)if direction=="left-right"else(2,1)
 actual=run("native_tensor_is_set_to",(0,left,right),memory);expected=row["observations"][rep]
 need(expected["status"]=="SUCCESS"and type(expected["value"])is bool and actual==int(expected["value"])and dict(memory)[0]==0,"actual HIA query equals independent fixed Torch")
 need(dict(memory)==before and not memory.writes,"successful complete predicates perform zero stores")
 need(expected["after"]==row["before"],"independent fixed pair poststate unchanged")
 return dict(index=row["spec"]["index"],repetition=rep,actual=actual,status=dict(memory)[0],direction=direction,reads=memory.reads,writes=memory.writes,complete_descriptor_before=before,complete_descriptor_after=dict(memory),reference_pair=row["before"])
def main(a):
 O=a.output;O.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 cr=(HERE/"input-contract.json").read_bytes();need(sha(cr)==a.contract_sha256,"frozen full contract")
 contract=json.loads(cr);q=load(HERE/"qualify.py",contract["qualifier_sha256"],"is_set_to_complete_native_framework")
 rows,ctx,half,metadata=q.admission(O,a.contract_sha256)
 q.read(Path(__file__).resolve(),contract["model_sha256"])
 original=q.read(OLD,OLD_SHA);parent=load(OLD,OLD_SHA,"is_set_to_original_integer_model")
 phase=q.read(PHASE,PHASE_SHA);tree=ast.parse(phase);run_ast=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="run")
 build=q.module(q.PARENT/"build.py","66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a","is_set_to_model_original_parser")
 parsed=build.parse_source(q.read(q.S/"aggregate.hepta",q.SOURCE));bodies=parsed["definitions"]
 need(len(bodies)==1347 and not parsed["imports"]and not parsed["exports"],"complete actual1347 HIA")
 todo=["native_tensor_is_set_to"];closed={}
 while todo:
  name=todo.pop()
  if name in closed:continue
  need(name in bodies,"actual complete closure");closed[name]=bodies[name]
  if name not in("getw","putw"):todo.extend(x.decode()for x in re.findall(rb'\{"function":"(\w+)"\}',bodies[name]))
 need(set(closed)=={"native_tensor_is_set_to","native_tensor_is_set_to_offset","dtype_width","dptr","getw","putw","terror"},"exact seven-function arithmetic/control closure")
 for name,body in closed.items():
  p=O/"actual-bodies"/(name+".hepta");p.parent.mkdir(exist_ok=True)
  with p.open("xb")as f:f.write(body)
 for filename,data in (("complete-original-model.py",original),("complete-original-phase.py",phase)):
  with(O/filename).open("xb")as f:f.write(data)
 run,counts=parent.engine(closed,run_ast);true=false=0
 with(O/"results.jsonl").open("x")as f:
  for row in rows:
   for rep in range(4):
    result=observe(q,parent,run,row,rep);f.write(json.dumps(result,sort_keys=True,allow_nan=False)+"\n")
    if result["actual"]:true+=1
    else:false+=1
 need(true+false==18868,"all4717x4 actual HIA calls")
 mutants=[
 ("compare-Version-not-Storage","native_tensor_is_set_to",b'v5:u64 = const() {"value":216}',b'v5:u64 = const() {"value":224}'),
 ("ignore-logical-offset","native_tensor_is_set_to",b"compare.eq(v14,v15)",b"compare.eq(v14,v14)"),
 ("ignore-rank","native_tensor_is_set_to",b"compare.eq(v20,v21)",b"compare.eq(v20,v20)"),
 ("ignore-size","native_tensor_is_set_to",b"compare.eq(v41,v42)",b"compare.eq(v41,v41)"),
 ("ignore-stride","native_tensor_is_set_to",b"compare.eq(v48,v49)",b"compare.eq(v48,v48)"),
 ("skip-all-dimensions","native_tensor_is_set_to",b"compare.lt(v28,v27)",b"compare.lt(v27,v28)"),
 ("wrong-true-result","native_tensor_is_set_to",b'v54:u64 = const() {"value":1}',b'v54:u64 = const() {"value":0}'),
 ("wrong-f64-tag-mask","native_tensor_is_set_to_offset",b'{"value":9223372036854775807}',b'{"value":9223372036854775806}'),
 ("wrong-f64-tag-dtype","native_tensor_is_set_to_offset",b'v8:u64 = const() {"value":4}',b'v8:u64 = const() {"value":5}'),
 ("wrong-byte-to-element-offset","native_tensor_is_set_to_offset",b"int.div.checked(v22,v23)",b"int.mul.wrap(v22,v23)")]
 controls=[]
 for label,name,before,after in mutants:
  need(closed[name].count(before)==1,"unique full HIA semantic mutant")
  changed=dict(closed);changed[name]=closed[name].replace(before,after);altered,_=parent.engine(changed,run_ast);first=None
  for row in rows:
   try:observe(q,parent,altered,row,0)
   except AssertionError as e:first=dict(index=row["spec"]["index"],reason=str(e));break
  need(first is not None,"independent fixed reference detects "+label)
  p=O/"semantic-controls"/(label+".hepta");p.parent.mkdir(exist_ok=True)
  with p.open("xb")as f:f.write(changed[name])
  controls.append(dict(label=label,sha256=sha(changed[name]),first_counterexample=first))
 q.dump(O/"semantic-controls.json",dict(status="PASS_TEN_ACTUAL_HIA_SEMANTIC_REJECTIONS",controls=controls))
 for p,r in list(q.WATCH.items()):q.read(Path(p),r["sha256"])
 q.dump(O/"input-inventory.json",q.WATCH);results=(O/"results.jsonl").read_bytes()
 report=dict(status="PASS_ALL_IS_SET_TO_RANKN1347_FIXED_HIA_PREDICATE_MODELS_ONLY",source_sha256=q.SOURCE,functions=1347,cases=4717,query_calls=18868,reference_parts=[4262,455],true_calls=true,false_calls=false,semantic_rejections=len(controls),
  original_integer_model_sha256=OLD_SHA,original_run_ast_sha256=sha(ast.dump(run_ast,include_attributes=False).encode()),original_run_AST_unchanged=True,original_phase_sha256=PHASE_SHA,actual_function_calls=counts,
  successful_predicates_zero_writes=True,both_actual_offset_helpers_checked_every_query=True,results_bytes=len(results),results_sha256=sha(results),
  candidate_entry_executed=False,full_physical_Owner_transaction_not_modeled=True,descriptor_geometry_and_storage_equivalence_from_actual_reference=True,unread_descriptor_fields_use_distinct_sentinels=True,
  compiler_executed=False,native_executed=False,Torch_reexecuted=False,parent_qualification_transferred=False,all_inputs_unchanged=True,seconds=time.monotonic()-started)
 q.dump(O/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--output",type=lambda x:Path(x).resolve(),required=True);p.add_argument("--contract-sha256",required=True);a=p.parse_args()
 try:main(a)
 except BaseException:
  if a.output.exists()and not(a.output/"failure.json").exists():
   with(a.output/"failure.json").open("x")as f:json.dump(dict(status="FAIL_FIXED_IS_SET_TO_HIA_MODEL",traceback=traceback.format_exc()),f,sort_keys=True,indent=2);f.write("\n")
  raise
