#!/usr/bin/env python3
"""Emit real CPU F32 class-index NLL/CE HIA. No host numeric Tensor kernel."""
import importlib.util
from pathlib import Path
PREFIX = "classnll3410_"
GRAPH_KIND = 63270

def load_dsl():
    p = Path(__file__).with_name("basis-hia-dsl.py")
    spec = importlib.util.spec_from_file_location("classnll3410_original_dsl", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.PREFIX = PREFIX
    return m

def generate_core():
    dsl = load_dsl()
    F, args = dsl.Function, dsl.args
    emitted = []
    def add(f):
        emitted.append(f.done())
    def result(f, label, value):
        f.block(label, [])
        f.ret(f.const(value))
    def error(f, label, status):
        s, = f.block(label, args("s"))
        f.ret(f.call("terror", s, f.const(status)))
    def shape(f, s, x):
        p = f.call("dptr", s, x)
        rank = f.load(s, p)
        single = f.op("compare.eq", rank, f.const(1))
        count = f.choose(single, f.const(1), f.load(s, p, 96))
        classes = f.choose(single, f.load(s, p, 96), f.load(s, p, 104))
        return rank, count, classes
    def reduction_at(f, s, p):
        return f.op("bit.and", f.load(s, p, 184), f.const(3))
    def weight_at(f, s, p):
        return f.op("int.shr.checked", f.load(s, p, 184), f.const(2))
    def set_weight(f, s, p, value):
        # Offset192 is the public Tensor Owner slot, never scratch.
        # Operation metadata: reduction bits0..1; raw F32 weight bits2..33.
        packed = f.op("bit.or", reduction_at(f, s, p),
                      f.op("int.shl.checked", value, f.const(2)))
        f.put(s, p, 184, packed)

    # Exact raw-I64 ignore match comes before the unsigned class bound.
    f = F("labels_valid", args("s", "target", "classes", "ignore"))
    s, t, c, ig = f.start
    count = f.load(s, f.call("dptr", s, t), 8)
    names = ("s", "target", "classes", "ignore", "count", "row")
    f.jump("loop", [s, t, c, ig, count, f.const(0)])
    s, t, c, ig, count, row = f.block("loop", args(*names))
    f.branch(f.op("compare.lt", row, count), "label", [s,t,c,ig,count,row], "yes", [])
    s, t, c, ig, count, row = f.block("label", args(*names))
    label = f.call("tget", s, t, row)
    okay = f.op("bool.or", f.op("compare.eq", label, ig), f.op("compare.lt", label, c))
    f.branch(okay, "next", [s,t,c,ig,count,row], "bad", [s])
    s, t, c, ig, count, row = f.block("next", args(*names))
    f.branch(f.op("compare.eq", f.load(s, f.const(0)), f.const(0)), "loop",
             [s,t,c,ig,count,f.op("int.add.wrap",row,f.const(1))], "zero", [])
    result(f,"yes",1); result(f,"zero",0); error(f,"bad",7); add(f)

    # C>=1; F32 rank1/rank2; scalar/vector I64. Weight/smoothing are not exposed.
    f = F("admit", args("s","input","target","reduction","ignore"))
    s,x,t,red,ig = f.start
    f.branch(f.op("compare.ne",f.call("valid_f32",s,x),f.const(0)),
             "target",[s,x,t,red,ig],"zero",[])
    s,x,t,red,ig = f.block("target",args("s","input","target","reduction","ignore"))
    f.branch(f.op("compare.ne",f.call("valid",s,t),f.const(0)),
             "dtype",[s,x,t,red,ig],"zero",[])
    s,x,t,red,ig = f.block("dtype",args("s","input","target","reduction","ignore"))
    tp=f.call("dptr",s,t)
    okay=f.op("bool.and",f.op("compare.eq",f.call("tensor_dtype",s,t),f.const(2)),
              f.op("compare.eq",f.load(s,tp,32),f.const(0)))
    okay=f.op("bool.and",okay,f.op("compare.le",red,f.const(2)))
    f.branch(okay,"ranks",[s,x,t,ig],"unsupported",[s])
    s,x,t,ig=f.block("ranks",args("s","input","target","ignore"))
    xp,tp=f.call("dptr",s,x),f.call("dptr",s,t)
    rank,tr=f.load(s,xp),f.load(s,tp)
    f.branch(f.op("compare.eq",rank,f.const(1)),"unbatched",[s,t,ig,xp,tp,tr],
             "batched",[s,t,ig,xp,tp,rank,tr])
    s,t,ig,xp,tp,tr=f.block("unbatched",args("s","target","ignore","xp","tp","tr"))
    okay=f.op("bool.and",f.op("compare.eq",tr,f.const(0)),
              f.op("compare.eq",f.load(s,tp,8),f.const(1)))
    f.branch(okay,"classes",[s,t,ig,f.load(s,xp,96)],"shape_error",[s])
    s,t,ig,xp,tp,rank,tr=f.block("batched",args("s","target","ignore","xp","tp","rank","tr"))
    okay=f.op("bool.and",f.op("compare.eq",rank,f.const(2)),f.op("compare.eq",tr,f.const(1)))
    okay=f.op("bool.and",okay,f.op("compare.eq",f.load(s,xp,96),f.load(s,tp,96)))
    f.branch(okay,"classes",[s,t,ig,f.load(s,xp,104)],"shape_error",[s])
    s,t,ig,c=f.block("classes",args("s","target","ignore","classes"))
    f.branch(f.op("compare.gt",c,f.const(0)),"labels",[s,t,ig,c],"unsupported",[s])
    s,t,ig,c=f.block("labels",args("s","target","ignore","classes"))
    f.ret(f.own("labels_valid",s,t,c,ig))
    result(f,"zero",0);error(f,"unsupported",7);error(f,"shape_error",2);add(f)

    f=F("batch_mask",args("count","level")); count,level=f.start
    f.jump("bits",[f.op("int.sub.wrap",count,f.const(1)),level,f.const(0)])
    left,level,bits=f.block("bits",args("left","level","bits"))
    f.branch(f.op("compare.gt",left,f.const(0)),"shift",[left,level,bits],"mask",[level,bits])
    left,level,bits=f.block("shift",args("left","level","bits"))
    f.jump("bits",[f.op("int.shr.checked",left,f.const(1)),level,f.op("int.add.wrap",bits,f.const(1))])
    level,bits=f.block("mask",args("level","bits"))
    power=f.op("int.div.checked",bits,f.const(8))
    power=f.choose(f.op("compare.lt",power,f.const(4)),f.const(4),power)
    mask=f.op("int.sub.wrap",f.op("int.shl.checked",f.const(1),power),f.const(1))
    f.ret(f.op("int.shl.checked",mask,f.op("int.mul.wrap",level,power)));add(f)

    f=F("forward_none",args("s","input","target","out","ignore"))
    s,x,t,out,ig=f.start
    names=("s","input","target","out","ignore","row")
    f.jump("loop",[s,x,t,out,ig,f.const(0)])
    s,x,t,out,ig,row=f.block("loop",args(*names))
    _,count,c=shape(f,s,x)
    f.branch(f.op("compare.lt",row,count),"label",[s,x,t,out,ig,row],"done",[s,out])
    s,x,t,out,ig,row=f.block("label",args(*names))
    label=f.call("tget",s,t,row)
    f.branch(f.op("compare.eq",label,ig),"write",[s,x,t,out,ig,row,f.const(0)],
             "selected",[s,x,t,out,ig,row,label])
    s,x,t,out,ig,row,label=f.block("selected",args(*names,"label"))
    _,_,c=shape(f,s,x)
    i=f.op("int.add.wrap",f.op("int.mul.wrap",row,c),label)
    value=f.call("native_softmax_exact_mul",f.call("negf",f.call("tget",s,x,i)),f.const(0x3f800000))
    f.jump("write",[s,x,t,out,ig,row,value])
    s,x,t,out,ig,row,value=f.block("write",args(*names,"value"))
    data=f.load(s,f.call("dptr",s,out),16)
    f.call("put4",s,f.op("int.add.wrap",data,f.op("int.mul.wrap",row,f.const(4))),value)
    f.jump("loop",[s,x,t,out,ig,f.op("int.add.wrap",row,f.const(1))])
    s,out=f.block("done",args("s","out"))
    set_weight(f,s,f.call("dptr",s,out),f.const(0))
    f.ret(f.const(1));add(f)

    # Eight F32 partial sums are SSA arguments: no unowned heap scratch.
    # Ignored rows bypass the cascade exactly as fixed Torch CPU does.
    f=F("forward_reduced",args("s","input","target","out","ignore","reduction"))
    s,x,t,out,ig,red=f.start
    _,count,_=shape(f,s,x)
    fields=("s","input","target","out","ignore","reduction","row","kept")+tuple("p"+str(i) for i in range(8))
    f.branch(f.op("compare.eq",count,f.const(0)),"empty",[s,out,red],"loop",
             [s,x,t,out,ig,red,f.const(0),f.const(0)]+[f.const(0) for _ in range(8)])
    state=f.block("loop",args(*fields));s,x,t,out,ig,red,row,kept,*sums=state
    _,count,_=shape(f,s,x)
    f.branch(f.op("compare.lt",row,count),"label",state,"finish",[s,out,red,kept]+sums)
    state=f.block("label",args(*fields));s,x,t,out,ig,red,row,kept,*sums=state
    label=f.call("tget",s,t,row)
    f.branch(f.op("compare.eq",label,ig),"next",state,"selected",state)
    state=f.block("selected",args(*fields));s,x,t,out,ig,red,row,kept,*sums=state
    label=f.call("tget",s,t,row);_,_,c=shape(f,s,x)
    i=f.op("int.add.wrap",f.op("int.mul.wrap",row,c),label)
    sums[0]=f.call("native_softmax_exact_sub",sums[0],f.call("tget",s,x,i))
    kept=f.op("int.add.wrap",kept,f.const(1))
    f.jump("cascade0",[s,x,t,out,ig,red,row,kept]+sums)
    for j in range(7):
        state=f.block("cascade"+str(j),args(*fields));s,x,t,out,ig,red,row,kept,*sums=state
        _,count,_=shape(f,s,x)
        mask=f.own("batch_mask",count,f.const(j))
        f.branch(f.op("compare.eq",f.op("bit.and",row,mask),f.const(0)),
                 "carry"+str(j),state,"next",state)
        state=f.block("carry"+str(j),args(*fields));s,x,t,out,ig,red,row,kept,*sums=state
        sums[j+1]=f.call("native_softmax_exact_add",sums[j+1],sums[j]);sums[j]=f.const(0)
        f.jump("cascade"+str(j+1) if j<6 else "next",[s,x,t,out,ig,red,row,kept]+sums)
    state=f.block("next",args(*fields));s,x,t,out,ig,red,row,kept,*sums=state
    f.jump("loop",[s,x,t,out,ig,red,f.op("int.add.wrap",row,f.const(1)),kept]+sums)
    state=f.block("finish",args("s","out","reduction","kept",*("p"+str(i) for i in range(8))))
    s,out,red,kept,*sums=state
    value=f.const(0)
    for part in sums:value=f.call("native_softmax_exact_add",value,part)
    weight=f.call("fromu",kept)
    set_weight(f,s,f.call("dptr",s,out),weight)
    f.branch(f.op("compare.eq",red,f.const(1)),"mean",[s,out,value,weight],"write",[s,out,value])
    s,out,value,weight=f.block("mean",args("s","out","value","weight"))
    f.jump("write",[s,out,f.call("native_softmax_exact_div",value,weight)])
    s,out,red=f.block("empty",args("s","out","reduction"))
    set_weight(f,s,f.call("dptr",s,out),f.const(0))
    value=f.choose(f.op("compare.eq",red,f.const(1)),f.const(0x7fc00000),f.const(0))
    f.jump("write",[s,out,value])
    s,out,value=f.block("write",args("s","out","value"))
    f.call("put4",s,f.load(s,f.call("dptr",s,out),16),value)
    f.ret(f.const(1));add(f)

    f=F("nll",args("s","input","target","reduction","ignore"))
    s,x,t,red,ig=f.start
    f.branch(f.op("compare.ne",f.own("admit",s,x,t,red,ig),f.const(0)),
             "create",[s,x,t,red,ig],"zero",[])
    names=("s","input","target","reduction","ignore")
    s,x,t,red,ig=f.block("create",args(*names))
    xp=f.call("dptr",s,x);rank=f.load(s,xp);requires=f.load(s,xp,32)
    vector=f.op("bool.and",f.op("compare.eq",rank,f.const(2)),f.op("compare.eq",red,f.const(0)))
    out=f.call("tnew",s,f.choose(vector,f.const(1),f.const(0)),f.at(xp,96),requires)
    f.branch(f.op("compare.ne",out,f.const(0)),"forward",[s,x,t,red,ig,out],"zero",[])
    s,x,t,red,ig,out=f.block("forward",args(*names,"out"))
    p=f.call("dptr",s,out)
    f.put(s,p,176,ig);f.put(s,p,184,red)
    vector=f.op("bool.and",f.op("compare.eq",f.load(s,f.call("dptr",s,x)),f.const(2)),
                f.op("compare.eq",red,f.const(0)))
    f.branch(vector,"none",[s,x,t,red,ig,out],"reduced",[s,x,t,red,ig,out])
    s,x,t,red,ig,out=f.block("none",args(*names,"out"))
    f.own("forward_none",s,x,t,out,ig);f.jump("record",[s,x,t,out])
    s,x,t,red,ig,out=f.block("reduced",args(*names,"out"))
    f.own("forward_reduced",s,x,t,out,ig,red);f.jump("record",[s,x,t,out])
    s,x,t,out=f.block("record",args("s","input","target","out"))
    recorded=f.call("record",s,out,f.const(GRAPH_KIND),x,t)
    f.branch(f.op("compare.ne",recorded,f.const(0)),"needs_saved",[s,x,t,out],"zero",[])
    s,x,t,out=f.block("needs_saved",args("s","input","target","out"))
    requires=f.load(s,f.call("dptr",s,out),32)
    f.branch(f.op("compare.ne",requires,f.const(0)),"save_input",[s,x,t,out],"done",[s,out])
    s,x,t,out=f.block("save_input",args("s","input","target","out"))
    saved=f.call("saved_create",s,x,f.const(0))
    f.put(s,f.call("dptr",s,out),280,saved)
    f.branch(f.op("compare.ne",saved,f.const(0)),"save_target",[s,t,out],"zero",[])
    s,t,out=f.block("save_target",args("s","target","out"))
    saved=f.call("saved_create",s,t,f.const(0))
    f.put(s,f.call("dptr",s,out),288,saved)
    f.branch(f.op("compare.ne",saved,f.const(0)),"done",[s,out],"zero",[])
    s,out=f.block("done",args("s","out"))
    f.ret(f.choose(f.op("compare.eq",f.load(s,f.const(0)),f.const(0)),out,f.const(0)))
    result(f,"zero",0);add(f)

    f=F("cross_entropy",args("s","input","target","reduction","ignore"))
    s,x,t,red,ig=f.start
    f.branch(f.op("compare.ne",f.own("admit",s,x,t,red,ig),f.const(0)),
             "log_softmax",[s,x,t,red,ig],"zero",[])
    s,x,t,red,ig=f.block("log_softmax",args("s","input","target","reduction","ignore"))
    rank=f.load(s,f.call("dptr",s,x));axis=f.op("int.sub.wrap",rank,f.const(1))
    lp=f.call("softmax",s,f.const(21),x,axis)
    f.branch(f.op("compare.ne",lp,f.const(0)),"nll",[s,lp,t,red,ig],"zero",[])
    s,x,t,red,ig=f.block("nll",args("s","input","target","reduction","ignore"))
    f.ret(f.own("nll",s,x,t,red,ig));result(f,"zero",0);add(f)

    f=F("backward_check",args("s","node"));s,node=f.start
    p=f.call("dptr",s,node);a,b=f.load(s,p,280),f.load(s,p,288)
    f.branch(f.op("bool.and",f.op("compare.ne",a,f.const(0)),f.op("compare.ne",b,f.const(0))),
             "input",[s,node,a,b],"bad",[s])
    s,node,a,b=f.block("input",args("s","node","a","b"))
    f.branch(f.op("compare.ne",f.call("graph_saved_check",s,a),f.const(0)),
             "target",[s,node,b],"zero",[])
    s,node,b=f.block("target",args("s","node","b"))
    f.branch(f.op("compare.ne",f.call("graph_saved_check",s,b),f.const(0)),
             "metadata",[s,node],"zero",[])
    s,node=f.block("metadata",args("s","node"));p=f.call("dptr",s,node)
    f.branch(f.op("compare.lt",f.load(s,p,184),f.const(1<<34)),"shape",[s,node],"bad",[s])
    s,node=f.block("shape",args("s","node"));p=f.call("dptr",s,node)
    f.ret(f.own("admit",s,f.load(s,p,48),f.load(s,p,56),reduction_at(f,s,p),f.load(s,p,176)))
    result(f,"zero",0);error(f,"bad",9);add(f)

    f=F("backward",args("s","node"));s,node=f.start
    f.branch(f.op("compare.ne",f.own("backward_check",s,node),f.const(0)),
             "loop",[s,node,f.const(0)],"zero",[])
    s,node,row=f.block("loop",args("s","node","row"))
    p=f.call("dptr",s,node);x=f.load(s,p,48);_,count,_=shape(f,s,x)
    f.branch(f.op("compare.lt",row,count),"label",[s,node,row],"yes",[])
    s,node,row=f.block("label",args("s","node","row"))
    p=f.call("dptr",s,node);label=f.call("tget",s,f.load(s,p,56),row)
    f.branch(f.op("compare.eq",label,f.load(s,p,176)),"next",[s,node,row],
             "selected",[s,node,row,label])
    s,node,row,label=f.block("selected",args("s","node","row","label"))
    p=f.call("dptr",s,node);x=f.load(s,p,48);red=reduction_at(f,s,p)
    rank,_,c=shape(f,s,x)
    vector=f.op("bool.and",f.op("compare.eq",rank,f.const(2)),f.op("compare.eq",red,f.const(0)))
    pos=f.choose(vector,row,f.const(0))
    gb=f.call("backward_getw",s,f.at(p,160))
    grad=f.call("get4",s,f.op("int.add.wrap",gb,f.op("int.mul.wrap",pos,f.const(4))))
    i=f.op("int.add.wrap",f.op("int.mul.wrap",row,c),label)
    f.branch(vector,"none",[s,node,row,x,i,grad],"scalar",[s,node,row,x,i,grad,red])
    names=("s","node","row","input","index","grad")
    s,node,row,x,i,grad=f.block("none",args(*names))
    f.jump("add",[s,node,row,x,i,f.call("native_softmax_exact_mul",f.const(0xbf800000),grad)])
    s,node,row,x,i,grad,red=f.block("scalar",args(*names,"reduction"))
    f.branch(f.op("compare.eq",red,f.const(1)),"mean",[s,node,row,x,i,grad],
             "negate",[s,node,row,x,i,grad])
    s,node,row,x,i,grad=f.block("mean",args(*names))
    weight=weight_at(f,s,f.call("dptr",s,node))
    f.jump("negate",[s,node,row,x,i,f.call("native_softmax_exact_div",grad,weight)])
    s,node,row,x,i,grad=f.block("negate",args(*names))
    f.jump("add",[s,node,row,x,i,f.call("negf",grad)])
    s,node,row,x,i,grad=f.block("add",args(*names))
    f.call("gadd",s,x,i,grad);f.jump("next",[s,node,row])
    s,node,row=f.block("next",args("s","node","row"))
    f.branch(f.op("compare.eq",f.load(s,f.const(0)),f.const(0)),
             "loop",[s,node,f.op("int.add.wrap",row,f.const(1))],"zero",[])
    result(f,"yes",1);result(f,"zero",0);add(f)

    # A genuine rank1 probability-target graph. The complete old rank2 body is
    # separately preserved and continues to handle its original domain.
    f=F("probability_rank1",args("s","input","target"));s,x,t=f.start
    f.branch(f.op("compare.ne",f.call("valid_f32",s,t),f.const(0)),
             "shape",[s,x,t],"zero",[])
    s,x,t=f.block("shape",args("s","input","target"))
    xp,tp=f.call("dptr",s,x),f.call("dptr",s,t)
    okay=f.op("bool.and",f.op("compare.eq",f.load(s,xp),f.const(1)),
              f.op("compare.eq",f.load(s,tp),f.const(1)))
    okay=f.op("bool.and",okay,f.op("compare.eq",f.load(s,xp,96),f.load(s,tp,96)))
    okay=f.op("bool.and",okay,f.op("compare.gt",f.load(s,xp,96),f.const(0)))
    f.branch(okay,"calculate",[s,x,t],"shape_error",[s])
    s,x,t=f.block("calculate",args("s","input","target"))
    log=f.call("softmax",s,f.const(21),x,f.const(0))
    product=f.call("binary",s,f.const(3),log,t)
    summed=f.call("reduce_axis",s,f.const(18),product,f.const(0),f.const(0))
    negative=f.call("unary",s,f.const(6),summed)
    f.ret(f.call("reduce",s,f.const(8),negative))
    result(f,"zero",0);error(f,"shape_error",2);add(f)


    # Preserve the original expf finite path; quiet NaNs without canonicalizing.
    f=F("log_exp_payload",args("word"));word,=f.start
    magnitude=f.op("bit.and",word,f.const(0x7fffffff))
    f.branch(f.op("compare.gt",magnitude,f.const(0x7f800000)),
             "nan",[word],"ordinary",[word])
    word,=f.block("nan",args("word"));f.ret(f.op("bit.or",word,f.const(0x00400000)))
    word,=f.block("ordinary",args("word"));f.ret(f.call("expf",word));add(f)

    return emitted

if __name__=="__main__":
    print("\n".join(generate_core()),end="")
