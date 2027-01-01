#!/usr/bin/env python3
"""Fixed public Tensor/Tensor where boundary population; not Python Scalar ABI."""
import hashlib,json,random,struct
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def make(dtype,shape,values,strides=None,offset=0,raw=False):
 width={0:4,1:1,2:8,4:8,5:2,6:2}[dtype]
 if strides is None:
  strides=[];stride=1
  for d in reversed(shape):strides.insert(0,stride);stride*=max(d,1)
 if raw: data=b"".join(int(v).to_bytes(width,"little") for v in values)
 elif dtype in (0,4):data=struct.pack("<"+("f" if dtype==0 else "d")*len(values),*values)
 elif dtype==2:data=struct.pack("<"+"q"*len(values),*values)
 else:data=b"".join(int(v).to_bytes(width,"little") for v in values)
 assert len(shape)==len(strides)
 return {"dtype":dtype,"shape":shape,"strides":strides,"storage_offset":offset,"storage_hex":data.hex(),"storage_elements":len(values)}
def row(name,condition,left,right,category="new_success",old_status=2,new_status=0):
 return {"name":name,"category":category,"condition":condition,"left":left,"right":right,"expected_old_status":old_status,"expected_new_status":new_status,"public_opcode":200,"Python_scalar_operands":False}
c=make(1,[2],[1,0]);f=make(0,[2],[1.25,2.5]);d=make(4,[],[3.75])
cases=[
 row("float_vector_double_scalar_right",c,f,d),
 row("double_scalar_left_float_vector",c,d,f),
 row("broadcast_condition_and_float",make(1,[2,1],[1,0]),make(0,[1,2],[1.25,2.5]),d),
 row("transpose_float_and_condition",make(1,[2,2],[1,0,0,1],[1,2]),d,make(0,[2,2],[1.25,2.5,5.,-7.],[1,2])),
 row("empty_float_double_scalar",make(1,[0,3],[]),make(0,[0,3],[]),d),
 row("rank5_float_scalar",make(1,[1,1,1,1,2],[1,0]),d,make(0,[1,1,1,1,2],[1.25,2.5])),
 row("nondense_float_offset",c,make(0,[2],[99.,1.25,88.,2.5],[2],1),d),
 row("broadcast_zero_stride_float",make(1,[2,2],[1,0,0,1]),make(0,[2,2],[1.25,2.5],[0,1]),d),
 row("large_unused_singleton_stride",make(1,[1,2],[1,0]),make(0,[1,2],[1.25,2.5],[(1<<63)-1,1]),d),
 row("negative_zero_scalar",c,make(4,[],[1<<63],raw=True),make(0,[2],[0x80000000,0],raw=True)),
 row("double_scalar_overflow",c,make(4,[],[-1e300]),f),
 row("double_scalar_signaling_nan",c,make(4,[],[0x7ff0000000000042],raw=True),make(0,[2],[0x7fc54321,0x80000000],raw=True)),
 row("both_zero_dim_float_double",make(1,[],[1]),make(0,[],[1.25]),d,"retained_success",0,0),
 row("float_scalar_double_vector",c,make(0,[],[1.25]),make(4,[2],[3.75,7.5]),"retained_success",0,0),
 row("double_vector_float_scalar",c,make(4,[2],[3.75,7.5]),make(0,[],[1.25]),"retained_success",0,0),
 row("both_nonzero_dim_float_double",c,f,make(4,[1],[3.75]),"retained_success",0,0),
 row("same_float_tensor",c,f,make(0,[1],[3.75]),"retained_success",0,0),
 row("i64_float_tensor",c,make(2,[2],[-3,7]),f,"retained_success",0,0),
 row("mixed_bool_float_remains_refused",c,make(1,[2],[1,0]),f,"retained_refusal",2,2),
 row("mixed_half_float_remains_refused",c,make(5,[2],[0x3c00,0x4000],raw=True),f,"retained_refusal",2,2),
 row("incompatible_broadcast_still_error",make(1,[3],[1,0,1]),f,d,"new_domain_shape_refusal",2,2),
 row("nonbool_condition_still_error",make(0,[2],[1.,0.]),f,d,"retained_refusal",7,7),
]
for i,r in enumerate(cases):r["index"]=i
edge=[0,1,(1<<63), (1<<63)|1,0x3ff0000010000000,0x3ff0000010000001,0x3ff000000fffffff,0x3ff0000030000000,0x3690000000000000,0x36a0000000000000,0x380fffffe0000000,0x3810000000000000,0x47efffffe0000000,0x47effffff0000000,0x47f0000000000000,0x7ff0000000000000,0xfff0000000000000,0x7ff0000000000042,0xfff0000000000042,0x7ff8000000000042,0xfff8000000000042,0x7fffffffffffffff,0xffffffffffffffff]
edge += [x^(1<<63) for x in edge[:15]]
rng=random.Random(2000151913);cast_words=edge+[rng.getrandbits(64) for _ in range(256-len(edge))]
assert len(cast_words)==256
document={"schema":"heptatorch.where-scalar-promotion-fixed-population.v1","baseline_runtime_sha256":"6e6f5e92532f2b72526d09a9d60b9f11d1323ba1d2bb311ebe482f14aa40defd","candidate_runtime_sha256":"0151913fa733f93d2b6c40aaa20d94d6e96d6b8fb4e784ca71875151b04665c0","case_count":len(cases),"cases":cases,"cast_source_words_hex":[f"{x:016x}" for x in cast_words],"cast_population":256,"controls":["version_not_one","action_not_one","reserved6_nonzero","reserved7_nonzero","unknown_condition_handle","unknown_left_handle","unknown_right_handle","truncated_record_56","left_signed_stride","left_invalid_dtype3","left_requires_grad_public202","left_corrupt_operation_kind","truncated_state_before_descriptor"],"source_VM_per_case_plan":{"maximum_steps_per_VM":20000000,"RLIMIT_CPU_seconds":90,"alarm_seconds":120,"RLIMIT_AS_bytes":2147483648,"nice":19,"outer_timeout_seconds":150,"aggregate_cgroup_qualification":False},"scope":"Tensor condition / Tensor self / Tensor other only; no Python Scalar overload, AD, native, complete SOURCE, Core or full schema claim"}
raw=(json.dumps(document,sort_keys=True,indent=2)+"\n").encode()
p=ROOT/"controls/FIXED_CASES.json";p.write_bytes(raw)
print(json.dumps({"path":str(p),"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"cases":len(cases),"cast_words":len(cast_words)}))
