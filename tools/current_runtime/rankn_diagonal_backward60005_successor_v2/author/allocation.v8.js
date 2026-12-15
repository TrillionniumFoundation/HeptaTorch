function allocationPart(W){
 const {H,U,block,vals}=W,ns="rankn_diagonal_backward60005_",out={};
 {
  const spec=[["r","readbuf"],["s","mutbuf"],...U("grad","rank","shape","axis1","axis2","offset","length","count")],h=new H(ns+"make",spec);let x=block(h,"start",spec);
  const geometry=h.call("alloc",x.s,h.add(h.u(64),h.mul(x.rank,h.u(16)))),hold=h.call("getw",x.s,h.u(80)),error=h.call("getw",x.s,h.u(0));
  const shapeSpec=[...spec,...U("geometry","hold")];
  h.branch(h.cmp("eq",error,h.u(0)),"shape",[...vals(x),geometry,hold],"failed",[]);
  x=block(h,"shape",shapeSpec);const sh=h.add(x.geometry,h.u(64));h.call(ns+"copy_shape",x.r,x.s,x.rank,x.shape,sh);
  const strides=h.add(sh,h.mul(x.rank,h.u(8))),ok=h.call("rankn_i64_binary_strides",x.s,x.rank,sh,strides);
  const strideSpec=[["s","mutbuf"],...U("grad","rank","axis1","axis2","offset","length","count","geometry","hold","strides")];
  h.branch(h.cmp("eq",ok,h.u(1)),"stride_bound",[x.s,x.grad,x.rank,x.axis1,x.axis2,x.offset,x.length,x.count,x.geometry,x.hold,strides],"failed",[]);
  x=block(h,"stride_bound",strideSpec);const sa=h.call("getw",x.s,h.add(x.strides,h.mul(x.axis1,h.u(8)))),sb=h.call("getw",x.s,h.add(x.strides,h.mul(x.axis2,h.u(8)))),maximum=h.u(9223372036854775807n);
  const descSpec=[["s","mutbuf"],...U("grad","rank","axis1","axis2","offset","length","count","geometry","hold")];
  h.branch(h.and(h.cmp("le",sb,maximum),h.cmp("le",sa,h.sub(maximum,sb))),"descriptor",[x.s,x.grad,x.rank,x.axis1,x.axis2,x.offset,x.length,x.count,x.geometry,x.hold],"unsupported",[x.s]);
  x=block(h,"descriptor",descSpec);const dtype=h.call("tensor_dtype",x.s,x.grad),zero=h.u(0),result=h.call("rankn_make_descriptor",x.s,dtype,x.rank,x.count,x.count,zero,x.geometry,x.hold,zero);
  h.branch(h.cmp("ne",result,zero),"fill",[x.s,x.grad,result,x.axis1,x.axis2,x.offset,x.length],"failed",[]);
  x=block(h,"fill",[["s","mutbuf"],...U("grad","out","axis1","axis2","offset","length")]);const filled=h.call(ns+"fill",...vals(x));
  h.branch(h.cmp("eq",filled,h.u(1)),"validate",[x.s,x.out],"failed",[]);
  x=block(h,"validate",[["s","mutbuf"],...U("out")]);const valid=h.call("rankn_descriptor_valid",x.s,x.out);
  h.branch(h.cmp("eq",valid,h.u(1)),"done",[x.out],"corrupt",[x.s]);
  x=block(h,"done",U("out"));h.ret(x.out);x=block(h,"corrupt",[["s","mutbuf"]]);h.ret(h.call("terror",x.s,h.u(9)));x=block(h,"unsupported",[["s","mutbuf"]]);h.ret(h.call("terror",x.s,h.u(7)));block(h,"failed",[]);h.ret(h.u(0));out[h.name]=h.finish();
 }
 {
  const spec=[["r","readbuf"],["s","mutbuf"],...U("grad","rank","payload","reserved")],h=new H(ns+"tensor",spec);let x=block(h,"start",spec);
  const admitted=h.call("rankn_views_admit",x.s,x.grad);
  h.branch(h.cmp("eq",admitted,h.u(1)),"shape",vals(x),"failed",[]);
  x=block(h,"shape",spec);const shape=h.add(x.payload,h.u(24)),encoded=h.call(ns+"wire_count",x.r,x.s,x.rank,shape);
  const dimSpec=[["r","readbuf"],["s","mutbuf"],...U("grad","rank","payload","shape","encoded")];
  h.branch(h.cmp("ne",encoded,h.u(0)),"rank",[x.r,x.s,x.grad,x.rank,x.payload,shape,encoded],"failed",[]);
  x=block(h,"rank",dimSpec);h.branch(h.cmp("ge",x.rank,h.u(2)),"dimension1",vals(x),"index_error",[x.s]);
  x=block(h,"dimension1",dimSpec);const d1=h.call("getr",x.r,h.add(x.payload,h.u(8))),a1=h.call("rankn_i64_dim_normalize",x.s,x.rank,d1);
  const dim2Spec=[...dimSpec,...U("axis1")];
  h.branch(h.cmp("ne",a1,h.u(0)),"dimension2",[...vals(x),h.sub(a1,h.u(1))],"failed",[]);
  x=block(h,"dimension2",dim2Spec);const d2=h.call("getr",x.r,h.add(x.payload,h.u(16))),a2=h.call("rankn_i64_dim_normalize",x.s,x.rank,d2);
  const distinctSpec=[...dim2Spec,...U("axis2")];
  h.branch(h.cmp("ne",a2,h.u(0)),"distinct",[...vals(x),h.sub(a2,h.u(1))],"failed",[]);
  x=block(h,"distinct",distinctSpec);h.branch(h.cmp("ne",x.axis1,x.axis2),"geometry",vals(x),"unsupported",[x.s]);
  x=block(h,"geometry",distinctSpec);
  const sa=h.call("getr",x.r,h.add(x.shape,h.mul(x.axis1,h.u(8)))),sb=h.call("getr",x.r,h.add(x.shape,h.mul(x.axis2,h.u(8)))),offset=h.call("getr",x.r,x.payload),length=h.call(ns+"diagonal_length",sa,sb,offset);
  const broadcast=h.call(ns+"broadcast",x.r,x.s,x.grad,x.rank,x.shape,x.axis1,x.axis2,length),count=h.sub(x.encoded,h.u(1));
  const makeSpec=[["r","readbuf"],["s","mutbuf"],...U("grad","rank","shape","axis1","axis2","offset","length","count")];
  h.branch(h.cmp("eq",broadcast,h.u(1)),"make",[x.r,x.s,x.grad,x.rank,x.shape,x.axis1,x.axis2,offset,length,count],"failed",[]);
  x=block(h,"make",makeSpec);h.ret(h.call(ns+"make",...vals(x)));
  x=block(h,"index_error",[["s","mutbuf"]]);h.ret(h.call("terror",x.s,h.u(2)));x=block(h,"unsupported",[["s","mutbuf"]]);h.ret(h.call("terror",x.s,h.u(7)));block(h,"failed",[]);h.ret(h.u(0));out[h.name]=h.finish();
 }
 return out;
}
