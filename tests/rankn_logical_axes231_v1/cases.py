"""Finite physical recipes and explicit dimension arguments for opcode231."""
import hashlib
import importlib.util
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent/"rankn_logical_reduce230_v1/cases.py"
PIN = "544cde4d3fd75256b07ecf1f6569cc133b8054ede679ca7048999719856feb92"
if hashlib.sha256(ORIGINAL.read_bytes()).hexdigest()!=PIN:
    raise RuntimeError("complete unchanged logical230 physical recipe source")
_spec = importlib.util.spec_from_file_location("axis231_original_physical_recipes",ORIGINAL)
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)
WIDTH,NAMES,ACTIONS,MASK = base.WIDTH,base.NAMES,base.ACTIONS,base.MASK
digest,geometry,alias_recipe = base.digest,base.geometry,base.alias_recipe
RANKS = (0,1,2,5,16,64)


def cases():
    rows = []
    for dtype in WIDTH:
        for rank in RANKS:
            for layout in ("dense","gapped","permuted","broadcast","singleton"):
                rows.append(base.recipe(dtype,rank,layout,"mixed"))
            if rank:
                rows.append(base.recipe(dtype,rank,"empty","mixed"))
        for index,word in enumerate(base.WORDS[dtype]):
            rows.append(dict(id=f"d{dtype}-scalar-word-{index:02d}",dtype=dtype,width=WIDTH[dtype],
                shape=[],strides=[],offset=0,storage_elements=1,
                physical_hex=word.to_bytes(WIDTH[dtype],"little").hex(),layout="edge-scalar",pattern="raw-word"))
        for index,shape in enumerate(([0,2,3],[2,3,0])):
            rows.append(dict(id=f"d{dtype}-empty-axis-placement-{index}",dtype=dtype,width=WIDTH[dtype],
                shape=shape,strides=[9,3,1],offset=5,storage_elements=2,
                physical_hex=(b"\0"*(2*WIDTH[dtype])).hex(),layout="empty",pattern="selected-or-unselected"))
    for size in (63,64,65):
        rows.append(dict(id=f"bool-noncanonical-vector-{size}",dtype=1,width=1,shape=[size],
            strides=[1],offset=0,storage_elements=size,
            physical_hex=bytes((2,128,255)[i%3] for i in range(size)).hex(),
            layout="raw-vector",pattern="noncanonical-true"))
    if len(rows)!=285 or len({row["id"] for row in rows})!=285:
        raise RuntimeError("exact285 input population")
    return rows


def reductions(row):
    rank = len(row["shape"])
    dims = [("none",None),("tuple",[]),("int",[0]),("int",[-1]),
            ("tuple",[0]),("tuple",[-rank if rank else -1])]
    if rank>=2:
        dims += [("tuple",[0,rank-1]),("tuple",[-1,0]),
                 ("tuple",list(range(0,rank,2))),("tuple",list(range(rank))),
                 ("tuple",list(range(-rank,0)))]
    seen,unique = set(),[]
    for form,axes in dims:
        key = (form,None if axes is None else tuple(axes))
        if key not in seen:
            seen.add(key)
            unique.append((form,axes))
    result = []
    for form,axes in unique:
        for action,name in ACTIONS.items():
            for keep in ((False,True) if action in (1,2) else (False,)):
                result.append(dict(action=action,name=name,form=form,dim=axes,keepdim=keep))
    return result


def grad_input_cases():
    return base.grad_input_cases()


def huge_empty(dtype=2):
    return dict(id="empty-input-huge-output",dtype=dtype,width=WIDTH[dtype],
        shape=[0,4097,4097],strides=[16785409,4097,1],offset=5,storage_elements=2,
        physical_hex=(b"\0"*(2*WIDTH[dtype])).hex(),layout="empty",pattern="output-limit")


def axis_payload(dims):
    return struct.pack("<"+"q"*len(dims),*dims)


def invalid_axes():
    rows = []
    for rank in (0,2,64):
        axes = ([0,0],[0,-rank] if rank else [0,-1],[-1,(rank-1) if rank else 0],
                [rank if rank else 1],[-rank-1 if rank else -2],[(1<<63)-1],[-(1<<63)])
        for number,dims in enumerate(axes):
            for action,name in ACTIONS.items():
                for keep in ((False,True) if action in (1,2) else (False,)):
                    rows.append(dict(id=f"rank{rank}-invalid{number}-action{action}-keep{int(keep)}",rank=rank,
                                     dim=dims,action=action,name=name,keepdim=keep,form="tuple"))
    return rows
