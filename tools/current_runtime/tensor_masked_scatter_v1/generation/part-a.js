function(Fn) {
 const M="mutbuf",U="u64",out={};
 {
  const f=new Fn("rankn_masked_scatter_count",[["s",M],["ctx",U]]);let a=f.a;
  const rank=f.get(a.s,a.ctx,48),shape=f.at(a.ctx,256),total=f.get(a.s,a.ctx,40);
  const mr=f.get(a.s,a.ctx,104),ms=f.get(a.s,a.ctx,112),mt=f.get(a.s,a.ctx,120),md=f.get(a.s,a.ctx,128),ma=f.get(a.s,a.ctx,136),z=f.c(0);
  const lp=[["s",M],["rank",U],["shape",U],["mrank",U],["mshape",U],["mstride",U],["mdata",U],["available",U],["total",U],["index",U],["selected",U]],av=x=>lp.map(([n])=>x[n]);
  f.jump("loop",[a.s,rank,shape,mr,ms,mt,md,ma,total,z,z]);
  a=f.block("loop",lp);f.branch(f.cmp("lt",a.index,a.total),"offset",av(a),"done",[a.selected]);
  a=f.block("offset",lp);const off=f.call("rankn_checked_broadcast_offset",[a.s,a.rank,a.shape,a.mrank,a.mshape,a.mstride,a.index,a.available]);
  f.branch(f.cmp("ne",off,f.c(0)),"mask",[...av(a),off],"corrupt",[a.s]);
  a=f.block("mask",[...lp,["encoded",U]]);const one=f.c(1),raw=f.call("typed_load",[a.s,f.add(a.mdata,f.sub(a.encoded,one)),one]);
  const selected=f.add(a.selected,f.sel(f.cmp("ne",raw,f.c(0)),one,f.c(0))),index=f.add(a.index,one);
  f.branch(f.cmp("le",selected,a.total),"loop",[a.s,a.rank,a.shape,a.mrank,a.mshape,a.mstride,a.mdata,a.available,a.total,index,selected],"corrupt",[a.s]);
  a=f.block("done",[["selected",U]]);f.ret(f.add(a.selected,f.c(1)));f.err("corrupt",9);out[f.name]=f.finish();
 }
 {
  const f=new Fn("rankn_masked_scatter_output",[["s",M],["ctx",U]]);let a=f.a,rank=f.get(a.s,a.ctx,48),len=f.mul(rank,f.c(16)),bytes=f.add(f.c(64),len),geo=f.call("alloc",[a.s,bytes]),z=f.c(0);
  f.branch(f.cmp("eq",f.get(a.s,z),z),"copy",[a.s,a.ctx,geo,rank,len],"zero",[]);
  a=f.block("copy",[["s",M],["ctx",U],["geo",U],["rank",U],["bytes",U]]);
  const hold=f.get(a.s,f.c(80)),copy=f.call("rankn_copy_within_owner",[a.s,f.at(a.ctx,256),f.at(a.geo,64),a.bytes]);
  f.branch(f.cmp("eq",copy,f.c(1)),"make",[a.s,a.ctx,a.geo,a.rank,hold],"corrupt",[a.s]);
  a=f.block("make",[["s",M],["ctx",U],["geo",U],["rank",U],["hold",U]]);
  const dtype=f.get(a.s,a.ctx,8),count=f.get(a.s,a.ctx,40),zero=f.c(0);
  f.ret(f.call("rankn_make_descriptor",[a.s,dtype,a.rank,count,count,zero,a.geo,a.hold,zero]));f.err("corrupt",9);f.zero();out[f.name]=f.finish();
 }
 {
  const f=new Fn("rankn_masked_scatter_output_valid",[["s",M],["ctx",U],["node",U]]);let a=f.a,valid=f.call("rankn_descriptor_valid",[a.s,a.node]);
  f.branch(f.cmp("eq",valid,f.c(1)),"metadata",[a.s,a.ctx,a.node],"corrupt",[a.s]);
  a=f.block("metadata",[["s",M],["ctx",U],["node",U]]);
  const p=f.call("dptr",[a.s,a.node]),rank=f.get(a.s,p),count=f.get(a.s,p,8),dtype=f.get(a.s,p,576),offset=f.get(a.s,p,232);
  const xr=f.get(a.s,a.ctx,48),xc=f.get(a.s,a.ctx,40),xd=f.get(a.s,a.ctx,8),ad=f.bor(f.get(a.s,p,24),f.get(a.s,p,32)),view=f.get(a.s,p,408),z=f.c(0);
  let ok=f.and(f.cmp("eq",rank,xr),f.cmp("eq",count,xc));
  for(const q of [f.cmp("eq",dtype,xd),f.cmp("eq",offset,z),f.cmp("eq",ad,z),f.cmp("eq",view,z)])ok=f.and(ok,q);
  const sh=f.call("rankn_shape_base",[a.s,a.node]),st=f.call("rankn_stride_base",[a.s,a.node]),es=f.at(a.ctx,256),et=f.add(es,f.mul(rank,f.c(8)));
  f.branch(ok,"axis",[a.s,a.ctx,a.node,p,rank,sh,st,es,et,z],"corrupt",[a.s]);
  const lp=[["s",M],["ctx",U],["node",U],["p",U],["rank",U],["shape",U],["stride",U],["expected_shape",U],["expected_stride",U],["axis",U]],av=x=>lp.map(([n])=>x[n]);
  a=f.block("axis",lp);f.branch(f.cmp("lt",a.axis,a.rank),"dimension",av(a),"ownership",[a.s,a.ctx,a.node,a.p]);
  a=f.block("dimension",lp);const rel=f.mul(a.axis,f.c(8)),size=f.get(a.s,f.add(a.shape,rel)),stride=f.get(a.s,f.add(a.stride,rel)),xs=f.get(a.s,f.add(a.expected_shape,rel)),xt=f.get(a.s,f.add(a.expected_stride,rel)),eq=f.and(f.cmp("eq",size,xs),f.cmp("eq",stride,xt)),next=f.add(a.axis,f.c(1));
  f.branch(eq,"axis",[a.s,a.ctx,a.node,a.p,a.rank,a.shape,a.stride,a.expected_shape,a.expected_stride,next],"corrupt",[a.s]);
  a=f.block("ownership",[["s",M],["ctx",U],["node",U],["p",U]]);
  const storage=f.get(a.s,a.p,216),version=f.get(a.s,a.p,224);let fresh=null;
  for(const field of [24,32,168]){const input=f.get(a.s,a.ctx,field),ip=f.call("dptr",[a.s,input]),pair=f.and(f.cmp("ne",storage,f.get(a.s,ip,216)),f.cmp("ne",version,f.get(a.s,ip,224)));fresh=fresh?f.and(fresh,pair):pair;}
  const sr=f.call("so_storage_live",[a.s,storage]),vr=f.call("so_version_live",[a.s,version]),nz=f.c(0);fresh=f.and(fresh,f.and(f.cmp("ne",sr,nz),f.cmp("ne",vr,nz)));
  f.branch(fresh,"capacity",[a.s,a.ctx,a.node,a.p,sr,vr],"corrupt",[a.s]);
  a=f.block("capacity",[["s",M],["ctx",U],["node",U],["p",U],["sr",U],["vr",U]]);
  const length=f.call("so_uget",[a.s,f.at(a.sr,24)]),current=f.call("so_uget",[a.s,f.at(a.vr,16)]),expected=f.mul(f.get(a.s,a.ctx,40),f.get(a.s,a.ctx,16)),capok=f.and(f.cmp("eq",length,expected),f.cmp("eq",current,f.c(0)));
  f.branch(capok,"cache",[a.s,a.ctx,a.node,a.p,length],"corrupt",[a.s]);
  a=f.block("cache",[["s",M],["ctx",U],["node",U],["p",U],["bytes",U]]);
  f.put(a.s,a.ctx,144,a.node);f.put(a.s,a.ctx,152,f.get(a.s,a.p,16));f.put(a.s,a.ctx,160,a.bytes);f.ret(f.c(1));f.err("corrupt",9);out[f.name]=f.finish();
 }
 return out;
}
