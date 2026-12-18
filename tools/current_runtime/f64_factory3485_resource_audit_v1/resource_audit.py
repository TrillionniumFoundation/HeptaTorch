"""Final3485 resource-audit source proof; original numeric and Owner gates remain mandatory."""
import argparse,ast,gzip,hashlib,itertools,json,os,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE="8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f"
CANONICAL="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
ORIGINAL_AUDIT="75c8cf23b45148dfe134f88392b636893acd1f667487c168bc8ddf08a347f643"
MACHINE_BEFORE=b'        if at == 4088:\n'
MACHINE_AFTER=(b'        if at == 0:\n'
 b'            value = guard.Symbol("original-complete-error-word")\n'
 b'            origin = "entire original state error word, all unsigned64 values"\n'
 b'        elif at == 4088:\n')
def need(v,m):
 if not v:raise ValueError("final3485 resource audit: "+m)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return dict(bytes=len(b),sha256=sha(b))
INPUTS_SHA="e784519dbdee29ea89adc8352b6ae8523475cfb4adde986fbb296282e38a4dc5"
def configuration():
 raw=(HERE/"inputs.json").read_bytes();need(sha(raw)==INPUTS_SHA,"whole input lock");c=json.loads(raw)
 need(c["schema"]=="heptatorch.final3485.resource-audit-inputs.v1","complete input schema")
 need(c["source"]==SOURCE and c["canonical"]==CANONICAL,"both entire source subjects")
 return c
def source_paths():
 c=configuration()
 return [Path(__file__).resolve(),HERE/"inputs.json",*[HERE/n for n in c["files"]]]
def snapshot(p):
 p=Path(p);a=p.lstat();fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
 need(p.is_absolute() and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical single regular input")
 b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in fields),"stable complete read")
 return dict(path=str(p),**pin(b),physical={k:getattr(z,k) for k in fields})
def basis(name):
 c=configuration();relative="basis/"+name;p=HERE/relative;b=p.read_bytes()
 need(pin(b)==c["files"][relative],"whole original dependency: "+name)
 m=types.ModuleType("final3485_resource_"+name.replace(".","_"));m.__file__=str(p);sys.modules[m.__name__]=m
 proof=None
 if name=="resource_audit_domain.py":
  need(sha(b)==ORIGINAL_AUDIT and b.count(MACHINE_BEFORE)==1,"whole original audit and unique state read")
  derived=b.replace(MACHINE_BEFORE,MACHINE_AFTER,1)
  need(derived.count(MACHINE_AFTER)==1 and derived.replace(MACHINE_AFTER,MACHINE_BEFORE,1)==b,"complete one-edit source inverse")
  oldtree,newtree=ast.parse(b),ast.parse(derived)
  olddefs={x.name:ast.dump(x,include_attributes=False) for x in oldtree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}
  newdefs={x.name:ast.dump(x,include_attributes=False) for x in newtree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}
  need(set(olddefs)==set(newdefs) and [n for n in olddefs if olddefs[n]!=newdefs[n]]==["machine"],"only the explicit full-u64 state reader changes")
  proof=dict(original=pin(b),derived=pin(derived),changed_definitions=["machine"],whole_inverse_exact=True,
   complete_before=MACHINE_BEFORE.decode(),complete_after=MACHINE_AFTER.decode(),error_word_assumed_zero=False)
  b=derived
 exec(compile(b,str(p)+":explicit-full-error-word", "exec",dont_inherit=True,optimize=0),m.__dict__)
 need(pin(p.read_bytes())==c["files"][relative],"same whole original dependency after execution")
 return m,proof

