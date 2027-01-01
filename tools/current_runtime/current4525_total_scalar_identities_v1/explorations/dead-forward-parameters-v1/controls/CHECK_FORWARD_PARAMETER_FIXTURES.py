"""Actual original-VM fixtures and updated-pin controls for internal parameter deletion."""
import argparse,copy,hashlib,importlib.util,json,time,zlib
from pathlib import Path
BASE=Path("/workspace/library-files/heptatorch-execution-cp175");ROOT=BASE/"source/dead-forward-parameters-v1"
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(o):return (json.dumps(o,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def load(n,p):
 m=importlib.util.module_from_spec(importlib.util.spec_from_file_location(n,p));exec(compile(p.read_bytes(),str(p),"exec"),m.__dict__);return m
def body(n,p,r,bs):
 lines=["fn "+n+"("+p+") -> ("+r+") effects(none) entry(entry)"]
 for label,args,ops in bs:lines+=["block "+label+"("+args+")"]+["  "+x for x in ops]
 return ("\n".join(lines)+"\nend\n").encode()
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);out=ap.parse_args().output;out.mkdir(parents=True,exist_ok=False)
 started=time.monotonic();cpu=time.process_time();report={"schema":"heptatorch.dead-forward-parameter-fixtures.v1","native_executed":False,"candidate_package_admitted":False}
 try:
  V=load("V",BASE/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py");T=load("T",BASE/"source/af72-total-constants-v1/controls/TOTAL_CONSTANTS_OPTIMIZER.py")
  O=load("O",ROOT/"controls/DEAD_FORWARD_PARAMETERS.py");C=load("C",ROOT/"controls/CHECK_DEAD_FORWARD_PARAMETERS.py")
  fs={}
  fs["simple"]=body("simple","x:u64,u:u64","u64",[("entry","x:u64,u:u64",["jump finish(x,u)"]),("finish","x:u64,u:u64",["ret(x)"])])
  fs["loop"]=body("loop","limit:u64,u:u64","u64",[
   ("entry","limit:u64,u:u64",['i:u64 = const() {"value":0}',"jump cycle(i,limit,u)"]),
   ("cycle","i:u64,limit:u64,u:u64",["test:bool = compare.lt(i,limit)","branch test step(i,limit,u) finish(i,u)"]),
   ("step","i:u64,limit:u64,u:u64",['one:u64 = const() {"value":1}',"n:u64 = int.add.wrap(i,one)","jump cycle(n,limit,u)"]),
   ("finish","i:u64,u:u64",["ret(i)"])])
  fs["shadow"]=body("shadow","x:u64","u64",[("entry","x:u64",["jump calc(x)"]),("calc","x:u64",['x:u64 = const() {"value":9}',"ret(x)"])])
  fs["swap"]=body("swap","x:u64,y:u64,u:u64,pick:bool","u64",[
   ("entry","x:u64,y:u64,u:u64,pick:bool",["branch pick a(x,y,u) a(y,x,u)"]),
   ("a","x:u64,y:u64,u:u64",["r:u64 = int.sub.wrap(x,y)","ret(r)"])])
  fs["forward_cycle"]=body("forward_cycle","x:u64,u:u64,pick:bool","u64",[
   ("entry","x:u64,u:u64,pick:bool",["branch pick live(x,u) spin(u)"]),
   ("live","x:u64,u:u64",["ret(x)"]),("spin","u:u64",["jump spin(u)"])])
  fs["effect"]=body("effect","buf:mutbuf,other:mutbuf,x:u64","u64",[
   ("entry","buf:mutbuf,other:mutbuf,x:u64",["jump write(buf,other,x)"]),
   ("write","buf:mutbuf,other:mutbuf,x:u64",['i:usize = const() {"value":0}','v:u8 = const() {"value":21}',"_ = buffer.store(buf,i,v)",'r:u64 = call(x) {"function":"callee"}',"ret(r)"])])
  fs["call_root"]=body("call_root","x:u64,u:u64","u64",[("entry","x:u64,u:u64",["jump calc(x,u)"]),("calc","x:u64,u:u64",['r:u64 = call(x) {"function":"callee"}',"ret(r)"])])
  fs["trap_root"]=body("trap_root","x:u64,z:u64,u:u64","u64",[("entry","x:u64,z:u64,u:u64",["jump calc(x,z,u)"]),("calc","x:u64,z:u64,u:u64",["r:u64 = int.div.checked(x,z)","ret(r)"])])
  fs["branch_root"]=body("branch_root","pick:bool,u:u64","u64",[("entry","pick:bool,u:u64",["jump decide(pick,u)"]),("decide","pick:bool,u:u64",["branch pick yes(u) no(u)"]),("yes","u:u64",['r:u64 = const() {"value":1}',"ret(r)"]),("no","u:u64",['r:u64 = const() {"value":2}',"ret(r)"])])
  fs["transitive"]=body("transitive","x:u64,u:u64","u64",[("entry","x:u64,u:u64",["jump a(x,u)"]),("a","x:u64,u:u64",["jump b(x,u)"]),("b","x:u64,u:u64",["jump finish(x,u)"]),("finish","x:u64,u:u64",["ret(x)"])])
  name=sorted(O.PROTECTED)[0]
  fs["protected"]=body(name,"x:u64,u:u64","u64",[("entry","x:u64,u:u64",["jump a(x,u)"]),("a","x:u64,u:u64",["ret(x)"])])
  callee=body("callee","x:u64","u64",[("entry","x:u64",['one:u64 = const() {"value":1}',"r:u64 = int.add.wrap(x,one)","ret(r)"])]).decode()
  positives={};full={}
  for k,b in fs.items():
   a,c=O.propose(b,V,T);proof=C.verify(b,a,c,[pin(b),pin(a)],V);positives[k]=(a,c)
   full[k]={"before_text":b.decode(),"after_text":a.decode(),"certificate":c,"proof":proof}
  cases={"simple":[[0,1],[2**64-1,0]],"loop":[[0,4],[1,4],[7,0]],"shadow":[[1],[2**64-1]],
   "swap":[[9,2,8,True],[9,2,8,False]],"forward_cycle":[[8,9,True],[8,9,False]],
   "effect":[[bytearray(),bytearray([7]),0],[bytearray([3]),bytearray([7]),8]],
   "call_root":[[0,8],[2**64-1,9]],"trap_root":[[9,0,7],[9,2,8]],"branch_root":[[False,9],[True,2]],
   "transitive":[[0,8],[2**64-1,7]],"protected":[[4,8]]}
  def norm(x):
   if isinstance(x,(bytes,bytearray)):return {"bytes_hex":bytes(x).hex()}
   if isinstance(x,(tuple,list)):return[norm(v)for v in x]
   return x
  def observe(raw,args):
   name=V.parse(raw.decode())["name"];v=V.VM({name:raw.decode(),"callee":callee},maximum_steps=200);args=copy.deepcopy(args)
   try:r=v.run(name,args);result={"returned":norm(r)}
   except Exception as e:result={"trap_type":type(e).__name__,"trap":str(e),"hia_stack":getattr(e,"hia_stack",None)}
   result.update(arguments_after=norm(args),calls=dict(v.calls),stores=v.stores,returns=v.returns,steps=v.steps)
   return result
  observations=[]
  for k,inputs in cases.items():
   for i,args in enumerate(inputs):
    old=observe(fs[k],args);new=observe(positives[k][0],args);assert old==new,(k,i,old,new)
    observations.append({"fixture":k,"case":i,"old":old,"new":new,"equal_including_original_VM_step_count":True})
  def projected(raw,slots):
   f,h,labels,heads,lines=T.split_text(raw,V);heads=dict(heads);lines={k:list(v)for k,v in lines.items()};changed=[]
   for label,b in f["blocks"].items():
    if label in slots:heads[label]="block "+label+"("+",".join(n+":"+t for k,(n,t)in enumerate(b["params"])if k not in slots[label])+")"
    term=b["code"][-1]
    def edge(target,args):return target+"("+",".join(n for k,n in enumerate(args)if k not in slots.get(target,[]))+")"
    if term[0]=="jump":new="  jump "+edge(term[1],term[2])
    elif term[0]=="branch":new="  branch "+term[1]+" "+edge(term[2],term[3])+" "+edge(term[4],term[5])
    else:new=lines[label][-1]
    if new!=lines[label][-1]:changed.append({"block":label,"before":lines[label][-1],"after":new});lines[label][-1]=new
   after=T.render(h,labels,heads,lines)
   cert={"schema":"heptatorch.dead-forward-parameter-proposal.v1","name":f["name"],"protected":False,
    "removed_parameter_slots":slots,"removed_parameter_count":sum(map(len,slots.values())),"changed_control_lines":changed,"semantics_admitted":False}
   return after,cert
  rejected=[]
  def refuse(label,key,after,cert,expected):
   try:C.verify(fs[key],after,cert,[pin(fs[key]),pin(after)],V)
   except C.Refusal as e:
    assert e.code in expected,(label,e.code,str(e));rejected.append({"name":label,"fixture":key,"code":e.code,"message":str(e),"updated_after_pin":pin(after),"mutant_after_text":after.decode(),"mutant_certificate":cert})
   else:raise AssertionError("accepted semantic mutant "+label)
  def delete(label,key,slots,expected):
   a,c=projected(fs[key],slots);refuse(label,key,a,c,expected)
  delete("returned value remains observable","simple",{"finish":[0,1]},{"RETURN_USE"})
  delete("all call arguments are roots even if callee might ignore one","call_root",{"calc":[0,1]},{"OBSERVABLE_USE"})
  delete("trapping division operand remains live","trap_root",{"calc":[1,2]},{"OBSERVABLE_USE"})
  delete("loop bound operation input remains live","loop",{"cycle":[1,2],"step":[1,2],"finish":[1]},{"OBSERVABLE_USE"})
  delete("Boolean branch condition remains live","branch_root",{"decide":[0,1],"yes":[0],"no":[0]},{"BRANCH_USE"})
  delete("forwarding closure cannot end at a retained parameter","transitive",{"a":[1]},{"FORWARD_CLOSURE"})
  delete("entry ABI is never reduced","simple",{"entry":[1],"finish":[1]},{"SLOT_POPULATION"})
  a,c=positives["swap"];refuse("retained edge arguments cannot swap", "swap",a.replace(b"branch pick a(x,y) a(y,x)",b"branch pick a(y,x) a(y,x)"),copy.deepcopy(c),{"TERMINAL_PROJECTION"})
  a,c=positives["effect"];refuse("store value cannot change","effect",a.replace(b'{"value":21}',b'{"value":22}'),copy.deepcopy(c),{"COMPLETE_OPERATION_BYTES"})
  a,c=positives["call_root"];refuse("call target cannot change","call_root",a.replace(b'"callee"',b'"different"'),copy.deepcopy(c),{"COMPLETE_OPERATION_BYTES"})
  a,c=positives["shadow"];refuse("shadowing assignment cannot use removed parameter","shadow",a.replace(b'x:u64 = const() {"value":9}',b"x:u64 = int.add.wrap(x,x)"),copy.deepcopy(c),{"COMPLETE_OPERATION_BYTES"})
  a,c=positives["simple"];c=copy.deepcopy(c);c["removed_parameter_slots"]["finish"]=[1,1];refuse("duplicate removed slots refused","simple",a,c,{"SLOT_POPULATION"})
  a,c=positives["simple"];c=copy.deepcopy(c);c["removed_parameter_slots"]["finish"]=[True];refuse("Boolean slot not integer index","simple",a,c,{"SLOT_POPULATION"})
  a,c=projected(fs["protected"],{"a":[1]});c["protected"]=True;refuse("guard body remains exact","protected",a,c,{"PROTECTED_BODY"})
  a,c=positives["swap"];refuse("branch choice remains original", "swap",a.replace(b"branch pick a(x,y) a(y,x)",b"jump a(x,y)"),copy.deepcopy(c),{"TERMINAL_PROJECTION"})
  raw=enc({"complete_fixtures":full,"actual_original_VM_observations":observations,"updated_pin_semantic_mutants":rejected})
  packed=zlib.compress(raw,9);(out/"COMPLETE_PROOF.json.zlib").write_bytes(packed)
  report.update(status="PASS_FORWARD_PARAMETERS_INDEPENDENT_FIXTURES",fixtures=len(full),original_VM_observations=len(observations),
   updated_pin_semantic_rejections=len(rejected),complete_proof={"compressed":pin(packed),"decoded":pin(raw)},
   refusals={x["name"]:x["code"]for x in rejected},
   actual_controls={n:pin((ROOT/"controls"/n).read_bytes())for n in("DEAD_FORWARD_PARAMETERS.py","CHECK_DEAD_FORWARD_PARAMETERS.py")})
 except BaseException as e:report.update(status="FAIL",error_type=type(e).__name__,error=str(e));raise
 finally:
  report.update(elapsed_seconds=time.monotonic()-started,CPU_seconds=time.process_time()-cpu);(out/"REPORT.json").write_bytes(enc(report))
 print(json.dumps(report))
if __name__=="__main__":main()
