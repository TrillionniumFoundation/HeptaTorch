#!/usr/bin/env python3
"""Reconstruct the literal matrix; compute no expected numerical results."""
import copy,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def make():
 parent=json.loads((HERE/"basis-e2e-cases.json").read_bytes());cases=[]
 for dtype in (0,4):
  for centered in (False,True):
   for momentum in (0,0.75):
    for maximize in (False,True):
     for reduction in (0,1,2):
      b=next(x for x in parent["cases"] if x["algorithm"]=="Adam" and not x["options"]["amsgrad"] and x["reduction"]==reduction)
      c=copy.deepcopy(b);c["algorithm"]="RMSprop"
      c["name"]=f"weighted-rmsprop-d{dtype}-c{int(centered)}-m{int(bool(momentum))}-x{int(maximize)}-r{reduction}"
      c["default_scalar_dtype"]=dtype;c["scalar_mode"]="wire_f64"
      c["options"]=dict(lr=0.003,alpha=0.9,eps=0.0078125,weight_decay=0.03,momentum=momentum,centered=centered,maximize=maximize)
      c["weight"]=dict(dtype=0,raw_hex="0000803e0000c03f0000403f",requires=0,shape=[3])
      if maximize:c["target"]["raw_hex"]="02000000000000009cffffffffffffff"
      c["expected_snapshot_count"]=40+14*(2+int(centered)+int(bool(momentum)));cases.append(c)
 return dict(schema="heptatorch.weighted-ce-rmsprop3595.e2e-plan.v1",case_count=48,expected_case_count=48,cycles=384,expected_cycle_count=384,expected_snapshot_count=sum(c["expected_snapshot_count"] for c in cases),expected_fresh_backward_graphs=144,expected_defined_updates=240,expected_none_skips=144,expected_zero_gradient_updates=96,original_tensor_fields=parent["original_tensor_fields"],public_tensor_fields=["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","retains_grad","logical_hex"],tolerance=dict(absolute=1e-6,relative=1e-5,signed_zero_exact=True,nan_equal=False),f64_step_and_i64_words_exact=True,cases=cases,whole_pytorch_rewrite_complete=False)
if __name__=="__main__":print(json.dumps(make(),sort_keys=True,indent=2))
