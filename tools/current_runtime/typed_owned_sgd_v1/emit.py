#!/usr/bin/env python3
"""Author typed owned SGD helpers; algorithm kind 3 reuses opcodes 71..79."""
from pathlib import Path
import json
P = "tosgd_"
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


def typed_node():
    f=F("typed_node",["mutbuf","u64"]);s,p=f.args
    valid=f.both(f.cmp("gt",p,f.c(0)),f.cmp("lt",p,f.get(s,f.c(8))))
    s,p=f.req(valid,[s,p])
    pp=f.call("dptr",s,p);rank=f.get(s,pp);d=f.get(s,pp,576);n=f.get(s,pp,8)
    good=f.both(f.cmp("gt",rank,f.c(4)),f.cmp("le",rank,f.c(64)),f.cmp("le",n,f.c(262144)),
        f.either(f.cmp("eq",d,f.c(5)),f.cmp("eq",d,f.c(6))))
    f.ret(f.val("u64","select",good,f.c(1),f.c(0)))
    return f.finish()

def family():
    f=F("family",["mutbuf"]);s,=f.args
    fam=f.call("ua_family",s)
    good=f.either(f.cmp("eq",fam,f.c(0)),f.cmp("eq",fam,f.c(220)))
    f.ret(f.val("u64","select",good,f.c(1),f.c(0)))
    return f.finish()

def parameter_valid():
    f=F("parameter_valid",["mutbuf","u64"]);s,p=f.args
    s,p=f.req(f.cmp("eq",f.call(P+"family",s),f.c(1)),[s,p])
    s,p=f.req(f.cmp("eq",f.call(P+"typed_node",s,p),f.c(1)),[s,p])
    f.ret(f.call("tb221_leaf_valid",s,p))
    return f.finish()

def private_tensor():
    f=F("private_tensor",["mutbuf","u64","u64"]);s,p,inc=f.args
    pp=f.call("rankn_previous_private_tensor",s,p,inc)
    s,p,pp=f.req(f.cmp("ne",pp,f.c(0)),[s,p,pp])
    s,p,pp=f.req(f.cmp("eq",f.call(P+"family",s),f.c(1)),[s,p,pp])
    s,p,pp=f.req(f.cmp("eq",f.call(P+"typed_node",s,p),f.c(1)),[s,p,pp])
    leaf=f.call(P+"parameter_valid",s,p)
    f.br(f.cmp("eq",leaf,f.c(1)),"yesptr",[pp],"state",[s,p,pp])
    s,p,pp=f.block("state",["mutbuf","u64","u64"])
    state=f.call(P+"momentum_valid",s,p)
    f.ret(f.val("u64","select",f.cmp("eq",state,f.c(1)),pp,f.c(0)))
    pp,=f.block("yesptr",["u64"]);f.ret(pp)
    return f.finish()

def public_parameter():
    f=F("public_parameter",["mutbuf","u64"]);s,h=f.args
    p=f.call("rankn_previous_public_node",s,h)
    s,p=f.req(f.cmp("ne",p,f.c(0)),[s,p])
    s,p=f.req(f.cmp("eq",f.call(P+"parameter_valid",s,p),f.c(1)),[s,p],bad="error7",badargs=[s])
    f.ret(p)
    return f.finish()

def valid():
    f=F("valid",["mutbuf","u64"]);s,p=f.args
    s,p=f.req(f.cmp("eq",f.call("rankn_previous_valid",s,p),f.c(1)),[s,p])
    pp=f.call("dptr",s,p);inc=f.get(s,pp,320)
    good=f.call(P+"private_tensor",s,p,inc)
    f.ret(f.val("u64","select",f.cmp("ne",good,f.c(0)),f.c(1),f.c(0)))
    return f.finish()

