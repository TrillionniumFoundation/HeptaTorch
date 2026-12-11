#!/usr/bin/env python3
"""Execute complete Saved accessor HIA bodies on explicit synthetic table primitives.
This source-control model does not execute the native Owner allocator, graph
collector, public-handle allocator, or command transaction. Their complete
production bodies are bound unchanged; native qualification remains separate.
"""
import ast,collections,itertools,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
INTERPRETER="6c586a52a5897962bcdc1b8107e04bba3d2977cb4c62f58eb8044b337663a6b9"
EXECUTED={"view_previous_record","binary_saved_bind","binary_saved_retain_one","binary_saved_base",
 "binary_saved_needed","binary_saved_get","binary_saved_audit","binary_saved_release","graph_saved_check",
 "dtype_mask_release","node_retain","node_release","private_tensor"}
BOUNDARIES=("dptr","putw","terror","mixed_original_record","alloc","so_saved_live","so_storage_live",
 "so_tensor_live","so_slot_lookup","so_uget","so_saved_check","publish_tensor","hold_release",
 "gradient_gc_enqueue","mixed_original_mask_release")
class Memory(dict):
 def __missing__(self,key):return 0
def check(p,candidate):
 bodies=p.bodies(candidate);original=p.read(HERE/"phase_model.py",INTERPRETER)
 tree=ast.parse(original);node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="run")
 function_ast=ast.dump(node,include_attributes=False);definitions={}
 for name in EXECUTED:
  body=bodies[name].decode();entry=re.search(r"entry\((\w+)\)",body)[1];blocks={}
  for m in re.finditer(r"^block (\w+)\(([^)]*)\)\n(.*?)(?=^block |^end$)",body,re.M|re.S):
   blocks[m[1]]=([v.split(":")[0] for v in m[2].split(",")] if m[2] else [],
                [line.strip() for line in m[3].splitlines() if line.strip()])
  definitions[name]=(entry,blocks)
 env=dict(re=re,json=json,MASK=(1<<64)-1,FUNCTIONS=definitions)
 exec(compile(ast.Module(body=[node],type_ignores=[]),str(HERE/"phase_model.py"),"exec"),env)
 original_run=env["run"];fixture={};calls=collections.Counter();transcript=[];counts=collections.Counter()
 dp=lambda n:4096+int(n)*672
 sr=lambda h:200000+int(h)*64
 hold=131073;holdrow=300000;storage=65555;storagerow=300128;offset=400000
 table=(1<<63)+offset;public_base=4311744512
 def dispatch(name,args,m):
  calls[name]+=1
  if name in EXECUTED:return original_run(name,args,m)
  if name=="getw":return m[args[1]]
  if name=="dptr":return dp(args[1])
  if name=="putw":m[args[1]]=args[2];return args[2]
  if name=="terror":m[0]=args[1];return 0
  if name=="so_uget":return m[args[1]]
  if name=="mixed_original_record":
   fixture["events"].append(["record",*args[1:]])
   if fixture.get("record_error"):m[0]=fixture["record_error"];return 0
   return args[1]
  if name=="alloc":
   fixture["events"].append(["allocate",args[1]])
   p.need(args[1]==32,"exact original two-entry private table allocation")
   if fixture.get("oom"):m[0]=3;return 0
   p.need(not fixture["hold_live"],"one synthetic table allocated")
   fixture["hold_live"]=True;m[80]=hold;m[holdrow+16]=storage;m[holdrow+24]=1
   m[storagerow+16]=offset;m[storagerow+24]=32
   for at in range(table,table+32,8):m[at]=0
   return table
  if name=="so_slot_lookup":return holdrow if args[1]==6 and args[2]==hold and fixture["hold_live"] else 0
  if name=="so_storage_live":return storagerow if args[1]==storage and fixture["hold_live"] else 0
  if name=="so_saved_live":return sr(args[1]) if args[1] in fixture["saved_live"] else 0
  if name=="so_tensor_live":return 500000+args[1]*64 if args[1] in fixture["tensor_live"] else 0
  if name=="so_saved_check":
   return 1 if args[1] not in fixture["saved_live"] else fixture["saved_errors"].get(args[1],0)
  if name=="publish_tensor":
   # Only the exact call/identity is observed. This boundary is not a model of
   # allocation, Python aliases, or public reference-count transfer.
   fixture["events"].append(["publish",args[1]])
   return public_base+args[1]
  if name=="hold_release":
   fixture["events"].append(["release_table",args[1]])
   p.need(args[1]==hold and fixture["hold_live"],"one original typed table release")
   fixture["hold_live"]=False;return 1
  if name=="gradient_gc_enqueue":fixture["events"].append(["enqueue",args[1]]);return 1
  if name=="mixed_original_mask_release":fixture["events"].append(["no_binary_table",args[1]]);return 1
  raise AssertionError("undeclared synthetic boundary: "+name)
 env["run"]=dispatch
 def setup(op,ra=1,rb=0,count=3):
  fixture.clear();fixture.update(hold_live=False,events=[],saved_live=set(),tensor_live={11,12,13},saved_errors={})
  m=Memory({8:4,dp(3)+32:1,dp(3)+40:op,dp(3)+72:ra,dp(3)+80:rb,dp(3)+320:100})
  for n in (1,2,3):
   m.update({dp(n)+8:count,dp(n)+192:10+n,dp(n)+208:2,dp(n)+240:1,dp(n)+304:1,dp(n)+312:1})
   if n!=3:m[dp(n)+320]=10+n
   m[dp(n)+216]=100+n;m[dp(n)+224]=200+n;m[dp(n)+232]=0
  needed=(int(bool(rb)),int(bool(ra))) if op==3 else (int(bool(rb)),int(bool(ra or rb))) if op==4 else (1,1) if op==81 else (0,0)
  for i,n in enumerate((1,2)):
   if needed[i]:
    sh=1000+n;m[dp(3)+280+8*i]=sh;fixture["saved_live"].add(sh)
    m.update({sr(sh)+16:100+n,sr(sh)+24:200+n,sr(sh)+40:0,sr(sh)+56:0})
  return m,needed
 def execute(name,args,m):return dispatch(name,args,m)
 def compact(m):return {k:v for k,v in m.items() if v}
 def record(label,values):counts[label]+=1;transcript.append([label,values])
 # All old flags, both slots, nearby unsupported domains, empty and nonempty
 # tensors are compared against the declared original operation contracts.
 for op,ra,rb,count in itertools.product((0,1,2,3,4,5,71,77,80,81,82),(0,1),(0,1),(0,3)):
  m,needed=setup(op,ra,rb,count);before=compact(m)
  result=execute("view_previous_record",[0,3,op,1,2],m)
  selected=op in (3,4,81) and any(needed)
  p.need(result==3 and m[0]==0,"actual record returns original output")
  p.need(fixture["hold_live"]==bool(selected),"bind only supported Saved publication graphs")
  for i,n in enumerate((1,2)):
   want=int(selected and needed[i])
   p.need(m[dp(n)+208]==2+want and m[dp(n)+600]==want,"actual node_retain and private-alias counter once per required slot")
   if selected:p.need([m[table+16*i],m[table+16*i+8]]==([n,10+n] if needed[i] else [0,0]),"complete typed private table")
  if selected:
   p.need(execute("binary_saved_audit",[0,dp(3)],m)==0 and m[0]==0,"complete unchanged audit accepts supported live typed table")
   for i,n in enumerate((1,2)):p.need(m[dp(n)+616]==needed[i],"actual audit accounts for every private reference")
  for index in (0,1,2,(1<<64)-1):
   m[0]=0;state=compact(m);events=len(fixture["events"])
   actual=execute("binary_saved_get",[0,3,index],m)
   error=7 if index>1 or op not in (1,2,3,4,81) else 0
   expected=public_base+index+1 if not error and op not in (1,2) and needed[index] else 0
   p.need(actual==expected and m[0]==error,"original and graph81 accessor result/errno including illegal index")
   p.need({k:v for k,v in compact(m).items() if k}=={k:v for k,v in state.items() if k},
    "accessor changes no modeled descriptor, Storage, Version, or retained reference")
   published=fixture["events"][events:]
   p.need(published==([["publish",index+1]] if expected else []),"only correct private TensorImpl is published")
   record("operation_slots",[op,ra,rb,count,index,actual,error])
  m[0]=0
  p.need(execute("dtype_mask_release",[0,3],m)==1,"actual common release dispatch")
  p.need(not fixture["hold_live"] and m[dp(3)+584]==0 and m[dp(3)+592]==0,"private table released and descriptor cleared")
  for n in (1,2):p.need(m[dp(n)+208]==2 and m[dp(n)+600]==0,"all original node/private references balanced")
  if selected:
   p.need([e for e in fixture["events"] if e[0]=="release_table"]==[["release_table",hold]],"exactly one table release")
   p.need([e[1] for e in fixture["events"] if e[0]=="enqueue"]==[n for i,n in enumerate((1,2)) if needed[i]],
    "release enqueues each formerly retained node using original node_release")
  record("record_release",[op,ra,rb,count,needed,bool(selected)])
 # Failures traverse the actual existing ordering: invalid index, graph-freed,
 # missing Saved state, SavedVersion, typed table, and private TensorImpl.
 for index,count,fault in itertools.product((0,1),(0,3),
   ("freed","missing_saved","dead_saved","changed_version","absent_table","dead_hold",
    "wrong_table_size","wrong_table_address","missing_private","stale_generation","dead_tensor")):
  m,_=setup(81,count=count);p.need(execute("view_previous_record",[0,3,81,1,2],m)==3,"real bind before refusal")
  saved=m[dp(3)+280+8*index]
  if fault=="freed":m[dp(3)+328]=1
  elif fault=="missing_saved":m[dp(3)+280+8*index]=0
  elif fault=="dead_saved":fixture["saved_live"].remove(saved)
  elif fault=="changed_version":fixture["saved_errors"][saved]=5
  elif fault=="absent_table":m[dp(3)+584]=0;m[dp(3)+592]=0
  elif fault=="dead_hold":fixture["hold_live"]=False
  elif fault=="wrong_table_size":m[storagerow+24]=24
  elif fault=="wrong_table_address":m[dp(3)+592]+=8
  elif fault=="missing_private":m[table+16*index]=0
  elif fault=="stale_generation":m[table+16*index+8]+=1
  elif fault=="dead_tensor":fixture["tensor_live"].remove(11+index)
  prior=compact(m);events=list(fixture["events"])
  expected=10 if fault=="freed" else 6 if fault=="changed_version" else 9
  p.need(execute("binary_saved_get",[0,3,index],m)==0 and m[0]==expected,"exact original Saved/private refusal precedence")
  p.need({k:v for k,v in compact(m).items() if k}=={k:v for k,v in prior.items() if k}
   and fixture["events"]==events,"rejected accessor performs no publication or ownership writes")
  record("accessor_refusals",[index,count,fault,expected])
 for count,index,fault in itertools.product((0,3),(0,1),
   ("unsupported_graph","nonfloating","no_requires","freed","missing_saved","stale_generation",
    "wrong_storage","wrong_version","wrong_storage_generation","copied_saved","empty_slot_generation")):
  m,_=setup(81,count=count);p.need(execute("view_previous_record",[0,3,81,1,2],m)==3,"real bind before audit refusal")
  sh=m[dp(3)+280+8*index]
  if fault=="unsupported_graph":m[dp(3)+40]=80
  elif fault=="nonfloating":m[dp(3)+576]=1
  elif fault=="no_requires":m[dp(3)+32]=0
  elif fault=="freed":m[dp(3)+328]=1
  elif fault=="missing_saved":fixture["saved_live"].remove(sh)
  elif fault=="stale_generation":m[table+16*index+8]+=1
  elif fault=="wrong_storage":m[sr(sh)+16]+=1
  elif fault=="wrong_version":m[sr(sh)+24]+=1
  elif fault=="wrong_storage_generation":m[sr(sh)+40]+=1
  elif fault=="copied_saved":m[sr(sh)+56]=1
  elif fault=="empty_slot_generation":m[table+16*index]=0
  p.need(execute("binary_saved_audit",[0,dp(3)],m)==9,"complete original typed audit rejects actual corrupted field")
  record("audit_refusals",[count,index,fault])
 # Backward consumes Saved records before dtype_mask_release. Releasing the
 # table uses private TensorImpl generations, not the now-freed Saved rows.
 for count,reads in itertools.product((0,3),((),(0,),(1,),(0,1),(1,1))):
  m,_=setup(81,count=count);p.need(execute("view_previous_record",[0,3,81,1,2],m)==3,"bind before consume")
  for index in reads:p.need(execute("binary_saved_get",[0,3,index],m)==public_base+index+1,"publish requested original private node")
  fixture["saved_live"].clear();m[dp(3)+280]=0;m[dp(3)+288]=0;m[dp(3)+328]=1
  p.need(execute("dtype_mask_release",[0,3],m)==1 and m[0]==0,"private retain release independent of consumed Saved rows")
  for n in (1,2):p.need(m[dp(n)+208]==2 and m[dp(n)+600]==0,"consumption releases both original private references")
  p.need(not fixture["hold_live"] and m[dp(3)+584]==m[dp(3)+592]==0,"consumption clears table exactly once")
  before=list(fixture["events"])
  for index in (0,1):
   m[0]=0;p.need(execute("binary_saved_get",[0,3,index],m)==0 and m[0]==10,"post-consume accessor retains freed-Saved refusal")
  p.need(fixture["events"]==before,"post-consume no publication")
  m[0]=0;p.need(execute("dtype_mask_release",[0,3],m)==1,"subsequent common cleanup uses original empty-table branch")
  p.need([e for e in fixture["events"] if e[0]=="release_table"]==[["release_table",hold]],"no second private table release")
  record("consume_and_release",[count,list(reads)])
 for fault in ("record_error","oom","first_private_overflow","second_private_overflow","first_node_overflow","second_node_overflow","already_bound"):
  m,_=setup(81);expected=0
  if fault=="record_error":fixture["record_error"]=6;expected=6
  elif fault=="oom":fixture["oom"]=True;expected=3
  elif fault=="first_private_overflow":m[dp(1)+600]=(1<<32)-1;expected=8
  elif fault=="second_private_overflow":m[dp(2)+600]=(1<<32)-1;expected=8
  elif fault=="first_node_overflow":m[dp(1)+208]=(1<<32)-1;expected=8
  elif fault=="second_node_overflow":m[dp(2)+208]=(1<<32)-1;expected=8
  elif fault=="already_bound":
   p.need(execute("view_previous_record",[0,3,81,1,2],m)==3,"first real bind")
   expected=9
  before=compact(m);prior_events=len(fixture["events"])
  p.need(execute("view_previous_record",[0,3,81,1,2],m)==0 and m[0]==expected,"original refusal propagates through record wrapper")
  if fault in ("record_error","oom","already_bound"):
   p.need({k:v for k,v in compact(m).items() if k}=={k:v for k,v in before.items() if k},
    "early refusal performs no modeled descriptor/reference writes")
  if fault.startswith("second_"):
   p.need(m[dp(1)+600]==1 and m[dp(1)+208]==3,
    "late second retain failure is exposed to unchanged outer transaction; not hidden by preflight")
  p.need(not any(e[0]=="publish" for e in fixture["events"][prior_events:]),"failed bind never publishes")
  record("bind_refusals",[fault,expected])
 encoded=(json.dumps(transcript,separators=(",",":"))+"\n").encode()
 return dict(status="PASS_ACTUAL_HIA_SAVED_ACCESSOR_ON_EXPLICIT_SYNTHETIC_TABLE_BOUNDARIES",
  source_sha256=p.sha(candidate),cases=sum(counts.values()),counts=dict(counts),transcript_sha256=p.sha(encoded),
  unchanged_interpreter_sha256=INTERPRETER,original_run_AST_sha256=p.sha(function_ast.encode()),
  executed_actual_HIA_functions=sorted(EXECUTED),
  complete_source_body_sha256={n:p.sha(bodies[n]) for n in sorted(EXECUTED)},
  modeled_original_boundary_names=list(BOUNDARIES),boundary_call_counts=dict(calls),
  source_control_only=True,native_executed=False,Torch_executed=False,whole_Owner_allocator_executed=False,
  graph_collector_executed=False,public_handle_allocator_executed=False,transaction_rollback_executed=False,
  numerical_qualification_transferred=False)
