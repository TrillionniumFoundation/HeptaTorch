#!/usr/bin/env python3
"""Author an explicit caught-exception API for owned typed SGD."""
from pathlib import Path
import hashlib,importlib.util
HERE=Path(__file__).resolve().parent
BASE=HERE.parent/"typed_owned_sgd_v1"/"emit.py"
BASE_SHA="6012453db666db371c626a7265666c9e69b1f3cbdd42b5014beb1f043ecfe75a"
assert hashlib.sha256(BASE.read_bytes()).hexdigest()==BASE_SHA
spec=importlib.util.spec_from_file_location("captured_owned_emitter",BASE)
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
F=base.F
P="tosgd_"
WEIGHT_SENTINEL=4294967295

def update():
    f=F("try_update",["mutbuf"]+["u64"]*3);s,p,g,lr=f.args
    pp=f.call("dptr",s,p);dtype=f.get(s,pp,576)
    ok=f.call(P+"checked_alpha",lr,dtype)
    f.br(f.cmp("eq",ok,f.c(1)),"update",[s,p,g,lr],"overflow",[])
    s,p,g,lr=f.block("update",["mutbuf"]+["u64"]*3)
    f.ret(f.call("tsgd229_update",s,p,g,lr))
    f.block("overflow");f.ret(f.c(3))
    return f.finish()

def weight_gradient():
    f=F("try_weight_gradient",["mutbuf"]+["u64"]*4);s,p,g,wd,flag=f.args
    pp=f.call("dptr",s,p);dtype=f.get(s,pp,576)
    ok=f.call(P+"checked_alpha",wd,dtype)
    f.br(f.cmp("eq",ok,f.c(1)),"gradient",[s,p,g,wd,flag],"overflow",[])
    s,p,g,wd,flag=f.block("gradient",["mutbuf"]+["u64"]*4)
    f.ret(f.call(P+"wd_gradient",s,p,g,wd,flag))
    f.block("overflow");f.ret(f.c(WEIGHT_SENTINEL))
    return f.finish()

def finish_update():
    f=F("try_finish_update",["mutbuf"]+["u64"]*2);s,t,result=f.args
    s,t,result=f.req(f.cmp("ne",result,f.c(0)),[s,t,result])
    tp=f.call("dptr",s,t);token=f.get(s,tp,192)
    released=f.call("rankn_drop_tensor",s,token)
    result,=f.req(f.cmp("eq",released,f.c(1)),[result]);f.ret(result)
    return f.finish()

def release_optional():
    f=F("try_release_optional",["mutbuf"]+["u64"]*2);s,node,inc=f.args
    empty=f.both(f.cmp("eq",node,f.c(0)),f.cmp("eq",inc,f.c(0)))
    f.br(empty,"yes",[],"release",[s,node,inc])
    s,node,inc=f.block("release",["mutbuf"]+["u64"]*2)
    f.ret(f.call(P+"private_tensor_release",s,node,inc))
    return f.finish()

def dispose_plan():
    f=F("try_dispose_plan",["mutbuf"]+["u64"]*2);s,group,plan=f.args
    count=f.get(s,group,56);f.jump("loop",[s,plan,count,f.c(0)])
    s,plan,count,i=f.block("loop",["mutbuf"]+["u64"]*3)
    f.br(f.cmp("lt",i,count),"entry",[s,plan,count,i],"yes",[])
    s,plan,count,i=f.block("entry",["mutbuf"]+["u64"]*3)
    at=f.op("int.add.wrap",plan,f.op("int.mul.wrap",i,f.c(32)))
    created=f.get(s,at,24)
    f.br(f.cmp("eq",created,f.c(0)),"next",[s,plan,count,i],"release",[s,plan,count,i,at,created])
    s,plan,count,i,at,created=f.block("release",["mutbuf"]+["u64"]*5)
    s,plan,count,i,at=f.req(f.cmp("eq",created,f.c(1)),[s,plan,count,i,at],bad="error9",badargs=[s])
    node=f.get(s,at,8)
    s,plan,count,i,node=f.req(f.cmp("ne",node,f.c(0)),[s,plan,count,i,node],bad="error9",badargs=[s])
    pp=f.call("dptr",s,node);inc=f.get(s,pp,320)
    released=f.call(P+"private_tensor_release",s,node,inc)
    s,plan,count,i=f.req(f.cmp("eq",released,f.c(1)),[s,plan,count,i])
    f.jump("next",[s,plan,count,i])
    s,plan,count,i=f.block("next",["mutbuf"]+["u64"]*3)
    f.jump("loop",[s,plan,count,f.op("int.add.wrap",i,f.c(1))])
    return f.finish()

