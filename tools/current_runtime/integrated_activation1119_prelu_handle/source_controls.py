#!/usr/bin/env python3
"""Reject corrupted complete sources for the native public PReLU weight conversion."""
import argparse,importlib.util,json,lzma,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec);sys.modules[name]=value
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),value.__dict__);return value
def local_variants(p,parent,candidate):
 rows=p.bodies(candidate);original=p.bodies(parent);name="nan_to_num_previous_parameterized_unary";body=rows[name]
 p.need(body==p.forward_bodies()[name],"entire corrected PReLU dispatcher inside the actual candidate")
 def damaged(before,after):return p.once(candidate,body,p.once(body,before,after))
 variants=[
 ("truncated-source",candidate[:-1]),
 ("extra-source-byte",candidate+b"\n"),
 ("wrong-envelope",p.once(candidate,b"heptatorch_runtime\n",b"wrong_runtime\n")),
 ("restore-public-handle-as-internal-node",p.once(candidate,body,original[name])),
 ("skip-public-tensor-validation",damaged(b'  weight:u64 = call(sd,raw_weight) {"function":"public_node"}\n',b'  weight:u64 = const() {"value":1}\n')),
 ("wrong-weight-record-offset",damaged(b'weight_offset:u64 = const() {"value":24}',b'weight_offset:u64 = const() {"value":32}')),
 ("reuse-input-as-weight",damaged(b"call(sd,xd,weight)",b"call(sd,xd,xd)")),
 ("pass-unconverted-weight",damaged(b"call(sd,xd,weight)",b"call(sd,xd,raw_weight)")),
 ("swap-input-weight",damaged(b"call(sd,xd,weight)",b"call(sd,weight,xd)")),
 ("wrong-opcode",damaged(b'code:u64 = const() {"value":65556}',b'code:u64 = const() {"value":65555}')),
 ("reverse-opcode",damaged(b"selected:bool = compare.eq(operation,code)",b"selected:bool = compare.ne(operation,code)")),
 ("refresh-history-in-handle-conversion",damaged(b'{"function":"public_node"}',b'{"function":"to_view_public"}')),
 ("treat-handle-as-private-node-again",damaged(b'{"function":"public_node"}',b'{"function":"valid_f32"}')),
 ("move-weight-dtype-before-input-dtype",damaged(b'{"function":"public_node"}',b'{"function":"public_f32"}')),
 ("bypass-original-dispatch-chain",damaged(b'{"function":"prelu_previous_parameterized_unary"}',b'{"function":"glu_previous_parameterized_unary"}')),
 ("wrong-read-position",damaged(b"call(rd,weight_at)",b"call(rd,ad)")),
 ("wrong-read-operation",damaged(b'{"function":"getr"}',b'{"function":"getw"}')),
 ("delete-complete-dispatcher",p.once(candidate,body,b"")),
 ("duplicate-complete-dispatcher",candidate+body),
 ]
 p.need(len(variants)==len({name for name,raw in variants}) and len({raw for name,raw in variants})==len(variants),"distinct complete physical negative sources")
 return variants
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("--parent-source",type=Path,required=True);ap.add_argument("--output",type=Path,required=True)
 args=ap.parse_args()
 if not(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize):raise ValueError("isolated source-only CPython3.12")
 p=load(HERE/"project.py","prelu_handle_actual_production_controls")
 watched=p.verify_inputs();parent=p.read(args.parent_source.resolve(strict=True),p.PARENT)
 candidate=p.apply_extension(parent);proof=p.verify_parent(parent,candidate);results=[]
 target=args.output.resolve();target.parent.mkdir(parents=True,exist_ok=True)
 mutants=target.with_name(target.stem+"-mutants");mutants.mkdir(exist_ok=False)
 for name,damaged in local_variants(p,parent,candidate):
  p.need(damaged!=candidate,"actual complete corrupted source")
  packed=lzma.compress(damaged);path=mutants/(name+".hepta.xz")
  with path.open("xb") as f:f.write(packed)
  p.need(lzma.decompress(path.read_bytes())==damaged,"all complete damaged bytes preserved")
  refused=0
  for reader in (lambda:p.recover_parent(damaged),lambda:p.verify_parent(parent,damaged)):
   try:reader()
   except (ValueError,KeyError):refused+=1
   else:raise AssertionError("production source reader admitted "+name)
  results.append(dict(name=name,sha256=p.sha(damaged),bytes=len(damaged),packed_sha256=p.sha(packed),rejected_by_production_readers=refused))
 p.need(all(r["rejected_by_production_readers"]==2 for r in results),"every negative rejected by both actual readers")
 p.need(all(p.read(path)==raw for path,raw in watched.items()),"all complete owned and inherited inputs unchanged")
 report=dict(schema="heptatorch.integrated1119-prelu-handle.source-controls.v1",status="PASS_SOURCE_CONTROLS_ONLY",
  source_sha256=p.sha(candidate),functions=p.FUNCTIONS,source_proof=proof,corrupted_candidates=len(results),
  production_refusals=2*len(results),controls=results,all_inputs_unchanged=True,
  all_original_numerical_layout_autograd_bodies_unchanged=True,inherited_controls_executed_here=False,
  native_runtime_executed=False,Torch_executed=False,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 with target.open("x") as f:json.dump(report,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
 print(json.dumps({k:report[k] for k in ("status","source_sha256","functions","corrupted_candidates","production_refusals")},sort_keys=True),flush=True)
if __name__=="__main__":main()
