#!/usr/bin/env python3
"""Create fixed raw input fixtures, never numerical expected outputs."""
import json,struct
from pathlib import Path
def f32(values):return b"".join(struct.pack("<f",v) for v in values).hex()
def words(values,width):return b"".join(int(v).to_bytes(width,"little",signed=False) for v in values).hex()
def i64(values):return b"".join((int(v)&((1<<64)-1)).to_bytes(8,"little") for v in values).hex()
def input_spec(shape,raw,dtype=0,requires=1,**extra):
    return dict(shape=shape,raw_hex=raw,dtype=dtype,requires=requires,**extra)
def finite(n):return [((i*7)%19-9)*0.125 for i in range(n)]
fixtures={}
def add(name,shape,values,targets,ignore=-100,raw=False,**extra):
    x=input_spec(shape,words(values,4) if raw else f32(values),**extra)
    t=input_spec([] if len(shape)==1 else [shape[0]],i64(targets),dtype=2,requires=0)
    fixtures[name]=dict(input=x,target=t,ignore_index=str(ignore))
add("u_c1",[1],[0.0],[0])
add("u_c3",[3],[-1.25,0.5,2.0],[1])
add("u_signed_zero4",[4],[0,0x80000000,0,0x80000000],[1],raw=True)
add("u_unselected_nan3",[3],[0x3f400000,0x7fc00001,0xffc01234],[0],raw=True)
add("u_selected_nan3",[3],[0xbf000000,0x7fc00001,0x3f800000],[1],raw=True)
add("u_unselected_inf3",[3],[0x3f800000,0x7f800000,0xff800000],[0],raw=True)
add("u_ignore_default",[3],[-1.0,0.0,1.0],[-100])
add("u_ignore_min",[3],[-1.0,0.0,1.0],[-(1<<63)],ignore=-(1<<63))
add("u_ignore_max",[3],[-1.0,0.0,1.0],[(1<<63)-1],ignore=(1<<63)-1)
add("b_empty",[0,3],[],[])
add("b_single",[1,1],[0.0],[0])
add("b_one",[1,3],[-2.0,0.0,2.0],[2])
add("b_finite",[3,4],finite(12),[0,3,1])
add("b_mixed_ignore",[3,4],finite(12),[0,-100,2])
add("b_all_ignore",[3,4],finite(12),[-100]*3)
for n in (17,257,4097):add("b_cascade_"+str(n),[n,3],finite(n*3),[(-100 if i%11==7 else (i*2)%3) for i in range(n)])
add("b_transpose",[3,4],finite(12),[0,3,1],strides=[1,3],offset=0,storage_count=12)
add("b_target_view",[3,4],finite(12),[0,3,2])
fixtures["b_target_view"]["target"]=input_spec([3],i64([99,0,99,3,99,2,99]),dtype=2,requires=0,strides=[2],offset=1,storage_count=7)
add("b_input_holes",[3,4],finite(29),[0,3,1],strides=[10,2],offset=1,storage_count=29)
add("b_nan_ignored",[3,4],[0x7fc00001]*4+[0,0x3f800000,0xbf800000,0x40000000]+[0x3f000000,0x7fc00123,0,0x3f800000],[-100,2,0],raw=True)
add("b_inf",[3,4],[0x7f800000,0,0xbf800000,0x40000000,0xff800000,0,0x3f800000,0x40000000,0,0x7f800000,0xff800000,0x3f800000],[0,0,3],raw=True)
for c in (9,17):add("b_lanes_"+str(c),[2,c],finite(2*c),[0,c-1])
assert len(fixtures)==25
cases=[]
def case(name,fixture,kernel,reduction,seed_mode="pattern",grad_mode="none",lifecycle="ordinary",entry="extended"):
    spec=fixtures[fixture];shape=spec["input"]["shape"];outshape=([shape[0]] if len(shape)==2 and reduction==0 else [])
    count=outshape[0] if outshape else 1
    if seed_mode=="positive_zero":raw=words([0]*count,4)
    elif seed_mode=="negative_zero":raw=words([0x80000000]*count,4)
    else:raw=f32([[1.0,-0.5,0.25,-1.25][i%4] for i in range(count)])
    cases.append(dict(name=name,fixture=fixture,kernel=kernel,reduction=reduction,
        entry=entry,seed=input_spec(outshape,raw,requires=0),grad_mode=grad_mode,lifecycle=lifecycle,
        cycles=2,expect_forward_error=False,expect_backward_error=(lifecycle=="mutate_target" or (lifecycle=="mutate_input" and kernel=="nll"))))
