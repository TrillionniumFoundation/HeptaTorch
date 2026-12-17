#!/usr/bin/env python3
"""Generate an explicit compensated degree-ten HIA backend from the public table.

The 60 interval coefficients come from glibc 2.39 svml_d_tanh4_core_avx2.S,
Copyright (C) 2021-2024 Free Software Foundation, Inc., LGPL-2.1-or-later.
The full original source is retained beside this generator. The arithmetic
deliberately uses its low constant in a compensated reconstruction; it is not
claimed to be the original glibc AVX2 instruction sequence or an MKL replica.
"""
import hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
ASSEMBLY=dict(bytes=69864,sha256="00d4275f08591350868ed9522a04455d8c758d82fc3293ab038945b6411b5b04")
TARGET="f64ad_precise_tanh_word"
def need(v,m):
    if not v: raise ValueError(m)
def pin(b): return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def coefficients():
    raw=(HERE/"svml_d_tanh4_core_avx2.S").read_bytes();need(pin(raw)==ASSEMBLY,"whole original public coefficient source")
    text=raw.decode();table=text.split("__svml_dtanh_data_internal:\n",1)[1].split("\n\t.align\t32",1)[0]
    values=[int(x,16) for x in re.findall(r"\.quad\s+(0x[0-9A-Fa-f]+)",table)]
    need(len(values)==60*16,"all sixty complete sixteen-word table records")
    need(len(re.findall(r"^\s*vfmadd213pd ",text,re.M))==10,"whole public ten-FMA main path")
    return [values[i:i+16] for i in range(0,len(values),16)]
def generate():
    rows=coefficients();lines=[];serial=0
    def block(name,args):
        names=[name+"_"+arg for arg in args]
        lines.append("block "+name+"("+",".join(n+":u64" for n in names)+")")
        return names
    def emit(op,args=(),typ="u64",attrs=None):
        nonlocal serial
        serial+=1;name="avxha"+str(serial)
        lines.append("  "+name+":"+typ+" = "+op+"("+",".join(args)+")"+(" "+json.dumps(attrs,separators=(",",":")) if attrs else ""))
        return name
    def constant(value): return emit("const",attrs={"value":value})
    def call(name,*args): return emit("call",args,attrs={"function":name})
    def branch(condition,a,args_a,b,args_b):
        lines.append("  branch "+condition+" "+a+"("+",".join(args_a)+") "+b+"("+",".join(args_b)+")")
    def jump(name,*args):lines.append("  jump "+name+"("+",".join(args)+")")
    def ret(value):lines.append("  ret("+value+")")
    lines.append("fn "+TARGET+"(start_x:u64) -> (u64) effects(read,write,trap) entry(start)")
    x,=block("start",["x"]);m=emit("bit.and",[x,constant(0x7fffffffffffffff)])
    inf=constant(0x7ff0000000000000);isnan=emit("compare.gt",[m,inf],"bool")
    branch(isnan,"nan",[x],"infinity_test",[x,m])
    x,=block("nan",["x"]);ret(call("add64",x,x))
    x,m=block("infinity_test",["x","magnitude"]);inf=constant(0x7ff0000000000000)
    branch(emit("compare.eq",[m,inf],"bool"),"infinity",[x],"interval",[x,m])
    x,=block("infinity",["x"]);sign=emit("bit.and",[x,constant(0x8000000000000000)]);ret(emit("bit.or",[sign,constant(0x3ff0000000000000)]))
    x,m=block("interval",["x","magnitude"])
    high=emit("int.shr.checked",[m,constant(32)]);masked=emit("bit.and",[high,constant(0x7ffe0000)])
    minimum=constant(0x3fbe0000);maximum=constant(0x760000);difference=emit("int.sub.wrap",[masked,minimum])
    below=emit("compare.lt",[masked,minimum],"bool");clamped=emit("select",[below,constant(0),difference])
    above=emit("compare.gt",[clamped,maximum],"bool");clamped=emit("select",[above,maximum,clamped])
    index=emit("int.shr.checked",[clamped,constant(17)])
    branch(emit("compare.le",[index,constant(29)],"bool"),"dispatch_low",[x,m,index],"dispatch_high",[x,m,index])
    x,m,index=block("dispatch_low",["x","magnitude","index"])
    branch(emit("compare.le",[index,constant(14)],"bool"),"dispatch_q0",[x,m,index],"dispatch_q1",[x,m,index])
    x,m,index=block("dispatch_high",["x","magnitude","index"])
    branch(emit("compare.le",[index,constant(44)],"bool"),"dispatch_q2",[x,m,index],"dispatch_q3",[x,m,index])
    for quarter in range(4):
        x,m,index=block("dispatch_q"+str(quarter),["x","magnitude","index"])
        ret(call("f64tanh3136_avx2_q"+str(quarter),x,m,index))
    lines.append("end")
    def tree(lo,hi):
        name="range_%d_%d"%(lo,hi);x,m,index=block(name,["x","magnitude","index"])
        if lo!=hi:
            middle=(lo+hi)//2;condition=emit("compare.le",[index,constant(middle)],"bool")
            branch(condition,"range_%d_%d"%(lo,middle),[x,m,index],"range_%d_%d"%(middle+1,hi),[x,m,index]);tree(lo,middle);tree(middle+1,hi);return
        row=rows[lo];cs=[constant(v) for v in row[:13]]
        y=call("add64",m,cs[12]);value=cs[11]
        for c in reversed(cs[3:11]):value=call("native_elu_fma64",value,y,c)
        product=call("mul64",value,y)
        low=call("native_elu_fma64",product,y,cs[0])
        linear=call("native_elu_fma64",y,cs[2],low)
        value=call("add64",linear,cs[1])
        sign=emit("bit.and",[x,constant(0x8000000000000000)]);ret(emit("bit.or",[value,sign]))
    for quarter in range(4):
        lo=quarter*15;hi=lo+14;name="range_%d_%d"%(lo,hi)
        args=",".join(name+"_"+v+":u64" for v in ["x","magnitude","index"])
        lines.append("fn f64tanh3136_avx2_q"+str(quarter)+"("+args+") -> (u64) effects(read,write,trap) entry("+name+")")
        tree(lo,hi);lines.append("end")
    return "\n".join(lines)+"\n"
if __name__=="__main__": print(generate(),end="")
