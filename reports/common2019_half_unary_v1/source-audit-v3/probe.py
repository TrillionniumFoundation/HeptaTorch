import hashlib,importlib.util,json,sys
from pathlib import Path
BASE=Path("/data/heptatorch-1b03-half-math-current2019-src-v1/repository")
BUILD=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")
OUT=Path("/data/heptatorch-1b03-half-unary-current2019-source-review-v3")
def read(p,pin=None):
 r=Path(p).read_bytes();assert pin is None or hashlib.sha256(r).hexdigest()==pin;return r
def load(p,pin,name):
 raw=read(p,pin);spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec)
 exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def sha(b):return hashlib.sha256(b).hexdigest()
m=load(BASE/"tests/common2019_sum_f32_v1/source_binding.py","650cd15ff37432c8ee317e89a5bcda22b9e3073fdbf1794a352833e76345da35","unary_route_complete_parser")
h=load(BASE/"tests/common2019_same_f64_5088_v1/command_routes.py","75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9","unary_route_readonly_parser")
_,a=m.functions(read(BUILD/"runtime.hepta",m.SOURCE),2019)
_,b=m.functions(read(BASE/"tools/current_runtime/source/runtime.hepta",m.BASELINE),800)
aliases=[n for n in a if m.rename(a[n],n,"unary")==b["unary"]]
assert len(aliases)==1,aliases
all_names=set(aliases);routes=[]
for op in (5,6):
 for dtype in (2,4,5,6):
  request=("request",);state=("state",);record=("record",);node=("node",)
  args=(request,state,record,op,node);name="native_parameterized_elu_unary";parameter=[]
  while name!="unary":
   assert name not in [r["name"] for r in parameter] and len(parameter)<64
   target,operands,path=h.trace(a[name],args,lambda t,x:(False,None))
   assert operands==(args if target!="unary" else (state,op,node)),(name,target,operands)
   parameter.append(dict(name=name,sha256=sha(a[name]),target=target,path=path));all_names.add(name);name=target;args=operands
  names=[];args=(state,op,node)
  def readonly(target,operands):
   if target=="valid":
    assert operands==(state,node);return True,1
   if target=="tensor_dtype":
    assert operands==(state,node);return True,dtype
   return False,None
  expected="typed_relu_tensor" if op==5 else ("wide_neg_tensor" if dtype in (2,4) else "half_neg_tensor")
  while name!=expected:
   assert name not in [r["name"] for r in names] and len(names)<64
   target,operands,path=h.trace(a[name],args,readonly)
   assert operands==(state,op,node),(name,target,operands)
   names.append(dict(name=name,sha256=sha(a[name]),target=target,path=path));all_names.add(name);name=target
  assert aliases[0] in [r["name"]for r in names]
  routes.append(dict(operation=op,dtype=dtype,parameterized=parameter,unary=names,terminal=expected))
assert not OUT.exists();OUT.mkdir()
for n in sorted(all_names):(OUT/(n+".hepta")).write_bytes(a[n])
report=dict(schema="heptatorch.half-unary.current2019.readonly-route-review.v1",
 complete_actual_source_sha256=m.SOURCE,complete_original800_sha256=m.BASELINE,
 exact_whole_original_unary_alias=aliases[0],whole_original_unary_sha256=sha(b["unary"]),
 routes=routes,all_parameter_arguments_exact=True,all_unary_arguments_exact=True,
 allowed_reads=["valid","tensor_dtype"],observed_input_dtypes=[2,4,5,6],
 native_executed=False,reference_values_modified=False)
raw=(json.dumps(report,indent=2,sort_keys=True)+"\n").encode();(OUT/"routes.json").write_bytes(raw)
print(json.dumps(dict(status="PASS_SOURCE_ROUTE_ONLY",alias=aliases[0],routes=len(routes),
 parameterized_lengths=sorted(set(len(r["parameterized"])for r in routes)),
 unary_lengths=sorted(set(len(r["unary"])for r in routes)),report=dict(bytes=len(raw),sha256=sha(raw)),
 file_count=len(all_names)),sort_keys=True),flush=True)