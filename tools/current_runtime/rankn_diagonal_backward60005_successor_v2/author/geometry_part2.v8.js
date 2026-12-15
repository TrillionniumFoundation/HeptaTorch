function geometryPart2(W){
 const {H,U,block,vals}=W,ns="rankn_diagonal_backward60005_",out={};
 {
  const spec=[["s","mutbuf"],...U("grad","out","axis1","axis2","length","logical","available")],h=new H(ns+"grad_offset",spec);let x=block(h,"start",spec);
  h.branch(h.cmp("gt",x.available,h.u(0)),"metadata",vals(x),"failed",[]);
  x=block(h,"metadata",spec);const rank=h.call("getw",x.s,h.call("dptr",x.s,x.out)),gr=h.call("getw",x.s,h.call("dptr",x.s,x.grad));
  const shape=h.call("rankn_shape_base",x.s,x.out),gs=h.call("rankn_shape_base",x.s,x.grad),st=h.call("rankn_stride_base",x.s,x.grad);
  const loopSpec=[["s","mutbuf"],...U("shape","gshape","gstride","rank","axis1","axis2","length","remaining","gremaining","logical","offset","maximum")];
  h.jump("loop",[x.s,shape,gs,st,rank,x.axis1,x.axis2,x.length,h.sub(rank,h.u(1)),gr,x.logical,h.u(0),h.sub(x.available,h.u(1))]);
  x=block(h,"loop",loopSpec);h.branch(h.cmp("gt",x.remaining,h.u(0)),"dimension",vals(x),"finish",[x.logical,x.gremaining,x.offset]);
  x=block(h,"dimension",loopSpec);const index=h.sub(x.remaining,h.u(1)),size=h.call(ns+"target_size",x.s,x.shape,x.rank,x.axis1,x.axis2,x.length,index);
  const coordSpec=[...loopSpec,...U("size")];
  h.branch(h.cmp("ne",size,h.u(0)),"coordinate",[x.s,x.shape,x.gshape,x.gstride,x.rank,x.axis1,x.axis2,x.length,index,x.gremaining,x.logical,x.offset,x.maximum,size],"failed",[]);
  x=block(h,"coordinate",coordSpec);const co=h.rem(x.logical,x.size),next=h.div(x.logical,x.size);
  const inSpec=[...loopSpec,...U("coordinate","size")];
  h.branch(h.cmp("gt",x.gremaining,h.u(0)),"input",[x.s,x.shape,x.gshape,x.gstride,x.rank,x.axis1,x.axis2,x.length,x.remaining,x.gremaining,next,x.offset,x.maximum,co,x.size],"loop",[x.s,x.shape,x.gshape,x.gstride,x.rank,x.axis1,x.axis2,x.length,x.remaining,x.gremaining,next,x.offset,x.maximum]);
  x=block(h,"input",inSpec);const gi=h.sub(x.gremaining,h.u(1)),delta=h.mul(gi,h.u(8)),gn=h.call("getw",x.s,h.add(x.gshape,delta)),single=h.cmp("eq",gn,h.u(1)),valid=h.or(single,h.cmp("eq",gn,x.size)),chosen=h.sel(single,h.u(0),x.coordinate);
  const strSpec=[...loopSpec,...U("coordinate","delta")];
  h.branch(valid,"stride",[x.s,x.shape,x.gshape,x.gstride,x.rank,x.axis1,x.axis2,x.length,x.remaining,gi,x.logical,x.offset,x.maximum,chosen,delta],"failed",[]);
  x=block(h,"stride",strSpec);
  h.branch(h.cmp("eq",x.coordinate,h.u(0)),"loop",[x.s,x.shape,x.gshape,x.gstride,x.rank,x.axis1,x.axis2,x.length,x.remaining,x.gremaining,x.logical,x.offset,x.maximum],"contribute",vals(x));
  x=block(h,"contribute",strSpec);const stride=h.call("getw",x.s,h.add(x.gstride,x.delta)),limit=h.div(h.sub(x.maximum,x.offset),x.coordinate),off=h.add(x.offset,h.mul(stride,x.coordinate));
  h.branch(h.cmp("le",stride,limit),"loop",[x.s,x.shape,x.gshape,x.gstride,x.rank,x.axis1,x.axis2,x.length,x.remaining,x.gremaining,x.logical,off,x.maximum],"failed",[]);
  x=block(h,"finish",U("logical","gremaining","offset"));const left=h.op("u64","bit.or",[x.logical,x.gremaining]);h.branch(h.cmp("eq",left,h.u(0)),"done",[x.offset],"failed",[]);
  x=block(h,"done",U("offset"));h.ret(h.add(x.offset,h.u(1)));
  block(h,"failed",[]);h.ret(h.u(0));out[h.name]=h.finish();
 }
 {
  const spec=[["s","mutbuf"],...U("out","axis1","axis2","offset","length","logical")],h=new H(ns+"destination_offset",spec);let x=block(h,"start",spec);
  h.branch(h.cmp("gt",x.length,h.u(0)),"metadata",vals(x),"failed",[]);
  x=block(h,"metadata",spec);
  const ptr=h.call("dptr",x.s,x.out),rank=h.call("getw",x.s,ptr),count=h.call("getw",x.s,h.add(ptr,h.u(8))),shape=h.call("rankn_shape_base",x.s,x.out),strides=h.call("rankn_stride_base",x.s,x.out);
  const sa=h.call("getw",x.s,h.add(strides,h.mul(x.axis1,h.u(8)))),sb=h.call("getw",x.s,h.add(strides,h.mul(x.axis2,h.u(8))));
  const positive=h.cmp("le",x.offset,h.u(9223372036854775807n)),a0=h.sel(positive,h.u(0),h.sub(h.u(0),x.offset)),b0=h.sel(positive,x.offset,h.u(0)),diag=h.rem(x.logical,x.length),left=h.div(x.logical,x.length);
  const dest=h.add(h.mul(h.add(a0,diag),sa),h.mul(h.add(b0,diag),sb));
  const loopSpec=[["s","mutbuf"],...U("shape","strides","axis1","axis2","remaining","logical","dest","count")];
  h.jump("loop",[x.s,shape,strides,x.axis1,x.axis2,h.sub(rank,h.u(2)),left,dest,count]);
  x=block(h,"loop",loopSpec);h.branch(h.cmp("gt",x.remaining,h.u(0)),"dimension",vals(x),"finish",[x.logical,x.dest,x.count]);
  x=block(h,"dimension",loopSpec);const i=h.sub(x.remaining,h.u(1)),axis=h.call(ns+"project_axis",i,x.axis1,x.axis2),delta=h.mul(axis,h.u(8)),size=h.call("getw",x.s,h.add(x.shape,delta)),stride=h.call("getw",x.s,h.add(x.strides,delta));
  const coSpec=[...loopSpec,...U("size","stride")];
  h.branch(h.cmp("gt",size,h.u(0)),"coordinate",[x.s,x.shape,x.strides,x.axis1,x.axis2,i,x.logical,x.dest,x.count,size,stride],"failed",[]);
  x=block(h,"coordinate",coSpec);const coordinate=h.rem(x.logical,x.size),next=h.div(x.logical,x.size),updated=h.add(x.dest,h.mul(coordinate,x.stride));
  h.jump("loop",[x.s,x.shape,x.strides,x.axis1,x.axis2,x.remaining,next,updated,x.count]);
  x=block(h,"finish",U("logical","dest","count"));h.branch(h.and(h.cmp("eq",x.logical,h.u(0)),h.cmp("lt",x.dest,x.count)),"done",[x.dest],"failed",[]);
  x=block(h,"done",U("dest"));h.ret(h.add(x.dest,h.u(1)));block(h,"failed",[]);h.ret(h.u(0));out[h.name]=h.finish();
 }
 return out;
}
