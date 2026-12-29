"""HIA export/capture components; helper contracts are synthetic."""
import hashlib,itertools,json,os,resource,signal,sys,time,traceback,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));resource.setrlimit(resource.RLIMIT_CPU,(60,60))
def alarm(s,f):raise TimeoutError("90-second component")
signal.signal(signal.SIGALRM,alarm);signal.alarm(90)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 b=b if isinstance(b,bytes)else enc(b)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
D=Path(sys.argv[1]);O=Path(sys.argv[2]);O.mkdir(parents=True,exist_ok=False)
mr=(D/"MODEL_INPUTS.json").read_bytes();assert pin(mr)["sha256"]==sys.argv[3]
manifest=json.loads(mr);raws={}
for n,e in manifest["files"].items():
 assert Path(n).name==n
 b=(D/n).read_bytes();assert pin(b)==e;raws[n]=b
for stem in("EXPORT","BACKWARD"):
 v=json.loads(raws[stem+".INVERSE.json"]);a=raws[stem+".before.hepta"];b=raws[stem+".after.hepta"]
 assert pin(a)==v["before"]and pin(b)==v["after"]and a.decode()==v["whole_before_utf8"]and b.decode()==v["whole_after_utf8"]
 s=a
 for e in v["edits"]:
  old=e["before_utf8"].encode();new=e["after_utf8"].encode();assert s.count(old)==1;s=s.replace(old,new,1)
 assert s==b
 for e in reversed(v["edits"]):
  old=e["before_utf8"].encode();new=e["after_utf8"].encode();assert s.count(new)==1;s=s.replace(new,old,1)
 assert s==a
M=types.ModuleType("original_integer_hia_vm");exec(compile(raws["ORIGINAL_VM.py"],str(D/"ORIGINAL_VM.py"),"exec"),M.__dict__)
def audit(event,args):
 if event=="import"and(str(args[0])in("torch","numpy")or str(args[0]).startswith(("torch.","numpy."))):raise RuntimeError("external numerical fallback forbidden")
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("no children or network")
sys.addaudithook(audit)
EXPORT="normalization_cast_complex_export_r47_v1";BACKWARD="normalization_cast_backward_r46_v1"
WIDTH={0:4,4:8,7:8,8:16,13:4,255:1}
LAYOUTS={"contiguous":(0,1,2,3,4,5),"transpose23":(0,3,1,4,2,5),"strided":(1,3,5,7,9,11)}
class ExportVM(M.VM):
 def __init__(self,body):self.functions={EXPORT:body};self.cache={}
 def run(self,c):
  graph,dtype,layout,width,start,count,at,length=c
  self.graph=graph;self.dtype=dtype;self.layout=LAYOUTS[layout];self.source=bytes((i*73+19)%256 for i in range(256))
  self.memory=bytearray([165]*length);self.errors=[];self.access=[];self.steps=0;self.calls={};self.reads=0
  result=self.call(EXPORT,[2,1,2,start,count,at,width])
  return dict(result=result,output=self.memory.hex(),errors=self.errors,access=self.access,steps=self.steps,calls=self.calls)
 def call(self,name,a):
  if name==EXPORT:return super().call(name,a)
  if name=="normalization_cast_graph_r46_v1":assert a==[2,2];return self.graph
  if name=="dptr":assert a==[2,2];return 4096
  if name=="getw":assert a==[2,4104];return 6
  if name=="tensor_dtype":assert a==[2,2];return self.dtype
  if name=="normalization_cast_complex_type_r47_v1":assert a==[self.dtype];return self.dtype in(7,8,13)
  if name=="dtype_width":assert a==[self.dtype];return WIDTH[self.dtype]
  if name=="taddr":assert a[:2]==[2,2]and 0<=a[2]<6;return self.layout[a[2]]*WIDTH[self.dtype]
  if name=="typed_load":
   assert a[0]==2 and a[2]in(2,4,8)and 0<=a[1]<=len(self.source)-a[2]
   self.access.append(["read",a[1],a[2]]);return int.from_bytes(self.source[a[1]:a[1]+a[2]],"little")
  if name=="typed_store":
   assert a[0]==1 and a[2]in(2,4,8)and 0<=a[1]<=len(self.memory)-a[2]and 0<=a[3]<1<<(8*a[2])
   self.memory[a[1]:a[1]+a[2]]=a[3].to_bytes(a[2],"little");self.access.append(["write",a[1],a[2],a[3]]);return 1
  if name=="terror":assert a==[2,7];self.errors.append(7);return 0
  raise AssertionError("unlisted export helper "+name)
