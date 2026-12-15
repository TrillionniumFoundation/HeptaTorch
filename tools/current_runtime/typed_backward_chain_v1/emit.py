#!/usr/bin/env python3
"""Author bounded typed op44 multilevel backward as native HIA SSA."""
from pathlib import Path
import json

P = "tb221_"

class F:
    def __init__(self, name, types):
        self.name = P + name
        self.i = 0
        self.types = {}
        self.rows = []
        self.targets = set()
        self.defined = set()
        self.args = self.block("start", types, first=True)
    def fresh(self, typ):
        v = "b" + str(self.i); self.i += 1; self.types[v] = typ; return v
    def block(self, name, types=(), first=False):
        self.defined.add(name)
        vs = [self.fresh(t) for t in types]
        args = ",".join(v + ":" + self.types[v] for v in vs)
        if first:
            self.rows.append("fn " + self.name + "(" + args + ") -> (u64) effects(read,write,trap) entry(start)")
        self.rows.append("block " + name + "(" + args + ")")
        return vs
    def val(self, typ, op, *args, attrs=None):
        v = self.fresh(typ)
        text = "  " + v + ":" + typ + " = " + op + "(" + ",".join(args) + ")"
        if attrs is not None: text += " " + json.dumps(attrs, separators=(",", ":"))
        self.rows.append(text); return v
    def c(self, n): return self.val("u64", "const", attrs={"value":n})
    def call(self, name, *args): return self.val("u64", "call", *args, attrs={"function":name})
    def op(self, name, a, b): return self.val("u64", name, a, b)
    def cmp(self, name, a, b): return self.val("bool", "compare."+name, a, b)
    def both(self, *xs):
        result = xs[0]
        for x in xs[1:]: result = self.val("bool", "bool.and", result, x)
        return result
    def either(self, a, b): return self.val("bool", "bool.or", a, b)
    def at(self, p, n): return self.op("int.add.wrap", p, self.c(n))
    def get(self, s, p, n=0): return self.call("getw", s, self.at(p,n)) if n else self.call("getw",s,p)
    def put(self, s, p, n, v): return self.call("putw",s,self.at(p,n),v)
    def br(self, cond, yes, ya, no, na):
        self.targets.update((yes,no))
        self.rows.append("  branch "+cond+" "+yes+"("+",".join(ya)+") "+no+"("+",".join(na)+")")
    def jump(self, name, args=()):
        self.targets.add(name); self.rows.append("  jump "+name+"("+",".join(args)+")")
    def req(self, cond, carry, bad="zero", badargs=()):
        name="ok"+str(self.i)
        self.br(cond,name,carry,bad,badargs)
        return self.block(name,[self.types[x] for x in carry])
    def ret(self, x): self.rows.append("  ret("+x+")")
    def finish(self):
        for name in sorted(self.targets - self.defined):
            if name in ("zero","yes"):
                self.block(name); self.ret(self.c(1 if name=="yes" else 0))
            elif name.startswith("error"):
                s, = self.block(name,["mutbuf"]); self.ret(self.call("terror",s,self.c(int(name[5:]))))
            else: raise ValueError(("undefined block",self.name,name))
        return "\n".join(self.rows)+"\nend\n"

MAGIC = 0x4849414348323231

