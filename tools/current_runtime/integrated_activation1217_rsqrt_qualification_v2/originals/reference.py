#!/usr/bin/env python3
"""Fixed installed-wheel observations for Rsqrt. Never executes a native candidate."""
import argparse,fcntl,hashlib,importlib.util,json,math,os,sys,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).resolve().parent
COMMON_PATH=ROOT/"tools/current_runtime/nan_to_num_f32_qualification/common.py"
COMMON_SHA="5ede70f5fc6c7afa92d096b701c5cea2da498e3105035a3f178667ed144da0da"
def load(path,name,expected):
 raw=Path(path).read_bytes();assert hashlib.sha256(raw).hexdigest()==expected
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);sys.modules[name]=module
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__);return module
common=load(COMMON_PATH,"rsqrt_reference_common",COMMON_SHA)
def make_tensor(torch,spec,requires):
 raw=b"".join(x.to_bytes(4,"little") for x in spec["physical_words"])
 base=torch.frombuffer(bytearray(raw),dtype=torch.float32).clone()
 value=torch.as_strided(base,spec["shape"],spec["strides"],spec["offset"]).detach().requires_grad_(requires)
 return base,value
def aliases(named):
 keys=sorted(named)
 return {a+"/"+b:{"same_tensor":named[a] is named[b],
  "same_storage":named[a].untyped_storage()._cdata==named[b].untyped_storage()._cdata}
  for i,a in enumerate(keys) for b in keys[i+1:]}
def observe(torch,strict,spec):
 xb,x=make_tensor(torch,spec["input"],spec["requires_grad"]);gb,g=make_tensor(torch,spec["seed"],False)
 initial={"input":strict.snapshot(x),"seed":strict.snapshot(g)}
 y=torch.rsqrt(x);row={"index":spec["index"],"family":spec["family"],"spec":spec,"inputs":initial,"output":strict.snapshot(y)}
 if spec["requires_grad"]:
  direct=torch.autograd.grad(y,x,g,retain_graph=True,create_graph=False)[0]
  row["direct"]=strict.snapshot(direct)
  with torch.no_grad():
   scaled_seed=g*(-0.5)
   square=y*y
   cube=y.pow(3)
   formula=scaled_seed*cube
   row["backward_intermediates"]={"scaled_seed":strict.snapshot(scaled_seed),"saved_square":strict.snapshot(square),"saved_cube":strict.snapshot(cube),"formula":strict.snapshot(formula)}
  y.backward(g,retain_graph=True);first=x.grad
  row["leaf_first"]=strict.snapshot(first);row["aliases_first"]=aliases({"input":x,"seed":g,"output":y,"direct":direct,"leaf":first})
  y.backward(g);second=x.grad
  row["leaf_second"]=strict.snapshot(second);row["same_leaf_object_after_repeat"]=first is second
  row["aliases_second"]=aliases({"input":x,"seed":g,"output":y,"direct":direct,"leaf":second})
 row["inputs_after"]={"input":strict.snapshot(x),"seed":strict.snapshot(g)}
 assert row["inputs_after"]==initial,("input or seed changed",spec["index"])
 return row
def observe_lifecycle(torch,strict,cases):
 result=[]
 for spec in cases.lifecycle_cases():
  shape=spec["shape"];stride=cases.cstrides(shape)
  xs=cases.tensor_spec(shape,stride,spec["input_words"],0,1);gs=cases.tensor_spec(shape,stride,spec["seed_words"],0,1)
  xb,x=make_tensor(torch,xs,True);gb,g=make_tensor(torch,gs,False);y=torch.rsqrt(x)
  row={"spec":spec,"before":{"input":strict.snapshot(x),"output":strict.snapshot(y),"seed":strict.snapshot(g)}}
  role=spec["role"]
  with torch.no_grad():
   if role in ("input-mutation","input-and-output-mutation"):x.add_(0.25)
   if role in ("output-mutation","input-and-output-mutation"):y.add_(0.25)
   if role=="seed-mutation":g.add_(1.0)
  row["before_backward"]={"input":strict.snapshot(x),"output":strict.snapshot(y),"seed":strict.snapshot(g)}
  observations=[]
  count=2 if role in ("default-second","retained-repeat") else 1
  for step in range(count):
   try:
    y.backward(g,retain_graph=role=="retained-repeat")
    observations.append({"step":step,"status":"SUCCESS","gradient":strict.snapshot(x.grad)})
   except RuntimeError as error:
    observations.append({"step":step,"status":"REJECTED","error_type":type(error).__name__,"message":str(error),
      "gradient":None if x.grad is None else strict.snapshot(x.grad)})
  row["backward"]=observations
  expected=["REJECTED"] if role in ("output-mutation","input-and-output-mutation") else ["SUCCESS","REJECTED"] if role=="default-second" else ["SUCCESS"]*count
  assert [x["status"] for x in observations]==expected,(spec,observations)
  row["after"]={"input":strict.snapshot(x),"output":strict.snapshot(y),"seed":strict.snapshot(g)}
  result.append(row)
 return result