def export_expected(c,new):
 graph,dtype,layout,width,start,count,at,length=c;out=bytearray([165]*length)
 accepted=(graph in((1,2)if new else(2,))and dtype in(7,8,13)and width==WIDTH[dtype]and start<=6 and count<=6-start and at<=length and count*width<=length-at)
 if accepted:
  source=bytes((i*73+19)%256 for i in range(256));indices=LAYOUTS[layout][start:start+count]
  out[at:at+count*width]=b"".join(source[i*width:(i+1)*width]for i in indices)
 return dict(result=int(accepted),output=out.hex(),errors=[]if accepted else[7])
def export_projection(x):return{k:x[k]for k in("result","output","errors")}
class BackwardVM(M.VM):
 def __init__(self,body):self.functions={BACKWARD:body};self.cache={}
 def run(self,c):
  dtype,parent_dtype,kind,contiguous,layout,retain=c
  self.dtype=dtype;self.parent_dtype=parent_dtype;self.kind=kind;self.contiguous=contiguous;self.layout=layout
  self.words={6144+40:kind,6144+48:1,5120+40:0,65536:0,65544:0,65552:0}
  self.captures=[];self.writes=[];self.retired=[];self.steps=0;self.calls={};self.reads=0
  result=self.call(BACKWARD,[1,2,3,retain,65536])
  return dict(result=result,captures=self.captures,writes=self.writes,retired=self.retired,report=[self.words[k]for k in(65536,65544,65552)],steps=self.steps,calls=self.calls)
 def call(self,name,a):
  if name==BACKWARD:return super().call(name,a)
  if name=="normalization_cast_graph_r46_v1":assert a==[1,2];return 2
  if name=="normalization_cast_seed_r46_v1":assert a==[1,2,3];return 77
  if name=="dptr":assert a[0]==1 and a[1]in(1,2);return 4096+a[1]*1024
  if name=="getw":assert a[0]==1 and a[1]in self.words;return self.words[a[1]]
  if name=="putw":
   assert a[0]==1 and a[1]in(65536,65544,65552);self.words[a[1]]=a[2];self.writes.append(a[1:]);return 1
  if name=="normalization_cast_capture_r46_v1":
   assert a[0]==1 and a[1]in(1,2)and a[2]in(77,78)and a[3]in(0,1);self.captures.append(a[1:]);return 1
  if name=="normalization_cast_step_r46_v1":assert a==[1,2,77,1,self.kind];return 78
  if name=="normalization_cast_real_gradient_layout_r47_v1":assert a==[1,self.kind,77,78,1];return self.layout
  if name=="rankn_cast_ad_retire_gradient_r46_v1":assert a[0]==1 and a[1]in(77,78);self.retired.append(a[1]);return 1
  if name=="rankn_cast_ad_contiguous_r46_v1":assert a==[1,2];return self.contiguous
  if name=="tensor_dtype":assert a[0]==1 and a[1]in(1,2);return self.dtype if a[1]==2 else self.parent_dtype
  raise AssertionError("unlisted backward helper "+name)
