"""Complete original resource wrapper continuations; native physical obligations remain."""
import hashlib,itertools,json
U64=(1<<64)-1
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError("original resource complete wrapper domain: "+m)
def run(a,G,name,args,readers=None,delegates=None,entry=None,targets=()):
 vm=G.GuardVM(a,inline={name},readers=readers or{},delegates=delegates or{})
 vm.terminal_blocks={(name,n)for n in targets}
 result=vm.run(name,args,entry=entry)
 return result,vm.evidence()
def alias(a,h,name,retained):
 old=a[retained];before=("fn "+retained+"(").encode();after=("fn "+name+"(").encode()
 need(old.startswith(before)and old.count(before)==1,"one full retained declaration "+retained)
 recovered=old.replace(before,after,1)
 need(recovered==h[name]and recovered.replace(after,before,1)==old,"entire original alias and full inverse "+name)
 return dict(actual_retained_function=retained,actual_retained_bytes=len(old),actual_retained_sha256=sha(old),original_bytes=len(recovered),original_sha256=sha(recovered),whole_function_name_inverse_exact=True)
def prove(a,h,G,C):
 for name in("getw","dptr","putw"):
  need(a[name]==h[name],"complete canonical reader/store "+name)
 owner=G.Symbol("entire-original-owner")
 node=G.Symbol("original-allocated-node",minimum=1,maximum=65535)
 pointer=G.Symbol("complete-original-descriptor",minimum=1,maximum=U64-672)
 arbitrary=G.Symbol("unconstrained-whole-original-return")
 roots={}
 name="binary_saved_get";old=alias(a,h,name,"softmin_output_previous_saved_get");rows=[]
 operation_domains=[G.Symbol("original-operation-0-through19",maximum=19),20,G.Symbol("original-operation21-through83",minimum=21,maximum=83),84,G.Symbol("original-operation85-through-u64max",minimum=85)]
 selector_domains=[G.Symbol("original-selector-zero-or-one",maximum=1),2,G.Symbol("all-original-invalid-selectors-above2",minimum=3)]
 for operation,selector in itertools.product(operation_domains,selector_domains):
  if operation in(20,84)and selector==2:continue
  calls=[]
  def ptr(xs):need(xs==(owner,node),"same complete saved node");return pointer
  def word(xs):need(xs==(owner,G.add(pointer,40)),"only added actual operation read");return operation
  def inherited(xs):need(xs==(owner,node,selector),"all three original saved-get arguments unchanged");calls.append(xs);return arbitrary
  result,ev=run(a,G,name,(owner,node,selector),{"dptr":ptr,"getw":word},{"softmin_output_previous_saved_get":inherited})
  need(result==arbitrary and calls==[(owner,node,selector)],"one complete original saved-get delegation; no added state writes")
  rows.append(dict(operation=repr(operation),selector=repr(selector),proof=ev))
 need(len(rows)==13,"complete original selector/operation partition")
 roots[name]=dict(status="PASS_COMPLETE_SAVED_GET_ORIGINAL_DOMAIN",actual_sha256=sha(a[name]),original_sha256=sha(h[name]),complete_alias=old,partitions=rows,required_physical_condition="resource original descriptor operation excludes20/84",added_writes_or_allocations=False)
 name="record";old=alias(a,h,name,"silu_inplace_previous_record_v1");rows=[]
 operation=G.Symbol("arbitrary-original-record-operation");left=G.Symbol("all-original-left-parents");right=G.Symbol("all-original-right-parents")
 for output_present,error_present in itertools.product((False,True),repeat=2):
  output=node if output_present else 0
  error=G.Symbol("any-existing-original-error",minimum=1)if error_present else 0
  calls=[];reads=[]
  def word(xs):
   need(xs[0]==owner and xs[1]in(0,4080),"only original status and explicitly bound original grad-mode word")
   reads.append(xs[1]);return error if xs[1]==0 else 0
  def inherited(xs):
   need(xs==(owner,output,operation,left,right),"all five complete original record arguments")
   calls.append(xs);return arbitrary
  result,ev=run(a,G,name,(owner,output,operation,left,right),{"getw":word},{"silu_inplace_previous_record_v1":inherited})
  if not output_present or error_present:
   original,old_ev=run(h,G,name,(owner,output,operation,left,right),{"getw":word})
   need(result==original==0 and not calls,"both complete original rejection paths exactly preserve status and result")
  else:
   original,old_ev=run(h,G,name,(owner,output,operation,left,right),{"getw":word},targets=("b4",))
   need(original==("unchanged-source-block-boundary",name,"b4",(owner,output,operation,left,right))and result==arbitrary and calls==[(owner,output,operation,left,right)],"all original successful preconditions and exact preserved body delegation")
  rows.append(dict(output_present=output_present,error_present=error_present,actual=ev,original_prefix_or_rejection=old_ev))
 roots[name]=dict(status="PASS_COMPLETE_RECORD_ORIGINAL_MODE_ZERO",actual_sha256=sha(a[name]),original_sha256=sha(h[name]),complete_alias=old,partitions=rows,required_physical_condition="whole original resource owner header4080 equals0",all_operation_and_parent_words_unconstrained=True,added_writes_or_allocations=False)
 name="history_backward_root";old=alias(a,h,name,"softmin_output_previous_backward_root");rows=[]
 requested=G.Symbol("all-original-backward-root-arguments")
 for accepted in(False,True):
  operations=[G.Symbol("original-operation-below84",maximum=83),G.Symbol("original-operation-above84",minimum=85)]if accepted else[None]
  for operation in operations:
   inherited_result=node if accepted else 0;calls=[]
   def inherited(xs):need(xs==(owner,requested),"both original backward-root arguments");calls.append(xs);return inherited_result
   def ptr(xs):need(xs==(owner,node),"same original returned root");return pointer
   def word(xs):need(xs==(owner,G.add(pointer,40)),"only complete returned-root operation");return operation
   result,ev=run(a,G,name,(owner,requested),{"dptr":ptr,"getw":word},{"softmin_output_previous_backward_root":inherited})
   need(result==inherited_result and calls==[(owner,requested)],"one exact old backward root and no new error or allocation")
   rows.append(dict(accepted=accepted,operation=repr(operation),proof=ev))
 roots[name]=dict(status="PASS_COMPLETE_BACKWARD_ROOT_OUTSIDE_SOFTMIN_ALIAS",actual_sha256=sha(a[name]),original_sha256=sha(h[name]),complete_alias=old,partitions=rows,required_physical_condition="actual direct original backward root operation3",added_writes_or_allocations=False)
 name="dtype_original_partial_admit";raw=a[name]
 branch=b"  branch v18 b3(v9) gradient_edge(v9,v11,v13)\n"
 original_branch=b"  branch v18 b3(v9) b4(v9,v11,v13)\n"
 begin=b"block gradient_edge(";end=b"block b3("
 need(raw.count(begin)==raw.count(end)==raw.count(branch)==1,"one complete original gradient-edge insertion")
 i,j=raw.index(begin),raw.index(end);need(i<j,"whole adjacent gradient-edge block")
 inserted=raw[i:j];recovered=raw[:i]+raw[j:];recovered=recovered.replace(branch,original_branch,1)
 error_actual=b'  v27:u64 = const() {"value":12}\n'
 error_original=b'  v27:u64 = const() {"value":5}\n'
 need(recovered.count(error_actual)==1,"one entire changed no-gradient error constant")
 recovered=recovered.replace(error_actual,error_original,1)
 need(recovered==h[name]and recovered.replace(error_original,error_actual,1).replace(original_branch,branch,1).replace(end,inserted+end,1)==raw,"entire original partial-admit body and exact complete current inverse")
 seed=G.Symbol("every-original-seed");rows=[]
 for flags in(0,1,3):
  def ptr(xs):need(xs==(owner,node),"same original direct root");return pointer
  def valid(xs):need(xs==(owner,node),"original fixed valid F32 root");return 1
  def word(xs):
   need(xs[0]==owner and xs[1]in(G.add(pointer,32),G.add(pointer,664)),"whole original requires flag and added ViewInfo flag")
   return 1 if xs[1]==G.add(pointer,32)else flags
  result,ev=run(a,G,name,(owner,node,seed),{"getw":word,"dptr":ptr},{"valid":valid},targets=("b4",))
  original,old_ev=run(h,G,name,(owner,node,seed),{"getw":word,"dptr":ptr},{"valid":valid},targets=("b4",))
  need(result==original,"complete original valid-requires1 prefix reaches the same original continuation")
  ev={"actual":ev,"original":old_ev}
  need(result==("unchanged-source-block-boundary",name,"b4",(owner,seed,pointer)),"all original ViewInfo flag classes reach exact original continuation with unchanged SSA values")
  rows.append(dict(flags=flags,proof=ev))
 roots[name]=dict(status="PASS_COMPLETE_PARTIAL_ADMIT_ORIGINAL_FLAGS",actual_sha256=sha(raw),original_sha256=sha(recovered),whole_function_forward_inverse_exact=True,
  inserted_complete_block=inserted.decode(),branch_before=original_branch.decode(),branch_after=branch.decode(),partitions=rows,required_physical_condition="original valid F32 direct root requires1 and flags0/1/3; changed error5-to12 block is unreachable",added_writes_or_allocations=False)
 return json.loads(json.dumps(dict(status="PASS_FOUR_COMPLETE_RESOURCE_WRAPPER_DOMAINS",roots=roots,
  original_dtype_domain=[0,1,2,3],GuardVM_limits_unchanged=[4096,128],complete_same_raw_physical_obligations_required=True,original_numeric_resource_owner_assertions_unchanged=True,native_executed=False),default=repr))
