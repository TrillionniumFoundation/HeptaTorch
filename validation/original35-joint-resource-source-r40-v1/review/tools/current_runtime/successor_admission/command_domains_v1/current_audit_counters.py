"""Complete changed audit blocks, exact counters and explicit owner-domain hypotheses."""
import json,re,hashlib
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise ValueError("complete actual audit effects: "+m)
def inverse(C,A,new,old,changed,added):
 _,ab=C.blocks(new);_,hb=C.blocks(old)
 need(set(ab)==set(hb)|set(added),"complete declared changed-block inventory")
 restored=new;rows=[]
 for name in changed:
  need(name in ab and name in hb,"both entire changed blocks");restored=restored.replace(ab[name]["raw"],hb[name]["raw"],1);rows.append(dict(name=name,before=hb[name]["raw"].decode(),after=ab[name]["raw"].decode()))
 for name in added:
  need(name in ab and name not in hb,"one entire added block");restored=restored.replace(ab[name]["raw"],b"",1);rows.append(dict(name=name,before="",after=ab[name]["raw"].decode()))
 need(restored==old,"entire function inverse with no unaccounted bytes")
 return dict(before_sha256=sha(old),after_sha256=sha(new),edits=rows,whole_function_inverse_exact=True)
def boundary(a,h,G,root,args,entry,terminals,readers,delegates=None):
 out=[]
 for bodies in(a,h):
  vm=G.GuardVM(bodies,inline={root},readers=readers,delegates=delegates or{})
  vm.terminal_blocks={(root,t)for t in terminals};value=vm.run(root,args,entry=entry)
  out.append(dict(result=value,evidence=vm.evidence()))
 need(out[0]["result"]==out[1]["result"],"identical complete original continuation and arguments "+root+":"+entry)
 return out
