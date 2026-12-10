#!/usr/bin/env python3
"""Frozen GLU/PReLU/NanToNum cross-operation fixtures; no native execution."""
import copy
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import struct
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
ORIGINAL=ROOT/"tools/current_runtime/integrated_activation1052_mixed/cases.py"
ORIGINAL_SHA="6e137579a62f8ed40f0a8a9f08c0a908f308d2fa0bf9ca085469d07f09f64aed"
ORIGINAL_GATE_SHA="d8a790c9acc21f54a9eb2a9cd77e6e51357a838047b348b5d19284277fed4d7e"
MASK=(1<<64)-1
OPERATION_INPUTS={
 "mish":("mish_f32/source-contract.json","8b9c218d9742bf5cda90c901d5f2aa80518a300c4c18956a905c06e551313b1b",65553,74),
 "selu":("selu_f32/source-contract.json","ccc440db542394c5bb24adca414da9cc294217af86cfed7e02e846ddc4f6390c",65555,76),
 "glu":("glu_f32/source-contract.json","08dd78f8e49c495ec0e3a6860dbf0f28e59f6c1ded91a637ea7cefbae2c3cb4b",65554,75),
 "prelu":("prelu_f32/source-contract.json","6b5c39592db95d271687f9d66faeaff08f0e717b38b9de636c873feb1f726d6d",65556,77),
 "nan_to_num":("nan_to_num_f32_v4/source-contract.json","83c1ebd8e8d01f1b308472a1716c45c059b0b637f50839f88aaec320d058c796",65557,78),
}
NEW=("glu","prelu","nan_to_num")
FAMILIES=dict(matrix=624,mutation=1392,release=810,rollback=1188)
TOTAL=4014
SUCCESSFUL_BACKWARDS=5826
def need(value,message):
 if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def data(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,pin=None):
 path=Path(path);a=path.lstat()
 need(path.is_file() and not path.is_symlink() and a.st_nlink==1,"regular single-link fixture input")
 raw=path.read_bytes();b=path.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)
 need(key(a)==key(b) and len(raw)==a.st_size and (pin is None or sha(raw)==pin),"complete stable fixture source")
 return raw
_original=read(ORIGINAL,ORIGINAL_SHA)
_spec=importlib.util.spec_from_file_location("cross1119_frozen_original_fixtures",ORIGINAL)
BASE=importlib.util.module_from_spec(_spec);sys.modules[_spec.name]=BASE
exec(compile(_original,str(ORIGINAL),"exec",dont_inherit=True,optimize=0),BASE.__dict__)
OPS=copy.deepcopy(BASE.OPS)
OPS.update(mish=dict(wire=65553,graph=74,arguments=[]),selu=dict(wire=65555,graph=76,arguments=[]),
 glu_last=dict(wire=65554,graph=75,arguments=[MASK]),glu_channel=dict(wire=65554,graph=75,arguments=[1]),
 prelu=dict(wire=65556,graph=77,arguments=[]))
OPS["nan_to_num"]=dict(wire=65557,graph=78,arguments=[0,0,0,0,0])
OPS["nan_to_num_custom"]=dict(wire=65557,graph=78,
 arguments=[BASE.f64_bits(.125),BASE.f64_bits(2.),BASE.f64_bits(-4.),7,0])
OPS["nan_to_num_nonfinite"]=dict(wire=65557,graph=78,
 arguments=[1<<63,BASE.f64_bits(float("inf")),BASE.f64_bits(float("-inf")),7,0])
