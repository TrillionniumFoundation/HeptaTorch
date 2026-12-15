#!/usr/bin/env python3
"""Author opcode211 query lookup without refreshing an existing view's saved Version."""
from pathlib import Path
import json

P = "view_ro211_"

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

def lookup():
    f=F("lookup",["mutbuf","u64","u64"]);s,token,action=f.args
    readonly=f.either(f.cmp("eq",action,f.c(2)),f.cmp("eq",action,f.c(3)))
    f.br(readonly,"read_lookup",[s,token],"inherited",[s,token])
    s,token=f.block("inherited",["mutbuf","u64"])
    f.ret(f.call("u1542_rankn_adview_lookup",s,token))
    s,token=f.block("read_lookup",["mutbuf","u64"])
    node=f.call("rankn_previous_public_node",s,token)
    f.br(f.cmp("eq",node,f.c(0)),"absent",[],"validate",[s,node])
    f.block("absent");f.ret(f.c(0))
    s,node=f.block("validate",["mutbuf","u64"])
    valid=f.call("u1542_rankn_adview_public_state_valid",s,node)
    s,node=f.req(f.cmp("eq",valid,f.c(1)),[s,node],"error9",[s])
    p=f.call("dptr",s,node);view=f.get(s,p,664)
    f.br(f.cmp("eq",view,f.c(1)),"version",[s,node],"base",[node])
    node,=f.block("base",["u64"]);f.ret(node)
    s,node=f.block("version",["mutbuf","u64"])
    f.call("tversion",s,node)
    f.ret(node)
    return f.finish()

def build():
    return lookup()

if __name__=="__main__":
    (Path(__file__).resolve().parent/"kernels.hepta").write_text(build())