def basic_original_dtype_exclusion(a,actual,guard,name="ranknmmad3128_basic"):
 need(name in ("ranknmmad3128_basic","ranknf64suffix_basic"),"one complete actual basic predicate")
 geometry_name={"ranknmmad3128_basic":"ranknmmad3128_geometry","ranknf64suffix_basic":"ranknf64suffix_geometry"}[name]
 closure={}
 for callee in a.closure(actual,name):
  body=actual[callee];ops={x.decode() for x in a.re.findall(rb'^  \w+:\w+ = ([A-Za-z0-9_.]+)\(',body,a.re.M)}
  need(ops<=a.READONLY_OPS and not a.re.search(rb'buffer\.(?:store|fill|resize)',body),"entire basic predicate closure is read-only: "+callee)
  closure[callee]=dict(**pin(body),operations=sorted(ops),calls=a.calls(body))
 _,entry,blocks=guard.parse(actual[name])
 need(entry=="start" and set(blocks)=={"start","metadata","no"},"complete basic predicate control-flow population")
 need(blocks["start"]==(["start_s","start_node"],[
  '  v1:u64 = call(start_s,start_node) {"function":"'+geometry_name+'"}\n',
  '  v2:u64 = const() {"value":1}\n','  v3:bool = compare.eq(v1,v2)\n',
  '  branch v3 metadata(start_s,start_node) no()\n']),"entire entry admits every geometry result and preserves both arguments")
 need(blocks["no"]==([],['  v271:u64 = const() {"value":0}\n','  ret(v271)\n']),"entire rejected geometry path returns zero")
 rows=[]
 for dtype in (1,2,3):
  unknown=object();state=("state",);node=("node",);descriptor=("descriptor",0)
  params,lines=blocks["metadata"];need(params==["metadata_s","metadata_node"],"same metadata arguments")
  values=dict(zip(params,(state,node)));steps=[];dtype_calls=[];returned=None
  def serial(v):
   return "all values of declared type" if v is unknown else list(v) if type(v) is tuple else v
  for position,line in enumerate(lines):
   ret=a.re.fullmatch(r'  ret\((\w+)\)\n',line)
   if ret:
    need(position==len(lines)-1 and ret[1] in values,"one whole metadata return")
    returned=values[ret[1]];break
   match=guard.ASSIGN.fullmatch(line);need(match is not None,"whole actual metadata SSA instruction")
   target,kind,op=match[1],match[2],match[3];need(target not in values,"unique actual metadata SSA")
   args=tuple(values[x] for x in match[4].split(",") if x);extra=json.loads(match[5]) if match[5] else {}
   if op=="const":
    need(not args and kind=="u64" and set(extra)=={"value"} and type(extra["value"]) is int and 0<=extra["value"]<1<<64,"actual unsigned literal")
    value=extra["value"]
   elif op=="call":
    need(set(extra)=={"function"} and extra["function"] in closure,"every complete read-only callee bound")
    fn=extra["function"];value=unknown
    if fn=="dptr":need(args==(state,node),"same original descriptor lookup");value=descriptor
    elif fn=="getw":
     need(len(args)==2 and args[0]==state,"same actual state for metadata read")
     if args[1]==("descriptor",576):value=dtype
    elif fn=="ranknmmad3128_dtype":
     need(args==(dtype,),"actual dtype word passed unchanged to the entire dtype predicate")
     vm=guard.GuardVM(actual);value=vm.run(fn,args)
     need(value==0,"entire actual dtype predicate excludes original dtype")
     dtype_calls.append(vm.evidence())
   elif op=="int.add.wrap":
    need(len(args)==2 and not extra,"whole offset addition")
    if type(args[0]) is tuple and args[0][0]=="descriptor" and type(args[1]) is int:
     need(0<=args[0][1]+args[1]<=664,"complete descriptor access within original full row")
     value=("descriptor",args[0][1]+args[1])
    elif all(type(v) is int for v in args):value=(args[0]+args[1])&((1<<64)-1)
    else:value=unknown
   elif op=="bit.or":
    need(kind=="u64" and len(args)==2 and not extra,"unsigned bit-or instruction")
    value=(args[0]|args[1]) if all(type(v) is int for v in args) else unknown
   elif op.startswith("compare."):
    need(kind=="bool" and len(args)==2 and not extra and op.split(".")[1] in ("eq","ne","lt","le","gt","ge"),"explicit complete comparison")
    value=guard.compare(op.split(".")[1],*args) if all(type(v) is int for v in args) else unknown
   elif op in ("bool.and","bool.or"):
    need(kind=="bool" and len(args)==2 and not extra and all(type(v) is bool or v is unknown for v in args),"full boolean truth domain")
    if op=="bool.and":value=False if any(v is False for v in args) else True if all(v is True for v in args) else unknown
    else:value=True if any(v is True for v in args) else False if all(v is False for v in args) else unknown
   elif op=="select":
    need(len(args)==3 and not extra and (type(args[0]) is bool or args[0] is unknown),"complete select")
    value=args[1] if args[0] is True else args[2] if args[0] is False else unknown
   else:raise ValueError("unadmitted actual metadata instruction: "+op)
   values[target]=value;steps.append(dict(instruction=line,abstract_result=serial(value)))
  need(returned==0 and type(returned) is int and len(dtype_calls)==1,"every normal metadata execution returns zero")
  rows.append(dict(dtype=dtype,result=0,entire_metadata_instruction_trace=steps,actual_dtype_predicate=dtype_calls[0]))
 return dict(actual=pin(actual[name]),complete_readonly_closure=closure,partitions=rows,
  geometry_result_domain="all normal unsigned64 values",metadata_fields="all original full-u64 words",
  unknown_bitwise_results_overapproximate_all_u64_values=True,concrete_metadata_values_assumed=False,
  normal_result=0,complete_control_flow_covered=True,termination_or_trap_qualification_granted=False,
  original_complete_legal_Owner_geometry_required=True)

