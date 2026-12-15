function geometryPart1(W){
 const {H,U,block,vals}=W,ns="rankn_diagonal_backward60005_",out={};
 {
  const spec=U("index","axis1","axis2"),h=new H(ns+"project_axis",spec);let x=block(h,"start",spec);
  const ordered=h.cmp("lt",x.axis1,x.axis2),lo=h.sel(ordered,x.axis1,x.axis2),hi=h.sel(ordered,x.axis2,x.axis1);
  const j=h.add(x.index,h.sel(h.cmp("ge",x.index,lo),h.u(1),h.u(0)));
  h.ret(h.add(j,h.sel(h.cmp("ge",j,hi),h.u(1),h.u(0))));out[h.name]=h.finish();
 }
 {
  const spec=U("size1","size2","offset"),h=new H(ns+"diagonal_length",spec);let x=block(h,"start",spec);
  h.branch(h.cmp("le",x.offset,h.u(9223372036854775807n)),"positive",vals(x),"negative",vals(x));
  x=block(h,"positive",spec);
  h.branch(h.cmp("lt",x.offset,x.size2),"positive_length",vals(x),"empty",[]);
  x=block(h,"positive_length",spec);const r=h.sub(x.size2,x.offset);h.ret(h.sel(h.cmp("lt",x.size1,r),x.size1,r));
  x=block(h,"negative",spec);const magnitude=h.sub(h.u(0),x.offset);
  h.branch(h.cmp("lt",magnitude,x.size1),"negative_length",[x.size1,x.size2,magnitude],"empty",[]);
  x=block(h,"negative_length",U("size1","size2","magnitude"));const l=h.sub(x.size1,x.magnitude);h.ret(h.sel(h.cmp("lt",l,x.size2),l,x.size2));
  block(h,"empty",[]);h.ret(h.u(0));out[h.name]=h.finish();
 }
 {
  const spec=[["s","mutbuf"],...U("shape","rank","axis1","axis2","length","index")],h=new H(ns+"target_size",spec);let x=block(h,"start",spec);
  h.branch(h.cmp("eq",x.index,h.sub(x.rank,h.u(2))),"last",[x.length],"other",vals(x));
  x=block(h,"last",U("length"));h.ret(x.length);
  x=block(h,"other",spec);const i=h.call(ns+"project_axis",x.index,x.axis1,x.axis2);
  h.ret(h.call("getw",x.s,h.add(x.shape,h.mul(i,h.u(8)))));out[h.name]=h.finish();
 }
 {
  const spec=[["r","readbuf"],["s","mutbuf"],...U("grad","rank","shape","axis1","axis2","length")],h=new H(ns+"broadcast",spec);
  let x=block(h,"start",spec);const gr=h.call("getw",x.s,h.call("dptr",x.s,x.grad)),gs=h.call("rankn_shape_base",x.s,x.grad),tr=h.sub(x.rank,h.u(1)),last=h.sub(x.rank,h.u(2));
  const loopSpec=[["r","readbuf"],["s","mutbuf"],...U("shape","gshape","axis1","axis2","length","last","remaining","gremaining")];
  h.branch(h.cmp("le",gr,tr),"loop",[x.r,x.s,x.shape,gs,x.axis1,x.axis2,x.length,last,tr,gr],"unsupported",[x.s]);
  x=block(h,"loop",loopSpec);h.branch(h.cmp("gt",x.gremaining,h.u(0)),"sizes",vals(x),"done",[]);
  x=block(h,"sizes",loopSpec);const index=h.sub(x.remaining,h.u(1)),gi=h.sub(x.gremaining,h.u(1));
  const matchSpec=[["r","readbuf"],["s","mutbuf"],...U("shape","gshape","axis1","axis2","length","last","remaining","gremaining","size")];
  h.branch(h.cmp("eq",index,x.last),"match",[x.r,x.s,x.shape,x.gshape,x.axis1,x.axis2,x.length,x.last,index,gi,x.length],"other",[x.r,x.s,x.shape,x.gshape,x.axis1,x.axis2,x.length,x.last,index,gi]);
  x=block(h,"other",loopSpec);const axis=h.call(ns+"project_axis",x.remaining,x.axis1,x.axis2),size=h.call("getr",x.r,h.add(x.shape,h.mul(axis,h.u(8))));
  h.jump("match",[...vals(x),size]);
  x=block(h,"match",matchSpec);const got=h.call("getw",x.s,h.add(x.gshape,h.mul(x.gremaining,h.u(8))));
  h.branch(h.or(h.cmp("eq",got,h.u(1)),h.cmp("eq",got,x.size)),"loop",[x.r,x.s,x.shape,x.gshape,x.axis1,x.axis2,x.length,x.last,x.remaining,x.gremaining],"unsupported",[x.s]);
  block(h,"done",[]);h.ret(h.u(1));x=block(h,"unsupported",[["s","mutbuf"]]);h.ret(h.call("terror",x.s,h.u(7)));out[h.name]=h.finish();
 }
 return out;
}
