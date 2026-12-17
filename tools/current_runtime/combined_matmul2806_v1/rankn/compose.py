#!/usr/bin/env python3
"""Emit rank1..64 F32/F64 forward matmul; retain the whole exact low-rank parent."""
import argparse,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT="7e705dbbde2821c274bb280577ad750c7591ca08ab553cd59b6b193468550147"
PARENT_BYTES=9217613
PREFIX="matmulrankn2791_"
DSL="22d882f38c00fed7d62746eb9d5c7f59826d900a4ba9f0cd84e7d7998a7c1e77"
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):
    if isinstance(b,str):b=b.encode()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary whole source "+str(p))
    b=p.read_bytes();z=p.lstat()
    need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable whole source")
    return b
def functions(text):
    matches=list(re.finditer(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",text,re.M))
    result={m[1]:m[0] for m in matches}
    need(len(result)==len(matches),"all functions unique")
    return result
def generate(parent_raw):
    need(pin(parent_raw)==dict(bytes=PARENT_BYTES,sha256=PARENT),"complete exact2781 parent")
    parent=parent_raw.decode();old=functions(parent)
    need(len(old)==2781 and PREFIX not in parent,"complete2781 parent census and absent new names")
    helpers_raw=read(HERE/"original-rankn-helpers.json");helpers=json.loads(helpers_raw)
    need(len(helpers)==26,"all26 complete read helpers")
    for name,body in helpers.items():need(old[name]==body,"complete fixed helper "+name)
    publication_helpers=json.loads(read(HERE/"original-command-publish-and-alias-functions.json"))
    need(len(publication_helpers)==30,"all30 complete publication and alias contract functions")
    for name,body in publication_helpers.items():need(old[name]==body,"whole original publication contract "+name)
    dsl_raw=read(HERE/"basis-hia-dsl.py");need(pin(dsl_raw)["sha256"]==DSL,"complete original HIA authoring")
    spec=importlib.util.spec_from_file_location("rankn_matmul_fixed_dsl",HERE/"basis-hia-dsl.py")
    M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M);M.PREFIX=PREFIX
    F,A=M.Function,M.args
    emitted=[];inverse=[]
    def add(f):emitted.append(f.done())
    def clone(name,suffix):
        before=old[name];a="fn "+name+"(";b="fn "+PREFIX+suffix+"("
        need(before.count(a)==1 and b not in before,"single whole function declaration")
        after=before.replace(a,b,1)
        need(after.replace(b,a,1)==before,"whole retained function inverse")
        inverse.append(dict(original_name=name,new_name=PREFIX+suffix,original=pin(before),successor=pin(after),before=a,after=b,count=1,whole_inverse=True))
        emitted.append(after)
    clone("matmul","previous")
    clone("command_argument","previous_argument")

    # The same original physical capacity and store helpers used by rank-N arithmetic.
    f=F("available",A("s","node","dtype"));s,node,dtype=f.start
    f.branch(f.op("compare.eq",dtype,f.const(4)),"wide",[s,node],"single",[s,node])
    s,node=f.block("wide",A("s","node"));f.ret(f.call("rankn_f64_binary_available",s,node))
    s,node=f.block("single",A("s","node"));f.ret(f.call("rankn_f32_binary_available",s,node));add(f)
    f=F("store",A("s","node","index","word","dtype"));s,node,index,word,dtype=f.start
    f.branch(f.op("compare.eq",dtype,f.const(4)),"wide",[s,node,index,word],"single",[s,node,index,word])
    s,node,index,word=f.block("wide",A("s","node","index","word"));f.ret(f.call("rankn_f64_binary_store",s,node,index,word))
    s,node,index,word=f.block("single",A("s","node","index","word"));f.ret(f.call("rankn_f32_binary_store",s,node,index,word));add(f)

    # Real original descriptor + physical view admission; no fictitious low-rank valid().
    f=F("admit",A("s","node","dtype"));s,node,dtype=f.start
    good=f.call("rankn_descriptor_valid",s,node)
    f.branch(f.op("compare.eq",good,f.const(1)),"dtype",[s,node,dtype],"bad",[s])
    s,node,dtype=f.block("dtype",A("s","node","dtype"))
    f.branch(f.op("compare.eq",dtype,f.const(4)),"wide",[s,node],"single",[s,node])
    s,node=f.block("wide",A("s","node"));f.ret(f.call("rankn_f64_binary_admit",s,node))
    s,node=f.block("single",A("s","node"));f.ret(f.call("rankn_f32_binary_admit",s,node))
    M.error(f,"bad",9);add(f)

    # encoded is offset+1. Every coordinate/stride addition is bounded before multiplication.
    f=F("offset_add",A("s","encoded","coordinate","stride","available"));s,encoded,coordinate,stride,available=f.start
    bounded=f.op("bool.and",f.op("compare.gt",encoded,f.const(0)),f.op("compare.le",encoded,available))
    f.branch(bounded,"coordinate",[s,encoded,coordinate,stride,available],"bad",[s])
    s,encoded,coordinate,stride,available=f.block("coordinate",A("s","encoded","coordinate","stride","available"))
    f.branch(f.op("compare.eq",coordinate,f.const(0)),"done",[encoded],"bound",[s,encoded,coordinate,stride,available])
    s,encoded,coordinate,stride,available=f.block("bound",A("s","encoded","coordinate","stride","available"))
    remaining=f.op("int.sub.wrap",available,encoded)
    limit=f.op("int.div.checked",remaining,coordinate)
    f.branch(f.op("compare.le",stride,limit),"add",[encoded,coordinate,stride],"bad",[s])
    encoded,coordinate,stride=f.block("add",A("encoded","coordinate","stride"))
    f.ret(f.op("int.add.wrap",encoded,f.op("int.mul.wrap",coordinate,stride)))
    encoded,=f.block("done",A("encoded"));f.ret(encoded)
    M.error(f,"bad",9);add(f)

    # Broadcast only batch axes, then separately checked matrix/vector coordinates.
    f=F("value",A("s","node","batchrank","outputshape","batch","first","last","side","dtype"))
    s,node,batchrank,outputshape,batch,first,last,side,dtype=f.start
    available=f.own("available",s,node,dtype)
    f.branch(f.op("compare.gt",available,f.const(0)),"geometry",[s,node,batchrank,outputshape,batch,first,last,side,dtype,available],"bad",[s])
    s,node,batchrank,outputshape,batch,first,last,side,dtype,available=f.block("geometry",A("s","node","batchrank","outputshape","batch","first","last","side","dtype","available"))
    rank=f.load(s,f.call("dptr",s,node));shape=f.call("rankn_shape_base",s,node);strides=f.call("rankn_stride_base",s,node)
    irank=f.choose(f.op("compare.gt",rank,f.const(2)),f.op("int.sub.wrap",rank,f.const(2)),f.const(0))
    encoded=f.call("rankn_checked_broadcast_offset",s,batchrank,outputshape,irank,shape,strides,batch,available)
    f.branch(f.op("compare.gt",encoded,f.const(0)),"rank",[s,node,rank,strides,first,last,side,dtype,available,encoded],"bad",[s])
    s,node,rank,strides,first,last,side,dtype,available,encoded=f.block("rank",A("s","node","rank","strides","first","last","side","dtype","available","encoded"))
    f.branch(f.op("compare.eq",rank,f.const(1)),"vector",[s,node,strides,first,last,side,dtype,available,encoded],"matrix",[s,node,rank,strides,first,last,dtype,available,encoded])
    s,node,strides,first,last,side,dtype,available,encoded=f.block("vector",A("s","node","strides","first","last","side","dtype","available","encoded"))
    coordinate=f.choose(f.op("compare.eq",side,f.const(0)),last,first)
    result=f.own("offset_add",s,encoded,coordinate,f.load(s,strides),available)
    f.jump("load",[s,node,dtype,result])
    s,node,rank,strides,first,last,dtype,available,encoded=f.block("matrix",A("s","node","rank","strides","first","last","dtype","available","encoded"))
    first_axis=f.op("int.sub.wrap",rank,f.const(2));last_axis=f.op("int.sub.wrap",rank,f.const(1))
    first_stride=f.load(s,f.op("int.add.wrap",strides,f.op("int.mul.wrap",first_axis,f.const(8))))
    last_stride=f.load(s,f.op("int.add.wrap",strides,f.op("int.mul.wrap",last_axis,f.const(8))))
    partial=f.own("offset_add",s,encoded,first,first_stride,available)
    result=f.own("offset_add",s,partial,last,last_stride,available)
    f.jump("load",[s,node,dtype,result])
    s,node,dtype,encoded=f.block("load",A("s","node","dtype","encoded"))
    f.branch(f.op("compare.gt",encoded,f.const(0)),"read",[s,node,dtype,encoded],"bad",[s])
    s,node,dtype,encoded=f.block("read",A("s","node","dtype","encoded"))
    width=f.call("dtype_width",dtype);data=f.load(s,f.call("dptr",s,node),16)
    at=f.op("int.add.wrap",data,f.op("int.mul.wrap",f.op("int.sub.wrap",encoded,f.const(1)),width))
    f.ret(f.call("typed_load",s,at,width))
    M.error(f,"bad",9);add(f)

    # Native sequential rounded multiply/add; no host numeric implementation.
    f=F("point",A("s","a","b","outputshape","batch","row","column","dtype","inner","batchrank"))
    s,a,b,outputshape,batch,row,column,dtype,inner,batchrank=f.start
    zero=f.const(0)
    f.jump("loop",[s,a,b,outputshape,batch,row,column,dtype,inner,batchrank,zero,zero])
    s,a,b,outputshape,batch,row,column,dtype,inner,batchrank,j,total=f.block("loop",A("s","a","b","outputshape","batch","row","column","dtype","inner","batchrank","j","total"))
    f.branch(f.op("compare.lt",j,inner),"step",[s,a,b,outputshape,batch,row,column,dtype,inner,batchrank,j,total],"done",[total])
    s,a,b,outputshape,batch,row,column,dtype,inner,batchrank,j,total=f.block("step",A("s","a","b","outputshape","batch","row","column","dtype","inner","batchrank","j","total"))
    left=f.own("value",s,a,batchrank,outputshape,batch,row,j,f.const(0),dtype)
    right=f.own("value",s,b,batchrank,outputshape,batch,j,column,f.const(1),dtype)
    state=f.load(s,f.const(0))
    f.branch(f.op("compare.eq",state,f.const(0)),"dtype",[s,a,b,outputshape,batch,row,column,dtype,inner,batchrank,j,total,left,right],"zero",[])
    s,a,b,outputshape,batch,row,column,dtype,inner,batchrank,j,total,left,right=f.block("dtype",A("s","a","b","outputshape","batch","row","column","dtype","inner","batchrank","j","total","left","right"))
    f.branch(f.op("compare.eq",dtype,f.const(4)),"wide",[s,a,b,outputshape,batch,row,column,dtype,inner,batchrank,j,total,left,right],"single",[s,a,b,outputshape,batch,row,column,dtype,inner,batchrank,j,total,left,right])
    for label,mul,addname in (("wide","mul64","add64"),("single","mulf","addf")):
        s,a,b,outputshape,batch,row,column,dtype,inner,batchrank,j,total,left,right=f.block(label,A("s","a","b","outputshape","batch","row","column","dtype","inner","batchrank","j","total","left","right"))
        product=f.call(mul,left,right);combined=f.call(addname,total,product)
        f.jump("loop",[s,a,b,outputshape,batch,row,column,dtype,inner,batchrank,f.op("int.add.wrap",j,f.const(1)),combined])
    total,=f.block("done",A("total"));f.ret(total)
    M.result(f,"zero",0);add(f)

    f=F("fill",A("s","a","b","output","dtype","inner","batchrank","rows","columns"))
    s,a,b,output,dtype,inner,batchrank,rows,columns=f.start
    p=f.call("dptr",s,output);count=f.load(s,p,8);shape=f.call("rankn_shape_base",s,output)
    f.jump("loop",[s,a,b,output,dtype,inner,batchrank,rows,columns,count,shape,f.const(0)])
    s,a,b,output,dtype,inner,batchrank,rows,columns,count,shape,i=f.block("loop",A("s","a","b","output","dtype","inner","batchrank","rows","columns","count","shape","i"))
    f.branch(f.op("compare.lt",i,count),"element",[s,a,b,output,dtype,inner,batchrank,rows,columns,count,shape,i],"done",[])
    s,a,b,output,dtype,inner,batchrank,rows,columns,count,shape,i=f.block("element",A("s","a","b","output","dtype","inner","batchrank","rows","columns","count","shape","i"))
    column=f.op("int.rem.checked",i,columns);remaining=f.op("int.div.checked",i,columns)
    row=f.op("int.rem.checked",remaining,rows);batch=f.op("int.div.checked",remaining,rows)
    value=f.own("point",s,a,b,shape,batch,row,column,dtype,inner,batchrank)
    error=f.load(s,f.const(0))
    f.branch(f.op("compare.eq",error,f.const(0)),"store",[s,a,b,output,dtype,inner,batchrank,rows,columns,count,shape,i,value],"zero",[])
    s,a,b,output,dtype,inner,batchrank,rows,columns,count,shape,i,value=f.block("store",A("s","a","b","output","dtype","inner","batchrank","rows","columns","count","shape","i","value"))
    written=f.own("store",s,output,i,value,dtype)
    f.branch(f.op("compare.ne",written,f.const(0)),"loop",[s,a,b,output,dtype,inner,batchrank,rows,columns,count,shape,f.op("int.add.wrap",i,f.const(1))],"zero",[])
    M.result(f,"done",1);M.result(f,"zero",0);add(f)

    f=F("tensor",A("s","a","b"));s,a,b=f.start
    pa=f.call("dptr",s,a);pb=f.call("dptr",s,b)
    da=f.load(s,pa,576);db=f.load(s,pb,576)
    dtype_ok=f.op("bool.and",f.op("compare.eq",da,db),f.op("bool.or",f.op("compare.eq",da,f.const(0)),f.op("compare.eq",da,f.const(4))))
    f.branch(dtype_ok,"admit_left",[s,a,b,da],"format",[s])
    s,a,b,dtype=f.block("admit_left",A("s","a","b","dtype"))
    accepted=f.own("admit",s,a,dtype)
    f.branch(f.op("compare.eq",accepted,f.const(1)),"admit_right",[s,a,b,dtype],"failed",[s])
    s,a,b,dtype=f.block("admit_right",A("s","a","b","dtype"))
    accepted=f.own("admit",s,b,dtype)
    f.branch(f.op("compare.eq",accepted,f.const(1)),"ranks",[s,a,b,dtype],"failed",[s])
    s,a,b,dtype=f.block("ranks",A("s","a","b","dtype"))
    ra=f.load(s,f.call("dptr",s,a));rb=f.load(s,f.call("dptr",s,b))
    rank_ok=f.op("bool.and",f.op("bool.and",f.op("compare.ge",ra,f.const(1)),f.op("compare.ge",rb,f.const(1))),f.op("bool.and",f.op("compare.le",ra,f.const(64)),f.op("compare.le",rb,f.const(64))))
    f.branch(rank_ok,"dimensions",[s,a,b,dtype,ra,rb],"shape_error",[s])
    s,a,b,dtype,ra,rb=f.block("dimensions",A("s","a","b","dtype","ra","rb"))
    ashape=f.call("rankn_shape_base",s,a);bshape=f.call("rankn_shape_base",s,b)
    alast=f.op("int.sub.wrap",ra,f.const(1))
    bkaxis=f.choose(f.op("compare.gt",rb,f.const(1)),f.op("int.sub.wrap",rb,f.const(2)),f.const(0))
    inner=f.load(s,f.op("int.add.wrap",ashape,f.op("int.mul.wrap",alast,f.const(8))))
    binner=f.load(s,f.op("int.add.wrap",bshape,f.op("int.mul.wrap",bkaxis,f.const(8))))
    f.branch(f.op("compare.eq",inner,binner),"extents",[s,a,b,dtype,ra,rb,inner],"shape_error",[s])
    s,a,b,dtype,ra,rb,inner=f.block("extents",A("s","a","b","dtype","ra","rb","inner"))
    ashape=f.call("rankn_shape_base",s,a);bshape=f.call("rankn_shape_base",s,b)
    ma=f.choose(f.op("compare.gt",ra,f.const(1)),f.op("int.sub.wrap",ra,f.const(2)),f.const(0))
    nb=f.op("int.sub.wrap",rb,f.const(1))
    araw=f.load(s,f.op("int.add.wrap",ashape,f.op("int.mul.wrap",ma,f.const(8))))
    braw=f.load(s,f.op("int.add.wrap",bshape,f.op("int.mul.wrap",nb,f.const(8))))
    rows=f.choose(f.op("compare.gt",ra,f.const(1)),araw,f.const(1))
    columns=f.choose(f.op("compare.gt",rb,f.const(1)),braw,f.const(1))
    ab=f.choose(f.op("compare.gt",ra,f.const(2)),f.op("int.sub.wrap",ra,f.const(2)),f.const(0))
    bb=f.choose(f.op("compare.gt",rb,f.const(2)),f.op("int.sub.wrap",rb,f.const(2)),f.const(0))
    batchrank=f.choose(f.op("compare.gt",ab,bb),ab,bb)
    left_axes=f.choose(f.op("compare.gt",ra,f.const(1)),f.const(1),f.const(0))
    right_axes=f.choose(f.op("compare.gt",rb,f.const(1)),f.const(1),f.const(0))
    rank=f.op("int.add.wrap",batchrank,f.op("int.add.wrap",left_axes,right_axes))
    f.branch(f.op("compare.le",rank,f.const(64)),"allocate",[s,a,b,dtype,ra,rb,batchrank,rank,rows,columns,inner],"shape_error",[s])
    s,a,b,dtype,ra,rb,batchrank,rank,rows,columns,inner=f.block("allocate",A("s","a","b","dtype","ra","rb","batchrank","rank","rows","columns","inner"))
    geo=f.call("alloc",s,f.op("int.add.wrap",f.const(64),f.op("int.mul.wrap",rank,f.const(16))))
    error=f.load(s,f.const(0))
    f.branch(f.op("compare.eq",error,f.const(0)),"shape",[s,a,b,dtype,ra,rb,batchrank,rank,rows,columns,inner,geo],"failed",[s])
    s,a,b,dtype,ra,rb,batchrank,rank,rows,columns,inner,geo=f.block("shape",A("s","a","b","dtype","ra","rb","batchrank","rank","rows","columns","inner","geo"))
    hold=f.load(s,f.const(80));shape=f.at(geo,64)
    ab=f.choose(f.op("compare.gt",ra,f.const(2)),f.op("int.sub.wrap",ra,f.const(2)),f.const(0))
    bb=f.choose(f.op("compare.gt",rb,f.const(2)),f.op("int.sub.wrap",rb,f.const(2)),f.const(0))
    encoded=f.call("rankn_checked_broadcast_shape",s,ab,f.call("rankn_shape_base",s,a),bb,f.call("rankn_shape_base",s,b),shape)
    f.branch(f.op("compare.eq",encoded,f.op("int.add.wrap",batchrank,f.const(1))),"append_left",[s,a,b,dtype,ra,rb,batchrank,rank,rows,columns,inner,geo,hold,shape],"shape_error",[s])
    s,a,b,dtype,ra,rb,batchrank,rank,rows,columns,inner,geo,hold,shape=f.block("append_left",A("s","a","b","dtype","ra","rb","batchrank","rank","rows","columns","inner","geo","hold","shape"))
    has_left=f.op("compare.gt",ra,f.const(1));next_axis=f.op("int.add.wrap",batchrank,f.choose(has_left,f.const(1),f.const(0)))
    args=[s,a,b,dtype,rb,batchrank,rank,rows,columns,inner,geo,hold,shape,next_axis]
    f.branch(has_left,"write_left",args,"append_right",args)
    s,a,b,dtype,rb,batchrank,rank,rows,columns,inner,geo,hold,shape,next_axis=f.block("write_left",A("s","a","b","dtype","rb","batchrank","rank","rows","columns","inner","geo","hold","shape","next_axis"))
    f.call("putw",s,f.op("int.add.wrap",shape,f.op("int.mul.wrap",batchrank,f.const(8))),rows)
    f.jump("append_right",[s,a,b,dtype,rb,batchrank,rank,rows,columns,inner,geo,hold,shape,next_axis])
    s,a,b,dtype,rb,batchrank,rank,rows,columns,inner,geo,hold,shape,next_axis=f.block("append_right",A("s","a","b","dtype","rb","batchrank","rank","rows","columns","inner","geo","hold","shape","next_axis"))
    f.branch(f.op("compare.gt",rb,f.const(1)),"write_right",[s,a,b,dtype,batchrank,rank,rows,columns,inner,geo,hold,shape,next_axis],"count",[s,a,b,dtype,batchrank,rank,rows,columns,inner,geo,hold,shape])
    s,a,b,dtype,batchrank,rank,rows,columns,inner,geo,hold,shape,next_axis=f.block("write_right",A("s","a","b","dtype","batchrank","rank","rows","columns","inner","geo","hold","shape","next_axis"))
    f.call("putw",s,f.op("int.add.wrap",shape,f.op("int.mul.wrap",next_axis,f.const(8))),columns)
    f.jump("count",[s,a,b,dtype,batchrank,rank,rows,columns,inner,geo,hold,shape])
    s,a,b,dtype,batchrank,rank,rows,columns,inner,geo,hold,shape=f.block("count",A("s","a","b","dtype","batchrank","rank","rows","columns","inner","geo","hold","shape"))
    encoded=f.call("rankn_i64_binary_count",s,rank,shape)
    f.branch(f.op("compare.ne",encoded,f.const(0)),"work",[s,a,b,dtype,batchrank,rank,rows,columns,inner,geo,hold,shape,f.op("int.sub.wrap",encoded,f.const(1))],"failed",[s])
    s,a,b,dtype,batchrank,rank,rows,columns,inner,geo,hold,shape,count=f.block("work",A("s","a","b","dtype","batchrank","rank","rows","columns","inner","geo","hold","shape","count"))
    empty=f.op("bool.or",f.op("compare.eq",count,f.const(0)),f.op("compare.eq",inner,f.const(0)))
    arguments=[s,a,b,dtype,batchrank,rank,rows,columns,inner,geo,hold,shape,count]
    f.branch(empty,"strides",arguments,"bound_work",arguments)
    s,a,b,dtype,batchrank,rank,rows,columns,inner,geo,hold,shape,count=f.block("bound_work",A("s","a","b","dtype","batchrank","rank","rows","columns","inner","geo","hold","shape","count"))
    max_inner=f.op("int.div.checked",f.const(16777216),count)
    f.branch(f.op("compare.le",inner,max_inner),"strides",[s,a,b,dtype,batchrank,rank,rows,columns,inner,geo,hold,shape,count],"shape_error",[s])
    s,a,b,dtype,batchrank,rank,rows,columns,inner,geo,hold,shape,count=f.block("strides",A("s","a","b","dtype","batchrank","rank","rows","columns","inner","geo","hold","shape","count"))
    strides=f.op("int.add.wrap",shape,f.op("int.mul.wrap",rank,f.const(8)))
    written=f.call("rankn_i64_binary_strides",s,rank,shape,strides)
    f.branch(f.op("compare.eq",written,f.const(1)),"descriptor",[s,a,b,dtype,batchrank,rank,rows,columns,inner,geo,hold,count],"failed",[s])
    s,a,b,dtype,batchrank,rank,rows,columns,inner,geo,hold,count=f.block("descriptor",A("s","a","b","dtype","batchrank","rank","rows","columns","inner","geo","hold","count"))
    node=f.call("rankn_make_descriptor",s,dtype,rank,count,count,f.const(0),geo,hold,f.const(0))
    f.branch(f.op("compare.ne",node,f.const(0)),"fill",[s,a,b,dtype,batchrank,rows,columns,inner,node],"failed",[s])
    s,a,b,dtype,batchrank,rows,columns,inner,node=f.block("fill",A("s","a","b","dtype","batchrank","rows","columns","inner","node"))
    complete=f.own("fill",s,a,b,node,dtype,inner,batchrank,rows,columns)
    f.branch(f.op("compare.eq",complete,f.const(1)),"validate",[s,node],"failed",[s])
    s,node=f.block("validate",A("s","node"))
    valid=f.call("rankn_descriptor_valid",s,node)
    f.branch(f.op("compare.eq",valid,f.const(1)),"done",[node],"bad",[s])
    node,=f.block("done",A("node"));f.ret(node)
    s,=f.block("failed",A("s"))
    error=f.load(s,f.const(0));f.branch(f.op("compare.eq",error,f.const(0)),"bad",[s],"zero",[])
    M.error(f,"bad",9);M.error(f,"format",7);M.error(f,"shape_error",2);M.result(f,"zero",0);add(f)

    # Public dispatch keeps both original low-rank functions completely intact as aliases.
    f=F("public",A("s","a","b"));s,a,b=f.start
    good=f.call("rankn_previous_valid",s,a)
    f.branch(f.op("compare.eq",good,f.const(1)),"right",[s,a,b],"zero",[])
    s,a,b=f.block("right",A("s","a","b"));good=f.call("rankn_previous_valid",s,b)
    f.branch(f.op("compare.eq",good,f.const(1)),"rank",[s,a,b],"zero",[])
    s,a,b=f.block("rank",A("s","a","b"))
    ra=f.load(s,f.call("dptr",s,a));rb=f.load(s,f.call("dptr",s,b))
    high=f.op("bool.or",f.op("compare.gt",ra,f.const(4)),f.op("compare.gt",rb,f.const(4)))
    f.branch(high,"generic",[s,a,b],"previous",[s,a,b])
    s,a,b=f.block("generic",A("s","a","b"));f.ret(f.own("tensor",s,a,b))
    s,a,b=f.block("previous",A("s","a","b"));f.ret(f.own("previous",s,a,b))
    M.result(f,"zero",0)
    wrapper=f.done().replace("fn "+PREFIX+"public(","fn matmul(",1)

    # Only opcode32 operands1/2 gain a full rank-N handle/descriptor admission route.
    f=F("argument",A("s","opcode","position","raw"));s,opcode,position,raw=f.start
    operand=f.op("bool.or",f.op("compare.eq",position,f.const(1)),f.op("compare.eq",position,f.const(2)))
    selected=f.op("bool.and",f.op("compare.eq",opcode,f.const(32)),operand)
    f.branch(selected,"lookup",[s,opcode,position,raw],"previous",[s,opcode,position,raw])
    s,opcode,position,raw=f.block("lookup",A("s","opcode","position","raw"))
    node=f.call("rankn_previous_public_node",s,raw)
    f.branch(f.op("compare.ne",node,f.const(0)),"rank",[s,opcode,position,raw,node],"zero",[])
    s,opcode,position,raw,node=f.block("rank",A("s","opcode","position","raw","node"))
    rank=f.load(s,f.call("dptr",s,node))
    f.branch(f.op("compare.gt",rank,f.const(4)),"descriptor",[s,node],"previous",[s,opcode,position,raw])
    s,node=f.block("descriptor",A("s","node"));valid=f.call("rankn_descriptor_valid",s,node)
    f.branch(f.op("compare.eq",valid,f.const(1)),"done",[node],"bad",[s])
    node,=f.block("done",A("node"));f.ret(node)
    s,opcode,position,raw=f.block("previous",A("s","opcode","position","raw"));f.ret(f.own("previous_argument",s,opcode,position,raw))
    M.error(f,"bad",9);M.result(f,"zero",0)
    argument=f.done().replace("fn "+PREFIX+"argument(","fn command_argument(",1)


    # Only the original opcode32 result site can return an already-public high-rank output.
    # The original constructor published the fresh scalar descriptor before installing rank-N geometry.
    f=F("publish",A("s","node","opcode"));s,node,opcode=f.start
    f.branch(f.op("compare.eq",opcode,f.const(32)),"inspect",[s,node],"previous",[s,node])
    s,node=f.block("inspect",A("s","node"))
    good=f.call("rankn_previous_valid",s,node)
    f.branch(f.op("compare.eq",good,f.const(1)),"rank",[s,node],"zero",[])
    s,node=f.block("rank",A("s","node"));p=f.call("dptr",s,node);rank=f.load(s,p)
    f.branch(f.op("compare.gt",rank,f.const(4)),"descriptor",[s,node],"previous",[s,node])
    s,node=f.block("descriptor",A("s","node"))
    good=f.call("rankn_descriptor_valid",s,node)
    f.branch(f.op("compare.eq",good,f.const(1)),"row",[s,node],"bad",[s])
    s,node=f.block("row",A("s","node"));row=f.call("retained_row",s,node)
    f.branch(f.op("compare.ne",row,f.const(0)),"fresh",[s,node,row],"bad",[s])
    s,node,row=f.block("fresh",A("s","node","row"));p=f.call("dptr",s,node)
    dtype=f.load(s,f.op("int.add.wrap",p,f.const(576)))
    good=f.op("bool.or",f.op("compare.eq",dtype,f.const(0)),f.op("compare.eq",dtype,f.const(4)))
    for offset in (24,32,40,48,56,72,80,88,176,184,208,232,248,280,288,296,312,360,384,392,400,408,584,592,600,608,616,624,640,648,656,664):
        good=f.op("bool.and",good,f.op("compare.eq",f.load(s,f.op("int.add.wrap",p,f.const(offset))),f.const(0)))
    for offset in (200,240):
        good=f.op("bool.and",good,f.op("compare.eq",f.load(s,f.op("int.add.wrap",p,f.const(offset))),f.const(1)))
    flags=f.call("so_uget",s,f.op("int.add.wrap",row,f.const(56)))
    good=f.op("bool.and",good,f.op("compare.eq",flags,f.const(0)))
    token=f.load(s,f.op("int.add.wrap",p,f.const(192)))
    f.branch(good,"handle",[s,node,token],"bad",[s])
    s,node,token=f.block("handle",A("s","node","token"))
    actual=f.call("rankn_previous_public_node",s,token)
    f.branch(f.op("compare.eq",actual,node),"done",[token],"bad",[s])
    token,=f.block("done",A("token"));f.ret(token)
    s,node=f.block("previous",A("s","node"));f.ret(f.call("publish_tensor",s,node))
    M.error(f,"bad",9);M.result(f,"zero",0);add(f)

    command_before=old["softmin_protocol_previous_command"]
    site_before='call(v1916,v1924) {"function":"publish_tensor"}'
    site_after='call(v1916,v1924,v1920) {"function":"'+PREFIX+'publish"}'
    need(command_before.count(site_before)==1 and site_after not in command_before,"exact original common result publication site")
    command_after=command_before.replace(site_before,site_after,1)
    need(command_after.replace(site_after,site_before,1)==command_before,"whole original command inverse")
    need(len(emitted)==11,"eleven new native functions")
    suffix="".join(emitted)
    complete=parent.replace(old["matmul"],wrapper,1).replace(old["command_argument"],argument,1).replace(command_before,command_after,1)+suffix
    restored=complete[:-len(suffix)].replace(wrapper,old["matmul"],1).replace(argument,old["command_argument"],1).replace(command_after,command_before,1)
    need(restored.encode()==parent_raw,"whole exact2781 source inverse")
    current=functions(complete);new_names={PREFIX+x for x in ("previous","previous_argument","available","store","admit","offset_add","value","point","fill","tensor","publish")}
    need(len(current)==2792 and set(current)==set(old)|new_names,"complete2792 census")
    need(all(current[k]==v for k,v in old.items() if k not in ("matmul","command_argument","softmin_protocol_previous_command")),"all2778 remaining functions unchanged")
    need(all(current[k]==old[k] for k in old if k.startswith("f64matmul2781_")),"all seven F64 functions remain whole original bytes")
    prior_spec=importlib.util.spec_from_file_location("rankn_matmul_whole_preceding_v2",HERE/"basis-compose-v2.py")
    prior_module=importlib.util.module_from_spec(prior_spec);prior_spec.loader.exec_module(prior_module)
    prior_complete,_,_=prior_module.generate(parent_raw)
    need(pin(prior_complete)==dict(bytes=9251693,sha256="07dc41cf3bbdb3c4ae695a3c94eb865f096c6e202518cd408e739898d905a63c"),"entire actual failed2791 source reconstructed")
    prior_functions=functions(prior_complete)
    need(all(current[name]==body for name,body in prior_functions.items() if name!="softmin_protocol_previous_command"),"all2790 preceding functions unchanged")
    report=dict(schema="heptatorch.rankn-matmul2792.source.v3",status="PASS_COMPLETE_SOURCE_INVERSE",
        parent=dict(**pin(parent_raw),functions=2781),source=pin(complete),functions=2792,added_functions=11,
        original_functions_unchanged=2778,complete_parent_inverse=True,whole_retained_function_inverses=inverse,
        exact_opcode32_publication_inverse=dict(original=pin(command_before),successor=pin(command_after),before=site_before,after=site_after,count=1,whole_inverse=True),
        original_global_valid_and_publish_unchanged=True,already_public_high_rank_result_checked=True,
        whole_previous2791_source=pin(prior_complete),all2790_preceding_functions_unchanged=True,
        original_publication_contracts={name:pin(body) for name,body in publication_helpers.items()},
        complete_helper_inventory={k:pin(v) for k,v in helpers.items()},
        original_low_rank_matmul_and_argument_bodies_retained=True,all_seven_F64_functions_unchanged=True,
        native_dtype_codes=[0,4],maximum_rank=64,new_high_rank_requires_grad_supported=False,
        forward_work_limit=16777216,batch_shape_and_offset_checked_by_original_helpers=True,
        every_matrix_offset_multiply_bounded_before_arithmetic=True,native_sequential_mul_add=True,
        universal_BLAS_rounding_equivalence_claimed=False,new_descriptor_fields=False,new_opcode=False,
        complete_native_build=False,numeric_or_Torch_qualification=False,full_pytorch_rewrite_complete=False)
    return complete,wrapper+argument+command_after+suffix,report
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"real -I -S -B")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    raw=read(a.parent);complete,kernels,report=generate(raw)
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    (out/"aggregate.hepta").write_text(complete);(out/"kernels.hepta").write_text(kernels)
    report["parent"]["path"]=str(a.parent)
    report["source_inputs"]={str(x):pin(read(x)) for x in sorted(HERE.iterdir()) if x.is_file()}
    (out/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","source","functions","complete_parent_inverse","complete_native_build","numeric_or_Torch_qualification")}),flush=True)
if __name__=="__main__":main()
