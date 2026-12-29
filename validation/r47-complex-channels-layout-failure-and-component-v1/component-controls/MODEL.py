"""Full HIA layout predicates on synthetic descriptors; no Owner or numeric qualification."""
import hashlib,itertools,json,os,resource,signal,sys,time,traceback,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
resource.setrlimit(resource.RLIMIT_CPU,(60,60))
def alarm(s,f):raise TimeoutError("90-second layout component bound")
signal.signal(signal.SIGALRM,alarm);signal.alarm(90)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 if not isinstance(b,bytes):b=enc(b)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
D=Path(sys.argv[1]);O=Path(sys.argv[2]);O.mkdir(parents=True,exist_ok=False)
mr=(D/"MODEL_INPUTS.json").read_bytes();assert pin(mr)["sha256"]==sys.argv[3];Q=json.loads(mr)
raws={n:(D/n).read_bytes()for n in Q["files"]}
for n,b in raws.items():assert pin(b)==Q["files"][n]
before=raws["LAYOUT.before.hepta"].decode();after=raws["LAYOUT.after.hepta"].decode()
iv=json.loads(raws["WHOLE_LAYOUT_INVERSE.json"]);assert before==iv["whole_before_utf8"]and after==iv["whole_after_utf8"]
assert pin(before.encode())==iv["before"]and pin(after.encode())==iv["after"]
forward=before
for e in iv["edits"]:assert forward.count(e["before_utf8"])==1;forward=forward.replace(e["before_utf8"],e["after_utf8"],1)
assert forward==after
for e in reversed(iv["edits"]):assert forward.count(e["after_utf8"])==1;forward=forward.replace(e["after_utf8"],e["before_utf8"],1)
assert forward==before
V=types.ModuleType("original_layout_component_vm");exec(compile(raws["ORIGINAL_VM.py"],str(D/"ORIGINAL_VM.py"),"exec"),V.__dict__)
NAME="normalization_cast_layout_valid_r46_v1"
def product(shape):
 p=1
 for n in shape:p*=n
 return p
def strides(shape,order):
 result=[0]*len(shape);n=1
 for axis in reversed(order):result[axis]=n;n*=shape[axis]
 return result
def contiguous(shape,st,numel):
 if numel==0:return True
 expected=1
 for n,s in reversed(list(zip(shape,st))):
  if n>1 and s!=expected:return False
  expected*=n
 return True
def dense(shape,st,numel):
 if numel==0:return True
 expected=1
 for s,n in sorted((s,n)for s,n in zip(st,shape)if n>1):
  if s!=expected:return False
  expected*=n
 return True
def case(dtype=7,shape=(1,2,2,3),layout="channels_last",kind=64162,**kw):
 shape=list(shape);c=strides(shape,list(range(len(shape))))
 order=[0,2,3,1]if len(shape)==4 else list(reversed(range(len(shape))))
 st=strides(shape,order)if layout=="channels_last"else strides(shape,list(reversed(range(len(shape)))))if layout in("permuted","parent")else list(c)
 if layout in("non_dense","parent_non_dense"):st[-1]*=2
 parent_st=list(st)if layout in("parent","parent_non_dense")else list(c)
 row=dict(dtype=dtype,shape=shape,strides=st,kind=kind,node=10,parent=3,parent_valid=1,parent_shape=list(shape),parent_strides=parent_st,numel=product(shape),parent_numel=product(shape),rank=len(shape),parent_rank=len(shape))
 row.update(kw);return row
def expected(c,new):
 shape=c["shape"];st=c["strides"]
 if c["rank"]>4 or not dense(shape,st,c["numel"])or any(n>262144 for n in shape):return 0
 if contiguous(shape,st,c["numel"]):return 1
 if c["kind"]not in(6,64162)or not(0<c["parent"]<c["node"])or c["parent_valid"]!=1:return 0
 if c["parent_rank"]!=c["rank"]or c["parent_numel"]!=c["numel"]or c["parent_shape"]!=shape:return 0
 if c["rank"]==4 and c["kind"]==64162 and c["dtype"]in((5,6,7,8)if new else(5,6)):
  n,ch,h,w=shape
  if st==[ch*h*w,1,ch*w,ch]:return 1
 return int(st==c["parent_strides"])
