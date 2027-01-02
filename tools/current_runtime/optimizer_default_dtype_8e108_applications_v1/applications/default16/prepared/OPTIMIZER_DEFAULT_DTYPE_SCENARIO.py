#!/usr/bin/env python3
"""Sixteen ordinary optimizer/default-dtype cases; numerical updates remain backend code."""
import math
import struct

STAGES=("initial","undefined-gradient-step","first-step","second-step-with-closure",
        "checkpoint-restored","zero-grad-tensor","zero-gradient-step",
        "zero-grad-none-and-step","rebound-gradient-step")

def need(condition,message):
    if not condition:
        raise AssertionError(message)

def packed(words,width=8):
    need(width in (4,8) and all(type(x) is int and 0<=x<2**(width*8) for x in words),"literal floating storage words")
    return struct.pack("<"+("I" if width==4 else "Q")*len(words),*words)

def bits(raw,width):
    need(width in (4,8) and len(raw)%width==0,"complete actual floating storage extent")
    return list(struct.unpack("<"+("I" if width==4 else "Q")*(len(raw)//width),raw))

def outcome(call):
    try:
        result=call()
        need(result is None or isinstance(result,(tuple,list,str,bool,int,float)),"explicit ordinary return value")
        return {"returned":result,"exception":None}
    except Exception as ex:
        return {"returned":None,"exception":{"type":type(ex).__name__,"message":str(ex)}}

def state_snapshot(backend,parameters,optimizer):
    tensors=[];tensor_rows=[]
    def add(label,value):
        if value is None:
            return None
        tensors.append((label,value))
        row=backend.tensor_snapshot(value)
        tensor_rows.append((label,row))
        return row
    p_rows=[];state_rows=[]
    for index,p in enumerate(parameters):
        p_rows.append({"parameter":add("parameter:"+str(index),p),
                       "gradient":add("gradient:"+str(index),p.grad)})
        values=optimizer.state.get(p,{})
        state=[]
        for key,value in values.items():
            need(key in backend.state_keys,"explicit selected optimizer public state fields")
            state.append({"key":key,"tensor":add("state:"+str(index)+":"+key,value)})
        state_rows.append(state)
    saved=optimizer.state_dict()
    need(set(saved)=={"state","param_groups"},"ordinary optimizer state dictionary")
    groups=[]
    for group in saved["param_groups"]:
        groups.append({key:value for key,value in group.items()})
    # Expose state_dict's actual integer identity scheme independently of values.
    state_dict_keys=list(saved["state"])
    need(all(type(x) is int for x in state_dict_keys),"ordinary parameter state indices")
    alias=[]
    storage=[backend.storage_identity(value) for _,value in tensors]
    for i,(left,lt) in enumerate(tensors):
        for j in range(i+1,len(tensors)):
            right,rt=tensors[j]
            alias.append({"left":left,"right":right,"same_python_tensor":lt is rt,
                          "same_storage":storage[i]==storage[j]})
    return {"parameters":p_rows,"state":state_rows,"state_dict_keys":state_dict_keys,
            "param_groups":groups,"tensor_alias_relations":alias}

def run_case(case,backend,emit):
    need(type(case["case"]) is int and len(case["parameters"])>=1,"fixed normal parameter case")
    keep=[];parameters=[];g1=[];g2=[]
    for item in case["parameters"]:
        need(item["dtype_code"]==case["parameter_dtype_code"] and item["dtype_code"] in (0,4) and item["shape"]==[3],"fixed rank1 F32/F64 fixture")
        shape=tuple(item["shape"])
        p=backend.make(item["parameter_storage_bits"],shape,tuple(item["pstrides"]),
                       item["storage_offset"],True,keep)
        first=backend.make(item["gradient1_storage_bits"],shape,tuple(item["gstrides"]),
                           item["gradient_storage_offset"],False,keep)
        second=backend.make(item["gradient2_storage_bits"],shape,tuple(item["gstrides"]),
                            item["gradient_storage_offset"],False,keep)
        parameters.append(p);g1.append(first);g2.append(second)
    groups=[dict(group["config"],params=[parameters[i] for i in group["parameters"]])
            for group in case["groups"]]
    optimizer=backend.optimizer(groups,case["constructor"])
    stages=[]
    def save(stage,operations,extra=None):
        need(stage==STAGES[len(stages)],"fixed complete stage order")
        row={"stage":stage,"operations":operations,
             "observed":state_snapshot(backend,parameters,optimizer),
             "default_scalar_dtype":backend.default_scalar_dtype()}
        if extra is not None:
            row["extra"]=extra
        emit(case["case"],len(stages),row)
        stages.append(row)
    def assign(values):
        for item,p,g in zip(case["parameters"],parameters,values):
            if not item["undefined_gradient"]:
                p.grad=g
    save(STAGES[0],[])
    save(STAGES[1],[outcome(lambda:optimizer.step())])
    assign(g1)
    save(STAGES[2],[outcome(lambda:optimizer.step())])
    assign(g2)
    calls=[]
    def closure():
        calls.append(bool(backend.grad_enabled()))
        return ("optimizer-default-dtype-closure",case["case"],2)
    result=outcome(lambda:optimizer.step(closure))
    save(STAGES[3],[result],{"closure_grad_enabled":calls})
    saved=optimizer.state_dict()
    original_optimizer=optimizer
    backend.set_default_scalar_dtype(case["restore_default_scalar_dtype"])
    next_groups=[dict(group["config"],lr=0.5,params=[parameters[i] for i in group["parameters"]])
                 for group in case["groups"]]
    optimizer=backend.optimizer(next_groups,case["constructor"])
    restored=outcome(lambda:optimizer.load_state_dict(saved))
    identities=[]
    for i,p in enumerate(parameters):
        old=original_optimizer.state.get(p,{})
        new=optimizer.state.get(p,{})
        identities.append({"parameter":i,"same_state_tensor_keys":list(old)==list(new),
                           "tensor_identity_by_key":{key:new.get(key) is value for key,value in old.items()}})
    save(STAGES[4],[restored],{"checkpoint_live_state_identity":identities})
    save(STAGES[5],[outcome(lambda:optimizer.zero_grad(set_to_none=False))])
    save(STAGES[6],[outcome(lambda:optimizer.step())])
    none_result=outcome(lambda:optimizer.zero_grad(set_to_none=True))
    step_result=outcome(lambda:optimizer.step())
    save(STAGES[7],[none_result,step_result])
    assign(g1)
    save(STAGES[8],[outcome(lambda:optimizer.step())])
    need(len(stages)==9,"all nine semantic stages observed")
    backend.close_optimizer(optimizer)
    backend.close_optimizer(original_optimizer)
    return {"case":case["case"],"name":case["name"],"stages":stages,
            "ordinary_tensor_inputs_only":True,"stages_observed":9}
