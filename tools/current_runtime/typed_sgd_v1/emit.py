#!/usr/bin/env python3
"""Author the bounded native typed functional SGD command 228."""
from pathlib import Path
import json

P = "tsgd228_"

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

def value():
    f=F("value",["u64"]*6);p,g,a,d,i,span=f.args
    pf=f.call("half_mul_to_f32",p,d);gf=f.call("half_mul_to_f32",g,d)
    f.br(f.cmp("lt",i,span),"vector",[pf,gf,a,d],"scalar",[pf,gf,a,d])
    p,g,a,d=f.block("vector",["u64"]*4)
    result=f.call("fmaf",g,a,p)
    f.ret(f.call("half_mul_cast",result,f.c(0),d,f.c(32704)))
    p,g,a,d=f.block("scalar",["u64"]*4)
    product=f.call("mulf",g,a)
    narrowed=f.call("half_mul_cast",product,f.c(0),d,f.c(32704))
    widened=f.call("half_mul_to_f32",narrowed,d)
    result=f.call("addf",p,widened)
    f.ret(f.call("half_mul_cast",result,f.c(0),d,f.c(32704)))
    return f.finish()


def update():
    f=F("update",["mutbuf","u64","u64","u64"]);s,p,g,lr=f.args
    pp=f.call("dptr",s,p);gp=f.call("dptr",s,g)
    n=f.get(s,pp,8);d=f.get(s,pp,576);pa=f.get(s,pp,16);ga=f.get(s,gp,16)
    alpha_raw=f.call("half_mul_cast",f.call("negf",lr),f.c(0),d,f.c(32704))
    alpha_finite=f.call("tb220_finite_word",alpha_raw,d)
    s,p,n,d,pa,ga,alpha_raw=f.req(f.cmp("eq",alpha_finite,f.c(1)),
        [s,p,n,d,pa,ga,alpha_raw],bad="error7",badargs=[s])
    alpha=f.call("half_mul_to_f32",alpha_raw,d)
    blocks=f.op("int.div.checked",n,f.c(32))
    span=f.op("int.mul.wrap",blocks,f.c(32))
    can=f.call("version_can_bump",s,p,f.c(1))
    s,p,n,d,pa,ga,alpha,span=f.req(f.cmp("eq",can,f.c(1)),[s,p,n,d,pa,ga,alpha,span])
    admitted=f.call(P+"finite",s,n,d,pa,ga)
    s,p,n,d,pa,ga,alpha,span=f.req(f.cmp("eq",admitted,f.c(1)),[s,p,n,d,pa,ga,alpha,span])
    f.jump("loop",[s,p,n,d,pa,ga,alpha,span,f.c(0)])
    s,p,n,d,pa,ga,a,span,i=f.block("loop",["mutbuf"]+["u64"]*8)
    f.br(f.cmp("lt",i,n),"element",[s,p,n,d,pa,ga,a,span,i],"done",[s,p])
    s,p,n,d,pa,ga,a,span,i=f.block("element",["mutbuf"]+["u64"]*8)
    off=f.op("int.mul.wrap",i,f.c(2));at=f.op("int.add.wrap",pa,off)
    pw=f.call("typed_load",s,at,f.c(2))
    gw=f.call("typed_load",s,f.op("int.add.wrap",ga,off),f.c(2))
    result=f.call(P+"value",pw,gw,a,d,i,span)
    wrote=f.call("typed_store",s,at,f.c(2),result)
    s,p,n,d,pa,ga,a,span,i=f.req(f.cmp("eq",wrote,f.c(1)),[s,p,n,d,pa,ga,a,span,i])
    f.jump("loop",[s,p,n,d,pa,ga,a,span,f.op("int.add.wrap",i,f.c(1))])
    s,p=f.block("done",["mutbuf","u64"])
    f.ret(f.call("bump_version",s,p))
    return f.finish()

def finite():
    f=F("finite",["mutbuf"]+["u64"]*4);s,n,d,pa,ga=f.args
    f.jump("loop",[s,n,d,pa,ga,f.c(0)])
    s,n,d,pa,ga,i=f.block("loop",["mutbuf"]+["u64"]*5)
    f.br(f.cmp("lt",i,n),"element",[s,n,d,pa,ga,i],"yes",[])
    s,n,d,pa,ga,i=f.block("element",["mutbuf"]+["u64"]*5)
    off=f.op("int.mul.wrap",i,f.c(2))
    pw=f.call("typed_load",s,f.op("int.add.wrap",pa,off),f.c(2))
    gw=f.call("typed_load",s,f.op("int.add.wrap",ga,off),f.c(2))
    safe=f.both(f.cmp("eq",f.call("tb220_finite_word",pw,d),f.c(1)),
                f.cmp("eq",f.call("tb220_finite_word",gw,d),f.c(1)))
    s,n,d,pa,ga,i=f.req(safe,[s,n,d,pa,ga,i],bad="error7",badargs=[s])
    f.jump("loop",[s,n,d,pa,ga,f.op("int.add.wrap",i,f.c(1))])
    return f.finish()