def prove(a,h,G,C,predicates):
 s=G.Symbol("entire-original-state");i=G.Symbol("original-allocated-node",minimum=1,maximum=65535);p=G.Symbol("complete-original-descriptor");root_index=G.Symbol("original-view-root-node",minimum=1,maximum=65535);rp=G.Symbol("complete-original-root-descriptor",minimum=1,maximum=(1<<64)-673)
 added=["multiview_flags","no_grad_view_flags","no_grad_view_dtype","component_audit","component_checked","component_legacy_flags","f64_leaf_view_flags","f64_leaf_view_checked","f64_leaf_view_legacy","count_loop","count_row","count_root","count_next","count_done"]
 inv_view=inverse(C,None,a["to_view_audit"],h["to_view_audit"],["b3","b5","b30","b41"],added)
 inv_base=inverse(C,None,a["to_view_base_node"],h["to_view_base_node"],["b4","b10"],["component_select","component_pair"])
 inv_saved=inverse(C,None,a["binary_saved_audit"],h["binary_saved_audit"],["b6"],[])
 old_history=a["softmin_protocol_previous_history_audit"].replace(b"fn softmin_protocol_previous_history_audit(",b"fn history_audit(",1)
 need(old_history==h["history_audit"],"entire original history audit alias")
 zero_names={row["function"]for row in predicates["complete_nonfloating_exclusions"]}
 need("scanad3845_view_state"in zero_names,"complete current nonfloating view-state predicate proved")
 graph=predicates["complete_actual_history_audit"]["whole_source"];need("f64leafview_valid_v1"in graph["contracts"],"complete non-F64 leaf-view predicate proved")
 cases=[]
 for flags in(1,3):
  cases.append(dict(kind="original-view-flags",flags=flags,evidence=boundary(a,h,G,"to_view_audit",(s,i,p,flags),"b5",["b21"],{})))
  for dtype in(1,2,3):
   def zero(args):need(args==(s,i),"same original nonfloating view predicate arguments");return 0
   cases.append(dict(kind="original-nonfloating-view-flags",dtype=dtype,flags=flags,evidence=boundary(a,h,G,"to_view_audit",(s,i,p,flags,rp),"b30",["b31"],{},{"scanad3845_view_state":zero,"f64leafview_valid_v1":zero})))
  for previous_rejection in(False,True):
   def fields(args):need(args==(s,G.add(p,664)),"only original complete ViewInfo flags");return flags
   cases.append(dict(kind="component-exclusion",flags=flags,previous_rejection=previous_rejection,evidence=boundary(a,h,G,"to_view_base_node",(s,p,root_index,rp,previous_rejection),"b10",["b11","b12"],{"getw":fields})))
 # This changed block is independent of the private-contract proof: both opaque
 # results, including zero, preserve the same state/root/incarnation arguments.
 for present in(False,True):
  result=rp if present else 0;inc=G.Symbol("arbitrary-original-root-incarnation");calls=[]
  def fields(args):
   need(args[0]==s and args[1]in(G.add(p,640),G.add(p,648)),"all original view root reads")
   return root_index if args[1]==G.add(p,640)else inc
  def private(args):need(args==(s,root_index,inc),"entire original private-base arguments");calls.append(args);return result
  pair=boundary(a,h,G,"to_view_base_node",(s,p),"b4",["b5","b6"],{"getw":fields},{"rankn_adview_common_private_base":private,"private_tensor":private})
  need(calls==[(s,root_index,inc)]*2,"one original private-base call per whole block")
  cases.append(dict(kind="common-private-call-substitution-conditional",historical_result_nonzero=present,evidence=pair,requires_complete_current_common_private_postcondition=True))
 for kind in(G.Symbol("all-kinds0-through2",maximum=2),3,4,G.Symbol("all-kinds5-through80",minimum=5,maximum=80),G.Symbol("all-kinds82-through-u64max",minimum=82)):
  def fields(args):need(args==(s,G.add(p,40)),"exact original Saved kind field");return kind
  cases.append(dict(kind="all-original-Saved-kinds-except-new81",partition=repr(kind),evidence=boundary(a,h,G,"binary_saved_audit",(s,p,0),"b6",["b7","b8"],{"getw":fields})))
 # All other live dtype outcomes and the preexisting result remain arbitrary.
 global_actual="halfclone2806_global_dtype_audit";global_old="scalar_previous_dtype_audit"
 for dtype in range(4):
  result=G.Symbol("arbitrary-original-audit-result");outcomes=[]
  for bodies,name in((a,global_actual),(h,global_old)):
   def fields(args):need(args==(s,G.add(p,576)),"same complete original dtype field");return dtype
   vm=G.GuardVM(bodies,inline={name},readers={"getw":fields});vm.terminal_blocks={(name,k)for k in("b17","b18")}
   value=vm.run(name,(s,result,i,p),entry="b15");outcomes.append(dict(result=value[2:],evidence=vm.evidence()))
  need(outcomes[0]["result"]==outcomes[1]["result"],"entire original dtype0..3 continuation unchanged")
  cases.append(dict(kind="original-dtype-bound",dtype=dtype,proof=outcomes))
 # Full new history prefix: induction spans every allocated row, including dead.
 hist="native_softmin_protocol_public_audit";_,hb=C.blocks(a[hist])
 expected={
 "start":['  v2:u64 = const() {"value":1}\n','  jump scan(v0,v1,v2)\n'],
 "scan":['  v6:u64 = const() {"value":8}\n','  v7:u64 = call(v3,v6) {"function":"getw"}\n','  v8:bool = compare.lt(v5,v7)\n','  branch v8 node(v3,v4,v5) pass()\n'],
 "next":['  v70:u64 = const() {"value":1}\n','  v71:u64 = int.add.wrap(v69,v70)\n','  jump scan(v67,v68,v71)\n'],
 "pass":['  v74:u64 = const() {"value":0}\n','  ret(v74)\n']}
 for label,lines in expected.items():need(hb[label]["lines"]==lines,"entire finite history scan structure "+label)
 scan=[]
 for live in(0,G.Symbol("all-nonzero-live-words",minimum=1)):
  def ptr(args):need(args==(s,i),"same entire old history row");return p
  def fields(args):
   need(args[0]==s and args[1]in(G.add(p,304),G.add(p,200)),"only live/public original history fields")
   return live if args[1]==G.add(p,304)else G.Symbol("all-original-public-counts",maximum=2)
  vm=G.GuardVM(a,inline={hist},readers={"dptr":ptr,"getw":fields});vm.terminal_blocks={(hist,"next")};value=vm.run(hist,(s,1,i),entry="node")
  need(value==("unchanged-source-block-boundary",hist,"next",(s,1,i)),"every old history row is a read-only skipped row")
  scan.append(dict(live_class=repr(live),evidence=vm.evidence()))
 history_calls=[];old_status=G.Symbol("arbitrary-original-history-result")
 def skip(args):need(args==(s,1),"complete newly proved history prefix arguments");return 0
 def old(args):need(args==(s,),"whole original history invocation");history_calls.append(args);return old_status
 vm=G.GuardVM(a,inline={"history_audit"},delegates={hist:skip,"softmin_protocol_previous_history_audit":old});need(vm.run("history_audit",(s,))==old_status and history_calls==[(s,)],"whole current history wrapper retains the exact original call and result")
 history=dict(source_sha256=sha(a[hist]),entire_history_alias=True,finite_all_allocated_rows_induction=True,maximum_highwater=65536,public_counts=[0,2],rows=scan,wrapper=vm.evidence())
 # The old successful validation increments its returned root. The new pass
 # increments the identical immutable field640 root; all unsigned scratch cases.
 counters=[]
 for counter in(G.Symbol("every-counter-below-u64max",maximum=(1<<64)-2),(1<<64)-1):
  records=[]
  for which in("old","current"):
   writes=[];reads=[]
   def ptr(args):need(args==(s,root_index),"same validated physical root index");return rp
   def fields(args):
    need(args[0]==s,"complete counter owner");reads.append(args[1])
    if args[1]==G.add(p,640):return root_index
    need(args[1]==G.add(rp,616),"only root scratch read");return counter
   def putw(args):need(args[0]==s and args[1]==G.add(rp,616),"only same root scratch write");writes.append(args);return 0
   bodies=h if which=="old"else a;entry="b41"if which=="old"else"count_root";args=(s,i,rp)if which=="old"else(s,i,p);target="b42"if which=="old"else"count_next"
   vm=G.GuardVM(bodies,inline={"to_view_audit"},readers={"dptr":ptr,"getw":fields},delegates={"putw":putw});vm.terminal_blocks={("to_view_audit",target)}
   value=vm.run("to_view_audit",args,entry=entry);need(value==("unchanged-source-block-boundary","to_view_audit",target,(s,i)),"same next original row")
   records.append(dict(writes=writes,reads=reads,evidence=vm.evidence()))
  need(records[0]["writes"]==records[1]["writes"]and len(records[0]["writes"])==1,"identical complete counter update including wrap at max")
  counters.append(dict(counter_class=repr(counter),old=records[0],current=records[1]))
 _,vb=C.blocks(a["to_view_audit"])
 need(vb["b41"]["lines"]==["  jump b42(v316,v317)\n"],"validation pass has no omitted scratch write")
 need(vb["b3"]["lines"]==['  count_first:u64 = const() {"value":1}\n',"  jump count_loop(v9,count_first)\n"],"count scan starts only after all validation succeeds")
 need(vb["count_loop"]["lines"]==['  count_end_offset:u64 = const() {"value":8}\n','  count_end:u64 = call(count_s,count_end_offset) {"function":"getw"}\n','  count_more:bool = compare.lt(count_index,count_end)\n','  branch count_more count_row(count_s,count_index) count_done()\n']and vb["count_next"]["lines"]==['  next_one:u64 = const() {"value":1}\n','  next_index_value:u64 = int.add.wrap(next_index,next_one)\n','  jump count_loop(next_s,next_index_value)\n']and vb["count_done"]["lines"]==['  count_zero:u64 = const() {"value":0}\n','  ret(count_zero)\n'],"entire finite complete count scan")
 count_rows=[]
 for flags in(0,1,3):
  def ptr(args):need(args==(s,i),"same original current row");return p
  def fields(args):need(args==(s,G.add(p,664)),"complete original flags count field");return flags
  vm=G.GuardVM(a,inline={"to_view_audit"},readers={"dptr":ptr,"getw":fields});vm.terminal_blocks={("to_view_audit",x)for x in("count_root","count_next")}
  value=vm.run("to_view_audit",(s,i),entry="count_row");target="count_root"if flags else"count_next";args=(s,i,p)if flags else(s,i);need(value==("unchanged-source-block-boundary","to_view_audit",target,args),"exactly one count for every and only original ViewInfo row")
  count_rows.append(dict(flags=flags,evidence=vm.evidence()))
 schedule=[]
 for incoming in(0,9):
  calls=[]
  def view(args):need(args==(s,),"the complete original owner");calls.append(args);return 0
  vm=G.GuardVM(a,inline={global_actual},delegates={"to_view_audit":view});vm.terminal_blocks={(global_actual,"b44")};value=vm.run(global_actual,(s,incoming),entry="b14")
  need(value==("unchanged-source-block-boundary",global_actual,"b44",(s,incoming,1))and calls==([(s,)]if incoming==0 else[]),"complete actual deferred call and unconditional all-row cleanup")
  schedule.append(dict(incoming=incoming,view_calls=len(calls),evidence=vm.evidence()))
 vm=G.GuardVM(a,inline={global_actual});vm.terminal_blocks={(global_actual,"b9")};need(vm.run(global_actual,(s,),entry="b7")==("unchanged-source-block-boundary",global_actual,"b9",(s,0)),"complete actual early stage has no call or write")
 _,ab=C.blocks(a[global_actual]);_,ob=C.blocks(h[global_old])
 for label in("b0","b1","b2","b3","b4","b6","b9","b10","b11","b12","b13","b16","b18","b19","b21","b22","b23","b24","b25","b26","b27","b28","b29","b30","b31","b32","b33","b34","b35","b39","b40","b41","b42","b43","b44","b45","b46"):
  need(ab[label]["raw"]==ob[label]["raw"],"every entire remaining middle/cleanup block "+label)
 need(a[global_actual].count(b'{"function":"to_view_audit"}')==h[global_old].count(b'{"function":"to_view_audit"}')==1,"exact one complete view-audit call in each whole program")
 return json.loads(json.dumps(dict(status="PASS_COMPLETE_AUDIT_CHANGED_BLOCKS_AND_COUNTER_SOURCE_LEMMAS",function_inverses=dict(view=inv_view,base=inv_base,saved=inv_saved),complete_partition_rows=cases,history=history,whole_counter_updates=counters,whole_count_scan_rows=count_rows,deferred_call_and_cleanup=schedule,original_untouched_middle_and_cleanup_blocks=True,complete_private_tensor_and_common_private_contract_still_required=True,physical_original_ViewInfo_full_validity_and_public_count_and_kind_domain_required=True,actual_memory_trap_and_resource_recipe_execution_still_required=True,numerical_qualification=False),default=repr))
