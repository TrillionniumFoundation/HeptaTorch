"""Frozen input construction and geometry for independent complex alias tests."""
import struct
VARIANTS=("identity","offset","noncontiguous","overlap","empty","nested","base_release_first","chunk_read")
MUTATIONS=("version_zero","version_two","action_zero","action_two","reserved_word6","reserved_word7","handle_zero","handle_max","dtype_mismatch","storage_mismatch","offset_oob","stride_oob","rank65","geometry_short","geometry_header","stalehandle")
def generate_plan():
    rows=[]
    for dtype in ("complex64","complex128"):
        for rank in (5,64):
            for variant in VARIANTS:
                rows.append({"id":dtype+"-r"+str(rank)+"-"+variant,"kind":"positive","dtype":dtype,"rank":rank,"variant":variant})
        for mutation in MUTATIONS:
            rows.append({"id":dtype+"-r5-bad-"+mutation,"kind":"packet","dtype":dtype,"rank":5,"mutation":mutation})
    return rows
def parameters(c):
    prefix=(1,)*(c["rank"]-5);stride_prefix=(12,)*(c["rank"]-5)
    base=prefix+(2,1,2,1,3)
    variant=c.get("variant","offset")
    shape=(2,1,2,1,3);stride=(6,6,3,3,1);offset=0
    if variant in ("offset","nested","base_release_first"):
        shape=(2,1,1,1,2);offset=1
    elif variant=="noncontiguous":
        shape=(3,1,2,1,2);stride=(1,3,3,6,6)
    elif variant=="overlap":
        shape=(4,1,2,1,3);stride=(0,6,3,3,1)
    elif variant=="empty":
        shape=(2,1,0,1,3);offset=12
    elif variant=="chunk_read":
        shape=(1,1,1,1,170000);stride=(0,)*5;stride_prefix=(0,)*(c["rank"]-5)
    return base,prefix+shape,stride_prefix+stride,offset
def input_bytes(c):
    fmt="f" if c["dtype"]=="complex64" else "d"
    scalars=[v for i in range(12) for v in (i-5.5,3.25-i/2)]
    return struct.pack("<"+str(len(scalars))+fmt,*scalars)