def capture_expected(c,new):
 dtype,parent_dtype,kind,contiguous,layout,retain=c
 if kind==0:return dict(result=1,captures=[[2,77,1]],writes=[[65552,0],[65544,1]],retired=[77],report=[0,1,0])
 views=kind in(10,16,44,48)and contiguous==0
 same=kind==43 or(kind==64162 and dtype in((5,6,7,8)if new else(5,6)))
 flag=int(views or(same and dtype==parent_dtype)or layout==1)
 return dict(result=1,captures=[[2,77,0],[1,78,flag]],writes=[[65552,kind],[65536,1],[65552,0],[65544,1]],retired=[77,78],report=[1,1,0])
def backward_projection(x):return{k:x[k]for k in("result","captures","writes","retired","report")}
started=time.monotonic();cpu=time.process_time();records=[];mutants=[];error=None;counts=dict(export=0,backward=0,changed_export=0,changed_capture=0)
try:
 export_before=raws["EXPORT.before.hepta"].decode();export_after=raws["EXPORT.after.hepta"].decode()
 backward_before=raws["BACKWARD.before.hepta"].decode();backward_after=raws["BACKWARD.after.hepta"].decode()
 old_export,new_export=ExportVM(export_before),ExportVM(export_after)
 for graph,dtype,layout in itertools.product((0,1,2,3,(1<<64)-1),WIDTH,LAYOUTS):
  w=WIDTH[dtype]
  ranges=[(0,6,0,6*w),(1,3,3,3+3*w+2),(6,0,12,12),(0,0,0,0),(7,0,0,0),((1<<64)-1,0,0,0),(0,7,0,7*w),(1,(1<<64)-1,0,32),(0,1,9,8),(0,1,0,max(0,w-1)),(0,1,0,w)]
  for width in(0,w,w+1):
   for start,count,at,length in ranges:
    c=(graph,dtype,layout,width,start,count,at,length);a=old_export.run(c);b=new_export.run(c)
    assert export_projection(a)==export_expected(c,False)and export_projection(b)==export_expected(c,True),(c,a,b)
    counts["export"]+=1;counts["changed_export"]+=export_projection(a)!=export_projection(b)
    records.append(dict(kind="export",case=c,before=a,after=b))
 old_backward,new_backward=BackwardVM(backward_before),BackwardVM(backward_after)
 core=list(itertools.product(range(18),range(18),(43,64162),(0,1),(0,1),(0,1)))
 boundary=[(dtype,dtype,kind,contiguous,layout,retain)for dtype,kind,contiguous,layout,retain in itertools.product((0,5,7,8,13),(10,16,44,48),(0,1),(0,1),(0,1))]
 boundary +=[(dtype,dtype,0,0,0,retain)for dtype,retain in itertools.product(range(18),(0,1))]
 for c in core+boundary:
  a=old_backward.run(c);b=new_backward.run(c)
  assert backward_projection(a)==capture_expected(c,False)and backward_projection(b)==capture_expected(c,True),(c,a,b)
  counts["backward"]+=1;counts["changed_capture"]+=backward_projection(a)!=backward_projection(b)
  records.append(dict(kind="capture",case=c,before=a,after=b))
 def reject(label,body,old,new,c,model,expect,project):
  assert body.count(old)==1;mutated=body.replace(old,new,1)
  try:observed=project(model(mutated).run(c));failure=None
  except AssertionError as e:observed=None;failure=dict(type=type(e).__name__,message=str(e))
  assert failure is not None or observed!=expect,(label,observed,expect)
  mutants.append(dict(name=label,case=c,before=old,after=new,body=pin(mutated.encode()),expected=expect,observed=observed,rejection=failure))
 ex_inv=json.loads(raws["EXPORT.INVERSE.json"])["edits"][0]
 export_mutations=[
  ("omit_leaf_export",ex_inv["after_utf8"],ex_inv["before_utf8"],(1,7,"contiguous",8,0,1,0,8)),
  ("admit_invalid_graph","bool.or(begin_has_cast,begin_leaf_or_view)","compare.ge(begin_graph,begin_one)",(3,7,"contiguous",8,0,1,0,8)),
  ("admit_wrong_width","compare.eq(bounds_width,bounds_expected_width)","compare.ge(bounds_width,bounds_expected_width)",(1,7,"contiguous",9,0,1,0,9)),
  ("copy_real_into_imaginary","element_component_width,element_imag)","element_component_width,element_real)",(1,8,"transpose23",16,1,3,2,50)),
  ("omit_output_capacity","compare.le(output_bounds_count,output_bounds_capacity)","compare.ge(output_bounds_count,output_bounds_capacity)",(1,7,"contiguous",8,0,1,0,7)),
  ("omit_input_start","int.add.checked(element_start,element_index)","int.add.checked(element_index,element_index)",(1,7,"strided",8,1,3,0,24))]
 for label,a,b,c in export_mutations:reject(label,export_after,a,b,c,ExportVM,export_expected(c,True),export_projection)
 bk_inv=json.loads(raws["BACKWARD.INVERSE.json"])["edits"][0]
 capture_mutations=[
  ("omit_complex_copy_layout",bk_inv["after_utf8"],bk_inv["before_utf8"],(7,7,64162,0,0,0)),
  ("admit_complex32_before_lane_qualification",'half_complex_same_last:u64 = const() {"value":8}','half_complex_same_last:u64 = const() {"value":13}',(13,13,64162,0,0,0)),
  ("admit_unlisted_low_dtype",'half_complex_same_first:u64 = const() {"value":5}','half_complex_same_first:u64 = const() {"value":0}',(0,0,64162,0,0,0)),
  ("omit_parent_dtype_equality","compare.eq(cadn_dtype,cadn_parent_dtype)","compare.ge(cadn_dtype,v207)",(7,8,64162,0,0,0)),
  ("ignore_copy_kind","bool.and(half_same_cast,half_same_dtype)","bool.or(half_same_cast,half_same_dtype)",(7,7,10,1,0,0)),
  ("require_additional_layout","bool.or(cadn_prior_copy,complex_layout_selected)","bool.and(cadn_prior_copy,complex_layout_selected)",(8,8,64162,0,0,0))]
 for label,a,b,c in capture_mutations:reject(label,backward_after,a,b,c,BackwardVM,capture_expected(c,True),backward_projection)
 assert counts==dict(export=2970,backward=5380,changed_export=45,changed_capture=8),counts
 for n,e in manifest["files"].items():assert pin((D/n).read_bytes())==e
