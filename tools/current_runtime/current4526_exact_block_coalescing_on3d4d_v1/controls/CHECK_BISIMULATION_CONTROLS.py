"""Actual finite controls for the independent exact-block bisimulation checker.

All semantic mutations update complete before/after pins.  They therefore test
the relation and operation/edge checks rather than a stale content hash.
"""
import argparse,copy,hashlib,json,os,resource,time,types
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175")
PINS={
 "VM":(ROOT/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py",7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
 "Text":(ROOT/"source/af72-total-constants-v1/controls/TOTAL_CONSTANTS_OPTIMIZER.py",9679,"52118cf0c8e83c051b37d61b8fa72b87f0ffd8aa1256f05d2fb93b60a6112156"),
 "O":(ROOT/"source/exact-block-coalescing-v1/controls/EXACT_BLOCK_COALESCING.py",2345,"c8fa18763d8a3d95d14a5f6ca72a24e36fa118d9e0608a773a2d5b9692cc157d"),
 "C":(ROOT/"source/exact-block-coalescing-v1/controls/CHECK_BLOCK_BISIMULATION.py",7368,"063cd198ad5b8e4f091068a9e7820d5c45a8d1c36b7ee03de271c57651cee227")}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(o):return (json.dumps(o,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def stat9(p):
 s=p.lstat();return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def body(name,params,returns,entry,blocks,effects=""):return ("fn "+name+"("+params+") -> ("+returns+") effects("+effects+") entry("+entry+")\n"+blocks+"end\n").encode()
def main():
 p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);x=p.parse_args()
 out=x.output;out.mkdir(parents=True,exist_ok=False);start=time.monotonic();cpu=time.process_time()
 report={"schema":"heptatorch.block-bisimulation.actual-finite-controls.v1","status":"RUNNING",
         "native_executed":False,"Torch_executed":False,"SOURCE_executed":False,"full_SOURCE_admission":False,
         "aggregate_cgroup_qualification":False}
 inputs={};mods={};positive=[];negative=[];dynamic=[]
 try:
  for n,(path,size,sha)in PINS.items():
   a=stat9(path);raw=path.read_bytes();assert a==stat9(path)and pin(raw)=={"bytes":size,"sha256":sha}
   m=types.ModuleType(n);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);mods[n]=m;inputs[str(path)]={"pin":pin(raw),"nine_fields":a}
  V,T,O,C=[mods[n]for n in ("VM","Text","O","C")]
  def check(n,b,a=None,c=None,removed=None):
   if a is None:a,c=O.propose(b,V,T)
   q=C.verify(b,a,c,[pin(b),pin(a)],V)
   if removed is not None:assert len(q["removed_blocks"])==removed
   positive.append({"name":n,"before_text":b.decode(),"after_text":a.decode(),"certificate":c,"proof":q})
   return b,a,c
  alpha=body("alpha","c:bool,x:u64,y:u64","u64","entry",'''block entry(c:bool,x:u64,y:u64)
  branch c left(x,y) right(x,y)
block left(p:u64,q:u64)
  r:u64 = int.sub.wrap(p,q)
  ret(r)
block right(a:u64,b:u64)
  z:u64 = int.sub.wrap(a,b)
  ret(z)
''')
  alpha_case=check("alpha_ordered_scalar",alpha,removed=1)
  effect=body("effect","c:bool,m:mutbuf,i:usize,v:u8","u8","entry",'''block entry(c:bool,m:mutbuf,i:usize,v:u8)
  branch c left(m,i,v) right(m,i,v)
block left(m:mutbuf,i:usize,v:u8)
  _ = buffer.store(m,i,v)
  x:u8 = buffer.load(m,i)
  z:u8 = call(x) {"function":"id8"}
  ret(z)
block right(a:mutbuf,b:usize,c:u8)
  _ = buffer.store(a,b,c)
  d:u8 = buffer.load(a,b)
  e:u8 = call(d) {"function":"id8"}
  ret(e)
''',"read,write")
  effect_case=check("opaque_memory_call_first_trap",effect,removed=1)
  shadow=body("shadow","c:bool,x:u64,y:u64","u64","entry",'''block entry(c:bool,x:u64,y:u64)
  branch c left(x,y) right(x,y)
block left(x:u64,y:u64)
  x:u64 = int.add.wrap(x,y)
  y:u64 = bit.xor(x,y)
  ret(y)
block right(a:u64,b:u64)
  a:u64 = int.add.wrap(a,b)
  b:u64 = bit.xor(a,b)
  ret(b)
''')
  shadow_case=check("sequential_SSA_shadow_correspondence",shadow,removed=1)
  branch=body("conditional","c:bool,x:u64,y:u64","u64","entry",'''block entry(c:bool,x:u64,y:u64)
  branch c left(c,x,y) right(c,x,y)
block left(p:bool,x:u64,y:u64)
  branch p yes(x) no(y)
block right(q:bool,a:u64,b:u64)
  branch q yes(a) no(b)
block yes(v:u64)
  ret(v)
block no(w:u64)
  ret(w)
''')
  branch_case=check("iterated_closed_successors",branch,removed=2)
  constant=body("attributes","c:bool","bool","entry",'''block entry(c:bool)
  branch c left() right()
block left()
  x:bool = const() {"value":true}
  ret(x)
block right()
  y:bool = const() {"value":true}
  ret(y)
''')
  const_case=check("exact_Boolean_attribute",constant,removed=1)
  loop=body("loop","c:bool,x:u64","u64","entry",'''block entry(c:bool,x:u64)
  branch c left(x) right(x)
block left(a:u64)
  y:u64 = call(a) {"function":"id64"}
  jump left(y)
block right(b:u64)
  z:u64 = call(b) {"function":"id64"}
  jump right(z)
''')
  lf=V.parse(loop.decode());lc={"schema":"heptatorch.exact-block-coalescing-proposal.v1","name":"loop","protected":False,
      "representative":{"entry":"entry","left":"left","right":"left"},"rounds":0,"removed_blocks":["right"],"semantics_admitted":False}
  la=body("loop","c:bool,x:u64","u64","entry",'''block entry(c:bool,x:u64)
  branch c left(x) left(x)
block left(a:u64)
  y:u64 = call(a) {"function":"id64"}
  jump left(y)
''')
  loop_case=check("manual_cyclic_relation_independent_of_proposer",loop,la,lc,1)
  entry=body("keep_entry","x:u64","u64","entry",'''block entry(x:u64)
  ret(x)
block unreachable(y:u64)
  ret(y)
''')
  check("entry_is_not_merged",entry,removed=0)
  protected=alpha.replace(b"fn alpha(",b"fn r56_sgd_rankn_guarded_metadata_address_v5(",1)
  check("protected_body_exact",protected,removed=0)
  def reject(n,b,a,c,expected=None):
   bp,ap=pin(b),pin(a)
   try:C.verify(b,a,c,[bp,ap],V)
   except C.Refusal as e:
    if expected is not None:assert e.code==expected,(n,e.code,expected)
    negative.append({"name":n,"before_text":b.decode(),"after_text":a.decode(),"updated_complete_pins":[bp,ap],
      "certificate":c,"rejected_by":e.code,"detail":str(e)});return
   raise AssertionError("semantic mutation accepted: "+n)
  b,a,c=alpha_case
  reject("removed_opcode_change",b.replace(b"z:u64 = int.sub.wrap",b"z:u64 = int.add.wrap"),a,copy.deepcopy(c),"EXACT_OPERATION")
  reject("removed_operand_order_change",b.replace(b"int.sub.wrap(a,b)",b"int.sub.wrap(b,a)"),a,copy.deepcopy(c),"VALUE_CORRESPONDENCE")
  reject("removed_result_type_change",b.replace(b"z:u64 = int.sub.wrap",b"z:usize = int.sub.wrap"),a,copy.deepcopy(c),"EXACT_OPERATION")
  reject("removed_parameter_type_change",b.replace(b"right(a:u64,b:u64)",b"right(a:usize,b:u64)"),a,copy.deepcopy(c))
  reject("kept_operation_change",b,a.replace(b"int.sub.wrap(p,q)",b"int.add.wrap(p,q)"),copy.deepcopy(c),"KEPT_OPERATION_BYTES")
  reject("retained_return_change",b,a.replace(b"ret(r)",b"ret(p)"),copy.deepcopy(c),"EXACT_SUCCESSOR_REWRITE")
  reject("function_effect_change",b,a.replace(b"effects()",b"effects(read)"),copy.deepcopy(c),"FUNCTION_ABI")
  reject("redirect_incoming_argument",b,a.replace(b"left(x,y) left(x,y)",b"left(y,x) left(x,y)"),copy.deepcopy(c),"EXACT_SUCCESSOR_REWRITE")
  d=copy.deepcopy(c);del d["representative"]["right"];reject("missing_original_block",b,a,d,"FULL_RELATION")
  d=copy.deepcopy(c);d["representative"]["right"]="absent";reject("nonexistent_representative",b,a,d,"RELATION_IDEMPOTENT")
  d=copy.deepcopy(c);d["representative"]["left"]="right";reject("non_idempotent_cycle",b,a,d,"RELATION_IDEMPOTENT")
  d=copy.deepcopy(c);d["removed_blocks"]=[];reject("incomplete_removal_population",b,a,d,"EXACT_BLOCK_PROJECTION")
  d=copy.deepcopy(c);d["semantics_admitted"]=True;reject("proposal_claims_qualification",b,a,d,"PROPOSAL_SCOPE")
  b,a,c=effect_case
  reject("removed_call_target_change",b.replace(b'call(d) {"function":"id8"}',b'call(d) {"function":"other8"}'),a,copy.deepcopy(c),"EXACT_OPERATION")
  reject("removed_memory_order_change",b.replace(b"  _ = buffer.store(a,b,c)\n  d:u8 = buffer.load(a,b)",b"  d:u8 = buffer.load(a,b)\n  _ = buffer.store(a,b,c)"),a,copy.deepcopy(c),"EXACT_OPERATION")
  reject("removed_first_trap_address_change",b.replace(b"buffer.load(a,b)",b"buffer.load(a,c)"),a,copy.deepcopy(c),"VALUE_CORRESPONDENCE")
  b,a,c=const_case
  reject("Boolean_false_not_integer_zero",b.replace(b'y:bool = const() {"value":true}',b'y:bool = const() {"value":0}'),a,copy.deepcopy(c),"EXACT_OPERATION")
  b,a,c=shadow_case
  reject("shadowed_old_value_reused",b.replace(b"bit.xor(a,b)",b"bit.xor(b,b)"),a,copy.deepcopy(c),"VALUE_CORRESPONDENCE")
  b,a,c=branch_case
  reject("condition_value_changed",b.replace(b"branch q yes(a) no(b)",b"branch a yes(a) no(b)"),a,copy.deepcopy(c),"VALUE_CORRESPONDENCE")
  reject("branch_argument_changed",b.replace(b"branch q yes(a) no(b)",b"branch q yes(b) no(a)"),a,copy.deepcopy(c),"VALUE_CORRESPONDENCE")
  b,a,c=loop_case
  bad=b.replace(b'call(b) {"function":"id64"}',b'call(b) {"function":"other64"}')
  reject("cyclic_opaque_operation_changed",bad,a,copy.deepcopy(c),"EXACT_OPERATION")
  reject("cyclic_successor_escapes_relation",b.replace(b"jump right(z)",b"jump entry(z)"),a,copy.deepcopy(c),"SUCCESSOR_RELATION")
  helpers={
   "id8":body("id8","v:u8","u8","e","block e(v:u8)\n  ret(v)\n").decode(),
   "id64":body("id64","v:u64","u64","e","block e(v:u64)\n  ret(v)\n").decode()}
  def execute(raw,vals,maximum=1000):
   name=V.parse(raw.decode())["name"];vm=V.VM({**helpers,name:raw.decode()},maximum_steps=maximum)
   values=copy.deepcopy(vals)
   try:result=vm.run(name,values);terminal={"return":result}
   except V.SourceTrap as e:terminal={"first_trap":str(e),"stack":e.hia_stack}
   return {"terminal":terminal,"calls":dict(vm.calls),"stores":vm.stores,"returns":vm.returns,
           "final_buffers":[list(v)for v in values if isinstance(v,bytearray)],"steps":vm.steps}
  for name,case,inputs in [
   ("alpha",alpha_case,[[c,x,y]for c in(False,True)for x,y in[(0,0),(0,1),((1<<64)-1,1),(17,13)]]),
   ("shadow",shadow_case,[[c,x,y]for c in(False,True)for x,y in[(0,1),((1<<64)-1,1),(5,9)]]),
   ("effect",effect_case,[[c,bytearray(range(n)),i,213]for c in(False,True)for n in(0,1,3)for i in(0,1,3)]),
   ("conditional",branch_case,[[c,17,29]for c in(False,True)]),
   ("loop",loop_case,[[c,x]for c in(False,True)for x in(0,(1<<64)-1)])]:
   b,a,_=case
   for vals in inputs:
    before=execute(b,vals,200);after=execute(a,vals,200);assert enc(before)==enc(after),(name,vals,before,after)
    dynamic.append({"name":name,"inputs":[list(v)if isinstance(v,bytearray)else v for v in vals],"before":before,"after":after})
  assert len(positive)==8 and len(negative)==22 and len(dynamic)==38
  for path,row in inputs.items()if isinstance(inputs,dict)else []:pass
  for n,(path,size,sha)in PINS.items():assert pin(path.read_bytes())=={"bytes":size,"sha256":sha}
  proof={"positive":positive,"semantic_updated_pin_rejections":negative,"original_VM_observations":dynamic}
  raw=enc(proof);(out/"COMPLETE_CONTROLS_PROOF.json").write_bytes(raw)
  report.update(status="PASS_8_RELATIONS_22_SEMANTIC_REFUSALS_38_VM_COMPARISONS",
    positive_relations=len(positive),updated_pin_semantic_refusals=len(negative),original_VM_comparisons=len(dynamic),
    proof=pin(raw),fixed_inputs={n:{"path":str(q),"bytes":b,"sha256":s}for n,(q,b,s)in PINS.items()},
    scope="Finite controls exercise the unchanged all-input structural checker. They are not a whole-PyTorch or application qualification.")
 except BaseException as e:report.update(status="FAIL",error_type=type(e).__name__,error=str(e));raise
 finally:
  report.update(elapsed_seconds=time.monotonic()-start,process_CPU_seconds=time.process_time()-cpu,
   RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)),
   nice=os.getpriority(os.PRIO_PROCESS,0))
  (out/"REPORT.json").write_bytes(enc(report))
 print(json.dumps(report))
if __name__=="__main__":main()
