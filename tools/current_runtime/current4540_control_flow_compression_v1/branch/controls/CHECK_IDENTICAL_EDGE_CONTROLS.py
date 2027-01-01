"""Actual controls for identical-successor branches and finite-region composition."""
import argparse,copy,hashlib,json,os,resource,time,types
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175")
PINS={
 "V":(ROOT/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py",7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
 "T":(ROOT/"source/af72-total-constants-v1/controls/TOTAL_CONSTANTS_OPTIMIZER.py",9679,"52118cf0c8e83c051b37d61b8fa72b87f0ffd8aa1256f05d2fb93b60a6112156"),
 "P":(ROOT/"source/identical-branch-edges-v1/controls/COLLAPSE_IDENTICAL_BRANCH_EDGES.py",879,"67b4636bb5ead57af22b69c91225c19a81ba79e12a073c420ebf44e7795fcf2d"),
 "C":(ROOT/"source/identical-branch-edges-v1/controls/CHECK_IDENTICAL_BRANCH_EDGES.py",4871,"34cefe997ac7e83013d0da4852aec1a57906f5bd604d89dea8a300469da9f635"),
 "R":(ROOT/"source/single-predecessor-regions-v1/controls/SINGLE_PREDECESSOR_REGIONS.py",3252,"97f9b7d9787153e3f35d379f7e289b2f5c3e3146776ec0366e57a4c0deb4c268"),
 "RC":(ROOT/"source/single-predecessor-regions-v1/controls/CHECK_FINITE_REGIONS.py",9096,"56073319d349d23e12118ed353883319f937630a5c4983f87f55c4f73c87b274")}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(j):return (json.dumps(j,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def stat9(p):
 s=p.lstat();return [getattr(s,n)for n in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")]
def body(n,p,r,b,effects=""):
 return ("fn "+n+"("+p+") -> ("+r+") effects("+effects+") entry(e)\n"+b+"end\n").encode()
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);x=ap.parse_args()
 x.output.mkdir(parents=True,exist_ok=False);start=time.monotonic();cpu=time.process_time();inputs={};mods={}
 report={"schema":"heptatorch.identical-successor-branch.actual-controls.v1","status":"CHECKING",
  "native_executed":False,"SOURCE_executed":False,"Torch_executed":False,"full_SOURCE_admission":False,
  "aggregate_cgroup_qualification":False}
 positives=[];negatives=[];dynamics=[]
 try:
  for k,(p,n,h)in PINS.items():
   s=stat9(p);r=p.read_bytes();assert s==stat9(p)and pin(r)=={"bytes":n,"sha256":h},(k,pin(r))
   m=types.ModuleType(k);m.__file__=str(p);exec(compile(r,str(p),"exec"),m.__dict__);mods[k]=m
   inputs[str(p)]={"pin":pin(r),"nine_fields":s}
  V,T,P,C,R,RC=[mods[k]for k in("V","T","P","C","R","RC")]
  def check(n,b,a=None,c=None,count=None):
   if a is None:a,c=P.propose(b,V,T)
   q=C.verify(b,a,c,[pin(b),pin(a)],V)
   if count is not None:assert len(q["rewritten_blocks"])==count,(n,q)
   fused,fc=R.propose(a,V,T);fq=RC.verify(a,fused,fc,[pin(a),pin(fused)],V)
   positives.append({"name":n,"before_text":b.decode(),"branch_only_text":a.decode(),"fused_text":fused.decode(),
    "branch_certificate":c,"branch_proof":q,"region_certificate":fc,"region_proof":fq})
   return b,a,c,fused
  scalar=body("scalar","c:bool,x:u64,y:u64","u64",'''block e(c:bool,x:u64,y:u64)
  z:u64 = int.sub.wrap(x,y)
  branch c next(z,y) next(z,y)
block next(a:u64,b:u64)
  r:u64 = bit.xor(a,b)
  ret(r)
''')
  scalar_case=check("two_boolean_edges_same_values",scalar,count=1)
  memory=body("memory","m:mutbuf,n:mutbuf,i:usize,j:usize,v:u8,c:bool","u8",'''block e(m:mutbuf,n:mutbuf,i:usize,j:usize,v:u8,c:bool)
  _ = buffer.store(m,i,v)
  branch c next(n,j) next(n,j)
block next(n:mutbuf,j:usize)
  v:u8 = buffer.load(n,j)
  z:u8 = call(v) {"function":"id8"}
  ret(z)
''',"read,write")
  memory_case=check("ordered_memory_alias_and_first_trap",memory,count=1)
  loop=body("finite_loop","c:bool,n:u64,x:u64","u64",'''block e(c:bool,n:u64,x:u64)
  branch c loop(n,x) loop(n,x)
block loop(n:u64,x:u64)
  zero:u64 = const() {"value":0}
  c:bool = compare.gt(n,zero)
  branch c more(n,x) done(x)
block more(n:u64,x:u64)
  one:u64 = const() {"value":1}
  n:u64 = int.sub.wrap(n,one)
  x:u64 = int.add.wrap(x,n)
  c:bool = const() {"value":false}
  branch c loop(n,x) loop(n,x)
block done(x:u64)
  ret(x)
''')
  loop_case=check("loop_backedge_repeated_transfer",loop,count=2)
  boolean=body("boolean","c:bool,x:bool","bool",'''block e(c:bool,x:bool)
  c:bool = bool.not(c)
  branch c next(x) next(x)
block next(x:bool)
  ret(x)
''')
  boolean_case=check("condition_shadow_original_order",boolean,count=1)
  multi=body("multi","c:bool,x:u64,y:u64","u64",'''block e(c:bool,x:u64,y:u64)
  x:u64,y:u64 = call(x,y) {"function":"swap"}
  branch c next(y,x) next(y,x)
block next(a:u64,b:u64)
  z:u64 = int.sub.wrap(a,b)
  ret(z)
''')
  multi_case=check("multioutput_call_complete_order",multi,count=1)
  unequal=scalar.replace(b"next(z,y) next(z,y)",b"next(z,y) next(y,z)")
  unequal_case=check("unequal_argument_edges_unchanged",unequal,count=0)
  protected=scalar.replace(b"fn scalar(",b"fn r56_sgd_rankn_guarded_metadata_address_v5(",1)
  protected_case=check("protected_function_unchanged",protected,count=0)
  manual_after=scalar.replace(b"branch c next(z,y) next(z,y)",b"jump next(z,y)")
  manual_cert={"schema":"heptatorch.identical-successor-branch-proposal.v1","name":"scalar","protected":False,
   "rewritten_blocks":["e"],"semantics_admitted":False}
  manual_case=check("independent_manual_proposal",scalar,manual_after,manual_cert,1)
  infinite=body("infinite","c:bool,x:u64","u64",'''block e(c:bool,x:u64)
  branch c e(c,x) e(c,x)
''')
  check("same_entry_self_loop_finite_static_proof",infinite,count=1)
  def reject(name,b,a,c,expected):
   ps=[pin(b),pin(a)]
   try:C.verify(b,a,c,ps,V)
   except C.Refusal as e:
    assert e.code==expected,(name,e.code,expected)
    negatives.append({"name":name,"before_text":b.decode(),"after_text":a.decode(),"certificate":c,
     "updated_complete_pins":ps,"rejected_by":e.code,"detail":str(e)})
    return
   raise AssertionError("accepted semantic mutation: "+name)
  b,a,c,_=scalar_case
  reject("candidate_opcode",b,a.replace(b"int.sub.wrap(x,y)",b"int.add.wrap(x,y)"),copy.deepcopy(c),"ORDINARY_OPERATION_BYTES")
  reject("candidate_input_order",b,a.replace(b"int.sub.wrap(x,y)",b"int.sub.wrap(y,x)"),copy.deepcopy(c),"ORDINARY_OPERATION_BYTES")
  reject("candidate_removed_operation",b,a.replace(b"  z:u64 = int.sub.wrap(x,y)\n",b""),copy.deepcopy(c),"ORDINARY_OPERATION_BYTES")
  reject("candidate_extra_operation",b,a.replace(b"  jump next(z,y)",b'  q:u64 = const() {"value":0}\n  jump next(z,y)'),copy.deepcopy(c),"ORDINARY_OPERATION_BYTES")
  reject("candidate_edge_order",b,a.replace(b"jump next(z,y)",b"jump next(y,z)"),copy.deepcopy(c),"EXACT_NEW_EDGE")
  reject("candidate_changed_terminal_kind",b,a.replace(b"jump next(z,y)",b"ret(z)"),copy.deepcopy(c),"EXACT_CONTROL_KIND")
  reject("old_edges_different_arguments",b.replace(b"next(z,y) next(z,y)",b"next(z,y) next(y,z)"),a,copy.deepcopy(c),"IDENTICAL_ORIGINAL_EDGES")
  reject("old_edges_different_targets",b.replace(b"next(z,y) next(z,y)",b"next(z,y) e(z,y)"),a,copy.deepcopy(c),"IDENTICAL_ORIGINAL_EDGES")
  reject("undefined_original_condition",b.replace(b"branch c ",b"branch missing "),a,copy.deepcopy(c),"DEFINED_BOOLEAN_CONDITION")
  reject("integer_original_condition",b.replace(b"c:bool",b"c:u64"),a.replace(b"c:bool",b"c:u64"),copy.deepcopy(c),"DEFINED_BOOLEAN_CONDITION")
  reject("candidate_effects",b,a.replace(b"effects()",b"effects(read)"),copy.deepcopy(c),"FUNCTION_ABI")
  reject("candidate_entry",b,a.replace(b"entry(e)",b"entry(next)"),copy.deepcopy(c),"FUNCTION_ABI")
  reject("candidate_header_type",b,a.replace(b"next(a:u64,b:u64)",b"next(a:usize,b:u64)"),copy.deepcopy(c),"BLOCK_HEADERS")
  reject("original_edge_type",b.replace(b"next(a:u64,b:u64)",b"next(a:usize,b:u64)"),a.replace(b"next(a:u64,b:u64)",b"next(a:usize,b:u64)"),copy.deepcopy(c),"EDGE_TYPES")
  reject("original_undefined_edge_value",b.replace(b"next(z,y) next(z,y)",b"next(missing,y) next(missing,y)"),a.replace(b"jump next(z,y)",b"jump next(missing,y)"),copy.deepcopy(c),"DEFINED_EDGE_ARGUMENTS")
  reject("original_unknown_target",b.replace(b"next(z,y) next(z,y)",b"missing(z,y) missing(z,y)"),a.replace(b"jump next(z,y)",b"jump missing(z,y)"),copy.deepcopy(c),"TARGET_EXISTS")
  reject("original_undefined_op_input",b.replace(b"int.sub.wrap(x,y)",b"int.sub.wrap(x,missing)"),a.replace(b"int.sub.wrap(x,y)",b"int.sub.wrap(x,missing)"),copy.deepcopy(c),"DEFINED_OPERATION_INPUT")
  reject("duplicate_block_parameter",b.replace(b"block e(c:bool,x:u64,y:u64)",b"block e(c:bool,x:u64,x:u64)"),a.replace(b"block e(c:bool,x:u64,y:u64)",b"block e(c:bool,x:u64,x:u64)"),copy.deepcopy(c),"PARAMETER_UNIQUE")
  for key,value,error in[("rewritten_blocks",[],"COMPLETE_REWRITE_POPULATION"),("name","other","CERTIFICATE_ROLE"),
   ("schema","wrong","CERTIFICATE_ROLE"),("semantics_admitted",True,"PROPOSAL_SCOPE"),("protected",True,"PROPOSAL_SCOPE")]:
   d=copy.deepcopy(c);d[key]=value;reject("certificate_"+key,b,a,d,error)
  b,a,c,_=multi_case
  reject("duplicate_operation_output",b.replace(b"x:u64,y:u64 = call",b"x:u64,x:u64 = call"),a.replace(b"x:u64,y:u64 = call",b"x:u64,x:u64 = call"),copy.deepcopy(c),"RESULT_UNIQUE")
  reject("opaque_call_target",b,a.replace(b'{"function":"swap"}',b'{"function":"other"}'),copy.deepcopy(c),"ORDINARY_OPERATION_BYTES")
  b,a,c,_=protected_case
  reject("protected_body_rewrite",b,a.replace(b"branch c next(z,y) next(z,y)",b"jump next(z,y)"),copy.deepcopy(c),"PROTECTED_BODY")
  b,a,c,_=memory_case
  reject("memory_first_trap_address",b,a.replace(b"buffer.store(m,i,v)",b"buffer.store(m,j,v)"),copy.deepcopy(c),"ORDINARY_OPERATION_BYTES")
  reject("memory_call_argument",b,a.replace(b"call(v)",b"call(j)"),copy.deepcopy(c),"ORDINARY_OPERATION_BYTES")
  helpers={"id8":body("id8","v:u8","u8","block e(v:u8)\n  ret(v)\n").decode(),
   "swap":body("swap","x:u64,y:u64","u64,u64","block e(x:u64,y:u64)\n  ret(y,x)\n").decode()}
  def execute(raw,values):
   name=V.parse(raw.decode())["name"];machine=V.VM({**helpers,name:raw.decode()},maximum_steps=10000)
   args=copy.deepcopy(values)
   try:terminal={"return":machine.run(name,args)}
   except V.SourceTrap as e:
    assert str(e)!="source step limit";terminal={"first_trap":str(e),"stack":e.hia_stack}
   return {"terminal":terminal,"calls":dict(machine.calls),"stores":machine.stores,"returns":machine.returns,
    "final_buffers":[list(v)for v in args if isinstance(v,bytearray)]},machine.steps
  memories=[]
  for n in(0,1,3):
   for i,j in[(0,0),(0,2),(3,0)]:
    for c in(False,True):
     for alias in(False,True):
      m=bytearray(range(n));other=m if alias else bytearray(reversed(range(n)))
      memories.append([m,other,i,j,213,c])
  samples=[
   ("scalar",scalar_case,[[c,x,y]for c in(False,True)for x,y in[(0,0),(0,1),(17,39),((1<<64)-1,1)]]),
   ("memory",memory_case,memories),
   ("loop",loop_case,[[c,n,(1<<64)-1]for c in(False,True)for n in(0,1,2,5)]),
   ("boolean",boolean_case,[[c,x]for c in(False,True)for x in(False,True)]),
   ("multi",multi_case,[[c,x,y]for c in(False,True)for x,y in[(0,1),(17,39),((1<<64)-1,7)]]),
   ("unequal",unequal_case,[[c,17,29]for c in(False,True)]),
   ("manual",manual_case,[[c,17,29]for c in(False,True)])]
  for name,case,ss in samples:
   b,a,c,fused=case
   for vals in ss:
    old,os_=execute(b,vals);branch,bs=execute(a,vals);new,ns=execute(fused,vals)
    assert enc(old)==enc(branch)==enc(new),(name,vals,old,branch,new)
    dynamics.append({"name":name,"inputs":[list(v)if isinstance(v,bytearray)else v for v in vals],
     "input_alias_pairs":[[i,j]for i,v in enumerate(vals)for j,w in enumerate(vals)if i<j and isinstance(v,bytearray)and v is w],
     "before":old,"branch_only":branch,"fused":new,"original_steps":os_,"branch_only_steps":bs,"fused_steps":ns,
     "instrumentation_step_count_excluded":True})
  assert (len(positives),len(negatives),len(dynamics))==(9,28,66),(len(positives),len(negatives),len(dynamics))
  for path,row in inputs.items():
   p=Path(path);assert stat9(p)==row["nine_fields"]and pin(p.read_bytes())==row["pin"]
  proof={"positive_cases":positives,"updated_pin_semantic_refusals":negatives,"original_VM_comparisons":dynamics,
   "fixed_inputs":inputs,"scope":"Same full Boolean successor edge, unchanged ordered ordinary operations, then independently checked finite-region composition. All calls, memory events, aliases and first traps retained; source/debug and VM step-count instrumentation excluded."}
  raw=enc(proof);(x.output/"COMPLETE_CONTROLS_PROOF.json").write_bytes(raw)
  report.update(status="PASS_9_POSITIVES_28_REFUSALS_66_ORIGINAL_VM_COMPARISONS",proof=pin(raw),
   positives=len(positives),semantic_refusals=len(negatives),VM_comparisons=len(dynamics),all_fixed_inputs_rechecked=True)
 except BaseException as e:report.update(status="FAIL",error_type=type(e).__name__,error=str(e));raise
 finally:
  report.update(elapsed_seconds=time.monotonic()-start,process_CPU_seconds=time.process_time()-cpu,
   RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)),
   nice=os.getpriority(os.PRIO_PROCESS,0))
  (x.output/"REPORT.json").write_bytes(enc(report))
 print(json.dumps(report))
if __name__=="__main__":main()
