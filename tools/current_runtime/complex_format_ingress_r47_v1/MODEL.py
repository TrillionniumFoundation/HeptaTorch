"""Execute complete native108 ingress and public cast HIA with explicit descriptor contracts."""
import hashlib,itertools,json,os,resource,signal,sys,time,traceback,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
resource.setrlimit(resource.RLIMIT_CPU,(60,60))
def alarm(s,f):raise TimeoutError("90-second ingress component bound")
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
manifest_raw=(D/"MODEL_INPUTS.json").read_bytes();assert pin(manifest_raw)["sha256"]==sys.argv[3]
manifest=json.loads(manifest_raw);raws={}
for n,p in manifest["files"].items():
 b=(D/n).read_bytes();assert pin(b)==p;raws[n]=b
iv=json.loads(raws["WHOLE_TO_TENSOR_INVERSE.json"])
before=raws["TO_TENSOR.before.hepta"].decode();after=raws["TO_TENSOR.after.hepta"].decode()
assert before==iv["whole_before_utf8"]and after==iv["whole_after_utf8"]
restored=after
for e in reversed(iv["edits"]):
 assert restored.count(e["after_utf8"])==1;restored=restored.replace(e["after_utf8"],e["before_utf8"],1)
assert restored==before
module=types.ModuleType("original_ingress_vm")
exec(compile(raws["ORIGINAL_VM.py"],str(D/"ORIGINAL_VM.py"),"exec"),module.__dict__)
PUBLIC="cast_public_to_copy_r48_v1"
LOCAL="r43_local_getw_f32_f64_fill_joint_partition_r40_v1_extra_1"
class Boundary(Exception):
 def __init__(self,route):self.route=route
class IngressVM(module.VM):
 def __init__(self,body):
  self.functions={"to_tensor":body,PUBLIC:raws["PUBLIC_CAST.current.hepta"].decode(),"dtype_width":raws["DTYPE_WIDTH.original.hepta"].decode()}
  self.cache={};self.steps=0;self.calls={};self.reads=0
 def run(self,c,valid=1,channels=0):
  sd,td,rank,req,gradmode,copy,fmt=c
  self.words={4096:rank,4672:sd,4128:req,4080:gradmode,4136:0,4760:0}
  self.sd=sd;self.valid=valid;self.channels=channels;self.steps=0;self.calls={};self.reads=0
  try:
   value=self.call("to_tensor",[1,1,td,copy,fmt])
   assert value in(0,1)
   return "alias"if value else"zero"
  except Boundary as e:return e.route
 def call(self,name,args):
  if name in self.functions:return super().call(name,args)
  if name=="valid":assert args==[1,1];return self.valid
  if name=="dptr":assert args==[1,1];return 4096
  if name=="tensor_dtype":assert args==[1,1];return self.sd
  if name in("getw",LOCAL):assert args[0]==1 and args[1]in self.words;return self.words[args[1]]
  if name=="to_suggest_channels_last":assert args==[1,1];return self.channels
  if name=="normalization_cast_complex_type_r47_v1":assert len(args)==1;return args[0]in(7,8,13)
  if name=="to_copy_tensor":raise Boundary("legacy")
  if name=="to_view_refresh":assert args==[1,1];raise Boundary("selected")
  if name=="terror":assert args[0]==1 and args[1]in(1,7);raise Boundary("error"+str(args[1]))
  raise AssertionError("unexpected abstract call "+name)
def public_expected(c):
 sd,td,r,q,g,copy,m=c
 sf=sd in(0,4);tf=td in(0,4);sh=sd in(5,6);th=td in(5,6);fp=14<=td<=17;tc=td in(7,8,13);tracked=q==1 and g==0
 real_new=sf and(th or fp or tc)and tracked
 cx=sd in(7,8)and(td in(7,8)or tf or th or fp)and tracked
 pair=(sf and tf)or(sh and(tf or th or fp or tc))or real_new or cx
 fp_source=14<=sd<=17 and td==0 and tracked
 formats=m<=1 or((sh or real_new or cx)and m<=3)
 if not(r<=4 and formats and(pair or fp_source)):return "legacy"
 return "selected"if m<=1 or(m==2 and r==4)else"error1"
def expected(c,new,valid=1,channels=0):
 sd,td,r,q,g,copy,m=c
 if not valid:return "zero"
 if not(0<=td<=17)or copy>1:return "error7"
 if m>1:
  cx=sd in(7,8)and r<=4 and q==1 and g==0 and td in(0,4,5,6,7,8,14,15,16,17)
  if not(sd in(5,6)or(new and cx))or m>3 or copy!=1:return "error7"
 if sd==td and copy==0 and(m==0 or not channels):return "alias"
 return public_expected(c)
