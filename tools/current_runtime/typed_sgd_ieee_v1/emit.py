#!/usr/bin/env python3
"""Author full raw16 arithmetic for the independent typed SGD IEEE successor."""
from pathlib import Path
import json

P = "tsgd_ieee_"

class F:
    def __init__(self, name, types):
        self.name = name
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

def readable():
    f=F(P+"readable_word",["u64","u64"]);word,dtype=f.args
    kind=f.either(f.cmp("eq",dtype,f.c(5)),f.cmp("eq",dtype,f.c(6)))
    okay=f.both(kind,f.cmp("le",word,f.c(65535)))
    f.ret(f.val("u64","select",okay,f.c(1),f.c(0)))
    return f.finish()


def fma32():
    f=F(P+"fma32",["u64"]*3);a,b,c=f.args
    mask=f.c(2147483647);inf=f.c(2139095040)
    f.br(f.cmp("gt",f.op("bit.and",a,mask),inf),"nan",[a],"second",[a,b,c])
    a,b,c=f.block("second",["u64"]*3)
    f.br(f.cmp("gt",f.op("bit.and",b,f.c(2147483647)),f.c(2139095040)),
         "nan",[b],"third",[a,b,c])
    a,b,c=f.block("third",["u64"]*3)
    f.br(f.cmp("gt",f.op("bit.and",c,f.c(2147483647)),f.c(2139095040)),
         "nan",[c],"calculate",[a,b,c])
    x,=f.block("nan",["u64"]);f.ret(f.op("bit.or",x,f.c(4194304)))
    a,b,c=f.block("calculate",["u64"]*3)
    result=f.call("fmaf",a,b,c)
    invalid=f.cmp("gt",f.op("bit.and",result,f.c(2147483647)),f.c(2139095040))
    f.ret(f.val("u64","select",invalid,f.c(4290772992),result))
    return f.finish()


def value():
    f=F("tsgd229_value",["u64"]*6);p,g,a,d,i,span=f.args
    pf=f.call("half_mul_to_f32",p,d);gf=f.call("half_mul_to_f32",g,d)
    f.br(f.cmp("lt",i,span),"vector",[pf,gf,a,d],"scalar",[pf,gf,a,d])
    p,g,a,d=f.block("vector",["u64"]*4)
    result=f.call(P+"fma32",g,a,p)
    f.ret(f.call("half_mul_cast",result,f.c(0),d,f.c(65535)))
    p,g,a,d=f.block("scalar",["u64"]*4)
    product=f.call("half_mul_f32",g,a,f.c(0))
    narrowed=f.call("half_mul_cast",product,f.c(0),d,f.c(32704))
    widened=f.call("half_mul_to_f32",narrowed,d)
    result=f.call("half_addsub_f32",p,widened,f.c(1),f.c(0))
    f.ret(f.call("half_mul_cast",result,f.c(0),d,f.c(32704)))
    return f.finish()


def build():
    return "".join((value(),readable(),fma32()))


if __name__=="__main__":
    (Path(__file__).resolve().parent/"kernels.hepta").write_text(build())