class LayoutVM(V.VM):
 def __init__(self,body):
  self.functions={NAME:body,"is_dense":raws["IS_DENSE.original.hepta"].decode(),"is_contiguous":raws["IS_CONTIGUOUS.original.hepta"].decode(),"normalization_cast_shape_equal_r46_v1":raws["SHAPE_EQUAL.original.hepta"].decode()}
  self.cache={};self.steps=0;self.calls={};self.reads=0
 def run(self,c):
  self.c=c;self.steps=0;self.calls={};self.reads=0;self.words={}
  for base,shape,st,rank,numel in((4096,c["shape"],c["strides"],c["rank"],c["numel"]),(8192,c["parent_shape"],c["parent_strides"],c["parent_rank"],c["parent_numel"])):
   self.words.update({base:rank,base+8:numel})
   for j,n in enumerate(shape):self.words[base+96+8*j]=n
   for j,n in enumerate(st):self.words[base+128+8*j]=n
  self.words.update({4136:c["kind"],4144:c["parent"],8768:c["dtype"]})
  snapshot=dict(self.words);result=self.call(NAME,[1,c["node"]])
  assert self.words==snapshot and result in(0,1)
  return result
 def call(self,name,args):
  if name in self.functions:return super().call(name,args)
  if name=="dptr":
   assert args[0]==1 and args[1]in(self.c["node"],self.c["parent"])
   return 4096 if args[1]==self.c["node"]else 8192
  if name in("getw","r43_local_getw_scan3920v1_02","f64selection_low_state_word_r43_v1"):
   assert args[0]==1 and args[1]in self.words,(name,args)
   self.reads+=1;return self.words[args[1]]
  if name=="valid":assert args==[1,self.c["parent"]];return self.c["parent_valid"]
  raise AssertionError("unexpected layout boundary "+name)
