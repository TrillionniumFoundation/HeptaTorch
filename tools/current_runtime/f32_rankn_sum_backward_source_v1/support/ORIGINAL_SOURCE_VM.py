"""Bounded, cut-free HIA integer/byte-buffer interpreter for recorded Owners.

Unsupported instructions fail explicitly.  It does not execute native code,
import an oracle, or substitute a boolean result for a production callee.
"""
import collections
import json
import re

MASK = (1 << 64) - 1
HEAD = re.compile(r"fn ([A-Za-z0-9_]+)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(([A-Za-z0-9_]+)\)")
BLOCK = re.compile(r"block ([A-Za-z0-9_]+)\(([^\n]*)\)")
EXPR = re.compile(r"([A-Za-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?")
EDGE = re.compile(r"([A-Za-z0-9_]+)\(([^)]*)\)")


def args(text):
    return text.split(",") if text else []


def parse(text):
    lines = text.splitlines()
    h = HEAD.fullmatch(lines[0])
    assert h and lines[-1] == "end"
    f = {"name":h[1],"params":[x.split(":") for x in args(h[2])],"returns":args(h[3]),"entry":h[5],"blocks":{}}
    current = None
    for line in lines[1:-1]:
        m = BLOCK.fullmatch(line)
        if m:
            assert m[1] not in f["blocks"]
            current = {"params":[x.split(":") for x in args(m[2])],"code":[]}
            f["blocks"][m[1]] = current
        elif line.startswith("  jump "):
            m = EDGE.fullmatch(line[7:]); assert m
            current["code"].append(("jump",m[1],args(m[2])))
        elif line.startswith("  branch "):
            test, yes, no = line[9:].split()
            y,n = EDGE.fullmatch(yes),EDGE.fullmatch(no);assert y and n
            current["code"].append(("branch",test,y[1],args(y[2]),n[1],args(n[2])))
        elif line.startswith("  ret("):
            assert line.endswith(")")
            current["code"].append(("ret",args(line[6:-1])))
        else:
            left, right = line[2:].split(" = ",1)
            m=EXPR.fullmatch(right); assert m, line
            outputs=[] if left == "_" else [x.split(":") for x in left.split(",")]
            current["code"].append(("op",outputs,m[1],args(m[2]),json.loads(m[3]) if m[3] else {}))
    return f


class SourceTrap(Exception):
    pass


class VM:
    def __init__(self, texts, maximum_steps=20_000_000):
        self.texts=texts
        self.parsed={}
        self.steps=0
        self.maximum_steps=maximum_steps
        self.calls=collections.Counter()
        self.blocks=collections.Counter()
        self.returns=[]
        self.stores=[]
        self.stack=[]

    def run(self, name, values):
        self.calls[name]+=1
        self.stack.append(name)
        try:
            if name not in self.parsed:self.parsed[name]=parse(self.texts[name])
            f=self.parsed[name];label=f["entry"]
            while True:
                self.blocks[(name,label)]+=1
                b=f["blocks"][label]
                assert len(values)==len(b["params"]),(name,label)
                scope=dict(zip([n for n,t in b["params"]],values))
                for inst in b["code"]:
                    self.steps+=1
                    if self.steps>self.maximum_steps:raise SourceTrap("source step limit")
                    kind=inst[0]
                    if kind=="jump":
                        label,values=inst[1],[scope[n] for n in inst[2]];break
                    if kind=="branch":
                        edge=inst[2:4] if scope[inst[1]] else inst[4:6]
                        label,values=edge[0],[scope[n] for n in edge[1]];break
                    if kind=="ret":
                        result=tuple(scope[n] for n in inst[1])
                        assert len(result)==len(f["returns"])
                        if not any(isinstance(x,(bytes,bytearray,memoryview)) for x in result):
                            self.returns.append({"function":name,"result":list(result)})
                        return result[0] if len(result)==1 else result
                    _,outputs,op,names,attr=inst
                    a=[scope[n] for n in names]
                    result=self.op(op,a,attr,outputs)
                    if not outputs:continue
                    results=(result,) if len(outputs)==1 else result
                    assert len(results)==len(outputs),(op,outputs)
                    for (n,t),value in zip(outputs,results):
                        if t=="bool":assert type(value) is bool,(name,n,value)
                        elif t.startswith("u") and isinstance(value,int):
                            assert type(value) is int and 0<=value<(1<<(64 if t=="usize" else int(t[1:]))),(name,n,value)
                        scope[n]=value
                else:raise SourceTrap("missing block terminator")
        except Exception as e:
            if not hasattr(e,"hia_stack"):e.hia_stack=list(self.stack)
            raise
        finally:self.stack.pop()

    def op(self,op,a,attr,outputs):
        if op=="const":return attr["value"]
        if op=="call":return self.run(attr["function"],a)
        if op.startswith("compare."):
            return {"eq":lambda:a[0]==a[1],"ne":lambda:a[0]!=a[1],"lt":lambda:a[0]<a[1],
                    "le":lambda:a[0]<=a[1],"gt":lambda:a[0]>a[1],"ge":lambda:a[0]>=a[1]}[op[8:]]()
        if op=="bool.and":return a[0] and a[1]
        if op=="bool.or":return a[0] or a[1]
        if op=="bool.not":return not a[0]
        if op=="bit.and":return a[0]&a[1]
        if op=="bit.or":return a[0]|a[1]
        if op=="bit.xor":return a[0]^a[1]
        if op=="select":return a[1] if a[0] else a[2]
        if op=="int.cast":
            assert attr=={"mode":"wrap"}
            t=outputs[0][1]
            return a[0]&((1<<(64 if t=="usize" else int(t[1:])))-1)
        if op.startswith("int."):
            which,mode=op.split(".")[1:]
            if which in ("shl","shr") and not 0<=a[1]<64:raise SourceTrap("shift count")
            if which in ("div","rem") and a[1]==0:raise SourceTrap("zero divisor")
            value={"add":lambda:a[0]+a[1],"sub":lambda:a[0]-a[1],"mul":lambda:a[0]*a[1],
                   "shl":lambda:a[0]<<a[1],"shr":lambda:a[0]>>a[1],
                   "div":lambda:a[0]//a[1],"rem":lambda:a[0]%a[1]}[which]()
            if mode=="checked" and which not in ("shl","shr") and not 0<=value<=MASK:raise SourceTrap("integer overflow")
            return value&MASK
        if op=="buffer.len":return len(a[0])
        if op=="buffer.load":
            if not 0<=a[1]<len(a[0]):raise SourceTrap("load bounds")
            return a[0][a[1]]
        if op=="buffer.store":
            if not 0<=a[1]<len(a[0]):raise SourceTrap("store bounds")
            before=a[0][a[1]];a[0][a[1]]=a[2]
            self.stores.append([a[1],before,a[2]])
            return None
        if op=="buffer.fill_range":
            target,start,length,value=a
            if not 0<=start<=len(target) or not 0<=length<=len(target)-start:
                raise SourceTrap("fill range bounds")
            if not 0<=value<=255:raise SourceTrap("fill byte range")
            before=bytes(target[start:start+length])
            target[start:start+length]=bytes([value])*length
            self.stores.extend([start+i,x,value] for i,x in enumerate(before))
            return None
        raise SourceTrap("unsupported source opcode: "+op)
