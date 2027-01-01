"""Actual independent finite-empty-forwarder controls with the unchanged HIA VM."""
import argparse,copy,hashlib,json,os,resource,time,types
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175")
PINS={
 "V":(ROOT/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py",7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
 "T":(ROOT/"source/af72-total-constants-v1/controls/TOTAL_CONSTANTS_OPTIMIZER.py",9679,"52118cf0c8e83c051b37d61b8fa72b87f0ffd8aa1256f05d2fb93b60a6112156"),
 "P":(ROOT/"source/finite-empty-forwarders-v1/controls/ELIMINATE_FINITE_EMPTY_FORWARDERS.py",1560,"d57d1bd2236c5111e5f7bd99b6e3bd6a5fd000c00891537e5d8a79dbd9eb1aba"),
 "C":(ROOT/"source/finite-empty-forwarders-v1/controls/CHECK_FINITE_EMPTY_FORWARDERS.py",7557,"c0c5aeaa0522649f9381e80fd9a8223fba7cfaff163364fedde941dbd1bd9653")}
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(j):return(json.dumps(j,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def stat9(p):
 s=p.stat();return[getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")]
def body(n,p,r,b,effects=""):return("fn "+n+"("+p+") -> ("+r+") effects("+effects+") entry(e)\n"+b+"end\n").encode()
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);x=ap.parse_args()
 x.output.mkdir(parents=True,exist_ok=False);start=time.monotonic();cpu=time.process_time();inputs={};mods={}
 report={"schema":"heptatorch.finite-empty-forwarder.actual-controls.v1","status":"CHECKING",
  "native_executed":False,"SOURCE_executed":False,"Torch_executed":False,"full_SOURCE_admission":False,
  "aggregate_cgroup_qualification":False}
 positives=[];negatives=[];dynamics=[]
 try:
  for k,(p,n,h)in PINS.items():
   s=stat9(p);r=p.read_bytes();assert s==stat9(p)and pin(r)=={"bytes":n,"sha256":h}
   m=types.ModuleType(k);m.__file__=str(p);exec(compile(r,str(p),"exec"),m.__dict__);mods[k]=m
   inputs[str(p)]={"pin":pin(r),"nine_fields":s}
  V,T,P,C=[mods[k]for k in("V","T","P","C")]
  def check(n,b,a=None,c=None,count=None):
   if a is None:a,c=P.propose(b,V,T)
   q=C.verify(b,a,c,[pin(b),pin(a)],V)
   if count is not None:assert len(q["removed_blocks"])==count,(n,q)
   positives.append({"name":n,"before_text":b.decode(),"after_text":a.decode(),"certificate":c,"proof":q})
   return b,a,c
  chain=body("chain","x:u64,y:u64","u64",'''block e(x:u64,y:u64)
  z:u64 = int.sub.wrap(x,y)
  jump a(z,y)
block a(x:u64,y:u64)
  jump b(y,x)
block b(x:u64,y:u64)
  jump done(x,y)
block done(x:u64,y:u64)
  z:u64 = bit.xor(x,y)
  ret(z)
''')
  chain_case=check("finite_permuted_parameter_chain",chain,count=2)
  shared=body("shared","c:bool,x:u64,y:u64","u64",'''block e(c:bool,x:u64,y:u64)
  branch c a(x,y) a(y,x)
block a(x:u64,y:u64)
  jump done(y,x)
block done(x:u64,y:u64)
  z:u64 = int.sub.wrap(x,y)
  ret(z)
''')
  shared_case=check("both_ordered_conditional_inputs",shared,count=1)
  memory=body("memory","m:mutbuf,n:mutbuf,i:usize,j:usize,v:u8,c:bool","u8",'''block e(m:mutbuf,n:mutbuf,i:usize,j:usize,v:u8,c:bool)
  _ = buffer.store(m,i,v)
  branch c a(n,j,m) a(m,j,n)
block a(x:mutbuf,j:usize,unused:mutbuf)
  jump done(j,x)
block done(j:usize,x:mutbuf)
  v:u8 = buffer.load(x,j)
  z:u8 = call(v) {"function":"id8"}
  ret(z)
''',"read,write")
  memory_case=check("alias_and_unused_reference_parameter",memory,count=1)
  loop=body("finite_loop","n:u64,x:u64","u64",'''block e(n:u64,x:u64)
  jump loop(n,x)
block loop(n:u64,x:u64)
  zero:u64 = const() {"value":0}
  c:bool = compare.gt(n,zero)
  branch c more(n,x) done(x)
block more(n:u64,x:u64)
  one:u64 = const() {"value":1}
  n:u64 = int.sub.wrap(n,one)
  x:u64 = int.add.wrap(x,n)
  jump a(n,x)
block a(n:u64,x:u64)
  jump b(x,n)
block b(x:u64,n:u64)
  jump loop(n,x)
block done(x:u64)
  ret(x)
''')
  loop_case=check("finite_forwarders_inside_loop",loop,count=2)
  cycle=body("cycle","c:bool,x:u64,y:u64","u64",'''block e(c:bool,x:u64,y:u64)
  branch c a(x,y) done(x)
block a(x:u64,y:u64)
  jump b(y,x)
block b(x:u64,y:u64)
  jump a(x,y)
block done(x:u64)
  ret(x)
''')
  cycle_case=check("pure_forwarding_cycle_preserved",cycle,count=0)
  protected=chain.replace(b"fn chain(",b"fn r56_sgd_rankn_guarded_metadata_address_v5(",1)
  protected_case=check("protected_complete_body",protected,count=0)
  manual_after=body("chain","x:u64,y:u64","u64",'''block e(x:u64,y:u64)
  z:u64 = int.sub.wrap(x,y)
  jump done(y,z)
block done(x:u64,y:u64)
  z:u64 = bit.xor(x,y)
  ret(z)
''')
  manual_cert={"schema":"heptatorch.finite-empty-forwarder-proposal.v1","name":"chain","protected":False,
   "semantics_admitted":False,"removed_blocks":["a","b"],"forwarding_paths":{"a":["a","b","done"],"b":["b","done"]}}
  manual_case=check("manual_complete_path_not_proposer",chain,manual_after,manual_cert,2)
  def reject(name,b,a,c,expected):
   ps=[pin(b),pin(a)]
   try:C.verify(b,a,c,ps,V)
   except C.Refusal as e:
    assert e.code==expected,(name,e.code,expected)
    negatives.append({"name":name,"before_text":b.decode(),"after_text":a.decode(),"certificate":c,
     "updated_complete_pins":ps,"rejected_by":e.code,"detail":str(e)})
    return
   raise AssertionError("accepted semantic mutation: "+name)
  b,a,c=chain_case
  reject("candidate_op",b,a.replace(b"int.sub.wrap(x,y)",b"int.add.wrap(x,y)"),copy.deepcopy(c),"ORDINARY_OPERATION_BYTES")
  reject("candidate_removed_op",b,a.replace(b"  z:u64 = int.sub.wrap(x,y)\n",b""),copy.deepcopy(c),"ORDINARY_OPERATION_BYTES")
  reject("candidate_argument_order",b,a.replace(b"jump done(y,z)",b"jump done(z,y)"),copy.deepcopy(c),"REDIRECT_VALUES")
  reject("candidate_target",b,a.replace(b"jump done(y,z)",b"jump e(y,z)"),copy.deepcopy(c),"REDIRECT_TARGET")
  reject("candidate_terminal_kind",b,a.replace(b"jump done(y,z)",b"ret(z)"),copy.deepcopy(c),"TERMINAL_KIND")
  reject("candidate_return",b,a.replace(b"ret(z)",b"ret(x)"),copy.deepcopy(c),"RETURN_BYTES")
  reject("candidate_effects",b,a.replace(b"effects()",b"effects(read)"),copy.deepcopy(c),"FUNCTION_ABI")
  reject("candidate_header",b,a.replace(b"done(x:u64,y:u64)",b"done(x:usize,y:u64)"),copy.deepcopy(c),"RETAINED_HEADERS")
  reject("original_removed_side_effect",b.replace(b"block a(x:u64,y:u64)\n",b"block a(x:u64,y:u64)\n  _ = call(x) {\"function\":\"effect\"}\n"),a,copy.deepcopy(c),"OPERATION_FREE_FORWARDER")
  reject("original_removed_conditional",b.replace(b"jump b(y,x)",b"branch x b(y,x) b(x,y)"),a,copy.deepcopy(c),"OPERATION_FREE_FORWARDER")
  reject("original_undefined_forwarded_value",b.replace(b"jump b(y,x)",b"jump b(y,missing)"),a,copy.deepcopy(c),"DEFINED_VALUES")
  reject("original_forwarding_parameter_type",b.replace(b"block a(x:u64,y:u64)",b"block a(x:usize,y:u64)"),a,copy.deepcopy(c),"EDGE_TYPES")
  reject("original_retained_undefined_input",b.replace(b"int.sub.wrap(x,y)",b"int.sub.wrap(x,missing)"),a.replace(b"int.sub.wrap(x,y)",b"int.sub.wrap(x,missing)"),copy.deepcopy(c),"DEFINED_VALUES")
  reject("original_duplicate_parameter",b.replace(b"block a(x:u64,y:u64)",b"block a(x:u64,x:u64)"),a,copy.deepcopy(c),"PARAMETER_UNIQUE")
  d=copy.deepcopy(c);d["removed_blocks"]=["a","a"];reject("duplicate_removed_block",b,a,d,"REMOVED_POPULATION")
  d=copy.deepcopy(c);d["removed_blocks"]=["e","a","b"];reject("entry_removed",b,a,d,"ENTRY_RETAINED")
  d=copy.deepcopy(c);d["removed_blocks"]=["b","a"];reject("removed_order",b,a,d,"COMPLETE_BLOCK_PROJECTION")
  d=copy.deepcopy(c);del d["forwarding_paths"]["a"];reject("missing_path",b,a,d,"COMPLETE_PATH_POPULATION")
  d=copy.deepcopy(c);d["forwarding_paths"]["a"]=["a","b","a"];reject("cyclic_path",b,a,d,"FINITE_PATH")
  d=copy.deepcopy(c);d["forwarding_paths"]["a"]=["a","b"];reject("removed_endpoint",b,a,d,"PATH_ENDPOINT")
  d=copy.deepcopy(c);d["forwarding_paths"]["a"]=["a","done"];reject("skipped_actual_jump",b,a,d,"ACTUAL_PATH_EDGE")
  d=copy.deepcopy(c);d["semantics_admitted"]=True;reject("proposal_scope",b,a,d,"PROPOSAL_SCOPE")
  d=copy.deepcopy(c);d["name"]="other";reject("proposal_name",b,a,d,"CERTIFICATE_ROLE")
  b,a,c=shared_case
  reject("candidate_changed_branch_condition",b,a.replace(b"branch c ",b"branch x "),copy.deepcopy(c),"BRANCH_CONDITION")
  reject("original_nonboolean_condition",b.replace(b"c:bool",b"c:u64"),a.replace(b"c:bool",b"c:u64"),copy.deepcopy(c),"BOOLEAN_CONDITION")
  b,a,c=memory_case
  reject("candidate_first_trap_store",b,a.replace(b"buffer.store(m,i,v)",b"buffer.store(m,j,v)"),copy.deepcopy(c),"ORDINARY_OPERATION_BYTES")
  reject("candidate_call_target",b,a.replace(b'{"function":"id8"}',b'{"function":"other"}'),copy.deepcopy(c),"ORDINARY_OPERATION_BYTES")
  b,a,c=protected_case
  reject("protected_byte_change",b,a.replace(b"jump a(z,y)",b"jump a(y,z)"),copy.deepcopy(c),"PROTECTED_BODY")
  helpers={"id8":body("id8","v:u8","u8","block e(v:u8)\n  ret(v)\n").decode()}
  def execute(raw,values):
   name=V.parse(raw.decode())["name"];machine=V.VM({**helpers,name:raw.decode()},maximum_steps=10000);args=copy.deepcopy(values)
   try:terminal={"return":machine.run(name,args)}
   except V.SourceTrap as e:
    assert str(e)!="source step limit";terminal={"first_trap":str(e),"stack":e.hia_stack}
   return{"terminal":terminal,"calls":dict(machine.calls),"stores":machine.stores,"returns":machine.returns,
    "final_buffers":[list(v)for v in args if isinstance(v,bytearray)]},machine.steps
  memories=[]
  for n in(0,1,3):
   for i,j in[(0,0),(0,2),(3,0)]:
    for c in(False,True):
     for alias in(False,True):
      m=bytearray(range(n));other=m if alias else bytearray(reversed(range(n)));memories.append([m,other,i,j,213,c])
  samples=[("chain",chain_case,[[x,y]for x,y in[(0,0),(0,1),(1,0),(17,39),((1<<64)-1,1)]]),
   ("shared",shared_case,[[c,x,y]for c in(False,True)for x,y in[(0,1),(17,39),((1<<64)-1,7)]]),
   ("memory",memory_case,memories),
   ("loop",loop_case,[[n,x]for n in(0,1,2,5)for x in(0,(1<<64)-1)]),
   ("cycle_exit",cycle_case,[[False,17,39],[False,0,0]]),
   ("manual",manual_case,[[0,1],[17,39]])]
  for name,case,ss in samples:
   b,a,c=case
   for vals in ss:
    old,os_=execute(b,vals);new,ns=execute(a,vals);assert enc(old)==enc(new),(name,vals,old,new)
    dynamics.append({"name":name,"inputs":[list(v)if isinstance(v,bytearray)else v for v in vals],
     "input_alias_pairs":[[i,j]for i,v in enumerate(vals)for j,w in enumerate(vals)if i<j and isinstance(v,bytearray)and v is w],
     "before":old,"after":new,"original_steps":os_,"candidate_steps":ns,"instrumentation_step_count_excluded":True})
  assert(len(positives),len(negatives),len(dynamics))==(7,28,59),(len(positives),len(negatives),len(dynamics))
  for path,row in inputs.items():
   p=Path(path);assert stat9(p)==row["nine_fields"]and pin(p.read_bytes())==row["pin"]
  proof={"positives":positives,"updated_pin_semantic_refusals":negatives,"original_VM_comparisons":dynamics,"fixed_inputs":inputs}
  raw=enc(proof);(x.output/"COMPLETE_CONTROLS_PROOF.json").write_bytes(raw)
  report.update(status="PASS_7_POSITIVES_28_REFUSALS_59_ORIGINAL_VM_COMPARISONS",proof=pin(raw),
   positives=len(positives),semantic_refusals=len(negatives),VM_comparisons=len(dynamics),all_fixed_inputs_rechecked=True)
 except BaseException as e:report.update(status="FAIL",error_type=type(e).__name__,error=str(e));raise
 finally:
  report.update(elapsed_seconds=time.monotonic()-start,process_CPU_seconds=time.process_time()-cpu,
   RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)),
   nice=os.getpriority(os.PRIO_PROCESS,0))
  (x.output/"REPORT.json").write_bytes(enc(report))
 print(json.dumps(report))
if __name__=="__main__":main()
