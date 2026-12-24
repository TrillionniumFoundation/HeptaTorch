from emit import Fn,bits,poly,ddadd2
P="f64norm_"
S="_r46_v1"
def math_functions():
 out={}
 f=Fn(P+"exp_vector"+S,"x:u64");v=f.block("start","x:u64");x=v["x"];ab=f.band(x,f.c(0x7fffffffffffffff));nf=f.cmp("ge",ab,f.c(0x7ff0000000000000));f.branch(nf,"special",[x,ab],"range",[x])
 v=f.block("special","x:u64,a:u64");nan=f.cmp("gt",v["a"],f.c(0x7ff0000000000000));f.branch(nan,"nan",[v["x"]],"infinite",[v["x"]])
 v=f.block("nan","x:u64");f.ret(f.add(v["x"],v["x"]))
 v=f.block("infinite","x:u64");pos=f.eq(v["x"],f.c(0x7ff0000000000000));f.ret(f.select(pos,f.c(0x7ff0000000000000),f.c(0)))
 v=f.block("range","x:u64");x=v["x"];sign=f.band(x,f.c(1<<63));neg=f.cmp("ne",sign,f.c(0));ab=f.band(x,f.c((1<<63)-1));large=f.cmp("gt",ab,f.d(1000.0));f.branch(large,"extreme",[neg],"reduce",[x])
 v=f.block("extreme","neg:bool");f.ret(f.select(v["neg"],f.c(0),f.c(0x7ff0000000000000)))
 v=f.block("reduce","x:u64");x=v["x"];magic=f.d(6755399441055744.0);a=f.mul(x,f.d(1.442695040888963407359924681001892137426645954152985934135449406931));rounded=f.add(a,magic);u=f.sub(rounded,magic);q=f.isub(rounded,magic)
 s=f.fma(u,f.d(-.69314718055966295651160180568695068359375),x);s=f.fma(u,f.d(-.28235290563031577122588448175013436025525412068e-12),s)
 s2=f.mul(s,s);s4=f.mul(s2,s2);s8=f.mul(s4,s4)
 u=poly(f,s,{1:s,2:s2,4:s4,8:s8},[.2081276378237164457e-8,.2511210703042288022e-7,.2755762628169491192e-6,.2755723402025388239e-5,.2480158687479686264e-4,.1984126989855865850e-3,.1388888888914497797e-2,.8333333333314938210e-2,.4166666666666602598e-1,.1666666666666669072])
 u=f.fma(u,s,f.d(.5));u=f.fma(u,s,f.d(1));u=f.fma(u,s,f.d(1))
 sign=f.band(q,f.c(1<<63));qh=f.bor(f.op("int.shr.checked",q,f.c(1)),sign);ql=f.isub(q,qh)
 a=f.op("int.shl.checked",f.iadd(qh,f.c(1023)),f.c(52));b=f.op("int.shl.checked",f.iadd(ql,f.c(1023)),f.c(52));scaled=f.mul(f.mul(u,a),b)
 # Explicit SLEEF overflow fixup after scaling; negative range already bounded.
 positive=f.eq(f.band(x,f.c(1<<63)),f.c(0));overflow=f.both(positive,f.cmp("gt",x,f.d(709.782712893383996732)));f.ret(f.select(overflow,f.c(0x7ff0000000000000),scaled));out[f.name]=f.finish()
 f=Fn(P+"log_vector"+S,"x:u64");v=f.block("start","x:u64");x=v["x"];ab=f.band(x,f.c((1<<63)-1));zero=f.eq(ab,f.c(0));f.branch(zero,"zero",[],"classify",[x,ab])
 f.block("zero");f.ret(f.c(0xfff0000000000000))
 v=f.block("classify","x:u64,a:u64");x=v["x"];nan=f.cmp("gt",v["a"],f.c(0x7ff0000000000000));negative=f.cmp("ne",f.band(x,f.c(1<<63)),f.c(0));bad=f.either(nan,negative);f.branch(bad,"nan",[],"infinite",[x])
 f.block("nan");f.ret(f.c(0x7ff8000000000000))
 v=f.block("infinite","x:u64");x=v["x"];inf=f.eq(x,f.c(0x7ff0000000000000));f.branch(inf,"inf",[],"normal_test",[x])
 f.block("inf");f.ret(f.c(0x7ff0000000000000))
 v=f.block("normal_test","x:u64");x=v["x"];sub=f.cmp("lt",x,f.c(1<<52));f.branch(sub,"subnormal",[x],"reduce",[x,f.c(0)])
 v=f.block("subnormal","x:u64");f.jump("reduce",f.mul(v["x"],f.d(18446744073709551616.0)),f.c(64))
 v=f.block("reduce","x:u64,adjust:u64");x=v["x"];mant=f.band(x,f.c((1<<52)-1));shift=f.cmp("ge",mant,f.c(1<<51));i=f.select(shift,f.c(1),f.c(0));rawexp=f.op("int.shr.checked",x,f.c(52));e=f.isub(f.iadd(rawexp,i),f.iadd(f.c(1023),v["adjust"]));ew=f.call("integer_i64_to_f64",e);m=f.bor(mant,f.op("int.shl.checked",f.isub(f.c(1023),i),f.c(52)))
 nh,nl=ddadd2(f,f.d(-1),m);dh,dl=ddadd2(f,f.d(1),m);t=f.div(f.d(1),dh);xh=f.mul(nh,t);u=f.fma(t,nh,f.xor(xh,f.c(1<<63)));v0=f.fma(f.xor(dl,f.c(1<<63)),t,f.fma(f.xor(dh,f.c(1<<63)),t,f.d(1)));xl=f.fma(xh,v0,f.fma(nl,t,u))
 x2=f.mul(xh,xh);x4=f.mul(x2,x2);x8=f.mul(x4,x4)
 t=poly(f,x2,{1:x2,2:x4,4:x8},[.1532076988502701353,.1525629051003428716,.1818605932937785996,.2222214519839380009,.2857142932794299317,.3999999999635251990,.6666666666667333541])
 ch=f.d(.693147180559945286226764);cl=f.d(2.319046813846299558417771e-17);sh=f.mul(ch,ew);sl=f.fma(cl,ew,f.fma(ch,ew,f.xor(sh,f.c(1<<63))))
 ah=f.mul(xh,f.d(2));al=f.mul(xl,f.d(2));th=f.add(sh,ah);tl=f.add(f.add(f.add(f.sub(sh,th),ah),sl),al);sh,sl=th,tl
 y=f.mul(f.mul(x2,xh),t);th=f.add(sh,y);tl=f.add(f.add(f.sub(sh,th),y),sl);f.ret(f.add(th,tl));out[f.name]=f.finish()
 f=Fn(P+"exp"+S,"x:u64,vector:u64");v=f.block("start","x:u64,vector:u64");f.branch(f.eq(v["vector"],f.c(0)),"scalar",[v["x"]],"vector",[v["x"]])
 v=f.block("scalar","x:u64");f.ret(f.call("trans64_2448_exp",v["x"]));v=f.block("vector","x:u64");f.ret(f.call(P+"exp_vector"+S,v["x"]));out[f.name]=f.finish()
 f=Fn(P+"log"+S,"x:u64,vector:u64");v=f.block("start","x:u64,vector:u64");f.branch(f.eq(v["vector"],f.c(0)),"scalar",[v["x"]],"vector",[v["x"]])
 v=f.block("scalar","x:u64");f.ret(f.call("trans64_2448_log",v["x"]));v=f.block("vector","x:u64");f.ret(f.call(P+"log_vector"+S,v["x"]));out[f.name]=f.finish()
 # Ordered maximum; vector max propagates either NaN, scalar std::max keeps the left on unordered/equal.
 f=Fn(P+"maximum"+S,"a:u64,b:u64,vector:u64");v=f.block("start","a:u64,b:u64,vector:u64");a,b=v["a"],v["b"];mask=f.c((1<<63)-1);aa,ba=f.band(a,mask),f.band(b,mask);nan=f.either(f.cmp("gt",aa,f.c(0x7ff0000000000000)),f.cmp("gt",ba,f.c(0x7ff0000000000000)));f.branch(nan,"nan",[a,b,v["vector"]],"finite",[a,b,aa,ba])
 v=f.block("nan","a:u64,b:u64,vector:u64");f.ret(f.select(f.eq(v["vector"],f.c(0)),v["a"],f.c(0x7ff8000000000000)))
 v=f.block("finite","a:u64,b:u64,aa:u64,ba:u64");a,b=v["a"],v["b"];sa,sb=f.band(a,f.c(1<<63)),f.band(b,f.c(1<<63));diff=f.cmp("ne",sa,sb);bothzero=f.eq(f.bor(v["aa"],v["ba"]),f.c(0));signedless=f.select(diff,f.cmp("ne",sa,f.c(0)),f.select(f.eq(sa,f.c(0)),f.cmp("lt",a,b),f.cmp("gt",a,b),kind="bool"),kind="bool");lt=f.both(signedless,f.op("bool.not",bothzero,kind="bool"));f.ret(f.select(lt,b,a));out[f.name]=f.finish()
 return out
