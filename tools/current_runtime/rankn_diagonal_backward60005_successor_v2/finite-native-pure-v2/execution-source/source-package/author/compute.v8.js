function computePart(W){
 const {H,U,block,vals}=W,ns="rankn_diagonal_backward60005_",out={};
 {
  const spec=[["s","mutbuf"],...U("grad","out","axis1","axis2","offset","length","logical","available")],h=new H(ns+"scatter_element",spec);let x=block(h,"start",spec);
  const source1=h.call(ns+"grad_offset",x.s,x.grad,x.out,x.axis1,x.axis2,x.length,x.logical,x.available);
  h.branch(h.cmp("ne",source1,h.u(0)),"destination",[x.s,x.grad,x.out,x.axis1,x.axis2,x.offset,x.length,x.logical,source1],"corrupt",[x.s]);
  x=block(h,"destination",[["s","mutbuf"],...U("grad","out","axis1","axis2","offset","length","logical","source1")]);
  const dest1=h.call(ns+"destination_offset",x.s,x.out,x.axis1,x.axis2,x.offset,x.length,x.logical);
  h.branch(h.cmp("ne",dest1,h.u(0)),"store",[x.s,x.grad,x.out,x.source1,h.sub(dest1,h.u(1))],"corrupt",[x.s]);
  x=block(h,"store",[["s","mutbuf"],...U("grad","out","source1","dest")]);
  const gp=h.call("dptr",x.s,x.grad),op=h.call("dptr",x.s,x.out),dtype=h.call("tensor_dtype",x.s,x.grad),width=h.call("dtype_width",dtype);
  const sourceBase=h.call("getw",x.s,h.add(gp,h.u(16))),destBase=h.call("getw",x.s,h.add(op,h.u(16)));
  const source=h.add(sourceBase,h.mul(h.sub(x.source1,h.u(1)),width)),dest=h.add(destBase,h.mul(x.dest,width)),value=h.call("typed_load",x.s,source,width);
  const truth=h.sel(h.cmp("ne",value,h.u(0)),h.u(1),h.u(0)),exact=h.sel(h.cmp("eq",dtype,h.u(1)),truth,value),stored=h.call("typed_store",x.s,dest,width,exact);
  h.branch(h.cmp("ne",stored,h.u(0)),"done",[],"corrupt",[x.s]);block(h,"done",[]);h.ret(h.u(1));
  x=block(h,"corrupt",[["s","mutbuf"]]);h.ret(h.call("terror",x.s,h.u(9)));out[h.name]=h.finish();
 }
 {
  const spec=[["s","mutbuf"],...U("grad","out","axis1","axis2","offset","length")],h=new H(ns+"fill",spec);let x=block(h,"start",spec);
  const ptr=h.call("dptr",x.s,x.out),count=h.call("getw",x.s,h.add(ptr,h.u(8)));
  h.branch(h.cmp("eq",count,h.u(0)),"done",[],"zero",[...vals(x),count]);
  const countSpec=[...spec,...U("count")];x=block(h,"zero",countSpec);
  const p=h.call("dptr",x.s,x.out),dt=h.call("tensor_dtype",x.s,x.out),width=h.call("dtype_width",dt),base=h.call("getw",x.s,h.add(p,h.u(16)));
  h.call("memory_fill",x.s,base,h.mul(x.count,width),h.u(0));
  h.branch(h.cmp("eq",x.length,h.u(0)),"done",[],"iterations",vals(x));
  x=block(h,"iterations",countSpec);const shape=h.call("rankn_shape_base",x.s,x.out),sa=h.call("getw",x.s,h.add(shape,h.mul(x.axis1,h.u(8)))),sb=h.call("getw",x.s,h.add(shape,h.mul(x.axis2,h.u(8))));
  const iterations=h.mul(h.div(h.div(x.count,sa),sb),x.length),available=h.call("rankn_clone_common_available",x.s,x.grad);
  const loopSpec=[...spec,...U("iterations","available","logical")];
  h.branch(h.cmp("ne",available,h.u(0)),"loop",[x.s,x.grad,x.out,x.axis1,x.axis2,x.offset,x.length,iterations,available,h.u(0)],"corrupt",[x.s]);
  x=block(h,"loop",loopSpec);h.branch(h.cmp("lt",x.logical,x.iterations),"copy",vals(x),"done",[]);
  x=block(h,"copy",loopSpec);const ok=h.call(ns+"scatter_element",x.s,x.grad,x.out,x.axis1,x.axis2,x.offset,x.length,x.logical,x.available);
  h.branch(h.cmp("eq",ok,h.u(1)),"loop",[x.s,x.grad,x.out,x.axis1,x.axis2,x.offset,x.length,x.iterations,x.available,h.add(x.logical,h.u(1))],"failed",[]);
  block(h,"done",[]);h.ret(h.u(1));x=block(h,"corrupt",[["s","mutbuf"]]);h.ret(h.call("terror",x.s,h.u(9)));block(h,"failed",[]);h.ret(h.u(0));out[h.name]=h.finish();
 }
 return out;
}
