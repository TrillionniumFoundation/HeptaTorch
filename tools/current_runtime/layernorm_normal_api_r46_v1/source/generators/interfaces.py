from emit import Fn
from numeric import nm,init,end
def interfaces():
 out={}
 f,p=init("r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64","command");op=f.call("getr",p["r"],p["rec"]);f.branch(f.eq(op,f.c(3)),"kind",list(p.values()),"zero",())
 params="r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64";p=f.block("kind",params);kind=f.call("getr",p["r"],f.iadd(p["rec"],f.c(8)));f.branch(f.eq(kind,f.c(64161)),"operands",list(p.values()),"zero",())
 p=f.block("operands",params);words=[f.call("getr",p["r"],f.iadd(p["rec"],f.c(off)))for off in(16,24,32,40,48,56)];x=f.call("rankn_previous_public_node",p["s"],words[0]);w=f.call("public_optional",p["s"],words[1]);b=f.call("public_optional",p["s"],words[2]);good=f.eq(f.get(p["s"],f.c(0)),f.c(0));f.branch(good,"forward",(p["o"],p["s"],p["at"],p["floor"],x,w,b,*words[3:]),"reply",(p["o"],p["s"],p["at"],f.c(0)))
 p=f.block("forward","o:mutbuf,s:mutbuf,at:u64,floor:u64,x:u64,w:u64,b:u64,k:u64,eps:u64,track:u64");p["floor"]=f.get(p["s"],f.c(8));y=f.call(nm("forward"),p["s"],p["x"],p["w"],p["b"],p["k"],p["eps"],p["track"]);f.branch(f.cmp("ne",y,f.c(0)),"publish",(p["o"],p["s"],p["at"],p["floor"],y),"reply",(p["o"],p["s"],p["at"],f.c(0)))
 p=f.block("publish","o:mutbuf,s:mutbuf,at:u64,floor:u64,y:u64");h=f.call("publish_tensor",p["s"],p["y"]);finished=f.call("finish_command",p["s"],p["floor"]);value=f.select(f.cmp("ne",finished,f.c(0)),h,f.c(0));f.jump("reply",p["o"],p["s"],p["at"],value)
 p=f.block("reply","o:mutbuf,s:mutbuf,at:u64,value:u64");r=f.call("native_softmin_protocol_reply",p["s"],p["o"],p["at"],f.c(3),p["value"],f.c(0));f.ret(r);f.block("zero");f.ret(f.c(0));out[f.name]=end(f)
 f,p=init("s:mutbuf,parent:u64,target:u64,edge:u64","incoming32");f.call("memory_fill",p["s"],f.c(3808),f.c(88),f.c(0));f.put(p["s"],f.c(3840),0,p["target"]);f.put(p["s"],f.c(3848),0,f.c(2));f.ret(f.call("incoming_contiguous_layout",p["s"],p["target"],f.c(3856)));out[f.name]=end(f)
 f,p=init("s:mutbuf,saved:u64","saved_source");limit=f.get(p["s"],f.c(8));f.branch(f.cmp("ne",p["saved"],f.c(0)),"scan",(p["s"],p["saved"],limit,f.c(1)),"zero",())
 ps="s:mutbuf,saved:u64,limit:u64,i:u64";keys=["s","saved","limit","i"];p=f.block("scan",ps);f.branch(f.cmp("lt",p["i"],p["limit"]),"inspect",list(p.values()),"zero",())
 p=f.block("inspect",ps);ptr=f.call("dptr",p["s"],p["i"]);kind=f.get(p["s"],ptr,40);live=f.get(p["s"],ptr,304);selected=f.both(f.eq(live,f.c(1)),f.either(f.eq(kind,f.c(64161)),f.eq(kind,f.c(64163))));f.branch(selected,"slots",list(p.values())+[ptr],"next",list(p.values()))
 p=f.block("slots",ps+",p:u64");sa=f.get(p["s"],p["p"],280);sb=f.get(p["s"],p["p"],288);left=f.eq(sa,p["saved"]);right=f.eq(sb,p["saved"]);f.branch(f.either(left,right),"owner",(p["s"],p["i"],p["p"],f.select(left,f.c(48),f.c(56))),"next",[p[k]for k in keys])
 p=f.block("owner","s:mutbuf,node:u64,p:u64,offset:u64");v=f.call(nm("contract"),p["s"],p["node"]);f.branch(f.eq(v,f.c(1)),"parent",list(p.values()),"bad",(p["s"],))
 p=f.block("parent","s:mutbuf,node:u64,p:u64,offset:u64");parent=f.get(p["s"],f.iadd(p["p"],p["offset"]));f.ret(f.call("dptr",p["s"],parent))
 p=f.block("next",ps);f.jump("scan",p["s"],p["saved"],p["limit"],f.iadd(p["i"],f.c(1)));p=f.block("bad","s:mutbuf");f.ret(f.call("terror",p["s"],f.c(9)));f.block("zero");f.ret(f.c(0));out[f.name]=end(f)
 f,p=init("s:mutbuf,saved:u64","saved_source_bridge");r=f.call(nm("saved_source"),p["s"],p["saved"]);f.branch(f.cmp("ne",r,f.c(0)),"found",(r,),"previous",list(p.values()))
 p=f.block("found","p:u64");f.ret(p["p"]);p=f.block("previous","s:mutbuf,saved:u64");f.ret(f.call("f64partial_saved_failure_source_r46_v1",p["s"],p["saved"]));out[f.name]=end(f)
 return out