def catch_group():
    f=F("try_catch_group",["mutbuf"]+["u64"]*6);s,group,plan,hold,gi,oi,code=f.args
    valid=f.both(f.either(f.cmp("eq",code,f.c(2)),f.cmp("eq",code,f.c(3))),
        f.cmp("lt",gi,f.c(1024)),f.cmp("lt",oi,f.c(4096)))
    s,group,plan,hold,gi,oi,code=f.req(valid,[s,group,plan,hold,gi,oi,code],bad="error9",badargs=[s])
    released=f.call(P+"try_dispose_plan",s,group,plan)
    s,hold,gi,oi,code=f.req(f.cmp("eq",released,f.c(1)),[s,hold,gi,oi,code])
    released=f.call("hold_release",s,hold)
    s,gi,oi,code=f.req(f.cmp("eq",released,f.c(1)),[s,gi,oi,code])
    collected=f.call("graph_collect",s)
    gi,oi,code=f.req(f.cmp("eq",collected,f.c(1)),[gi,oi,code])
    word=f.op("int.add.wrap",f.op("int.mul.wrap",gi,f.c(4294967296)),
        f.op("int.add.wrap",f.op("int.mul.wrap",oi,f.c(4)),code))
    f.ret(word);return f.finish()

def state_inventory():
    f=F("state_inventory",["mutbuf","mutbuf","u64","u64"]);s,o,at,key=f.args
    empty=f.both(f.cmp("eq",f.get(s,key,24),f.c(1)),
        f.cmp("eq",f.get(s,key,32),f.c(0)),f.cmp("eq",f.get(s,key,40),f.c(0)))
    f.br(empty,"empty",[s,o,at,key],"previous",[s,o,at,key])
    s,o,at,key=f.block("previous",["mutbuf","mutbuf","u64","u64"])
    f.ret(f.call(P+"try_previous_state_inventory",s,o,at,key))
    s,o,at,key=f.block("empty",["mutbuf","mutbuf","u64","u64"])
    f.put(o,at,0,f.get(s,key,8));f.put(o,at,8,f.c(1))
    f.put(o,at,16,f.c(0));f.put(o,at,24,f.c(0));f.ret(f.c(32))
    return f.finish()

def payload():
    f=F("try_payload",["mutbuf","mutbuf"]+["u64"]*3);s,o,at,opt,result=f.args
    f.br(f.cmp("eq",result,f.c(1)),"success",[o,at],"exception",[s,o,at,opt,result])
    o,at=f.block("success",["mutbuf","u64"])
    for i in range(8):f.put(o,at,8*i,f.c(1 if i==0 else 0))
    f.ret(f.c(64))
    s,o,at,opt,result=f.block("exception",["mutbuf","mutbuf"]+["u64"]*3)
    code=f.op("int.rem.checked",result,f.c(4))
    valid=f.either(f.cmp("eq",code,f.c(2)),f.cmp("eq",code,f.c(3)))
    s,o,at,opt,result,code=f.req(valid,[s,o,at,opt,result,code],bad="error9",badargs=[s])
    gi=f.op("int.div.checked",result,f.c(4294967296))
    oi=f.op("int.div.checked",f.op("int.rem.checked",result,f.c(4294967296)),f.c(4))
    blob=f.call(P+"blob",s,opt)
    s,o,at,gi,oi,code,blob=f.req(f.cmp("ne",blob,f.c(0)),[s,o,at,gi,oi,code,blob])
    s,o,at,gi,oi,code,blob=f.req(f.cmp("lt",gi,f.get(s,blob)),[s,o,at,gi,oi,code,blob],bad="error9",badargs=[s])
    group=f.call("optimizer_group_at",s,blob,gi)
    s,o,at,gi,oi,code,blob,group=f.req(f.cmp("lt",oi,f.get(s,group,56)),
        [s,o,at,gi,oi,code,blob,group],bad="error9",badargs=[s])
    index=f.op("int.add.wrap",f.get(s,group,48),oi)
    entry=f.call("optimizer_entry_at",s,blob,index)
    node=f.get(s,entry);inc=f.get(s,entry,8)
    pp=f.call(P+"private_tensor",s,node,inc)
    s,o,at,gi,oi,code,group,pp=f.req(f.cmp("ne",pp,f.c(0)),[s,o,at,gi,oi,code,group,pp],bad="error9",badargs=[s])
    dtype=f.get(s,pp,576)
    coefficient=f.val("u64","select",f.cmp("eq",code,f.c(2)),f.get(s,group,24),f.get(s,group))
    values=[f.c(1),f.c(1),f.c(1),f.op("int.sub.wrap",code,f.c(1)),gi,oi,dtype,coefficient]
    for i,value in enumerate(values):f.put(o,at,8*i,value)
    f.ret(f.c(64));return f.finish()

