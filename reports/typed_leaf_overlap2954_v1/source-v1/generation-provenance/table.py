for name,stride in [('leafov1_sums',16),('leafov1_counts',18)]:
 f=F(name,['s','plan']);n=f.get('s','plan',8);f.ret(f.add(f.add('plan',f.c(64)),f.mul(n,f.c(stride))));emit(f)
f=F('leafov1_find',['s','plan','offset','elements'])
magic=f.get('s','plan');n=f.get('s','plan',8);available=f.get('s','plan',16);span=f.get('s','plan',24);rank=f.get('s','plan',32);width=f.get('s','plan',40);ready=f.get('s','plan',48);dtype=f.get('s','plan',56);zero=f.c(0);one=f.c(1)
typed=f.op('bool.or',f.cmp('eq',dtype,f.c(5)),f.cmp('eq',dtype,f.c(6)),t='bool')
valid=f.both(f.cmp('eq',magic,f.c(70)),f.cmp('eq',n,'elements'),f.cmp('gt',n,zero),f.cmp('le',n,f.c(262144)),f.cmp('gt',available,zero),f.cmp('le',available,f.c(536870912)),f.cmp('lt',span,available),f.cmp('gt',rank,zero),f.cmp('le',rank,f.c(64)),f.cmp('eq',width,f.c(16)),f.cmp('eq',ready,one),typed,f.cmp('le','offset',span),f.cmp('eq',f.get('s',zero),zero))
keys=['s','plan','offset','elements','low','high'];f.branch(valid,'loop',['s','plan','offset','elements',zero,n],'no')
d=f.block('loop',keys);f.branch(f.cmp('lt',d['low'],d['high']),'record',list(d.values()),'finish',[d[k]for k in keys[:-1]])
d=f.block('record',keys);mid=f.add(d['low'],f.op('int.div.checked',f.sub(d['high'],d['low']),f.c(2)));at=f.add(f.add(d['plan'],f.c(64)),f.mul(mid,f.c(16)));key=f.get(d['s'],at)
f.branch(f.cmp('lt',key,d['offset']),'loop',[d[k]for k in keys[:4]]+[f.add(mid,f.c(1)),d['high']],'loop',[d[k]for k in keys[:4]]+[d['low'],mid])
d=f.block('finish',keys[:-1]);f.branch(f.cmp('lt',d['low'],d['elements']),'match',list(d.values()),'no')
d=f.block('match',keys[:-1]);at=f.add(f.add(d['plan'],f.c(64)),f.mul(d['low'],f.c(16)));key=f.get(d['s'],at);value=f.get(d['s'],at,8);zero=f.c(0)
ok=f.both(f.cmp('eq',key,d['offset']),f.cmp('gt',value,zero),f.cmp('le',value,d['elements']),f.cmp('eq',f.get(d['s'],zero),zero));f.ret(f.op('select',ok,f.add(d['low'],f.c(1)),zero));f.no();emit(f)
f=F('leafov1_initialize',['s','plan']);n=f.get('s','plan',8);dtype=f.get('s','plan',56);zero=f.c(0)
typed=f.op('bool.or',f.cmp('eq',dtype,f.c(5)),f.cmp('eq',dtype,f.c(6)),t='bool');ok=f.both(f.cmp('eq',f.get('s','plan'),f.c(70)),f.cmp('gt',n,zero),f.cmp('le',n,f.c(262144)),typed)
f.branch(ok,'prepare',['s','plan',n,dtype],'no')
d=f.block('prepare',['s','plan','n','dtype']);sums=f.call('leafov1_sums',d['s'],d['plan']);countp=f.call('leafov1_counts',d['s'],d['plan']);zero=f.c(0);cleared=f.call('memory_fill',d['s'],sums,f.mul(d['n'],f.c(4)),zero)
ok=f.both(f.cmp('eq',cleared,zero),f.cmp('eq',f.get(d['s'],zero),zero));one=f.op('select',f.cmp('eq',d['dtype'],f.c(5)),f.c(15360),f.c(16256))
keys=['s','plan','n','dtype','countp','one','i','previous','group'];f.branch(ok,'loop',list(d.values())+[countp,one,zero,zero,zero],'no')
d=f.block('loop',keys);f.branch(f.cmp('lt',d['i'],d['n']),'record',list(d.values()),'yes')
d=f.block('record',keys);at=f.add(f.add(d['plan'],f.c(64)),f.mul(d['i'],f.c(16)));key=f.get(d['s'],at);value=f.get(d['s'],at,8);zero=f.c(0)
first=f.cmp('eq',d['i'],zero);fresh=f.op('bool.or',first,f.cmp('ne',key,d['previous']),t='bool');group=f.op('select',fresh,d['i'],d['group']);sorted_=f.op('bool.or',first,f.cmp('ge',key,d['previous']),t='bool')
ok=f.both(sorted_,f.cmp('le',key,f.get(d['s'],d['plan'],24)),f.cmp('gt',value,zero),f.cmp('le',value,d['n']))
f.branch(ok,'count',[d[k]for k in keys[:7]]+[key,group],'no')
d=f.block('count',keys);at=f.add(d['countp'],f.mul(d['group'],f.c(2)));old=f.call('typed_load',d['s'],at,f.c(2));new=f.call('rankn_as_strided_vjp_overlap_add',old,d['one'],d['dtype']);stored=f.call('typed_store',d['s'],at,f.c(2),new);zero=f.c(0)
ok=f.both(f.cmp('eq',stored,f.c(1)),f.cmp('eq',f.get(d['s'],zero),zero));f.branch(ok,'loop',[d[k]for k in keys[:6]]+[f.add(d['i'],f.c(1)),d['previous'],d['group']],'no');f.yes();f.no();emit(f)
helpers['leafov1_build']=derived('leafmap2912_build','leafov1_build',[
 ('{"function":"leafmap2912_domain"}','{"function":"leafov1_domain"}',2),
 ('v45:u64 = const() {"value":16}','v45:u64 = const() {"value":20}',1),
 ('v64:u64 = const() {"value":69}','v64:u64 = const() {"value":70}',1),
 ('v69:u64 = const() {"value":0}','v69:u64 = call(header_s,header_base) {"function":"tensor_dtype"}',1),
 ('{"function":"leafmap2912_unique"}','{"function":"leafov1_initialize"}',1)])
f=F('leaflayout2849_plan',['s','base','output']);old=f.call(alias('leaflayout2849_geometry'),'s','base');f.branch(f.cmp('eq',old,f.c(1)),'old',['s','base','output'],'extra',['s','base','output'])
for label,fn in [('old',alias(f.name)),('extra','leafov1_build')]:
 d=f.block(label,['s','base','output']);f.ret(f.call(fn,*d.values()))
changes[f.name]=f.finish()
