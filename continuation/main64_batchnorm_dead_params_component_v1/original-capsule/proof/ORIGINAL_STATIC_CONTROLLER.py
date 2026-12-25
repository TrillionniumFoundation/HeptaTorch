import sys,os,json,hashlib,stat,copy,re,types,traceback
from pathlib import Path
q=json.loads(sys.stdin.buffer.read())
assert q["kind"]=="bounded-batchnorm-dead-block-parameters-static-only"
O=Path(q["output"]);assert not O.exists();O.mkdir(parents=True)
def audit(event,args):
 if event.startswith(("subprocess.","socket.","ctypes.","os.exec","os.spawn")) or event in ("os.system","os.fork","os.posix_spawn"):raise RuntimeError(("forbidden",event))
 if event=="open":
  p,mode,flags=args
  if isinstance(p,(str,bytes,os.PathLike)) and ((isinstance(mode,str) and any(c in mode for c in "wax+")) or isinstance(flags,int) and flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)):
   pp=Path(os.fsdecode(p)).absolute();assert str(pp).startswith(str(O)+"/"),("write outside isolated proof",str(pp))
 if event in ("os.mkdir","os.remove","os.rmdir","os.rename","os.replace","os.link","os.symlink"):
  pp=Path(os.fsdecode(args[0])).absolute()
  assert str(pp).startswith(str(O)+"/") or event=="os.mkdir" and pp==O,("mutation",event,str(pp))
