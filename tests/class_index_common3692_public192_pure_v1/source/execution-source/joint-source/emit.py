"""Emit the ordinary F32 spatial log-softmax arithmetic correction."""
import importlib.util
from pathlib import Path
PREFIX="classndlog3613_"
def load_dsl():
    path=Path(__file__).parent/"basis-nd3613"/"basis-hia-dsl.py"
    spec=importlib.util.spec_from_file_location("spatial_log_original_dsl",path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.PREFIX=PREFIX;return m
def generate_core():
    D=load_dsl();F,args=D.Function,D.args;out=[]
    def add(f):out.append(f.done())
    def spatial(f,s,y):
        p=f.call("dptr",s,y);r=f.load(s,p)
        last=f.choose(f.op("compare.eq",r,f.const(4)),f.load(s,p,120),f.const(1))
        return f.op("int.mul.wrap",f.load(s,p,112),last)
    f=F("eligible",args("s","y","operation"));s,y,operation=f.start;p=f.call("dptr",s,y);rank=f.load(s,p)
    good=f.op("bool.and",f.op("compare.ge",rank,f.const(3)),f.op("compare.le",rank,f.const(4)))
    good=f.op("bool.and",good,f.op("compare.eq",f.load(s,p,176),f.const(1)))
    good=f.op("bool.and",good,f.op("compare.eq",operation,f.const(21)))
    good=f.op("bool.and",good,f.op("compare.eq",f.call("tensor_dtype",s,y),f.const(0)))
    f.ret(f.choose(good,f.const(1),f.const(0)));add(f)
    f=F("lane",args("s","y","group"));s,y,g=f.start;inner=spatial(f,s,y)
    # Every full chunk is a multiple of eight; only the last chunk has a tail.
    remaining=f.op("int.rem.checked",inner,f.const(8));vector_end=f.op("int.sub.wrap",inner,remaining)
    offset=f.op("int.rem.checked",g,inner)
    f.ret(f.choose(f.op("compare.lt",offset,vector_end),f.const(1),f.const(0)));add(f)
    f=F("forward",args("s","y","group","input"));s,y,g,x=f.start;p=f.call("dptr",s,y)
    classes=f.load(s,p,104);lane=f.own("lane",s,y,g)
    fields=("s","y","group","input","classes","lane","channel","maximum")
    f.jump("maximum_loop",[s,y,g,x,classes,lane,f.const(0),f.const(0xff800000)])
    state=f.block("maximum_loop",args(*fields));s,y,g,x,c,lane,k,m=state
    f.branch(f.op("compare.lt",k,c),"maximum_body",state,"sum_start",[s,y,g,x,c,lane,m])
    state=f.block("maximum_body",args(*fields));s,y,g,x,c,lane,k,m=state
    at=f.call("soft_index",s,y,f.const(1),g,k);word=f.call("tget",s,x,at)
    larger=f.op("compare.ne",f.call("ltf",m,word),f.const(0))
    f.jump("maximum_loop",[s,y,g,x,c,lane,f.op("int.add.wrap",k,f.const(1)),f.choose(larger,word,m)])
    s,y,g,x,c,lane,m=f.block("sum_start",args("s","y","group","input","classes","lane","maximum"))
    sumfields=("s","y","group","input","classes","lane","maximum","channel","sum")
    f.jump("sum_loop",[s,y,g,x,c,lane,m,f.const(0),f.const(0)])
    state=f.block("sum_loop",args(*sumfields));s,y,g,x,c,lane,m,k,total=state
    f.branch(f.op("compare.lt",k,c),"sum_body",state,"logarithm",[s,y,g,x,c,m,total])
    state=f.block("sum_body",args(*sumfields));s,y,g,x,c,lane,m,k,total=state
    at=f.call("soft_index",s,y,f.const(1),g,k);word=f.call("tget",s,x,at)
    difference=f.call("native_softmax_exact_sub",word,m)
    exponential=f.call("native_softmax_exact_exp",difference,lane)
    total=f.call("native_softmax_exact_add",total,exponential)
    f.jump("sum_loop",[s,y,g,x,c,lane,m,f.op("int.add.wrap",k,f.const(1)),total])
    s,y,g,x,c,m,total=f.block("logarithm",args("s","y","group","input","classes","maximum","sum"))
    logarithm=f.call("native_logsoftmax_log_positive",total)
    fields=("s","y","group","input","classes","maximum","logarithm","channel")
    f.jump("write_loop",[s,y,g,x,c,m,logarithm,f.const(0)])
    state=f.block("write_loop",args(*fields));s,y,g,x,c,m,logarithm,k=state
    f.branch(f.op("compare.lt",k,c),"write_body",state,"done",[])
    state=f.block("write_body",args(*fields));s,y,g,x,c,m,logarithm,k=state
    at=f.call("soft_index",s,y,f.const(1),g,k);word=f.call("tget",s,x,at)
    value=f.call("native_softmax_exact_sub",f.call("native_softmax_exact_sub",word,m),logarithm)
    data=f.load(s,f.call("dptr",s,y),16)
    f.call("put4",s,f.op("int.add.wrap",data,f.op("int.mul.wrap",at,f.const(4))),value)
    f.jump("write_loop",[s,y,g,x,c,m,logarithm,f.op("int.add.wrap",k,f.const(1))])
    f.block("done",[]);f.ret(f.const(1));add(f)
    f=F("backward_exp",args("s","y","group","word"));s,y,g,w=f.start
    f.branch(f.op("compare.ne",f.own("eligible",s,y,f.load(s,f.call("dptr",s,y),40)),f.const(0)),"spatial",[s,y,g,w],"original",[w])
    s,y,g,w=f.block("spatial",args("s","y","group","word"))
    f.ret(f.call("native_softmax_exact_exp",w,f.own("lane",s,y,g)))
    w,=f.block("original",args("word"));f.ret(f.call("classnll3410_log_exp_payload",w));add(f)
    f=F("backward_value",args("s","y","exponential","gradient","sum"));s,y,e,g,total=f.start
    f.branch(f.op("compare.ne",f.own("eligible",s,y,f.load(s,f.call("dptr",s,y),40)),f.const(0)),"spatial",[e,g,total],"original",[s,y,e,g,total])
    e,g,total=f.block("spatial",args("exponential","gradient","sum"));f.ret(f.call("classnll3410_log_fnma",e,total,g))
    s,y,e,g,total=f.block("original",args("s","y","exponential","gradient","sum"));f.ret(f.call("classnll3410_log_value",s,y,e,g,total));add(f)
    return out

