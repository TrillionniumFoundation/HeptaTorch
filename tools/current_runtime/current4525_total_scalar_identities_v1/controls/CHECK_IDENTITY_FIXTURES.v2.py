"""Finite original-VM controls for universally proved typed scalar identities."""
import argparse,copy,hashlib,importlib.util,json,time,zlib
from pathlib import Path
BASE=Path("/workspace/library-files/heptatorch-execution-cp175");ROOT=BASE/"source/total-scalar-identities-v1"
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def load(n,p):
 m=importlib.util.module_from_spec(importlib.util.spec_from_file_location(n,p));exec(compile(p.read_bytes(),str(p),"exec"),m.__dict__);return m
def body(name,params,result,ops):
 return("fn "+name+"("+params+") -> ("+result+") effects(none) entry(entry)\nblock entry("+params+")\n"+"\n".join("  "+s for s in ops)+"\nend\n").encode()
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);out=ap.parse_args().output;out.mkdir(parents=True,exist_ok=False)
 start=time.monotonic();cpu=time.process_time();report={"schema":"heptatorch.total-scalar-identity-fixtures.v1","native_executed":False,"candidate_package_admitted":False}
 try:
  V=load("V",BASE/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py")
  T=load("T",BASE/"source/block-total-values-v1/controls/COMMON_TOTAL_VALUES.py")
  G=load("G",BASE/"source/c9a-independent-forward-v1/controls/FORWARD_TOTAL_SCALAR_CHECK.py")
  O=load("O",ROOT/"controls/TOTAL_SCALAR_IDENTITIES.py");C=load("C",ROOT/"controls/CHECK_TOTAL_SCALAR_IDENTITIES.py")
  fixtures={};inputs={};proofs={};observations=[];declines=[]
  arithmetic=[("int.add.wrap",0,False),("int.add.wrap",0,True),("int.add.checked",0,False),("int.add.checked",0,True),
   ("int.sub.wrap",0,False),("int.sub.checked",0,False),("int.mul.wrap",1,False),("int.mul.wrap",1,True),
   ("int.mul.checked",1,False),("int.mul.checked",1,True),("int.div.checked",1,False),("int.div.wrap",1,False),
   ("int.shl.checked",0,False),("int.shr.checked",0,False),("int.shl.wrap",0,False),("int.shr.wrap",0,False),
   ("bit.or",0,False),("bit.xor",0,True)]
  for typ,width in O.WIDTH.items():
   for index,(op,c,left)in enumerate(arithmetic+[("bit.and",2**width-1,False),("bit.and",2**width-1,True)]):
    name="identity_"+typ+"_"+str(index);args="c,x"if left else"x,c"
    fixtures[name]=body(name,"x:"+typ,typ,[f'c:{typ} = const() {{"value":{c}}}',f"y:{typ} = {op}({args})","ret(y)"])
    inputs[name]=[[0],[1],[2**width-1],[2**(width-1)]]
   for op in("bit.and","bit.or"):
    name="idempotent_"+typ+"_"+op.replace(".","_");fixtures[name]=body(name,"x:"+typ,typ,[f"y:{typ} = {op}(x,x)","ret(y)"]);inputs[name]=[[0],[2**width-1]]
   name="cast_"+typ;fixtures[name]=body(name,"x:"+typ,typ,[f'y:{typ} = int.cast(x) {{"mode":"wrap"}}',"ret(y)"]);inputs[name]=[[0],[2**width-1]]
  for op,c in[("bool.and",True),("bool.or",False)]:
   for left in[False,True]:
    n=op.replace(".","_")+str(left);args="c,x"if left else"x,c"
    fixtures[n]=body(n,"x:bool","bool",['c:bool = const() {"value":'+str(c).lower()+'}',f"y:bool = {op}({args})","ret(y)"]);inputs[n]=[[False],[True]]
  for flag in[False,True]:
   n="select_"+str(flag);fixtures[n]=body(n,"x:u64,y:u64","u64",['b:bool = const() {"value":'+str(flag).lower()+'}',"r:u64 = select(b,x,y)","ret(r)"]);inputs[n]=[[0,2**64-1],[17,3]]
  fixtures["select_same"]=body("select_same","b:bool,x:u64","u64",["r:u64 = select(b,x,x)","ret(r)"]);inputs["select_same"]=[[False,9],[True,2**64-1]]
  fixtures["shadow"]=body("shadow","x:u64","u64",['z:u64 = const() {"value":0}',"saved:u64 = int.add.wrap(x,z)",'x:u64 = call(x) {"function":"callee"}',"r:u64 = int.add.wrap(saved,x)","ret(r)"]);inputs["shadow"]=[[3],[2**64-1]]
  fixtures["effect"]=body("effect","b:mutbuf,x:u64","u64",['z:u64 = const() {"value":0}',"v:u64 = int.add.checked(x,z)",'i:usize = const() {"value":0}',"j:usize = int.add.wrap(i,i)",'k:u8 = const() {"value":19}',"_ = buffer.store(b,j,k)",'r:u64 = call(v) {"function":"callee"}',"ret(r)"]);inputs["effect"]=[[bytearray(),1],[bytearray([8]),2**64-1]]
  # These operations deliberately have no applicable total-identity theorem.
  negative_specs=[("int.add.wrap",1),("int.add.checked",1),("int.sub.checked",1),("int.mul.checked",2),
                  ("int.div.checked",0),("int.shl.checked",64),("int.shr.wrap",64),("int.div.wrap",0)]
  for k,(op,value)in enumerate(negative_specs):
   n="must_keep_"+str(k);fixtures[n]=body(n,"x:u64","u64",[f'c:u64 = const() {{"value":{value}}}',f"y:u64 = {op}(x,c)","ret(y)"]);inputs[n]=[[0],[2**64-1]];declines.append(n)
  callee=body("callee","x:u64","u64",['one:u64 = const() {"value":1}',"r:u64 = int.add.wrap(x,one)","ret(r)"]).decode()
  def norm(x):
   if isinstance(x,(bytearray,bytes)):return{"hex":bytes(x).hex()}
   if isinstance(x,(tuple,list)):return[norm(y)for y in x]
   return x
  def observe(raw,args):
   n=V.parse(raw.decode())["name"];v=V.VM({n:raw.decode(),"callee":callee});a=copy.deepcopy(args)
   try:r=v.run(n,a);result={"return":norm(r)}
   except Exception as e:result={"trap_type":type(e).__name__,"trap":str(e),"hia_stack":getattr(e,"hia_stack",None)}
   result.update(arguments_after=norm(a),calls=dict(v.calls),stores=v.stores,returns=v.returns);return result
  positives={}
  for n,b in fixtures.items():
   m,a,_,gone=O.optimize(b,V,T);proof=C.verify(b,m,a,[pin(b),pin(m),pin(a)],V,G);assert proof["deletion"]["ordinals"]==gone
   if n in declines:assert a==b and not gone
   else:assert gone
   positives[n]=a;proofs[n]={"before_text":b.decode(),"after_text":a.decode(),"independent_proof":proof}
   for i,args in enumerate(inputs[n]):
    l=observe(b,args);r=observe(a,args);assert l==r,(n,i,l,r)
    observations.append({"fixture":n,"case":i,"before":l,"after":r,"equal":True})
  mutants=[]
  def reject(label,b,a,allowed):
   try:C.verify(b,b,a,[pin(b),pin(b),pin(a)],V,G)
   except C.Refusal as e:
    assert e.code in allowed,(label,e.code,str(e));mutants.append({"name":label,"refusal":e.code,"before_text":b.decode(),"after_text":a.decode(),"updated_after_pin":pin(a),"message":str(e)})
   else:raise AssertionError("accepted semantic mutant "+label)
  for n in declines:
   b=fixtures[n];lines=b.decode().splitlines();lines=[l for l in lines if not l.startswith("  y:u64 = ")];a=("\n".join(lines)+"\n").replace("ret(y)","ret(x)").encode()
   reject("erase nonidentity/trapping "+n,b,a,{"TERMINAL_VALUE","NON_TOTAL_CHANGE"})
  b=fixtures["shadow"];a=positives["shadow"];f=V.parse(a.decode());ops=f["blocks"]["entry"]["code"];callout=next(i[1][0][0]for i in ops if i[0]=="op"and i[2]=="call")
  # Replace the saved old input with the later call result, keeping valid typed syntax.
  marker=f"int.add.wrap(x,{callout})".encode();assert marker in a
  reject("shadowed parameter value cannot become later call result",b,a.replace(marker,f"int.add.wrap({callout},{callout})".encode()),{"NON_TOTAL_CHANGE","TERMINAL_VALUE","TERMINAL_KIND"})
  b=fixtures["effect"];a=positives["effect"]
  reject("retained store byte literal changed",b,a.replace(b'{"value":19}',b'{"value":20}'),{"NON_TOTAL_CHANGE","TERMINAL_VALUE"})
  reject("opaque callee changed",fixtures["shadow"],positives["shadow"].replace(b'"callee"',b'"other"'),{"NON_TOTAL_CHANGE"})
  b=fixtures["select_True"];a=positives["select_True"];reject("known selected arm cannot swap",b,a.replace(b"ret(x)",b"ret(y)"),{"TERMINAL_VALUE"})
  b=body("float_identity","x:f64","f64",['z:f64 = const() {"value":0.0}',"y:f64 = float.add(x,z)","ret(y)"])
  a=body("float_identity","x:f64","f64",['z:f64 = const() {"value":0.0}',"ret(x)"])
  reject("floating add zero excluded",b,a,{"NON_TOTAL_CHANGE"})
  raw=enc({"complete_fixtures":proofs,"original_VM_observations":observations,"updated_pin_semantic_mutants":mutants});packed=zlib.compress(raw,9);(out/"COMPLETE_PROOF.json.zlib").write_bytes(packed)
  report.update(status="PASS_TYPED_TOTAL_IDENTITY_FIXTURES",fixtures=len(proofs),actual_original_VM_observations=len(observations),
   deliberately_unoptimized_trapping_or_nonidentity_fixtures=len(declines),updated_pin_semantic_rejections=len(mutants),
   complete_proof={"compressed":pin(packed),"decoded":pin(raw)},actual_controls={n:pin((ROOT/"controls"/n).read_bytes())for n in("TOTAL_SCALAR_IDENTITIES.py","CHECK_TOTAL_SCALAR_IDENTITIES.py")})
 except BaseException as e:report.update(status="FAIL",error_type=type(e).__name__,error=str(e));raise
 finally:
  report.update(elapsed_seconds=time.monotonic()-start,CPU_seconds=time.process_time()-cpu);(out/"REPORT.json").write_bytes(enc(report))
 print(json.dumps(report))
if __name__=="__main__":main()