OLD=tuple(BASE.OPS)+("mish","selu")
SPECIAL_SEEDS=(0,0x80000000,0x3f800000,0xbf800000,0x7f800000,0xff800000,0x7fc01234,1,0x80000001)
WEIGHT_WORDS=tuple(struct.unpack("<I",struct.pack("<f",x))[0] for x in (.25,-.5,1.5,-1.,2.,0.))
GEOMETRIES=(
 dict(name="dense-singleton",shape=[2,1,6],strides=[1,100,2],seed_strides=[1,100,2],offset=0,seed_offset=0,
      weight_stride=3,weight_offset=1,axis=-1,nan_mode="nan_to_num",direct=False,shared_weight=False,phase=0),
 dict(name="transposed-channel",shape=[2,3,4],strides=[1,8,2],seed_strides=[1,8,2],offset=0,seed_offset=1,
      weight_stride=2,weight_offset=1,axis=-1,nan_mode="nan_to_num_custom",direct=False,shared_weight=False,phase=5),
 dict(name="direct-special18",shape=[18],strides=[1],seed_strides=[1],offset=0,seed_offset=0,
      weight_stride=1,weight_offset=0,axis=-1,nan_mode="nan_to_num_nonfinite",direct=True,shared_weight=False,phase=0),
 dict(name="gapped-offset",shape=[3,4],strides=[11,2],seed_strides=[1,3],offset=1,seed_offset=1,
      weight_stride=2,weight_offset=1,axis=-1,nan_mode="nan_to_num_custom",direct=False,shared_weight=False,phase=2),
 dict(name="overlap-zero-stride",shape=[4,6],strides=[0,1],seed_strides=[0,1],offset=2,seed_offset=1,
      weight_stride=0,weight_offset=1,axis=-1,nan_mode="nan_to_num_nonfinite",direct=False,shared_weight=False,phase=10),
 dict(name="channels-last",shape=[2,3,2,4],strides=[24,1,12,3],seed_strides=[24,8,4,1],offset=0,seed_offset=0,
      weight_stride=1,weight_offset=0,axis=-1,nan_mode="nan_to_num_custom",direct=False,shared_weight=False,phase=0),
 dict(name="empty",shape=[2,3,0],strides=[1,2,6],seed_strides=[1,2,6],offset=1,seed_offset=1,
      weight_stride=2,weight_offset=1,axis=-1,nan_mode="nan_to_num",direct=False,shared_weight=False,phase=0),
 dict(name="split-channel-shared-input-weight",shape=[2,6,4],strides=[24,4,1],seed_strides=[1,8,2],offset=0,seed_offset=1,
      weight_stride=1,weight_offset=1,axis=1,nan_mode="nan_to_num_nonfinite",direct=False,shared_weight=True,phase=0),
)
def verify_inputs(include_policy=True):
 result={ORIGINAL:read(ORIGINAL,ORIGINAL_SHA)}
 for name,(relative,pin,wire,graph) in OPERATION_INPUTS.items():
  path=ROOT/"tools/current_runtime"/relative;raw=read(path,pin);own=json.loads(raw)
  need(own["operation"]==dict(command=3,wire=wire,graph=graph),"exact declared operation ABI: "+name)
  result[path]=raw
 if include_policy:result[HERE/"reference-policy.json"]=read(HERE/"reference-policy.json")
 return result
def step(name,operation,*inputs):return dict(name=name,operation=operation,inputs=list(inputs))
def graph(name,steps):
 return dict(name=name,steps=steps,output=steps[-1]["name"],middle=steps[0]["name"],
  first_activation=steps[0]["operation"])
def chain(operations):
 steps=[];previous="input"
 for i,op in enumerate(operations):
  name="n%d"%i;inputs=[previous]+(["weight"] if op=="prelu" else [])
  steps.append(step(name,op,*inputs));previous=name
 return graph("chain-"+"-".join(operations),steps)
def graphs():
 rows=[chain((a,b)) for a in NEW for b in OLD]+[chain((b,a)) for a in NEW for b in OLD]
 rows += [chain((a,b)) for a in NEW for b in NEW if a!=b]
 rows += [chain(order) for order in itertools.permutations(NEW)]
 for combine in ("add","mul"):
  rows.extend([
   graph("shared-silu-prelu-nan-"+combine,[step("n0","silu","input"),step("n1","prelu","n0","weight"),
    step("n2","nan_to_num","n0"),step("n3",combine,"n1","n2")]),
   graph("shared-silu-shared-weight-two-prelu-"+combine,[step("n0","silu","input"),step("n1","prelu","n0","weight"),
    step("n2","prelu","n0","weight"),step("n3",combine,"n1","n2")]),
   graph("prelu-prefix-two-glu-"+combine,[step("n0","prelu","input","weight"),step("n1","glu","n0"),
    step("n2","nan_to_num","n0"),step("n3","glu","n2"),step("n4",combine,"n1","n3")]),
   graph("glu-prefix-shared-weight-two-prelu-"+combine,[step("n0","glu","input"),step("n1","prelu","n0","weight"),
    step("n2","nan_to_num","n0"),step("n3","prelu","n2","weight"),step("n4",combine,"n1","n3")]),
   graph("glu-prefix-nan-softsign-"+combine,[step("n0","glu","input"),step("n1","nan_to_num","n0"),
    step("n2","softsign","n0"),step("n3",combine,"n1","n2")]),
   graph("nan-prefix-shared-weight-two-prelu-"+combine,[step("n0","nan_to_num","input"),step("n1","prelu","n0","weight"),
    step("n2","prelu","n0","weight"),step("n3",combine,"n1","n2")])])
 for op in NEW:
  for combine in ("add","mul"):
   rows.append(graph("duplicate-edge-"+op+"-"+combine,
    [step("n0",op,"input",*(["weight"] if op=="prelu" else [])),step("n1",combine,"n0","n0")]))
 need(len(rows)==78 and len({r["name"] for r in rows})==78,"all78 distinct declared graph topologies")
 need(sum(any(s["operation"]=="prelu" for s in r["steps"]) for r in rows)==38,"all38 two-input topologies")
 need(sum(any(s["operation"]=="nan_to_num" for s in r["steps"]) for r in rows)==38,"all38 mask-gradient topologies")
 return rows
