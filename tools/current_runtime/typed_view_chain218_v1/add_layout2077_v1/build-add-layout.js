"use strict";
// Exact finite equal-shape rank-5..64 TensorIterator output-layout subset.
// Source: locked d0f2af8 TensorIterator.cpp reorder_dimensions/fast_set_up;
// c10/core/Contiguity.h. Both operands have the same Half/BFloat16 width.
module.exports = function buildAddLayout(core,parentBodies) {
  const r=core(parentBodies), H=r.H, U=(n,t="u64")=>[n,t];
  const names=["tad218_add_layout_compare","tad218_add_output"];
  const checked=(name,args,fn,bad="zero")=>{const h=new H(name,args);fn(h);h.finish(bad);};
  const requireOp=(h,c)=>h.guard(c,Object.keys(h.env),"bad",[h.env.s]);
  const at=(h,base,index)=>h.bin("int.add.wrap",base,h.bin("int.mul.wrap",index,h.c(8)));
  const read=(h,base,index)=>h.call("getw",h.env.s,at(h,base,index));
  const write=(h,base,index,value)=>h.call("putw",h.env.s,at(h,base,index),value);
  // 0=ambiguous, 1=swap (greater), 2=stop insertion (strictly smaller).
  // Equal nonzero strides only break a tie when size[dim0]>size[dim1].
  // A zero stride skips this operand entirely; left has first precedence.
  checked(names[0],[U("s","mutbuf"),U("shape"),U("left"),U("right"),U("dim0"),U("dim1")],h=>{
    const args=[U("s","mutbuf"),U("shape"),U("left"),U("right"),U("dim0"),U("dim1")];
    h.jump("left",Object.values(h.env));
    for(const side of ["left","right"]){
      const next=side==="left"?"right":"ambiguous";
      h.block(side,args);
      h.bind("stride0",read(h,h.env[side],h.env.dim0));
      h.bind("stride1",read(h,h.env[side],h.env.dim1));
      const none=h.or(h.cmp("eq",h.env.stride0,h.c(0)),h.cmp("eq",h.env.stride1,h.c(0)));
      h.branch(none,next,next==="right"?args.map(([n])=>h.env[n]):[],side+"_nonzero",Object.values(h.env));
      h.block(side+"_nonzero",[...args,U("stride0"),U("stride1")]);
      h.branch(h.cmp("lt",h.env.stride0,h.env.stride1),"less",[],side+"_not_less",Object.values(h.env));
      h.block(side+"_not_less",[...args,U("stride0"),U("stride1")]);
      h.branch(h.cmp("gt",h.env.stride0,h.env.stride1),"greater",[],side+"_equal",args.map(([n])=>h.env[n]));
      h.block(side+"_equal",args);
      const size0=read(h,h.env.shape,h.env.dim0),size1=read(h,h.env.shape,h.env.dim1);
      h.branch(h.cmp("gt",size0,size1),"greater",[],next,next==="right"?args.map(([n])=>h.env[n]):[]);
    }
    h.block("less",[]);h.ret(h.c(2));
    h.block("greater",[]);h.ret(h.c(1));
    h.block("ambiguous",[]);h.ret(h.c(0));
  },"none");
  checked(names[1],[U("s","mutbuf"),U("left"),U("right")],h=>{
    h.bind("output",h.call("tad218_output",h.env.s,h.env.left));
    requireOp(h,h.cmp("ne",h.env.output,h.c(0)));
    h.branch(h.cmp("eq",h.word(h.env.left,8),h.c(0)),"done",[h.env.output],"nonempty",Object.values(h.env));
    const basic=[U("s","mutbuf"),U("left"),U("right"),U("output")];
    h.block("nonempty",basic);
    const lc=h.call("u1555_rankn_typed_view_vjp_base_contiguous",h.env.s,h.env.left);
    const rc=h.call("u1555_rankn_typed_view_vjp_base_contiguous",h.env.s,h.env.right);
    h.branch(h.and(h.cmp("eq",lc,h.c(1)),h.cmp("eq",rc,h.c(1))),"done",[h.env.output],"prepare",Object.values(h.env));
    h.block("prepare",basic);
    h.bind("rank",h.word(h.env.left,0));
    requireOp(h,h.and(h.cmp("ge",h.env.rank,h.c(5)),h.cmp("le",h.env.rank,h.c(64))));
    h.bind("shape",h.call("rankn_shape_base",h.env.s,h.env.left));
    h.bind("ls",h.call("rankn_stride_base",h.env.s,h.env.left));
    h.bind("rs",h.call("rankn_stride_base",h.env.s,h.env.right));
    h.bind("os",h.call("rankn_stride_base",h.env.s,h.env.output));
    const common=[...basic,U("rank"),U("shape"),U("ls"),U("rs"),U("os")];
    const ld=h.call("rankn_i64_default_dense",h.env.s,h.env.left);
    const rd=h.call("rankn_i64_default_dense",h.env.s,h.env.right);
    h.branch(h.and(h.cmp("eq",ld,h.c(1)),h.cmp("eq",rd,h.c(1))),"same",[...Object.values(h.env),h.c(0)],"init",[...Object.values(h.env),h.c(0)]);
    h.block("same",[...common,U("i")]);
    h.branch(h.cmp("lt",h.env.i,h.env.rank),"same_axis",Object.values(h.env),"copy",common.map(([n])=>h.env[n]));
    h.block("same_axis",[...common,U("i")]);
    const a=read(h,h.env.ls,h.env.i),b=read(h,h.env.rs,h.env.i);
    h.branch(h.cmp("eq",a,b),"same",[...common.map(([n])=>h.env[n]),h.bin("int.add.wrap",h.env.i,h.c(1))],"init",[...common.map(([n])=>h.env[n]),h.c(0)]);
    h.block("copy",common);
    const copied=h.call("u1524_rankn_copy_within_owner",h.env.s,h.env.rs,h.env.os,h.bin("int.mul.wrap",h.env.rank,h.c(8)));
    requireOp(h,h.cmp("eq",copied,h.c(1)));
    h.jump("done",[h.env.output]);
    // The new output's own stride vector is the bounded permutation workspace.
    // No input field, Owner table, or pre-existing tensor is used as scratch.
    h.block("init",[...common,U("i")]);
    h.branch(h.cmp("lt",h.env.i,h.env.rank),"init_axis",Object.values(h.env),"sort",[...common.map(([n])=>h.env[n]),h.c(1)]);
    h.block("init_axis",[...common,U("i")]);
    write(h,h.env.os,h.env.i,h.bin("int.sub.wrap",h.bin("int.sub.wrap",h.env.rank,h.c(1)),h.env.i));
    h.jump("init",[...common.map(([n])=>h.env[n]),h.bin("int.add.wrap",h.env.i,h.c(1))]);
    h.block("sort",[...common,U("i")]);
    h.branch(h.cmp("lt",h.env.i,h.env.rank),"insert",[...Object.values(h.env),h.env.i,h.env.i],"encode",[h.env.s,h.env.output,h.env.rank,h.env.shape,h.env.os,h.c(0),h.c(1)]);
    const insertion=[...common,U("i"),U("before"),U("position")];
    h.block("insert",insertion);
    h.branch(h.cmp("gt",h.env.before,h.c(0)),"compare",Object.values(h.env),"next",[...common.map(([n])=>h.env[n]),h.env.i]);
    h.block("compare",insertion);
    h.bind("prior",h.bin("int.sub.wrap",h.env.before,h.c(1)));
    h.bind("dim0",read(h,h.env.os,h.env.prior));
    h.bind("dim1",read(h,h.env.os,h.env.position));
    const order=h.call(names[0],h.env.s,h.env.shape,h.env.ls,h.env.rs,h.env.dim0,h.env.dim1);
    h.branch(h.cmp("eq",order,h.c(1)),"swap",Object.values(h.env),"not_greater",[...insertion.map(([n])=>h.env[n]),h.env.prior,order]);
    h.block("swap",[...insertion,U("prior"),U("dim0"),U("dim1")]);
    write(h,h.env.os,h.env.prior,h.env.dim1);
    write(h,h.env.os,h.env.position,h.env.dim0);
    h.jump("insert",[...common.map(([n])=>h.env[n]),h.env.i,h.env.prior,h.env.prior]);
    h.block("not_greater",[...insertion,U("prior"),U("order")]);
    h.branch(h.cmp("eq",h.env.order,h.c(2)),"next",[...common.map(([n])=>h.env[n]),h.env.i],"insert",[...common.map(([n])=>h.env[n]),h.env.i,h.env.prior,h.env.position]);
    h.block("next",[...common,U("i")]);
    h.jump("sort",[...common.map(([n])=>h.env[n]),h.bin("int.add.wrap",h.env.i,h.c(1))]);
    // Keep each sorted axis in the low 6 bits while placing final stride*64
    // in the destination word. shape_budget bounds stride<=262144, so the
    // encoded word is <=16777279 and cannot overflow uint64. Each axis is
    // visited once; high-bit writes cannot destroy any unread permutation.
    const encoded=[U("s","mutbuf"),U("output"),U("rank"),U("shape"),U("os"),U("i"),U("step")];
    h.block("encode",encoded);
    h.branch(h.cmp("lt",h.env.i,h.env.rank),"encode_axis",Object.values(h.env),"decode",[h.env.s,h.env.output,h.env.rank,h.env.os,h.c(0)]);
    h.block("encode_axis",encoded);
    const axis=h.bin("bit.and",read(h,h.env.os,h.env.i),h.c(63));
    const low=h.bin("bit.and",read(h,h.env.os,axis),h.c(63));
    const word=h.bin("bit.or",low,h.bin("int.mul.wrap",h.env.step,h.c(64)));
    write(h,h.env.os,axis,word);
    const extent=read(h,h.env.shape,axis);
    h.jump("encode",[h.env.s,h.env.output,h.env.rank,h.env.shape,h.env.os,h.bin("int.add.wrap",h.env.i,h.c(1)),h.bin("int.mul.wrap",h.env.step,extent)]);
    const decoded=[U("s","mutbuf"),U("output"),U("rank"),U("os"),U("i")];
    h.block("decode",decoded);
    h.branch(h.cmp("lt",h.env.i,h.env.rank),"decode_axis",Object.values(h.env),"done",[h.env.output]);
    h.block("decode_axis",decoded);
    write(h,h.env.os,h.env.i,h.bin("int.div.checked",read(h,h.env.os,h.env.i),h.c(64)));
    h.jump("decode",[h.env.s,h.env.output,h.env.rank,h.env.os,h.bin("int.add.wrap",h.env.i,h.c(1))]);
    h.block("done",[U("output")]);h.ret(h.env.output);
  },"terror");
  const before=parentBodies.tad218_create_add;
  const old='  v30:u64 = call(g9_s,g9_left) {"function":"tad218_output"}\n';
  const after='  v30:u64 = call(g9_s,g9_left,g9_right) {"function":"tad218_add_output"}\n';
  if(before.split(old).length!==2)throw Error("exact parent Add allocator call absent or duplicated");
  return {added:Object.fromEntries(names.map(n=>[n,r.bodies[n]])),changed:{tad218_create_add:before.replace(old,after)},edits:[{name:"tad218_create_add",old,new:after}]};
};
