"""R3 allocation-budget bridge on the original F32 op0/op44 domain.

This is source admission, not tensor execution. The frozen original native
recipe, numeric budget, OOM failure, owner rollback and recovery remain required.
Every source body is fixed, and the original GuardVM limits remain 4096/128.
"""
import hashlib,importlib.util,json,sys,types
from pathlib import Path

HERE=Path(__file__).resolve().parent
LOCK_SHA="a49024782900777d68f86345b7807488bf11a3b9ebf282cf81b5f90161d476f4"
CHANGED=("typed_descriptor","storage_capacity","incoming_mark_preserve_targets")
def need(v,m):
 if not v:raise ValueError("R3 original allocation domain: "+m)
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return dict(bytes=len(b),sha256=sha(b))
def frozen():
 raw=(HERE/"source-lock.json").read_bytes();need(sha(raw)==LOCK_SHA,"whole source lock")
 data=json.loads(raw);payload={}
 for group,prefix in (("actual_functions","actual"),("historical_functions","historical")):
  for name,want in data[group].items():
   body=(HERE/prefix/(name+".hepta")).read_bytes();need(pin(body)==want,"whole frozen source "+name)
   payload[(prefix,name)]=body
 for name,key in (("bounded_guard.py","guard"),("guard.py","guard_extension")):
  body=(HERE/name).read_bytes();need(pin(body)==data[key],"whole retained proof evaluator "+name);payload[("proof",name)]=body
 return raw,data,payload
def guard(payload):
 extension=types.ModuleType("r3_original_guard_extension");extension.__file__=str(HERE/"guard.py")
 exec(compile(payload[("proof","guard.py")],extension.__file__,"exec",dont_inherit=True,optimize=0),extension.__dict__)
 return extension.derive(payload[("proof","bounded_guard.py")],HERE/"bounded_guard.py")
def rename(raw,old,new):
 a=("fn "+old+"(").encode();b=("fn "+new+"(").encode()
 need(raw.startswith(a) and raw.count(a)==1,"one entire declaration inverse")
 return b+raw[len(a):]
def exact_replace(raw,old,new):
 need(raw.count(old)==1,"one complete source delta anchor")
 result=raw.replace(old,new,1);need(result.count(new)==1 and result.replace(new,old,1)==raw,"whole reverse delta")
 return result
def no_mutations(vm,allowed=()):
 forbidden={"putw","so_uput","alloc","descriptor","typed_descriptor","storage_capacity","terror"}
 need(not any(x["function"] in forbidden-set(allowed) for x in vm.calls),"no introduced mutation or allocation on selected path")
