"""Recovered, newly frozen repeat/tile inputs; no native implementation or Torch import."""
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


POPULATION_REVISION = "repeat226-recovery-r1"
FROZEN_POPULATION_SHA256 = "636b8cb60b329dd41850c813d8a2aeed379c7699bf5a10308a05a1a4679a434f"


def cases():
    result = []
    def add(dtype, number, label, shape, strides, offset, retained, action, tag, factors):
        result.append(dict(id=f"d{dtype}-{label}-{'view' if retained else 'root'}-a{action}-{tag}",
            input=operand(dtype,shape,strides,offset,number), retained_view=retained,
            action=action,factors=list(factors)))
    for dtype in DTYPES:
        for number,(label,shape,strides,offset) in enumerate(layouts()):
            rank=len(shape)
            identity=[1]*rank
            doubled=([1]*(rank-1)+[2]) if rank else [2]
            empty=([1]*(rank-1)+[0]) if rank else [0]
            negative=([-1]+[1]*(rank-1)) if rank else [-1]
            for retained in ([False,True] if label in ("dense2","transpose","rank8","rank64") else [False]):
                for action in (1,2):
                    for tag,factors in (("identity",identity),("double-last",doubled),
                                        ("empty-last",empty),("negative-first",negative)):
                        add(dtype,number,label,shape,strides,offset,retained,action,tag,factors)
                    if retained and rank==64:
                        add(dtype,number,label,shape,strides,offset,True,action,"double-first",[2]+[1]*63)
            if rank:
                for action in (1,2):
                    add(dtype,number,label,shape,strides,offset,False,action,"empty-factor-vector",[])
            if label in ("dense2","holes","channels-last","singletons","rank8"):
                for action in (1,2):
                    for lead in (0,2):
                        add(dtype,number,label,shape,strides,offset,False,action,
                            "leading-"+str(lead),[lead]+identity)
            if 0 in shape:
                zero_axis=shape.index(0)
                for action in (1,2):
                    for negative_factor in (-2,-(1<<63),-17):
                        factors=identity.copy()
                        factors[zero_axis]=negative_factor
                        add(dtype,number,label,shape,strides,offset,False,action,
                            "negative-on-empty-"+str(negative_factor),factors)
    if len({row["id"] for row in result}) != len(result):
        raise ValueError("unique deterministic input identities")
    if FROZEN_POPULATION_SHA256 and digest(result) != FROZEN_POPULATION_SHA256:
        raise ValueError("new recovery population changed after its freeze")
    return result


def coverage(rows):
    return dict(cases=len(rows),population_revision=POPULATION_REVISION,
        previous_lost_population_identity_reused=False,
        dtype_ids=sorted({r["input"]["dtype"] for r in rows}),
        ranks=sorted({len(r["input"]["shape"]) for r in rows}),
        actions=sorted({r["action"] for r in rows}),
        retained_view_cases=sum(r["retained_view"] for r in rows),
        empty_sources=sum(math.prod(r["input"]["shape"])==0 for r in rows),
        empty_factor_vectors=sum(not r["factors"] for r in rows),
        negative_factor_cases=sum(any(n<0 for n in r["factors"]) for r in rows),
        i64_min_cases=sum(-(1<<63) in r["factors"] for r in rows),
        zero_factor_cases=sum(0 in r["factors"] for r in rows),
        includes_signaling_nan_bits=True,canonical_bool_only=True)

