results=[]
def rejected(label,call):
 try:call()
 except (AssertionError,ValueError,KeyError,TypeError):results.append(dict(label=label,rejected=True));return
 raise AssertionError("bad source accepted "+label)
for key,value in [("source_sha256","0"*64),("functions",1304),("functions",True),("native_sha256","0"*64),("build_sha256","0"*64),("source_cases",2729),("query_calls",5459),("model_qualification_transferred",True),("model_qualification_transferred",0),("original_session_timeout_seconds",121),("outer_actual_timeout_seconds",7201),("pure_replay_native_launch",True)]:
 obj=copy.deepcopy(contract);obj[key]=value;rejected("binding/"+key+"/"+repr(value),lambda obj=obj:q.binding(obj))
proof=json.loads(read(O/"source-admission/admission.json"))["source_inverse"]
for key,value in [("source_sha256","0"*64),("functions",1304),("functions",True),("source_contract_sha256","0"*64),("whole_original_parent_byte_inverse",False),("whole_typed_parent_byte_inverse",False),("all_kernel_complete_bytes_preserved",False),("native_qualification_transferred",True),("native_qualification_transferred",0),("full_upstream_contract_qualified",True),("parent_source_sha256","0"*64),("typed_parent_source_sha256","0"*64),("changed",["command"])]:
 obj=copy.deepcopy(proof);obj[key]=value;rejected("proof/"+key,lambda obj=obj:q.combined_proof(obj))
for role in ("missing","reordered","not-exact","different-original144"):
 obj=copy.deepcopy(proof);rr=obj["all_three_independent_candidates_reconstructed"]
 if role=="missing":rr.pop()
 elif role=="reordered":rr.reverse()
 elif role=="not-exact":rr[1]["exact"]=False
 else:rr[1]["sha256"]="0"*64
 rejected("proof/"+role,lambda obj=obj:q.combined_proof(obj))
raw=read(COLD/"actual-authority-raw-v1.json",additions[str(COLD/"actual-authority-raw-v1.json")])
for role in ("bad-job","failed","nonzero","undurable","incomplete","timeout","cancel","wrong-output-job","short-output","missing-eof","changed-text","unsynced","truncated"):
 obj=json.loads(raw)
 def event(key):return json.loads(obj[key]["content"][0]["text"])
 st,out=event("status"),event("output")
 if role=="bad-job":st["job_id"]="wrong"
 elif role=="failed":st["state"]="failed"
 elif role=="nonzero":st["exit_code"]=1
 elif role=="undurable":st["output_durable"]=False
 elif role=="incomplete":st["output_complete"]=False
 elif role=="timeout":st["timed_out"]=True
 elif role=="cancel":st["cancelled"]=True
 elif role=="wrong-output-job":out["job_id"]="wrong"
 elif role=="short-output":out["stdout"]["next_offset"]-=1
 elif role=="missing-eof":out["stdout"]["eof"]=False
 elif role=="changed-text":out["stdout"]["text"]+="x"
 elif role=="unsynced":st["log_synced"]["stdout"]=False
 elif role=="truncated":st["log_truncated"]["stdout"]=True
 obj["status"]["content"][0]["text"]=json.dumps(st);obj["output"]["content"][0]["text"]=json.dumps(out)
 rejected("authority/"+role,lambda obj=obj:q.wrapped_authority(enc(obj),"1a267e30b09-10ced-b554"))
# Exercise only the frozen fixture's Python call sequence with explicit inert IO; this is not HIA/native credit.
class Prod:
 def create(self,w,n,dtype,shape,raw,requires):n.events.append(("create",dtype,shape,raw.hex(),requires));return 10
class Old:
 def view_packet(self,w,root,shape,strides,offset):return(111,root,shape,strides,offset)
class N:
 def __init__(self):self.events=[]
 def run(self,commands):self.events.extend(commands);return[dict(value=20)]
 def one(self,*cmd):
  self.events.append(cmd)
  if cmd[0]==19:return dict(value=30)
  if cmd[0]==90:return dict(value=cmd[1])
  return dict(value=0)
fixture=[]
for requires in (False,True):
 spec=dict(physical_hex="0000803f"*6,width=4,dtype=0,shape=[2,3],strides=[1,2],offset=0,requires_grad=requires)
 n=N();result=q.create_input(n,dict(prod=Prod(),old=Old(),wire=None),spec)
 expected=[("create",0,[6],spec["physical_hex"],0),(111,10,[2,3],[1,2],0),(19,20),(41,20)]+([(90,30,1)]if requires else [])
 need(result==(10,30)and n.events==expected,"complete real detach fixture sequence")
 fixture.append(dict(requires_grad=requires,events=n.events,fixture_only_python_call_sequence=True))
need(len(results)==42,"all original planned new source refusal controls")
inherited_refusals=len(results)
for key,value in[("schema","wrong"),("previous_source_sha256","0"*64),("previous_functions",1312),("previous_functions",True),("previous_qualifier_sha256","0"*64),("previous_contract_sha256","0"*64)]:
 obj=copy.deepcopy(contract);obj[key]=value;rejected("new-previous-binding/"+key+"/"+repr(value),lambda obj=obj:q.binding(obj))
for key,value in[("previous_source_sha256","0"*64),("previous_functions",1312),("previous_functions",True),("whole_previous_parent_byte_inverse",False),("all1312_other_previous_functions_unchanged",False),("changed_previous_functions",[]),("added_previous_functions",[])]:
 obj=copy.deepcopy(proof);obj[key]=value;rejected("new-previous-proof/"+key+"/"+repr(value),lambda obj=obj:q.combined_proof(obj))
previous=json.loads(read(O/"source-admission/admission.json"))["previous1313_custody"]["complete_original1313_proof"]
rejected("new-previous-proof/entire-old1313-proof",lambda:q.combined_proof(previous))
need(len(results)==56 and len(results)-inherited_refusals==14,"all original42 and additional14 source refusals")
dump(O/"source-controls.json",dict(status="PASS_SOURCE_BINDING_CONTROLS_ONLY",refusals=len(results),inherited_refusals=inherited_refusals,new_previous_refusals=len(results)-inherited_refusals,results=results,fixture_sequences=fixture,native_executed=False,Torch_executed=False,actual_packet_controls_run=False))