for name in fixtures:
    for kernel in ("nll","ce"):
        for reduction in (0,1,2):case(name+"_"+kernel+"_r"+str(reduction),name,kernel,reduction)
for kernel in ("nll","ce"):
    for reduction in (0,1,2):
        for seed in ("positive_zero","negative_zero"):
            for grad in ("none","prezero","clear_after_first"):
                case("signed_seed_"+kernel+"_r"+str(reduction)+"_"+seed+"_"+grad,"u_c3",kernel,reduction,seed_mode=seed,grad_mode=grad)
for kernel in ("nll","ce"):
    for life in ("release_target","mutate_target","mutate_input"):
        case("saved_"+kernel+"_"+life,"b_finite",kernel,1,lifecycle=life)
case("default_class27","b_finite","ce",1,entry="default27")
assert len(cases)==193 and len({x["name"] for x in cases})==193
add("prob_u",[3],[-1.25,0.5,2.0],[0])
fixtures["prob_u"]["target"]=input_spec([3],f32([0.25,0.5,0.25]),requires=0)
add("prob_b",[3,4],finite(12),[0,0,0])
fixtures["prob_b"]["target"]=input_spec([3,4],f32([0.25]*12),requires=0)
for name in ("prob_u","prob_b"):case("legacy_"+name,name,"ce",1,entry="default27")
for name,shape,targets in (("bad_u_upper",[3],[3]),("bad_u_negative",[3],[-1]),("bad_b_upper",[3,4],[0,4,1]),("bad_b_negative",[3,4],[0,-1,1])):
    add(name,shape,finite(3 if len(shape)==1 else 12),targets)
    for kernel in ("nll","ce"):
        case(name+"_"+kernel,name,kernel,1)
        cases[-1].update(expect_forward_error=True,cycles=0)
assert len(cases)==203 and len({x["name"] for x in cases})==203
rejections=[]
for kernel in ("nll","ce"):
    for field,value in (("version",0),("version",2),("reduction",3),("reserved6",1),("reserved7",1)):
        rejections.append(dict(name=kernel+"_"+field+"_"+str(value),fixture="b_finite",kernel=kernel,override={field:value},expected_outer_status=7,all_Owner_bytes_unchanged=True))
    rejections.append(dict(name=kernel+"_f32_target_on_class_wire",fixture="prob_b",kernel=kernel,override={},expected_outer_status=7,all_Owner_bytes_unchanged=True))
plan=dict(schema="heptatorch.class-index-ce.fixed-input-plan.v1",scope=dict(device="cpu",input_dtype="float32",target_dtype="int64",
    input_ranks=[1,2],reductions=[0,1,2],unweighted=True,label_smoothing=0,class_dimension="last",
    class_count_minimum=1,ignore_index="exact signed 64-bit",probability_target_branch_preserved=True),
    fixtures=fixtures,cases=cases,expected_case_count=203,native_rejections=rejections,
    expected_cycle_count=sum(1 if x["expect_backward_error"] else x["cycles"] for x in cases),
    original_tensor_fields=["dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version",
      "requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex"],
    host_expected_numeric_values_computed=False,fixed_Torch_reference_executed=False,native_executed=False)
print(json.dumps(plan,sort_keys=True,indent=2)+"\n",end="")