def source_proof(parsed,budget):
 need(not sys.flags.optimize and __debug__,"assertions enabled")
 before,lock,payload=frozen()
 need(len(parsed)==lock["source"]["functions"],"complete 3950-function actual inventory")
 need(budget["source_sha256"]==lock["original_function_sha256"],"all original ten budget pins")
 need(set(budget["source_sha256"])=={"gradient_workspace_size","history_prepare_leaf","gradient_new","descriptor","typed_descriptor","descriptor_page","alloc","storage_capacity","dview_previous_mark_preserve_targets","incoming_mark_preserve_targets"},"original ten-function denominator")
 need(budget["workspace_scratch_upper"]==112 and budget["per_small_extent_upper"]==16,"original numerical budget")
 for name,want in lock["actual_functions"].items():
  need(name in parsed and pin(parsed[name])==want and parsed[name]==payload[("actual",name)],"entire actual body "+name)
 original={name:payload[("historical",name)] for name in CHANGED}
 rows=[]
 for name,want in budget["source_sha256"].items():
  if name not in CHANGED:
   need(sha(parsed[name])==want,"unchanged original allocation body "+name)
   rows.append(dict(name=name,actual_sha256=sha(parsed[name]),original_sha256=want,relation="byte-identical"))
  else:need(sha(original[name])==want,"complete historical budget body "+name)
 typed=rename(parsed["scalar_previous_typed_descriptor"],"scalar_previous_typed_descriptor","typed_descriptor")
 need(typed==original["typed_descriptor"],"whole retained original typed allocation")
 old_line=b'  v114:u64 = call(v102) {"function":"so_align16"}\n'
 new_lines=b'  aligned114:u64 = call(v102) {"function":"so_align16"}\n  v114:u64 = call(v100,aligned114,v104) {"function":"storagegrowth3845_increment"}\n'
 capacity=exact_replace(parsed["storage_capacity"],new_lines,old_line)
 need(capacity==original["storage_capacity"],"whole original capacity inverse")
 predicate=b'  v62:u64 = const() {"value":44}\n  v63:bool = compare.eq(v61,v62)\n'
 marker=exact_replace(parsed["scalar_previous_incoming_mark_preserve_targets"],lock["marker_expansion"].encode(),predicate)
 marker=rename(marker,"scalar_previous_incoming_mark_preserve_targets","incoming_mark_preserve_targets")
 need(marker==original["incoming_mark_preserve_targets"],"whole original preserve marker inverse")
 legacy=rename(parsed["layout_previous_incoming_mark_preserve_targets"],"layout_previous_incoming_mark_preserve_targets","incoming_mark_preserve_targets")
 need(sha(legacy)==lock["legacy_layout_wrapper_sha256"],"entire earlier op3-only wrapper retained")
 for name in CHANGED:rows.append(dict(name=name,actual_sha256=sha(parsed[name]),original_sha256=sha(original[name]),whole_original_body_inverse=True))
 G=guard(payload);bodies={name:parsed[name] for name in lock["actual_functions"]}
 # The complete unsigned arguments are opaque. Only dtype is fixed to original F32.
 s=G.Symbol("original-buffer");args=(s,G.Symbol("rank"),G.Symbol("shape"),G.Symbol("requires"),G.Symbol("own"),0)
 result=G.Symbol("original-allocation-result");seen=[]
 def original_typed(a):need(a==args,"all six allocation arguments unchanged");seen.append(a);return result
 vm=G.GuardVM(bodies,inline=("unifiedhalf2876_previous_typed_descriptor","f64ad_previous_typed_descriptor"),delegates={"scalar_previous_typed_descriptor":original_typed})
 need(vm.run("typed_descriptor",args)==result and seen==[args],"one exact original allocation delegation")
 no_mutations(vm,("typed_descriptor",))
 typed_evidence=vm.evidence()
 # Compare every actual/new opcode predicate with its original on the full op0/44 partition.
 predicate_evidence=[]
 pointer=G.Symbol("descriptor-pointer",minimum=4096,maximum=(1<<30)-672)
 p_args=(s,G.Symbol("max-id",minimum=0,maximum=127),G.Symbol("epoch"),G.Symbol("node",minimum=1,maximum=127),pointer)
 for op in (0,44):
  def word(a):
   need(a==(s,G.add(pointer,40)),"only operation word read by the whole predicate block")
   return op
  results=[]
  for name,body in (("scalar_previous_incoming_mark_preserve_targets",parsed["scalar_previous_incoming_mark_preserve_targets"]),("incoming_mark_preserve_targets",original["incoming_mark_preserve_targets"])):
   test=G.GuardVM({name:body},readers={"getw":word});test.terminal_blocks={(name,"b10"),(name,"b11")}
   value=test.run(name,p_args,entry="b8");no_mutations(test);results.append(value[2:])
   predicate_evidence.append(dict(operation=op,body=name,evidence=test.evidence()))
  need(results[0]==results[1],"same original op0/op44 branch and every forwarded word")
 # The original allocation path never reaches modified b12 while existing room is available.
 # All old required allocation amounts before the large preserve request total at most
 # align16(24+24*(127+1)+112)+16*3*4 = 3408 bytes.
 bound=((24+24*128+112+15)//16)*16+16*3*4
 need(bound==3408,"original bound arithmetic")
 capacity_evidence=[]
 for kind in (0,G.Symbol("original-slot-kind",minimum=1,maximum=8)):
  requested=G.Symbol("pre-preserve-request",minimum=0,maximum=bound)
  slots=G.Symbol("existing-slots",minimum=4,maximum=65536);pool=G.Symbol("existing-pool",minimum=16,maximum=1<<30)
  def getw(a):need(a==(s,0),"capacity reads only original errno on selected path");return 0
  def uget(a):
   need(a[0]==s and a[1] in(16,24),"exact original capacity geometry")
   return slots if a[1]==16 else pool
  def available(a):need(a==(s,kind),"unchanged admitted slot query");return 1
  def room(a):need(a==(s,requested),"unchanged requested extent");return 1
  test=G.GuardVM(bodies,readers={"getw":getw,"so_uget":uget,"so_slot_available":available,"so_extent_room":room})
  need(test.run("storage_capacity",(s,kind,requested))==1,"existing-room capacity succeeds")
  no_mutations(test);need(not any(n=="storage_capacity" and b=="b12" for n,b in test.path),"new growth delta is unreachable before preserve")
  capacity_evidence.append(test.evidence())
 # The unchanged original marker first rejects every nonzero scratch word.
 # Enumerating zero/nonzero is a complete quotient of each unsigned word: the
 # entire inspected blocks use those words only in compare.ne(...,0).
 scratch_evidence=[]
 for mask in range(16):
  def scratch_word(a):
   need(a[0]==s and isinstance(a[1],G.Symbol) and a[1].name==pointer.name,"same original scratch descriptor")
   offsets=(544,552,560,568);need(a[1].offset in offsets,"all four original scratch fields")
   i=offsets.index(a[1].offset)
   return G.Symbol("nonzero-scratch-"+str(i),minimum=1,maximum=G.U64_MAX) if mask&(1<<i) else 0
  failures=[]
  def old_failure(a):need(a==(s,9),"original invalid scratch error");failures.append(a);return 0
  name="dview_previous_mark_preserve_targets";test=G.GuardVM(bodies,readers={"getw":scratch_word},delegates={"terror":old_failure})
  test.terminal_blocks={(name,"b16")}
  value=test.run(name,p_args,entry="b6")
  if mask:need(value==0 and failures==[(s,9)],"every nonzero scratch partition fails before added scanning")
  else:need(value[2]=="b16" and not failures,"all original scratch words are zero before original markers")
  no_mutations(test,("terror",));scratch_evidence.append(dict(nonzero_mask=mask,evidence=test.evidence()))
 # Actual original graph edge definitions: op0 has zero parents; op44 has the exact
 # enabled left parent and a disabled right edge. Whole source readers execute here.
 edge_evidence=[]
 parent=G.Symbol("enabled-original-parent",minimum=1,maximum=127);node=G.Symbol("original-node",minimum=1,maximum=127)
 def dptr(a):need(a==(s,node),"original descriptor selection");return pointer
 for op in(0,44):
  def graph_word(a):
   need(a[0]==s and isinstance(a[1],G.Symbol) and a[1].name==pointer.name,"same complete descriptor")
   words={40:op,48:parent,56:0,72:1,80:0,576:0}
   need(a[1].offset in words,"closed original graph field")
   return words[a[1].offset]
  for name,extra,want in (("gradient_parent_count",(),0 if op==0 else 2),("gradient_parent_at",(0,),0 if op==0 else parent),("gradient_parent_at",(1,),0)):
   test=G.GuardVM(bodies,readers={"dptr":dptr,"getw":graph_word},inline=("graph_edge_enabled","graph_parent_at"))
   need(test.run(name,(s,node,*extra))==want,"exact original op0/op44 parent relation")
   no_mutations(test);edge_evidence.append(dict(operation=op,evidence=test.evidence()))
 # Execute the entire active, nonempty original op44 marking path. Every
 # word outside the finite opcode/edge partition remains an opaque u64 value.
 marker_name="scalar_previous_incoming_mark_preserve_targets"
 parent_pointer=G.Symbol("parent-descriptor-pointer",minimum=4096,maximum=(1<<30)-672)
 wanted_epoch=G.Symbol("original-active-epoch")
 def marker_dptr(a):
  need(a[0]==s and a[1] in(node,parent),"same original child or enabled parent")
  return pointer if a[1]==node else parent_pointer
 def marker_word(a):
  need(a[0]==s and isinstance(a[1],G.Symbol),"exact original owner word")
  if a[1].name==pointer.name:
   words={40:44,8:G.Symbol("child-numel",minimum=1,maximum=4),72:1,80:0,48:parent,56:0}
  else:
   need(a[1].name==parent_pointer.name,"exact original parent descriptor")
   words={304:G.Symbol("parent-live",minimum=1,maximum=G.U64_MAX),168:wanted_epoch,8:G.Symbol("parent-numel",minimum=1,maximum=4)}
  need(a[1].offset in words,"closed original marker field");return words[a[1].offset]
 marker_writes=[]
 def marker_put(a):
  need(a==(s,G.add(parent_pointer,544),1),"exact original nonempty enabled parent mark")
  marker_writes.append(a);return G.Symbol("original-word-store-result")
 test=G.GuardVM(bodies,readers={"dptr":marker_dptr,"getw":marker_word},inline=("gradient_parent_at","graph_edge_enabled","graph_parent_at"),delegates={"putw":marker_put})
 test.terminal_blocks={(marker_name,"b25")}
 marked=test.run(marker_name,(s,G.Symbol("max-id",minimum=1,maximum=127),wanted_epoch,node,pointer),entry="b8")
 need(marked[2]=="b25" and marker_writes==[(s,G.add(parent_pointer,544),1)],"every original active nonempty op44 parent is already preserved exactly once")
 no_mutations(test,("putw",));original_marker_evidence=test.evidence()
 # Whole old scalar marker sets every enabled nonempty op44 parent to 1.
 # Added merge processing therefore visits an already preserved parent. Arbitrary
 # unrelated SSA words are retained symbolically, including the encoded alpha.
 merge_evidence=[]
 for edge in(0,1):
  def merge_word(a):
   need(a[0]==s,"same original owner buffer")
   if a[1]==0:return 0
   need(isinstance(a[1],G.Symbol) and a[1].name==pointer.name,"closed descriptor read")
   words={40:44,176:G.Symbol("arbitrary-alpha-encoding"),576:0}
   need(a[1].offset in words,"original F32 op44 classifier read")
   return words[a[1].offset]
  test=G.GuardVM(bodies,readers={"dptr":dptr,"getw":merge_word},inline=("native_f32_mul_same_shape_operand","tensor_dtype"))
  name="native_incoming_mark_merge_preserve_targets";test.terminal_blocks={(name,"next_edge")}
  mark_at=G.Symbol("original-preserve-field",minimum=4096,maximum=(1<<30)-8)
  args=(s,G.Symbol("max-id",minimum=1,maximum=127),G.Symbol("epoch"),node,2,edge,parent,mark_at,1)
  result=test.run(name,args,entry="classify")
  need(result[0]=="unchanged-source-block-boundary" and result[2]=="next_edge","added classifier retains existing preserve mark")
  no_mutations(test);merge_evidence.append(test.evidence())
 # Cleanup cannot change marks in the original 0/1 domain.
 cleanup_name="native_incoming_mark_merge_preserve_targets"
 def cleanup_word(a):
  need(a==(s,G.add(pointer,544)),"same original preserve word")
  return G.Symbol("original-mark",minimum=0,maximum=1)
 test=G.GuardVM(bodies,readers={"getw":cleanup_word});test.terminal_blocks={(cleanup_name,"cleanup_next")}
 cleanup_args=(s,G.Symbol("max-id",minimum=1,maximum=127),G.Symbol("epoch"),1,0,node,pointer)
 value=test.run(cleanup_name,cleanup_args,entry="cleanup_mark")
 need(value[2]=="cleanup_next","no original mark equals temporary value 2")
 no_mutations(test);cleanup_evidence=test.evidence()
 writes=[]
 def errno_store(a):need(a==(s,0,0),"final restore is exactly the unchanged zero error word");writes.append(a);return 0
 test=G.GuardVM(bodies,delegates={"putw":errno_store})
 need(test.run(cleanup_name,(s,1,0),entry="done")==1 and writes==[(s,0,0)],"successful merge final store is idempotent")
 final_evidence=test.evidence()
 # Original initial delegation fails before the extra scan, or retains the same args.
 wrapper_evidence=[]
 for outcome in(0,1):
  calls=[]
  def previous(a):need(a==(s,127,19),"complete wrapper argument identity");calls.append("original");return outcome
  def added(a):need(a==(s,127,19),"complete added scan argument identity");calls.append("added");return 1
  test=G.GuardVM(bodies,delegates={"layout_previous_incoming_mark_preserve_targets":previous,"native_incoming_mark_merge_preserve_targets":added})
  need(test.run("incoming_mark_preserve_targets",(s,127,19))==outcome,"preserve original return status")
  need(calls==(["original"] if outcome==0 else["original","added"]),"no extra scan after original failure")
  wrapper_evidence.append(test.evidence())
 need(frozen()[0]==before,"all source inputs remain exact")
 return dict(schema="heptatorch.r40.r3-ten-root-allocation-domain.v1",status="PASS_R3_ORIGINAL_SOURCE_DOMAIN",
  original_function_count=10,unchanged_function_count=7,changed_function_count=3,functions=rows,
  original_budget_values_unchanged=True,full_original_function_inverses=True,
  dtype_domain=[0],operation_domain=[0,44],pre_preserve_total_upper=3408,
  typed_original_delegation=typed_evidence,marker_predicates=predicate_evidence,
  existing_room_capacity=capacity_evidence,original_graph_edges=edge_evidence,original_scratch_zero_domain=scratch_evidence,original_nonempty_view_parent_mark=original_marker_evidence,
  merge_already_preserved=merge_evidence,merge_cleanup=cleanup_evidence,
  merge_final_idempotent_errno=final_evidence,wrapper_returns=wrapper_evidence,
  original_guard_inverse=G.complete_source_inverse,
  native_executed=False,native_OOM_and_recovery_recipe_still_required=True,
  original_resource7_qualified=False,full_pytorch_rewrite_complete=False)
def actual_budget_state(state,nodes,budget):
 high=state.next-1;need(nodes and high<128 and len(nodes)<=4,"unchanged original descriptor/reachable bound")
 rows=[];reachable=set(nodes)
 for n in range(1,state.next):
  w=state.node(n)
  need(len(w)==84,"whole original descriptor words")
  if not w[38]:continue
  need(w[72]==0 and w[5] in(0,44),"original F32 op0/op44 live domain")
  row=dict(node=n,operation=w[5],dtype=w[72],epoch=w[21],numel=w[1],reachable=n in reachable)
  if n in reachable:
   need(0<w[1]<=4,"original reachable nonempty small domain")
   if w[5]==44:
    need(w[6] in reachable and w[6]!=n and w[9]==1 and w[7]==w[10]==0,"same single enabled original view edge")
    parent=state.node(w[6]);need(parent[38] and parent[72]==0 and 0<parent[1]<=4,"original preserved parent is live F32 nonempty")
    row["enabled_parent"]=w[6]
  rows.append(row)
 need({r["node"]for r in rows if r["reachable"]}==reachable,"all original reachable nodes remain live")
 workspace=24+24*(high+1)+budget["workspace_scratch_upper"];bound=((workspace+15)//16)*16+budget["per_small_extent_upper"]*3*len(nodes)
 need(bound<=3408 and max(n for _,n in state.free())>=bound,"original largest extent covers all pre-preserve small allocations")
 return dict(whole_84_word_live_descriptors=rows,original_reachable_nodes=sorted(nodes),original_highest=high,original_pre_preserve_bound=bound,
  assumptions_checked_from_actual_owner=True,original_numeric_budget_unchanged=True,
  active_epoch_and_valid_rows_remain_original_graph_and_owner_obligations=True)
