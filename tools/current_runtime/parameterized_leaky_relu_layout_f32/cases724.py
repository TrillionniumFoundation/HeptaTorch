#!/usr/bin/env python3
"""Preserve every frozen720 geometry row and append four finite-cancellation inputs."""
import hashlib
import importlib.util
from pathlib import Path
import struct
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/"parameterized_elu_layout_f32/cases.py"
BASE_SHA="33b198b99675753ee42dbdf889ef632914dbb7e89fac6085512c29d027902e2d"
def cases():
    raw=BASE.read_bytes();assert hashlib.sha256(raw).hexdigest()==BASE_SHA
    spec=importlib.util.spec_from_file_location("leaky_layout_frozen720",BASE)
    m=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(BASE),"exec",dont_inherit=True,optimize=0),m.__dict__)
    original=m.cases();assert len(original)==720
    rows=list(original)
    # Float32 seed values only. No expected output/gradient is embedded here.
    column=[1e20,2.0,-1e20,6.0,-8.0]+[0.0]*28
    seed=struct.pack("<99f",*(column*3))
    for label,value,slope in (
        ("zero-half-slope",0.0,0.5),
        ("negative-half-slope",-1.0,0.5),
        ("zero-unit-slope",0.0,1.0),
        ("positive-unit-derivative",1.0,0.5),
    ):
        rows.append(dict(index=len(rows),family="finite-cancellation4",label=label,
            shape=[33,3],input_strides=[0,1],input_offset=0,seed_strides=[1,33],
            alpha_u64=struct.unpack("<Q",struct.pack("<d",slope))[0],
            root_hex=struct.pack("<3f",value,value,value).hex(),seed_root_hex=seed.hex()))
    assert len(rows)==724 and rows[:720]==original
    return rows
