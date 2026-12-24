from emit import Fn
P="f64norm_";S="_r46_v1"
def nm(n):return P+n+S
def backward_functions():
 out={}
 f=Fn(nm("backward_read"),"s:mutbuf,y:u64,g:u64,axis:u64,group:u64,i:u64,op:u64");v=f.block("start","s:mutbuf,y:u64,g:u64,axis:u64,group:u64,i:u64,op:u64");s,y,g,a,group,i,op=[v[k]for k in("s","y","g","axis","group","i","op")];idx=f.call("soft_index",s,y,a,group,i);grad=f.call("tget",s,g,idx);f.branch(f.eq(op,f.c(20)),"product",[s,y,idx,grad],"identity",[grad])
 v=f.block("product","s:mutbuf,y:u64,i:u64,g:u64");f.ret(f.mul(v["g"],f.call("tget",v["s"],v["y"],v["i"])))
 v=f.block("identity","g:u64");f.ret(v["g"]);out[f.name]=f.finish()
 spec="s:mutbuf,y:u64,g:u64,axis:u64,group:u64,n:u64,op:u64,lane:u64,stride:u64,mode:u64"
 f=Fn(nm("backward_lane"),spec);v=f.block("start",spec);s,y,g,a,group,n,op,lane,stride,mode=[v[k]for k in("s","y","g","axis","group","n","op","lane","stride","mode")];args=[s,y,g,a,group,n,op,stride,mode];f.branch(f.eq(mode,f.c(2)),"loop",args+[f.c(0),f.c(0)],"first",[s,y,g,a,group,n,op,lane,stride,mode])
 v=f.block("first",spec);s,y,g,a,group,n,op,lane,stride,mode=[v[k]for k in("s","y","g","axis","group","n","op","lane","stride","mode")];mapped=f.call(nm("backward_read"),s,y,g,a,group,lane,op);f.jump("loop",s,y,g,a,group,n,op,stride,mode,f.iadd(lane,stride),mapped)
 ls="s:mutbuf,y:u64,g:u64,axis:u64,group:u64,n:u64,op:u64,stride:u64,mode:u64,i:u64,acc:u64"
 v=f.block("loop",ls);args=[v[k]for k in("s","y","g","axis","group","n","op","stride","mode","i","acc")];f.branch(f.cmp("lt",v["i"],v["n"]),"choose",args,"done",[v["acc"]])
 v=f.block("choose",ls);s,y,g,a,group,n,op,stride,mode,i,acc=[v[k]for k in("s","y","g","axis","group","n","op","stride","mode","i","acc")];complete=f.isub(n,f.op("int.rem.checked",n,f.c(8)));partial=f.both(f.eq(mode,f.c(1)),f.cmp("ge",i,complete));nonlast=f.eq(mode,f.c(2));fused=f.both(f.eq(op,f.c(20)),f.either(partial,nonlast));args=[s,y,g,a,group,n,op,stride,mode,i,acc];f.branch(fused,"fused",args,"plain",args)
 v=f.block("fused",ls);s,y,g,a,group,n,op,stride,mode,i,acc=[v[k]for k in("s","y","g","axis","group","n","op","stride","mode","i","acc")];idx=f.call("soft_index",s,y,a,group,i);gw=f.call("tget",s,g,idx);yw=f.call("tget",s,y,idx);summed=f.fma(gw,yw,acc);f.jump("loop",s,y,g,a,group,n,op,stride,mode,f.iadd(i,stride),summed)
 v=f.block("plain",ls);s,y,g,a,group,n,op,stride,mode,i,acc=[v[k]for k in("s","y","g","axis","group","n","op","stride","mode","i","acc")];mapped=f.call(nm("backward_read"),s,y,g,a,group,i,op);summed=f.add(acc,mapped);f.jump("loop",s,y,g,a,group,n,op,stride,mode,f.iadd(i,stride),summed)
 v=f.block("done","sum:u64");f.ret(v["sum"]);out[f.name]=f.finish()
 spec="s:mutbuf,y:u64,g:u64,axis:u64,group:u64,n:u64,op:u64,last:u64"
 f=Fn(nm("backward_reduce"),spec);v=f.block("start",spec);args=[v[k]for k in("s","y","g","axis","group","n","op")];f.branch(f.eq(v["last"],f.c(0)),"nonlast",args,"last",args)
 ns="s:mutbuf,y:u64,g:u64,axis:u64,group:u64,n:u64,op:u64"
 v=f.block("nonlast",ns);args=[v[k]for k in("s","y","g","axis","group","n","op")];f.ret(f.call(nm("backward_lane"),*args,f.c(0),f.c(1),f.c(2)))
 v=f.block("last",ns);args=[v[k]for k in("s","y","g","axis","group","n","op")];f.branch(f.cmp("lt",v["n"],f.c(8)),"short",args,"vector",args)
 v=f.block("short",ns);args=[v[k]for k in("s","y","g","axis","group","n","op")];f.ret(f.call(nm("backward_lane"),*args,f.c(0),f.c(1),f.c(0)))
 v=f.block("vector",ns);args=[v[k]for k in("s","y","g","axis","group","n","op")];lanes=[f.call(nm("backward_lane"),*args,f.c(i),f.c(8),f.c(1))for i in range(8)];summed=lanes[0]
 for value in lanes[1:]:summed=f.add(summed,value)
 f.ret(summed);out[f.name]=f.finish()
 spec="s:mutbuf,y:u64,g:u64,result:u64,axis:u64,group:u64,n:u64,op:u64,last:u64,vec:u64"
 f=Fn(nm("backward_group"),spec);v=f.block("start",spec);s,y,g,res,a,group,n,op,last,vec=[v[k]for k in("s","y","g","result","axis","group","n","op","last","vec")];summed=f.call(nm("backward_reduce"),s,y,g,a,group,n,op,last);f.jump("loop",s,y,g,res,a,group,n,op,last,vec,summed,f.c(0))
 ls=spec+",sum:u64,i:u64";keys=("s","y","g","result","axis","group","n","op","last","vec","sum","i")
 v=f.block("loop",ls);args=[v[k]for k in keys];f.branch(f.cmp("lt",v["i"],v["n"]),"read",args,"done",[])
 v=f.block("read",ls);s,y,g,res,a,group,n,op,last,vec,ss,i=[v[k]for k in keys];idx=f.call("soft_index",s,y,a,group,i);gw=f.call("tget",s,g,idx);yw=f.call("tget",s,y,idx);args=[s,y,g,res,a,group,n,op,last,vec,ss,i,idx,gw,yw];f.branch(f.eq(op,f.c(20)),"soft",args,"log",args)
 bs=ls+",index:u64,gw:u64,yw:u64";allkeys=keys+("index","gw","yw")
 v=f.block("soft",bs);args=[v[k]for k in keys];value=f.mul(f.sub(v["gw"],v["sum"]),v["yw"]);f.jump("write",*args,v["index"],value)
 v=f.block("log",bs);args=[v[k]for k in keys];ew=f.call(nm("exp"),v["yw"],v["vec"]);f.branch(f.eq(v["last"],f.c(1)),"log_last",args+[v["index"],v["gw"],ew],"log_other",args+[v["index"],v["gw"],ew])
 bs2=ls+",index:u64,gw:u64,exp:u64"
 v=f.block("log_last",bs2);args=[v[k]for k in keys];value=f.fma(f.xor(v["exp"],f.c(1<<63)),v["sum"],v["gw"]);f.jump("write",*args,v["index"],value)
 v=f.block("log_other",bs2);args=[v[k]for k in keys];value=f.fma(f.xor(v["exp"],f.c(1<<63)),v["sum"],v["gw"]);f.jump("write",*args,v["index"],value)
 v=f.block("write",ls+",index:u64,value:u64");args=[v[k]for k in keys[:-1]];addr=f.call("taddr",v["s"],v["result"],v["index"]);f.call("putw",v["s"],addr,v["value"]);f.jump("loop",*args,f.iadd(v["i"],f.c(1)))
 f.block("done");f.ret(f.c(1));out[f.name]=f.finish()
 f=Fn(nm("backward"),"s:mutbuf,y:u64,g:u64");v=f.block("start","s:mutbuf,y:u64,g:u64");s,y,g=v.values();p=f.call("dptr",s,y);rank=f.get(s,p);result=f.call("typed_descriptor",s,rank,f.iadd(p,f.c(96)),f.c(0),f.c(1),f.c(4));f.branch(f.cmp("ne",result,f.c(0)),"metadata",[s,y,g,result,p,rank],"failed",[])
 v=f.block("metadata","s:mutbuf,y:u64,g:u64,result:u64,p:u64,rank:u64");s,y,g,r,p,rank=[v[k]for k in("s","y","g","result","p","rank")];axis=f.get(s,p,176);op=f.get(s,p,40);length=f.get(s,f.iadd(f.iadd(p,f.c(96)),f.imul(axis,f.c(8))));scalar=f.eq(rank,f.c(0));n=f.select(scalar,f.c(1),length);last=f.either(scalar,f.eq(f.iadd(axis,f.c(1)),rank));lastword=f.select(last,f.c(1),f.c(0));count=f.get(s,p,8);f.branch(f.eq(n,f.c(0)),"done",[r],"groups",[s,y,g,r,axis,op,n,lastword,count])
 v=f.block("groups","s:mutbuf,y:u64,g:u64,result:u64,axis:u64,op:u64,n:u64,last:u64,count:u64");s,y,g,r,a,op,n,last,count=[v[k]for k in("s","y","g","result","axis","op","n","last","count")];groups=f.op("int.div.checked",count,n);f.jump("loop",s,y,g,r,a,op,n,last,groups,f.c(0))
 ls="s:mutbuf,y:u64,g:u64,result:u64,axis:u64,op:u64,n:u64,last:u64,groups:u64,group:u64"
 v=f.block("loop",ls);args=[v[k]for k in("s","y","g","result","axis","op","n","last","groups","group")];f.branch(f.cmp("lt",v["group"],v["groups"]),"group",args,"done",[v["result"]])
 v=f.block("group",ls);s,y,g,r,a,op,n,last,count,group=[v[k]for k in("s","y","g","result","axis","op","n","last","groups","group")];lane=f.call(nm("vector_lane"),s,y,group);vec=f.select(f.eq(last,f.c(1)),f.c(1),lane);ok=f.call(nm("backward_group"),s,y,g,r,a,group,n,op,last,vec);f.branch(f.eq(ok,f.c(1)),"next",[s,y,g,r,a,op,n,last,count,group],"failed",[])
 v=f.block("next",ls);s,y,g,r,a,op,n,last,count,group=[v[k]for k in("s","y","g","result","axis","op","n","last","groups","group")];f.jump("loop",s,y,g,r,a,op,n,last,count,f.iadd(group,f.c(1)))
 v=f.block("done","result:u64");f.ret(v["result"]);f.block("failed");f.ret(f.c(0));out[f.name]=f.finish()
 return out
