#!/usr/bin/env python3
"""Author rank-N narrow_copy HIA. No host executes Tensor arithmetic."""
import argparse
import json
from pathlib import Path

PREFIX = "rankn_narrow_copy"
# Assigned only after the complete fixed-main dispatcher census.
WIRE = 60002

class Function:
    def __init__(self, name, args):
        self.name, self.counter = name, 0
        self.lines = [f"fn {name}({','.join(n+':'+t for n,t in args)}) -> (u64) effects(read,write,trap) entry(start)"]
        self.start_args = args
    def block(self, name, args):
        pairs = args if name == "start" else [(name+"_"+n,t) for n,t in args]
        self.lines.append("block "+name+"("+",".join(n+":"+t for n,t in pairs)+")")
        return [n for n,t in pairs]
    def ins(self, typ, op, args=(), attrs=None):
        self.counter += 1
        n = "v"+str(self.counter)
        line = f"  {n}:{typ} = {op}("+",".join(args)+")"
        if attrs is not None:
            line += " "+json.dumps(attrs, separators=(",",":"))
        self.lines.append(line)
        return n
    def c(self, value): return self.ins("u64","const",attrs={"value":value})
    def call(self, name, *args): return self.ins("u64","call",args,{"function":name})
    def op(self, op, *args): return self.ins("bool" if op.startswith(("compare.","bool.")) else "u64",op,args)
    def select(self, cond,a,b): return self.ins("u64","select",(cond,a,b))
    def jump(self, name, *args): self.lines.append("  jump "+name+"("+",".join(args)+")")
    def branch(self, cond, yes, ya, no, na):
        self.lines.append("  branch "+cond+" "+yes+"("+",".join(ya)+") "+no+"("+",".join(na)+")")
    def ret(self, value): self.lines.append("  ret("+value+")")
    def end(self): return "\n".join(self.lines+["end"])+"\n"
    def field(self,s,p,offset): return self.call("getw",s,self.op("int.add.wrap",p,self.c(offset)))
    def error(self, block, code):
        s,=self.block(block,[("s","mutbuf")])
        self.ret(self.call("terror",s,self.c(code)))

def shape():
    f=Function(PREFIX+"_shape",[("s","mutbuf"),("source","u64"),("axis","u64"),("length","u64"),("rank","u64"),("output","u64")])
    s,source,axis,length,rank,out=f.block("start",f.start_args)
    inp=f.call("rankn_shape_base",s,source)
    f.jump("loop",s,inp,axis,length,rank,out,f.c(0))
    args=[("s","mutbuf"),("input","u64"),("axis","u64"),("length","u64"),("rank","u64"),("output","u64"),("index","u64")]
    s,inp,axis,length,rank,out,i=f.block("loop",args)
    f.branch(f.op("compare.lt",i,rank),"write",[s,inp,axis,length,rank,out,i],"done",[])
    s,inp,axis,length,rank,out,i=f.block("write",args)
    delta=f.op("int.mul.wrap",i,f.c(8))
    old=f.call("getw",s,f.op("int.add.wrap",inp,delta))
    value=f.select(f.op("compare.eq",i,axis),length,old)
    f.call("putw",s,f.op("int.add.wrap",out,delta),value)
    f.jump("loop",s,inp,axis,length,rank,out,f.op("int.add.wrap",i,f.c(1)))
    f.block("done",[]);f.ret(f.c(1))
    return f.end()

