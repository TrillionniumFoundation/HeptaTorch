"""Whole HIA selector execution; numeric kernels remain separate."""
import hashlib,itertools,json,os,resource,signal,sys,time,traceback,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
resource.setrlimit(resource.RLIMIT_CPU,(60,60))
def alarm(s,f):raise TimeoutError("90-second component bound")
signal.signal(signal.SIGALRM,alarm);signal.alarm(90)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,x):
 b=x if isinstance(x,bytes)else enc(x)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
D=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=False)
manifest=json.loads((D/"MODEL_INPUTS.json").read_bytes());raws={}
for n,p in manifest["files"].items():
 b=(D/n).read_bytes();assert pin(b)==p;raws[n]=b
iv=json.loads(raws["WHOLE_PUBLIC_CAST_INVERSE.json"]);before=raws["PUBLIC_CAST.before.hepta"].decode();after=raws["PUBLIC_CAST.after.hepta"].decode()
assert before==iv["whole_before_utf8"]and after==iv["whole_after_utf8"]
restored=after
for e in reversed(iv["edits"]):
 assert restored.count(e["after_utf8"])==1;restored=restored.replace(e["after_utf8"],e["before_utf8"],1)
assert restored==before
module=types.ModuleType("original_dispatch_vm");exec(compile(raws["ORIGINAL_VM.py"],str(D/"ORIGINAL_VM.py"),"exec"),module.__dict__)
NAME="cast_public_to_copy_r48_v1"
class Selected(Exception):
 def __init__(self,route):self.route=route
class DispatchVM(module.VM):
 def __init__(self,body):
  self.functions={NAME:body};self.cache={};self.steps=0;self.calls={};self.reads=0
 def run(self,c,valid=1,kind=0,flags=0):
  sd,td,rank,req,gradmode,fmt=c
  self.words={4096:rank,4672:sd,4128:req,4080:gradmode,4136:kind,4760:flags}
  self.valid=valid;self.steps=0;self.calls={};self.reads=0
  try:r=self.call(NAME,[1,1,td,fmt]);assert r==0;return "zero"
  except Selected as e:return e.route
 def call(self,name,args):
  if name==NAME:return super().call(name,args)
  if name=="valid":assert args==[1,1];return self.valid
  if name=="dptr":assert args==[1,1];return 4096
  if name=="getw":assert args[0]==1 and args[1]in self.words;return self.words[args[1]]
  if name=="normalization_cast_complex_type_r47_v1":assert len(args)==1;return args[0]in(7,8,13)
  if name=="to_copy_tensor":raise Selected("legacy")
  if name=="to_view_refresh":assert args==[1,1];raise Selected("selected")
  if name=="terror":assert args==[1,1];raise Selected("format_error")
  raise AssertionError("unexpected abstract call "+name)
def expected(c,new,valid=1,kind=0,flags=0):
 sd,td,r,q,g,m=c
 if not valid:return "zero"
 sf=sd in(0,4);tf=td in(0,4);sh=sd in(5,6);th=td in(5,6);fp=14<=td<=17;tc=td in(7,8,13);tracked=q==1 and g==0
 real_new=sf and(th or fp or tc)and tracked
 cx=sd in(7,8)and(td in(7,8)or(new and(tf or th or fp)))and tracked
 pair=(sf and tf)or(sh and(tf or th or fp or tc))or real_new or cx
 fp_source=14<=sd<=17 and td==0 and tracked and kind==0 and flags==0
 formats=m<=1 or((sh or real_new or(new and cx))and m<=3)
 if not(r<=4 and formats and(pair or fp_source)):return "legacy"
 return "selected"if m<=1 or(m==2 and r==4)else"format_error"
