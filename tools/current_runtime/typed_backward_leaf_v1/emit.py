#!/usr/bin/env python3
"""Author bounded typed op44 leaf backward as native HIA SSA."""
from pathlib import Path
import json

P = "tb220_"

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

def build():
    out=[]
    for name, finite_only in (("finite_word",True),("not_nan_word",False)):
        f=F(name,["u64","u64"]); x,d=f.args
        mask=f.val("u64","select",f.cmp("eq",d,f.c(5)),f.c(31744),f.c(32640))
        magnitude=f.op("bit.and",x,f.c(32767))
        ok=f.cmp("lt" if finite_only else "le",magnitude,mask)
        f.ret(f.val("u64","select",ok,f.c(1),f.c(0)));out.append(f.finish())

    f=F("grad_valid",["mutbuf","u64"]);s,x=f.args
    v=f.call(P+"grad_layout",s,x);s,x=f.req(f.cmp("eq",v,f.c(1)),[s,x])
    p=f.call("dptr",s,x);rank=f.get(s,p);d=f.get(s,p,576)
    ok=f.both(f.cmp("gt",rank,f.c(4)),f.cmp("le",rank,f.c(64)),
        f.either(f.cmp("eq",d,f.c(5)),f.cmp("eq",d,f.c(6))))
    s,x,p=f.req(ok,[s,x,p])
    nr=f.get(s,p,208);gr=f.get(s,p,400);n=f.get(s,p,8)
    ok=f.both(f.cmp("eq",nr,gr),f.cmp("le",gr,f.c(1)),f.cmp("gt",n,f.c(0)),
        f.cmp("le",n,f.c(262144)),f.cmp("eq",f.get(s,p,64),x))
    z=f.c(0);allzero=z
    for off in (72,80,160,168,176,184,232,336,344,352,368,376,600):
        allzero=f.op("bit.or",allzero,f.get(s,p,off))
    ok=f.both(ok,f.cmp("eq",allzero,z))
    s,x,p,n=f.req(ok,[s,x,p,n])
    contiguous=f.call("u1555_rankn_typed_view_vjp_base_contiguous",s,x)
    row=f.call("so_storage_live",s,f.get(s,p,216))
    length=f.call("so_uget",s,f.at(row,24))
    ok=f.both(f.cmp("eq",contiguous,f.c(1)),f.cmp("eq",length,f.op("int.mul.wrap",n,f.c(2))))
    f.ret(f.val("u64","select",ok,f.c(1),f.c(0)));out.append(f.finish())

    f=F("private_gradient",["mutbuf","u64","u64"]);s,x,inc=f.args
    old=f.call("private_tensor",s,x,inc)
    f.br(f.cmp("ne",old,f.c(0)),"old",[old],"extended",[s,x,inc])
    v,=f.block("old",["u64"]);f.ret(v)
    s,x,inc=f.block("extended",["mutbuf","u64","u64"])
    p=f.call("rankn_previous_private_tensor",s,x,inc)
    s,x,p=f.req(f.cmp("ne",p,f.c(0)),[s,x,p])
    v=f.call(P+"grad_valid",s,x)
    f.ret(f.val("u64","select",f.cmp("eq",v,f.c(1)),p,f.c(0)));out.append(f.finish())

    f=F("shape_matches",["mutbuf","u64","u64"]);s,x,y=f.args
    xp=f.call("dptr",s,x);yp=f.call("dptr",s,y);xr=f.get(s,xp);yr=f.get(s,yp)
    inline=f.both(f.cmp("le",xr,f.c(4)),f.cmp("le",yr,f.c(4)))
    f.br(inline,"old",[s,x,y],"rankn",[s,x,y,xp,yp])
    s,x,y=f.block("old",["mutbuf","u64","u64"]);f.ret(f.call("gradient_shape_matches",s,x,y))
    s,x,y,xp,yp=f.block("rankn",["mutbuf","u64","u64","u64","u64"])
    s,x,y=f.req(f.cmp("eq",f.get(s,xp,576),f.get(s,yp,576)),[s,x,y])
    f.ret(f.call("u1555_rankn_typed_view_vjp_same_shape",s,x,y));out.append(f.finish())

    f=F("bound_base_valid",["mutbuf","u64"]);s,x=f.args
    v=f.call(P+"bound_base_layout",s,x);s,x=f.req(f.cmp("eq",v,f.c(1)),[s,x])
    p=f.call("dptr",s,x);g=f.get(s,p,384);inc=f.get(s,p,392);present=f.get(s,p,360)
    s,x,p,g,inc=f.req(f.both(f.cmp("eq",present,f.c(1)),f.cmp("ne",g,x),f.cmp("ne",g,f.c(0))),[s,x,p,g,inc])
    gp=f.call(P+"private_gradient",s,g,inc)
    s,x,p,g,gp=f.req(f.cmp("ne",gp,f.c(0)),[s,x,p,g,gp])
    ok=f.both(f.cmp("eq",f.get(s,gp,400),f.c(1)),
        f.cmp("ne",f.get(s,gp,216),f.get(s,p,216)),
        f.cmp("ne",f.get(s,gp,224),f.get(s,p,224)),
        f.cmp("eq",f.call(P+"shape_matches",s,x,g),f.c(1)))
    f.ret(f.val("u64","select",ok,f.c(1),f.c(0)));out.append(f.finish())

    f=F("gradient_valid",["mutbuf","u64"]);s,x=f.args
    v=f.call("rankn_previous_valid",s,x);s,x=f.req(f.cmp("eq",v,f.c(1)),[s,x])
    g=f.call(P+"grad_valid",s,x)
    f.br(f.cmp("eq",g,f.c(1)),"yes",[],"error9",[s]);out.append(f.finish())

    f=F("gradient_lookup",["mutbuf","u64"]);s,h=f.args
    x=f.call("rankn_previous_public_node",s,h)
    s,x=f.req(f.cmp("ne",x,f.c(0)),[s,x])
    v=f.call(P+"grad_valid",s,x)
    s,x=f.req(f.cmp("eq",v,f.c(1)),[s,x],bad="error7",badargs=[s])
    f.ret(x);out.append(f.finish())

    f=F("leaf_lookup",["mutbuf","u64"]);s,h=f.args
    x=f.call("u1555_rankn_typed_view_vjp_lookup",s,h)
    s,x=f.req(f.cmp("ne",x,f.c(0)),[s,x])
    v=f.call("u1542_rankn_adview_base_valid",s,x)
    s,x=f.req(f.cmp("eq",v,f.c(1)),[s,x],bad="error7",badargs=[s])
    f.ret(x);out.append(f.finish())

    f=F("seed_finite",["mutbuf","u64"]);s,x=f.args
    p=f.call("dptr",s,x);n=f.get(s,p,8);rank=f.get(s,p);dtype=f.get(s,p,576);data=f.get(s,p,16)
    shape=f.call("rankn_shape_base",s,x);stride=f.call("rankn_stride_base",s,x)
    available=f.call("u1555_rankn_typed_view_vjp_available",s,x)
    f.jump("loop",[s,n,rank,dtype,data,shape,stride,available,f.c(0)])
    s,n,rank,dtype,data,shape,stride,available,i=f.block("loop",["mutbuf"]+["u64"]*8)
    f.br(f.cmp("lt",i,n),"element",[s,n,rank,dtype,data,shape,stride,available,i],"yes",[])
    s,n,rank,dtype,data,shape,stride,available,i=f.block("element",["mutbuf"]+["u64"]*8)
    at=f.call("rankn_checked_linear_offset",s,rank,shape,stride,i,available)
    s,n,rank,dtype,data,shape,stride,available,i,at=f.req(f.cmp("ne",at,f.c(0)),[s,n,rank,dtype,data,shape,stride,available,i,at])
    offset=f.op("int.mul.wrap",f.op("int.sub.wrap",at,f.c(1)),f.c(2))
    word=f.call("typed_load",s,f.op("int.add.wrap",data,offset),f.c(2))
    finite=f.call(P+"finite_word",word,dtype)
    s,n,rank,dtype,data,shape,stride,available,i=f.req(f.cmp("eq",finite,f.c(1)),[s,n,rank,dtype,data,shape,stride,available,i])
    f.jump("loop",[s,n,rank,dtype,data,shape,stride,available,f.op("int.add.wrap",i,f.c(1))]);out.append(f.finish())

    f=F("accumulation_pass",["mutbuf","u64","u64","u64"]);s,g,t,write=f.args
    p=f.call("dptr",s,g);tp=f.call("dptr",s,t)
    n=f.get(s,p,8);dtype=f.get(s,p,576);ga=f.get(s,p,16);ta=f.get(s,tp,16)
    f.jump("loop",[s,n,dtype,ga,ta,write,f.c(0)])
    s,n,dtype,ga,ta,write,i=f.block("loop",["mutbuf"]+["u64"]*6)
    f.br(f.cmp("lt",i,n),"element",[s,n,dtype,ga,ta,write,i],"yes",[])
    s,n,dtype,ga,ta,write,i=f.block("element",["mutbuf"]+["u64"]*6)
    offset=f.op("int.mul.wrap",i,f.c(2));a=f.op("int.add.wrap",ga,offset)
    left=f.call("typed_load",s,a,f.c(2));right=f.call("typed_load",s,f.op("int.add.wrap",ta,offset),f.c(2))
    safe=f.both(f.cmp("eq",f.call(P+"not_nan_word",left,dtype),f.c(1)),
        f.cmp("eq",f.call(P+"finite_word",right,dtype),f.c(1)))
    s,n,dtype,ga,ta,write,i,a,left,right=f.req(safe,[s,n,dtype,ga,ta,write,i,a,left,right])
    lf=f.call("half_mul_to_f32",left,dtype);rf=f.call("half_mul_to_f32",right,dtype)
    summed=f.call("half_addsub_f32",lf,rf,f.c(1),f.c(1))
    result=f.call("half_mul_cast",summed,f.c(0),dtype,f.c(32704))
    safe=f.call(P+"not_nan_word",result,dtype)
    s,n,dtype,ga,ta,write,i,a,result=f.req(f.cmp("eq",safe,f.c(1)),[s,n,dtype,ga,ta,write,i,a,result])
    f.br(f.cmp("ne",write,f.c(0)),"store",[s,n,dtype,ga,ta,write,i,a,result],"next",[s,n,dtype,ga,ta,write,i])
    s,n,dtype,ga,ta,write,i,a,result=f.block("store",["mutbuf"]+["u64"]*8)
    stored=f.call("typed_store",s,a,f.c(2),result)
    s,n,dtype,ga,ta,write,i=f.req(f.cmp("eq",stored,f.c(1)),[s,n,dtype,ga,ta,write,i])
    f.jump("next",[s,n,dtype,ga,ta,write,i])
    s,n,dtype,ga,ta,write,i=f.block("next",["mutbuf"]+["u64"]*6)
    f.jump("loop",[s,n,dtype,ga,ta,write,f.op("int.add.wrap",i,f.c(1))]);out.append(f.finish())

    f=F("backward",["mutbuf","u64","u64"]);s,root,seed=f.args
    rp=f.call("dptr",s,root);base=f.get(s,rp,48)
    admitted=f.call("u1555_rankn_typed_view_vjp_admit",s,root,base,seed)
    s,root,seed,rp,base=f.req(f.cmp("eq",admitted,f.c(1)),[s,root,seed,rp,base],bad="error7",badargs=[s])
    same_version=f.cmp("eq",f.get(s,rp,656),f.call("tversion",s,root))
    s,root,seed,base=f.req(same_version,[s,root,seed,base],bad="error7",badargs=[s])
    finite=f.call(P+"seed_finite",s,seed)
    s,root,seed,base=f.req(f.cmp("eq",finite,f.c(1)),[s,root,seed,base],bad="error7",badargs=[s])
    g=f.call("gradient_binding",s,base)
    err=f.call("getw",s,f.c(0))
    s,root,seed,base,g=f.req(f.cmp("eq",err,f.c(0)),[s,root,seed,base,g])
    t=f.call("u1555_rankn_typed_view_vjp_tensor",s,root,base,seed)
    s,base,g,t=f.req(f.both(f.cmp("ne",t,f.c(0)),f.cmp("eq",f.call("getw",s,f.c(0)),f.c(0))),[s,base,g,t])
    f.br(f.cmp("eq",g,f.c(0)),"first",[s,base,t],"accumulate",[s,g,t])
    s,base,t=f.block("first",["mutbuf","u64","u64"])
    can=f.call("version_can_bump",s,t,f.c(1))
    s,base,t=f.req(f.cmp("eq",can,f.c(1)),[s,base,t])
    bumped=f.call("bump_version",s,t)
    s,base,t=f.req(f.cmp("eq",bumped,f.c(1)),[s,base,t])
    tp=f.call("dptr",s,t);inc=f.get(s,tp,320)
    retained=f.call("gradient_reference_retain",s,t,inc)
    s,base,t,tp,inc=f.req(f.cmp("eq",retained,f.c(1)),[s,base,t,tp,inc])
    bp=f.call("dptr",s,base)
    f.put(s,bp,384,t);f.put(s,bp,392,inc);f.put(s,bp,360,f.c(1));f.put(s,tp,200,f.c(0))
    f.ret(f.c(1))
    s,g,t=f.block("accumulate",["mutbuf","u64","u64"])
    ready=f.call(P+"accumulation_pass",s,g,t,f.c(0))
    s,g,t=f.req(f.cmp("eq",ready,f.c(1)),[s,g,t],bad="error7",badargs=[s])
    can=f.call("version_can_bump",s,g,f.c(1))
    s,g,t=f.req(f.cmp("eq",can,f.c(1)),[s,g,t])
    wrote=f.call(P+"accumulation_pass",s,g,t,f.c(1))
    s,g,t=f.req(f.cmp("eq",wrote,f.c(1)),[s,g,t],bad="error9",badargs=[s])
    bumped=f.call("bump_version",s,g)
    s,t=f.req(f.cmp("eq",bumped,f.c(1)),[s,t])
    tp=f.call("dptr",s,t);f.put(s,tp,200,f.c(0));f.ret(f.c(1));out.append(f.finish())

    f=F("get_grad",["mutbuf","u64"]);s,leaf=f.args
    g=f.call("gradient_binding",s,leaf)
    s,g=f.req(f.cmp("eq",f.call("getw",s,f.c(0)),f.c(0)),[s,g])
    f.br(f.cmp("ne",g,f.c(0)),"publish",[s,g],"zero",[])
    s,g=f.block("publish",["mutbuf","u64"]);f.ret(f.call(P+"publish_gradient",s,g));out.append(f.finish())

    f=F("clear_grad",["mutbuf","u64"]);s,leaf=f.args
    v=f.call("gradient_unbind",s,leaf)
    s,=f.req(f.cmp("eq",v,f.c(1)),[s])
    f.ret(f.call("graph_collect",s));out.append(f.finish())

    f=F("command",["readbuf","mutbuf","mutbuf","u64","u64","u64"]);r,o,s,rec,at,floor=f.args
    space=f.call("rankn_response_space",s,o,at,f.c(0))
    r,o,s,rec,at=f.req(f.cmp("eq",space,f.c(1)),[r,o,s,rec,at],bad="failed",badargs=[s,o,at])
    version=f.call("getr",r,f.at(rec,8));action=f.call("getr",r,f.at(rec,16))
    handle=f.call("getr",r,f.at(rec,24));seed=f.call("getr",r,f.at(rec,32));keep=f.call("getr",r,f.at(rec,40))
    reserved=f.op("bit.or",f.call("getr",r,f.at(rec,48)),f.call("getr",r,f.at(rec,56)))
    good=f.both(f.cmp("eq",version,f.c(1)),f.cmp("eq",reserved,f.c(0)))
    o,s,at,action,handle,seed,keep=f.req(good,[o,s,at,action,handle,seed,keep],bad="format",badargs=[s,o,at])
    f.br(f.cmp("eq",action,f.c(1)),"backward",[o,s,at,handle,seed,keep],"access",[o,s,at,action,handle,seed,keep])
    o,s,at,handle,seed,keep=f.block("backward",["mutbuf","mutbuf"]+["u64"]*4)
    o,s,at,handle,seed=f.req(f.cmp("eq",keep,f.c(1)),[o,s,at,handle,seed],bad="format",badargs=[s,o,at])
    root=f.call("u1555_rankn_typed_view_vjp_lookup",s,handle)
    o,s,at,root,seed=f.req(f.cmp("ne",root,f.c(0)),[o,s,at,root,seed],bad="failed",badargs=[s,o,at])
    sn=f.call("u1555_rankn_lookup",s,seed)
    o,s,at,root,sn=f.req(f.cmp("ne",sn,f.c(0)),[o,s,at,root,sn],bad="failed",badargs=[s,o,at])
    start=f.get(s,f.c(8));res=f.call(P+"backward",s,root,sn)
    o,s,at,start=f.req(f.cmp("eq",res,f.c(1)),[o,s,at,start],bad="failed",badargs=[s,o,at])
    finished=f.call("finish_command",s,start)
    f.ret(f.call(P+"emit_response",s,o,at,finished,f.c(0)))
    o,s,at,action,handle,seed,keep=f.block("access",["mutbuf","mutbuf"]+["u64"]*5)
    o,s,at,action,handle=f.req(f.cmp("eq",f.op("bit.or",seed,keep),f.c(0)),[o,s,at,action,handle],bad="format",badargs=[s,o,at])
    leafaction=f.either(f.cmp("eq",action,f.c(2)),f.cmp("eq",action,f.c(3)))
    f.br(leafaction,"leaf",[o,s,at,action,handle],"gradient",[o,s,at,action,handle])
    o,s,at,action,handle=f.block("leaf",["mutbuf","mutbuf"]+["u64"]*3)
    leaf=f.call(P+"leaf_lookup",s,handle)
    o,s,at,action,leaf=f.req(f.cmp("ne",leaf,f.c(0)),[o,s,at,action,leaf],bad="failed",badargs=[s,o,at])
    f.br(f.cmp("eq",action,f.c(2)),"get",[o,s,at,leaf],"clear",[o,s,at,leaf])
    o,s,at,leaf=f.block("get",["mutbuf","mutbuf","u64","u64"])
    res=f.call(P+"get_grad",s,leaf);f.ret(f.call(P+"emit_response",s,o,at,res,f.c(0)))
    o,s,at,leaf=f.block("clear",["mutbuf","mutbuf","u64","u64"])
    res=f.call(P+"clear_grad",s,leaf);f.ret(f.call(P+"emit_response",s,o,at,res,f.c(0)))
    o,s,at,action,handle=f.block("gradient",["mutbuf","mutbuf"]+["u64"]*3)
    good=f.both(f.cmp("ge",action,f.c(4)),f.cmp("le",action,f.c(6)))
    o,s,at,action,handle=f.req(good,[o,s,at,action,handle],bad="format",badargs=[s,o,at])
    g=f.call(P+"gradient_lookup",s,handle)
    o,s,at,action,handle,g=f.req(f.cmp("ne",g,f.c(0)),[o,s,at,action,handle,g],bad="failed",badargs=[s,o,at])
    f.br(f.cmp("eq",action,f.c(6)),"drop",[o,s,at,handle],"read",[o,s,at,action,g])
    o,s,at,handle=f.block("drop",["mutbuf","mutbuf","u64","u64"])
    res=f.call(P+"drop_gradient",s,handle);f.ret(f.call(P+"emit_response",s,o,at,res,f.c(0)))
    o,s,at,action,g=f.block("read",["mutbuf","mutbuf"]+["u64"]*3)
    p=f.call("dptr",s,g);rank=f.get(s,p);count=f.get(s,p,8)
    f.br(f.cmp("eq",action,f.c(4)),"query",[o,s,at,g,rank],"values",[o,s,at,g,count])
    o,s,at,g,rank=f.block("query",["mutbuf","mutbuf"]+["u64"]*3)
    payload=f.op("int.add.wrap",f.c(112),f.op("int.mul.wrap",rank,f.c(16)))
    enough=f.call("rankn_response_space",s,o,at,payload)
    o,s,at,g,payload=f.req(f.cmp("eq",enough,f.c(1)),[o,s,at,g,payload],bad="failed",badargs=[s,o,at])
    f.call("rankn_adview_common_write_query",s,o,g,f.at(at,32))
    f.ret(f.call(P+"emit_response",s,o,at,f.c(1),payload))
    o,s,at,g,count=f.block("values",["mutbuf","mutbuf"]+["u64"]*3)
    payload=f.op("int.mul.wrap",count,f.c(2));enough=f.call("rankn_response_space",s,o,at,payload)
    o,s,at,g,payload=f.req(f.cmp("eq",enough,f.c(1)),[o,s,at,g,payload],bad="failed",badargs=[s,o,at])
    f.call("rankn_read_values",s,o,g,f.at(at,32))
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
