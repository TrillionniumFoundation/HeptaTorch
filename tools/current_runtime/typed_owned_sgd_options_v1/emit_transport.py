#!/usr/bin/env python3
"""Author the expanded captured-error location codec; no host numeric runtime."""
from pathlib import Path
import hashlib
import importlib.util
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/"typed_owned_sgd_v1"/"emit.py"
BASE_SHA="6012453db666db371c626a7265666c9e69b1f3cbdd42b5014beb1f043ecfe75a"
assert hashlib.sha256(BASE.read_bytes()).hexdigest()==BASE_SHA
spec=importlib.util.spec_from_file_location("options_transport_base",BASE)
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
F=base.F
P="tosgd_"

def catch_group():
    f=F("try_catch_group",["mutbuf"]+["u64"]*6)
    s,group,plan,hold,gi,oi,code=f.args
    valid=f.both(f.cmp("ge",code,f.c(2)),f.cmp("le",code,f.c(5)),
        f.cmp("lt",gi,f.c(1024)),f.cmp("lt",oi,f.c(4096)))
    s,group,plan,hold,gi,oi,code=f.req(valid,[s,group,plan,hold,gi,oi,code],bad="error9",badargs=[s])
    released=f.call(P+"try_dispose_plan",s,group,plan)
    s,hold,gi,oi,code=f.req(f.cmp("eq",released,f.c(1)),[s,hold,gi,oi,code])
    released=f.call("hold_release",s,hold)
    s,gi,oi,code=f.req(f.cmp("eq",released,f.c(1)),[s,gi,oi,code])
    collected=f.call("graph_collect",s)
    gi,oi,code=f.req(f.cmp("eq",collected,f.c(1)),[gi,oi,code])
    word=f.op("int.add.wrap",f.op("int.mul.wrap",gi,f.c(4294967296)),
        f.op("int.add.wrap",f.op("int.mul.wrap",oi,f.c(8)),code))
    f.ret(word)
    return f.finish()

def payload():
    f=F("try_payload",["mutbuf","mutbuf"]+["u64"]*3)
    s,o,at,opt,result=f.args
    f.br(f.cmp("eq",result,f.c(1)),"success",[o,at],"exception",[s,o,at,opt,result])
    o,at=f.block("success",["mutbuf","u64"])
    for i in range(8):f.put(o,at,8*i,f.c(1 if i==0 else 0))
    f.ret(f.c(64))
    s,o,at,opt,result=f.block("exception",["mutbuf","mutbuf"]+["u64"]*3)
    code=f.op("int.rem.checked",result,f.c(8))
    valid=f.both(f.cmp("ge",code,f.c(2)),f.cmp("le",code,f.c(5)))
    s,o,at,opt,result,code=f.req(valid,[s,o,at,opt,result,code],bad="error9",badargs=[s])
    gi=f.op("int.div.checked",result,f.c(4294967296))
    oi=f.op("int.div.checked",f.op("int.rem.checked",result,f.c(4294967296)),f.c(8))
    blob=f.call(P+"blob",s,opt)
    s,o,at,gi,oi,code,blob=f.req(f.cmp("ne",blob,f.c(0)),[s,o,at,gi,oi,code,blob])
    s,o,at,gi,oi,code,blob=f.req(f.cmp("lt",gi,f.get(s,blob)),[s,o,at,gi,oi,code,blob],
        bad="error9",badargs=[s])
    group=f.call("optimizer_group_at",s,blob,gi)
    s,o,at,gi,oi,code,blob,group=f.req(f.cmp("lt",oi,f.get(s,group,56)),
        [s,o,at,gi,oi,code,blob,group],bad="error9",badargs=[s])
    index=f.op("int.add.wrap",f.get(s,group,48),oi)
    entry=f.call("optimizer_entry_at",s,blob,index)
    node=f.get(s,entry);inc=f.get(s,entry,8)
    pp=f.call(P+"private_tensor",s,node,inc)
    s,o,at,gi,oi,code,group,pp=f.req(f.cmp("ne",pp,f.c(0)),
        [s,o,at,gi,oi,code,group,pp],bad="error9",badargs=[s])
    dtype=f.get(s,pp,576)
    # Preserve original F32 configuration bits. Dampening reports d, not 1-d.
    coefficient=f.val("u64","select",f.cmp("eq",code,f.c(2)),f.get(s,group,24),
        f.val("u64","select",f.cmp("eq",code,f.c(3)),f.get(s,group),
            f.val("u64","select",f.cmp("eq",code,f.c(4)),f.get(s,group,16),f.get(s,group,8))))
    values=[f.c(1),f.c(1),f.c(1),f.op("int.sub.wrap",code,f.c(1)),gi,oi,dtype,coefficient]
    for i,value in enumerate(values):f.put(o,at,8*i,value)
    f.ret(f.c(64))
    return f.finish()

def authored():
    bodies=[catch_group(),payload()]
    return {body.split("(",1)[0].removeprefix("fn "):body.encode() for body in bodies}

def main():
    (HERE/"transport-changes.hepta").write_bytes(b"".join(authored().values()))

if __name__=="__main__":main()
