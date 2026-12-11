#!/usr/bin/env python3
"""Strict Rsqrt C/F recovery references only. No native image or OS limit is used."""
import argparse,fcntl,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
COMMON_PATH=ROOT/"tools/current_runtime/nan_to_num_f32_qualification/common.py"
COMMON_SHA="5ede70f5fc6c7afa92d096b701c5cea2da498e3105035a3f178667ed144da0da"
ORACLE=Path("/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/oracle/bin/python")
LOCK=ORACLE.parents[2]/"strict-oracle.lock"
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def load(path,name,pin):
 raw=path.read_bytes();need(hashlib.sha256(raw).hexdigest()==pin,"whole frozen helper")
 spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec);sys.modules[name]=value
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__);return value
def run(args):
 common=load(COMMON_PATH,"rsqrt_four_resource_common",COMMON_SHA);common.runtime_guard()
 need(Path(sys.executable).absolute()==ORACLE and args.oracle_lock==LOCK,"actual paired fixed Python and lock")
 need(common.sha(Path(__file__).read_bytes())==args.expected_reader_sha256,"whole resource reference runner")
 contract_raw=(HERE/"input-contract.json").read_bytes()
 need(common.sha(contract_raw)==args.expected_input_contract_sha256,"whole external input contract")
 contract=json.loads(contract_raw)
 need(contract["schema"]=="heptatorch.rsqrt-f32.four-resource-inputs.v1"
  and contract["operator"]=="rsqrt" and contract["wire_selector"]==65562 and contract["graph"]==83
  and contract["labels"]==["C","F"] and contract["directions"]==["forward","backward"]
  and contract["resource_cases"]==4 and contract["source_word_bits"]==0x3f000000 and contract["seed_word_bits"]==0x3f800000
  and contract["original_pressure_loop_maximum"]==128 and contract["successful_pressure_allocation_required"] is True
  and contract["budget_adaptive_retries_allowed"] is contract["window_override_allowed"] is False,"four fixed resource domains")
 args.output.mkdir(parents=True,exist_ok=False);cache=args.output/"NO_BYTECODE_CACHE";sys.pycache_prefix=str(cache)
 bind,sources=common.source_capture(args.output);bind(COMMON_PATH,COMMON_SHA);bind(HERE/"input-contract.json",args.expected_input_contract_sha256)
 for name,pin in contract["local_inputs"].items():
  need(Path(name).name==name,"flat source role");bind(HERE/name,pin)
 forward=common.load(HERE/"forward_resources.py","rsqrt_forward_reference",contract["local_inputs"]["forward_resources.py"])
 backward=common.load(HERE/"backward_resources.py","rsqrt_backward_reference",contract["local_inputs"]["backward_resources.py"])
 strict=common.load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py","rsqrt_resource_strict",common.STRICT)
 custody=common.load(ROOT/"tests/pinned_reference_custody.py","rsqrt_resource_custody",common.CUSTODY)
 q=common.load(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py","rsqrt_resource_sources",common.HELPERS)
 bind(ROOT/"tests/pytorch_oracle.py",strict.ORACLE);bind(ROOT/"compatibility/pytorch-oracle-lock.json",strict.LOCK)
 for path,raw in q.witness.source_inventory([common,strict,custody,q,forward,backward,*list(sys.modules.values())]).items():
  need(bind(path,common.sha(raw))==raw,"all complete executed source helpers")
 common.dump(args.output/"source-input-manifest.json",sources)
 state=dict(strict=strict,custody=custody,sources=sources,cache=cache)
 try:
  strict.progress(args.output,"waiting-oracle-lock",scope="four-rsqrt-resource-references-only");observed={}
  with args.oracle_lock.open("a+b") as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);torch=strict.start_oracle(state,args.output)
   need(torch.backends.mkldnn.enabled is False,"unchanged strict reference backend")
   for label in ("C","F"):
    observed[label]={}
    for direction,fn in (("forward",forward.resource_reference),("backward",backward.backward_resource_reference)):
     value=fn(torch,strict,label);declared=contract["fixtures"][direction]
     need(value["seed_layout"]==label and value["shape"]==declared["shape"] and value["output_shape"]==declared["shape"]
      and value["strides"]==declared["input_strides"] and value["extent"]==declared["extent"]
      and value["seed_strides"]==declared["seed_strides"][label]
      and value["source_hex"]=="0000003f"*declared["extent"]
      and value["seed_raw_hex"]=="0000803f"*declared["elements"],"all fixed physical words, extents and views")
     observed[label][direction]=value;common.dump(args.output/(direction+"-"+label+".json"),value)
     strict.progress(args.output,"actual-rsqrt-resource-reference",direction=direction,seed_layout=label)
   final_custody=strict.finish_oracle(state,args.output)
  need(set(observed)=={"C","F"} and all(set(v)=={"forward","backward"} for v in observed.values()),"all four observations")
  for path,row in sources.items():need(common.sha(Path(path).read_bytes())==row["sha256"],"all complete sources unchanged")
  report=dict(schema="heptatorch.rsqrt-f32.capacity-resource-reference.v1",status="PASS_FOUR_DECLARED_C_F_RESOURCE_REFERENCES_ONLY",
   operator="rsqrt",resource_cases=4,labels=["C","F"],directions=["forward","backward"],
   input_contract_sha256=args.expected_input_contract_sha256,resource_reference_implementation_sha256=args.expected_reader_sha256,
   resources=observed,reference_custody=final_custody,source_input_manifest_sha256=common.sha((args.output/"source-input-manifest.json").read_bytes()),
   backend=dict(cpu_capability="AVX2",threads=1,mkldnn=False),source_capture_without_native_admission=True,
   old_native_image_executed=False,native_executed=False,resource_limits_changed=False,resource_qualification_transferred=False,
   Torch_executed=True,all_inputs_unchanged=True,full13276_or42_reexecuted=False,source_or_model_qualification_transferred_to_native=False)
  common.dump(args.output/"report.json",report)
  print(json.dumps({k:report[k] for k in ("status","resource_cases","operator","input_contract_sha256")},sort_keys=True),flush=True);return report
 except BaseException:
  error=traceback.format_exc();cleanup=None
  if "wheel" in state:
   try:cleanup=strict.finish_oracle(state,args.output)
   except BaseException:cleanup=traceback.format_exc()
  common.dump(args.output/"failure.json",dict(status="FAIL_REFERENCE_ONLY",traceback=error,final_custody=cleanup,native_executed=False,resource_limits_changed=False));raise
if __name__=="__main__":
 parser=argparse.ArgumentParser(description=__doc__)
 for name in ("output","oracle-lock"):parser.add_argument("--"+name,type=lambda x:Path(x).resolve(),required=True)
 for name in ("expected-reader-sha256","expected-input-contract-sha256"):parser.add_argument("--"+name,required=True)
 run(parser.parse_args())
