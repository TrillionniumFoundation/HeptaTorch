from emit import Fn
P="f64norm_";S="_r46_v1"
def nm(n):return P+n+S
def clone_helpers(old):
 names=["read","lane","reduce","combine","fill","normalize","group"]
 rename={"native_softmax_exact_"+n:nm(n)for n in names}
 rename.update({"native_softmax_exact_add":"add64","native_softmax_exact_sub":"sub64","native_softmax_exact_mul":"mul64","native_softmax_exact_div":"div64","native_softmax_exact_exp":nm("exp"),"native_softmax_exact_maximum":nm("maximum"),"r43_local_getw_f64_bcast_union_r38_v1":"getw","put4":"putw"})
 out={};derivations={}
 for n in names:
  key="native_softmax_exact_"+n;b=old[key];s=b.decode().replace("fn "+key+"(","fn "+nm(n)+"(",1)
  for a,z in rename.items():s=s.replace('"function":"'+a+'"','"function":"'+z+'"')
  if n=="fill":assert s.count('v39:u64 = const() {"value":4}')==1;s=s.replace('v39:u64 = const() {"value":4}','v39:u64 = const() {"value":8}')
  if n=="normalize":
   assert s.count('{"value":1065353216}')==1 and s.count('v117:u64 = const() {"value":4}')==1
   s=s.replace('{"value":1065353216}','{"value":4607182418800017408}').replace('v117:u64 = const() {"value":4}','v117:u64 = const() {"value":8}')
  if n=="group":assert s.count('v101:u64 = const() {"value":16}')==1;s=s.replace('v101:u64 = const() {"value":16}','v101:u64 = const() {"value":8}')
  if n=="reduce":
   start=s.index('  v50:u64 = call(');end=s.index('  ret(v56)\n',start)+len('  ret(v56)\n');old_reduce=s[start:end]
   lanes=["v28","v31","v34","v37","v40","v43","v46","v49"];reduction=[];acc=lanes[0]
   for i,lane in enumerate(lanes[1:]):
    name="norm_order_"+str(i);reduction.append('  '+name+':u64 = call('+acc+','+lane+',v20) {"function":"'+nm("combine")+'"}\n');acc=name
   s=s[:start]+"".join(reduction)+'  ret('+acc+')\n'+s[end:]
  out[nm(n)]=s.encode();derivations[nm(n)]=dict(parent=key,mechanism="same complete control flow with explicit binary64 arithmetic, byte width and AVX512 double lane width")
 b=old["classndlog3613_lane"];s=b.decode().replace("fn classndlog3613_lane(","fn "+nm("vector_lane")+"(",1).replace('"function":"r43_local_getw_f64_bcast_union_r38_v1"','"function":"getw"')
 assert s.count('vector_width:u64 = const() {"value":16}')==1;s=s.replace('vector_width:u64 = const() {"value":16}','vector_width:u64 = const() {"value":8}');out[nm("vector_lane")]=s.encode()
 return out,derivations
def common_meta(f,s,y,group):
 p=f.call("dptr",s,y);rank=f.get(s,p);axis=f.get(s,p,176);length=f.get(s,f.iadd(f.iadd(p,f.c(96)),f.imul(axis,f.c(8))));last=f.eq(f.iadd(axis,f.c(1)),rank);lane=f.call(nm("vector_lane"),s,y,group);vector=f.select(last,f.c(1),lane);return p,rank,axis,length,last,vector