started=time.monotonic();cpu=time.process_time();records=[];mutants=[];error=None;changes=0
try:
 old,new=IngressVM(before),IngressVM(after)
 cases=list(itertools.product(range(18),range(18),(0,1,4,5),(0,1),(0,1),(0,1),range(5)))
 assert len(cases)==51840
 for c in cases:
  a=old.run(c);b=new.run(c);ea=expected(c,False);eb=expected(c,True)
  assert a==ea and b==eb,(c,a,ea,b,eb)
  changes+=a!=b;records.append([list(c),a,b])
 extra=[
  ((7,8,4,1,0,1,2),0,0),((8,7,4,1,0,1,2),0,0),
  ((7,8,3,1,0,1,2),1,0),((8,0,3,1,0,1,3),1,0),
  ((7,8,4,2,0,1,2),1,0),((8,0,4,1,2,1,2),1,0),
  ((7,8,64,1,0,1,2),1,0),((8,4,65,1,0,1,3),1,0),
  ((7,8,4,1,0,2,0),1,0),((8,4,4,1,0,2,2),1,0),
  ((7,18,4,1,0,1,0),1,0),((8,18446744073709551615,4,1,0,1,2),1,0),
  ((7,7,4,1,0,0,1),1,1),((8,8,4,1,0,0,0),1,1),
  ((5,4,4,2,2,1,2),1,0),((6,13,4,0,1,1,2),1,0)]
 for c,v,ch in extra:
  a=old.run(c,v,ch);b=new.run(c,v,ch)
  assert a==expected(c,False,v,ch)and b==expected(c,True,v,ch),(c,v,ch,a,b)
  records.append([list(c),{"valid":v,"suggested_channels_last":ch},a,b])
 definitions=[
  ("omit_c64",'cft_seven:u64 = const() {"value":7}','cft_seven:u64 = const() {"value":8}',(7,8,4,1,0,1,2),1),
  ("admit_c32_source",'cft_eight:u64 = const() {"value":8}','cft_eight:u64 = const() {"value":13}',(13,0,4,1,0,1,2),1),
  ("admit_untracked","cfs_tracked:bool = compare.eq(cfs_requires,cfs_one)","cfs_tracked:bool = compare.le(cfs_requires,cfs_one)",(7,8,4,0,0,1,2),1),
  ("admit_disabled_grad","cfs_enabled:bool = compare.eq(cfs_disabled,cfs_zero)","cfs_enabled:bool = compare.le(cfs_disabled,cfs_one)",(8,7,4,1,1,1,2),1),
  ("admit_high_rank","cfs_inline:bool = compare.le(cfs_rank,cfs_four)","cfs_inline:bool = compare.ge(cfs_rank,cfs_zero)",(7,8,5,1,0,1,2),1),
  ("admit_unsupported_target","cfs_target_supported:bool = bool.or(cfs_real,cfs_reduced)",'cfs_target_supported:bool = const() {"value":true}',(7,13,4,1,0,1,2),1),
  ("admit_unknown_mode",'hfv_three:u64 = const() {"value":3}','hfv_three:u64 = const() {"value":4}',(8,7,4,1,0,1,4),1),
  ("admit_copy_false","hfv_copy_invalid:bool = compare.ne(hfv_copy,hfv_one)","hfv_copy_invalid:bool = compare.gt(hfv_copy,hfv_one)",(7,8,4,1,0,0,2),1),
  ("regress_half","half_format_validate(hfm_s,hfm_source,hfm_target,hfm_copy,hfm_mode)","b7(hfm_s)",(5,4,4,1,0,1,2),1),
  ("omit_first_fp8",'cfs_fourteen:u64 = const() {"value":14}','cfs_fourteen:u64 = const() {"value":15}',(7,14,4,1,0,1,2),1),
  ("bypass_unknown_dtype","v21:bool = compare.eq(v19,v20)","v21:bool = compare.gt(v20,v19)",(7,18,4,1,0,1,0),1),
  ("bypass_invalid_handle","v7:bool = compare.eq(v5,v6)","v7:bool = compare.lt(v5,v6)",(7,8,4,1,0,1,2),0)]
 for label,a,b,c,v in definitions:
  assert after.count(a)==1,(label,after.count(a))
  mutant=after.replace(a,b,1);want=expected(c,True,v);got=IngressVM(mutant).run(c,v)
  assert got!=want,(label,got,want)
  mutants.append(dict(name=label,case=list(c),valid=v,expected=want,mutant_result=got,body=pin(mutant.encode()),before=a,after=b))
 assert changes==120
 for n,p in manifest["files"].items():assert pin((D/n).read_bytes())==p
except BaseException as e:error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
proof=dict(schema="r47.complex-format-native108-whole-component-proof.v1",records=records,mutants=mutants,scope="Complete to_tensor before/after plus current complete public cast and original dtype_width. Explicit synthetic descriptor and boundary calls. No allocation, lane copy, Owner audit, numeric gradients or SOURCE qualification.")
full=enc(proof);compressed=zlib.compress(full,1);assert zlib.decompress(compressed)==full
pp=put(out/"PROOF.json.zlib",compressed)
report=dict(schema="r47.complex-format-native108-ingress-component.v1",status="PASS_WHOLE_HIA_INGRESS_COMPONENT"if error is None else"FAIL_WHOLE_HIA_INGRESS_COMPONENT",matrix=51840,boundary_controls=16,observed_records=len(records),changed_ingress_results=changes,mutation_controls=len(mutants),error=error,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,input_manifest=manifest,original_vm=manifest["files"]["ORIGINAL_VM.py"],proof_transport=pp,decoded_proof=pin(full),resource_profile=dict(cpu_seconds=60,wall_seconds=90,address_space_bytes=2147483648,cgroup_claimed=False),qualification=None,native_executed=False,SOURCE_executed=False,numeric_conversion_executed=False,backward_executed=False)
rp=put(out/"REPORT.json",report)
print(json.dumps(dict(report=rp,status=report["status"],records=len(records),changed=changes,mutants=len(mutants),error=error,elapsed_seconds=report["elapsed_seconds"]),sort_keys=True),flush=True)
signal.alarm(0);raise SystemExit(0 if error is None else 1)