def fill():
    f=Function(PREFIX+"_fill",[("s","mutbuf"),("source","u64"),("output","u64"),("axis","u64"),("start_at","u64")])
    s,src,out,axis,start=f.block("start",f.start_args)
    available=f.call("rankn_clone_common_available",s,src)
    f.branch(f.op("compare.ne",available,f.c(0)),"metadata",[s,src,out,axis,start,available],"corrupt",[s])
    s,src,out,axis,start,available=f.block("metadata",[("s","mutbuf"),("source","u64"),("output","u64"),("axis","u64"),("start_at","u64"),("available","u64")])
    sp=f.call("dptr",s,src);op=f.call("dptr",s,out)
    rank=f.call("getw",s,sp);shape=f.call("rankn_shape_base",s,out);strides=f.call("rankn_stride_base",s,src)
    sd=f.field(s,sp,16);od=f.field(s,op,16);count=f.field(s,op,8)
    dtype=f.call("tensor_dtype",s,src);width=f.call("dtype_width",dtype)
    contiguous=f.call("rankn_i64_default_contiguous",s,src)
    bool_dtype=f.op("compare.eq",dtype,f.c(1));noncontig=f.op("compare.eq",contiguous,f.c(0))
    normalize=f.select(f.op("bool.and",bool_dtype,noncontig),f.c(1),f.c(0))
    stride=f.call("getw",s,f.op("int.add.wrap",strides,f.op("int.mul.wrap",axis,f.c(8))))
    # Nonempty output implies start<axis extent. Bound before multiplying.
    zero=f.c(0);denom=f.select(f.op("compare.eq",start,zero),f.c(1),start)
    limit=f.op("int.div.checked",f.op("int.sub.wrap",available,f.c(1)),denom)
    bounded=f.op("bool.or",f.op("compare.eq",start,zero),f.op("compare.le",stride,limit))
    bias=f.op("int.mul.wrap",start,stride)
    args=[("s","mutbuf"),("rank","u64"),("shape","u64"),("strides","u64"),("source_data","u64"),("output_data","u64"),("count","u64"),("available","u64"),("width","u64"),("bias","u64"),("normalize","u64"),("index","u64")]
    values=[s,rank,shape,strides,sd,od,count,available,width,bias,normalize,zero]
    f.branch(bounded,"loop",values,"corrupt",[s])
    vs=f.block("loop",args);s,rank,shape,strides,sd,od,count,available,width,bias,norm,i=vs
    f.branch(f.op("compare.lt",i,count),"offset",vs,"done",[])
    vs=f.block("offset",args);s,rank,shape,strides,sd,od,count,available,width,bias,norm,i=vs
    remaining=f.op("int.sub.wrap",available,bias)
    encoded=f.call("rankn_checked_linear_offset",s,rank,shape,strides,i,remaining)
    f.branch(f.op("compare.ne",encoded,f.c(0)),"copy",vs+[encoded],"corrupt",[s])
    vs=f.block("copy",args+[("encoded","u64")]);s,rank,shape,strides,sd,od,count,available,width,bias,norm,i,enc=vs
    relative=f.op("int.add.wrap",bias,f.op("int.sub.wrap",enc,f.c(1)))
    at=f.op("int.add.wrap",sd,f.op("int.mul.wrap",relative,width))
    word=f.call("typed_load",s,at,width)
    canonical=f.select(f.op("compare.ne",word,f.c(0)),f.c(1),f.c(0))
    stored=f.select(f.op("compare.ne",norm,f.c(0)),canonical,word)
    dest=f.op("int.add.wrap",od,f.op("int.mul.wrap",i,width))
    wrote=f.call("typed_store",s,dest,width,stored)
    nxt=f.op("int.add.wrap",i,f.c(1))
    f.branch(f.op("compare.ne",wrote,f.c(0)),"loop",[s,rank,shape,strides,sd,od,count,available,width,bias,norm,nxt],"corrupt",[s])
    f.block("done",[]);f.ret(f.c(1))
    f.error("corrupt",9)
    return f.end()