started=time.monotonic();cpu=time.process_time();records=[];mutants=[];error=None;changes=0
try:
 old,new=LayoutVM(before),LayoutVM(after)
 cases=[case(dtype=d,shape=sh,layout=lo,kind=k)for d,sh,lo,k in itertools.product(list(range(19))+[(1<<64)-1],[(1,1,2,3),(1,2,2,3),(2,3,2,2),(1,0,2,3)],["contiguous","channels_last","permuted","non_dense","parent"],[0,6,64162,64163])]
 assert len(cases)==1600
 extras=[
  case(parent=0),case(parent=11),case(parent_valid=0),case(parent_valid=2),
  case(parent_rank=3),case(parent_numel=13),case(parent_shape=[1,3,2,3]),
  case(shape=(1,2,2,262145)),case(shape=(1,2,2,262144)),
  case(layout="parent_non_dense"),case(dtype=13),case(dtype=0),case(dtype=4),case(dtype=9),
  case(shape=(2,2,3),layout="permuted"),case(shape=(),layout="contiguous"),
  case(shape=(1,1,1,1),layout="contiguous"),case(shape=(0,2,2,3)),
  case(rank=5,numel=0),case(strides=[13,1,6,2]),
  case(shape=(1,2,1,3),strides=[6,1,7,2]),
  case(shape=(1,2,2,1),strides=[4,1,2,3]),
  case(dtype=7,kind=6),case(dtype=8,kind=6)]
 for i,c in enumerate(cases+extras):
  a=old.run(c);b=new.run(c);ea=expected(c,False);eb=expected(c,True)
  assert(a,b)==(ea,eb),(i,c,a,ea,b,eb)
  records.append(dict(index=i,case=c,before=a,after=b,expected_before=ea,expected_after=eb,steps_before=old.steps,steps_after=new.steps,calls_before=dict(old.calls),calls_after=dict(new.calls)))
  changes+=a!=b
 definitions=[
  ("omit_complex64",'ccseven:u64 = const() {"value":7}','ccseven:u64 = const() {"value":8}',case(dtype=7)),
  ("omit_complex128",'cceight:u64 = const() {"value":8}','cceight:u64 = const() {"value":7}',case(dtype=8)),
  ("admit_complex32",'cceight:u64 = const() {"value":8}','cceight:u64 = const() {"value":13}',case(dtype=13)),
  ("bypass_rank","v4:bool = compare.le(v2,v3)",'v4:bool = const() {"value":true}',case(rank=5,numel=0)),
  ("bypass_density","v7:bool = compare.eq(v5,v6)",'v7:bool = const() {"value":true}',case(layout="parent_non_dense")),
  ("increase_dimension_limit",'v31:u64 = const() {"value":262144}','v31:u64 = const() {"value":262145}',case(shape=(1,2,2,262145))),
  ("admit_zero_parent","v62:bool = compare.ne(v58,v61)",'v62:bool = const() {"value":true}',case(parent=0)),
  ("admit_future_parent","v63:bool = compare.lt(v58,v49)","v63:bool = compare.ge(v58,v49)",case(parent=11)),
  ("ignore_parent_validity","v74:bool = compare.eq(v72,v73)",'v74:bool = const() {"value":true}',case(parent_valid=0)),
  ("ignore_parent_shape","v77:bool = compare.eq(v75,v73)",'v77:bool = const() {"value":true}',case(parent_shape=[1,3,2,3])),
  ("admit_negative_kind_channels","ccknown:bool = compare.eq(cckind,cccast)",'ccknown:bool = const() {"value":true}',case(kind=6)),
  ("ignore_n_stride","csneq:bool = compare.eq(cssn,cscwh)",'csneq:bool = const() {"value":true}',case(strides=[13,1,6,2])),
  ("ignore_h_stride","csheq:bool = compare.eq(cssh,cscw)",'csheq:bool = const() {"value":true}',case(shape=(1,2,1,3),strides=[6,1,7,2])),
  ("ignore_w_stride","csweq:bool = compare.eq(cssw,csc)",'csweq:bool = const() {"value":true}',case(shape=(1,2,2,1),strides=[4,1,2,3])),
  ("bypass_canonical_layout","cscanonical:bool = bool.and(cspair0,cspair1)",'cscanonical:bool = const() {"value":true}',case(shape=(2,3,2,2),layout="permuted"))]
 for label,a,b,c in definitions:
  assert after.count(a)==1
  mutant=after.replace(a,b,1);got=LayoutVM(mutant).run(c);want=expected(c,True)
  assert got!=want,(label,c,got,want)
  mutants.append(dict(name=label,case=c,expected=want,mutant_result=got,body=pin(mutant.encode()),before=a,after=b))
 for n,p in Q["files"].items():assert pin((D/n).read_bytes())==p
except BaseException as e:error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
proof=dict(schema="r47.complex-channels-layout.whole-component-proof.v1",records=records,mutants=mutants,scope="Complete before/after layout HIA plus unchanged complete is_dense/is_contiguous/shape_equal. Only synthetic descriptor address/read and parent-validity calls abstracted. No Owner tables, numeric conversion, physical memory, native or SOURCE qualification.")
full=enc(proof);compressed=zlib.compress(full,1);assert zlib.decompress(compressed)==full
pp=put(O/"PROOF.json.zlib",compressed)
report=dict(schema="r47.complex-channels-layout.whole-component.v1",status="PASS_WHOLE_LAYOUT_COMPONENT"if error is None else"FAIL_WHOLE_LAYOUT_COMPONENT",matrix=1600,boundary_controls=24,records=len(records),changed_results=changes,mutation_controls=len(mutants),error=error,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,input_manifest=Q,proof_transport=pp,decoded_proof=pin(full),resource_profile=dict(cpu_seconds=60,wall_seconds=90,address_space_bytes=2147483648,cgroup_claimed=False),qualification=None,native_executed=False,SOURCE_executed=False,Owner_executed=False)
rp=put(O/"REPORT.json",report)
print(json.dumps(dict(report=rp,status=report["status"],records=len(records),changed=changes,mutants=len(mutants),error=error,elapsed_seconds=report["elapsed_seconds"]),sort_keys=True),flush=True)
signal.alarm(0);raise SystemExit(0 if error is None else 1)