def config():
    f=F("config",["mutbuf","u64"]);s,g=f.args
    lr=f.get(s,g);mu=f.get(s,g,8)
    good=f.both(f.either(f.cmp("le",lr,f.c(2139095039)),f.cmp("eq",lr,f.c(2147483648))),
        f.either(f.cmp("le",mu,f.c(2139095039)),f.cmp("eq",mu,f.c(2147483648))))
    for off in (16,24):
        good=f.both(good,f.cmp("eq",f.call("absf",f.get(s,g,off)),f.c(0)))
    for off in (32,40): good=f.both(good,f.cmp("eq",f.get(s,g,off),f.c(0)))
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
        w=f.call("getr",r,f.at(p,off));good=f.both(good,f.cmp("eq",w,f.c(0)))
    s,=f.req(good,[s],bad="error7",badargs=[s]);f.ret(f.c(1))
    return f.finish()

def momentum_value():
    f=F("momentum_value",["u64"]*6);old,grad,mu,d,i,span=f.args
    widened=f.call("half_mul_to_f32",old,d)
    product=f.call("half_mul_f32",widened,mu,f.c(0))
    nanfill=f.val("u64","select",f.cmp("lt",i,span),f.c(65535),f.c(32704))
    narrowed=f.call("half_mul_cast",product,f.c(0),d,nanfill)
    # The multiplication is narrowed before the separate add operation.
    f.ret(f.call("tsgd229_value",narrowed,grad,f.c(1065353216),d,i,span))
    return f.finish()

def momentum_update():
    f=F("momentum_update",["mutbuf"]+["u64"]*3);s,m,g,mu=f.args
    ok=f.call(P+"momentum_valid",s,m)
    s,m,g,mu=f.req(f.cmp("eq",ok,f.c(1)),[s,m,g,mu],bad="error9",badargs=[s])
    match=f.call("tb220_shape_matches",s,m,g)
    s,m,g,mu=f.req(f.cmp("eq",match,f.c(1)),[s,m,g,mu],bad="error9",badargs=[s])
    can=f.call("version_can_bump",s,m,f.c(2))
    s,m,g,mu=f.req(f.cmp("eq",can,f.c(1)),[s,m,g,mu])
    mp=f.call("dptr",s,m);gp=f.call("dptr",s,g)
    n=f.get(s,mp,8);d=f.get(s,mp,576);ma=f.get(s,mp,16);ga=f.get(s,gp,16)
    span=f.op("int.mul.wrap",f.op("int.div.checked",n,f.c(32)),f.c(32))
    f.jump("loop",[s,m,n,d,ma,ga,mu,span,f.c(0)])
    s,m,n,d,ma,ga,mu,span,i=f.block("loop",["mutbuf"]+["u64"]*8)
    f.br(f.cmp("lt",i,n),"element",[s,m,n,d,ma,ga,mu,span,i],"done",[s,m])
    s,m,n,d,ma,ga,mu,span,i=f.block("element",["mutbuf"]+["u64"]*8)
    off=f.op("int.mul.wrap",i,f.c(2));at=f.op("int.add.wrap",ma,off)
    mw=f.call("typed_load",s,at,f.c(2))
    gw=f.call("typed_load",s,f.op("int.add.wrap",ga,off),f.c(2))
    value=f.call(P+"momentum_value",mw,gw,mu,d,i,span)
    wrote=f.call("typed_store",s,at,f.c(2),value)
    s,m,n,d,ma,ga,mu,span,i=f.req(f.cmp("eq",wrote,f.c(1)),[s,m,n,d,ma,ga,mu,span,i])
    f.jump("loop",[s,m,n,d,ma,ga,mu,span,f.op("int.add.wrap",i,f.c(1))])
    s,m=f.block("done",["mutbuf","u64"])
    f.call("bump_version",s,m);f.ret(f.call("bump_version",s,m))
    return f.finish()