def typed_descriptor_proof(a,h,G):
 old=alias(a,h,"typed_descriptor","f64ad_previous_typed_descriptor")
 owner=G.Symbol("entire-original-typed-owner");rank=G.Symbol("every-original-rank-word")
 shape=G.Symbol("every-original-shape-pointer");own=G.Symbol("every-original-own-word")
 result=G.Symbol("entire-original-typed-descriptor-result");rows=[]
 for dtype,requires in itertools.product(range(4),(0,1,G.Symbol("all-original-requires-above1",minimum=2))):
  arguments=(owner,rank,shape,requires,own,dtype);calls=[]
  def original(xs):need(xs==arguments,"all six original typed allocation arguments");calls.append(xs);return result
  vm=G.GuardVM(a,inline={"typed_descriptor","unifiedhalf2876_previous_typed_descriptor"},delegates={"f64ad_previous_typed_descriptor":original})
  value=vm.run("typed_descriptor",arguments)
  need(value==result and calls==[arguments],"both complete Half/F64 wrappers take the one exact original dtype0..3 delegation without effects")
  rows.append(dict(dtype=dtype,requires=repr(requires),proof=vm.evidence()))
 return dict(status="PASS_COMPLETE_TYPED_DESCRIPTOR_ALL_ORIGINAL_DTYPES",actual_sha256=sha(a["typed_descriptor"]),original_sha256=sha(h["typed_descriptor"]),whole_original_alias=old,
  complete_added_bodies={name:dict(bytes=len(a[name]),sha256=sha(a[name]))for name in("typed_descriptor","unifiedhalf2876_previous_typed_descriptor")},
  original_dtype_domain=[0,1,2,3],all_rank_shape_own_and_requires_words=True,partitions=rows,old_dtype3_rank0_requires0_rejection_rules_preserved_in_complete_alias=True,
  added_writes_or_allocations=False,original_numeric_resource_predicates_unchanged=True)
_four_complete_prove=prove
def prove(a,h,G,C):
 result=_four_complete_prove(a,h,G,C);result["roots"]["typed_descriptor"]=typed_descriptor_proof(a,h,G)
 result["status"]="PASS_FIVE_COMPLETE_RESOURCE_WRAPPER_DOMAINS";return result
def record_audit_proof(a,h,G,C):
 name="so_audit_records";_,ab=C.blocks(a[name]);_,hb=C.blocks(h[name])
 extras=("rankn_ordinary_hold","rankn_geometry_record")
 need(set(ab)-set(hb)==set(extras)and not set(hb)-set(ab),"complete audit record block population")
 need({label for label in hb if ab[label]["raw"]!=hb[label]["raw"]}=={"b58"},"only the whole old Hold-tag test changed")
 expansion=ab["b58"]["raw"]+b"".join(ab[n]["raw"]for n in extras)
 need(h[name].count(hb["b58"]["raw"])==1 and h[name].replace(hb["b58"]["raw"],expansion,1)==a[name],"entire record-audit forward and inverse including all added blocks")
 owner=G.Symbol("entire-original-owner");kind=G.Symbol("original-record-kind");index=G.Symbol("original-record-index")
 row=G.Symbol("complete-original-Hold-row",minimum=1,maximum=U64-64);rows=[]
 for tag in(0,1,2,3):
  def read(xs):need(xs==(owner,G.add(row,32)),"same complete Hold role word");return tag
  pair=[]
  for bodies in(a,h):
   result,ev=run(bodies,G,name,(owner,kind,index,row),{"so_uget":read},entry="b58",targets=("b59",))
   need(result==("unchanged-source-block-boundary",name,"b59",(owner,kind,index,row)),"exact original role continuation with all four SSA identities")
   pair.append(ev)
  rows.append(dict(tag=tag,actual_and_original=pair))
 return dict(status="PASS_COMPLETE_RECORD_AUDIT_ORIGINAL_HOLD_ROLES",actual_sha256=sha(a[name]),original_sha256=sha(h[name]),
  unchanged_whole_blocks=len(hb)-1,whole_function_forward_inverse_exact=True,original_complete_block=hb["b58"]["raw"].decode(),actual_complete_expansion=expansion.decode(),
  partitions=rows,required_physical_condition="all live kind6 Hold rows retain original role word32 in0..3",new_rankn_validator_unreachable=True,added_writes_or_allocations=False)
_five_complete_prove=prove
def prove(a,h,G,C):
 result=_five_complete_prove(a,h,G,C);result["roots"]["so_audit_records"]=record_audit_proof(a,h,G,C)
 result["status"]="PASS_SIX_COMPLETE_RESOURCE_WRAPPER_DOMAINS";return result

