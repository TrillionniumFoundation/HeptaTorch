#!/usr/bin/env python3
"""Execute the actual HIA ownership decisions on declared synthetic primitive boundaries.
The unchanged frozen integer HIA interpreter is used. This is a source control,
not native execution and not a claim about uncaptured instantaneous Owner state.
"""
import ast,collections,itertools,json,re,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
INTERPRETER="6c586a52a5897962bcdc1b8107e04bba3d2977cb4c62f58eb8044b337663a6b9"
EXECUTED={"incoming_bind","incoming_drop_value","incoming_can_accumulate","incoming_describe_alias",
 "gradient_accumulate","history_accumulate_source"}
BOUNDARIES=("dptr","putw","terror","so_storage_live","so_uget","so_storage_retain","so_version_retain",
 "so_storage_release","so_version_release","incoming_dense","incoming_obeys_contract",
 "history_incoming_obeys_contract","gradient_binding","incoming_adopt_gradient","version_can_bump","is_dense")
class StopAtOriginalOperation(Exception):
 def __init__(self,label,args):self.label,self.arguments=label,list(args)
class Memory(dict):
 def __missing__(self,key):return 0
def check(p,candidate):
 bodies=p.bodies(candidate);original=p.read(HERE/"phase_model.py",INTERPRETER)
 tree=ast.parse(original);node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="run")
 function_ast=ast.dump(node,include_attributes=False)
 definitions={}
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
 sp=lambda h:200000+int(h)*64
 vp=lambda h:300000+int(h)*64
 def dispatch(name,args,m):
  calls[name]+=1
  if name in EXECUTED:return original_run(name,args,m)
  if name=="getw":return m[args[1]]
  if name=="dptr":return dp(args[1])
  if name=="putw":m[args[1]]=args[2];return args[2]
  if name=="terror":m[0]=args[1];return 0
  if name=="so_storage_live":return sp(args[1])
  if name=="so_uget":return m[args[1]]
  if name in ("so_storage_retain","so_storage_release","so_version_retain","so_version_release"):
   base=sp(args[1])+40 if "storage" in name else vp(args[1])+24
   delta=1 if name.endswith("retain") else -1
   p.need(args[1]!=0 and m[base]+delta>=0,"synthetic primitive reference count stays live")
   m[base]+=delta;return 0
  if name=="incoming_dense":return fixture["dense"]
  if name in ("incoming_obeys_contract","history_incoming_obeys_contract"):return fixture["layout"]
  if name=="gradient_binding":return 4
  if name=="is_dense":return 1
  if name=="incoming_adopt_gradient":raise StopAtOriginalOperation("adopt",args)
  if name=="version_can_bump":raise StopAtOriginalOperation("copy_or_existing_accumulation",args)
  raise AssertionError("undeclared synthetic boundary: "+name)
 env["run"]=dispatch
 def execute(name,args,m,settings=None):
  fixture.clear();fixture.update(settings or {})
  try:return ("return",dispatch(name,args,m))
  except StopAtOriginalOperation as stop:return (stop.label,stop.arguments)
 def record(label,values):
  counts[label]+=1;transcript.append([label,values])
 # Bind routes execute the actual complete incoming_bind and incoming_drop_value
 # bodies. The original typed reference retain/release boundaries have explicit
 # integer state; no opaque success stub is substituted.
 for kind,source,storage,version,refs in itertools.product((0,1,2,3,4,(1<<64)-1),(0,2),(0,17),(0,23),(0,1,65535)):
  m=Memory({dp(2)+528:refs,sp(17)+40:10,vp(23)+24:10})
  before=dict(m);result=execute("incoming_bind",[0,1,storage,version,5,kind,source],m)
  valid=kind in (1,2,3) and source and storage and version and refs<65535
  p.need(result==("return",1 if valid else 0),"exact bind ownership-domain result")
  if valid:
   want=dict(before);want.update({dp(2)+528:refs+1,sp(17)+40:11,vp(23)+24:11,
    dp(1)+448:storage,dp(1)+456:version,dp(1)+464:5,dp(1)+472:kind,dp(1)+488:source})
   p.need({k:v for k,v in m.items() if v}=={k:v for k,v in want.items() if v},"complete bind writes and exact reference actions")
   p.need(execute("incoming_drop_value",[0,1],m)==("return",1),"actual complete drop")
   p.need({k:v for k,v in m.items() if v}=={k:v for k,v in before.items() if v},
    "owned view release balances every actual modeled reference with no extra Version write")
  else:
   errno=8 if kind in (1,2,3) and source and storage and version else 9
   p.need(m[0]==errno and {k:v for k,v in m.items() if k and v}=={k:v for k,v in before.items() if v},
    "invalid bind rejects before any reference or descriptor mutation")
  record("bind_and_release",[kind,source,storage,version,refs,bool(valid)])
 # Each alias copies the original Storage/Version/offset/stride bytes and keeps
 # the original requested TensorImpl source. Only the owned-view class survives
 # an alias-only edge; a borrowed alias remains borrowed.
 for actual_kind,requested_kind in itertools.product((1,2,3),(1,2,3)):
  m=Memory({dp(1)+448:17,dp(1)+456:23,dp(1)+464:5,dp(1)+472:actual_kind,dp(1)+488:2})
  strides=(1,32,0,128)
  for i,v in enumerate(strides):m[dp(1)+496+8*i]=v
  p.need(execute("incoming_describe_alias",[0,1,requested_kind,4],m)==("return",1),"whole alias description executes")
  want_kind=3 if actual_kind==3 and requested_kind in (2,3) else requested_kind
  got=[m[at] for at in range(3808,3888,8)]
  p.need(got==[1,17,23,5,4,want_kind,*strides],"alias carries view provenance without changing original TensorImpl source")
  record("alias_provenance",[actual_kind,requested_kind,want_kind])
 # Existing InputBuffer source body is byte-for-byte unchanged. Ordinary owned
 # values keep every original dense, logical-reference, Storage-reference and
 # consumed-source-cache gate. Owned views can never choose this in-place path.
 for kind,same,logical,dense,tc,tp,consumed,sc,sv,delta in itertools.product(
   (1,2,3),(0,1),(0,1,2),(0,1),(0,1),(0,1),(0,1),(0,1),(0,1),(-1,0,1)):
  origin=1 if same else 2;expected_refs=1+tc+tp+(0 if same or not consumed else sc+sv)
  refs=expected_refs+delta
  if refs<1:continue
  m=Memory({dp(1)+472:kind,dp(1)+488:origin,dp(origin)+528:logical,dp(1)+448:17,
   dp(1)+256:tc,dp(1)+536:17,dp(1)+552:tp,dp(1)+560:17,sp(17)+40:refs})
  if not same:
   m.update({dp(2)+448:0 if consumed else 17,dp(2)+256:sc,dp(2)+536:17,
    dp(2)+552:sv,dp(2)+560:17})
  actual=execute("incoming_can_accumulate",[0,1],m,dict(dense=dense))
  expected=int(kind==2 and logical==1 and dense and refs==expected_refs)
  p.need(actual==("return",expected),"unchanged complete InputBuffer reuse decision for owned versus owned-view Storage")
  record("temporary_merge",[kind,same,logical,dense,tc,tp,consumed,sc,sv,refs,expected])
 # Stop precisely at the unchanged original adopt/copy primitive. These
 # boundary decisions are not claims of executing the entire Owner allocator.
 for function in ("gradient_accumulate","history_accumulate_source"):
  for kind,existing,logical,layout,requires in itertools.product((1,2,3),(0,1),(0,1,2),(0,1),(0,1)):
   target=1;value=1 if function=="gradient_accumulate" else 2;origin=3
   m=Memory({dp(target)+32:requires,dp(target)+360:existing,dp(value)+448:17,
    dp(value)+472:kind,dp(value)+488:origin,dp(origin)+528:logical})
   args=[0,target] if function=="gradient_accumulate" else [0,target,value]
   result=execute(function,args,m,dict(layout=layout))
   expected=("return" if not requires else "adopt" if not existing and kind in (2,3) and logical==1 and layout
    else "copy_or_existing_accumulation")
   p.need(result[0]==expected,"original first-gradient TensorImpl/layout steal semantics for owned views")
   p.need(m[0]==0,"decision prefix never adjusts Version or errno")
   record(function,[kind,existing,logical,layout,requires,result[0]])
 # The scatter/reduce body changes only its incoming classification constant:
 # no arithmetic, layout, per-contribution Version action or other instruction.
 old=p.read(HERE/"original-dview_construct_incoming.hepta")
 before=b'  v570:u64 = const() {"value":2}\n'
 after=b'  v570:u64 = const() {"value":3}\n'
 p.need(old.count(before)==1 and bodies["dview_construct_incoming"]==old.replace(before,after,1),
  "complete original scatter arithmetic and real Version increments remain unchanged")
 encoded=(json.dumps(transcript,separators=(",",":"))+"\n").encode()
 return dict(status="PASS_ACTUAL_HIA_OWNERSHIP_DECISIONS_ON_EXPLICIT_SYNTHETIC_BOUNDARIES",
  source_sha256=p.sha(candidate),cases=sum(counts.values()),counts=dict(counts),transcript_sha256=p.sha(encoded),
  unchanged_interpreter_sha256=INTERPRETER,original_run_AST_sha256=p.sha(function_ast.encode()),
  executed_actual_HIA_functions=sorted(EXECUTED),complete_source_body_sha256={n:p.sha(bodies[n]) for n in sorted(EXECUTED)},
  modeled_original_boundary_names=list(BOUNDARIES),boundary_call_counts=dict(calls),
  source_control_only=True,native_executed=False,Torch_executed=False,
  whole_Owner_allocator_executed=False,instantaneous_native_state_observed=False,
  numerical_qualification_transferred=False)