started=time.monotonic();cpu=time.process_time();records=[];mutants=[];error=None;changes=0
try:
 old,new=DispatchVM(before),DispatchVM(after)
 cases=list(itertools.product(range(18),range(18),(0,1,4,5),(0,1),(0,1),range(5)))
 assert len(cases)==25920
 for c in cases:
  a=old.run(c);b=new.run(c);ea=expected(c,False);eb=expected(c,True)
  assert a==ea and b==eb,(c,a,ea,b,eb)
  changes+=a!=b;records.append([list(c),a,b])
 extra=[
  (7,0,1,1,0,0,0,0,0),(8,4,4,1,0,2,0,0,0),
  (7,0,1,2,0,0,1,0,0),(8,4,4,1,2,0,1,0,0),
  (7,0,64,1,0,0,1,0,0),(8,4,65,1,0,2,1,0,0),
  (13,0,1,1,0,0,1,0,0),(7,13,1,1,0,0,1,0,0),
  (14,0,1,1,0,0,1,17,0),(14,0,1,1,0,0,1,0,1),
  (7,2,1,1,0,0,1,0,0),(8,1,4,1,0,2,1,0,0)]
 for case in extra:
  c=case[:6];v,k,f=case[6:];a=old.run(c,v,k,f);b=new.run(c,v,k,f)
  assert a==expected(c,False,v,k,f)and b==expected(c,True,v,k,f)
  records.append([list(c),{"valid":v,"kind":k,"flags":f},a,b])
 definitions=[
 ("omit_complex_real",iv["edits"][0]["after_utf8"],iv["edits"][0]["before_utf8"],(7,0,1,1,0,0)),
 ("omit_complex_format",iv["edits"][1]["after_utf8"],iv["edits"][1]["before_utf8"],(8,7,4,1,0,2)),
 ("admit_high_rank","  lowrank:bool = compare.le(sr,s4)","  lowrank:bool = compare.ge(sr,sz)",(7,0,5,1,0,0)),
 ("admit_disabled_grad_mode","  real224_enabled:bool = compare.eq(real224_mode,sz)","  real224_enabled:bool = compare.le(real224_mode,so)",(7,0,1,1,1,0)),
 ("admit_untracked_new_cast","  real224_tracked:bool = compare.eq(real224_requires,so)","  real224_tracked:bool = compare.le(real224_requires,so)",(7,0,1,0,0,0)),
 ("admit_unknown_format","  half_format_known:bool = compare.le(sm,half_format_last)","  half_format_known:bool = compare.ge(sm,sz)",(7,0,4,1,0,4))]
 for label,a,b,c in definitions:
  assert after.count(a)==1;mutant=after.replace(a,b,1);want=expected(c,True);got=DispatchVM(mutant).run(c)
  assert got!=want,(label,got,want)
  mutants.append({"name":label,"case":list(c),"expected":want,"mutant_result":got,"body":pin(mutant.encode()),"before":a,"after":b})
 assert changes>0
 for n,p in manifest["files"].items():assert pin((D/n).read_bytes())==p
except BaseException as e:error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()}
proof={"schema":"r47.complex-real-dispatch-full-model-proof.v1","records":records,"mutants":mutants,"scope":"Whole HIA through first legacy/refresh call; explicit synthetic descriptor values. Numeric kernels, Owner, SOURCE and native qualification remain separate."}
full=enc(proof);compressed=zlib.compress(full,1);assert zlib.decompress(compressed)==full;pp=put(out/"PROOF.json.zlib",compressed)
report={"schema":"r47.complex-real-dispatch-component.v1","status":"PASS_WHOLE_HIA_DISPATCH_COMPONENT"if error is None else"FAIL_WHOLE_HIA_DISPATCH_COMPONENT","matrix":25920,"boundary_controls":12,"observed_records":len(records),"changed_dispatches":changes,"mutation_controls":len(mutants),"error":error,"elapsed_seconds":time.monotonic()-started,"cpu_seconds":time.process_time()-cpu,"input_manifest":manifest,"original_vm":manifest["files"]["ORIGINAL_VM.py"],"proof_transport":pp,"decoded_proof":pin(full),"resource_profile":{"cpu_seconds":60,"wall_seconds":90,"address_space_bytes":2147483648,"cgroup_claimed":False},"qualification":None,"native_executed":False,"SOURCE_executed":False,"numerical_conversion_executed":False,"backward_executed":False}
rp=put(out/"REPORT.json",report);print(json.dumps({"report":rp,"status":report["status"],"records":len(records),"changed":changes,"mutants":len(mutants),"error":error,"elapsed_seconds":report["elapsed_seconds"]},sort_keys=True),flush=True)
signal.alarm(0);raise SystemExit(0 if error is None else 1)