def scalar_live_call_domain(a,actual,canonical,guard):
 name="halfclone2806_global_dtype_audit";body=actual[name]
 _,entry,blocks=guard.parse(body)
 need(entry=="b0","whole actual scalar audit entry")
 labels=("b9","b10","b11","b12","b13","b15","b43")
 for label in labels:
  need(a.block(body,label)==a.block(canonical["scalar_previous_dtype_audit"],label),
   "complete original scalar scan guard and counter block: "+label)
 need(blocks["b9"]==(["v46","v47"],[
  '  v49:u64 = const() {"value":1}\n','  jump b10(v46,v47,v49)\n']),"original index starts at one")
 need(blocks["b43"]==(["v362","v363","v364"],[
  '  v366:u64 = const() {"value":1}\n','  v367:u64 = int.add.wrap(v364,v366)\n',
  '  jump b10(v362,v363,v367)\n']),"original index advances by exactly one")
 edges={n:[] for n in blocks};predecessors={n:set() for n in blocks}
 for name2,(_,lines) in blocks.items():
  match=guard.EDGE.fullmatch(lines[-1])
  if match:
   targets=[match[1]] if match[1] else [match[4],match[6]]
   for target in targets:
    need(target in blocks,"whole original target block")
    edges[name2].append(target);predecessors[target].add(name2)
 need(predecessors["b10"]=={"b9","b43"} and predecessors["b17"]=={"b15"},
  "all first entries, backedges and new selector entries accounted for")
 pending=["b14"];after_exit=set()
 while pending:
  n=pending.pop()
  if n in after_exit:continue
  after_exit.add(n);pending.extend(edges[n])
 need(not ({"b10","b17","b43"}&after_exit),"completed scan cannot reenter a row or its selector")
 # All unknown values and callees remain unknown; both branches are followed.
 # The tracked facts come only from the actual bound and live-flag comparisons.
 state=("state",);index=("index",);descriptor=("descriptor",0)
 next_value=("next",);live_value=("live",)
 pending=[("b10",(state,None,index),False,None)];seen=set();visits=[];entries=[];backedges=[]
 while pending:
  label,incoming,bounded,live=pending.pop()
  key=(label,incoming,bounded,live)
  if key in seen:continue
  need(len(seen)<4096,"entire finite original scan provenance partition")
  seen.add(key);params,lines=blocks[label]
  need(len(params)==len(incoming),"complete original block provenance arity")
  values=dict(zip(params,incoming))
  visits.append(dict(block=label,arguments=incoming,index_below_next=bounded,live_nonzero=live))
  if label=="b14":continue
  if label=="b43":
   need(incoming[0]==state and incoming[2]==index and bounded,
    "every taken backedge preserves the original bounded index before the one increment")
   backedges.append(dict(arguments=incoming,index_below_next=True));continue
  if label=="b17":
   need(incoming[0]==state and incoming[2:]==(index,descriptor) and bounded and live is True,
    "every added selector receives the original node below NEXT and its live descriptor")
   entries.append(dict(arguments=incoming,index_below_next=True,live_nonzero=True))
  for position,line in enumerate(lines):
   ret=a.re.fullmatch(r'  ret\((\w+)\)\n',line)
   if ret:
    need(position==len(lines)-1,"whole return terminator");break
   edge=guard.EDGE.fullmatch(line)
   if edge:
    need(position==len(lines)-1,"whole original edge terminator")
    if edge[1]:
     args=tuple(values[x] for x in edge[2].split(',') if x)
     pending.append((edge[1],args,bounded,live))
    else:
     condition=values[edge[3]]
     choices=(condition,) if type(condition) is bool else (False,True)
     for choice in choices:
      target,spelling=(edge[4],edge[5]) if choice else (edge[6],edge[7])
      args=tuple(values[x] for x in spelling.split(',') if x)
      known_bound,known_live=bounded,live
      if condition==("below-next",):known_bound=choice
      if condition==("live-nonzero",):known_live=choice
      if type(condition) is tuple:
       args=tuple(choice if v==condition else v for v in args)
      pending.append((target,args,known_bound,known_live))
    break
   match=guard.ASSIGN.fullmatch(line);need(match is not None,"every complete original scan SSA")
   target,kind,op=match[1],match[2],match[3]
   need(target not in values,"unique original block SSA")
   args=tuple(values[x] for x in match[4].split(',') if x);extra=json.loads(match[5]) if match[5] else {}
   value=None
   if op=="const":
    need(not args and set(extra)=={"value"},"entire literal instruction");value=extra["value"]
   elif op=="call":
    need(set(extra)=={"function"},"one actual direct callee")
    if extra["function"]=="dptr" and args==(state,index):value=descriptor
    elif extra["function"]=="getw" and args==(state,8):value=next_value
    elif extra["function"]=="getw" and args==(state,("descriptor",304)):value=live_value
   elif op=="int.add.wrap":
    need(len(args)==2 and not extra,"whole original addition")
    if type(args[0]) is tuple and args[0][0]=="descriptor" and type(args[1]) is int:
     value=("descriptor",args[0][1]+args[1])
    elif all(type(x) is int for x in args):value=(args[0]+args[1])&((1<<64)-1)
   elif op.startswith("compare."):
    need(len(args)==2 and kind=="bool" and not extra,"whole original comparison")
    if op=="compare.lt" and args==(index,next_value):value=("below-next",)
    elif op=="compare.ne" and args==(live_value,0):value=("live-nonzero",)
    elif all(type(x) is int for x in args):value=guard.compare(op.split('.')[1],*args)
   elif op in ("bool.and","bool.or"):
    need(len(args)==2 and kind=="bool" and not extra,"whole original boolean operation")
    if op=="bool.and":value=False if any(x is False for x in args) else True if all(x is True for x in args) else None
    else:value=True if any(x is True for x in args) else False if all(x is False for x in args) else None
   elif op=="select":
    need(len(args)==3 and not extra,"whole original select")
    value=args[1] if args[0] is True else args[2] if args[0] is False else None
   else:
    need(op in a.READONLY_OPS,"only original explicit numeric provenance operations")
   values[target]=value
 need(entries and backedges,"both original live selector and complete bounded scan recurrence reached")
 return dict(actual_function=pin(body),whole_original_scan_blocks={n:a.block(body,n).decode() for n in labels},
  complete_provenance_states=visits,selector_entries=entries,backedges=backedges,
  invariant="1 <= index < NEXT <= 65536 and live != 0 at every b17 entry",
  initialization=1,increment=1,maximum_original_next=65536,increment_wraps=False,
  all_original_paths_including_dead_rows_preserved=True,original_live_flag_domain=[0,1],
  original_sequential_complete_Owner_state_required=True,production_body_modified=False)


