"""Actual full-function negative controls for the added audit proof obligations."""
import json,hashlib
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError("audit source negative controls: "+m)
def prove(a,h,G,C,M,parts,predicates,core,private,owner,physical,observer):
 records=[]
 def control(label,name,block,before,after,check):
  _,blocks=C.blocks(a[name]);original=blocks[block]["raw"];x,y=before.encode(),after.encode()
  need(original.count(x)==1,"unique complete negative mutation "+label)
  changed=original.replace(x,y,1);raw=a[name].replace(original,changed,1);need(raw!=a[name],"actual whole function changes")
  G.parse(raw);mutant=dict(a);mutant[name]=raw
  try:check(mutant)
  except(ValueError,AssertionError)as exc:
   records.append(dict(control=label,root=name,block=block,before=a[name].decode(),after=raw.decode(),before_sha256=sha(a[name]),after_sha256=sha(raw),rejected=True,rejection_type=type(exc).__name__,reason=str(exc)))
  else:raise ValueError("negative control was accepted: "+label)
 def counters(bodies):return parts["current_audit_counters"].prove(bodies,h,G,C,predicates)
 def effects(bodies):return parts["current_audit_effects"].prove(bodies,h,G,C,M["lemmas"],core,private,owner)
 def views(bodies):return parts["current_audit_view"].prove(bodies,h,G,C,core,private,physical,observer)
 control("deferred-root-increment-two","to_view_audit","count_root",'root_one:u64 = const() {"value":1}','root_one:u64 = const() {"value":2}',counters)
 control("wrong-ViewInfo-root-word","to_view_audit","count_root",'root_offset:u64 = const() {"value":640}','root_offset:u64 = const() {"value":648}',counters)
 control("reject-original-public-reference","native_softmin_protocol_public_audit","word",'v25:u64 = const() {"value":2}','v25:u64 = const() {"value":0}',counters)
 control("exclude-original-dtype3","halfclone2806_global_dtype_audit","b15",'v89:u64 = const() {"value":8}','v89:u64 = const() {"value":2}',counters)
 control("deferred-wrong-audit-callee","halfclone2806_global_dtype_audit","final_view_audit",'"function":"to_view_audit"','"function":"history_audit"',counters)
 control("drop-original-flags1","to_view_audit","b5",'v128:u64 = const() {"value":1}','v128:u64 = const() {"value":2}',counters)
 control("nonzero-final-scratch","halfclone2806_global_dtype_audit","b45",'v391:u64 = const() {"value":0}','v391:u64 = const() {"value":1}',effects)
 control("change-Saved-span-bound-composition","so_saved_live","b6",'v51:bool = bool.and(saved_span_nonempty,offset_above_limit)','v51:bool = bool.or(saved_span_nonempty,offset_above_limit)',effects)
 control("wrong-current-Version-order","to_view_audit","b33",'v239:bool = compare.gt(v238,v235)','v239:bool = compare.lt(v238,v235)',views)
 control("wrong-base-incarnation-order","to_view_base_node","b18",'v162:bool = compare.ge(v159,v161)','v162:bool = compare.lt(v159,v161)',views)
 injected='  proof_bad_zero:u64 = const() {"value":0}\n  proof_bad_write:u64 = call(start_s,proof_bad_zero,proof_bad_zero) {"function":"putw"}\n  v1:u64 = call(start_s,start_node)'
 control("hidden-write-in-whole-private-callee","strided60015_node_valid","start",'  v1:u64 = call(start_s,start_node)',injected,lambda bodies:M["lemmas"].readonly_closure(bodies,"strided60015_node_valid",G))
 need(len(records)==11 and all(r["rejected"]for r in records),"all complete source negative controls reject")
 return dict(status="PASS_ALL_ELEVEN_ADDITIONAL_AUDIT_SOURCE_CONTROLS",cases=len(records),rejected=len(records),all_mutants_parsed_as_complete_actual_HIA_functions=True,controls=records,native_executed=False,shared_source_modified=False)
