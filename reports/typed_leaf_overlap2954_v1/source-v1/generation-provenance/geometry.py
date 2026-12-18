helpers['leafov1_domain']=derived('leafmap2912_domain','leafov1_domain', [('v66:bool = compare.gt(active_stride,v65)','v66:bool = compare.ge(active_stride,v65)',1)])
f=F('leaflayout2849_geometry',['s','node']);v=f.call(alias(f.name),'s','node');f.branch(f.cmp('eq',v,f.c(1)),'yes',(),'extra',['s','node'])
d=f.block('extra',['s','node']);v=f.call('leafov1_domain',d['s'],d['node']);f.ret(f.op('select',f.cmp('gt',v,f.c(0)),f.c(1),f.c(0)));f.yes();changes[f.name]=f.finish()
changes['leaflayout2849_dense']=derived('leaflayout2849_dense','leaflayout2849_dense',[('{"function":"leaflayout2849_geometry"}','{"function":"leafov1_old_leaflayout2849_geometry"}',1)])
helpers['leafov1_admit']=derived('leaflayout2849_admit','leafov1_admit',[('  av116:bool = compare.ge(av114,av113)','  overlap_span:u64 = call(av109,av111) {"function":"leafov1_domain"}\n  overlap_zero:u64 = const() {"value":0}\n  av116:bool = compare.gt(overlap_span,overlap_zero)',1)])
f=F('leaflayout2849_admit',['s','view','base','seed']);v=f.call(alias('leaflayout2849_geometry'),'s','base');f.branch(f.cmp('eq',v,f.c(1)),'old',['s','view','base','seed'],'extra',['s','view','base','seed'])
for label,fn in [('old',alias(f.name)),('extra','leafov1_admit')]:
 d=f.block(label,['s','view','base','seed']);f.ret(f.call(fn,*d.values()))
changes[f.name]=f.finish()
