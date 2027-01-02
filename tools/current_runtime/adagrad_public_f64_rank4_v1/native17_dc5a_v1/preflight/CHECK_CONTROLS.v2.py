#!/usr/bin/env python3
"""Pure control syntax, exact inverses and transport-width checks; no native/Torch/HIA execution."""
import ast,hashlib,json,pathlib,resource,signal,struct,time,types
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
R=pathlib.Path(__file__).parent;start=time.monotonic();cpu=time.process_time()
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def rewrite(s,edits):
 for e in edits:
  need(s.count(e["before"])==e["count"],"exact forward edit population")
  s=s.replace(e["before"],e["after"])
 return s
relations=[]
for f in ("WORKER_FULL_INVERSE.json","LAUNCHER_FULL_INVERSE.json"):
 raw=(R/f).read_bytes();j=json.loads(raw);a=j["before_utf8"];b=j["after_utf8"]
 need(pin(a.encode())["sha256"]==j["before"]["sha256"] and pin(b.encode())["sha256"]==j["after"]["sha256"],"whole derivation pins")
 need(rewrite(a,j["edits"])==b,"whole forward")
 rev=[dict(before=e["after"],after=e["before"],count=e["count"])for e in reversed(j["edits"])]
 need(rewrite(b,rev)==a,"whole reverse")
 relations.append(dict(path=f,content=pin(raw),edits=len(j["edits"])))
worker=(R/"CHECK_NATIVE_ADAGRAD_F64_17.v1.py").read_bytes();tree=ast.parse(worker);compile(tree,str(R/"CHECK_NATIVE_ADAGRAD_F64_17.v1.py"),"exec")
old=ast.parse(json.loads((R/"WORKER_FULL_INVERSE.json").read_bytes())["before_utf8"])
fn=lambda t,n:next(x for x in t.body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))and x.name==n)
for name in ("differences","exact_original_f32_f64_rankn_fallback","need","pin","enc","norm","put","module"):
 need(ast.dump(fn(old,name),include_attributes=False)==ast.dump(fn(tree,name),include_attributes=False),"entire unchanged original function "+name)
for name in ("CHECK_NATIVE_ADAGRAD_F64_17.v1.py","RUN_NATIVE_ADAGRAD_F64_17_ONCE.v1.py","ADAGRAD_F64_SCENARIO.py","PROC_EXIT_NATIVE_HELPERS.v2.py","PROC_EXIT_PIPE_SUPERVISOR.v3.py"):
 p=R/name;compile(p.read_bytes(),str(p),"exec")
scope={"hashlib":hashlib,"json":json}
pure=ast.Module(body=[fn(tree,n)for n in ("need","pin","enc","norm","differences")],type_ignores=[])
exec(compile(ast.fix_missing_locations(pure),"<pure-original-functions>","exec"),scope)
need(scope["differences"]({"x":[2**64-1,0]},{"x":[2**64-1,0]})==[],"exact large integer equality")
need(bool(scope["differences"]({"x":[2**64-1]},{"x":[2**64-2]})),"one-bit 64bit difference retained")
need(bool(scope["differences"]({"x":False},{"x":0})),"type-sensitive Boolean/integer rejection")
scenario={};exec(compile((R/"ADAGRAD_F64_SCENARIO.py").read_bytes(),"<fixed-scenario>","exec"),scenario)
words=[0,1,0x8000000000000000,0x3ff0000000000000,0x7ff0000000000000,0xfff0000000000000,0x7ff8000000000001,2**64-1]
need(scenario["bits"](scenario["packed"](words),8)==words,"all full-width literal F64 words")
f32=[0,1,0x80000000,0x3f800000,0x7f800000,0xffffffff]
need(scenario["bits"](struct.pack("<"+"I"*len(f32),*f32),4)==f32,"actual F32 step width")
backend=next(n for n in ast.walk(fn(tree,"run_case"))if isinstance(n,ast.ClassDef)and n.name=="Backend")
dt32=object();dt64=object();h=types.SimpleNamespace(float32=dt32,float64=dt64)
P=types.SimpleNamespace(guard=lambda x:None)
bases={};storage_views={};retained=[]
ns=dict(scope,P=P,S=types.SimpleNamespace(**scenario),h=h,bases=bases,storage_views=storage_views,retained=retained,deadline=0,session=None)
exec(compile(ast.fix_missing_locations(ast.Module(body=[backend],type_ignores=[])),"<actual-snapshot-method>","exec"),ns)
class Tensor:
 def __init__(self,words,width):
  self.width=width;self.raw=struct.pack("<"+("I"if width==4 else"Q")*len(words),*words);self.words=words
 def metadata(self):
  return types.SimpleNamespace(dtype=dt32 if self.width==4 else dt64,numel=len(self.words),storage_bytes=len(self.raw),shape=(len(self.words),),strides=(1,),storage_offset_bytes=0,requires_grad=False,is_leaf=True,version=0)
 def to_bytes(self):return self.raw
for values,width in ((words,8),(f32,4),([],8),([],4)):
 t=Tensor(values,width);bases[id(t)]=t;row=ns["Backend"]().tensor_snapshot(t)
 need(row["logical_bits"]==row["storage_words"]==values and row["dtype"]==(0 if width==4 else 4)and row["storage_nbytes"]==len(values)*width,"actual adapter snapshot whole dtype/storage")
manifest=json.loads((R/"CLIENT16_MANIFEST.json").read_bytes())
need(len(manifest)==16 and manifest["_tensor.py"]==dict(bytes=204803,sha256="9ab52bc4741b816922597dbea6eb2948f2e405a35980ccf69d4c22cbb26f82f8")and manifest["optim/__init__.py"]==dict(bytes=78789,sha256="979c0f9ba596e7f5dcdd112c449ac2285ad84853f1ab63c652f572d7aa58b048"),"current client16/new optim")
report=dict(status="PASS_PURE_NATIVE17_CONTROL_PREFLIGHT",relations=relations,worker=pin(worker),unchanged_original_functions=8,whole_raw_64bit_words=True,synthetic_adapter_snapshots=4,source_or_Torch_or_native_or_VM_executed=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
need(report["CPU_seconds"]<=10 and report["wall_seconds"]<=15,"original pure preflight budget")
out=R/"PREFLIGHT_REPORT.v2.json"
with out.open("xb")as f:f.write(enc(report))
print(json.dumps(report),flush=True)