def build():
    out=[]
    f=F("metadata",["mutbuf","u64"]);s,x=f.args
    ok=f.both(f.cmp("gt",x,f.c(0)),f.cmp("lt",x,f.get(s,f.c(8))))
    s,x=f.req(ok,[s,x])
    p=f.call("dptr",s,x)
    ok=f.both(f.cmp("eq",f.get(s,p,304),f.c(1)),
        f.cmp("gt",f.get(s,p),f.c(4)),f.cmp("le",f.get(s,p),f.c(64)),
        f.cmp("eq",f.get(s,p,40),f.c(44)))
    s,x,p=f.req(ok,[s,x,p])
    h=f.get(s,p,272);m=f.call("private_hold",s,h,f.c(64))
    s,x,p,m=f.req(f.cmp("ne",m,f.c(0)),[s,x,p,m])
    ok=f.both(f.cmp("eq",f.get(s,m),f.c(MAGIC)),f.cmp("eq",f.get(s,m,8),f.c(1)),
        f.cmp("eq",f.get(s,m,16),x),f.cmp("eq",f.get(s,m,24),f.get(s,p,320)),
        f.cmp("eq",f.get(s,m,32),f.get(s,p,48)),
        f.cmp("eq",f.get(s,m,56),f.get(s,p,640)))
    f.ret(f.val("u64","select",ok,m,f.c(0)));out.append(f.finish())

    f=F("contiguous",["mutbuf","u64"]);s,x=f.args
    p=f.call("dptr",s,x);n=f.get(s,p,8);r=f.get(s,p)
    ok=f.both(f.cmp("gt",r,f.c(4)),f.cmp("le",r,f.c(64)),
        f.cmp("gt",n,f.c(0)),f.cmp("le",n,f.c(262144)))
    s,x,r=f.req(ok,[s,x,r])
    ok=f.call("u1555_rankn_typed_view_vjp_base_contiguous",s,x)
    s,x,r=f.req(f.cmp("eq",ok,f.c(1)),[s,x,r])
    strides=f.call("rankn_stride_base",s,x)
    f.jump("loop",[s,strides,r,f.c(0)])
    s,strides,r,i=f.block("loop",["mutbuf"]+["u64"]*3)
    f.br(f.cmp("lt",i,r),"axis",[s,strides,r,i],"yes",[])
    s,strides,r,i=f.block("axis",["mutbuf"]+["u64"]*3)
    step=f.get(s,f.op("int.add.wrap",strides,f.op("int.mul.wrap",i,f.c(8))))
    s,strides,r,i=f.req(f.both(f.cmp("gt",step,f.c(0)),
        f.cmp("le",step,f.c(9223372036854775807))),[s,strides,r,i])
    f.jump("loop",[s,strides,r,f.op("int.add.wrap",i,f.c(1))]);out.append(f.finish())

    f=F("leaf_valid",["mutbuf","u64"]);s,x=f.args
    valid=f.call("u1542_rankn_adview_base_valid",s,x)
    s,x=f.req(f.cmp("eq",valid,f.c(1)),[s,x])
    valid=f.call(P+"contiguous",s,x)
    s,x=f.req(f.cmp("eq",valid,f.c(1)),[s,x])
    p=f.call("dptr",s,x);storage=f.call("so_storage_live",s,f.get(s,p,216))
    length=f.call("so_uget",s,f.at(storage,24))
    ok=f.both(f.cmp("eq",f.get(s,p,232),f.c(0)),
        f.cmp("eq",length,f.op("int.mul.wrap",f.get(s,p,8),f.c(2))),
        f.cmp("eq",f.op("bit.or",f.get(s,p,424),f.get(s,p,432)),f.c(0)))
    f.ret(f.val("u64","select",ok,f.c(1),f.c(0)));out.append(f.finish())

    f=F("view_meta",["mutbuf","u64"]);s,x=f.args
    valid=f.call(P+"view_layout",s,x)
    s,x=f.req(f.cmp("eq",valid,f.c(1)),[s,x])
    m=f.call(P+"metadata",s,x)
    s,x,m=f.req(f.cmp("ne",m,f.c(0)),[s,x,m])
    p=f.call("dptr",s,x);depth=f.get(s,m,48)
    ok=f.both(f.cmp("gt",depth,f.c(0)),f.cmp("le",depth,f.c(64)),
        f.cmp("lt",f.get(s,p,208),f.get(s,f.c(8))),
        f.cmp("eq",f.op("bit.or",f.get(s,p,424),f.get(s,p,432)),f.c(0)))
    f.ret(f.val("u64","select",ok,m,f.c(0)));out.append(f.finish())

    f=F("contains",["mutbuf","u64","u64"]);s,parent,child=f.args
    a=f.call(P+"contiguous",s,parent);b=f.call(P+"contiguous",s,child)
    s,parent,child=f.req(f.both(f.cmp("eq",a,f.c(1)),f.cmp("eq",b,f.c(1))),[s,parent,child])
    pp=f.call("dptr",s,parent);cp=f.call("dptr",s,child)
    po=f.get(s,pp,232);co=f.get(s,cp,232);pn=f.get(s,pp,8);cn=f.get(s,cp,8)
    ok=f.both(f.cmp("ge",co,po),
        f.cmp("eq",f.op("bit.and",f.op("bit.or",po,co),f.c(1)),f.c(0)),
        f.cmp("eq",f.get(s,pp,576),f.get(s,cp,576)),
        f.cmp("eq",f.get(s,pp,216),f.get(s,cp,216)),
        f.cmp("eq",f.get(s,pp,224),f.get(s,cp,224)))
    s,po,co,pn,cn=f.req(ok,[s,po,co,pn,cn])
    delta=f.op("int.div.checked",f.op("int.sub.wrap",co,po),f.c(2))
    delta,pn,cn=f.req(f.cmp("le",delta,pn),[delta,pn,cn])
    inside=f.cmp("le",cn,f.op("int.sub.wrap",pn,delta))
    f.ret(f.val("u64","select",inside,f.c(1),f.c(0)));out.append(f.finish())

    f=F("chain_leaf",["mutbuf","u64","u64"]);s,x,strict=f.args
    m=f.call(P+"view_meta",s,x)
    s,x,strict,m=f.req(f.cmp("ne",m,f.c(0)),[s,x,strict,m])
    p=f.call("dptr",s,x);leaf=f.get(s,p,640);depth=f.get(s,m,48)
    f.jump("loop",[s,x,leaf,depth,strict])
    s,x,leaf,depth,strict=f.block("loop",["mutbuf"]+["u64"]*4)
    m=f.call(P+"view_meta",s,x)
    s,x,leaf,depth,strict,m=f.req(f.cmp("ne",m,f.c(0)),[s,x,leaf,depth,strict,m])
    p=f.call("dptr",s,x);parent=f.get(s,p,48)
    ok=f.both(f.cmp("eq",f.get(s,m,48),depth),f.cmp("eq",f.get(s,p,640),leaf),
        f.either(f.cmp("eq",strict,f.c(0)),f.cmp("eq",f.get(s,p,656),f.call("tversion",s,x))))
    s,x,leaf,depth,strict,m,p,parent=f.req(ok,[s,x,leaf,depth,strict,m,p,parent])
    pp=f.call("rankn_previous_private_tensor",s,parent,f.get(s,m,40))
    s,x,leaf,depth,strict,m,p,parent,pp=f.req(f.cmp("ne",pp,f.c(0)),[s,x,leaf,depth,strict,m,p,parent,pp])
    ok=f.both(f.cmp("lt",f.get(s,pp,320),f.get(s,p,320)),f.cmp("gt",f.get(s,pp,208),f.c(0)),
        f.cmp("eq",f.call("u1542_rankn_adview_header_valid",s,parent),f.c(1)))
    s,x,leaf,depth,strict,parent=f.req(ok,[s,x,leaf,depth,strict,parent])
    inside=f.call(P+"contains",s,parent,x)
    s,leaf,depth,strict,parent=f.req(f.cmp("eq",inside,f.c(1)),[s,leaf,depth,strict,parent])
    f.br(f.cmp("eq",depth,f.c(1)),"leaf",[s,leaf,parent],"next",[s,leaf,depth,strict,parent])
    s,leaf,parent=f.block("leaf",["mutbuf","u64","u64"])
    ok=f.both(f.cmp("eq",leaf,parent),f.cmp("eq",f.call(P+"leaf_valid",s,leaf),f.c(1)))
    f.ret(f.val("u64","select",ok,leaf,f.c(0)))
    s,leaf,depth,strict,parent=f.block("next",["mutbuf"]+["u64"]*4)
    s,leaf,depth,strict,parent=f.req(f.both(f.cmp("gt",depth,f.c(1)),f.cmp("ne",parent,leaf)),
        [s,leaf,depth,strict,parent])
    f.jump("loop",[s,parent,leaf,f.op("int.sub.wrap",depth,f.c(1)),strict]);out.append(f.finish())

    f=F("source_leaf",["mutbuf","u64","u64"]);s,x,strict=f.args
    ok=f.call("u1542_rankn_adview_header_valid",s,x)
    s,x,strict=f.req(f.cmp("eq",ok,f.c(1)),[s,x,strict])
    p=f.call("dptr",s,x)
    f.br(f.cmp("eq",f.get(s,p,40),f.c(0)),"leaf",[s,x],"view",[s,x,strict])
    s,x=f.block("leaf",["mutbuf","u64"])
    ok=f.call(P+"leaf_valid",s,x);f.ret(f.val("u64","select",f.cmp("eq",ok,f.c(1)),x,f.c(0)))
    s,x,strict=f.block("view",["mutbuf","u64","u64"])
    f.ret(f.call(P+"chain_leaf",s,x,strict));out.append(f.finish())

    f=F("source_valid",["mutbuf","u64"]);s,x=f.args
    leaf=f.call(P+"source_leaf",s,x,f.c(0))
    f.ret(f.val("u64","select",f.cmp("ne",leaf,f.c(0)),f.c(1),f.c(0)));out.append(f.finish())

    f=F("lookup",["mutbuf","u64"]);s,h=f.args
    x=f.call("rankn_previous_public_node",s,h)
    s,x=f.req(f.cmp("ne",x,f.c(0)),[s,x])
    ok=f.call(P+"source_valid",s,x)
    s,x=f.req(f.cmp("eq",ok,f.c(1)),[s,x],bad="error7",badargs=[s])
    f.ret(x);out.append(f.finish())

    f=F("leaf_lookup",["mutbuf","u64"]);s,h=f.args
    x=f.call(P+"lookup",s,h)
    s,x=f.req(f.cmp("ne",x,f.c(0)),[s,x])
    p=f.call("dptr",s,x)
    s,x=f.req(f.cmp("eq",f.get(s,p,40),f.c(0)),[s,x],bad="error7",badargs=[s])
    f.ret(x);out.append(f.finish())

    f=F("create",["readbuf","mutbuf","u64","u64","u64"]);r,s,goff,glen,parent=f.args
    leaf=f.call(P+"source_leaf",s,parent,f.c(1))
    r,s,goff,glen,parent,leaf=f.req(f.cmp("ne",leaf,f.c(0)),[r,s,goff,glen,parent,leaf],bad="error7",badargs=[s])
    f.br(f.cmp("eq",leaf,parent),"first",[r,s,goff,glen,parent,leaf],"deeper",[r,s,goff,glen,parent,leaf])
    r,s,goff,glen,parent,leaf=f.block("first",["readbuf","mutbuf"]+["u64"]*4)
    f.jump("alias",[r,s,goff,glen,parent,leaf,f.c(1)])
    r,s,goff,glen,parent,leaf=f.block("deeper",["readbuf","mutbuf"]+["u64"]*4)
    m=f.call(P+"metadata",s,parent);depth=f.get(s,m,48)
    r,s,goff,glen,parent,leaf,depth=f.req(f.cmp("lt",depth,f.c(64)),[r,s,goff,glen,parent,leaf,depth],bad="error7",badargs=[s])
    f.jump("alias",[r,s,goff,glen,parent,leaf,f.op("int.add.wrap",depth,f.c(1))])
    r,s,goff,glen,parent,leaf,depth=f.block("alias",["readbuf","mutbuf"]+["u64"]*5)
    x=f.call(P+"alias_from_wire",r,s,goff,glen,f.c(0),f.c(0),parent)
    s,parent,leaf,depth,x=f.req(f.both(f.cmp("ne",x,f.c(0)),f.cmp("eq",f.get(s,f.c(0)),f.c(0))),[s,parent,leaf,depth,x])
    inside=f.call(P+"contains",s,parent,x)
    s,parent,leaf,depth,x=f.req(f.cmp("eq",inside,f.c(1)),[s,parent,leaf,depth,x],bad="error7",badargs=[s])
    retained=f.call("to_view_root_retain",s,x,leaf)
    s,parent,leaf,depth,x=f.req(f.cmp("eq",retained,f.c(1)),[s,parent,leaf,depth,x])
    p=f.call("dptr",s,x);f.put(s,p,32,f.c(1))
    recorded=f.call("record",s,x,f.c(44),parent,f.c(0))
    s,parent,leaf,depth,x,p=f.req(f.both(f.cmp("ne",recorded,f.c(0)),f.cmp("eq",f.get(s,f.c(0)),f.c(0))),[s,parent,leaf,depth,x,p])
    m=f.call("alloc",s,f.c(64));hold=f.get(s,f.c(80))
    s,parent,leaf,depth,x,p,m,hold=f.req(f.both(f.cmp("ne",m,f.c(0)),f.cmp("eq",f.get(s,f.c(0)),f.c(0))),[s,parent,leaf,depth,x,p,m,hold])
    pp=f.call("dptr",s,parent)
    for offset,value in ((0,f.c(MAGIC)),(8,f.c(1)),(16,x),(24,f.get(s,p,320)),(32,parent),(40,f.get(s,pp,320)),(48,depth),(56,leaf)):
        f.put(s,m,offset,value)
    f.put(s,p,272,hold)
    actual=f.call(P+"chain_leaf",s,x,f.c(1))
    s,x=f.req(f.cmp("eq",actual,leaf),[s,x],bad="error9",badargs=[s])
    f.ret(x);out.append(f.finish())

    f=F("vjp_admit",["mutbuf","u64","u64","u64"]);s,x,base,seed=f.args
    actual=f.call(P+"chain_leaf",s,x,f.c(1))
    s,x,base,seed=f.req(f.both(f.cmp("ne",actual,f.c(0)),f.cmp("eq",actual,base)),[s,x,base,seed],bad="error7",badargs=[s])
    ok=f.call("u1555_rankn_descriptor_valid",s,seed)
    s,x,base,seed=f.req(f.cmp("eq",ok,f.c(1)),[s,x,base,seed],bad="error7",badargs=[s])
    p=f.call("dptr",s,x);bp=f.call("dptr",s,base);sp=f.call("dptr",s,seed)
    ok=f.both(f.cmp("eq",f.get(s,p,576),f.get(s,sp,576)),
        f.cmp("ne",f.get(s,bp,216),f.get(s,sp,216)),
        f.cmp("ne",f.get(s,bp,224),f.get(s,sp,224)),
        f.cmp("eq",f.get(s,p,8),f.get(s,sp,8)),
        f.cmp("eq",f.call("u1555_rankn_typed_view_vjp_same_shape",s,x,seed),f.c(1)),
        f.cmp("gt",f.call("u1555_rankn_typed_view_vjp_available",s,seed),f.c(0)))
    s,=f.req(ok,[s],bad="error7",badargs=[s])
    f.ret(f.c(1));out.append(f.finish())

    f=F("descriptor_valid",["mutbuf","u64"]);s,x=f.args
    leaf=f.call(P+"chain_leaf",s,x,f.c(0))
    f.ret(f.val("u64","select",f.cmp("ne",leaf,f.c(0)),f.c(1),f.c(0)));out.append(f.finish())

    f=F("tensor_release",["mutbuf","u64"]);s,x=f.args
    m=f.call(P+"metadata",s,x)
    f.br(f.cmp("ne",m,f.c(0)),"tagged",[s,x],"previous",[s,x])
    s,x=f.block("tagged",["mutbuf","u64"]);p=f.call("dptr",s,x)
    f.br(f.cmp("gt",f.get(s,p,208),f.c(0)),"yes",[],"previous",[s,x])
    s,x=f.block("previous",["mutbuf","u64"]);f.ret(f.call(P+"previous_tensor_row_release",s,x));out.append(f.finish())

    f=F("command",["readbuf","mutbuf","mutbuf","u64","u64","u64"]);r,o,s,rec,at,floor=f.args
    space=f.call("rankn_response_space",s,o,at,f.c(0))
    r,o,s,rec,at,floor=f.req(f.cmp("eq",space,f.c(1)),[r,o,s,rec,at,floor],bad="failed",badargs=[s,o,at])
    version=f.call("getr",r,f.at(rec,8));action=f.call("getr",r,f.at(rec,16))
    handle=f.call("getr",r,f.at(rec,24));a=f.call("getr",r,f.at(rec,32));b=f.call("getr",r,f.at(rec,40))
    reserved=f.op("bit.or",f.call("getr",r,f.at(rec,48)),f.call("getr",r,f.at(rec,56)))
    ok=f.both(f.cmp("eq",version,f.c(1)),f.cmp("eq",reserved,f.c(0)),
        f.cmp("ge",action,f.c(1)),f.cmp("le",action,f.c(10)))
    r,o,s,at,floor,action,handle,a,b=f.req(ok,[r,o,s,at,floor,action,handle,a,b],bad="format",badargs=[s,o,at])
    f.br(f.cmp("eq",action,f.c(7)),"create",[r,o,s,at,floor,handle,a,b],"classify",[o,s,at,action,handle,a,b])
    r,o,s,at,floor,handle,goff,glen=f.block("create",["readbuf","mutbuf","mutbuf"]+["u64"]*5)
    ok=f.call("rankn_wire_range",r,goff,glen,floor)
    r,o,s,at,handle,goff,glen=f.req(f.cmp("eq",ok,f.c(1)),[r,o,s,at,handle,goff,glen],bad="format",badargs=[s,o,at])
    parent=f.call(P+"lookup",s,handle)
    r,o,s,at,parent,goff,glen=f.req(f.cmp("ne",parent,f.c(0)),[r,o,s,at,parent,goff,glen],bad="failed",badargs=[s,o,at])
    start=f.get(s,f.c(8));x=f.call(P+"create",r,s,goff,glen,parent)
    result=f.call("rankn_created_result",s,x,start)
    f.ret(f.call(P+"emit_response",s,o,at,result,f.c(0)))

    o,s,at,action,handle,a,b=f.block("classify",["mutbuf","mutbuf"]+["u64"]*5)
    f.br(f.cmp("eq",action,f.c(1)),"backward",[o,s,at,handle,a,b],"access",[o,s,at,action,handle,a,b])
    o,s,at,handle,seed,keep=f.block("backward",["mutbuf","mutbuf"]+["u64"]*4)
    o,s,at,handle,seed=f.req(f.cmp("eq",keep,f.c(1)),[o,s,at,handle,seed],bad="format",badargs=[s,o,at])
    root=f.call(P+"lookup",s,handle)
    o,s,at,root,seed=f.req(f.cmp("ne",root,f.c(0)),[o,s,at,root,seed],bad="failed",badargs=[s,o,at])
    sn=f.call("u1555_rankn_lookup",s,seed)
    o,s,at,root,sn=f.req(f.cmp("ne",sn,f.c(0)),[o,s,at,root,sn],bad="failed",badargs=[s,o,at])
    start=f.get(s,f.c(8));res=f.call(P+"backward",s,root,sn)
    o,s,at,start=f.req(f.cmp("eq",res,f.c(1)),[o,s,at,start],bad="failed",badargs=[s,o,at])
    finished=f.call("finish_command",s,start)
    f.ret(f.call(P+"emit_response",s,o,at,finished,f.c(0)))

    o,s,at,action,handle,a,b=f.block("access",["mutbuf","mutbuf"]+["u64"]*5)
    o,s,at,action,handle=f.req(f.cmp("eq",f.op("bit.or",a,b),f.c(0)),[o,s,at,action,handle],bad="format",badargs=[s,o,at])
    leafaction=f.either(f.cmp("eq",action,f.c(2)),f.cmp("eq",action,f.c(3)))
    f.br(leafaction,"leaf",[o,s,at,action,handle],"tensor",[o,s,at,action,handle])
    o,s,at,action,handle=f.block("leaf",["mutbuf","mutbuf"]+["u64"]*3)
    leaf=f.call(P+"leaf_lookup",s,handle)
    o,s,at,action,leaf=f.req(f.cmp("ne",leaf,f.c(0)),[o,s,at,action,leaf],bad="failed",badargs=[s,o,at])
    f.br(f.cmp("eq",action,f.c(2)),"get",[o,s,at,leaf],"clear",[o,s,at,leaf])
    o,s,at,leaf=f.block("get",["mutbuf","mutbuf","u64","u64"])
    res=f.call("tb220_get_grad",s,leaf);f.ret(f.call(P+"emit_response",s,o,at,res,f.c(0)))
    o,s,at,leaf=f.block("clear",["mutbuf","mutbuf","u64","u64"])
    res=f.call("tb220_clear_grad",s,leaf);f.ret(f.call(P+"emit_response",s,o,at,res,f.c(0)))

    o,s,at,action,handle=f.block("tensor",["mutbuf","mutbuf"]+["u64"]*3)
    f.br(f.cmp("le",action,f.c(6)),"gradient",[o,s,at,action,handle],"source",[o,s,at,action,handle])
    o,s,at,action,handle=f.block("gradient",["mutbuf","mutbuf"]+["u64"]*3)
    x=f.call("tb220_gradient_lookup",s,handle)
    o,s,at,action,handle,x=f.req(f.cmp("ne",x,f.c(0)),[o,s,at,action,handle,x],bad="failed",badargs=[s,o,at])
    f.br(f.cmp("eq",action,f.c(6)),"drop_grad",[o,s,at,handle],"read",[o,s,at,action,x])
    o,s,at,handle=f.block("drop_grad",["mutbuf","mutbuf","u64","u64"])
    res=f.call("tb220_drop_gradient",s,handle);f.ret(f.call(P+"emit_response",s,o,at,res,f.c(0)))
    o,s,at,action,handle=f.block("source",["mutbuf","mutbuf"]+["u64"]*3)
    x=f.call(P+"lookup",s,handle)
    o,s,at,action,handle,x=f.req(f.cmp("ne",x,f.c(0)),[o,s,at,action,handle,x],bad="failed",badargs=[s,o,at])
    f.br(f.cmp("eq",action,f.c(10)),"drop_source",[o,s,at,handle],"read",[o,s,at,action,x])
    o,s,at,handle=f.block("drop_source",["mutbuf","mutbuf","u64","u64"])
    res=f.call(P+"drop_tensor",s,handle);f.ret(f.call(P+"emit_response",s,o,at,res,f.c(0)))
    o,s,at,action,x=f.block("read",["mutbuf","mutbuf"]+["u64"]*3)
    p=f.call("dptr",s,x);rank=f.get(s,p);count=f.get(s,p,8)
    query=f.either(f.cmp("eq",action,f.c(4)),f.cmp("eq",action,f.c(8)))
    f.br(query,"query",[o,s,at,x,rank],"values",[o,s,at,x,count])
    o,s,at,x,rank=f.block("query",["mutbuf","mutbuf"]+["u64"]*3)
    payload=f.op("int.add.wrap",f.c(112),f.op("int.mul.wrap",rank,f.c(16)))
    enough=f.call("rankn_response_space",s,o,at,payload)
    o,s,at,x,payload=f.req(f.cmp("eq",enough,f.c(1)),[o,s,at,x,payload],bad="failed",badargs=[s,o,at])
    f.call("rankn_adview_common_write_query",s,o,x,f.at(at,32))
    f.ret(f.call(P+"emit_response",s,o,at,f.c(1),payload))
    o,s,at,x,count=f.block("values",["mutbuf","mutbuf"]+["u64"]*3)
    payload=f.op("int.mul.wrap",count,f.c(2));enough=f.call("rankn_response_space",s,o,at,payload)
    o,s,at,x,payload=f.req(f.cmp("eq",enough,f.c(1)),[o,s,at,x,payload],bad="failed",badargs=[s,o,at])
    f.call("rankn_read_values",s,o,x,f.at(at,32))
    f.ret(f.call(P+"emit_response",s,o,at,f.c(1),payload))
    s,o,at=f.block("format",["mutbuf","mutbuf","u64"])
    f.call("terror",s,f.c(7));f.jump("failed",[s,o,at])
    s,o,at=f.block("failed",["mutbuf","mutbuf","u64"])
    f.ret(f.call(P+"emit_response",s,o,at,f.c(0),f.c(0)));out.append(f.finish())
    return "\n".join(out)

if __name__=="__main__":
    here=Path(__file__).resolve().parent
    text=build()
    (here/"kernels.hepta").write_text(text)
    print(json.dumps({"functions":len(text.split("\nfn ")),"bytes":len(text.encode())}))