sys.addaudithook(audit)
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def phys(s):return {k:str(getattr(s,k))for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
ledger={}
def read(p):
 path=p["path"];a=os.lstat(path);assert stat.S_ISREG(a.st_mode) and a.st_nlink==1
 with open(path,"rb")as f:b=f.read();z=os.fstat(f.fileno())
 c=os.lstat(path);assert phys(a)==phys(z)==phys(c);assert pin(b)=={k:p[k]for k in("bytes","sha256")},path
 row=dict(p,physical=phys(a))
 if path in ledger:assert ledger[path]==row
 ledger[path]=row;return b
def put(rel,b):
 if isinstance(b,str):b=b.encode()
 elif not isinstance(b,bytes):b=enc(b)
 p=O/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with open(p,"xb")as f:f.write(b)
 return dict(path=str(p),**pin(b))
def loadmod(name,b):
 m=types.ModuleType(name);m.__file__=str(O/(name+".py"));exec(compile(b,m.__file__,"exec"),m.__dict__);return m
try:
 cp=put("CONTROLLER.py",q["program"]);qp=put("REQUEST.json",q)
 allbytes={k:read(v)for k,v in q["inputs"].items()}
 P=loadmod("READBUF_TYPED_PARSER",allbytes["typed_parser"])
 T=loadmod("TRANSFORM",q["transform"].encode());tp=put("TRANSFORM.py",q["transform"])
 parserpin=put("READBUF_TYPED_PARSER.py",allbytes["typed_parser"])
 def liveproof(p):
  roots={};states={}
  for n,b in p["blocks"].items():
   uses=set(a for o in b["ops"]for a in o["args"])
   t=b["term"]
   if t["kind"]=="ret":uses.update(t["values"])
   if t["kind"]=="branch":uses.add(t["condition"])
   roots[n]=set(v for v,t in b["params"] if v in uses);states[n]=set(roots[n])
  history=[{n:sorted(s)for n,s in states.items()}]
  while True:
   prev=copy.deepcopy(states)
   for n,b in p["blocks"].items():
    ps={v for v,t in b["params"]}
    for d,aa in b["term"].get("edges",[]):
     for (v,ty),a in zip(p["blocks"][d]["params"],aa):
      if v in prev[d] and a in ps:states[n].add(a)
   if states==prev:break
   history.append({n:sorted(s)for n,s in states.items()})
   assert len(history)<=sum(len(b["params"])for b in p["blocks"].values())+1
  return dict(roots={n:sorted(s)for n,s in roots.items()},iterations=len(history),complete_monotone_history=history,least_fixed_point={n:sorted(s)for n,s in states.items()},dead_parameters={n:[(v,t)for v,t in b["params"]if v not in states[n]]for n,b in p["blocks"].items()})
 selected={"b13":"v148","b21":"v250","b26":"v306"}
 expected_edges=[("b10",0,"b13","v106"),("b11",0,"b13","v123"),("b19",0,"b21","v227"),("b24",0,"b26","v283")]
 def prove(label,before):
  after=T.transform(before);assert T.inverse(after)==before
  bp,ap=P.parse_whole(before),P.parse_whole(after)
  assert bp["header"]==ap["header"] and bp["order"]==ap["order"] and bp["entry"]==ap["entry"]=="b0"
  assert bp["name"]==ap["name"]=="batchnorm_eval" and bp["reachable"]==ap["reachable"] and bp["dominators"]==ap["dominators"]
  lp=liveproof(bp);rows={};edges=[]
  for n in bp["order"]:
   b,a=bp["blocks"][n],ap["blocks"][n]
   assert b["ops"]==a["ops"],(n,"operation line changed")
   if n in selected:
    assert b["params"]==[(selected[n],"mutbuf")] and a["params"]==[] and lp["dead_parameters"][n]==[(selected[n],"mutbuf")]
    assert b["term"]==a["term"] and b["term"]["kind"]=="ret"
    assert b["ops"]==[dict(dst=b["term"]["values"][0],type="u64",op="const",args=[],attrs={"value":0},rawattrs='{"value":0}',line='  '+b["term"]["values"][0]+':u64 = const() {"value":0}')]
    assert "b2" in bp["dominators"][n] and "b4" in bp["dominators"][n]
   else:assert b["params"]==a["params"]
   bt,at=b["term"],a["term"];assert bt["kind"]==at["kind"]
   if bt["kind"]=="branch":assert bt["condition"]==at["condition"]
   if bt["kind"]=="ret":assert bt==at
   else:
    assert len(bt["edges"])==len(at["edges"])
    for i,((d,aa),(dd,aaa))in enumerate(zip(bt["edges"],at["edges"])):
     assert d==dd
     if d in selected:
      assert len(aa)==1 and aaa==[];edges.append((n,i,d,aa[0]))
     else:assert aa==aaa
   env={v:("arbitrary_block_argument",n,v,t)for v,t in b["params"]}
   trb,_=P.run_block(b,dict(env));tra,_=P.run_block(a,{v:env[v]for v,t in a["params"]})
   assert trb["events"]==tra["events"],(n,"opaque order")
   def project(t):
    z=copy.deepcopy(t)
    if "edges"in z:
     for e in z["edges"]:
      if e["destination"]in selected:e["values"]=[]
    return z
   assert project(trb["term"])==tra["term"],(n,"boundary")
   rows[n]=dict(before=b["raw"],after=a["raw"],complete_ordered_opaque_events=trb["events"],projected_boundary=tra["term"],all_inputs_and_opaque_results_arbitrary=True)
  assert edges==expected_edges
  # Rejecting entry and rank checks, including their edge argument order, remain whole byte equal.
  for n in("b0","b1","b2","b3","b4","b5","b7","b9"):assert bp["blocks"][n]["raw"]==ap["blocks"][n]["raw"]
  ops=bp["blocks"]["b0"]["ops"];term=bp["blocks"]["b0"]["term"]
  assert ops[0]["op"]=="call" and ops[0]["attrs"]=={"function":"valid_f32"} and ops[0]["args"]==["v0","v1"]
  assert ops[1]["op"]=="const" and ops[1]["attrs"]=={"value":0}
  assert ops[2]["op"]=="compare.eq" and ops[2]["args"]==[ops[0]["dst"],ops[1]["dst"]]
  assert term==dict(kind="branch",condition=ops[2]["dst"],edges=[("b1",["v0"]),("b2",["v0","v1","v2","v3","v4","v5","v6"])])
  for n in selected:assert n not in P.reachable_omitting(bp,("b0",1)) and n not in P.reachable_omitting(bp,("b2",1))
  before_pin=put("functions/"+label+"/before/batchnorm_eval.hepta",before)
  after_pin=put("functions/"+label+"/after/batchnorm_eval.hepta",after)
  return dict(label=label,before=before_pin,after=after_pin,whole_before=before,whole_after=after,full_inverse_equals_original=True,all_blocks=rows,liveness=lp,deleted_parameters=selected,deleted_incoming_args=edges,operation_count=sum(len(b["ops"])for b in bp["blocks"].values()),block_count=len(bp["blocks"]),function_header_unchanged=bp["header"],all_other_block_parameters_unchanged=True,all_operations_conditions_destinations_returns_byte_equal=True,typed_edges_after_checked=True,arbitrary_guard_result_partition={"0":"b1","any_nonzero_u64":"b2"},rank_ge2_success_dominates_all_deletions=True,source_byte_delta=len(after.encode())-len(before.encode()),machine_size_delta=None)
  # end
 old=allbytes["qualified_before"].decode();current=allbytes["current_before"].decode()
 assert allbytes["current_before"]==allbytes["current_composition_before"]
 results={k:prove(k,t)for k,t in(("cold_qualified_6333",old),("current_static_5309",current))}
 assert results["cold_qualified_6333"]["source_byte_delta"]==results["current_static_5309"]["source_byte_delta"]==-49
 assert old.split("block b28(",1)[0]==current.split("block b28(",1)[0]
 # Full original guards are evidence only. Never interpret or invoke geometry, allocation, math or HIA.
 guards={n:allbytes[n].decode()for n in("valid_f32","valid","tensor_dtype","terror")}
 for n,b in guards.items():assert P.parse_whole(b)["name"]==n
 vf=P.parse_whole(guards["valid_f32"]);valid=P.parse_whole(guards["valid"]);terr=P.parse_whole(guards["terror"])
 def calls(p):return [o["attrs"].get("function")for b in p["blocks"].values()for o in b["ops"]if o["op"]=="call"]
 assert calls(vf)==["valid","tensor_dtype","terror"]
 assert "rankn_previous_valid"in calls(valid) and "resize_inplace_geometry_admit_v1"in calls(valid)
 # Calls remain opaque. Whole-byte comparison plus dominance proves this projection independent of all returned values.
 guardrecord=dict(whole_guards=guards,original_qualified_scope=json.loads(allbytes["qualified_scope"]),current_accepted_scope_input=q["inputs"]["current_scope"],current_accepted_root_input=q["inputs"]["current_root"],geometry_math_allocator_and_all_calls_opaque=True,no_scope_extension=True)
 lin=P.parse_whole(allbytes["linear_before"].decode());ll=liveproof(lin);ls=json.loads(allbytes["linear_scope"])
 lin_dead={n:r for n,r in ll["dead_parameters"].items()if r}
 eligible={n:r for n,r in lin_dead.items()if n not in ls["protected_F64_and_shared_blocks"]}
 assert not eligible,("unexpected additional Linear candidate",eligible)
 linear=dict(whole_original=allbytes["linear_before"].decode(),whole_pin=q["inputs"]["linear_before"],liveness=ll,dead_parameters=lin_dead,protected_shared_block_names=ls["protected_F64_and_shared_blocks"],eligible_deletions={},no_modification=True,original_qualified_scope=ls)
 oldH=json.loads(allbytes["qualified_handoff"]);oldS=json.loads(allbytes["qualified_source"]);oldK=json.loads(allbytes["qualified_cold"])
 assert oldH["entries"]["whole_after"]==q["inputs"]["qualified_before"]
 assert oldH["entries"]["source"]==q["inputs"]["qualified_source"] and oldH["entries"]["cold"]==q["inputs"]["qualified_cold"]
 assert oldH["actual65_products_full"] is True
 curR=json.loads(allbytes["current_report"]);assert curR["functions"]==4402 and curR["owner"]=="scan3920v1_19"
 assert curR["whole_functions"]["after"]["batchnorm_eval"]==q["inputs"]["current_composition_before"]
 assert curR["all14_limits"]==q["limits"]
 proofpin=put("WHOLE_TYPED_DEAD_PARAMETER_PROOF.json",results)
 scopepin=put("COMPLETE_GUARDS_SCOPE_AND_UNCHANGED_PREFIX.json",guardrecord)
 linpin=put("LINEAR_WHOLE_LIVENESS_AND_PROTECTED_EXCLUSION.json",linear)
 contextpin=put("EXACT_ORIGINAL_SOURCE_COLD_AND_CURRENT_STATIC_CONTEXT.json",dict(original_source=q["inputs"]["qualified_source"],original_cold=q["inputs"]["qualified_cold"],original_handoff=q["inputs"]["qualified_handoff"],current_static_report=q["inputs"]["current_report"],current_root=q["inputs"]["current_root"],current_scope=q["inputs"]["current_scope"],limits=q["limits"],old_body_only_has_prior_cold_qualification=True,current_shared_body_static_context_only=True,this_proposal_has_no_source_cold_behavior_or_machine_capacity_qualification=True,no_tree_candidate_written=True))
 invpin=put("FULL_WHOLE_FUNCTION_INVERSE.json",{k:dict(whole_before=v["whole_before"],whole_after=v["whole_after"],edits=list(T.EDITS),exact_reverse=True)for k,v in results.items()})
 inputs=put("ALL_INPUTS.json",ledger)
 report=dict(status="PASS_STATIC_ONLY_BN3_DEAD_BLOCK_PARAMETERS_NO_MACHINE_CLAIM",controller=cp,request=qp,transform=tp,typed_parser=parserpin,proof=proofpin,scope=scopepin,linear=linpin,whole_inverse=invpin,qualification_context=contextpin,all_inputs=inputs,input_files=len(ledger),function="batchnorm_eval",owner="scan3920v1_19",contexts={k:{n:v[n]for n in("before","after","operation_count","block_count","source_byte_delta")}for k,v in results.items()},removed_block_parameters=3,removed_edge_arguments=4,changed_lines=7,instruction_delta=0,call_delta=0,entry_ABI_unchanged=True,all_read_write_checked_error_FP_Saved_events_in_order=True,only_complete_success_guarded_blocks_selected=True,linear_modified=False,all_new_helpers=0,imports_exports_module_edges_unchanged_by_full_function_call_list=True,original14_limits=q["limits"],no_source_or_cold_or_native_Torch_or_ancestor_gate_executed=True,complete_82_14_candidate_admission_executed=False,current_running_source_unchanged=True,actual_machine_text_delta=None,actual_image_delta=None,capacity_blocker_not_closed=True)
 rp=put("REPORT.json",report)
 hp=put("HANDOFF.json",dict(report=rp,controller=cp,request=qp,transform=tp,proof=proofpin,scope=scopepin,linear=linpin,whole_inverse=invpin,all_inputs=inputs,contexts=report["contexts"],status=report["status"],no_actual_execution=True))
 print(json.dumps(dict(status=report["status"],handoff=hp,report=rp,controller=cp,request=qp,three_dead_parameters=3,four_edges=4,source_bytes=-49,machine_bytes=None),sort_keys=True),flush=True)
except BaseException:
 put("FAILURE.json",dict(status="STATIC_PROPOSAL_FAILED",traceback=traceback.format_exc(),all_inputs=ledger))
 raise