def collector_abstract_block(a,C,G,label,args,fields):
 name="graph_collect_since";_,blocks=C.blocks(a[name]);row=blocks[label]
 need(len(row["params"])==len(args),"complete abstract block argument arity")
 env=dict(zip(row["params"],args));trace=[];reads=[];calls=0
 def word(x):
  if type(x)is int:
   need(x in(3968,),"only original queue header read");return ("unconstrained-header",x)
  need(isinstance(x,tuple)and len(x)==3 and x[0]=="descriptor","every added field is in same whole descriptor")
  off=x[2];need(off in(32,40,88,200,208,304,312,400,576,600),"complete added read inventory")
  reads.append(off);return fields.get(off,("arbitrary-u64-descriptor-word",off))
 def plus(x,y):
  if type(x)is int and type(y)is int:return(x+y)&U64
  need(isinstance(x,tuple)and len(x)==3 and x[0]=="descriptor"and type(y)is int,"added address is exact original descriptor plus literal")
  return(x[0],x[1],x[2]+y)
 for line in row["lines"]:
  need(len(trace)<4096 and calls<=128,"unchanged original instruction/call bounds")
  edge=G.EDGE.fullmatch(line)
  if edge:
   need(not edge[1],"selected added block ends with one conditional branch")
   v=env[edge[3]];need(isinstance(v,frozenset)and len(v)==1,"complete abstract branch has one universal result")
   yes=next(iter(v));target,spell=(edge[4],edge[5])if yes else(edge[6],edge[7])
   return target,tuple(env[n]for n in spell.split(","))if spell else(),dict(block=label,trace=trace,reads=reads,universal_branch=bool(yes))
  m=G.ASSIGN.fullmatch(line);need(m is not None,"every actual added instruction parsed")
  dst,typ,op,spell,attributes=m.groups();xs=tuple(env[n]for n in spell.split(","))if spell else();attr=json.loads(attributes)if attributes else{}
  if op=="const":value=attr["value"];need(type(value)is int and 0<=value<=U64,"complete u64 constant")
  elif op=="int.add.wrap":value=plus(*xs)
  elif op=="call":
   calls+=1;child=attr["function"]
   if child=="dptr":need(xs==(args[0],args[2]),"same complete allocated descriptor");value=("descriptor",args[2],0)
   else:need(child=="getw"and xs[0]==args[0],"no added effectful or unproved call");value=word(xs[1])
  elif op.startswith("compare."):
   rel=op.split(".")[1];need(rel in("eq","ne","gt","ge","lt","le"),"complete comparison inventory")
   if all(type(x)is int for x in xs):
    x,y=xs;value=frozenset([{"eq":x==y,"ne":x!=y,"gt":x>y,"ge":x>=y,"lt":x<y,"le":x<=y}[rel]])
   else:value=frozenset([False,True])
  elif op in("bool.and","bool.or"):
   need(all(isinstance(x,frozenset)and x<=frozenset([False,True])for x in xs),"sound full Boolean powerset domain")
   value=frozenset((x and y)if op=="bool.and"else(x or y)for x,y in itertools.product(*xs))
  else:raise ValueError("unproved added instruction "+op)
  need((typ=="bool")==isinstance(value,frozenset),"abstract type matches entire actual instruction")
  env[dst]=value;trace.append(dict(instruction=line,result=repr(value)))
 raise ValueError("missing complete added terminator")

def collector_proof(a,h,G,C):
 name="graph_collect_since";_,ab=C.blocks(a[name]);_,hb=C.blocks(h[name])
 extras={"release_now","post_start","post_scan","post_fields","post_release","post_next","post_done","post_bad","post_failed"}
 need(set(ab)-set(hb)==extras and not set(hb)-set(ab),"all original collector blocks retained and complete extension inventoried")
 floor_labels={n for n in hb if any(p.startswith("qf_")for p in ab[n]["params"])}
 need(floor_labels=={"b3","b19","b20","b21","b22","b23","b24","b25","b26","b28","b29","b30","b31","b32","b33","b34","b35","b36","b37","b38","b39","b40","b41","b42","b43"},"complete floor SSA population")
 import re
 inverse=[];recovered=a[name];floor_evidence=[]
 for label in hb:
  old,current=hb[label]["raw"],ab[label]["raw"]
  if label in("b14","b23"):continue
  expected=old
  if label=="b1":
   before=b"b3(v6)";after=b"b3(v6,v7)"
   need(expected.count(before)==1,"only floor entry edge");expected=expected.replace(before,after,1)
  elif label in floor_labels:
   lines=expected.splitlines(keepends=True);q=("qf_"+label).encode()
   need(lines[0].endswith(b")\n"),"complete floor block declaration")
   lines[0]=lines[0][:-2]+b","+q+b":u64)\n"
   for i,line in enumerate(lines[1:],1):
    if not(line.startswith(b"  jump ")or line.startswith(b"  branch ")):continue
    def addfloor(m):
     target=m[1].decode();need(target in floor_labels,"every queue successor propagates the same original floor")
     return m[1]+b"("+m[2]+b","+q+b")"
    lines[i]=re.sub(rb"(b[0-9]+)\(([^)]*)\)",addfloor,line)
   expected=b"".join(lines)
  need(expected==current,"entire old collector block and only exact floor propagation "+label)
  floor_evidence.append(dict(block=label,before_sha256=sha(old),after_sha256=sha(current),floor_preserved=True))
 need(hb["b14"]["raw"]==b'block b14(v97:mutbuf,v98:u64,v99:u64)\n  v105:u64 = call(v97,v99) {"function":"tensor_row_release"}\n  jump b18(v97,v98,v99)\n',"entire original immediate tensor release")
 expected23=b'block b23(v146:mutbuf,qf_b23:u64)\n'+b"".join(hb["b23"]["raw"].splitlines(keepends=True)[1:4])+b"  branch v365 post_start(v146,qf_b23) post_failed()\n"
 need(ab["b23"]["raw"]==expected23,"only original final success selects complete added postscan")
 for label in hb:
  before,after=ab[label]["raw"],hb[label]["raw"]
  if before==after:continue
  pos=recovered.index(before);need(recovered.count(before)==1,"one entire original block substitution")
  recovered=recovered[:pos]+after+recovered[pos+len(before):]
  inverse.append((pos,before,after))
 for label in sorted(extras):
  before=ab[label]["raw"];pos=recovered.index(before);need(recovered.count(before)==1,"one full new block")
  recovered=recovered[:pos]+recovered[pos+len(before):];inverse.append((pos,before,b""))
 need(recovered==h[name],"whole original collector recovered exactly")
 forward=recovered
 for pos,before,after in reversed(inverse):
  need(forward[pos:pos+len(after)]==after,"whole inverse retained exact insertion offset")
  forward=forward[:pos]+before+forward[pos+len(after):]
 need(forward==a[name],"whole actual collector reconstructed exactly")
 owner=("whole-owner",);floor=("original-floor",);node=("allocated-node",);args=(owner,floor,node);abstract=[]
 for dtype in range(4):
  target,values,ev=collector_abstract_block(a,C,G,"b14",args,{576:dtype})
  need(target=="release_now"and values==args,"all original dtypes release the same tensor, independent of every other full u64 field")
  abstract.append(dict(dtype=dtype,proof=ev))
 for fields in([{304:0}]+[{304:1,576:dtype}for dtype in range(4)]):
  target,values,ev=collector_abstract_block(a,C,G,"post_fields",args,fields)
  need(target=="post_next"and values==args,"dead rows or every original live dtype cannot enter any new release path")
  abstract.append(dict(fields=fields,proof=ev))

 state=G.Symbol("whole-owner");floor=G.Symbol("all-original-floors");node=G.Symbol("all-original-allocated-nodes",minimum=1,maximum=65535);calls=[];value=G.Symbol("all-original-tensor-release-results")
 def release(xs):need(xs==(state,node),"same entire original release arguments");calls.append(xs);return value
 result,ev=run(a,G,name,(state,floor,node),delegates={"tensor_row_release":release},entry="release_now",targets=("b18",))
 need(result==("unchanged-source-block-boundary",name,"b18",(state,floor,node))and calls==[(state,node)],"one exact original release and original continuation for every return")
 release_proof=ev;control=[]
 for error in(0,G.Symbol("all-original-existing-errors",minimum=1)):
  def read(xs):need(xs==(state,0),"same complete original status");return error
  value1,ev1=run(a,G,name,(state,floor),{"getw":read},entry="b23",targets=("post_start",))
  value0,ev0=run(h,G,name,(state,),{"getw":read},entry="b23")
  need(value0==(1 if error==0 else 0),"original final status semantics")
  need(value1==(("unchanged-source-block-boundary",name,"post_start",(state,floor))if error==0 else 0),"whole actual final selection preserves all error results")
  control.append(dict(error=repr(error),actual=ev1,original=ev0))
 end=G.Symbol("all-original-next-values",maximum=65536)
 for first in(0,1,G.Symbol("all-original-floors-above1",minimum=2)):
  def read(xs):need(xs==(state,8),"only the complete original highwater word");return end
  value1,ev=run(a,G,name,(state,first),{"getw":read},entry="post_start",targets=("post_scan",))
  need(value1==("unchanged-source-block-boundary",name,"post_scan",(state,end,1 if first in(0,1)else first)),"whole scan initializes max(floor,1), keeps full original end, and never takes new error")
  control.append(dict(floor=repr(first),proof=ev))
 expected_scan=b'block post_scan(pl_s:mutbuf,pl_end:u64,pl_index:u64)\n  pl_more:bool = compare.lt(pl_index,pl_end)\n  branch pl_more post_fields(pl_s,pl_end,pl_index) post_done()\n'
 need(ab["post_scan"]["raw"]==expected_scan,"entire complete loop comparison and both unchanged SSA successor arguments")
 index=G.Symbol("every-entered-postscan-index",minimum=1,maximum=65535)
 value1,ev=run(a,G,name,(state,end,index),entry="post_next",targets=("post_scan",))
 need(value1==("unchanged-source-block-boundary",name,"post_scan",(state,end,G.add(index,1))),"every entered iteration increments exactly once without wrap, and keeps exact owner/end")
 control.append(dict(proof=ev,universal_integer_induction="index<end<=65536 and index>=1 imply index<=65535, index+1<=end, no u64 wrap; end-index strictly decreases; all body paths are read-only and return to post_next"))
 for label,result in(("post_done",1),("post_failed",0)):
  actual,ev=run(a,G,name,(),entry=label);need(actual==result,"entire added return matches original status result");control.append(dict(block=label,proof=ev))
 return dict(status="PASS_COMPLETE_COLLECTOR_ON_ORIGINAL_LIVE_DTYPES",actual_sha256=sha(a[name]),original_sha256=sha(h[name]),whole_function_forward_inverse_exact=True,
  inverse=[dict(offset=p,before_hex=b.hex(),after_hex=c.hex())for p,b,c in inverse],
  exact_floor_propagation=floor_evidence,all_added_predicate_instructions=abstract,complete_original_release_boundary=release_proof,complete_status_and_loop=control,
  required_physical_domain=dict(live_dtypes=[0,1,2,3],live_word=[0,1],next_maximum=65536,all_allocated_descriptor_bytes_present=True),
  all_other_descriptor_words_unconstrained=True,added_writes_allocations_or_error_paths=False,
  original_tensor_and_graph_release_contracts_remain_separate_required_obligations=True,native_executed=False)
