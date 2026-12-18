#!/usr/bin/env python3
"""Whole-function reversible public dispatch for the class-index HIA kernels."""
import hashlib
import importlib.util
import json
from pathlib import Path

def need(v,m):
    if not v: raise ValueError(m)
def pin(raw):
    if isinstance(raw,str):raw=raw.encode()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load_emit():
    p=Path(__file__).with_name("emit.py")
    spec=importlib.util.spec_from_file_location("classnll_source_emit",p)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def derive(old):
    E=load_emit();D=E.load_dsl();F,args=D.Function,D.args;P=E.PREFIX
    new={};replaced={};inverses=[]
    def add(f):
        body=f.done();need(f.name not in old and f.name not in new,"fresh HIA function")
        new[f.name]=body
    def wrap(name,f):
        original="fn "+f.name+"(";target="fn "+name+"("
        body=f.done();need(body.count(original)==1,"whole wrapper declaration")
        replaced[name]=body.replace(original,target,1)
    def clone(name,suffix,edits=()):
        original=old[name];body=original;target=P+suffix;changes=[]
        for before,after in [("fn "+name+"(","fn "+target+"("),*edits]:
            count=body.count(before)
            need(count>0 and before!=after and after not in body,"unambiguous whole alias inverse")
            body=body.replace(before,after);changes.append(dict(before=before,after=after,count=count))
        recovered=body
        for e in reversed(changes):
            need(recovered.count(e["after"])==e["count"],"all exact inverse occurrences")
            recovered=recovered.replace(e["after"],e["before"])
        need(recovered==original and target not in old and target not in new,"entire original recovered")
        new[target]=body
        inverses.append(dict(original=name,derived=target,original_pin=pin(original),
                             derived_pin=pin(body),edits=changes,complete_original_inverse=True))
    def zero(f,label="zero"):
        f.block(label,[]);f.ret(f.const(0))
    for name in ("cross_entropy_probs","partial_apply_node","partial_check_node","gradient_direct","command","incoming_describe"):
        clone(name,"previous_"+name)
    clone("rankn_f32_binary_emit_response","nll_response",
          [('v6:u64 = const() {"value":164}','v6:u64 = const() {"value":63270}')])
    clone("rankn_f32_binary_emit_response","ce_response",
          [('v6:u64 = const() {"value":164}','v6:u64 = const() {"value":63271}')])

    f=F("probability_or_class",args("s","logits","target"));s,x,t=f.start
    f.branch(f.op("compare.ne",f.call("valid_f32",s,x),f.const(0)),"target",[s,x,t],"zero",[])
    s,x,t=f.block("target",args("s","logits","target"))
    f.branch(f.op("compare.ne",f.call("valid",s,t),f.const(0)),"dtype",[s,x,t],"zero",[])
    s,x,t=f.block("dtype",args("s","logits","target"))
    f.branch(f.op("compare.eq",f.call("tensor_dtype",s,t),f.const(2)),
             "classes",[s,x,t],"previous",[s,x,t])
    s,x,t=f.block("classes",args("s","logits","target"))
    f.ret(f.own("cross_entropy",s,x,t,f.const(1),f.const((1<<64)-100)))
    s,x,t=f.block("previous",args("s","logits","target"))
    rank=f.load(s,f.call("dptr",s,x))
    f.branch(f.op("compare.eq",rank,f.const(1)),"rank1",[s,x,t],"rank2_previous",[s,x,t])
    s,x,t=f.block("rank1",args("s","logits","target"))
    f.ret(f.own("probability_rank1",s,x,t))
    s,x,t=f.block("rank2_previous",args("s","logits","target"))
    f.ret(f.own("previous_cross_entropy_probs",s,x,t))
    zero(f);wrap("cross_entropy_probs",f)

    f=F("apply",args("s","node"));s,node=f.start
    kind=f.load(s,f.call("dptr",s,node),40)
    f.branch(f.op("compare.eq",kind,f.const(E.GRAPH_KIND)),"nll",[s,node],"previous",[s,node])
    s,node=f.block("nll",args("s","node"));f.ret(f.own("backward",s,node))
    s,node=f.block("previous",args("s","node"));f.ret(f.own("previous_partial_apply_node",s,node))
    wrap("partial_apply_node",f)

    f=F("check",args("s","node"));s,node=f.start
    original=f.own("previous_partial_check_node",s,node)
    f.branch(f.op("compare.ne",original,f.const(0)),"kind",[s,node,original],"zero",[])
    s,node,original=f.block("kind",args("s","node","original"))
    kind=f.load(s,f.call("dptr",s,node),40)
    f.branch(f.op("compare.eq",kind,f.const(E.GRAPH_KIND)),"nll",[s,node],"done",[original])
    s,node=f.block("nll",args("s","node"));f.ret(f.own("backward_check",s,node))
    original,=f.block("done",args("original"));f.ret(original)
    zero(f);wrap("partial_check_node",f)

    f=F("direct",args("s","node","parent"));s,node,parent=f.start
    kind=f.load(s,f.call("dptr",s,node),40)
    f.branch(f.op("compare.eq",kind,f.const(E.GRAPH_KIND)),"nll",[],"previous",[s,node,parent])
    f.block("nll",[]);f.ret(f.const(1))
    s,node,parent=f.block("previous",args("s","node","parent"))
    f.ret(f.own("previous_gradient_direct",s,node,parent));wrap("gradient_direct",f)


    # Only the actual first input edge of a successful NLL description produces
    # a fresh computed contribution. Keep every original layout and Owner check.
    f=F("incoming",args("s","node","target","edge"));s,node,target,edge=f.start
    original=f.own("previous_incoming_describe",s,node,target,edge)
    f.branch(f.op("compare.ne",original,f.const(0)),
             "kind",[s,node,target,edge,original],"zero",[])
    s,node,target,edge,original=f.block("kind",args("s","node","target","edge","original"))
    p=f.call("dptr",s,node)
    f.branch(f.op("compare.eq",f.load(s,p,40),f.const(E.GRAPH_KIND)),
             "owned",[s,node,target,edge,original],"done",[original])
    s,node,target,edge,original=f.block("owned",args("s","node","target","edge","original"))
    p=f.call("dptr",s,node)
    correct=f.op("bool.and",f.op("compare.eq",edge,f.const(0)),
                 f.op("compare.eq",target,f.load(s,p,48)))
    f.branch(correct,"classify",[s,original],"bad",[s])
    s,original=f.block("classify",args("s","original"))
    f.call("putw",s,f.const(3848),f.const(2))
    f.ret(original)
    original,=f.block("done",args("original"));f.ret(original)
    s,=f.block("bad",args("s"));f.ret(f.call("terror",s,f.const(9)))
    zero(f);wrap("incoming_describe",f)


    clone("native_softmax_exact_fma132","log_fnma",[
        ('  computed:u64 = call(oa,ob,oc) {"function":"fmaf"}',
         '  negative_sign:u64 = const() {"value":2147483648}\\n  negative_a:u64 = bit.xor(oa,negative_sign)\\n  computed:u64 = call(negative_a,ob,oc) {"function":"fmaf"}'.replace('\\n','\n'))])
    clone("native_softmax_backward_log_value_f32","log_value",[
        ('  sign:u64 = const() {"value":2147483648}\\n  negative_exp:u64 = bit.xor(fe,sign)\\n  fused_result:u64 = call(negative_exp,fs,fg) {"function":"fmaf"}'.replace('\\n','\n'),
         '  fused_result:u64 = call(fe,fs,fg) {"function":"'+P+'log_fnma"}'),
        ('"function":"mulf"','"function":"native_softmax_exact_mul"'),
        ('"function":"subf"','"function":"native_softmax_exact_sub"')])
    # These two calls occur only in the existing logarithmic branch b11.
    name="back_softmax_group";original=old[name];body=original;changes=[]
    for before,after in [
        ('"function":"expf"','"function":"'+P+'log_exp_payload"'),
        ('"function":"native_softmax_backward_log_value_f32"','"function":"'+P+'log_value"')]:
        need(body.count(before)==1 and after not in body,"unique complete logarithmic branch call")
        body=body.replace(before,after,1);changes.append(dict(before=before,after=after,count=1))
    recovered=body
    for e in reversed(changes):recovered=recovered.replace(e["after"],e["before"])
    need(recovered==original,"entire original softmax group recovered")
    replaced[name]=body
    inverses.append(dict(original=name,derived=name,original_pin=pin(original),derived_pin=pin(body),
        edits=changes,complete_original_inverse=True,kind="whole_body_logarithmic_branch_repair"))

    # Extended wire record: opcode,version=1,input,target,reduction,ignore,0,0.
    # Original frame validation, output buffer bounds, publication and complete
    # finish_command GC remain actual calls. No host-side payload substitution.
    f=F("wire",args("r","o","s","rec","at","floor"));r,o,s,rec,at,floor=f.start
    op=f.call("getr",r,rec)
    space=f.call("rankn_response_space",s,o,at,f.const(0))
    f.branch(f.op("compare.ne",space,f.const(0)),"header",[r,o,s,rec,at,op],"no_space",[at])
    r,o,s,rec,at,op=f.block("header",args("r","o","s","rec","at","op"))
    version=f.call("getr",r,f.at(rec,8))
    tail=f.op("bit.or",f.call("getr",r,f.at(rec,48)),f.call("getr",r,f.at(rec,56)))
    okay=f.op("bool.and",f.op("compare.eq",version,f.const(1)),f.op("compare.eq",tail,f.const(0)))
    f.branch(okay,"input",[r,o,s,rec,at,op],"format",[s,o,at,op])
    r,o,s,rec,at,op=f.block("input",args("r","o","s","rec","at","op"))
    start=f.load(s,f.const(8))
    x=f.call("wire_node",r,s,f.at(rec,16))
    f.branch(f.op("compare.ne",x,f.const(0)),"target",[r,o,s,rec,at,op,start,x],"failed",[s,o,at,op])
    r,o,s,rec,at,op,start,x=f.block("target",args("r","o","s","rec","at","op","startnode","input"))
    t=f.call("wire_node",r,s,f.at(rec,24))
    f.branch(f.op("compare.ne",t,f.const(0)),"kernel",[r,o,s,rec,at,op,start,x,t],"failed",[s,o,at,op])
    r,o,s,rec,at,op,start,x,t=f.block("kernel",args("r","o","s","rec","at","op","startnode","input","target"))
    red,ig=f.call("getr",r,f.at(rec,32)),f.call("getr",r,f.at(rec,40))
    f.branch(f.op("compare.eq",op,f.const(63270)),"nll",[s,o,at,op,start,x,t,red,ig],
             "ce",[s,o,at,op,start,x,t,red,ig])
    names=("s","o","at","op","startnode","input","target","reduction","ignore")
    s,o,at,op,start,x,t,red,ig=f.block("nll",args(*names))
    out=f.own("nll",s,x,t,red,ig);f.jump("publish",[s,o,at,op,start,out])
    s,o,at,op,start,x,t,red,ig=f.block("ce",args(*names))
    out=f.own("cross_entropy",s,x,t,red,ig);f.jump("publish",[s,o,at,op,start,out])
    s,o,at,op,start,out=f.block("publish",args("s","o","at","op","startnode","out"))
    f.branch(f.op("compare.ne",out,f.const(0)),"promote",[s,o,at,op,start,out],"failed",[s,o,at,op])
    s,o,at,op,start,out=f.block("promote",args("s","o","at","op","startnode","out"))
    published=f.call("publish_tensor",s,out)
    f.branch(f.op("compare.ne",published,f.const(0)),"finish",[s,o,at,op,start,out],"failed",[s,o,at,op])
    s,o,at,op,start,out=f.block("finish",args("s","o","at","op","startnode","out"))
    handle=f.call("rankn_created_result",s,out,start)
    f.jump("response",[s,o,at,op,handle])
    s,o,at,op=f.block("format",args("s","o","at","op"))
    f.call("terror",s,f.const(7));f.jump("failed",[s,o,at,op])
    s,o,at,op=f.block("failed",args("s","o","at","op"))
    f.jump("response",[s,o,at,op,f.const(0)])
    s,o,at,op,handle=f.block("response",args("s","o","at","op","handle"))
    f.branch(f.op("compare.eq",op,f.const(63270)),"nll_response",[s,o,at,handle],"ce_response",[s,o,at,handle])
    s,o,at,handle=f.block("nll_response",args("s","o","at","handle"))
    f.ret(f.own("nll_response",s,o,at,handle,f.const(0)))
    s,o,at,handle=f.block("ce_response",args("s","o","at","handle"))
    f.ret(f.own("ce_response",s,o,at,handle,f.const(0)))
    at,=f.block("no_space",args("at"));f.ret(at);add(f)

    f=F("command",args("r","o","s","rec","at","floor"));r,o,s,rec,at,floor=f.start
    op=f.call("getr",r,rec)
    selected=f.op("bool.or",f.op("compare.eq",op,f.const(63270)),f.op("compare.eq",op,f.const(63271)))
    f.branch(selected,"new",[r,o,s,rec,at,floor],"previous",[r,o,s,rec,at,floor])
    r,o,s,rec,at,floor=f.block("new",args("r","o","s","rec","at","floor"))
    f.ret(f.own("wire",r,o,s,rec,at,floor))
    r,o,s,rec,at,floor=f.block("previous",args("r","o","s","rec","at","floor"))
    f.ret(f.own("previous_command",r,o,s,rec,at,floor));wrap("command",f)
    need(len(new)==11 and len(replaced)==7,"ten complete aliases and one wire dispatcher; seven whole replacements")
    return new,replaced,inverses