def make_fixture(topology,geometry):
 g=copy.deepcopy(topology);source=geometry;shape=list(source["shape"]);shapes={"input":shape}
 channels=None
 for node in g["steps"]:
  op=node["operation"];operands=[shapes[n] for n in node["inputs"] if n!="weight"]
  need(operands and all(x==operands[0] for x in operands),"binary operands have the same actual logical shape")
  out=list(operands[0])
  if op=="glu":
   axis=source["axis"];axis=axis+len(out) if axis<0 else axis
   need(0<=axis<len(out) and out[axis]%2==0,"declared even normalized GLU split")
   out[axis]//=2;node["operation"]="glu_channel" if source["axis"]==1 else "glu_last"
  elif op=="prelu":
   count=operands[0][1] if len(operands[0])>=2 else 1
   if channels is None:channels=count
   need(channels==count,"every shared PReLU weight has the same declared channel extent")
  elif op=="nan_to_num":node["operation"]=source["nan_mode"]
  need(node["operation"] in OPS or node["operation"] in ("add","mul"),"declared native operation selector")
  shapes[node["name"]]=out
 size=math.prod(shape) if source["direct"] else BASE.extent(shape,source["strides"],source["offset"])
 seed_shape=shapes[g["output"]];seed_size=BASE.extent(seed_shape,source["seed_strides"],source["seed_offset"])
 root_hex=b"".join(struct.pack("<I",BASE.WORDS[(i+source["phase"])%len(BASE.WORDS)]) for i in range(size)).hex()
 special=source["name"] in ("direct-special18","split-channel-shared-input-weight")
 seed_hex=b"".join(struct.pack("<I",SPECIAL_SEEDS[i%len(SPECIAL_SEEDS)]) if special else
  struct.pack("<f",BASE.SEEDS[i%len(BASE.SEEDS)]) for i in range(seed_size)).hex()
 geom=dict(name=source["name"],shape=shape,input_strides=source["strides"],input_offset=source["offset"],
  seed_shape=seed_shape,seed_strides=source["seed_strides"],seed_offset=source["seed_offset"],
  direct_leaf=source["direct"],root_shape=shape if source["direct"] else [size],
  root_hex=root_hex,seed_root_hex=seed_hex,all_node_shapes=shapes)
 result=dict(graph=g,geometry=geom)
 if channels is not None:
  stride=source["weight_stride"];offset=source["weight_offset"]
  extent=BASE.extent([channels],[stride],offset)
  shared=source["shared_weight"]
  need(not shared or extent<=size,"shared input/weight Storage is within the original allocation")
  raw=root_hex if shared else b"".join(struct.pack("<I",WEIGHT_WORDS[i%len(WEIGHT_WORDS)]) for i in range(extent)).hex()
  result["weight"]=dict(shape=[channels],strides=[stride],offset=offset,
   root_shape=geom["root_shape"] if shared else [extent],root_hex=raw,
   alias_input_root=shared,requires_grad=True)
 return result