def emit_response():
    f=F("try_emit_response",["mutbuf","mutbuf"]+["u64"]*3);s,o,at,value,length=f.args
    status=f.get(s,f.c(0));bad=f.cmp("ne",status,f.c(0))
    value=f.val("u64","select",bad,f.c(0),value)
    length=f.val("u64","select",bad,f.c(0),length)
    for off,word in ((0,f.c(72)),(8,status),(16,value),(24,length)):f.put(o,at,off,word)
    f.ret(f.op("int.add.wrap",f.at(at,32),length));return f.finish()

def captured_command():
    f=F("try_command",["readbuf","mutbuf","mutbuf"]+["u64"]*3);r,o,s,rec,at,floor=f.args
    clean=f.cmp("eq",f.get(s,f.c(0)),f.c(0))
    r,o,s,rec,at=f.req(clean,[r,o,s,rec,at],bad="failed",badargs=[s,o,at])
    capacity=f.call("rankn_response_space",s,o,at,f.c(64))
    r,o,s,rec,at=f.req(f.cmp("eq",capacity,f.c(1)),[r,o,s,rec,at],bad="failed",badargs=[s,o,at])
    valid=f.both(f.cmp("eq",f.call("getr",r,rec),f.c(72)),
        f.cmp("eq",f.call("getr",r,f.at(rec,16)),f.c(1)))
    for off in (24,32,40,48,56):
        valid=f.both(valid,f.cmp("eq",f.call("getr",r,f.at(rec,off)),f.c(0)))
    r,o,s,rec,at=f.req(valid,[r,o,s,rec,at],bad="invalid",badargs=[s,o,at])
    opt=f.call("getr",r,f.at(rec,8));start=f.get(s,f.c(8))
    result=f.call(P+"try_step",s,opt)
    s,o,at,opt,start,result=f.req(f.cmp("ne",result,f.c(0)),[s,o,at,opt,start,result],bad="internal",badargs=[s,o,at])
    finished=f.call("finish_command",s,start)
    s,o,at,opt,result=f.req(f.cmp("eq",finished,f.c(1)),[s,o,at,opt,result],bad="internal",badargs=[s,o,at])
    length=f.call(P+"try_payload",s,o,f.at(at,32),opt,result)
    s,o,at,result,length=f.req(f.cmp("eq",length,f.c(64)),[s,o,at,result,length],bad="internal",badargs=[s,o,at])
    value=f.val("u64","select",f.cmp("eq",result,f.c(1)),f.c(1),f.c(0))
    f.ret(f.call(P+"try_emit_response",s,o,at,value,length))
    for label,code in (("invalid",7),("internal",9)):
        s,o,at=f.block(label,["mutbuf","mutbuf","u64"])
        f.call("terror",s,f.c(code));f.jump("failed",[s,o,at])
    s,o,at=f.block("failed",["mutbuf","mutbuf","u64"])
    f.ret(f.call(P+"try_emit_response",s,o,at,f.c(0),f.c(0)))
    return f.finish()

def command():
    f=F("command",["readbuf","mutbuf","mutbuf"]+["u64"]*3);r,o,s,rec,at,floor=f.args
    caught=f.both(f.cmp("eq",f.call("getr",r,rec),f.c(72)),
        f.cmp("eq",f.call("getr",r,f.at(rec,16)),f.c(1)))
    f.br(caught,"caught",[r,o,s,rec,at,floor],"previous",[r,o,s,rec,at,floor])
    r,o,s,rec,at,floor=f.block("caught",["readbuf","mutbuf","mutbuf"]+["u64"]*3)
    f.ret(f.call(P+"try_command",r,o,s,rec,at,floor))
    r,o,s,rec,at,floor=f.block("previous",["readbuf","mutbuf","mutbuf"]+["u64"]*3)
    f.ret(f.call(P+"try_previous_command",r,o,s,rec,at,floor))
    return f.finish()


def publish():
    f=F("publish",["mutbuf","u64"]);s,node=f.args
    f.br(f.cmp("eq",node,f.c(0)),"zero",[],"previous",[s,node])
    s,node=f.block("previous",["mutbuf","u64"])
    f.ret(f.call(P+"try_previous_publish",s,node))
    return f.finish()

def authored():
    changed=[command(),state_inventory(),publish()]
    added=[update(),weight_gradient(),finish_update(),release_optional(),dispose_plan(),
           catch_group(),payload(),emit_response(),captured_command()]
    def table(items):
        return {text.split("(",1)[0].removeprefix("fn "):text.encode() for text in items}
    return table(changed),table(added)

def main():
    changed,added=authored()
    (HERE/"changes.hepta").write_bytes(b"".join(changed.values()))
    (HERE/"kernels.hepta").write_bytes(b"".join(added.values()))
if __name__=="__main__":main()
