import ast,copy,hashlib,json,os,resource,signal,sys,time,traceback,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(30)
q=json.loads(sys.stdin.buffer.read())
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
sr=q["original_source"];raw=Path(sr["path"]).read_bytes();need(pin(raw)==ident(sr),"whole original stable I/O")
S=types.ModuleType("_adjacent_state_pure_control_io");S.__file__=sr["path"];exec(compile(raw,S.__file__,"exec"),S.__dict__)
out=Path(q["output"]);need(not out.exists(),"fresh adjacent-state pure controls");out.mkdir(parents=True)
R=dict(schema="r47.current47.adjacent-immutable-state-controls.v1",status="STARTING",model_executed=False,SOURCE_executed=False,full_SOURCE_admission=None)
started=time.monotonic_ns();started_cpu=time.process_time_ns();controls=[];calls=[]
def module(name,raw,path):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
def independent_pins(value):
 rows=[step[k]for step in value["steps"]for k in("before","after")]+[value["whole_before"],value["whole_after"]]
 need(len(rows)==152 and len({id(x)for x in rows})==152 and all(type(x)is dict and set(x)=={"bytes","sha256"}for x in rows),"all152 output proof pin dictionaries are independent")
try:
 inputs={n:S.read(r["path"],r)for n,r in q["inputs"].items()}
 inverse=q["whole_inverse"];candidate=q["candidate"]["utf8"].encode();old=inputs["core"]
 need(pin(old)==ident(inverse["before"])and old==inverse["before"]["utf8"].encode()and pin(candidate)==ident(inverse["after"])==ident(q["candidate"])and candidate==inverse["after"]["utf8"].encode(),"complete frozen two Core texts")
 body=old
 for e in inverse["edits"]:
  a,b=e["before"].encode(),e["after"].encode();need(body.count(a)==1,"one complete forward edit");body=body.replace(a,b)
 need(body==candidate,"entire five-step Core forward")
 for e in reversed(inverse["edits"]):
  a,b=e["after"].encode(),e["before"].encode();need(body.count(a)==1,"one complete reverse edit");body=body.replace(a,b)
 need(body==old and len(inverse["edits"])==5,"entire five-step Core inverse")
 def split_function(raw):
  tree=ast.parse(raw);nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="positioned_union_inverse"];need(len(nodes)==1,"one full original function")
  n=nodes[0];lines=raw.splitlines(keepends=True);return b"".join(lines[:n.lineno-1]),b"".join(lines[n.lineno-1:n.end_lineno]),b"".join(lines[n.end_lineno:])
 a,b=split_function(old),split_function(candidate)
 need(a[0]==b[0]and a[2]==b[2]and pin(a[1])==ident(inverse["before_function"])and pin(b[1])==ident(inverse["after_function"]),"all other Core bytes unchanged and both entire target functions exact")
 core_row=S.put(out/"CANDIDATE_CORE.py",candidate);inverse_row=S.put(out/"WHOLE_CORE_INVERSE.json",inverse)
 A=module("_exact_old_adjacent_state_core",old,q["inputs"]["core"]["path"]);C=module("_candidate_adjacent_state_core",candidate,core_row["path"])
 def entry(raw):return dict(text=raw.decode(),**pin(raw))
 before={f"f{i:03d}":f"F{i:03d}(B)\n".encode()for i in range(70)}
 after={f"f{i:03d}":f"F{i:03d}(AFTER,{i:03d})\n".encode()for i in range(70)}
 helpers={f"h{i}":f"H{i}(NEW)\n".encode()for i in range(5)}
 baseline=b"HEADER\n"+b"".join(before.values())+b"FOOTER\n"
 semantic=b"HEADER\n"
 placements={0:"h2",13:"h0",27:"h4",48:"h1",69:"h3"}
 for i,(name,raw)in enumerate(after.items()):
  semantic+=raw
  if i in placements:semantic+=helpers[placements[i]]
 semantic+=b"FOOTER\n"
 union=dict(functions={n:dict(before=entry(before[n]),after=entry(after[n]))for n in before},new_helpers={n:entry(helpers[n])for n in("h4","h0","h3","h1","h2")},parent_runtime=pin(baseline))
 old_result=A.positioned_union_inverse(semantic,union,baseline);new_result=C.positioned_union_inverse(semantic,union,baseline)
 need(S.enc(old_result)==S.enc(new_result),"complete non-tail75+75 original/candidate toy result equality");independent_pins(old_result);independent_pins(new_result)
 controls.append(dict(name="complete75_non_tail_helpers_value_and152_independent_dicts",passed=True))
 cases=[]
 def case(name,sem=None,base=None,change=None):
  u=copy.deepcopy(union)
  if change is not None:change(u)
  cases.append((name,semantic if sem is None else sem,u,baseline if base is None else base))
 case("wrong_complete_baseline",base=baseline+b"changed")
 case("missing_function",change=lambda u:u["functions"].pop("f000"))
 case("extra_function",change=lambda u:u["functions"].update(extra=copy.deepcopy(u["functions"]["f000"])))
 case("missing_helper",change=lambda u:u["new_helpers"].pop("h0"))
 case("extra_helper",change=lambda u:u["new_helpers"].update(extra=copy.deepcopy(u["new_helpers"]["h0"])))
 case("before_full_pin",change=lambda u:u["functions"]["f000"]["before"].update(sha256="0"*64))
 case("after_full_pin",change=lambda u:u["functions"]["f000"]["after"].update(sha256="0"*64))
 case("helper_full_pin",change=lambda u:u["new_helpers"]["h0"].update(sha256="0"*64))
 case("absent_full_after_body",change=lambda u:u["functions"]["f000"].update(after=entry(b"ABSENT_AFTER\n")))
 case("duplicate_full_after_body",sem=semantic+after["f000"])
 case("absent_full_helper_body",sem=semantic.replace(helpers["h0"],b""))
 case("duplicate_full_helper_body",sem=semantic+helpers["h0"])
 def failure(m,sem,u,base):
  try:m.positioned_union_inverse(sem,u,base)
  except BaseException as e:return dict(type=type(e).__name__,text=str(e))
  raise AssertionError("negative construction was accepted")
 for name,sem,u,base in cases:
  a=failure(A,sem,u,base);b=failure(C,sem,u,base)
  need(a==b,"whole original and candidate negative outcome "+name);controls.append(dict(name=name,passed=True,original=a,candidate=b))
 for name,sem,base in(("mutable_semantic",bytearray(semantic),baseline),("mutable_baseline",semantic,bytearray(baseline))):
  e=failure(C,sem,union,base);need(e["type"]=="AssertionError"and"immutable complete source bytes"in e["text"],"immutable-only guard");controls.append(dict(name=name,passed=True,candidate=e,original_SOURCE_inputs_are_exact_bytes=True))
 def mutant(name,needle,replacement,count,kind):
  need(candidate.count(needle)==count,"complete exact mutation anchor")
  code=candidate.replace(needle,replacement,1);m=module("_adjacent_mutant_"+name,code,out/(name+".py"))
  if kind=="alias":
   result=m.positioned_union_inverse(semantic,union,baseline);need(S.enc(result)==S.enc(old_result),"alias mutant preserves all values")
   try:independent_pins(result)
   except AssertionError as e:outcome=dict(type=type(e).__name__,text=str(e))
   else:raise AssertionError("shared proof dict mutation escaped")
  else:outcome=failure(m,semantic,union,baseline)
  if name=="equal_bytes_new_inverse_object":need(outcome["text"]=="identical immutable inverse-state object before adjacent pin reuse","exact inverse object-identity rejection")
  if name=="equal_bytes_new_replay_object":need(outcome["text"]=="identical immutable replay-state object before adjacent pin reuse","exact replay object-identity rejection")
  controls.append(dict(name=name,passed=True,rejected_mutation=True,error=outcome))
 mutant("equal_bytes_new_inverse_object",b"  body=next_body;body_pin=next_pin;pinned_body=body\n",b"  body=next_body;body_pin=next_pin;pinned_body=memoryview(body).tobytes()\n",2,"failure")
 mutant("equal_bytes_new_replay_object",b"  replay_pin=pin(replay);pinned_replay=replay\n",b"  replay_pin=pin(replay);pinned_replay=memoryview(replay).tobytes()\n",1,"failure")
 mutant("shared_output_pin_dictionary",b"before=dict(body_pin),after=dict(next_pin)",b"before=body_pin,after=next_pin",2,"alias")
 mutant("stale_inverse_pin",b"  body=next_body;body_pin=next_pin;pinned_body=body\n",b"  body=next_body;pinned_body=body\n",2,"failure")
 mutant("stale_replay_pin",b"  replay_pin=pin(replay);pinned_replay=replay\n",b"  pinned_replay=replay\n",1,"failure")
 need(len(controls)==20 and all(r["passed"]for r in controls),"all20 full pure construction controls")
 print(json.dumps(dict(phase="all20_pure_controls_complete",model_executed=False),sort_keys=True),flush=True)
 z=zlib.decompressobj();prior_raw=z.decompress(inputs["existing_relation"],67108865);prior_raw+=z.flush()
 need(z.eof and not z.unused_data and not z.unconsumed_tail and len(prior_raw)<=67108864,"whole existing actual source relation")
 prior=S.parse(prior_raw)
 need(prior["complete_current_semantic"]["whole_utf8"].encode()==inputs["semantic"]and prior["original4456_baseline"]["whole_utf8"].encode()==inputs["baseline"]and prior["current_spec"]["whole_utf8"].encode()==inputs["union"],"complete candidate inputs equal the actual original source relation")
 expected=prior["exact_function_and_helper_positional_inverse"];prior_decoded=pin(prior_raw);del prior_raw,prior,z
 union=S.parse(inputs["union"]);function=C.positioned_union_inverse;original_pin=C.pin
 def measured_pin(raw):
  wall=time.monotonic_ns();cpu=time.process_time_ns();value=original_pin(raw)
  calls.append(dict(index=len(calls),input=value,wall_ns=time.monotonic_ns()-wall,cpu_ns=time.process_time_ns()-cpu));return value
 wall=time.monotonic_ns();cpu=time.process_time_ns();C.pin=measured_pin
 try:result=function(inputs["semantic"],union,inputs["baseline"])
 finally:C.pin=original_pin
 elapsed=time.monotonic_ns()-wall;elapsed_cpu=time.process_time_ns()-cpu
 need(C.pin is original_pin and C.positioned_union_inverse is function,"measuring wrapper restored and entire original candidate function retained")
 need(S.enc(result)==S.enc(expected)and len(result["steps"])==75,"all complete original150 stage proof bytes identical to actual-v2");independent_pins(result)
 wanted=[]
 for i,(name,row)in enumerate(union["functions"].items()):
  step=expected["steps"][i];need(step["kind"]=="function"and step["name"]==name,"original complete function step order")
  a,b=ident(row["before"]),ident(row["after"]);wanted.extend((a,b))
  if i==0:wanted.append(step["before"])
  wanted.extend((step["after"],b,a))
 for name,row in union["new_helpers"].items():wanted.append(ident(row))
 for step in expected["steps"][70:]:
  need(step["kind"]=="helper","original complete helper step order");wanted.extend((step["after"],ident(union["new_helpers"][step["name"]])))
 wanted.append(expected["steps"][-1]["after"])
 for step in reversed(expected["steps"]):wanted.append(step["before"])
 wanted.extend((ident(q["inputs"]["baseline"]),ident(q["inputs"]["semantic"])))
 need(len(wanted)==len(calls)==444 and [r["input"]for r in calls]==wanted,"every actual new-state and endpoint hash, in exact independent complete order")
 result_row=S.put(out/"COMPLETE_ORIGINAL_INVERSE_RESULT.json",result)
 profile=dict(schema="r47.current47.adjacent-state-complete-profile.v1",ordered_completed_pin_calls=calls,independent_expected_pin_calls=wanted,full_function_wall_ns=elapsed,full_function_cpu_ns=elapsed_cpu,pin_calls=len(calls),large_pin_calls=sum(r["input"]["bytes"]>=1000000 for r in calls),all_pin_bytes=sum(r["input"]["bytes"]for r in calls),all_pin_cpu_ns=sum(r["cpu_ns"]for r in calls),all_pin_wall_ns=sum(r["wall_ns"]for r in calls),original150_stage_complete_result_equal=True,diagnostic_only=True)
 profile_row=S.put(out/"COMPLETE_PROFILE.json",profile)
 proof_row=S.put(out/"COMPLETE_CONTROLS.json",dict(schema="r47.current47.adjacent-state-complete-controls.v1",controls=controls,whole_five_edit_forward_inverse=True,all_other_Core_bytes_unchanged=True,original150_stage_complete_result_equal=True,every_new_state_hashed=True,whole_independent444_pin_sequence_equal=True,all152_output_pin_dicts_independent=True,actual_original_proof=q["inputs"]["existing_relation"],actual_original_proof_decoded=prior_decoded,model_executed=False,SOURCE_executed=False,full_SOURCE_admission=None))
 for name,row in q["inputs"].items():need(S.read(row["path"],row)==inputs[name],"every original full input unchanged")
 R.update(status="PASS_ADJACENT_STATE_COMPLETE_ORIGINAL_PROOF_AND20_CONTROLS",candidate=core_row,whole_inverse=inverse_row,result=result_row,profile=profile_row,controls=proof_row,full_function_wall_ns=elapsed,full_function_cpu_ns=elapsed_cpu,pin_calls=len(calls),large_pin_calls=profile["large_pin_calls"],all_pin_bytes=profile["all_pin_bytes"],all_pin_cpu_ns=profile["all_pin_cpu_ns"],control_count=len(controls),all_original_input_bytes_reread=True,resource=dict(cpu_seconds=15,wall_seconds=30,memory_bytes=536870912))
except BaseException as error:R.update(status="FAIL_ADJACENT_STATE_CONTROLS",error=dict(type=type(error).__name__,text=str(error),traceback=traceback.format_exc()))
R.update(elapsed_ns=time.monotonic_ns()-started,cpu_ns=time.process_time_ns()-started_cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
R["request"]=S.put(out/"REQUEST.json",q);rp=S.put(out/"REPORT.json",R);print(json.dumps(dict(status=R["status"],report=rp,function_cpu_ns=R.get("full_function_cpu_ns")),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"]=="PASS_ADJACENT_STATE_COMPLETE_ORIGINAL_PROOF_AND20_CONTROLS"else 2)