def raw_cases():
 rows=[]
 def append(family,g,geom,**extra):
  row=dict(index=len(rows),family=family,**make_fixture(g,geom),**extra)
  rows.append(json.loads(json.dumps(row,sort_keys=True,allow_nan=False)))
 topologies=graphs()
 for g in topologies:
  for geom in GEOMETRIES:append("matrix",g,geom,backward_rounds=2,hold_first_gradient_aliases=True)
 for g in topologies:
  weighted=any(s["operation"]=="prelu" for s in g["steps"])
  geoms=[GEOMETRIES[i] for i in (0,1,6)]+([GEOMETRIES[7]] if weighted else [])
  for geom in geoms:
   for target in ("root","input","middle","output")+(("weight_root","weight") if weighted else ()):
    append("mutation",g,geom,mutation_target=target,backward_rounds=1,
     refusal_policy="fixed-by-complete-pre-native-real-Torch-observation")
 for g in topologies:
  weighted=any(s["operation"]=="prelu" for s in g["steps"])
  geoms=[GEOMETRIES[i] for i in (0,6)]+([GEOMETRIES[7]] if weighted else [])
  modes=("intermediates","root","root-and-intermediates")+(("weights","root-weights-intermediates") if weighted else ())
  for geom in geoms:
   for mode in modes:append("release",g,geom,release_mode=mode,backward_rounds=1)
 for g in topologies:
  weighted=any(s["operation"]=="prelu" for s in g["steps"])
  has_nan=any(s["operation"]=="nan_to_num" for s in g["steps"])
  geoms=[GEOMETRIES[i] for i in (0,6)]+([GEOMETRIES[7]] if weighted else [])
  modes=("allocations-then-error","mutation-then-error")+(("weight-mutation-then-error",) if weighted else ())+(("nan-mask-after-mutation",) if has_nan else ())
  for geom in geoms:
   for mode in modes:
    for at in (0,1):
     append("rollback",g,geom,rollback_mode=mode,rollback_at_backward_round=at,
      rollback_status=7 if mode=="nan-mask-after-mutation" else 1,backward_rounds=2,hold_first_gradient_aliases=True)
 need(len(rows)==TOTAL and {k:sum(r["family"]==k for r in rows) for k in FAMILIES}==FAMILIES,
  "all frozen matrix/mutation/release/rollback denominators")
 need(sum(r["backward_rounds"] for r in rows)==SUCCESSFUL_BACKWARDS,"all successful rounds including fresh recovery of saved refusals")
 need(all(r["index"]==i for i,r in enumerate(rows)),"unique full ordered case corpus")
 return rows
def cases():
 rows=raw_cases();raw=read(HERE/"reference-policy.json");policy=json.loads(raw)
 need(set(policy)=={"schema","raw_cases_sha256","mutation_cases","decisions","reference_report_sha256","reference_source_contract_sha256"},
  "all and only declared frozen real-reference policy fields")
 need(policy["schema"]=="heptatorch.cross1119-mixed.actual-saved-policy.v1"
  and policy["raw_cases_sha256"]==sha(data(rows)) and policy["mutation_cases"]==FAMILIES["mutation"],
  "one complete pre-native real-reference policy for these exact fixture bytes")
 mutations=[r for r in rows if r["family"]=="mutation"]
 need(len(policy["decisions"])==len(mutations),"all real-reference decisions")
 for row,decision in zip(mutations,policy["decisions"]):
  need(set(decision)=={"index","mutation_target","expected_backward_refusal"}
   and decision["index"]==row["index"] and decision["mutation_target"]==row["mutation_target"]
   and type(decision["expected_backward_refusal"]) is bool,"ordered exact mutation decision")
  row["expected_backward_refusal"]=decision["expected_backward_refusal"]
 return rows
def contract():
 verify_inputs()
 rows=cases();refusals=sum(row.get("expected_backward_refusal",False) for row in rows)
 need(all(OPS[name]==BASE.OPS[name] for name in BASE.OPS),"all six original operation ABI and scalar words unchanged")
 return dict(schema="heptatorch.cross1119-mixed.oracle-contract.v1",cases=TOTAL,families=FAMILIES,
  matrix_graphs=78,matrix_geometries=8,operators=OPS,new_core_operators=list(NEW),
  original_cases_sha256=ORIGINAL_SHA,original_gate_sha256=ORIGINAL_GATE_SHA,
  generated_cases_sha256=sha(data(rows)),raw_cases_sha256=sha(data(raw_cases())),
  frozen_reference_policy_sha256=sha(read(HERE/"reference-policy.json")),
  expected_successful_backwards=SUCCESSFUL_BACKWARDS,expected_saved_refusals=refusals,
  expected_backward_attempts=SUCCESSFUL_BACKWARDS+refusals,
  input_and_weight_both_differentiable=True,shared_input_weight_Storage_and_same_leaf_root_cases=True,
  shared_weight_across_two_PReLU_branches=True,first_gradient_aliases_retained_across_second_backward=True,
  before_and_after_first_backward_packet_rollbacks=True,
  comparison=BASE.contract()["comparison"],candidate_native_binding_supplied_separately=True,
  higher_order_AD_claimed=False,all_dtypes_claimed=False,full_pytorch_rewrite_complete=False,
  native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
if __name__=="__main__":
 print(json.dumps(dict(raw_cases=len(raw_cases()),raw_cases_sha256=sha(data(raw_cases())),families=FAMILIES,
  native_executed=False,Torch_executed=False),sort_keys=True,indent=2))