def kernel_functions(old):
 out,derivations=clone_helpers(old)
 f=Fn(nm("log_group"),"s:mutbuf,y:u64,group:u64,x:u64");v=f.block("start","s:mutbuf,y:u64,group:u64,x:u64");s,y,g,x=[v[k]for k in("s","y","group","x")];p,r,axis,n,last,vec=common_meta(f,s,y,g);f.branch(last,"last_max",[s,y,g,x,axis,n,vec],"other_max",[s,y,g,x,axis,n,vec])
 v=f.block("last_max","s:mutbuf,y:u64,group:u64,x:u64,axis:u64,n:u64,vec:u64");s,y,g,x,a,n,vec=[v[k]for k in("s","y","group","x","axis","n","vec")];maximum=f.call(nm("reduce"),s,y,x,g,a,n,f.c(0));f.jump("fill",s,y,g,x,a,n,vec,f.c(1),maximum)
 v=f.block("other_max","s:mutbuf,y:u64,group:u64,x:u64,axis:u64,n:u64,vec:u64");s,y,g,x,a,n,vec=[v[k]for k in("s","y","group","x","axis","n","vec")];kind=f.select(f.eq(vec,f.c(0)),f.c(2),f.c(0));maximum=f.call(nm("lane"),s,y,x,g,a,n,kind,f.c(0),f.c(1));f.jump("fill",s,y,g,x,a,n,vec,f.c(0),maximum)
 spec="s:mutbuf,y:u64,group:u64,x:u64,axis:u64,n:u64,vec:u64,last:u64,max:u64"
 v=f.block("fill",spec);s,y,g,x,a,n,vec,last,m=[v[k]for k in("s","y","group","x","axis","n","vec","last","max")];serial=f.call(nm("fill"),s,y,x,g,a,n,vec,m);f.branch(f.eq(last,f.c(1)),"last_sum",[s,y,g,x,a,n,vec,m],"log",[s,y,g,x,a,n,vec,m,serial])
 v=f.block("last_sum","s:mutbuf,y:u64,group:u64,x:u64,axis:u64,n:u64,vec:u64,max:u64");s,y,g,x,a,n,vec,m=[v[k]for k in("s","y","group","x","axis","n","vec","max")];summed=f.call(nm("reduce"),s,y,x,g,a,n,f.c(1));f.jump("log",s,y,g,x,a,n,vec,m,summed)
 v=f.block("log","s:mutbuf,y:u64,group:u64,x:u64,axis:u64,n:u64,vec:u64,max:u64,sum:u64");s,y,g,x,a,n,vec,m,ss=[v[k]for k in("s","y","group","x","axis","n","vec","max","sum")];l=f.call(nm("log_vector"),ss);f.jump("loop",s,y,g,x,a,n,m,l,f.c(0))
 spec="s:mutbuf,y:u64,group:u64,x:u64,axis:u64,n:u64,max:u64,log:u64,i:u64"
 v=f.block("loop",spec);args=[v[k]for k in("s","y","group","x","axis","n","max","log","i")];f.branch(f.cmp("lt",v["i"],v["n"]),"write",args,"done",[])
 v=f.block("write",spec);s,y,g,x,a,n,m,l,i=[v[k]for k in("s","y","group","x","axis","n","max","log","i")];idx=f.call("soft_index",s,y,a,g,i);word=f.call("tget",s,x,idx);value=f.sub(f.sub(word,m),l);address=f.call("taddr",s,y,idx);f.call("putw",s,address,value);f.jump("loop",s,y,g,x,a,n,m,l,f.iadd(i,f.c(1)))
 f.block("done");f.ret(f.c(1));out[f.name]=f.finish()
 f=Fn(nm("forward"),"s:mutbuf,op:u64,x:u64,dim:u64,track:u64");v=f.block("start","s:mutbuf,op:u64,x:u64,dim:u64,track:u64");args=[v[k]for k in("s","op","x","dim","track")];s,op,x,d,t=args;valid=f.call("f64ad_geometry",s,x);mode=f.cmp("le",t,f.c(1));ok=f.both(f.eq(valid,f.c(1)),mode);f.branch(ok,"refresh",args,"bad",[s])
 v=f.block("refresh","s:mutbuf,op:u64,x:u64,dim:u64,track:u64");s,op,x,d,t=[v[k]for k in("s","op","x","dim","track")];refresh=f.call("to_view_refresh",s,x);f.branch(f.cmp("ne",refresh,f.c(0)),"axis",[s,op,x,d,t],"failed",[])
 v=f.block("axis","s:mutbuf,op:u64,x:u64,dim:u64,track:u64");s,op,x,d,t=[v[k]for k in("s","op","x","dim","track")];p=f.call("dptr",s,x);r=f.get(s,p);rr=f.select(f.eq(r,f.c(0)),f.c(1),r);neg=f.cmp("ge",d,f.c(1<<63));axis=f.select(neg,f.iadd(d,rr),d);requires=f.band(f.get(s,p,32),t);f.branch(f.cmp("lt",axis,rr),"graph",[s,op,x,axis,p,r,requires],"dimension",[s])
 spec="s:mutbuf,op:u64,x:u64,axis:u64,p:u64,rank:u64,requires:u64"
 v=f.block("graph",spec);args=[v[k]for k in("s","op","x","axis","p","rank","requires")];f.branch(f.eq(v["requires"],f.c(0)),"allocate",args,"collect",args)
 v=f.block("collect",spec);args=[v[k]for k in("s","op","x","axis","p","rank","requires")];s,op,x,a,p,r,req=args;z=f.c(0);n=f.call("f64dag_collect_v1",s,x,z,f.c(16),z,z);ok=f.both(f.cmp("ge",n,f.c(1)),f.cmp("le",n,f.c(17)));f.branch(ok,"allocate",args,"bad",[s])
 v=f.block("allocate",spec);s,op,x,a,p,r,req=[v[k]for k in("s","op","x","axis","p","rank","requires")];y=f.call("typed_descriptor",s,r,f.iadd(p,f.c(96)),req,f.c(1),f.c(4));f.branch(f.cmp("ne",y,f.c(0)),"record",[s,op,x,a,r,y],"failed",[])
 v=f.block("record","s:mutbuf,op:u64,x:u64,axis:u64,rank:u64,y:u64");s,op,x,a,r,y=[v[k]for k in("s","op","x","axis","rank","y")];p=f.call("dptr",s,y);f.put(s,p,176,a);ret=f.call("record",s,y,op,x,f.c(0));f.branch(f.cmp("ne",ret,f.c(0)),"kind",[s,op,x,a,r,y],"failed",[])
 v=f.block("kind","s:mutbuf,op:u64,x:u64,axis:u64,rank:u64,y:u64");s,op,x,a,r,y=[v[k]for k in("s","op","x","axis","rank","y")];f.branch(f.eq(op,f.c(6)),"neg_start",[s,x,y],"rank",[s,op,x,a,r,y])
 v=f.block("neg_start","s:mutbuf,x:u64,y:u64");s,x,y=[v[k]for k in("s","x","y")];n=f.field(s,y,8);f.jump("neg_loop",s,x,y,n,f.c(0))
 spec="s:mutbuf,x:u64,y:u64,n:u64,i:u64"
 v=f.block("neg_loop",spec);args=[v[k]for k in("s","x","y","n","i")];f.branch(f.cmp("lt",v["i"],v["n"]),"neg_write",args,"done",[v["y"]])
 v=f.block("neg_write",spec);s,x,y,n,i=[v[k]for k in("s","x","y","n","i")];word=f.call("tget",s,x,i);value=f.xor(word,f.c(1<<63));address=f.call("taddr",s,y,i);f.call("putw",s,address,value);f.jump("neg_loop",s,x,y,n,f.iadd(i,f.c(1)))
 v=f.block("rank","s:mutbuf,op:u64,x:u64,axis:u64,rank:u64,y:u64");s,op,x,a,r,y=[v[k]for k in("s","op","x","axis","rank","y")];f.branch(f.eq(r,f.c(0)),"scalar",[s,op,x,y],"groups",[s,op,x,a,y])
 v=f.block("scalar","s:mutbuf,op:u64,x:u64,y:u64");s,op,x,y=[v[k]for k in("s","op","x","y")];word=f.call("tget",s,x,f.c(0));diff=f.sub(word,word);exp=f.call(nm("exp_vector"),diff);f.branch(f.eq(op,f.c(20)),"scalar_soft",[s,y,exp],"scalar_log",[s,y,diff,exp])
 v=f.block("scalar_soft","s:mutbuf,y:u64,exp:u64");s,y,e=[v[k]for k in("s","y","exp")];result=f.div(e,e);addr=f.call("taddr",s,y,f.c(0));f.call("putw",s,addr,result);f.ret(y)
 v=f.block("scalar_log","s:mutbuf,y:u64,diff:u64,exp:u64");s,y,d,e=[v[k]for k in("s","y","diff","exp")];result=f.sub(d,f.call(nm("log_vector"),e));addr=f.call("taddr",s,y,f.c(0));f.call("putw",s,addr,result);f.ret(y)
 v=f.block("groups","s:mutbuf,op:u64,x:u64,axis:u64,y:u64");s,op,x,a,y=[v[k]for k in("s","op","x","axis","y")];p=f.call("dptr",s,y);n=f.get(s,p,8);length=f.get(s,f.iadd(f.iadd(p,f.c(96)),f.imul(a,f.c(8))));f.branch(f.eq(length,f.c(0)),"done",[y],"group_start",[s,op,x,y,n,length])
 v=f.block("group_start","s:mutbuf,op:u64,x:u64,y:u64,n:u64,length:u64");s,op,x,y,n,l=[v[k]for k in("s","op","x","y","n","length")];groups=f.op("int.div.checked",n,l);f.jump("group_loop",s,op,x,y,groups,f.c(0))
 spec="s:mutbuf,op:u64,x:u64,y:u64,groups:u64,g:u64"
 v=f.block("group_loop",spec);args=[v[k]for k in("s","op","x","y","groups","g")];f.branch(f.cmp("lt",v["g"],v["groups"]),"group_kind",args,"done",[v["y"]])
 v=f.block("group_kind",spec);args=[v[k]for k in("s","op","x","y","groups","g")];f.branch(f.eq(v["op"],f.c(20)),"soft_group",args,"log_group",args)
 for label,target in(("soft_group","group"),("log_group","log_group")):
  v=f.block(label,spec);s,op,x,y,n,g=[v[k]for k in("s","op","x","y","groups","g")];ok=f.call(nm(target),s,y,g,x);f.branch(f.eq(ok,f.c(1)),"next",[s,op,x,y,n,g],"failed",[])
 v=f.block("next",spec);s,op,x,y,n,g=[v[k]for k in("s","op","x","y","groups","g")];f.jump("group_loop",s,op,x,y,n,f.iadd(g,f.c(1)))
 v=f.block("done","y:u64");f.ret(v["y"]);f.block("failed");f.ret(f.c(0))
 v=f.block("bad","s:mutbuf");f.ret(f.call("terror",v["s"],f.c(9)))
 v=f.block("dimension","s:mutbuf");f.ret(f.call("terror",v["s"],f.c(2)));out[f.name]=f.finish()
 f=Fn(nm("softmax"),"s:mutbuf,op:u64,x:u64,dim:u64");v=f.block("start","s:mutbuf,op:u64,x:u64,dim:u64");s,op,x,d=[v[k]for k in("s","op","x","dim")];ok=f.either(f.eq(op,f.c(20)),f.eq(op,f.c(21)));f.branch(ok,"run",[s,op,x,d],"bad",[s])
 v=f.block("run","s:mutbuf,op:u64,x:u64,dim:u64");f.ret(f.call(nm("forward"),*[v[k]for k in("s","op","x","dim")],f.c(1)))
 v=f.block("bad","s:mutbuf");f.ret(f.call("terror",v["s"],f.c(4)));out[f.name]=f.finish()
 f=Fn(nm("softmin"),"s:mutbuf,x:u64,dim:u64,track:u64");v=f.block("start","s:mutbuf,x:u64,dim:u64,track:u64");s,x,d,t=[v[k]for k in("s","x","dim","track")];negative=f.call(nm("forward"),s,f.c(6),x,f.c(0),t);f.branch(f.cmp("ne",negative,f.c(0)),"softmax",[s,negative,d,t],"failed",[])
 v=f.block("softmax","s:mutbuf,x:u64,dim:u64,track:u64");s,x,d,t=[v[k]for k in("s","x","dim","track")];f.ret(f.call(nm("forward"),s,f.c(20),x,d,t));f.block("failed");f.ret(f.c(0));out[f.name]=f.finish()
 return out,derivations
