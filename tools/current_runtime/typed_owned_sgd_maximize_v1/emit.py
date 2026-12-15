#!/usr/bin/env python3
"""Emit only the explicit maximize successor of typed owned SGD."""
from pathlib import Path
import hashlib
import importlib.util

HERE=Path(__file__).resolve().parent
PARENT_EMITTER=HERE.parent/"typed_owned_sgd_v1"/"emit.py"
PARENT_EMITTER_SHA="6012453db666db371c626a7265666c9e69b1f3cbdd42b5014beb1f043ecfe75a"
assert hashlib.sha256(PARENT_EMITTER.read_bytes()).hexdigest()==PARENT_EMITTER_SHA
spec=importlib.util.spec_from_file_location("maximize_parent_emitter",PARENT_EMITTER)
parent=importlib.util.module_from_spec(spec);spec.loader.exec_module(parent)
F=parent.F
P="tosgd_"

def config():
    f=F("config",["mutbuf","u64"]);s,g=f.args
    lr=f.get(s,g);mu=f.get(s,g,8)
    good=f.both(f.either(f.cmp("le",lr,f.c(2139095039)),f.cmp("eq",lr,f.c(2147483648))),
        f.either(f.cmp("le",mu,f.c(2139095039)),f.cmp("eq",mu,f.c(2147483648))))
    for off in (16,24):
        good=f.both(good,f.cmp("eq",f.call("absf",f.get(s,g,off)),f.c(0)))
    for off in (32,40):
        good=f.both(good,f.cmp("le" if off==40 else "eq",f.get(s,g,off),f.c(1 if off==40 else 0)))
    s,=f.req(good,[s],bad="error7",badargs=[s]);f.ret(f.c(1))
    return f.finish()

