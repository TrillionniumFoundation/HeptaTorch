"""Literal-only remaining-exp-caller inputs; numerical outputs come from pinned Torch."""
import math
import struct

SCHEMA="heptatorch.main3908.exp.remaining13.literal-regression-inputs.v1"
WIDTH={0:4,5:2,6:2}
OPERATIONS={"exp":12,"sigmoid":14,"tanh":15,"silu":65548,"softplus":65549}

def need(value,message):
    if not value:
        raise ValueError(message)

def canonical_hex(value,byte_count):
    need(isinstance(value,str) and len(value)==byte_count*2,"complete literal hexadecimal extent")
    raw=bytes.fromhex(value)
    need(raw.hex()==value,"canonical literal hexadecimal")
    return raw

def cases(value):
    need(value["schema"]==SCHEMA and value["native_expected_values_in_source"] is False
         and value["independent_Torch_reference_required"] is True
         and value["private_op21_excluded"] is True and value["Scalar97_excluded"] is True
         and value["actual_branch_instrumentation"] is False and value["all17_qualified"] is False,
         "bounded literal inputs, not a full-suite or branch-hit qualification")
    rows=value["lowrank_cases"]
    need(len(rows)==108 and [r["index"] for r in rows]==list(range(108))
         and len({r["name"] for r in rows})==108,"complete ordered low-rank case population")
    counts={"half":0,"F32":0,"softplus":0,"log_softmax":0}
    for row in rows:
        family=row["family"].split("/")[0]
        need(family in counts,"closed case family")
        counts[family]+=1
        source=row["source"]
        need(set(source)=={"dtype","shape","strides","offset","storage_count","requires_grad","storage_hex"},
             "complete source literal fields")
        dtype,shape,strides=source["dtype"],source["shape"],source["strides"]
        need(type(dtype) is int and dtype in WIDTH and type(shape) is list and len(shape)<=4
             and all(type(d) is int and 0<=d<=262144 for d in shape),"public literal dtype/rank/dimensions")
        need(type(source["requires_grad"]) is bool and
             (not source["requires_grad"] or dtype==0),"original F32 first-order AD domain")
        need(type(source["offset"]) is int and source["offset"]>=0 and
             type(source["storage_count"]) is int and 0<=source["storage_count"]<=262144,
             "literal storage extent and offset")
        count=math.prod(shape)
        canonical_hex(source["storage_hex"],source["storage_count"]*WIDTH[dtype])
        if strides is None:
            need(source["offset"]==0 and source["storage_count"]==count,"dense complete literal extent")
        else:
            need(type(strides) is list and len(strides)==len(shape) and
                 all(type(s) is int and s>=0 for s in strides),"literal view strides")
            if count:
                end=source["offset"]+sum((d-1)*s for d,s in zip(shape,strides))
                need(end<source["storage_count"],"entire view within original backing storage")
            else:
                need(source["offset"]<=source["storage_count"],"empty view offset")
        operation=row["operation"]
        if family=="half":
            need(dtype in (5,6) and operation in ("exp","sigmoid","tanh")
                 and row["comparison"]=="exact_half_words","original exact Half word comparison")
        else:
            need(dtype==0,"F32 literal family")
            need(operation in (("exp","silu") if family=="F32" else
                  ("softplus",) if family=="softplus" else ("log_softmax",)),"family operation")
            need(row["comparison"]==("original_forward_nograd_F32" if family=="log_softmax"
                                    else "original_activation_F32"),"unchanged original numeric comparator")
        if operation=="softplus":
            for field in ("beta_u64_hex","threshold_u64_hex"):
                canonical_hex(row[field],8)
        if operation=="log_softmax":
            axis=row["axis"]
            need(type(axis) is int and (-max(len(shape),1)<=axis<max(len(shape),1)),"public axis")
            normalized=axis+len(shape) if axis<0 and shape else axis
            need(not (len(shape) in (3,4) and normalized==1),
                 "nonspatial log-softmax route; do not attribute the spatial exact-exp bypass")
        if source["requires_grad"]:
            canonical_hex(row["seed_hex"],count*4)
        else:
            need(row["seed_hex"] is None,"untracked input has no backward seed")
    need(counts=={"half":24,"F32":24,"softplus":48,"log_softmax":12},"complete family population")
    return rows

def command(case,token):
    need(type(token) is int and token>0,"actual native Tensor capability")
    operation=case["operation"]
    if operation=="log_softmax":
        return (21,21,token,case["axis"]&((1<<64)-1))
    if operation=="softplus":
        return (3,65549,token,int(case["beta_u64_hex"],16),int(case["threshold_u64_hex"],16))
    return (3,OPERATIONS[operation],token)

def setup_reference(torch,case):
    spec=case["source"];raw=bytes.fromhex(spec["storage_hex"])
    dtype={0:torch.float32,5:torch.float16,6:torch.bfloat16}[spec["dtype"]]
    backing=torch.frombuffer(bytearray(raw),dtype=dtype).clone() if raw else torch.empty(0,dtype=dtype)
    if spec["strides"] is None:
        source=backing.reshape(spec["shape"]).clone(memory_format=torch.contiguous_format)
        source.requires_grad_(spec["requires_grad"])
        return source,source
    backing.requires_grad_(spec["requires_grad"])
    return backing.as_strided(spec["shape"],spec["strides"],spec["offset"]),backing

def apply_reference(torch,case,source):
    operation=case["operation"]
    if operation=="softplus":
        beta=struct.unpack("<d",int(case["beta_u64_hex"],16).to_bytes(8,"little"))[0]
        threshold=struct.unpack("<d",int(case["threshold_u64_hex"],16).to_bytes(8,"little"))[0]
        return torch.nn.functional.softplus(source,beta=beta,threshold=threshold)
    if operation=="silu":
        return torch.nn.functional.silu(source)
    if operation=="log_softmax":
        return torch.log_softmax(source,case["axis"])
    return getattr(torch,operation)(source)