def step():
    f=F("step",["mutbuf","u64","u64"]);s,token,lr=f.args
    family=f.call("ua_family",s)
    allowed=f.either(f.cmp("eq",family,f.c(0)),f.cmp("eq",family,f.c(220)))
    s,token,lr,family=f.req(allowed,[s,token,lr,family],bad="error7",badargs=[s])
    p=f.call("rankn_previous_public_node",s,token)
    s,p,lr,family=f.req(f.cmp("ne",p,f.c(0)),[s,p,lr,family])
    pp=f.call("dptr",s,p);d=f.get(s,pp,576);rank=f.get(s,pp);n=f.get(s,pp,8)
    domain=f.both(f.either(f.cmp("eq",d,f.c(5)),f.cmp("eq",d,f.c(6))),
        f.cmp("gt",rank,f.c(4)),f.cmp("le",rank,f.c(64)),
        f.cmp("gt",n,f.c(0)),f.cmp("le",n,f.c(262144)))
    s,p,lr,family=f.req(domain,[s,p,lr,family],bad="error7",badargs=[s])
    leaf=f.call("tb221_leaf_valid",s,p)
    s,p,lr,family=f.req(f.cmp("eq",leaf,f.c(1)),[s,p,lr,family],bad="error7",badargs=[s])
    g=f.call("gradient_binding",s,p)
    s,p,lr,family,g=f.req(f.cmp("eq",f.call("getw",s,f.c(0)),f.c(0)),[s,p,lr,family,g])
    f.br(f.cmp("eq",g,f.c(0)),"zero",[],"bound",[s,p,lr,family,g])
    s,p,lr,family,g=f.block("bound",["mutbuf"]+["u64"]*4)
    ieee=f.cmp("eq",family,f.c(220))
    s,p,lr,g=f.req(ieee,[s,p,lr,g],bad="error7",badargs=[s])
    valid=f.both(f.cmp("eq",f.call("tb220_bound_base_valid",s,p),f.c(1)),
                 f.cmp("eq",f.call("tb220_grad_valid",s,g),f.c(1)))
    s,p,lr,g=f.req(valid,[s,p,lr,g],bad="error7",badargs=[s])
    f.ret(f.call(P+"update",s,p,g,lr))
    return f.finish()

def emit_response():
    f=F("emit_response",["mutbuf","mutbuf","u64","u64","u64"]);s,o,at,result,payload=f.args
    status=f.call("getw",s,f.c(0));bad=f.cmp("ne",status,f.c(0))
    result=f.val("u64","select",bad,f.c(0),result)
    payload=f.val("u64","select",bad,f.c(0),payload)
    f.put(o,at,0,f.c(228));f.put(o,at,8,status);f.put(o,at,16,result);f.put(o,at,24,payload)
    f.ret(f.op("int.add.wrap",f.at(at,32),payload))
    return f.finish()

def command():
    f=F("command",["readbuf","mutbuf","mutbuf","u64","u64","u64"]);r,o,s,rec,at,floor=f.args
    cap=f.call("rankn_response_space",s,o,at,f.c(0))
    r,o,s,rec,at=f.req(f.cmp("eq",cap,f.c(1)),[r,o,s,rec,at],bad="failed",badargs=[s,o,at])
    words=[f.call("getr",r,f.at(rec,n)) for n in (8,16,24,32,40,48,56)]
    version,action,param,lr,r1,r2,r3=words
    reserved=f.op("bit.or",f.op("bit.or",r1,r2),r3)
    format_ok=f.both(f.cmp("eq",version,f.c(1)),f.cmp("eq",action,f.c(1)),
                     f.cmp("eq",reserved,f.c(0)),f.cmp("le",lr,f.c(4294967295)))
    s,o,at,param,lr=f.req(format_ok,[s,o,at,param,lr],bad="format",badargs=[s,o,at])
    nonnegative_finite=f.either(f.cmp("le",lr,f.c(2139095039)),f.cmp("eq",lr,f.c(2147483648)))
    s,o,at,param,lr=f.req(nonnegative_finite,[s,o,at,param,lr],bad="format",badargs=[s,o,at])
    result=f.call(P+"step",s,param,lr)
    f.ret(f.call(P+"emit_response",s,o,at,result,f.c(0)))
    s,o,at=f.block("format",["mutbuf","mutbuf","u64"])
    f.call("terror",s,f.c(7));f.jump("failed",[s,o,at])
    s,o,at=f.block("failed",["mutbuf","mutbuf","u64"])
    f.ret(f.call(P+"emit_response",s,o,at,f.c(0),f.c(0)))
    return f.finish()


def build():
    return "".join((value(),finite(),update(),step(),emit_response(),command()))


if __name__=="__main__":
    (Path(__file__).resolve().parent/"kernels.hepta").write_text(build())
