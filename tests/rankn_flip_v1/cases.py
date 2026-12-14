"""Deterministic finite CPU flip inputs; no native implementation or Torch import."""
import hashlib
import json
import math

DTYPES = {0: ("torch.float32",4), 1: ("torch.bool",1), 2: ("torch.int64",8),
          4: ("torch.float64",8), 5: ("torch.float16",2), 6: ("torch.bfloat16",2)}
WORDS = {
  0: [0,0x80000000,0x3f800000,0xbf800000,1,0x7f7fffff,0x7f800000,0xff800000,0x7fc01234,0x7f801234,0xffc05678],
  1: [0,1,1,0,0,1,0],
  2: [0,1,(1<<63)-1,1<<63,(1<<64)-1,17,1<<47,91],
  4: [0,1<<63,0x3ff0000000000000,0xbff0000000000000,1,0x7fefffffffffffff,0x7ff0000000000000,0xfff0000000000000,0x7ff8000000001234,0x7ff0000000001234,0xfff8000000005678],
  5: [0,0x8000,0x3c00,0xbc00,1,0x7bff,0x7c00,0xfc00,0x7e35,0x7c35,0xfe76],
  6: [0,0x8000,0x3f80,0xbf80,1,0x7f7f,0x7f80,0xff80,0x7fd5,0x7f95,0xffe6],
}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def contiguous(shape):
    result, stride = [], 1
    for extent in reversed(shape):
        result.append(stride)
        stride *= max(1, extent)
    return result[::-1]


def operand(dtype, shape, strides=None, offset=0, phase=0):
    shape = list(shape)
    strides = contiguous(shape) if strides is None else list(strides)
    count = math.prod(shape)
    storage = offset + 1 + sum((n-1)*st for n,st in zip(shape,strides)) if count else offset
    width = DTYPES[dtype][1]
    values = WORDS[dtype]
    raw = b"".join(values[(i+phase)%len(values)].to_bytes(width, "little") for i in range(storage))
    return dict(dtype=dtype, shape=shape, strides=strides, offset=offset,
                width=width, storage_elements=storage, physical_hex=raw.hex())


def layouts():
    rows = [("scalar",[],[],0)]
    rows += [("vector-"+str(n),[n],[1],0) for n in (0,1,2,3,7,8,15,16,17,31,32,33,65)]
    rows += [
      ("empty-middle",[2,0,3],[3,3,1],2),
      ("dense2",[2,3],[3,1],1),
      ("transpose",[3,2],[1,3],0),
      ("holes",[2,3],[9,2],2),
      ("broadcast",[2,3],[0,1],1),
      ("overlap",[2,3],[1,1],1),
      ("all-zero-stride",[2,3],[0,0],0),
      ("dense3",[2,3,4],[12,4,1],0),
      ("permute3",[2,3,4],[1,8,2],1),
      ("channels-last",[2,3,2,2],[12,1,6,3],0),
      ("singletons",[1,3,1],[97,2,59],2),
    ]
    for rank, shape in ((8,[1,2,1,1,1,3,1,2]), (64,[2]+[1]*62+[3])):
        rows.append(("rank"+str(rank),shape,contiguous(shape),0))
    return rows


def dim_lists(rank):
    if rank == 0:
        return [[],[0],[-1]]
    rows = [[],[0],[-1],list(range(rank)),[0,-1],list(reversed(range(rank)))]
    result = []
    for row in rows:
        if row not in result:
            result.append(row)
    return result


def cases():
    result = []
    for dtype in DTYPES:
        for number, (label, shape, strides, offset) in enumerate(layouts()):
            for view in ([False,True] if label in ("dense2","transpose","rank8","rank64") else [False]):
                for dims in dim_lists(len(shape)):
                    result.append(dict(id=f"d{dtype}-{label}-{'view' if view else 'root'}-dims-"+"_".join(map(str,dims)),
                        input=operand(dtype,shape,strides,offset,number),
                        retained_view=view,dims=dims))
    return result


def coverage(rows):
    return dict(cases=len(rows), dtype_ids=sorted({r["input"]["dtype"] for r in rows}),
                ranks=sorted({len(r["input"]["shape"]) for r in rows}),
                retained_view_cases=sum(r["retained_view"] for r in rows),
                empty_cases=sum(math.prod(r["input"]["shape"])==0 for r in rows),
                empty_dims=sum(not r["dims"] for r in rows),
                negative_dims=sum(any(n<0 for n in r["dims"]) for r in rows),
                includes_signaling_nan_bits=True, canonical_bool_only=True)