def make():
    f=Function(PREFIX+"_make",[("s","mutbuf"),("source","u64"),("axis","u64"),("start_at","u64"),("length","u64")])
    s,src,axis,start,length=f.block("start",f.start_args)
    rank=f.call("getw",s,f.call("dptr",s,src))
    size=f.op("int.add.wrap",f.c(64),f.op("int.mul.wrap",rank,f.c(16)))
    geo=f.call("alloc",s,size);hold=f.call("getw",s,f.c(80))
    f.branch(f.op("compare.eq",f.call("getw",s,f.c(0)),f.c(0)),"shape",[s,src,axis,start,length,rank,geo,hold],"failed",[])
    s,src,axis,start,length,rank,geo,hold=f.block("shape",[("s","mutbuf"),("source","u64"),("axis","u64"),("start_at","u64"),("length","u64"),("rank","u64"),("geometry","u64"),("hold","u64")])
    shape_at=f.op("int.add.wrap",geo,f.c(64))
    shaped=f.call(PREFIX+"_shape",s,src,axis,length,rank,shape_at)
    encoded=f.call("rankn_i64_binary_count",s,rank,shape_at)
    ok=f.op("bool.and",f.op("compare.eq",shaped,f.c(1)),f.op("compare.ne",encoded,f.c(0)))
    args=[("s","mutbuf"),("source","u64"),("axis","u64"),("start_at","u64"),("rank","u64"),("geometry","u64"),("hold","u64"),("shape","u64"),("encoded","u64")]
    f.branch(ok,"strides",[s,src,axis,start,rank,geo,hold,shape_at,encoded],"failed",[])
    s,src,axis,start,rank,geo,hold,shape_at,encoded=f.block("strides",args)
    strides=f.op("int.add.wrap",shape_at,f.op("int.mul.wrap",rank,f.c(8)))
    stride_ok=f.call("rankn_i64_binary_strides",s,rank,shape_at,strides)
    count=f.op("int.sub.wrap",encoded,f.c(1))
    f.branch(f.op("compare.eq",stride_ok,f.c(1)),"descriptor",[s,src,axis,start,rank,geo,hold,count],"failed",[])
    s,src,axis,start,rank,geo,hold,count=f.block("descriptor",[("s","mutbuf"),("source","u64"),("axis","u64"),("start_at","u64"),("rank","u64"),("geometry","u64"),("hold","u64"),("count","u64")])
    dtype=f.call("tensor_dtype",s,src);zero=f.c(0)
    node=f.call("rankn_make_descriptor",s,dtype,rank,count,count,zero,geo,hold,zero)
    f.branch(f.op("compare.ne",node,zero),"empty",[s,src,axis,start,count,node],"failed",[])
    s,src,axis,start,count,node=f.block("empty",[("s","mutbuf"),("source","u64"),("axis","u64"),("start_at","u64"),("count","u64"),("node","u64")])
    f.branch(f.op("compare.eq",count,f.c(0)),"validate",[s,node],"fill",[s,src,axis,start,node])
    s,src,axis,start,node=f.block("fill",[("s","mutbuf"),("source","u64"),("axis","u64"),("start_at","u64"),("node","u64")])
    filled=f.call(PREFIX+"_fill",s,src,node,axis,start)
    f.branch(f.op("compare.eq",filled,f.c(1)),"validate",[s,node],"failed",[])
    s,node=f.block("validate",[("s","mutbuf"),("node","u64")])
    valid=f.call("rankn_descriptor_valid",s,node)
    f.branch(f.op("compare.eq",valid,f.c(1)),"done",[node],"corrupt",[s])
    node,=f.block("done",[("node","u64")]);f.ret(node)
    f.error("corrupt",9)
    f.block("failed",[]);f.ret(f.c(0))
    return f.end()

def tensor():
    f=Function(PREFIX+"_tensor",[("s","mutbuf"),("source","u64"),("dim","u64"),("start_at","u64"),("length","u64")])
    s,src,dim,start,length=f.block("start",f.start_args)
    valid=f.call("rankn_views_admit",s,src)
    args=[("s","mutbuf"),("source","u64"),("dim","u64"),("start_at","u64"),("length","u64")]
    f.branch(f.op("compare.eq",valid,f.c(1)),"rank",[s,src,dim,start,length],"failed",[])
    s,src,dim,start,length=f.block("rank",args)
    rank=f.call("getw",s,f.call("dptr",s,src))
    f.branch(f.op("compare.ne",rank,f.c(0)),"dimension",[s,src,dim,start,length,rank],"unsupported",[s])
    s,src,dim,start,length,rank=f.block("dimension",args+[("rank","u64")])
    # TensorShape.cpp uses TORCH_CHECK for a nonnegative out-of-range dim,
    # but maybe_wrap_dim (IndexError) for an invalid negative dim.
    negative_dim=f.op("compare.ge",dim,f.c(9223372036854775808))
    bounded_dim=f.op("compare.lt",dim,rank)
    f.branch(f.op("bool.or",negative_dim,bounded_dim),"normalize",[s,src,dim,start,length,rank],"unsupported",[s])
    s,src,dim,start,length,rank=f.block("normalize",args+[("rank","u64")])
    axis1=f.call("rankn_i64_dim_normalize",s,rank,dim)
    f.branch(f.op("compare.ne",axis1,f.c(0)),"range",[s,src,start,length,axis1],"failed",[])
    s,src,start,length,axis1=f.block("range",[("s","mutbuf"),("source","u64"),("start_at","u64"),("length","u64"),("axis1","u64")])
    axis=f.op("int.sub.wrap",axis1,f.c(1));shape_at=f.call("rankn_shape_base",s,src)
    size=f.call("getw",s,f.op("int.add.wrap",shape_at,f.op("int.mul.wrap",axis,f.c(8))))
    negative=f.op("compare.ge",start,f.c(9223372036854775808))
    normalized=f.select(negative,f.op("int.add.wrap",start,size),start)
    # Upstream checks the start interval before the signed length predicate.
    f.branch(f.op("compare.le",normalized,size),"length_sign",[s,src,axis,normalized,length,size],"index_error",[s])
    s,src,axis,start,length,size=f.block("length_sign",[("s","mutbuf"),("source","u64"),("axis","u64"),("start_at","u64"),("length","u64"),("size","u64")])
    f.branch(f.op("compare.lt",length,f.c(9223372036854775808)),"extent",[s,src,axis,start,length,size],"unsupported",[s])
    s,src,axis,start,length,size=f.block("extent",[("s","mutbuf"),("source","u64"),("axis","u64"),("start_at","u64"),("length","u64"),("size","u64")])
    f.branch(f.op("compare.le",length,f.op("int.sub.wrap",size,start)),"make",[s,src,axis,start,length],"unsupported",[s])
    s,src,axis,start,length=f.block("make",[("s","mutbuf"),("source","u64"),("axis","u64"),("start_at","u64"),("length","u64")])
    f.ret(f.call(PREFIX+"_make",s,src,axis,start,length))
    f.error("unsupported",7);f.error("index_error",2)
    f.block("failed",[]);f.ret(f.c(0))
    return f.end()

