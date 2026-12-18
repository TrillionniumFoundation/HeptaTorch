#!/usr/bin/env python3
"""Literal floating matmul inputs. No expected contraction is computed here."""
import argparse,hashlib,json,math
from pathlib import Path
DTYPES=(0,4,5,6)
def tensor(shape,dtype,salt=0,values=None,strides=None,offset=0,storage_count=None,requires=0):
    shape=list(shape);count=math.prod(shape) if strides is None else storage_count
    v=dict(dtype=dtype,shape=shape,values=[((i*5+salt)%17-8)/4 for i in range(count)] if values is None else list(values),requires=requires)
    assert len(v["values"])==count
    if strides is not None:v.update(strides=list(strides),offset=offset,storage_count=storage_count)
    return v
def plan():
    cases=[]
    def add(dtype,name,a,b,error=0,reference=True):
        cases.append(dict(name="dtype%d_"%dtype+name,a=a,b=b,error=error,actual_reference=reference))
    for dtype in DTYPES:
        def t(shape,**kw):return tensor(shape,dtype,**kw)
        for rank in range(5,65):
            add(dtype,"rank_%02d"%rank,t([1]*(rank-2)+[2,3],salt=rank),t([1]*(rank-2)+[3,2],salt=rank+3))
        add(dtype,"vector_rank5",t([3]),t([1,1,1,3,2],salt=2))
        add(dtype,"rank5_vector",t([1,1,1,2,3]),t([3],salt=3))
        add(dtype,"vector_rank64",t([3]),t([1]*62+[3,2],salt=2))
        add(dtype,"rank64_vector",t([1]*62+[2,3]),t([3],salt=3))
        add(dtype,"broadcast_two_axes_rank5",t([2,1,1,2,3]),t([1,3,1,3,2],salt=2))
        add(dtype,"broadcast_two_axes_rank64",t([2,1]+[1]*60+[2,3]),t([1,3]+[1]*60+[3,2],salt=2))
        add(dtype,"zero_inner_rank5",t([1,1,1,2,0]),t([1,1,1,0,3]))
        add(dtype,"zero_inner_rank64",t([1]*62+[2,0]),t([1]*62+[0,3]))
        add(dtype,"zero_rows_rank5",t([1,1,1,0,3]),t([1,1,1,3,2]))
        add(dtype,"zero_columns_rank64",t([1]*62+[2,3]),t([1]*62+[3,0]))
        add(dtype,"zero_batch_rank5",t([0,1,1,2,3]),t([1,1,1,3,2]))
        add(dtype,"left_offset_rank5",t([1,1,1,2,3],strides=[8,8,8,4,1],offset=1,storage_count=9),t([1,1,1,3,2],salt=2))
        add(dtype,"right_transpose_rank64",t([1]*62+[2,3]),t([1]*62+[3,2],strides=[6]*62+[1,3],storage_count=6,salt=2))
        add(dtype,"zero_stride_rank64",t([1]*59+[2,1,2,2,3],values=[-0.75],strides=[0]*64,storage_count=1),t([1]*62+[3,2],salt=2))
        add(dtype,"lowrank_dot",t([3]),t([3],salt=2))
        add(dtype,"lowrank_vector_matrix",t([3]),t([3,2],salt=2))
        add(dtype,"lowrank_matrix_vector",t([2,3]),t([3],salt=2))
        add(dtype,"lowrank_matrix_matrix",t([2,3]),t([3,2],salt=2))
        add(dtype,"refuse_scalar_left",t([]),t([1,1,1,1,1]),2)
        add(dtype,"refuse_scalar_right",t([1,1,1,1,1]),t([]),2)
        add(dtype,"refuse_inner_rank5",t([1,1,1,2,3]),t([1,1,1,4,2]),2)
        add(dtype,"refuse_batch_rank5",t([2,1,1,2,3]),t([3,1,1,3,2]),2)
        add(dtype,"refuse_batch_rank64",t([2]+[1]*61+[2,3]),t([3]+[1]*61+[3,2]),2)
        other=DTYPES[(DTYPES.index(dtype)+1)%len(DTYPES)]
        add(dtype,"refuse_mixed_dtype",t([1,1,1,2,3]),tensor([1,1,1,3,2],other),7)
        add(dtype,"refuse_AD_left",t([2,3],requires=1),t([1,1,1,3,2]),7)
        add(dtype,"refuse_AD_right",t([1,1,1,2,3]),t([3,2],requires=1),7)
        add(dtype,"refuse_contraction_work_cap",t([1,1,1,257,257],values=[0.25],strides=[0]*5,storage_count=1),t([1,1,1,257,257],values=[0.5],strides=[0]*5,storage_count=1),2,False)
        add(dtype,"refuse_output_count_cap",t([1,1,1,4097,1],values=[0.25],strides=[0]*5,storage_count=1),t([1,1,1,1,4097],values=[0.5],strides=[0]*5,storage_count=1),2,False)
    assert len(cases)==len({x["name"] for x in cases})==352
    assert sum(x["error"]==0 for x in cases)==312
    assert sum(x["actual_reference"] for x in cases)==344
    return dict(schema="heptatorch.rankn-floating352.literal-plan.v1",cases=cases,success_cases=312,refusal_cases=40,reference_cases=344,native_resource_cases=8,highrank_AD_native_refusals=8,host_expected_matmul_values_computed=False)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    v=plan();raw=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with a.output.open("xb") as f:f.write(raw)
    print(json.dumps(dict(cases=len(v["cases"]),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())))
if __name__=="__main__":main()