def new_momentum():
    f=F("new_momentum",["mutbuf","u64","u64"]);s,p,g=f.args
    m=f.call("te_output",s,p)
    s,g,m=f.req(f.cmp("ne",m,f.c(0)),[s,g,m])
    gp=f.call("dptr",s,g);mp=f.call("dptr",s,m)
    n=f.get(s,gp,8);ma=f.get(s,mp,16);ga=f.get(s,gp,16)
    f.jump("loop",[s,g,m,n,ma,ga,f.c(0)])
    s,g,m,n,ma,ga,i=f.block("loop",["mutbuf"]+["u64"]*6)
    f.br(f.cmp("lt",i,n),"element",[s,g,m,n,ma,ga,i],"retain",[s,m])
    s,g,m,n,ma,ga,i=f.block("element",["mutbuf"]+["u64"]*6)
    off=f.op("int.mul.wrap",i,f.c(2))
    raw=f.call("typed_load",s,f.op("int.add.wrap",ga,off),f.c(2))
    wrote=f.call("typed_store",s,f.op("int.add.wrap",ma,off),f.c(2),raw)
    s,g,m,n,ma,ga,i=f.req(f.cmp("eq",wrote,f.c(1)),[s,g,m,n,ma,ga,i])
    f.jump("loop",[s,g,m,n,ma,ga,f.op("int.add.wrap",i,f.c(1))])
    s,m=f.block("retain",["mutbuf","u64"])
    mp=f.call("dptr",s,m);inc=f.get(s,mp,320)
    held=f.call(P+"private_tensor_retain",s,m,inc)
    s,m,mp=f.req(f.cmp("eq",held,f.c(1)),[s,m,mp])
    f.put(s,mp,200,f.c(0));f.ret(m)
    return f.finish()

def occurrence():
    f=F("occurrence",["mutbuf","u64","u64"]);s,group,plan=f.args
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
    config=f.call(P+"config",s,group)
    s,group,plan,p,g=f.req(f.cmp("eq",config,f.c(1)),[s,group,plan,p,g])
    lr=f.get(s,group);mu=f.get(s,group,8)
    f.br(f.cmp("eq",f.call("absf",mu),f.c(0)),"plain",[s,p,g,lr],"momentum",[s,plan,p,g,lr,mu])
    s,p,g,lr=f.block("plain",["mutbuf"]+["u64"]*3)
    f.ret(f.call("tsgd229_update",s,p,g,lr))
    s,plan,p,g,lr,mu=f.block("momentum",["mutbuf"]+["u64"]*5)
    m=f.get(s,plan,8)
    f.br(f.cmp("eq",m,f.c(0)),"first",[s,plan,p,g,lr],"later",[s,p,g,lr,mu,m])
    s,plan,p,g,lr=f.block("first",["mutbuf"]+["u64"]*4)
    m=f.call(P+"new_momentum",s,p,g)
    s,plan,p,lr,m=f.req(f.cmp("ne",m,f.c(0)),[s,plan,p,lr,m])
    f.put(s,plan,8,m);f.put(s,plan,24,f.c(1))
    f.ret(f.call("tsgd229_update",s,p,m,lr))
    s,p,g,lr,mu,m=f.block("later",["mutbuf"]+["u64"]*5)
    updated=f.call(P+"momentum_update",s,m,g,mu)
    s,p,lr,m=f.req(f.cmp("eq",updated,f.c(1)),[s,p,lr,m])
    f.ret(f.call("tsgd229_update",s,p,m,lr))
    return f.finish()

def zero_none():
    f=F("zero_none",["mutbuf","u64"]);s,p=f.args
    valid=f.call(P+"parameter_valid",s,p)
    s,p=f.req(f.cmp("eq",valid,f.c(1)),[s,p],bad="error7",badargs=[s])
    f.ret(f.call("gradient_unbind",s,p))
    return f.finish()