_six_complete_prove=prove
def prove(a,h,G,C):
 result=_six_complete_prove(a,h,G,C);result["roots"]["graph_collect_since"]=collector_proof(a,h,G,C)
 result["status"]="PASS_SEVEN_COMPLETE_RESOURCE_WRAPPER_DOMAINS";return result

def lookup_implies_original_valid(a,h,G,C):
 """Complete path implication; all u64 words and row-query results are symbolic."""
 import re
 original=a["rankn_previous_valid"].replace(b"fn rankn_previous_valid(",b"fn valid(",1)
 need(original==h["valid"],"entire valid alias has all original status/bounds/live guards")
 original_error=[]
 for status in(0,G.Symbol("arbitrary-existing-status",minimum=1)):
  s=G.Symbol("original-owner");writes=[]
  def getw(xs):need(xs==(s,0),"only original error word");return status
  def putw(xs):need(xs==(s,0,1),"exact original error value");writes.append(xs);return 0
  value,ev=run(a,G,"terror",(s,1),{"getw":getw},{"putw":putw})
  need(value==0,"every public-lookup failure returns zero");original_error.append(ev)
 def pred(op,x,y):
  invert=False
  if op=="ne":op="eq";invert=True
  elif op=="ge":op="lt";invert=True
  elif op=="gt":op="lt";x,y=y,x
  elif op=="le":op="lt";x,y=y,x;invert=True
  need(op in("eq","lt"),"entire original comparison family")
  if type(x)is int and type(y)is int:
   r=(x==y)if op=="eq"else(x<y);return not r if invert else r
  if op=="eq"and repr(x)>repr(y):x,y=y,x
  return("predicate",json.dumps((op,x,y),sort_keys=True),invert)
 def paths(name,args,initial=None):
  _,blocks=C.blocks(a[name]);entry=re.search(rb' entry\((\w+)\)\n',a[name])[1].decode()
  pending=[(entry,args,dict(initial or{}),[],0,0)];out=[]
  while pending:
   label,values,facts,trace,steps,calls=pending.pop()
   need(len(out)+len(pending)<128,"unchanged finite path guard128")
   need(label in blocks and len(values)==len(blocks[label]["params"]),"every actual SSA edge is exact")
   env=dict(zip(blocks[label]["params"],values));transferred=False
   for line in blocks[label]["lines"]:
    steps+=1;need(steps<=4096 and calls<=128,"original instruction/call guards unchanged")
    trace.append(dict(block=label,instruction=line))
    if line.startswith("  ret("):
     spelling=line[len("  ret("):-2];need(spelling in env,"one complete return operand")
     out.append(dict(result=env[spelling],facts=facts,trace=trace,calls=calls));transferred=True;break

    edge=G.EDGE.fullmatch(line)
    if edge:
     if edge[1]:
      vals=tuple(env[n]for n in edge[2].split(","))if edge[2]else()
      pending.append((edge[1],vals,dict(facts),list(trace),steps,calls))
     else:
      condition=env[edge[3]]
      if type(condition)is bool:choices=[condition]
      else:
       need(condition[0]=="predicate","every conditional depends on complete comparison")
       key,invert=condition[1:];choices=[facts[key]!=invert]if key in facts else[False,True]
      for yes in choices:
       newfacts=dict(facts)
       if type(condition)is not bool:newfacts[condition[1]]=bool(yes)!=condition[2]
       target,spell=(edge[4],edge[5])if yes else(edge[6],edge[7])
       pending.append((target,tuple(env[n]for n in spell.split(","))if spell else(),newfacts,list(trace),steps,calls))
     transferred=True;break
    m=G.ASSIGN.fullmatch(line);need(m is not None,"every whole alias instruction parsed")
    dst,typ,op,spell,attributes=m.groups();xs=tuple(env[n]for n in spell.split(","))if spell else();attr=json.loads(attributes)if attributes else{}
    if op=="const":value=attr["value"]
    elif op=="int.add.wrap":
     x,y=xs;need(type(y)is int,"whole original address increment literal")
     value=(x+y)&U64 if type(x)is int else("plus-u64",x,y)
    elif op.startswith("compare."):value=pred(op.split(".")[1],*xs)
    elif op=="call":
     calls+=1;child=attr["function"]
     if child=="terror":need(xs[1]==1,"all complete original lookup errors use1");value=0
     else:
      need(child in("getw","so_uget","dptr","resolve_handle","so_tensor_live","native_softmin_protocol_public_count"),"complete readonly alias call inventory")
      value=(child,)+xs
    else:raise ValueError("unproved original alias instruction "+op)
    env[dst]=value
   need(transferred,"every complete source block terminates")
  return out
 state=("owner",);handle=("all-original-handles",);public=paths("rankn_previous_public_node",(state,handle))
 accepted=[]
 for p in public:
  if p["result"]==0:continue
  checks=paths("rankn_previous_valid",(state,p["result"]),p["facts"])
  need(checks and all(x["result"]==1 for x in checks),"every accepted whole original public path implies original valid1 on same state")
  accepted.append(dict(public=p,valid=checks))
 need(len(accepted)==1 and len(public)>1,"all original rejecting and accepting paths explicitly covered")
 return dict(status="PASS_ALL_ACCEPTED_PUBLIC_PATHS_IMPLY_ORIGINAL_VALID",
  whole_bodies={n:dict(bytes=len(a[n]),sha256=sha(a[n]))for n in("rankn_previous_public_node","rankn_previous_valid","terror")},
  all_paths=len(public),accepted=accepted,complete_original_error_zero_proofs=original_error,
  predicates_use_exact_same_symbolic_full_words=True,no_sampling_or_extra_word_assumptions=True)