def live_original_validator(a,actual,canonical,guard,partition,caller):
 name="rankn_previous_valid";body=actual[name]
 need(a.renamed(body,name,"valid")==canonical["valid"] and pin(canonical["valid"])==dict(
  bytes=1229,sha256="7f6005273de26583ef62f23ea37b8801cc9b2bea02092d94f7901b923c455891"),
  "entire original validator body and name inverse")
 need(caller["invariant"]=="1 <= index < NEXT <= 65536 and live != 0 at every b17 entry"
  and caller["all_original_paths_including_dead_rows_preserved"],"whole original caller establishes the live scan relation")
 state,node,descriptor,fields,geometry=a.symbols(guard,1)
 error=guard.Symbol("original-complete-error-word")
 next_value=guard.Symbol("original-next-descriptor",minimum=1,maximum=65536)
 original_compare=guard.compare
 def relational_compare(operation,left,right):
  if operation=="ge" and left==node and right==next_value:return False
  return original_compare(operation,left,right)
 def factory():
  def dptr(args):need(args==(state,node),"same complete live scanned node");return descriptor
  def getw(args):
   if args==(state,0):return error
   if args==(state,8):return next_value
   need(args==(state,guard.add(descriptor,304)),"only the source-admitted live flag");return 1
  return guard.GuardVM(actual,readers={"dptr":dptr,"getw":getw},max_steps=256)
 def check(value,vm):
  expected=0 if guard.compare("ne",error,0) else 1
  need(value==expected and all(c["function"] in ("dptr","getw") for c in vm.calls),
   "original live validator preserves every error word and never reaches terror or any write")
  return dict(value=value,state_error_assumed_zero=False,ordered_writes=[])
 try:
  guard.compare=relational_compare
  proof=partition.complete(guard,factory,name,(state,node),check,maximum_leaves=4,maximum_attempts=15)
 finally:guard.compare=original_compare
 need(proof["leaf_count"]==2,"both complete zero/nonzero error partitions checked")
 return dict(actual=pin(body),complete_original=pin(canonical["valid"]),whole_name_inverse=True,
  caller_invariant=caller["invariant"],known_comparison=dict(operation="ge",left="index",right="NEXT",result=False,
   justification="complete unchanged scalar scan provenance and bounded induction"),
  private_guard_relation_explicit=True,shared_guard_source_modified=False,
  normal_return="0 if the complete original error word is nonzero, otherwise1",proof=proof,
  no_invalid_row_or_original_error_control_filtered=True)