def zero_values():
    f=F("zero_values",["mutbuf","u64"]);s,p=f.args
    valid=f.call(P+"parameter_valid",s,p)
    s,p=f.req(f.cmp("eq",valid,f.c(1)),[s,p],bad="error7",badargs=[s])
    g=f.call("gradient_binding",s,p)
    s,g=f.req(f.cmp("eq",f.get(s,f.c(0)),f.c(0)),[s,g])
    f.br(f.cmp("eq",g,f.c(0)),"yes",[],"bound",[s,g])
    s,g=f.block("bound",["mutbuf","u64"])
    valid=f.call("tb220_grad_valid",s,g)
    s,g=f.req(f.cmp("eq",valid,f.c(1)),[s,g],bad="error9",badargs=[s])
    can=f.call("version_can_bump",s,g,f.c(1))
    s,g=f.req(f.cmp("eq",can,f.c(1)),[s,g])
    gp=f.call("dptr",s,g);n=f.get(s,gp,8);ga=f.get(s,gp,16)
    f.jump("loop",[s,g,n,ga,f.c(0)])
    s,g,n,ga,i=f.block("loop",["mutbuf"]+["u64"]*4)
    f.br(f.cmp("lt",i,n),"element",[s,g,n,ga,i],"done",[s,g])
    s,g,n,ga,i=f.block("element",["mutbuf"]+["u64"]*4)
    at=f.op("int.add.wrap",ga,f.op("int.mul.wrap",i,f.c(2)))
    wrote=f.call("typed_store",s,at,f.c(2),f.c(0))
    s,g,n,ga,i=f.req(f.cmp("eq",wrote,f.c(1)),[s,g,n,ga,i])
    f.jump("loop",[s,g,n,ga,f.op("int.add.wrap",i,f.c(1))])
    s,g=f.block("done",["mutbuf","u64"]);f.ret(f.call("bump_version",s,g))
    return f.finish()

def owned_gate():
    f=F("owned_gate",["mutbuf","u64"]);s,p=f.args
    s,p=f.req(f.cmp("eq",f.call(P+"family",s),f.c(1)),[s,p])
    s,p=f.req(f.cmp("eq",f.call(P+"typed_node",s,p),f.c(1)),[s,p])
    pp=f.call("dptr",s,p);refs=f.get(s,pp,312)
    good=f.both(f.cmp("gt",refs,f.c(0)),f.cmp("le",refs,f.c(4294967295)))
    f.ret(f.val("u64","select",good,f.c(1),f.c(0)))
    return f.finish()

def base_extension():
    f=F("base_extension",["mutbuf","u64"]);s,p=f.args
    s,p=f.req(f.cmp("eq",f.call(P+"owned_gate",s,p),f.c(1)),[s,p])
    pp=f.call("dptr",s,p);bound=f.get(s,pp,360)
    f.br(f.cmp("eq",bound,f.c(0)),"unbound",[s,p],"other",[s,p,bound])
    s,p=f.block("unbound",["mutbuf","u64"])
    f.ret(f.call(P+"unbound_layout",s,p))
    s,p,bound=f.block("other",["mutbuf","u64","u64"])
    s,p=f.req(f.cmp("eq",bound,f.c(1)),[s,p])
    f.ret(f.call("tb220_bound_base_valid",s,p))
    return f.finish()

def descriptor_extension():
    f=F("descriptor_extension",["mutbuf","u64"]);s,p=f.args
    s,p=f.req(f.cmp("eq",f.call(P+"family",s),f.c(1)),[s,p])
    s,p=f.req(f.cmp("eq",f.call(P+"typed_node",s,p),f.c(1)),[s,p])
    f.ret(f.call(P+"momentum_valid",s,p))
    return f.finish()

def wrapper(name, prior, extension, owned=False):
    f=F("wrapper_"+name,["mutbuf","u64"]);s,p=f.args
    accepted=f.call(prior,s,p)
    f.br(f.cmp("eq",accepted,f.c(1)),"yes",[],"extension",[s,p])
    s,p=f.block("extension",["mutbuf","u64"])
    if owned:
        s,p=f.req(f.cmp("eq",f.call(P+"owned_gate",s,p),f.c(1)),[s,p])
    f.ret(f.call(extension,s,p))
    return f.finish().replace("fn "+P+"wrapper_"+name+"(","fn "+name+"(",1)

