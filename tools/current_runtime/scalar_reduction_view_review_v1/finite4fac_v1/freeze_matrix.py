"""Independent exact-rational scalar reduction/view lifecycle expectations."""
from fractions import Fraction
import json
from pathlib import Path
def encode(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
cases=[]
variants=[
 dict(suffix="unsqueeze-repeat-retain",values=[1,2,4],transforms=[dict(op="unsqueeze",dim=0)],shape=[1],strides=[1],seed=[6],repeats=2,release_parent=False,release_intermediates=False,retain_reduce=True),
 dict(suffix="reshape-release-parent",values=[-2,1,6,10,20],transforms=[dict(op="reshape",shape=[1,1])],shape=[1,1],strides=[1,1],seed=[10],repeats=1,release_parent=True,release_intermediates=False,retain_reduce=False),
 dict(suffix="overlap-single-element",values=[1,4,7],transforms=[dict(op="as_strided",shape=[2,2],stride=[0,0],offset=0)],shape=[2,2],strides=[0,0],seed=[1,2,3,6],repeats=1,release_parent=False,release_intermediates=False,retain_reduce=True),
 dict(suffix="three-unsqueezes-release-chain",values=[1,2,3,4,5],transforms=[dict(op="unsqueeze",dim=0),dict(op="unsqueeze",dim=-1),dict(op="unsqueeze",dim=0)],shape=[1,1,1],strides=[1,1,1],seed=[5],repeats=1,release_parent=True,release_intermediates=True,retain_reduce=False)
]
for operation in ("sum","mean"):
 for variant in variants:
  row=dict(variant);row["name"]=operation+"-"+row.pop("suffix");row["operation"]=operation
  count=len(row["values"]);denominator=count if operation=="mean" else 1
  forward=Fraction(sum(row["values"]),denominator);incoming=sum(map(Fraction,row["seed"]))
  row["expected_reduction"]=[str(forward)]
  row["expected_view"]=[str(forward)]*len(row["seed"])
  row["steps"]=[]
  for repeat in range(1,row["repeats"]+1):
   row["steps"].append(dict(retain_graph=repeat<row["repeats"],
       expected_input_gradient=[str(incoming*repeat/denominator)]*count,
       expected_output_gradient=[str(Fraction(x)*repeat) for x in row["seed"]],
       expected_reduction_gradient=[str(incoming*repeat)] if row["retain_reduce"] else None))
  cases.append(row)
result=dict(schema="heptatorch.f64.scalar-reduction-view.rational-matrix.v1",
 reference="Independent sums, mean division and view pullback multiplicities; not actual Torch",
 torch_executed=False,frozen_before_native_execution=True,cases=cases)
(Path(__file__).resolve().parent/"matrix.json").write_bytes(encode(result))
