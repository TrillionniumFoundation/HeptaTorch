#!/usr/bin/env python3
"""Fixed clone/autograd inputs. No output values or gradients are modeled."""
import hashlib
import json
import math
import struct

SCHEMA = "heptatorch.rankn-clone-autograd.inputs.v1"
FINITE = (0,0x80000000,0x3f800000,0xbf800000,0x3e800000,0xbe800000,
          0x4b800000,0xcb800000,0x33800000,0xb3800000,0x00800000,0x80800000,
          0x007fffff,0x807fffff,0x3f000001,0xbf000001,0x3fc00000,0xbfc00000,0x40000000,0xc0000000)
VALUES = FINITE + (0x7f800000,0xff800000,0x7fc01234,0xffc05678,0x7f801234,0xff805678)
PROFILES = ("identity","transpose","zero-row","positive-overlap","outside-span","empty-output","empty-intermediate")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def strides(shape):
    result, stride = [0]*len(shape), 1
    for axis in range(len(shape)-1,-1,-1):
        result[axis], stride = stride, stride*max(shape[axis],1)
    return result


def padded(tail, rank):
    return [1]*(rank-len(tail)) + list(tail)


def geometry(shape, steps, offset, storage):
    assert 5 <= len(shape) <= 64 and len(shape) == len(steps)
    assert all(type(x) is int and x >= 0 for x in [*shape,*steps,offset,storage])
    if math.prod(shape):
        assert offset + sum((n-1)*s for n,s in zip(shape,steps)) < storage
    return dict(dtype=0,shape=list(shape),strides=list(steps),offset=offset,storage_elements=storage)


def tensor(shape, steps, offset, storage, phase=0, finite=False):
    row = geometry(shape,steps,offset,storage)
    words = FINITE if finite else VALUES
    row["physical_hex"] = b"".join(struct.pack("<I",words[(i*7+phase)%len(words)]) for i in range(storage)).hex()
    return row


def recipe(name, leaf, views, mode, family):
    shape = (views[-1] if views else leaf)["shape"]
    seeds = [tensor(shape,strides(shape),0,math.prod(shape),step*3+1,True) for step in range(4)]
    return dict(id=name,schema=SCHEMA,family=family,leaf=leaf,views=views,format=mode,seeds=seeds,
                retain_graph=[True,True,False,False],clear_after=1,create_graph=False,retain_nonleaf_grad=False)


def cases():
    rows = []
    for rank in range(5,65):
        shape = padded((3,4),rank); steps = strides(shape)
        steps[0] = 0 if rank%2 else 31
        leaf = tensor(shape,steps,2,32,rank)
        for mode in (0,1):
            rows.append(recipe(f"direct-r{rank:02d}-m{mode}",leaf,[],mode,"all-60-ranks"))
    for rank in (5,16,64):
        for depth in (1,2,8):
            for profile in PROFILES:
                shape = padded((3,4),rank); leaf = tensor(shape,strides(shape),2,32,rank+depth)
                views = []
                for index in range(depth-1):
                    tail = (0,3) if profile=="empty-intermediate" else ((2,3) if index%2==0 else (2,2))
                    middle = padded(tail,rank); steps = strides(middle)
                    for axis in range(rank-2): steps[axis] = 0 if axis%2 else 19+axis
                    views.append(geometry(middle,steps,21 if profile=="empty-intermediate" else 3+index%2,32))
                tail, last = (2,3),(3,1)
                offset = 3 if not views or profile=="empty-intermediate" else views[-1]["offset"]
                if profile=="transpose": tail,last=(3,2),(1,3)
                elif profile=="zero-row": last=(0,1)
                elif profile=="positive-overlap": tail,last=(3,3),(1,1)
                elif profile=="outside-span": offset=0
                elif profile=="empty-output": tail,offset=(0,3),37
                final = padded(tail,rank)
                views.append(geometry(final,[19 if a%2 else 0 for a in range(rank-2)]+list(last),offset,32))
                for mode in (0,1):
                    rows.append(recipe(f"view-r{rank:02d}-d{depth}-{profile}-m{mode}",leaf,views,mode,"strided-parents"))
    for rank in (5,64):
        for profile in ("one","empty","zero-singletons"):
            shape = [1]*rank if profile=="one" else padded((0,3) if profile=="empty" else (2,3),rank)
            steps = strides(shape)
            for axis in range(rank-2): steps[axis] = 0
            leaf = tensor(shape,steps,39 if profile=="empty" else 2,32,4)
            for mode in (0,1):
                rows.append(recipe(f"special-r{rank:02d}-{profile}-m{mode}",leaf,[],mode,"empty-singleton-layout"))
    shape = padded((16,16),5); leaf = tensor(shape,strides(shape),0,256)
    view = geometry(padded((64,64),5),[0,0,0,0,0],0,256)
    for mode in (0,1):
        rows.append(recipe(f"bound4096-m{mode}",leaf,[view],mode,"maximum-output"))
    assert len(rows)==260 and len({r["id"] for r in rows})==260
    assert all(math.prod(r["leaf"]["shape"])<=256 and math.prod((r["views"][-1] if r["views"] else r["leaf"])["shape"])<=4096 for r in rows)
    return rows


def coverage(rows):
    return dict(cases=len(rows),clone_calls=len(rows),backward_calls=4*len(rows),gradient_clears=len(rows),
                view_calls=sum(len(r["views"]) for r in rows),ranks=sorted({len(r["leaf"]["shape"]) for r in rows}),
                source_view_depths=sorted({len(r["views"]) for r in rows}),formats=[0,1],
                numerical_expected_values_computed=False,actual_torch_executed=False,native_executed=False)


if __name__ == "__main__":
    rows=cases(); print(json.dumps(dict(population_sha256=digest(rows),**coverage(rows)),sort_keys=True))
