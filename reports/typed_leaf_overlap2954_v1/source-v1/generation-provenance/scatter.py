helpers['leafov1_scatter_seed']=derived('leafdiv2934_previous_scatter','leafov1_scatter_seed',[
 ('{"function":"leaflayout2849_decode"}','{"function":"leafov1_find"}',2),
 ('v70:u64 = call(load_s,v69) {"function":"getw"}','v70:u64 = call(load_s,load_plan) {"function":"leafov1_sums"}',1)])
f=F('leaflayout2849_scatter',['s','view','base','seed','output','plan']);kind=f.get('s','plan');keys=['s','view','base','seed','output','plan'];f.branch(f.cmp('eq',kind,f.c(70)),'added',keys,'old',keys)
d=f.block('old',keys);f.ret(f.call(alias(f.name),*d.values()))
d=f.block('added',keys);result=f.call('leafov1_scatter_seed',*d.values());f.branch(f.cmp('eq',result,f.c(1)),'normalize',[d[k]for k in ['s','view','base','output','plan']],'no')
d=f.block('normalize',['s','view','base','output','plan']);f.ret(f.call('leafov1_normalize',*d.values()));f.no();changes[f.name]=f.finish()