def audit_dispatch():
    f=F("audit_dispatch",["mutbuf","u64"]);s,row=f.args
    kind=f.call("so_uget",s,f.at(row,56))
    f.br(f.cmp("eq",kind,f.c(3)),"typed",[s,row],"old",[s,row])
    s,row=f.block("typed",["mutbuf","u64"])
    f.ret(f.call(P+"audit_record",s,row))
    s,row=f.block("old",["mutbuf","u64"])
    f.ret(f.call(P+"previous_optimizer_audit_record",s,row))
    return f.finish().replace("fn "+P+"audit_dispatch(","fn optimizer_audit_record(",1)

def dispatch():
    f=F("dispatch",["readbuf","mutbuf","mutbuf","u64","u64","u64"])
    r,o,s,rec,at,floor=f.args
    opcode=f.call("getr",r,rec)
    f.br(f.cmp("eq",opcode,f.c(71)),"create",[r,o,s,rec,at,floor],"classify",[r,o,s,rec,at,floor,opcode])
    r,o,s,rec,at,floor=f.block("create",["readbuf","mutbuf","mutbuf"]+["u64"]*3)
    kind=f.call("getr",r,f.at(rec,8))
    f.br(f.cmp("eq",kind,f.c(3)),"typed",[r,o,s,rec,at,floor],"old",[r,o,s,rec,at,floor])
    r,o,s,rec,at,floor,opcode=f.block("classify",["readbuf","mutbuf","mutbuf"]+["u64"]*4)
    scope=f.both(f.cmp("ge",opcode,f.c(72)),f.cmp("le",opcode,f.c(79)))
    r,o,s,rec,at,floor=f.req(scope,[r,o,s,rec,at,floor],bad="old",badargs=[r,o,s,rec,at,floor])
    handle=f.call("getr",r,f.at(rec,8));handle=f.call("resolve_handle",s,handle)
    row=f.call("so_slot_lookup",s,f.c(8),handle)
    r,o,s,rec,at,floor,row=f.req(f.cmp("ne",row,f.c(0)),[r,o,s,rec,at,floor,row],
        bad="old",badargs=[r,o,s,rec,at,floor])
    kind=f.call("so_uget",s,f.at(row,56))
    f.br(f.cmp("eq",kind,f.c(3)),"typed",[r,o,s,rec,at,floor],"old",[r,o,s,rec,at,floor])
    r,o,s,rec,at,floor=f.block("typed",["readbuf","mutbuf","mutbuf"]+["u64"]*3)
    f.ret(f.call(P+"command",r,o,s,rec,at,floor))
    r,o,s,rec,at,floor=f.block("old",["readbuf","mutbuf","mutbuf"]+["u64"]*3)
    f.ret(f.call(P+"previous_owned_optimizer_command",r,o,s,rec,at,floor))
    return f.finish().replace("fn "+P+"dispatch(","fn owned_optimizer_command(",1)

def word_valid():
    f=F("word_valid",["u64","u64"]);i,w=f.args
    f.br(f.cmp("lt",i,f.c(2)),"scalar",[w],"other",[i,w])
    w,=f.block("scalar",["u64"])
    good=f.either(f.cmp("le",w,f.c(2139095039)),f.cmp("eq",w,f.c(2147483648)))
    f.ret(f.val("u64","select",good,f.c(1),f.c(0)))
    i,w=f.block("other",["u64","u64"])
    f.br(f.cmp("lt",i,f.c(4)),"zero_float",[w],"zero_bool",[i,w])
    w,=f.block("zero_float",["u64"])
    good=f.both(f.cmp("le",w,f.c(4294967295)),f.cmp("eq",f.call("absf",w),f.c(0)))
    f.ret(f.val("u64","select",good,f.c(1),f.c(0)))
    i,w=f.block("zero_bool",["u64","u64"])
    good=f.both(f.cmp("le",i,f.c(5)),f.cmp("eq",w,f.c(0)))
    f.ret(f.val("u64","select",good,f.c(1),f.c(0)))
    return f.finish()