def run(args):
 common.runtime_guard()
 assert common.sha(Path(__file__).read_bytes())==args.expected_reader_sha256
 contract_raw=(HERE/"input-contract.json").read_bytes();assert common.sha(contract_raw)==args.expected_input_contract_sha256
 contract=json.loads(contract_raw);assert contract["schema"]=="heptatorch.rsqrt-f32.fixed-reference-inputs.v1"
 args.output.mkdir(parents=True,exist_ok=False);cache=args.output/"NO_BYTECODE_CACHE";sys.pycache_prefix=str(cache)
 bind,sources=common.source_capture(args.output)
 bind(COMMON_PATH,COMMON_SHA)
 for relative,digest in contract["local_inputs"].items():bind(HERE/relative,digest)
 bind(HERE/"input-contract.json",args.expected_input_contract_sha256)
 cases=common.load(HERE/"cases.py","rsqrt_frozen_cases",contract["local_inputs"]["cases.py"])
 rows=cases.cases()
 assert cases.summary(rows)==contract["matrix"] and cases.digest(rows)==contract["cases_sha256"]
 assert cases.digest(cases.lifecycle_cases())==contract["lifecycle_sha256"]
 strict=common.load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py","rsqrt_reference_strict",common.STRICT)
 custody=common.load(ROOT/"tests/pinned_reference_custody.py","rsqrt_reference_custody",common.CUSTODY)
 q=common.load(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py","rsqrt_reference_inventory",common.HELPERS)
 bind(ROOT/"tests/pytorch_oracle.py",strict.ORACLE);bind(ROOT/"compatibility/pytorch-oracle-lock.json",strict.LOCK)
 for path,raw in q.witness.source_inventory([common,strict,custody,q,cases,*list(sys.modules.values())]).items():
  assert bind(path,common.sha(raw))==raw
 common.dump(args.output/"source-input-manifest.json",sources)
 state=dict(strict=strict,custody=custody,sources=sources,cache=cache)
 try:
  strict.progress(args.output,"waiting-oracle-lock")
  with args.oracle_lock.open("a+b") as lock:
   fcntl.flock(lock,fcntl.LOCK_EX)
   torch=strict.start_oracle(state,args.output)
   assert torch.backends.mkldnn.enabled is False
   with (args.output/"matrix-reference.jsonl").open("x") as stream:
    for i,spec in enumerate(rows):
     observation=observe(torch,strict,spec)
     stream.write(json.dumps(observation,sort_keys=True,allow_nan=False)+"\n")
     if (i+1)%128==0:stream.flush();strict.progress(args.output,"actual-rsqrt-reference",completed=i+1,total=len(rows))
   lifecycle=observe_lifecycle(torch,strict,cases);common.dump(args.output/"lifecycle-reference.json",lifecycle)
   custody_receipt=strict.finish_oracle(state,args.output)
  report=dict(schema="heptatorch.rsqrt-f32.fixed-reference.v1",status="PASS_FIXED_REFERENCE_ONLY",
    cases=contract["matrix"],input_contract_sha256=args.expected_input_contract_sha256,
    cases_sha256=contract["cases_sha256"],lifecycle_cases=len(lifecycle),
    original_eleven_checks_and_whole_wheel_before_after=custody_receipt,
    backend=dict(cpu_capability="AVX2",threads=1,mkldnn=False),
    dispatch_scope="Pinned UnaryOpsKernel and vec256 sources compute scalar/vector reciprocal(sqrt(input)); derivative preserves grad*(-0.5) then saved-result cubing and final multiplication; source reasoning is not runtime dispatch instrumentation",
    observations={p.name:dict(bytes=p.stat().st_size,sha256=common.sha(p.read_bytes())) for p in (args.output/"matrix-reference.jsonl",args.output/"lifecycle-reference.json")},
    native_executed=False,native_qualification_claimed=False)
  common.dump(args.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  error=traceback.format_exc();cleanup=None
  if "wheel" in state:
   try:cleanup=strict.finish_oracle(state,args.output)
   except BaseException:cleanup=traceback.format_exc()
  common.dump(args.output/"failure.json",dict(status="FAIL_REFERENCE_ONLY",traceback=error,final_custody=cleanup,native_executed=False));raise
if __name__=="__main__":
 parser=argparse.ArgumentParser(description=__doc__)
 for name in ("output","oracle-lock"):parser.add_argument("--"+name,type=lambda x:Path(x).resolve(),required=True)
 for name in ("expected-reader-sha256","expected-input-contract-sha256"):parser.add_argument("--"+name,required=True)
 run(parser.parse_args())
