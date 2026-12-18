#!/usr/bin/env python3
"""Observe actual fixed-wheel double tanh under distinct shape, stride and alignment layouts."""
import json
import math
import os
from pathlib import Path
import platform
import struct

def snapshot(t):
    return dict(dtype=str(t.dtype),shape=list(t.shape),strides=list(t.stride()),offset=t.storage_offset(),
                numel=t.numel(),version=t._version,requires_grad=t.requires_grad,is_leaf=t.is_leaf,
                storage_hex=bytes(t.untyped_storage()).hex(),
                logical_words=[struct.pack('<d',float(x)).hex() for x in t.reshape(-1).tolist()])

def reference_case(torch,spec):
    value=struct.unpack('<d',bytes.fromhex(spec['input_word']))[0]
    shape=spec['shape'];strides=spec['strides'];offset=spec['offset']
    count=math.prod(shape);capacity=offset+sum((d-1)*s for d,s in zip(shape,strides,strict=True))+1
    base=torch.full((capacity,),value,dtype=torch.float64,device='cpu')
    t=base.as_strided(shape,strides,offset)
    before=snapshot(t);base_before=bytes(base.untyped_storage())
    out=torch.tanh(t)
    assert t.numel()==count and bytes(base.untyped_storage())==base_before and snapshot(t)==before
    return dict(spec=spec,input=before,output=snapshot(out),base_unchanged=True,
                status='OBSERVED_ACTUAL_FIXED_TORCH_TANH_LAYOUT')

def environment(torch):
    first=Path('/proc/cpuinfo').read_text().split('\n\n')[0]
    parsed={line.split(':',1)[0].strip():line.split(':',1)[1].strip() for line in first.splitlines() if ':' in line}
    fields=['vendor_id','cpu family','model','model name','stepping','microcode','flags','bugs']
    keys=['ATEN_CPU_CAPABILITY','MKL_ENABLE_INSTRUCTIONS','MKL_CBWR','MKL_DEBUG_CPU_TYPE','MKL_NUM_THREADS','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS']
    return dict(cpu={k:parsed.get(k) for k in fields},libc=list(platform.libc_ver()),
                kernel=dict(sysname=os.uname().sysname,release=os.uname().release,machine=os.uname().machine),
                torch_build_config=torch.__config__.show(),torch_parallel_info=torch.__config__.parallel_info(),
                mkl_available=torch.backends.mkl.is_available(),math_dispatch_env={k:os.environ.get(k) for k in keys})