except BaseException as e:error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
proof=enc(dict(schema="r47.complex-export-capture.complete-component-proof.v1",records=records,mutants=mutants))
compressed=zlib.compress(proof,1);assert zlib.decompress(compressed)==proof
pp=put(O/"PROOF.json.zlib",compressed)
R=dict(schema="r47.complex-export-capture.component.v1",status="PASS_WHOLE_HIA_EXPORT_AND_CAPTURE_COMPONENT"if error is None else"FAIL_WHOLE_HIA_EXPORT_AND_CAPTURE_COMPONENT",counts=counts,mutants=len(mutants),error=error,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,inputs=manifest,input_manifest=pin(mr),decoded_proof=pin(proof),compressed_proof=pp,resource_profile=dict(cpu_seconds=60,wall_seconds=90,address_space_bytes=2147483648,cgroup_claimed=False),whole_export_body_executed=True,whole_backward_body_executed=True,synthetic_helper_contracts=True,actual_Owner_state_executed=False,numerical_gradient_accumulation_executed=False,native_executed=False,SOURCE_executed=False,qualification=None)
rp=put(O/"REPORT.json",R);print(json.dumps(dict(status=R["status"],report=rp,counts=counts,mutants=len(mutants),error=error,elapsed_seconds=R["elapsed_seconds"]),sort_keys=True),flush=True)
signal.alarm(0);raise SystemExit(0 if error is None else 1)