def fill_group():
    f=F("fill_group",["readbuf","mutbuf"]+["u64"]*4)
    r,s,blob,index,wire,start=f.args
    mask=f.call("getr",r,f.at(wire,8))
    good=f.cmp("eq",f.c(0),f.c(0))
    for i in range(6):
        default=f.get(s,blob,16+8*i)
        value=f.call("getr",r,f.at(wire,16+8*i))
        selected=f.cmp("ne",f.op("bit.and",mask,f.c(1<<i)),f.c(0))
        value=f.val("u64","select",selected,value,default)
        good=f.both(good,f.cmp("eq",f.call(P+"word_valid",f.c(i),value),f.c(1)))
    r,s,blob,index,wire,start=f.req(good,[r,s,blob,index,wire,start],bad="error7",badargs=[s])
    f.ret(f.call(P+"fill_group_execute",r,s,blob,index,wire,start))
    return f.finish()


def pair_valid():
    f=F("pair_valid",["mutbuf","u64","u64"]);s,p,m=f.args
    valid=f.call(P+"momentum_valid",s,m)
    s,p,m=f.req(f.cmp("eq",valid,f.c(1)),[s,p,m])
    match=f.call("tb220_shape_matches",s,p,m)
    s,p,m=f.req(f.cmp("eq",match,f.c(1)),[s,p,m])
    pp=f.call("dptr",s,p);mp=f.call("dptr",s,m)
    independent=f.both(f.cmp("ne",f.get(s,pp,216),f.get(s,mp,216)),
        f.cmp("ne",f.get(s,pp,224),f.get(s,mp,224)))
    f.ret(f.val("u64","select",independent,f.c(1),f.c(0)))
    return f.finish()

def step():
    f=F("step",["mutbuf","u64"]);s,h=f.args
    blob=f.call(P+"blob",s,h)
    s,h,blob=f.req(f.cmp("ne",blob,f.c(0)),[s,h,blob])
    total=f.get(s,blob,8)
    f.jump("loop",[s,h,blob,total,f.c(0),f.c(0)])
    s,h,blob,total,i,any_grad=f.block("loop",["mutbuf"]+["u64"]*5)
    f.br(f.cmp("lt",i,total),"entry",[s,h,blob,total,i,any_grad],"done",[s,h,any_grad])
    s,h,blob,total,i,any_grad=f.block("entry",["mutbuf"]+["u64"]*5)
    entry=f.call("optimizer_entry_at",s,blob,i)
    p=f.get(s,entry);inc=f.get(s,entry,8)
    pp=f.call(P+"private_tensor",s,p,inc)
    s,h,blob,total,i,any_grad,pp=f.req(f.cmp("ne",pp,f.c(0)),[s,h,blob,total,i,any_grad,pp],
        bad="error9",badargs=[s])
    any_grad=f.op("bit.or",any_grad,f.get(s,pp,360))
    f.jump("loop",[s,h,blob,total,f.op("int.add.wrap",i,f.c(1)),any_grad])
    s,h,any_grad=f.block("done",["mutbuf","u64","u64"])
    f.br(f.cmp("eq",any_grad,f.c(0)),"yes",[],"execute",[s,h])
    s,h=f.block("execute",["mutbuf","u64"])
    f.ret(f.call(P+"step_execute",s,h))
    return f.finish()


def build():
    own=[typed_node(),family(),parameter_valid(),private_tensor(),public_parameter(),valid(),config(),defaults(),
        momentum_value(),momentum_update(),new_momentum(),occurrence(),zero_none(),zero_values(),
        owned_gate(),base_extension(),descriptor_extension(),pair_valid(),step(),word_valid(),fill_group()]
    changed=[dispatch(),audit_dispatch(),
        wrapper("u1542_rankn_adview_base_valid",P+"previous_base_valid",P+"base_extension"),
        wrapper("tb220_bound_base_layout",P+"previous_bound_layout",P+"bound_layout",owned=True),
        wrapper("rankn_descriptor_valid",P+"previous_descriptor_valid",P+"descriptor_extension")]
    return "".join(own), "".join(changed)

if __name__=="__main__":
    added,changed=build()
    root=Path(__file__).resolve().parent
    (root/"kernels.hepta").write_text(added)
    (root/"changes.hepta").write_text(changed)
