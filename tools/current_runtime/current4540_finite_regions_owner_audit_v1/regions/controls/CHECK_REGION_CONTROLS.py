"""Actual independent finite-region controls; the original VM is unchanged."""
import argparse,copy,hashlib,json,os,resource,time,types
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175")
PINS={
 "V":(ROOT/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py",7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
 "T":(ROOT/"source/af72-total-constants-v1/controls/TOTAL_CONSTANTS_OPTIMIZER.py",9679,"52118cf0c8e83c051b37d61b8fa72b87f0ffd8aa1256f05d2fb93b60a6112156"),
 "P":(ROOT/"source/single-predecessor-regions-v1/controls/SINGLE_PREDECESSOR_REGIONS.py",3252,"97f9b7d9787153e3f35d379f7e289b2f5c3e3146776ec0366e57a4c0deb4c268"),
 "C":(ROOT/"source/single-predecessor-regions-v1/controls/CHECK_FINITE_REGIONS.py",9096,"56073319d349d23e12118ed353883319f937630a5c4983f87f55c4f73c87b274")}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(j):return (json.dumps(j,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def stat9(p):
 s=p.lstat();return [getattr(s,n)for n in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")]
def body(n,p,r,b,effects=""):
 return ("fn "+n+"("+p+") -> ("+r+") effects("+effects+") entry(e)\n"+b+"end\n").encode()
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);x=ap.parse_args()
 x.output.mkdir(parents=True,exist_ok=False);start=time.monotonic();cpu=time.process_time();inputs={};mods={}
 report={"schema":"heptatorch.finite-region.actual-controls.v1","status":"CHECKING","native_executed":False,
         "SOURCE_executed":False,"Torch_executed":False,"full_SOURCE_admission":False,"aggregate_cgroup_qualification":False}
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
   if count is not None:assert len(q["removed_blocks"])==count,(n,len(q["removed_blocks"]),count)
   positives.append({"name":n,"before_text":b.decode(),"after_text":a.decode(),"certificate":c,"proof":q})
   return b,a,c
  chain=body("chain","x:u64,y:u64","u64",'''block e(x:u64,y:u64)
  x:u64 = int.add.wrap(x,y)
  jump middle(y,x)
block middle(x:u64,y:u64)
  x:u64 = int.sub.wrap(y,x)
  y:u64 = bit.xor(x,y)
  jump last(y,x)
block last(x:u64,y:u64)
  z:u64 = int.sub.wrap(x,y)
  ret(z)
''')
  chain_case=check("three_regions_shadow_alias",chain,count=2)
  memory=body("memory","m:mutbuf,i:usize,j:usize,v:u8,c:bool","u8",'''block e(m:mutbuf,i:usize,j:usize,v:u8,c:bool)
  jump store(m,i,j,v,c)
block store(m:mutbuf,i:usize,j:usize,v:u8,c:bool)
  _ = buffer.store(m,i,v)
  jump load(m,j,v,c)
block load(a:mutbuf,b:usize,c:u8,d:bool)
  v:u8 = buffer.load(a,b)
  z:u8 = call(v) {"function":"id8"}
  branch d yes(z) no(c)
block yes(x:u8)
  ret(x)
block no(y:u8)
  ret(y)
''',"read,write")
  memory_case=check("ordered_memory_call_first_trap",memory,count=2)
  loop=body("finite_loop","n:u64,x:u64","u64",'''block e(n:u64,x:u64)
  jump loop(n,x)
block loop(n:u64,x:u64)
  zero:u64 = const() {"value":0}
  c:bool = compare.gt(n,zero)
  branch c more(n,x) done(x)
block more(n:u64,x:u64)
  one:u64 = const() {"value":1}
  x:u64 = int.add.wrap(x,n)
  jump back(n,x,one)
block back(n:u64,x:u64,one:u64)
  n:u64 = int.sub.wrap(n,one)
  jump loop(n,x)
block done(x:u64)
  ret(x)
''')
  loop_case=check("finite_backedge_with_unconditional_region",loop,count=1)
  multi=body("multi","x:u64,y:u64","u64",'''block e(x:u64,y:u64)
  jump next(y,x)
block next(x:u64,y:u64)
  y:u64,x:u64 = call(x,y) {"function":"swap"}
  jump last(y,x)
block last(a:u64,b:u64)
  z:u64 = int.sub.wrap(a,b)
  ret(z)
''')
  multi_case=check("multiple_outputs_simultaneous_shadow",multi,count=2)
  shared=body("shared","c:bool,x:u64,y:u64","u64",'''block e(c:bool,x:u64,y:u64)
  branch c left(x) right(y)
block left(x:u64)
  jump common(x)
block right(y:u64)
  jump common(y)
block common(z:u64)
  ret(z)
''')
  shared_case=check("multiple_predecessor_not_fused",shared,count=0)
  boolean=body("boolean","x:bool","bool",'''block e(x:bool)
  jump next(x)
block next(y:bool)
  t:bool = const() {"value":true}
  z:bool = bool.and(t,y)
  ret(z)
''')
  bool_case=check("type_sensitive_raw_constant_attributes",boolean,count=1)
  manual=body("manual","x:u64,y:u64","u64",'''block e(x:u64,y:u64)
  jump next(y,x)
block next(a:u64,b:u64)
  z:u64 = int.sub.wrap(a,b)
  ret(z)
''')
  manual_after=body("manual","x:u64,y:u64","u64",'''block e(x:u64,y:u64)
  answer:u64 = int.sub.wrap(y,x)
  ret(answer)
''')
  mc={"schema":"heptatorch.single-predecessor-region-proposal.v1","name":"manual","protected":False,
      "regions":{"e":["e","next"]},"removed_blocks":["next"],"semantics_admitted":False}
  manual_case=check("independent_manual_partition_not_proposer",manual,manual_after,mc,1)
  protected=manual.replace(b"fn manual(",b"fn r56_sgd_rankn_guarded_metadata_address_v5(",1)
  check("exact_protected_body",protected,count=0)
  def reject(name,b,a,c,expected=None):
   bp,ap=pin(b),pin(a)
   try:C.verify(b,a,c,[bp,ap],V)
   except C.Refusal as e:
    if expected is not None:assert e.code==expected,(name,e.code,expected)
    negatives.append({"name":name,"before_text":b.decode(),"after_text":a.decode(),"certificate":c,
      "updated_complete_pins":[bp,ap],"rejected_by":e.code,"detail":str(e)})
    return
   raise AssertionError("accepted semantic mutation: "+name)
  b,a,c=manual_case
  reject("candidate_opcode",b,a.replace(b"int.sub.wrap(y,x)",b"int.add.wrap(y,x)"),copy.deepcopy(c),"EXACT_OPERATION")
  reject("candidate_argument_order",b,a.replace(b"int.sub.wrap(y,x)",b"int.sub.wrap(x,y)"),copy.deepcopy(c),"TYPED_VALUE_CORRESPONDENCE")
  reject("candidate_result_type",b,a.replace(b"answer:u64",b"answer:usize"),copy.deepcopy(c),"EXACT_OPERATION")
  reject("candidate_undefined_consumer",b,a.replace(b"int.sub.wrap(y,x)",b"int.sub.wrap(missing,x)"),copy.deepcopy(c),"DEFINED_VALUES")
  reject("candidate_wrong_return",b,a.replace(b"ret(answer)",b"ret(x)"),copy.deepcopy(c),"RETURN_VALUES")
  reject("candidate_removed_operation",b,a.replace(b"  answer:u64 = int.sub.wrap(y,x)\n",b""),copy.deepcopy(c),"ORDERED_OPERATION_COUNT")
  reject("candidate_extra_operation",b,a.replace(b"  ret(answer)",b"  q:u64 = const() {\"value\":1}\n  ret(answer)"),copy.deepcopy(c),"NO_EXTRA_OPERATION")
  reject("candidate_effects",b,a.replace(b"effects()",b"effects(read)"),copy.deepcopy(c),"FUNCTION_ABI")
  reject("original_edge_argument",b.replace(b"jump next(y,x)",b"jump next(x,y)"),a,copy.deepcopy(c),"TYPED_VALUE_CORRESPONDENCE")
  reject("original_internal_parameter_type",b.replace(b"next(a:u64,b:u64)",b"next(a:usize,b:u64)"),a,copy.deepcopy(c),"PARAMETER_TYPES")
  reject("original_internal_conditional",b.replace(b"jump next(y,x)",b"branch x next(y,x) next(y,x)"),a,copy.deepcopy(c),"UNCONDITIONAL_INTERNAL_EDGE")
  d=copy.deepcopy(c);d["regions"]["e"]=["e"];reject("missing_original_block",b,a,d,"COMPLETE_DISJOINT_PARTITION")
  d=copy.deepcopy(c);d["regions"]["e"]=["e","next","next"];reject("cyclic_partition",b,a,d,"REGION_PATH")
  d=copy.deepcopy(c);d["regions"]={"next":["next","e"]};reject("entry_removed",b,a,d,"ENTRY_RETAINED")
  d=copy.deepcopy(c);d["removed_blocks"]=[];reject("incomplete_removed_population",b,a,d,"EXACT_BLOCK_PROJECTION")
  d=copy.deepcopy(c);d["semantics_admitted"]=True;reject("proposal_grants_semantics",b,a,d,"PROPOSAL_SCOPE")
  added=b.replace(b"end\n",b"block extra(p:u64,q:u64)\n  jump next(p,q)\nend\n")
  aa=a.replace(b"end\n",b"block extra(p:u64,q:u64)\n  jump e(p,q)\nend\n")
  d=copy.deepcopy(c);d["regions"]["extra"]=["extra"];reject("another_real_predecessor",added,aa,d,"SINGLE_PREDECESSOR")
  b,a,c=memory_case
  reject("opaque_call_target",b.replace(b'{"function":"id8"}',b'{"function":"other8"}'),a,copy.deepcopy(c),"EXACT_OPERATION")
  reject("original_store_address",b.replace(b"buffer.store(m,i,v)",b"buffer.store(m,j,v)"),a,copy.deepcopy(c),"TYPED_VALUE_CORRESPONDENCE")
  reject("original_load_address_type",b.replace(b"buffer.load(a,b)",b"buffer.load(a,c)"),a,copy.deepcopy(c),"TYPED_VALUE_CORRESPONDENCE")
  reject("original_final_branch_condition",b.replace(b"branch d yes(z) no(c)",b"branch c yes(z) no(c)"),a,copy.deepcopy(c),"BRANCH_CONDITION")
  reject("original_branch_value",b.replace(b"yes(z) no(c)",b"yes(c) no(z)"),a,copy.deepcopy(c),"CONTROL_VALUES")
  ls=a.splitlines(keepends=True);si=next(i for i,s in enumerate(ls)if b"buffer.store("in s);li=next(i for i,s in enumerate(ls)if b"buffer.load("in s)
  ls[si],ls[li]=ls[li],ls[si];reject("candidate_first_trap_order",b,b"".join(ls),copy.deepcopy(c),"EXACT_OPERATION")
  b,a,c=bool_case
  reject("false_integer_attribute",b.replace(b'"value":true',b'"value":1'),a,copy.deepcopy(c),"EXACT_OPERATION")
  reject("raw_attribute_spacing",b.replace(b'{"value":true}',b'{"value": true}'),a,copy.deepcopy(c),"EXACT_OPERATION")
  b,a,c=multi_case
  reject("multioutput_type",b.replace(b"y:u64,x:u64 = call",b"y:u64,x:usize = call"),a,copy.deepcopy(c),"EXACT_OPERATION")
  reject("duplicate_output_name",b.replace(b"y:u64,x:u64 = call",b"y:u64,y:u64 = call"),a,copy.deepcopy(c),"DISTINCT_RESULTS")
  helpers={
   "id8":body("id8","v:u8","u8","block e(v:u8)\n  ret(v)\n").decode(),
   "swap":body("swap","x:u64,y:u64","u64,u64","block e(x:u64,y:u64)\n  ret(y,x)\n").decode()}
  def execute(raw,values):
   name=V.parse(raw.decode())["name"];machine=V.VM({**helpers,name:raw.decode()},maximum_steps=10000)
   args=copy.deepcopy(values)
   try:terminal={"return":machine.run(name,args)}
   except V.SourceTrap as e:
    assert str(e)!="source step limit";terminal={"first_trap":str(e),"stack":e.hia_stack}
   return {"terminal":terminal,"calls":dict(machine.calls),"stores":machine.stores,"returns":machine.returns,
     "final_buffers":[list(v)for v in args if isinstance(v,bytearray)]},machine.steps
  samples=[
   ("chain",chain_case,[[x,y]for x,y in[(0,0),(0,1),(1,0),(17,39),((1<<64)-1,1)]]),
   ("memory",memory_case,[[bytearray(range(n)),i,j,213,c]for n in(0,1,3)for i,j in[(0,0),(0,2),(3,0)]for c in(False,True)]),
   ("loop",loop_case,[[n,x]for n in(0,1,2,5)for x in(0,(1<<64)-1)]),
   ("multi",multi_case,[[x,y]for x,y in[(0,1),(3,9),((1<<64)-1,7)]]),
   ("shared",shared_case,[[c,17,29]for c in(False,True)]),
   ("boolean",bool_case,[[c]for c in(False,True)]),
   ("manual",manual_case,[[17,29],[0,(1<<64)-1]])]
  for name,case,sampleset in samples:
   b,a,_=case
   for vals in sampleset:
    old,osteps=execute(b,vals);new,nsteps=execute(a,vals);assert enc(old)==enc(new),(name,vals,old,new)
    dynamics.append({"name":name,"inputs":[list(v)if isinstance(v,bytearray)else v for v in vals],
      "before":old,"after":new,"original_steps":osteps,"candidate_steps":nsteps,"step_instrumentation_not_an_observable_claim":True})
  assert len(positives)==8 and len(negatives)==27 and len(dynamics)==40,(len(positives),len(negatives),len(dynamics))
  for path,row in inputs.items():
   p=Path(path);assert stat9(p)==row["nine_fields"]and pin(p.read_bytes())==row["pin"]
  proof={"positives":positives,"updated_pin_semantic_rejections":negatives,"original_VM_comparisons":dynamics,
    "fixed_inputs":inputs,"scope":"All ordinary operations and first traps preserved; VM instrumentation steps/source debug blocks excluded."}
  raw=enc(proof);(x.output/"COMPLETE_CONTROLS_PROOF.json").write_bytes(raw)
  report.update(status="PASS_8_REGIONS_27_SEMANTIC_REFUSALS_40_ORIGINAL_VM_COMPARISONS",proof=pin(raw),
    positives=len(positives),semantic_refusals=len(negatives),VM_comparisons=len(dynamics),all_fixed_inputs_rechecked=True)
 except BaseException as e:report.update(status="FAIL",error_type=type(e).__name__,error=str(e));raise
 finally:
  report.update(elapsed_seconds=time.monotonic()-start,process_CPU_seconds=time.process_time()-cpu,
   RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)),
   nice=os.getpriority(os.PRIO_PROCESS,0))
  (x.output/"REPORT.json").write_bytes(enc(report))
 print(json.dumps(report))
if __name__=="__main__":main()
