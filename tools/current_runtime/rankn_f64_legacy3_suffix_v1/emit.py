#!/usr/bin/env python3
"""Add bounded legacy opcode3 access to the already implemented F64 rank-N suffix graph."""
import hashlib
PREFIX = "ranknf64legacy3_"
def pin(value):
    raw = value.encode() if isinstance(value,str) else value
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def emit(B,old):
    B.PREFIX=PREFIX
    F,args,result=B.Function,B.args,B.result
    new,replaced,inverses={},{},[]
    def wrap(name,f):
        alias=PREFIX+"previous_"+name
        before="fn "+name+"("
        after="fn "+alias+"("
        original=old[name]
        if original.count(before)!=1 or after in original or alias in old:
            raise ValueError("whole unique fallback "+name)
        preserved=original.replace(before,after,1)
        body=f.done().replace("fn "+f.name+"(",before,1)
        if alias not in body or preserved.replace(after,before,1)!=original:
            raise ValueError("whole fallback inverse "+name)
        new[alias]=preserved
        replaced[name]=body
        inverses.append(dict(name=name,alias=alias,original=pin(original),derived=pin(body),
            complete_original=original,whole_fallback_inverse=True))
    f=F("argument_dispatch",args("s","opcode","position","handle"))
    s,opcode,position,handle=f.start
    selected=f.op("bool.and",f.op("compare.eq",opcode,f.const(3)),
                               f.op("compare.eq",position,f.const(2)))
    f.branch(selected,"lookup",[s,opcode,position,handle],"previous",[s,opcode,position,handle])
    s,opcode,position,handle=f.block("lookup",args("s","opcode","position","handle"))
    node=f.call("rankn_previous_public_node",s,handle)
    f.branch(f.op("compare.ne",node,f.const(0)),"graph",[s,opcode,position,handle,node],"zero",[])
    s,opcode,position,handle,node=f.block("graph",args("s","opcode","position","handle","node"))
    accepted=f.call("ranknf64suffix_graph",s,node)
    f.branch(f.op("compare.eq",accepted,f.const(1)),"done",[node],"previous",[s,opcode,position,handle])
    node,=f.block("done",args("node"));f.ret(node)
    s,opcode,position,handle=f.block("previous",args("s","opcode","position","handle"))
    f.ret(f.own("previous_command_argument",s,opcode,position,handle))
    result(f,"zero",0);wrap("command_argument",f)
    f=F("unary_dispatch",args("s","operation","node"))
    s,operation,node=f.start
    selected=f.op("bool.or",f.op("compare.eq",operation,f.const(14)),
                              f.op("compare.eq",operation,f.const(15)))
    f.branch(selected,"graph",[s,operation,node],"previous",[s,operation,node])
    s,operation,node=f.block("graph",args("s","operation","node"))
    accepted=f.call("ranknf64suffix_graph",s,node)
    f.branch(f.op("compare.eq",accepted,f.const(1)),"make",[s,operation,node],"previous",[s,operation,node])
    s,operation,node=f.block("make",args("s","operation","node"))
    f.ret(f.call("ranknf64suffix_make",s,node,operation))
    s,operation,node=f.block("previous",args("s","operation","node"))
    f.ret(f.own("previous_unary",s,operation,node))
    wrap("unary",f)
    # The shared legacy response writer publishes through int64mm2962_publish.
    # Its old high-rank branch selects opcode32 only; accept only an already
    # validated unary suffix result for opcode3, with the full old fallback.
    f=F("publish_dispatch",args("s","node","opcode"))
    s,node,opcode=f.start
    f.branch(f.op("compare.eq",opcode,f.const(3)),"graph",[s,node,opcode],"previous",[s,node,opcode])
    s,node,opcode=f.block("graph",args("s","node","opcode"))
    accepted=f.call("ranknf64suffix_chain",s,node)
    f.branch(f.op("compare.eq",accepted,f.const(1)),"publish",[s,node],"previous",[s,node,opcode])
    s,node=f.block("publish",args("s","node"))
    f.ret(f.call("ranknmmad3128_publish",s,node))
    s,node,opcode=f.block("previous",args("s","node","opcode"))
    f.ret(f.own("previous_int64mm2962_publish",s,node,opcode))
    wrap("int64mm2962_publish",f)
    return new,replaced,inverses
