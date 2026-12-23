#!/usr/bin/env python3
"""Substantive constructor27 source proof controls; no native/Torch execution."""
import argparse, hashlib, importlib.util, json, re, sys, traceback
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser()
 for k in ("consumer","native","output"):p.add_argument("--"+k,type=Path,required=True)
 args=p.parse_args();need=bool
 assert sys.flags.isolated and __debug__ and not args.output.exists()
 args.output.mkdir(parents=True);here=Path(__file__).absolute().parent
 qp=here.parent/"source_parameter125127/qualify.py"
 assert sha(qp.read_bytes())=="e806ec4cb71ced200165fefaa14d700d359ee20daa89e6326b5815abbc76f5b1"
 sp=importlib.util.spec_from_file_location("constructor_controls_inputs",qp);Q=importlib.util.module_from_spec(sp);sp.loader.exec_module(Q)
 I=Q.Inputs();I.bind(Path(__file__));I.bind(qp)
 index=json.loads(I.bind(here/"INPUTS.json"))
 for name,pin in index["files"].items():I.pinned(here/name,pin)
 def load(path,name):return Q.module(path,I.bind(path),name)
 B=load(here/"bind.py","constructor_control_binding")
 V=load(here/"viewinfo_domain.py","constructor_control_view")
 L=load(here/"linear_domain.py","constructor_control_linear")
 C=load(here/"source_census.py","constructor_control_census")
 RO=load(here/"readonly_scanad.py","constructor_control_readonly")
 s=args.consumer/"tools/current_runtime/successor_admission"
 D=load(s/"constructor_domain.py","constructor_control_original_domain")
 pp=args.consumer/"tools/current_runtime/successor_image16_v1/fe_partition.py";gp=pp.with_name("bounded_guard.py")
 I.bind(pp,D.PARTITION_SHA);I.bind(gp,"573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6")
 G=D.load_partition(pp).load_guard(gp)
 NP=load(s/"probability_domain.py","constructor_control_probability")
 pins=json.loads(I.bind(s/"constructor-domain-pins.json",D.PINS_SHA))
 def funcs(raw,n):
  rows={re.match(rb"fn (\w+)\(",x).group(1).decode():x for x in re.findall(rb"(?m)^fn [^\n]+\n.*?^end\n",raw,re.S)}
  assert len(rows)==n;return rows
 a=funcs(I.bind(args.native/"runtime.hepta","9895a14325a580929cc72416e346b2d9899af3a06f5003c170bc2cce1beb8324"),3965)
 h=funcs(I.bind(args.consumer/"tools/current_runtime/source/runtime.hepta","aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"),800)
 rows=[]
 def check(name,f,reject=False):
  print(json.dumps(dict(control=name,expect_rejection=reject)),flush=True)
  try:
   value=f()
   if reject:raise AssertionError("mutation unexpectedly admitted")
   rows.append(dict(name=name,status="PASS",expected="accept",result_sha256=sha(json.dumps(value,sort_keys=True,default=repr).encode())))
  except BaseException as e:
   if not reject or str(e)=="mutation unexpectedly admitted":raise
   rows.append(dict(name=name,status="PASS",expected="reject",rejection=type(e).__name__+": "+str(e),traceback=traceback.format_exc()))
 def mutate(name,before,after):
  assert a[name].count(before)==1
  changed=dict(a);changed[name]=a[name].replace(before,after,1);return changed
 check("positive-complete-ViewInfo-inverses-and-all-callers",lambda:V.prove(a,h,G))
 check("positive-original-two-linear-geometries",lambda:L.prove(a,h,G))
 revised,proof=B.revised_pins(a,h,pins,G,V)
 check("positive-all-private-dependency-inverses",lambda:proof)
 check("positive-complete-original35-producers-and-AST",lambda:C.prove_sources(NP,I.bind))
 check("positive-whole32function-readonly-and-loop-proof",lambda:RO.prove(a,G,D,revised["geometry"]))
 inert=mutate("dtype_width",b'complex_seven:u64 = const() {"value":7}',b'complex_seven:u64 = const() {"value":0}')
 check("positive-old-F32-earlier-return-makes-tail-tag0-inert",lambda:B.revised_pins(inert,h,pins,G,V))
 tests=[
 ("root-component-branch-selects-old-flag1","to_view_root_retain",b'c5:u64 = const() {"value":5}',b'c5:u64 = const() {"value":1}',lambda x:V.root_retain(x,h,G)),
 ("root-disabled-mode-inverted","to_view_root_retain",b"compare.eq(ng_disabled,ng_one)",b"compare.ne(ng_disabled,ng_one)",lambda x:V.root_retain(x,h,G)),
 ("root-added-success-writes-selected","to_view_root_retain",b"compare.eq(ng_b33,v317)",b"compare.ne(ng_b33,v317)",lambda x:V.root_retain(x,h,G)),
 ("base-node-component-selected-for-old-F32-view","to_view_base_node",b'cs_five:u64 = const() {"value":5}',b'cs_five:u64 = const() {"value":1}',lambda x:V.base_node(x,h,G)),
 ("release-zero-root-selects-stable-path","to_view_base_release",b"compare.gt(ng_root_b10,ng_pre_zero)",b"compare.ge(ng_root_b10,ng_pre_zero)",lambda x:V.base_release(x,h,G)),
 ("caller-old-F32-domain-selects-extra-root-read","ua2019_tensor_row_release",b'nf_four:u64 = const() {"value":4}',b'nf_four:u64 = const() {"value":0}',lambda x:V.release_callers(x,G)),
 ("linear-F32-selects-F64-extension","linear",b'fdfour:u64 = const() {"value":4}',b'fdfour:u64 = const() {"value":0}',lambda x:L.prove(x,h,G)),
 ("complex-width-extension-corrupts-old-Half-width","dtype_width",b'complex_seven:u64 = const() {"value":7}',b'complex_seven:u64 = const() {"value":5}',lambda x:B.revised_pins(x,h,pins,G,V)),
 ("readonly-shape-loop-does-not-progress","ranknmmad3128_shape_equal",b'v33:u64 = const() {"value":1}',b'v33:u64 = const() {"value":0}',lambda x:RO.prove(x,G,D,revised["geometry"])),
 ("original-opcode15-can-set-grad-mode","command",b'gm_code:u64 = const() {"value":60130}',b'gm_code:u64 = const() {"value":15}',lambda x:C.prove_mode(x,G)),
 ]
 for name,fn,before,after,call in tests:
  modified=mutate(fn,before,after)
  check(name,lambda call=call,modified=modified:call(modified),True)
  rows[-1]["function"]=fn;rows[-1]["before"]=before.decode();rows[-1]["after"]=after.decode()
  rows[-1]["original_body_sha256"]=sha(a[fn]);rows[-1]["mutated_body_sha256"]=sha(modified[fn])
 for label,before,after in [
   ("original-MLP-loop-count-changed",b"for _ in range(24):",b"for _ in range(23):"),
   ("original-MLP-registration-changed",b"cross-frame-MLP-autograd-SGD-24-steps",b"cross-frame-MLP-autograd-SGD-23-steps")]:
  def injected(path,expected=None):
   raw=I.bind(path,expected)
   if Path(path).name=="pytorch_session_oracle.py":
    assert raw.count(before)==1;return raw.replace(before,after,1)
   return raw
  check(label,lambda:C.prove_sources(NP,injected),True)
  rows[-1].update(before=before.decode(),after=after.decode(),in_memory_only=True,
    fixed_producer_bytes_were_verified_before_control_injection=True)
 I.recheck()
 report=dict(schema="heptatorch.root64.constructor27.source-controls.v1",status="PASS",controls=rows,
   positive_controls=6,mutation_controls=12,passed=len(rows),inputs=I.records,
   all_inputs_unchanged=True,actual_native_or_Torch_executed=False,old_reference_or_expectations_changed=False)
 assert len(rows)==18
 Q.save(args.output/"report.json",report);print(json.dumps(dict(status="PASS",controls=len(rows),mutations=12,positives=6)))
 return 0
if __name__=="__main__":raise SystemExit(main())