def additional_predicates(a,actual,canonical,guard,partition):
 caller=scalar_live_call_domain(a,actual,canonical,guard)
 valid=live_original_validator(a,actual,canonical,guard,partition,caller)
 rows=[];summaries={};basic=basic_original_dtype_exclusion(a,actual,guard)
 suffix_basic=basic_original_dtype_exclusion(a,actual,guard,"ranknf64suffix_basic")
 for root in ("ranknmmad3128_geometry","ranknf64suffix_geometry"):
  functions={}
  for name in a.closure(actual,root):
   body=actual[name];ops={x.decode() for x in a.re.findall(rb'^  \w+:\w+ = ([A-Za-z0-9_.]+)\(',body,a.re.M)}
   need(ops<=a.READONLY_OPS and not a.re.search(rb'buffer\.(?:store|fill|resize)',body),"complete added geometry closure is read-only: "+name)
   functions[name]=dict(**pin(body),operations=sorted(ops),calls=a.calls(body))
  summaries[root]=dict(actual=pin(actual[root]),complete_readonly_closure=True,functions=functions,
   all_normal_unsigned64_results_allowed=True,no_success_value_assumed=True,
   original_complete_legal_Owner_geometry_required=True,termination_or_trap_qualification_granted=False)
 for dtype,family in itertools.product((1,2,3),(0,217,220,1)):
  state,node,descriptor,fields,geometry=a.symbols(guard,dtype)
  fields[304]=1
  def factory():
   def basic_zero(args):
    need(args==(state,node),"complete proved basic predicate receives unchanged arguments")
    return 0
   def original_valid(args):
    need(args==(state,node),"proved original validator receives the exact scanned node")
    return 0 if guard.compare("ne",guard.Symbol("original-complete-error-word"),0) else 1
   return a.machine(actual,guard,state,node,descriptor,fields,geometry,family=family,
    readonly_summaries=summaries,delegates={"ranknmmad3128_basic":basic_zero,"ranknf64suffix_basic":basic_zero,
     "rankn_previous_valid":original_valid})
  def check(value,vm):
   need(value==0,"new actual dtype selector rejects the entire original non-F32 domain")
   return dict(value=0,source_reads=vm.source_reads,state_writes=0)
  result=partition.complete(guard,factory,"ranknmmad3128_audit_dtype",(state,node),check,
   maximum_leaves=1024,maximum_attempts=4095)
  rows.append(dict(dtype=dtype,family_class=family,root="ranknmmad3128_audit_dtype",**result))
 return dict(partitions=rows,complete_cases=12,completed_leaves=sum(x["leaf_count"] for x in rows),
  unfinished_branches=0,discarded_branches=0,normal_result=0,source_subject="actual final3485 body",
  complete_readonly_geometry_summaries=summaries,complete_actual_basic_exclusion=basic,
  complete_actual_suffix_basic_exclusion=suffix_basic,
  complete_live_scan_caller=caller,complete_original_live_validator=valid)