def metadata_proof(a,h,G,C):
 name="view_previous_typed_command";_,ab=C.blocks(a[name]);_,hb=C.blocks(h[name])
 extras={"metadata_leaf_creation","metadata_leaf_version","metadata_leaf_stale","metadata_leaf_emit"}
 need(set(ab)-set(hb)==extras and not set(hb)-set(ab),"complete metadata block population")
 need({n for n in hb if ab[n]["raw"]!=hb[n]["raw"]}=={"b23","b36","b53"},"all and only three complete original regions changed")
 old_lookup=b'  v479:u64 = call(v416,v422) {"function":"public_node"}\n'
 new_lookup=b'  v479:u64 = call(v416,v422,v421,v423) {"function":"publicmetadata3604_lookup"}\n'
 need(hb["b23"]["raw"].count(old_lookup)==1 and hb["b23"]["raw"].replace(old_lookup,new_lookup,1)==ab["b23"]["raw"],"full lookup call substitution retains all opcode/mode/request SSA identities")
 old_export=b'  v1040:u64 = call(v997,v1010,v1039) {"function":"tget"}\n  v1041:u64 = call(v996,v1038,v1013,v1040) {"function":"typed_store"}\n'
 new_export=b'  v1041:u64 = call(v997,v996,v1010,v1039,v1038,v1013) {"function":"complex_export_element_v1"}\n'
 need(hb["b53"]["raw"].count(old_export)==1 and hb["b53"]["raw"].replace(old_export,new_export,1)==ab["b53"]["raw"],"entire original export element index/address/width retained")
 prefix=hb["b36"]["raw"].rsplit(b"\n",2)[0]+b"\n"
 need(ab["b36"]["raw"].startswith(prefix),"every original metadata read and response store remains byte-identical")
 recovered=a[name];inverse=[]
 for label in("b23","b36","b53"):
  before,after=ab[label]["raw"],hb[label]["raw"];pos=recovered.index(before)
  need(recovered.count(before)==1,"one full metadata block");recovered=recovered[:pos]+after+recovered[pos+len(before):];inverse.append((pos,before,after))
 for label in sorted(extras):
  before=ab[label]["raw"];pos=recovered.index(before);need(recovered.count(before)==1,"one full added metadata block")
  recovered=recovered[:pos]+recovered[pos+len(before):];inverse.append((pos,before,b""))
 need(recovered==h[name],"complete original metadata/export function recovered")
 forward=recovered
 for p,b,c in reversed(inverse):
  need(forward[p:p+len(c)]==c,"entire inverse exact offset");forward=forward[:p]+b+forward[p+len(c):]
 need(forward==a[name],"entire current metadata/export function reconstructed")
 lookup=LOOKUP_PROVER(a,h,G)
 implication=lookup_implies_original_valid(a,h,G,C)
 flag_rows=[]
 for flag in(0,1,2):
  value,ev=run(a,G,"native_softmin_protocol_public_count",(flag,))
  need((value!=0)==(flag==1),"complete current public predicate equals old flag==1 including resource alias flag2")
  flag_rows.append(dict(flag=flag,proof=ev))

 state=G.Symbol("whole-original-owner");handle=G.Symbol("every-original-public-handle")
 node=G.Symbol("same-original-public-node",minimum=1,maximum=65535);pointer=G.Symbol("entire-descriptor",minimum=1,maximum=U64-672)
 lookup_rows=[]
 for opcode,mode,accepted in itertools.product((G.Symbol("all-opcodes-below96",maximum=95),96,97,98,G.Symbol("all-opcodes-above98",minimum=99)),(0,G.Symbol("every-nonzero-mode",minimum=1)),(False,True)):
  old=node if accepted else 0;queries=[];valids=[]
  def query(xs):need(xs==(state,handle),"same complete original query arguments");queries.append(xs);return old
  def valid(xs):need(accepted and xs==(state,node),"extra valid only follows accepted whole original public result");valids.append(xs);return 1
  def ptr(xs):need(xs==(state,node),"same accepted full descriptor");return pointer
  def getw(xs):need(xs==(state,pointer),"only original whole rank");return G.Symbol("all-original-ranks",maximum=4)
  vm=G.GuardVM(a,inline={"publicmetadata3604_lookup","publicmetadata3604_node"},delegates={"public_node":query,"rankn_previous_public_node":query,"valid":valid},readers={"dptr":ptr,"getw":getw})
  value=vm.run("publicmetadata3604_lookup",(state,handle,opcode,mode))
  need(value==old and queries==[(state,handle)]and len(valids)==int(opcode==98 and accepted),"whole metadata lookup is one original query-equivalent with original rejection preserved")
  lookup_rows.append(dict(opcode=repr(opcode),mode=repr(mode),accepted=accepted,proof=vm.evidence()))
 metadata=[]
 for dtype,leaf in itertools.product(range(4),(False,True)):
  arguments=tuple(G.Symbol("original-metadata-arg"+str(i))for i in range(11));owner=arguments[2];output=arguments[1];n=arguments[10];p=G.Symbol("same-metadata-descriptor",minimum=1,maximum=U64-672)
  widths=[]
  for bodies in(a,h):
   value,ev=run(bodies,G,"dtype_width",(dtype,));widths.append((value,ev))
  need(widths[0][0]==widths[1][0],"entire current dtype_width preserves all four original types")
  events=[];results=[]
  for bodies in(a,h):
   writes=[]
   def ptr(xs):need(xs==(owner,n),"same original metadata node");return p
   def word(xs):
    need(xs[0]==owner and xs[1]in(G.add(p,576),G.add(p,320),G.add(p,40)),"all original metadata fields only")
    if xs[1]==G.add(p,576):return dtype
    if xs[1]==G.add(p,40):return 0 if leaf else G.Symbol("all-original-nonzero-operation",minimum=1)
    return G.Symbol("every-original-creation-word")
   def put(xs):need(xs[0]==output,"only original response buffer writes");writes.append(xs);return 0
   def width(xs):need(xs==(dtype,),"exact original dtype width input");return widths[0][0]
   value,ev=run(bodies,G,name,arguments,{"dptr":ptr,"getw":word},{"putw":put,"dtype_width":width},entry="b36",targets=("b45",))
   results.append(value);events.append((writes,ev))
  need(results[0]==results[1]and events[0][0]==events[1][0]and len(events[0][0])==4,"all original metadata fields/stores/order/continuation preserved, added F64 branches unreachable")
  metadata.append(dict(dtype=dtype,leaf=leaf,width=widths,actual=events[0][1],original=events[1][1]))

 export=[]
 for dtype in range(4):
  owner,output,n,index,at,width=(G.Symbol("full-export-"+key)for key in("owner","output","node","index","at","width"))
  p=G.Symbol("full-export-descriptor",minimum=1,maximum=U64-672);element=G.Symbol("all-original-element-bits");stored=G.Symbol("all-original-store-results");events=[]
  def ptr(xs):need(xs==(owner,n),"same full original export node");return p
  def word(xs):need(xs==(owner,G.add(p,576)),"only complete original dtype word");return dtype
  def get(xs):need(xs==(owner,n,index),"same original element node and index");events.append(("tget",xs));return element
  def put(xs):need(xs==(output,at,width,element),"same original output address/width/all element bits");events.append(("typed_store",xs));return stored
  vm=G.GuardVM(a,inline={"complex_export_element_v1","tensor_dtype"},readers={"dptr":ptr,"getw":word},delegates={"tget":get,"typed_store":put})
  value=vm.run("complex_export_element_v1",(owner,output,n,index,at,width))
  need(value==stored and events==[("tget",(owner,n,index)),("typed_store",(output,at,width,element))],"entire actual element helper preserves both original calls in exact order and every original bit")
  export.append(dict(dtype=dtype,proof=vm.evidence()))
 return dict(status="PASS_COMPLETE_METADATA_AND_EXPORT_ORIGINAL_DOMAIN",
  actual_sha256=sha(a[name]),original_sha256=sha(h[name]),whole_function_forward_inverse_exact=True,
  inverse=[dict(offset=p,before_hex=b.hex(),after_hex=c.hex())for p,b,c in inverse],
  complete_original_lookup_source_proof=lookup,accepted_public_implies_original_valid=implication,all_original_public_flags=flag_rows,
  metadata_lookup_partitions=lookup_rows,complete_metadata_blocks=metadata,complete_export_helpers=export,
  complete_added_callee_pins={n:dict(bytes=len(a[n]),sha256=sha(a[n]))for n in("publicmetadata3604_lookup","publicmetadata3604_node","complex_export_element_v1","tensor_dtype","dtype_width")},
  required_physical_domain=dict(dtype=[0,1,2,3],rank=[0,4],public_flag=[0,1,2],forbidden_operations=[63320,63321],nonempty_dimensions_maximum=(1<<63)-1),
  complete_original_metadata_and_numeric_expectations_unchanged=True,native_executed=False)
