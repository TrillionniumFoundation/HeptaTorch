"""Independent actual VM observations and updated-pin semantic rejection controls."""
import argparse,copy,hashlib,importlib.util,json,time,zlib
from pathlib import Path
BASE=Path("/workspace/library-files/heptatorch-execution-cp175")
ROOT=BASE/"source/interblock-constants-v1"
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(o):return (json.dumps(o,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def load(n,p):
 m=importlib.util.module_from_spec(importlib.util.spec_from_file_location(n,p));exec(compile(p.read_bytes(),str(p),"exec"),m.__dict__);return m
def body(name,params,returns,blocks):
 lines=["fn "+name+"("+params+") -> ("+returns+") effects(none) entry(entry)"]
 for label,args,ops in blocks:lines+=["block "+label+"("+args+")"]+["  "+x for x in ops]
 return ("\n".join(lines)+"\nend\n").encode()
def main():
 a=argparse.ArgumentParser();a.add_argument("--output",type=Path,required=True);out=a.parse_args().output;out.mkdir(parents=True,exist_ok=False)
 start=time.monotonic();cpu=time.process_time();report={"schema":"heptatorch.independent-cfg-fixtures.v1","native_executed":False,"candidate_package_admitted":False}
 try:
  V=load("V",BASE/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py")
  T=load("T",BASE/"source/af72-total-constants-v1/controls/TOTAL_CONSTANTS_OPTIMIZER.py")
  O=load("O",ROOT/"controls/CFG_CONSTANTS_PRODUCER.py");C=load("C",ROOT/"controls/CHECK_CFG_CONSTANTS.py")
  fixtures={}
  fixtures["choice"]=body("choice","x:u64","u64",[
   ("entry","x:u64",['k:u64 = const() {"value":7}','yes:bool = const() {"value":true}',"branch yes live(x,k) dead(x)"]),
   ("live","x:u64,k:u64",["two:u64 = const() {\"value\":2}","d:u64 = int.mul.wrap(k,two)","r:u64 = int.add.wrap(x,d)","ret(r)"]),
   ("dead","x:u64",['zero:u64 = const() {"value":0}',"r:u64 = int.div.checked(x,zero)","ret(r)"])])
  fixtures["join_different"]=body("join_different","pick:bool","u64",[
   ("entry","pick:bool",["branch pick a() b()"]),
   ("a","",['x:u64 = const() {"value":5}',"jump joined(x)"]),
   ("b","",['x:u64 = const() {"value":6}',"jump joined(x)"]),
   ("joined","x:u64",['one:u64 = const() {"value":1}',"r:u64 = int.add.wrap(x,one)","ret(r)"])])
  fixtures["join_same"]=fixtures["join_different"].replace(b"join_different",b"join_same").replace(b'{"value":6}',b'{"value":5}')
  fixtures["loop"]=body("loop","limit:u64","u64",[
   ("entry","limit:u64",['zero:u64 = const() {"value":0}',"jump cycle(zero,limit)"]),
   ("cycle","i:u64,limit:u64",["test:bool = compare.lt(i,limit)","branch test step(i,limit) finish(i)"]),
   ("step","i:u64,limit:u64",['one:u64 = const() {"value":1}',"next:u64 = int.add.wrap(i,one)","jump cycle(next,limit)"]),
   ("finish","i:u64",["ret(i)"]),
   ("unreachable","",["jump unreachable()"])])
  fixtures["unreachable_scc"]=body("unreachable_scc","x:u64","u64",[
   ("entry","x:u64",["ret(x)"]),("neverA","",["jump neverB()"]),("neverB","",["jump neverA()"])])
  fixtures["opaque"]=body("opaque","x:u64","u64",[
   ("entry","x:u64",['a:u64 = call(x) {"function":"callee"}',"jump joined(a)"]),
   ("joined","v:u64",['zero:u64 = const() {"value":0}',"test:bool = compare.eq(v,zero)","branch test yes(v) no(v)"]),
   ("yes","v:u64",["ret(v)"]),("no","v:u64",["ret(v)"])])
  fixtures["effect_trap"]=body("effect_trap","buf:mutbuf,x:u64","u64",[
   ("entry","buf:mutbuf,x:u64",['zero:usize = const() {"value":0}','yes:bool = const() {"value":true}',"branch yes live(buf,x,zero) dead(buf,x)"]),
   ("live","buf:mutbuf,x:u64,i:usize",['v:u8 = const() {"value":23}',"_ = buffer.store(buf,i,v)",'y:u64 = call(x) {"function":"callee"}','z:u64 = const() {"value":0}',"r:u64 = int.div.checked(y,z)","ret(r)"]),
   ("dead","buf:mutbuf,x:u64",['i:usize = const() {"value":999}',"v:u8 = buffer.load(buf,i)",'r:u64 = int.cast(v) {"mode":"wrap"}',"ret(r)"])])
  fixtures["checked_shift"]=body("checked_shift","x:u64","u64",[
   ("entry","x:u64",['n:u64 = const() {"value":64}',"jump calc(x,n)"]),
   ("calc","x:u64,n:u64",["r:u64 = int.shl.checked(x,n)","ret(r)"])])
  fixtures["checked_overflow"]=body("checked_overflow","x:u64","u64",[
   ("entry","x:u64",['one:u64 = const() {"value":1}',"jump calc(x,one)"]),
   ("calc","x:u64,one:u64",["r:u64 = int.add.checked(x,one)","ret(r)"])])
  fixtures["shadow"]=body("shadow","x:u64","u64",[
   ("entry","x:u64",['b:u64 = const() {"value":3}',"jump calc(x,b)"]),
   ("calc","x:u64,b:u64",["b:u64 = int.add.wrap(b,b)","test:bool = compare.eq(b,b)","branch test live(x,b) dead(x)"]),
   ("live","x:u64,b:u64",["r:u64 = int.add.wrap(x,b)","ret(r)"]),("dead","x:u64",["ret(x)"])])
  fixtures["bool_state"]=body("bool_state","x:u64","u64",[
   ("entry","x:u64",['yes:bool = const() {"value":true}',"jump decide(yes,x)"]),
   ("decide","flag:bool,x:u64",["branch flag live(x) dead(x)"]),
   ("live","x:u64",["ret(x)"]),("dead","x:u64",['z:u64 = const() {"value":0}',"ret(z)"])])
  fixtures["narrow_wrap"]=body("narrow_wrap","","u8",[
   ("entry","",['x:u64 = const() {"value":18446744073709551615}',"jump castit(x)"]),
   ("castit","x:u64",['r:u8 = int.cast(x) {"mode":"wrap"}',"ret(r)"])])
  fixtures["partial_zero"]=body("partial_zero","x:u64","u64",[
   ("entry","x:u64",['z:u64 = const() {"value":0}',"jump calc(x,z)"]),
   ("calc","x:u64,z:u64",["r:u64 = int.mul.wrap(x,z)","test:bool = compare.eq(r,z)","branch test live(r) dead(x)"]),
   ("live","r:u64",["ret(r)"]),("dead","x:u64",["ret(x)"])])
  fixtures["float_opaque"]=body("float_opaque","","f64",[
   ("entry","",['x:f64 = const() {"value":1.5}',"jump calc(x)"]),("calc","x:f64",["r:f64 = float.add(x,x)","ret(r)"])])
  protected=next(iter(sorted(O.PROTECTED)))
  fixtures["protected"]=body(protected,"x:u64","u64",[("entry","x:u64",['yes:bool = const() {"value":true}',"branch yes live(x) dead(x)"]),("live","x:u64",["ret(x)"]),("dead","x:u64",["ret(x)"])])
  callee=body("callee","x:u64","u64",[("entry","x:u64",['one:u64 = const() {"value":1}',"r:u64 = int.add.wrap(x,one)","ret(r)"])]).decode()
  positives={};proofs={};observations=[]
  for key,before in fixtures.items():
   after,cert=O.propose(before,V,T);proof=C.verify(before,after,cert,[pin(before),pin(after)],V)
   positives[key]={"before":before,"after":after,"cert":cert};proofs[key]={"before_text":before.decode(),"after_text":after.decode(),"certificate":cert,"independent_proof":proof}
  inputs={
   "choice":[[0],[1],[2**64-1]],"join_different":[[False],[True]],"join_same":[[False],[True]],
   "loop":[[0],[1],[5]],"unreachable_scc":[[0],[2**64-1]],"opaque":[[0],[2**64-1]],
   "effect_trap":[[bytearray(),7],[bytearray([0]),7],[bytearray([99,3]),2**64-1]],
   "checked_shift":[[0],[1]],"checked_overflow":[[0],[2**64-1]],"shadow":[[0],[2**64-1]],
   "bool_state":[[3]],"narrow_wrap":[[]],"partial_zero":[[0],[17],[2**64-1]],"float_opaque":[[]],"protected":[[7]]}
  def normalize(x):
   if isinstance(x,(bytearray,bytes)):return {"bytes_hex":bytes(x).hex()}
   if isinstance(x,(tuple,list)):return [normalize(v)for v in x]
   return x
  def observe(raw,args):
   f=V.parse(raw.decode());v=V.VM({f["name"]:raw.decode(),"callee":callee},maximum_steps=10000);actual=copy.deepcopy(args)
   try:r=v.run(f["name"],actual);result={"returned":normalize(r)}
   except Exception as e:result={"trap_type":type(e).__name__,"trap":str(e),"hia_stack":getattr(e,"hia_stack",None)}
   result.update(arguments_after=normalize(actual),calls=dict(v.calls),stores=v.stores,returns=v.returns)
   return result
  for key,cases in inputs.items():
   for i,args in enumerate(cases):
    a=observe(positives[key]["before"],args);b=observe(positives[key]["after"],args);assert a==b,(key,i,a,b)
    observations.append({"fixture":key,"case":i,"original":a,"transformed":b,"equal":True})
  rejected=[]
  def refuse(label,key,edit,expected):
   q=positives[key];after=q["after"];cert=copy.deepcopy(q["cert"]);after,cert=edit(after,cert)
   try:C.verify(q["before"],after,cert,[pin(q["before"]),pin(after)],V)
   except C.Refusal as e:
    assert e.code in expected,(label,e.code,str(e))
    rejected.append({"name":label,"fixture":key,"refusal_code":e.code,"message":str(e),"updated_whole_after_pin":pin(after),"before_text":q["before"].decode(),"mutant_after_text":after.decode(),"mutant_certificate":cert})
   else:raise AssertionError("semantic mutant accepted: "+label)
  def state(label,slot,v):
   def edit(a,c):c["block_parameter_abstract_states"][label][slot]=v;return a,c
   return edit
  refuse("entry constant excludes legal original inputs","choice",state("entry",0,0),{"ENTRY_TOP"})
  refuse("wrong live constant incoming value","choice",state("live",1,8),{"POSTFIXPOINT"})
  refuse("loop backedge cannot retain entry zero","loop",state("cycle",0,0),{"POSTFIXPOINT"})
  refuse("unknown branch join cannot select only five","join_different",state("joined",0,5),{"POSTFIXPOINT"})
  def remove_live(a,c):
   c["block_parameter_abstract_states"]["live"]=None;c["unreachable_blocks"].append("live")
   f,h,heads,lines=C.split(a,V);labels=[x for x in f["blocks"]if x!="live"];return T.render(h,labels,heads,lines),c
  refuse("reachable block falsely bottom","choice",remove_live,{"EDGE_TARGET","REACHABLE_BOTTOM"})
  def wrong_const(a,c):return a.replace(b'{"value":14}',b'{"value":15}'),c
  refuse("new folded value changes observable return","choice",wrong_const,{"FOLD_VALUE"})
  def wrongedge(a,c):return a.replace(b"  branch pick a() b()",b"  jump a()"),c
  refuse("unknown input branch forced true","join_different",wrongedge,{"BRANCH_KNOWN"})
  def wrongargs(a,c):return a.replace(b"  jump live(x,k)",b"  jump live(k,x)"),c
  refuse("known branch edge arguments reordered","choice",wrongargs,{"EXACT_CHOSEN_EDGE"})
  def callreplaced(a,c):return a.replace(b'a:u64 = call(x) {"function":"callee"}',b'a:u64 = const() {"value":0}'),c
  refuse("opaque call cannot become literal","opaque",callreplaced,{"FOLD_TOTAL"})
  def divreplaced(a,c):return a.replace(b"r:u64 = int.div.checked(y,z)",b'r:u64 = const() {"value":0}'),c
  refuse("first zero-divisor trap cannot disappear","effect_trap",divreplaced,{"FOLD_TOTAL"})
  def storereplaced(a,c):return a.replace(b"_ = buffer.store(buf,i,v)",b"_ = buffer.store(buf,i,x)"),c
  refuse("store changes observable value","effect_trap",storereplaced,{"FOLD_TOTAL"})
  refuse("Boolean state cannot use integer one","bool_state",state("decide",0,1),{"STATE_DOMAIN"})
  refuse("unsigned state cannot use Boolean true","choice",state("live",1,True),{"STATE_DOMAIN"})
  def shifted(a,c):return a.replace(b"r:u64 = int.shl.checked(x,n)",b'r:u64 = const() {"value":0}'),c
  refuse("shift-count trap cannot disappear","checked_shift",shifted,{"FOLD_TOTAL"})
  def narrow(a,c):return a.replace(b'{"value":255}',b'{"value":256}'),c
  refuse("narrow output must remain in declared domain","narrow_wrap",narrow,{"FOLD_VALUE"})
  def floating(a,c):return a.replace(b"r:f64 = float.add(x,x)",b'r:f64 = const() {"value":3.0}'),c
  refuse("floating opcode not covered by integer theorem","float_opaque",floating,{"FOLD_TOTAL"})
  def protected_edit(a,c):return a.replace(b"branch yes live(x) dead(x)",b"jump live(x)"),c
  refuse("protected guard body cannot change","protected",protected_edit,{"PROTECTED_BODY"})
  complete={"positive_fixtures":proofs,"complete_original_VM_observations":observations,"updated_pin_semantic_mutants":rejected}
  raw=enc(complete);packed=zlib.compress(raw,9);(out/"COMPLETE_PROOF.json.zlib").write_bytes(packed)
  report.update(status="PASS_INDEPENDENT_CFG_FIXTURES_AND_REAL_VM",positive_fixtures=len(proofs),complete_original_VM_observations=len(observations),
   updated_pin_semantic_mutants=len(rejected),complete_proof={"compressed":pin(packed),"decoded":pin(raw)},
   refusal_codes={r["name"]:r["refusal_code"]for r in rejected},VM_pin=pin((BASE/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py").read_bytes()),
   producer_pin=pin((ROOT/"controls/CFG_CONSTANTS_PRODUCER.py").read_bytes()),checker_pin=pin((ROOT/"controls/CHECK_CFG_CONSTANTS.py").read_bytes()))
 except BaseException as e:report.update(status="FAIL",error_type=type(e).__name__,error=str(e));raise
 finally:
  report.update(elapsed_seconds=time.monotonic()-start,CPU_seconds=time.process_time()-cpu)
  (out/"REPORT.json").write_bytes(enc(report))
 print(json.dumps(report))
if __name__=="__main__":main()