def new_scalar_continuations(a,actual,canonical,guard,partition):
 name="halfclone2806_global_dtype_audit"
 inverse=a.inverse_body(actual,canonical,name,"scalar_previous_dtype_audit",("b17",),("f64ad_legacy","strict_leaf"))
 need(a.block(actual[name],"b15")==a.block(canonical["scalar_previous_dtype_audit"],"b15"),"dtype0 still skips all added selectors")
 step,cut=a.cut_delegate(actual[name],"b18","original_scalar_continuation")
 bodies=dict(actual,**{name:step});rows=[]
 for dtype,family in itertools.product((1,2,3),(0,217,220,1)):
  state,node,descriptor,fields,geometry=a.symbols(guard,dtype)
  fields[304]=1
  prior=guard.Symbol("original-accumulated-error");returned=guard.Symbol("unchanged-original-scalar-continuation-return")
  def factory():
   calls=[]
   def excluded(args):
    need(args==(state,node),"proved exclusion receives every original argument")
    return 0
   def continuation(args):
    need(len(args)==5 and args[:4]==(state,prior,node,descriptor),"all four original continuation arguments")
    calls.append(args);return returned
   vm=a.machine(bodies,guard,state,node,descriptor,fields,geometry,family=family,
    delegates={"ranknmmad3128_audit_dtype":excluded,"u1542_rankn_adview_admit":excluded,"original_scalar_continuation":continuation})
   vm.continuations=calls;return vm
  def check(value,vm):
   need(value==returned and len(vm.continuations)==1,"one unchanged continuation and return")
   expected=guard.compare("ne",fields[32],0) or guard.compare("ne",fields[384],0)
   need(vm.continuations[0][4]==expected,"original full requires/binding rejection unchanged")
   return dict(arguments=vm.continuations[0],return_value=returned,ordered_state_writes=[])
  rows.append(dict(dtype=dtype,family_class=family,**partition.complete(guard,factory,name,(state,prior,node,descriptor),
   check,entry="b17",maximum_leaves=64,maximum_attempts=255)))
 return dict(whole_body_inverse=inverse,continuation_cut=cut,partitions=rows,complete_cases=12,
  all_original_counter_loops_and_writes_retained=True,reset_field=616,count_field=600,
  dtype0_whole_original_branch_retained=True,actual_live_scan_relation_separately_proved=True)

def actual_scalar_dispatch(a,actual,guard,partition):
 targets=("ua2019_scalar_previous_dtype_audit","ua2077_scalar_previous_dtype_audit","halfclone2806_global_dtype_audit")
 rows=[]
 for family in (0,217,220,1):
  state=guard.Symbol("original-state");returned=guard.Symbol("complete-original-scalar-result")
  expected=targets[1] if family==217 else targets[0] if family==220 else targets[2]
  def factory():
   def getw(args):
    need(args==(state,4088),"same actual family state read");return family
   def delegate(name):
    def call(args):
     need(args==(state,),"unchanged scalar audit state argument");return returned
    return call
   return guard.GuardVM(actual,readers={"getw":getw},inline=("ua_family","f64ad_previous_scalar_previous_dtype_audit"),
    delegates={n:delegate(n) for n in targets})
  def check(value,vm):
   calls=[r for r in vm.calls if r["function"] in targets]
   need(value==returned and len(calls)==1 and calls[0]["function"]==expected,"one actual scalar target with original return")
   return dict(target=expected,all_arguments_preserved=True,original_result_preserved=True,complete_calls=vm.calls)
  rows.append(dict(family=family,**partition.complete(guard,factory,"scalar_previous_dtype_audit",(state,),check)))
 return dict(actual_dispatches=rows,required_original_family_domain=[0,217,220],additional_other_value_control=1,
  original_family_state_proof_separately_required=True,previous_global_audit_not_substituted_for_actual=True)