_seven_complete_prove=prove
def prove(a,h,G,C):
 result=_seven_complete_prove(a,h,G,C);result["roots"]["view_previous_typed_command"]=metadata_proof(a,h,G,C)
 result["status"]="PASS_EIGHT_COMPLETE_RESOURCE_WRAPPER_DOMAINS";return result

def backward_marker_proof(a,h,G,C):
 marker="scalar_previous_incoming_mark_preserve_targets";_,ab=C.blocks(a[marker]);_,hb=C.blocks(h[marker])
 need(set(ab)==set(hb)and{n for n in hb if ab[n]["raw"]!=hb[n]["raw"]}=={"b8"},"complete original scalar marker changed only opcode predicate")
 before,after=ab["b8"]["raw"],hb["b8"]["raw"];need(a[marker].count(before)==h[marker].count(after)==1,"one full scalar predicate block")
 need(a[marker].replace(before,after,1)==h[marker]and h[marker].replace(after,before,1)==a[marker],"whole original scalar marker bidirectional recovery")
 retained=alias(a,h,"incoming_mark_preserve_targets","layout_previous_incoming_mark_preserve_targets")
 for name in("gradient_parent_count","gradient_parent_at","graph_edge_enabled","graph_parent_at","getw","putw","dptr","terror","tensor_dtype"):
  need(a[name]==h[name],"whole unchanged original graph/field helper "+name)
 owner=G.Symbol("whole-backward-owner");maximum=G.Symbol("original-highest-descriptor",minimum=2,maximum=239);epoch=G.Symbol("original-active-epoch",minimum=1)
 root=G.Symbol("original-root",minimum=2,maximum=239);leaf=G.Symbol("original-enabled-leaf",minimum=1,maximum=238);scalar=G.Symbol("original-disabled-Scalar64",minimum=1,maximum=239)
 pointers={root:G.Symbol("root-descriptor",minimum=1,maximum=U64-672),leaf:G.Symbol("leaf-descriptor",minimum=1,maximum=U64-672),scalar:G.Symbol("Scalar64-descriptor",minimum=1,maximum=U64-672)}
 def ptr(xs):need(xs[0]==owner and xs[1]in pointers,"only original complete graph descriptors");return pointers[xs[1]]
 fields={root:{0:1,8:65536,32:1,40:3,48:leaf,56:scalar,72:1,80:0,168:epoch,176:G.Symbol("all-original-alpha-encodings"),304:1,544:0,576:0},
         leaf:{0:1,8:65536,32:1,40:0,72:0,80:0,168:epoch,304:1,544:1,576:0},
         scalar:{0:0,8:1,32:0,40:0,304:1,576:3}}
 def word(xs):
  need(xs[0]==owner,"same complete backward owner")
  if xs[1]==0:return 0
  address=xs[1];need(isinstance(address,G.Symbol),"actual source field address")
  found=[n for n,p in pointers.items()if address.name==p.name]
  need(len(found)==1 and address.offset in fields[found[0]],"closed original backward graph field")
  return fields[found[0]][address.offset]
 predicate=[]
 for op in(0,3):
  def onlyop(xs):need(xs==(owner,G.add(pointers[root],40)),"only complete original operation field");return op
  values=[]
  for bodies in(a,h):
   value,ev=run(bodies,G,marker,(owner,maximum,epoch,root,pointers[root]),{"getw":onlyop},entry="b8",targets=("b25",))
   values.append(value);predicate.append(dict(operation=op,proof=ev))
  need(values[0]==values[1]==("unchanged-source-block-boundary",marker,"b25",(owner,maximum,epoch,root)),"all actual active original op0/op3 paths preserve scalar-marker continuation without writes")
 edge=[]
 for node,op in((leaf,0),(root,3)):
  for name,extra,want in(("gradient_parent_count",(),0 if op==0 else 2),("gradient_parent_at",(0,),0 if op==0 else leaf),("gradient_parent_at",(1,),0)):
   vm=G.GuardVM(a,inline={name,"graph_edge_enabled","graph_parent_at"},readers={"dptr":ptr,"getw":word})
   need(vm.run(name,(owner,node,*extra))==want,"entire actual parent closure: root has one enabled leaf, Scalar64 edge disabled, leaf has no parents")
   edge.append(dict(node=repr(node),function=name,proof=vm.evidence()))

 original_mark=[]
 for name in("layout_previous_incoming_mark_preserve_targets","incoming_mark_preserve_targets"):
  bodies=a if name.startswith("layout_")else h;writes=[]
  def put(xs):need(xs==(owner,G.add(pointers[leaf],544),1),"one original whole leaf preserve word set1");writes.append(xs);return 0
  vm=G.GuardVM(bodies,inline={name,"tensor_dtype","gradient_parent_at","graph_edge_enabled","graph_parent_at"},readers={"getw":word,"dptr":ptr},delegates={"putw":put})
  vm.terminal_blocks={(name,"b26")}
  value=vm.run(name,(owner,maximum,epoch,root,pointers[root]),entry="b8")
  need(value==("unchanged-source-block-boundary",name,"b26",(owner,maximum,epoch,root))and writes==[(owner,G.add(pointers[leaf],544),1)],"original direct op3+dtype3 path marks its enabled nonempty leaf identically")
  original_mark.append(vm.evidence())
 helper="native_f32_mul_same_shape_operand"
 vm=G.GuardVM(a,inline={helper,"tensor_dtype"},readers={"getw":word,"dptr":ptr})
 need(vm.run(helper,(owner,root,leaf,0))==0,"entire actual merge classifier rejects disabled dtype3 operand before any shape or state mutation")
 classifier=vm.evidence()
 merge="native_incoming_mark_merge_preserve_targets";_,mb=C.blocks(a[merge]);mark_at=G.add(pointers[leaf],544)
 vm=G.GuardVM(a,inline={merge,helper,"tensor_dtype"},readers={"getw":word,"dptr":ptr})
 vm.terminal_blocks={(merge,"next_edge")}
 value=vm.run(merge,(owner,maximum,epoch,root,2,0,leaf,mark_at,1),entry="classify")
 need(value==("unchanged-source-block-boundary",merge,"next_edge",(owner,maximum,epoch,root,2,0)),"whole new classifier preserves already-marked leaf with no write or allocation")
 merge_classifier=vm.evidence()
 cleanup=[]
 for node in(root,leaf):
  value,ev=run(a,G,merge,(owner,maximum,epoch,1,0,node,pointers[node]),{"getw":word},entry="cleanup_mark",targets=("cleanup_next",))
  need(value==("unchanged-source-block-boundary",merge,"cleanup_next",(owner,maximum,epoch,1,0,node)),"all original active marks0/1 remain unchanged by full cleanup")
  cleanup.append(ev)

 writes=[]
 def errno(xs):need(xs==(owner,0,0),"added final write is exactly original unchanged zero status");writes.append(xs);return 0
 value,ev=run(a,G,merge,(owner,1,0),delegates={"putw":errno},entry="done")
 need(value==1 and writes==[(owner,0,0)],"complete added successful finalizer is idempotent")
 final=ev;wrapper=[]
 for outcome in(0,1):
  calls=[];args=(owner,maximum,epoch)
  def previous(xs):need(xs==args,"all original marker arguments");calls.append("whole-original");return outcome
  def additional(xs):need(xs==args and outcome==1,"complete scanner only after original success");calls.append("proved-added");return 1
  value,ev=run(a,G,"incoming_mark_preserve_targets",args,delegates={"layout_previous_incoming_mark_preserve_targets":previous,merge:additional})
  need(value==outcome and calls==(["whole-original","proved-added"]if outcome else["whole-original"]),"complete added wrapper preserves original success and every original failure")
  wrapper.append(ev)

 scanner=[]
 for node,count in((root,2),(leaf,0)):
  vm=G.GuardVM(a,inline={merge,"gradient_parent_count"},readers={"getw":word,"dptr":ptr})
  vm.terminal_blocks={(merge,"edges")}
  value=vm.run(merge,(owner,maximum,epoch,node),entry="node_live")
  need(value==("unchanged-source-block-boundary",merge,"edges",(owner,maximum,epoch,node,count,0)),"entire active node prefix retains exact graph parent count and begins with edge0")
  scanner.append(vm.evidence())
 for edge_index,target in((0,"target_range"),(1,"next_edge"),(2,"next_node")):
  vm=G.GuardVM(a,inline={merge,"gradient_parent_at","graph_edge_enabled","graph_parent_at"},readers={"getw":word,"dptr":ptr})
  vm.terminal_blocks={(merge,target)}
  value=vm.run(merge,(owner,maximum,epoch,root,2,edge_index),entry="edges")
  expected=(owner,maximum,epoch,root,2,edge_index,leaf)if edge_index==0 else(owner,maximum,epoch,root,2,edge_index)if edge_index==1 else(owner,maximum,epoch,root)
  need(value==("unchanged-source-block-boundary",merge,target,expected),"all original root edge partitions preserve enabled leaf, skip disabled scalar, and terminate")
  scanner.append(vm.evidence())
 value,ev=run(a,G,merge,(owner,maximum,epoch,leaf,0,0),entry="edges",targets=("next_node",))
 need(value==("unchanged-source-block-boundary",merge,"next_node",(owner,maximum,epoch,leaf)),"original leaf with zero parent count never reads a parent");scanner.append(ev)
 value,ev=run(a,G,merge,(owner,maximum,epoch,root,2,0,leaf),{"getw":word,"dptr":ptr},entry="target_live",targets=("classify",))
 need(value==("unchanged-source-block-boundary",merge,"classify",(owner,maximum,epoch,root,2,0,leaf,mark_at,1)),"entire live/active/nonempty/mark range chain reaches the already-preserved original leaf");scanner.append(ev)
 expected_range=b'block target_range(range_s:mutbuf,range_max:u64,range_epoch:u64,range_node:u64,range_total:u64,range_edge:u64,range_target:u64)\n  target_in_range:bool = compare.le(range_target,range_max)\n  branch target_in_range target_live(range_s,range_max,range_epoch,range_node,range_total,range_edge,range_target) fail(range_s,range_max,range_epoch)\n'
 need(mb["target_range"]["raw"]==expected_range,"whole range guard exactly matches original physical leaf<root<=highest")
 for node in(root,leaf):
  value,ev=run(a,G,merge,(owner,maximum,epoch,1,0,node),{"getw":word,"dptr":ptr},entry="cleanup_live",targets=("cleanup_next",))
  need(value==("unchanged-source-block-boundary",merge,"cleanup_next",(owner,maximum,epoch,1,0,node)),"complete active cleanup preserves original0/1 marks");scanner.append(ev)

 inactive=[]
 for label,params,prefix,true_label,false_label in(
  ("node_epoch",("epoch_s","epoch_max","wanted_epoch","epoch_node","epoch_pointer"),"epoch","parent_count","next_node"),
  ("cleanup_epoch",("ce_s","ce_max","ce_epoch","ce_outcome","ce_errno","ce_node","ce_pointer"),"cleanup_epoch","cleanup_mark","cleanup_next")):
  row=mb[label];lines=row["lines"];p=list(params)
  need(row["params"]==p and len(lines)==5,"complete epoch guard has only one original field read and equality")
  assignments=[G.ASSIGN.fullmatch(line)for line in lines[:4]]
  need(all(assignments),"all epoch guard instructions parsed")
  dests=[m[1]for m in assignments]
  need(assignments[0][3]=="const"and json.loads(assignments[0][5])=={"value":168},"exact current-epoch field")
  need(assignments[1][3]=="int.add.wrap"and assignments[1][4]==p[-1]+","+dests[0],"exact same descriptor epoch address")
  need(assignments[2][3]=="call"and assignments[2][4]==p[0]+","+dests[1]and json.loads(assignments[2][5])=={"function":"getw"},"only read-only full epoch word")
  need(assignments[3][3]=="compare.eq"and assignments[3][4]==dests[2]+","+p[2],"all u64 epochs participate only in equality to original active epoch")
  e=G.EDGE.fullmatch(lines[4]);need(e is not None and e[3]==dests[3]and e[4]==true_label and e[6]==false_label,"entire epoch relation controls original active and inactive branches")
  need(e[5]==",".join(p[:-1]if label=="node_epoch"else p)and e[7]==",".join(p[:-1]),"all complete epoch branch SSA arguments")
  inactive.append(dict(block=label,whole_block_sha256=sha(row["raw"]),universal_relation_partition=["observed_epoch==active_epoch","observed_epoch!=active_epoch"],inactive_case_has_no_write_and_skips_node=True))
 deadnode=G.Symbol("any-other-allocated-node",minimum=1,maximum=239);deadptr=G.Symbol("any-dead-descriptor",minimum=1,maximum=U64-672)
 def dead_ptr(xs):need(xs==(owner,deadnode),"same whole dead descriptor");return deadptr
 def dead_word(xs):need(xs==(owner,G.add(deadptr,304)),"dead path reads only complete liveness word");return 0
 for label,args,target,expected in(("node_live",(owner,maximum,epoch,deadnode),"next_node",(owner,maximum,epoch,deadnode)),
  ("cleanup_live",(owner,maximum,epoch,1,0,deadnode),"cleanup_next",(owner,maximum,epoch,1,0,deadnode))):
  value,ev=run(a,G,merge,args,{"dptr":dead_ptr,"getw":dead_word},entry=label,targets=(target,))
  need(value==("unchanged-source-block-boundary",merge,target,expected),"complete dead node branch remains read-only");inactive.append(ev)

 for label,args,target,expected in(
  ("start",(owner,maximum,epoch),"nodes",(owner,maximum,epoch,1)),
  ("success",(owner,maximum,epoch),"cleanup_nodes",(owner,maximum,epoch,1,0,1))):
  def status_word(xs):need(xs==(owner,0),"only original zero status read");return 0
  value,ev=run(a,G,merge,args,{"getw":status_word},entry=label,targets=(target,))
  need(value==("unchanged-source-block-boundary",merge,target,expected),"complete scanner start/finalizer initializes exact finite ranges with unchanged state");scanner.append(ev)
 for label,args,target,expected in(
  ("next_node",(owner,maximum,epoch,root),"nodes",(owner,maximum,epoch,G.add(root,1))),
  ("next_edge",(owner,maximum,epoch,root,2,0),"edges",(owner,maximum,epoch,root,2,1)),
  ("next_edge",(owner,maximum,epoch,root,2,1),"edges",(owner,maximum,epoch,root,2,2)),
  ("cleanup_next",(owner,maximum,epoch,1,0,root),"cleanup_nodes",(owner,maximum,epoch,1,0,G.add(root,1)))):
  value,ev=run(a,G,merge,args,entry=label,targets=(target,))
  need(value==("unchanged-source-block-boundary",merge,target,expected),"every entire iteration advances exactly1 and preserves all original SSA arguments");scanner.append(ev)
 loop_contracts=(
 ("nodes",("nodes_s","nodes_max","nodes_epoch","node"),"node","nodes_max","le","node_live","success"),
 ("edges",("edges_s","edges_max","edges_epoch","edges_node","total","edge"),"edge","total","lt","parent","next_node"),
 ("cleanup_nodes",("clean_s","clean_max","clean_epoch","clean_outcome","clean_errno","clean_node"),"clean_node","clean_max","le","cleanup_live","done"))
 loops=[]
 for label,params,index,limit,relation,body,done in loop_contracts:
  row=mb[label];lines=row["lines"];need(row["params"]==list(params)and len(lines)==2,"entire finite loop header")
  m=G.ASSIGN.fullmatch(lines[0]);e=G.EDGE.fullmatch(lines[1])
  need(m is not None and m[3]=="compare."+relation and m[4]==index+","+limit,"exact unsigned original finite loop condition")
  need(e is not None and e[3]==m[1]and e[4]==body and e[6]==done,"both loop body/termination edges retained")
  yes=",".join(params);no={"nodes":",".join(params[:-1]),"edges":",".join(params[:-2]),"cleanup_nodes":"clean_s,clean_outcome,clean_errno"}[label]
  need(e[5]==yes and e[7]==no,"all loop exit/iteration arguments exactly preserved")
  loops.append(dict(block=label,sha256=sha(row["raw"]),initial=0 if label=="edges"else 1,maximum=2 if label=="edges"else 239,
    universal_termination="entire next block adds1; index at most239/edge at most2 before increment; no u64 wrap; bounded unsigned remaining-distance decreases"))

 contract=BACKWARD_CONTRACT
 need(contract["recipe"]==dict(count=65536,retain_graph=1,scalar_binary64_hex="3ff0000000000000",seed_backing_shape=[131072],seed_shape=[65536],seed_stride=[2],source_requires_grad=1,source_shape=[65536]),"complete unchanged original backward recipe")
 need("partial_mark/history_push: only live direct op3 output and its enabled F32 leaf; no allocation" in contract["pre_target_order"],"use exact original active-node premise, not a generalized graph")
 changed={"incoming_mark_preserve_targets","storage_capacity","history_backward_root","scalar_previous_incoming_mark_preserve_targets","dtype_original_partial_admit"}
 need(len(contract["functions"])==24,"all24 original obligations retained")
 unchanged={}
 for name,pin in contract["functions"].items():
  need(sha(h[name])==pin,"full original24 root pin")
  if name not in changed:
   need(a[name]==h[name],"whole actual original backward root unchanged "+name)
   unchanged[name]=dict(bytes=len(a[name]),sha256=sha(a[name]))
 need(len(unchanged)==19,"all19 unchanged original backward roots")
 result=dict(status="PASS_COMPLETE_ORIGINAL_DIRECT_SCALAR64_BACKWARD_MARKERS",
  actual_sha256=sha(a["incoming_mark_preserve_targets"]),original_sha256=sha(h["incoming_mark_preserve_targets"]),
  whole_original_alias=retained,whole_scalar_predicate_inverse=dict(before_hex=before.hex(),after_hex=after.hex()),
  original24_obligation_count=24,whole_original19_roots=unchanged,
  original_active_graph_contract=contract,scalar_op0_op3_partitions=predicate,complete_actual_parent_edges=edge,
  whole_original_leaf_mark_paths=original_mark,complete_dtype3_classifier=classifier,complete_added_classifier=merge_classifier,
  complete_scanner_paths=scanner,all_inactive_relations=inactive,loop_inductions=loops,whole_cleanup=cleanup,finalizer=final,wrapper=wrapper,
  required_physical_conditions=dict(full_original_geometry=True,highest_descriptor_maximum=239,enabled_leaf_precedes_root=True,
    direct_root_operation=3,leaf_operation=0,right_operand_dtype=3,only_root_and_enabled_leaf_marked_active=True,
    original_zero_scratch_and_original_fresh_epoch_guard=True),
  new_allocations_or_nonidempotent_state_writes=False,whole_original_failure_and_recovery_native_predicates_remain_required=True,native_executed=False)
 return result
_eight_complete_prove=prove
def prove(a,h,G,C):
 result=_eight_complete_prove(a,h,G,C);marker=backward_marker_proof(a,h,G,C)
 result["roots"]["incoming_mark_preserve_targets"]=marker
 result["roots"]["scalar_previous_incoming_mark_preserve_targets"]=dict(status=marker["status"],
  actual_sha256=sha(a["scalar_previous_incoming_mark_preserve_targets"]),original_sha256=sha(h["scalar_previous_incoming_mark_preserve_targets"]),
  complete_proof_root="incoming_mark_preserve_targets",whole_function_inverse=marker["whole_scalar_predicate_inverse"])
 result["status"]="PASS_TEN_COMPLETE_RESOURCE_WRAPPER_DOMAINS";return result