def defaults():
    f=F("defaults",["readbuf","mutbuf","u64","u64"]);r,s,p,floor=f.args
    ok=f.call("optimizer_defaults",r,s,p,floor)
    r,s,p=f.req(f.cmp("eq",ok,f.c(1)),[r,s,p])
    good=f.cmp("eq",f.c(0),f.c(0))
    for off in (0,8):
        w=f.call("getr",r,f.at(p,off));good=f.both(good,f.cmp("eq",f.call(P+"word_valid",f.c(off//8),w),f.c(1)))
    for off in (16,24):
        w=f.call("getr",r,f.at(p,off));good=f.both(good,f.cmp("eq",f.call("absf",w),f.c(0)))
    for off in (32,40):
        w=f.call("getr",r,f.at(p,off));good=f.both(good,f.cmp("le" if off==40 else "eq",w,f.c(1 if off==40 else 0)))
    s,=f.req(good,[s],bad="error7",badargs=[s]);f.ret(f.c(1))
    return f.finish()

def word_valid():
    f=F("word_valid",["u64","u64"]);i,w=f.args
    f.br(f.cmp("lt",i,f.c(2)),"scalar",[w],"other",[i,w])
    w,=f.block("scalar",["u64"])
    good=f.either(f.cmp("le",w,f.c(2139095039)),f.cmp("eq",w,f.c(2147483648)))
    f.ret(f.val("u64","select",good,f.c(1),f.c(0)))
    i,w=f.block("other",["u64","u64"])
    f.br(f.cmp("lt",i,f.c(4)),"zero_float",[w],"boolean",[i,w])
    w,=f.block("zero_float",["u64"])
    good=f.both(f.cmp("le",w,f.c(4294967295)),f.cmp("eq",f.call("absf",w),f.c(0)))
    f.ret(f.val("u64","select",good,f.c(1),f.c(0)))
    i,w=f.block("boolean",["u64","u64"])
    maximum=f.val("u64","select",f.cmp("eq",i,f.c(5)),f.c(1),f.c(0))
    good=f.both(f.cmp("le",i,f.c(5)),f.cmp("le",w,maximum))
    f.ret(f.val("u64","select",good,f.c(1),f.c(0)))
    return f.finish()

def negative_gradient():
    f=F("max_negative_gradient",["mutbuf","u64"]);s,g=f.args
    t=f.call("te_output",s,g)
    s,g,t=f.req(f.cmp("ne",t,f.c(0)),[s,g,t])
    gp=f.call("dptr",s,g);tp=f.call("dptr",s,t)
    n=f.get(s,gp,8);d=f.get(s,gp,576);ga=f.get(s,gp,16);ta=f.get(s,tp,16)
    f.jump("loop",[s,t,n,d,ga,ta,f.c(0)])
    s,t,n,d,ga,ta,i=f.block("loop",["mutbuf"]+["u64"]*6)
    f.br(f.cmp("lt",i,n),"element",[s,t,n,d,ga,ta,i],"done",[t])
    s,t,n,d,ga,ta,i=f.block("element",["mutbuf"]+["u64"]*6)
    off=f.op("int.mul.wrap",i,f.c(2))
    raw=f.call("typed_load",s,f.op("int.add.wrap",ga,off),f.c(2))
    value=f.call("half_neg_value",raw,d,i,n)
    wrote=f.call("typed_store",s,f.op("int.add.wrap",ta,off),f.c(2),value)
    s,t,n,d,ga,ta,i=f.req(f.cmp("eq",wrote,f.c(1)),[s,t,n,d,ga,ta,i])
    f.jump("loop",[s,t,n,d,ga,ta,f.op("int.add.wrap",i,f.c(1))])
    t,=f.block("done",["u64"]);f.ret(t)
    return f.finish()

def finish_update():
    f=F("max_finish_update",["mutbuf","u64","u64"]);s,t,result=f.args
    s,t=f.req(f.cmp("eq",result,f.c(1)),[s,t])
    tp=f.call("dptr",s,t);token=f.get(s,tp,192)
    f.ret(f.call("rankn_drop_tensor",s,token))
    return f.finish()

def maximized_occurrence():
    f=F("max_occurrence",["mutbuf","u64","u64"]);s,group,plan=f.args
    p=f.get(s,plan)
    f.br(f.cmp("eq",p,f.c(0)),"yes",[],"present",[s,group,plan,p])
    s,group,plan,p=f.block("present",["mutbuf"]+["u64"]*3)
    valid=f.call(P+"parameter_valid",s,p)
    s,group,plan,p=f.req(f.cmp("eq",valid,f.c(1)),[s,group,plan,p],bad="error7",badargs=[s])
    family=f.call("ua_family",s)
    s,group,plan,p=f.req(f.cmp("eq",family,f.c(220)),[s,group,plan,p],bad="error7",badargs=[s])
    g=f.call("gradient_binding",s,p)
    s,group,plan,p,g=f.req(f.cmp("ne",g,f.c(0)),[s,group,plan,p,g],bad="error9",badargs=[s])
    bound=f.call("tb220_bound_base_valid",s,p);grad=f.call("tb220_grad_valid",s,g)
    s,group,plan,p,g=f.req(f.both(f.cmp("eq",bound,f.c(1)),f.cmp("eq",grad,f.c(1))),
        [s,group,plan,p,g],bad="error7",badargs=[s])
    config_ok=f.call(P+"config",s,group)
    s,group,plan,p,g=f.req(f.cmp("eq",config_ok,f.c(1)),[s,group,plan,p,g])
    lr=f.get(s,group);mu=f.get(s,group,8)
    t=f.call(P+"max_negative_gradient",s,g)
    s,plan,p,lr,mu,t=f.req(f.cmp("ne",t,f.c(0)),[s,plan,p,lr,mu,t])
    f.br(f.cmp("eq",f.call("absf",mu),f.c(0)),"plain",[s,p,lr,t],"momentum",[s,plan,p,lr,mu,t])
    s,p,lr,t=f.block("plain",["mutbuf"]+["u64"]*3)
    result=f.call("tsgd229_update",s,p,t,lr)
    f.ret(f.call(P+"max_finish_update",s,t,result))
    s,plan,p,lr,mu,t=f.block("momentum",["mutbuf"]+["u64"]*5)
    m=f.get(s,plan,8)
    f.br(f.cmp("eq",m,f.c(0)),"first",[s,plan,p,lr,t],"later",[s,p,lr,mu,t,m])
    s,plan,p,lr,t=f.block("first",["mutbuf"]+["u64"]*4)
    m=f.call(P+"new_momentum",s,p,t)
    s,plan,p,lr,t,m=f.req(f.cmp("ne",m,f.c(0)),[s,plan,p,lr,t,m])
    f.put(s,plan,8,m);f.put(s,plan,24,f.c(1))
    result=f.call("tsgd229_update",s,p,m,lr)
    f.ret(f.call(P+"max_finish_update",s,t,result))
    s,p,lr,mu,t,m=f.block("later",["mutbuf"]+["u64"]*5)
    updated=f.call(P+"momentum_update",s,m,t,mu)
    s,p,lr,t,m=f.req(f.cmp("eq",updated,f.c(1)),[s,p,lr,t,m])
    result=f.call("tsgd229_update",s,p,m,lr)
    f.ret(f.call(P+"max_finish_update",s,t,result))
    return f.finish()

def occurrence():
    f=F("occurrence",["mutbuf","u64","u64"]);s,group,plan=f.args
    flag=f.get(s,group,40)
    f.br(f.cmp("eq",flag,f.c(0)),"previous",[s,group,plan],"check",[s,group,plan,flag])
    s,group,plan=f.block("previous",["mutbuf"]+["u64"]*2)
    f.ret(f.call(P+"max_previous_occurrence",s,group,plan))
    s,group,plan,flag=f.block("check",["mutbuf"]+["u64"]*3)
    s,group,plan=f.req(f.cmp("eq",flag,f.c(1)),[s,group,plan],bad="error7",badargs=[s])
    f.ret(f.call(P+"max_occurrence",s,group,plan))
    return f.finish()

def authored():
    changes={P+name:fn().encode() for name,fn in [
        ("config",config),("defaults",defaults),("word_valid",word_valid),("occurrence",occurrence)]}
    additions={P+name:fn().encode() for name,fn in [
        ("max_negative_gradient",negative_gradient),("max_finish_update",finish_update),
        ("max_occurrence",maximized_occurrence)]}
    return changes,additions

def main():
    changes,additions=authored()
    (HERE/"changes.hepta").write_bytes(b"".join(changes.values()))
    (HERE/"kernels.hepta").write_bytes(b"".join(additions.values()))
    print("authored four replacement functions and three new helpers")
if __name__=="__main__":main()