def command():
    args=[("r","readbuf"),("o","mutbuf"),("s","mutbuf"),("rec","u64"),("at","u64"),("floor","u64")]
    f=Function(PREFIX+"_command",args)
    r,o,s,rec,at,floor=f.block("start",args)
    words=[f.call("getr",r,f.op("int.add.wrap",rec,f.c(i*8))) for i in range(1,8)]
    version,action,handle,dim,start,length,reserved=words
    ok=f.op("bool.and",f.op("compare.eq",version,f.c(1)),f.op("compare.eq",action,f.c(1)))
    ok=f.op("bool.and",ok,f.op("compare.eq",reserved,f.c(0)))
    f.branch(ok,"lookup",[o,s,at,handle,dim,start,length],"format",[s,o,at])
    o,s,at,handle,dim,start,length=f.block("lookup",[("o","mutbuf"),("s","mutbuf"),("at","u64"),("handle","u64"),("dim","u64"),("start_at","u64"),("length","u64")])
    first=f.call("getw",s,f.c(8));source=f.call("rankn_lookup",s,handle)
    f.branch(f.op("compare.ne",source,f.c(0)),"tensor",[o,s,at,source,dim,start,length,first],"failed",[s,o,at])
    o,s,at,source,dim,start,length,first=f.block("tensor",[("o","mutbuf"),("s","mutbuf"),("at","u64"),("source","u64"),("dim","u64"),("start_at","u64"),("length","u64"),("first","u64")])
    node=f.call(PREFIX+"_tensor",s,source,dim,start,length)
    result=f.call("rankn_created_result",s,node,first)
    f.ret(f.call(PREFIX+"_emit_response",s,o,at,result,f.c(0)))
    s,o,at=f.block("format",[("s","mutbuf"),("o","mutbuf"),("at","u64")])
    f.call("terror",s,f.c(7));f.jump("failed",s,o,at)
    s,o,at=f.block("failed",[("s","mutbuf"),("o","mutbuf"),("at","u64")])
    z=f.c(0);f.ret(f.call(PREFIX+"_emit_response",s,o,at,z,z))
    return f.end()

def router():
    args=[("r","readbuf"),("o","mutbuf"),("s","mutbuf"),("rec","u64"),("at","u64"),("floor","u64")]
    f=Function("command",args)
    xs=f.block("start",args);r,o,s,rec,at,floor=xs
    code=f.call("getr",r,rec)
    f.branch(f.op("compare.eq",code,f.c(WIRE)),"selected",xs,"previous",xs)
    ys=f.block("selected",args);f.ret(f.call(PREFIX+"_command",*ys))
    ys=f.block("previous",args);f.ret(f.call(PREFIX+"_previous_command",*ys))
    return f.end()

def build(emit_parent):
    emit=emit_parent.replace("rankn_index_views_emit_response",PREFIX+"_emit_response")
    if emit.count('{"value":160}') != 1:
        raise ValueError("exact original emit opcode")
    emit=emit.replace('{"value":160}','{"value":'+str(WIRE)+'}',1)
    return {PREFIX+"_shape":shape(),PREFIX+"_fill":fill(),PREFIX+"_make":make(),
            PREFIX+"_tensor":tensor(),PREFIX+"_command":command(),
            PREFIX+"_emit_response":emit,"command":router()}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--emit-parent",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    for name,body in build(a.emit_parent.read_text()).items():
        (a.output/(name+".hepta")).write_text(body)
if __name__=="__main__": main()