def retained_scalar_dispatch(a,actual,guard,partition):
 raw=(HERE/"basis/resource-audit-pins.json.gz").read_bytes();old=json.loads(gzip.decompress(raw))
 name="scalar_previous_dtype_audit";before=b'{"function":"halfclone2806_global_dtype_audit"}'
 after=b'{"function":"f64ad_global_dtype_audit"}'
 body=actual[name];need(body.count(before)==1,"one actual additional global target")
 restored=body.replace(before,after,1)
 need(pin(restored)==old["actual_functions"][name] and restored.replace(after,before,1)==body,"whole original scalar dispatcher recovered")
 for n in ("ua_family","f64ad_previous_scalar_previous_dtype_audit"):
  need(pin(actual[n])==old["actual_functions"][n],"whole retained original dispatch helper: "+n)
 historical=dict(actual,**{name:restored})
 proof=a.scalar_dispatch(historical,guard,partition)
 return dict(scope="explicit restored historical dispatcher only",actual=pin(body),historical=pin(restored),
  full_body_inverse=True,original_predicate_executed=True,actual_dispatch_not_substituted=True,proof=proof)

def prove(actual,canonical,template):
 config=configuration();paths=source_paths();before={str(p):snapshot(p) for p in paths}
 for name,expected in config["files"].items():need(pin((HERE/name).read_bytes())==expected,"entire dependency: "+name)
 data=gzip.decompress((HERE/"source-pins.json.gz").read_bytes());pins=json.loads(data)
 need(pin(data)==config["source_pin_manifest"],"complete current function census manifest")
 for label,bodies,count in (("actual",actual,3485),("canonical",canonical,800)):
  census={n:pin(b) for n,b in sorted(bodies.items())}
  need(len(census)==count and census==pins[label+"_functions"],"whole "+label+" population and every body")
 need(pin(template)==config["files"]["basis/audit.hepta"],"whole original audit template")
 a,adapter=basis("resource_audit_domain.py");partition,_=basis("fe_partition.py")
 guard=partition.load_guard(HERE/"basis/bounded_guard.py");oldreader,_=basis("command_routes_basis.py")
 lookup,_=basis("resource_lookup_domain.py");owner,_=basis("resource_owner_domain.py")
 need(callable(owner.certify_owner_domain),"complete independent Owner reader still required")
 result=dict(schema="heptatorch.final3485.resource-audit-source-domain.v1",
  status="PASS_FINAL3485_RESOURCE_AUDIT_CONDITIONAL_SOURCE_DOMAIN",
  actual_source_sha256=SOURCE,canonical_source_sha256=CANONICAL,
  actual_functions=3485,historical_functions=800,explicit_machine_adapter=adapter,
  historical_template_proof=a.historical_template_proof(actual,canonical,template,oldreader),
  complete_body_inverses=a.complete_inverses(actual,canonical,template),
  complete_readonly_geometry=a.geometry_readonly(actual),
  actual_predicate_exclusions=a.predicate_exclusions(actual,guard,partition),
  additional_actual_dtype_selector_exclusions=additional_predicates(a,actual,canonical,guard,partition),
  original_scalar_continuations=a.scalar_continuations(actual,canonical,guard,partition),
  added_scalar_continuations=new_scalar_continuations(a,actual,canonical,guard,partition),
  actual_history_wrapper=a.public_scan_and_history(actual,canonical,guard,partition),
  complete_private_lookup_equivalence=a.private_returns(actual,canonical,guard,partition,oldreader),
  restored_historical_scalar_dispatch=retained_scalar_dispatch(a,actual,guard,partition),
  actual_scalar_dispatch=actual_scalar_dispatch(a,actual,guard,partition),
  complete_F64_Half_audit_scans=a.complete_audit_scans(actual,guard,partition),
  original_binary_graph_domain=a.binary_original_graph_domain(actual,canonical,guard,partition),
  complete_original_lookup_equivalence=lookup.prove(actual,canonical,guard,partition),
  mandatory_actual_owner_domain=dict(module="resource_owner_domain.py",
   sha256=config["files"]["basis/resource_owner_domain.py"]["sha256"],
   every_original_full_owner_required=True,all_eight_tables_and_all_descriptor_rows=True,
   includes_zero_span_rows=True,relative_byte_offsets=[0,1<<30],excluded_graph_operation=81,
   dtypes=[0,1,2,3],ranks=[0,4],public_flags=[0,1],
   original_owner_implies_all_added_bounds=False,observations_executed_by_this_checker=False),
  required_original_recipe_source_manifest_sha256="863e4cc4a101d6280c8cfc69090e1097bcd6e0df7f9c8508a3c74a39d2e0b96a",
  original_7_recipes_all_numeric_owner_allocation_and_failure_assertions_still_required=True,
  actual_family_state_proof_separately_required=True,audit_source_proof_complete=True,
  native_executed=False,Torch_executed=False,numerical_qualification_transferred=False,
  full_resource7_qualification_complete=False,full_pytorch_rewrite_complete=False)
 after={str(p):snapshot(p) for p in paths}
 need(before==after,"all original and added complete source inputs physically unchanged")
 result.update(checker_sources_before=before,checker_sources_after=after)
 return result

def resource_half_audit_path(actual,canonical,rt,bind):
 template=rt.read(HERE.parent/"half_view_owner_audit/geometry_v2/audit.hepta",bind=bind)
 for p in source_paths():bind(p)
 return prove(actual,canonical,template)

def certify_owner_domain(snapshot_value):
 owner,_=basis("resource_owner_domain.py")
 return owner.certify_owner_domain(snapshot_value)

def write_report(path,value):
 need(not path.exists(),"fresh full report path")
 h=hashlib.sha256();size=0
 with gzip.open(path,"xb",compresslevel=6) as f:
  for text in json.JSONEncoder(sort_keys=True,indent=2,allow_nan=False).iterencode(value):
   b=text.encode();f.write(b);h.update(b);size+=len(b)
  f.write(b"\n");h.update(b"\n");size+=1
 actual=hashlib.sha256();count=0
 with gzip.open(path,"rb") as f:
  while b:=f.read(1<<20):actual.update(b);count+=len(b)
 need(size==count and h.hexdigest()==actual.hexdigest(),"entire encoded JSON and complete gzip CRC/EOF")
 path.chmod(0o644)
 return dict(compressed=snapshot(path),complete_json=dict(bytes=size,sha256=h.hexdigest()),full_crc_read=True)

def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 for n in ("actual","canonical","template","output"):p.add_argument("--"+n,type=Path,required=True)
 args=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
  and sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12),"asserted isolated original CPython3.12")
 paths=[args.actual,args.canonical,args.template,*source_paths()]
 before={str(p):snapshot(p) for p in paths}
 actual=args.actual.read_bytes();canonical=args.canonical.read_bytes();template=args.template.read_bytes()
 need(sha(actual)==SOURCE and sha(canonical)==CANONICAL,"both complete source files")
 a,_=basis("resource_audit_domain.py")
 result=prove(a.functions(actual),a.functions(canonical),template)
 after={str(p):snapshot(p) for p in paths};need(before==after,"entire CLI inputs unchanged")
 result.update(whole_inputs_before=before,whole_inputs_after=after,all_inputs_unchanged=True)
 record=write_report(args.output,result)
 print(json.dumps(dict(status=result["status"],functions=3485,
  original_predicate_partitions=len(result["actual_predicate_exclusions"]["partitions"]),
  additional_predicate_partitions=len(result["additional_actual_dtype_selector_exclusions"]["partitions"]),
  original_predicate_leaves=result["actual_predicate_exclusions"]["completed_leaves"],
  additional_predicate_leaves=result["additional_actual_dtype_selector_exclusions"]["completed_leaves"],
  report=record),sort_keys=True))
if __name__=="__main__":main()
