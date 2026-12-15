"use strict";
const {H,U}=require("./hia-emitter.js");
module.exports=function buildSaved219(parent){
 const bodies={},derivations=[];
 const S=U("s","mutbuf"),SN=[S,U("node")],SH=[S,U("handle")];
 const MAGIC=0x3139313256535448n,HEADER=160,LIMIT=1073741824;
 function make(name,args,fn,bad="zero"){const h=new H(name,args);fn(h);return bodies[name]=h.finish(bad);}
 function requireState(h,c,carry=Object.keys(h.env),bad="bad"){h.guard(c,carry,bad,[h.env.s]);}
 // Distinct from the original 128-byte Saved format at every supported rank.
 make("typed_saved219_hold",[S,U("hold")],h=>{
  h.bind("row",h.call("so_slot_lookup",h.env.s,h.c(6),h.env.hold));h.guard(h.cmp("ne",h.env.row,h.c(0)));
  h.guard(h.cmp("eq",h.ug(h.env.row,24),h.c(1)));
  for(const f of [32,40,48,56])h.guard(h.cmp("eq",h.ug(h.env.row,f),h.c(0)));
  h.bind("storage",h.call("so_storage_live",h.env.s,h.ug(h.env.row,16)));h.guard(h.cmp("ne",h.env.storage,h.c(0)));
  h.bind("bytes",h.ug(h.env.storage,24));h.guard(h.and(h.cmp("ge",h.env.bytes,h.c(HEADER)),h.cmp("le",h.env.bytes,h.c(HEADER+16*64))));
  h.bind("meta",h.call("private_hold",h.env.s,h.env.hold,h.env.bytes));h.guard(h.cmp("ne",h.env.meta,h.c(0)),["s","hold","bytes","meta"]);
  h.guard(h.and(h.cmp("eq",h.get(h.env.meta),h.c(MAGIC)),h.cmp("eq",h.get(h.env.meta,8),h.c(1))));
  h.bind("rank",h.get(h.env.meta,24));h.guard(h.cmp("le",h.env.rank,h.c(64)));
  h.bind("expected",h.add(h.c(HEADER),h.bin("int.mul.wrap",h.env.rank,h.c(16))));
  h.guard(h.and(h.cmp("eq",h.env.bytes,h.env.expected),h.cmp("eq",h.get(h.env.meta,72),h.env.expected)));
  h.bind("dtype",h.get(h.env.meta,16));h.guard(h.and(h.cmp("le",h.env.dtype,h.c(6)),h.cmp("ne",h.env.dtype,h.c(3))));
  h.guard(h.cmp("le",h.get(h.env.meta,32),h.c(262144)));
  for(let f=96;f<HEADER;f+=8)h.guard(h.cmp("eq",h.get(h.env.meta,f),h.c(0)));
  h.ret(h.env.meta);
 });
 // Mutated Saved objects are still structurally live and releasable. Live
 // Version equality is a separate check/unpack predicate, never an audit gate.
 make("typed_saved219_snapshot",SH,h=>{
  h.bind("row",h.call("so_saved_live",h.env.s,h.env.handle));h.guard(h.cmp("ne",h.env.row,h.c(0)));
  h.bind("hold",h.ug(h.env.row,56));h.bind("meta",h.call("typed_saved219_hold",h.env.s,h.env.hold));h.guard(h.cmp("ne",h.env.meta,h.c(0)));
  h.guard(h.cmp("eq",h.get(h.env.meta,64),h.env.handle));
  for(const [mf,rf]of [[80,16],[88,24],[56,32],[48,40]])h.guard(h.cmp("eq",h.get(h.env.meta,mf),h.ug(h.env.row,rf)));
  h.bind("storage",h.call("so_storage_live",h.env.s,h.get(h.env.meta,80)));h.guard(h.cmp("ne",h.env.storage,h.c(0)));
  h.bind("bytes",h.ug(h.env.storage,24));h.bind("offset",h.get(h.env.meta,48));
  h.guard(h.and(h.cmp("eq",h.get(h.env.meta,40),h.env.bytes),h.cmp("le",h.env.bytes,h.c(LIMIT)),h.cmp("le",h.env.offset,h.c(LIMIT))));
  h.bind("width",h.call("dtype_width",h.get(h.env.meta,16)));
  h.guard(h.and(h.cmp("eq",h.bin("int.rem.checked",h.env.bytes,h.env.width),h.c(0)),h.cmp("eq",h.bin("int.rem.checked",h.env.offset,h.env.width),h.c(0))));
  let within=h.cmp("le",h.env.offset,h.env.bytes),bound=h.v("select",[within,h.env.offset,h.env.bytes]);
  h.guard(h.cmp("eq",h.ug(h.env.row,48),h.bin("int.sub.wrap",h.env.bytes,bound)),["s","meta","bytes","offset","width"]);
  h.bind("rank",h.get(h.env.meta,24));h.bind("shape",h.at(h.env.meta,HEADER));h.bind("strides",h.add(h.env.shape,h.bin("int.mul.wrap",h.env.rank,h.c(8))));
  h.bind("actual",h.call("rankn_geometry_count",h.env.s,h.env.rank,h.env.shape,h.env.strides,h.bin("int.div.checked",h.env.bytes,h.env.width),h.bin("int.div.checked",h.env.offset,h.env.width)));
  h.guard(h.cmp("eq",h.env.actual,h.add(h.get(h.env.meta,32),h.c(1))));h.ret(h.env.meta);
 });
 make("typed_saved219_audit_hold",[S,U("hold"),U("legacy_bytes")],h=>{
  h.bind("old",h.call("private_hold",h.env.s,h.env.hold,h.env.legacy_bytes));
  h.branch(h.cmp("ne",h.env.old,h.c(0)),"legacy",[h.env.old],"new",[h.env.s,h.env.hold]);
  h.block("legacy",[U("pointer")]);h.ret(h.env.pointer);
  h.block("new",[S,U("hold")]);h.bind("meta",h.call("typed_saved219_hold",h.env.s,h.env.hold));h.guard(h.cmp("ne",h.env.meta,h.c(0)));
  h.bind("checked",h.call("typed_saved219_snapshot",h.env.s,h.get(h.env.meta,64)));h.guard(h.cmp("eq",h.env.checked,h.env.meta));h.ret(h.env.meta);
 });
 make("typed_saved219_admit",SN,h=>{
  h.bind("admitted",h.call("rankn_views_admit",h.env.s,h.env.node));h.guard(h.cmp("eq",h.env.admitted,h.c(1)),["s","node"],"failed",[]);
  requireState(h,h.and(h.cmp("le",h.word(h.env.node,0),h.c(64)),h.cmp("le",h.word(h.env.node,8),h.c(262144))),["s","node"],"unsupported");
  h.bind("storage",h.call("so_storage_live",h.env.s,h.word(h.env.node,216)));requireState(h,h.cmp("ne",h.env.storage,h.c(0)),["s","node","storage"]);
  h.bind("bytes",h.ug(h.env.storage,24));h.bind("offset",h.word(h.env.node,232));h.bind("width",h.call("dtype_width",h.word(h.env.node,576)));
  requireState(h,h.and(h.cmp("le",h.env.bytes,h.c(LIMIT)),h.cmp("le",h.env.offset,h.c(LIMIT))),["s","node","bytes","offset","width"],"unsupported");
  requireState(h,h.and(h.cmp("eq",h.bin("int.rem.checked",h.env.bytes,h.env.width),h.c(0)),h.cmp("eq",h.bin("int.rem.checked",h.env.offset,h.env.width),h.c(0))),["s","node","bytes","offset","width"],"unsupported");
  let count=h.call("rankn_geometry_count",h.env.s,h.word(h.env.node,0),h.call("rankn_shape_base",h.env.s,h.env.node),h.call("rankn_stride_base",h.env.s,h.env.node),h.bin("int.div.checked",h.env.bytes,h.env.width),h.bin("int.div.checked",h.env.offset,h.env.width));
  requireState(h,h.cmp("eq",count,h.add(h.word(h.env.node,8),h.c(1))),["s","node"],"unsupported");h.ret(h.c(1));
  h.block("unsupported",[S]);h.ret(h.call("terror",h.env.s,h.c(7)));h.block("failed",[]);h.ret(h.c(0));
 },"terror");
 make("typed_saved219_copy_axes",[S,U("rank"),U("shape"),U("strides"),U("out_shape"),U("out_strides")],h=>{
  h.jump("loop",[...Object.values(h.env),h.c(0)]);
  const args=[S,U("rank"),U("shape"),U("strides"),U("out_shape"),U("out_strides"),U("axis")];h.block("loop",args);
  h.branch(h.cmp("lt",h.env.axis,h.env.rank),"axis",Object.values(h.env),"done",[]);h.block("axis",args);
  let d=h.bin("int.mul.wrap",h.env.axis,h.c(8));h.put(h.add(h.env.out_shape,d),0,h.get(h.add(h.env.shape,d)));h.put(h.add(h.env.out_strides,d),0,h.get(h.add(h.env.strides,d)));
  h.jump("loop",[h.env.s,h.env.rank,h.env.shape,h.env.strides,h.env.out_shape,h.env.out_strides,h.add(h.env.axis,h.c(1))]);h.block("done",[]);h.ret(h.c(1));
 },"none");
 make("typed_saved219_create",SN,h=>{
  h.guard(h.cmp("eq",h.call("typed_saved219_admit",h.env.s,h.env.node),h.c(1)),["s","node"],"failed",[]);
  h.bind("rank",h.word(h.env.node,0));h.bind("bytes",h.add(h.c(HEADER),h.bin("int.mul.wrap",h.env.rank,h.c(16))));
  h.bind("meta",h.call("alloc",h.env.s,h.env.bytes));h.guard(h.cmp("ne",h.env.meta,h.c(0)),["s","node","rank","bytes","meta"],"failed",[]);
  h.bind("hold",h.call("getw",h.env.s,h.c(80)));
  h.put(h.env.meta,0,h.c(MAGIC));h.put(h.env.meta,8,h.c(1));h.put(h.env.meta,16,h.word(h.env.node,576));h.put(h.env.meta,24,h.env.rank);h.put(h.env.meta,32,h.word(h.env.node,8));
  let storage=h.call("so_storage_live",h.env.s,h.word(h.env.node,216));
  h.put(h.env.meta,40,h.ug(storage,24));h.put(h.env.meta,48,h.word(h.env.node,232));h.put(h.env.meta,56,h.call("tversion",h.env.s,h.env.node));
  h.put(h.env.meta,64,h.c(0));h.put(h.env.meta,72,h.env.bytes);h.put(h.env.meta,80,h.word(h.env.node,216));h.put(h.env.meta,88,h.word(h.env.node,224));
  for(let f=96;f<HEADER;f+=8)h.put(h.env.meta,f,h.c(0));
  let shape=h.at(h.env.meta,HEADER),strides=h.add(shape,h.bin("int.mul.wrap",h.env.rank,h.c(8)));
  h.call("typed_saved219_copy_axes",h.env.s,h.env.rank,h.call("rankn_shape_base",h.env.s,h.env.node),h.call("rankn_stride_base",h.env.s,h.env.node),shape,strides);
  h.bind("handle",h.call("saved_create",h.env.s,h.env.node,h.env.hold));h.guard(h.cmp("ne",h.env.handle,h.c(0)),["s","meta","handle"],"failed",[]);
  h.put(h.env.meta,64,h.env.handle);requireState(h,h.cmp("eq",h.call("typed_saved219_snapshot",h.env.s,h.env.handle),h.env.meta),["s","handle"]);h.ret(h.env.handle);
  h.block("failed",[]);h.ret(h.c(0));
 },"terror");
 make("typed_saved219_checked",SH,h=>{
  h.bind("meta",h.call("typed_saved219_snapshot",h.env.s,h.env.handle));requireState(h,h.cmp("ne",h.env.meta,h.c(0)));
  h.guard(h.cmp("eq",h.call("graph_saved_check",h.env.s,h.env.handle),h.c(1)),["s","handle","meta"],"failed",[]);
  h.ret(h.env.meta);h.block("failed",[]);h.ret(h.c(0));
 },"terror");
 make("typed_saved219_bind",[S,U("node"),U("handle")],h=>{
  h.bind("saved",h.call("so_saved_live",h.env.s,h.env.handle));requireState(h,h.cmp("ne",h.env.saved,h.c(0)));
  h.bind("storage",h.ug(h.env.saved,16));h.bind("version",h.ug(h.env.saved,24));
  requireState(h,h.cmp("eq",h.call("so_storage_retain",h.env.s,h.env.storage),h.c(0)));
  requireState(h,h.cmp("eq",h.call("so_version_retain",h.env.s,h.env.version),h.c(0)));
  h.bind("p",h.call("dptr",h.env.s,h.env.node));h.bind("row",h.call("so_slot_lookup",h.env.s,h.c(1),h.get(h.env.p,192)));requireState(h,h.cmp("ne",h.env.row,h.c(0)));
  h.up(h.env.row,16,h.env.storage);h.up(h.env.row,24,h.env.version);h.up(h.env.row,32,h.ug(h.env.saved,40));h.up(h.env.row,40,h.ug(h.env.saved,48));
  h.put(h.env.p,216,h.env.storage);h.put(h.env.p,224,h.env.version);h.put(h.env.p,232,h.ug(h.env.saved,40));h.ret(h.c(1));
 },"terror");
 const makerBefore=parent.rankn_make_descriptor;
 if(!makerBefore||makerBefore.split('"function":"bind_alias"').length!==2)throw Error("parent maker");
 bodies.typed_saved219_make_descriptor=makerBefore.replace("fn rankn_make_descriptor(","fn typed_saved219_make_descriptor(").replace('"function":"bind_alias"','"function":"typed_saved219_bind"');
 derivations.push({kind:"new-function-whole-parent",name:"typed_saved219_make_descriptor",parent:"rankn_make_descriptor",before:makerBefore,after:bodies.typed_saved219_make_descriptor,changes:["function name","Saved-handle alias binder"]});
 make("typed_saved219_unpack",SH,h=>{
  h.bind("meta",h.call("typed_saved219_checked",h.env.s,h.env.handle));h.guard(h.cmp("ne",h.env.meta,h.c(0)),["s","handle","meta"],"failed",[]);
  h.bind("rank",h.get(h.env.meta,24));h.bind("geo",h.call("alloc",h.env.s,h.add(h.c(64),h.bin("int.mul.wrap",h.env.rank,h.c(16)))));
  h.guard(h.cmp("ne",h.env.geo,h.c(0)),["s","handle","meta","rank","geo"],"failed",[]);h.bind("ghold",h.call("getw",h.env.s,h.c(80)));
  let rd=h.bin("int.mul.wrap",h.env.rank,h.c(8)),shape=h.at(h.env.meta,HEADER),outshape=h.at(h.env.geo,64);
  h.call("typed_saved219_copy_axes",h.env.s,h.env.rank,shape,h.add(shape,rd),outshape,h.add(outshape,rd));
  h.bind("dtype",h.get(h.env.meta,16));h.bind("width",h.call("dtype_width",h.env.dtype));
  h.bind("node",h.call("typed_saved219_make_descriptor",h.env.s,h.env.dtype,h.env.rank,h.get(h.env.meta,32),h.bin("int.div.checked",h.get(h.env.meta,40),h.env.width),h.bin("int.div.checked",h.get(h.env.meta,48),h.env.width),h.env.geo,h.env.ghold,h.env.handle));
  h.guard(h.cmp("ne",h.env.node,h.c(0)),["s","node"],"failed",[]);requireState(h,h.cmp("eq",h.call("rankn_descriptor_valid",h.env.s,h.env.node),h.c(1)),["s","node"]);h.ret(h.env.node);
  h.block("failed",[]);h.ret(h.c(0));
 },"terror");
 const emitBefore=parent.tad218_emit_response;
 if(!emitBefore||emitBefore.split('{"value":218}').length!==2)throw Error("parent response");
 bodies.typed_saved219_emit_response=emitBefore.replace("fn tad218_emit_response(","fn typed_saved219_emit_response(").replace('{"value":218}','{"value":219}');
 derivations.push({kind:"new-function-whole-parent",name:"typed_saved219_emit_response",parent:"tad218_emit_response",before:emitBefore,after:bodies.typed_saved219_emit_response,changes:["function name","wire number"]});
 make("typed_saved219_command",[U("r","readbuf"),U("o","mutbuf"),S,U("rec"),U("at"),U("floor")],h=>{
  const rd=f=>h.call("getr",h.env.r,h.at(h.env.rec,f));h.bind("version",rd(8));h.bind("action",rd(16));h.bind("handle",rd(24));
  let extra=h.bin("bit.or",h.bin("bit.or",rd(32),rd(40)),h.bin("bit.or",rd(48),rd(56)));
  h.guard(h.and(h.cmp("eq",h.env.version,h.c(1)),h.cmp("ge",h.env.action,h.c(1)),h.cmp("le",h.env.action,h.c(4)),h.cmp("eq",extra,h.c(0))),["s","o","at","action","handle"],"bad",[h.env.s,h.env.o,h.env.at]);
  h.guard(h.cmp("eq",h.call("rankn_response_space",h.env.s,h.env.o,h.env.at,h.c(0)),h.c(1)),["s","o","at","action","handle"],"failed",[h.env.s,h.env.o,h.env.at]);
  h.branch(h.cmp("eq",h.env.action,h.c(1)),"create",[h.env.s,h.env.o,h.env.at,h.env.handle],"saved",[h.env.s,h.env.o,h.env.at,h.env.action,h.env.handle]);
  h.block("create",[S,U("o","mutbuf"),U("at"),U("handle")]);h.bind("node",h.call("rankn_lookup",h.env.s,h.env.handle));
  h.guard(h.cmp("ne",h.env.node,h.c(0)),["s","o","at","node"],"failed",[h.env.s,h.env.o,h.env.at]);
  h.ret(h.call("typed_saved219_emit_response",h.env.s,h.env.o,h.env.at,h.call("typed_saved219_create",h.env.s,h.env.node),h.c(0)));
  h.block("saved",[S,U("o","mutbuf"),U("at"),U("action"),U("handle")]);h.branch(h.cmp("eq",h.env.action,h.c(4)),"release",[h.env.s,h.env.o,h.env.at,h.env.handle],"checked",[h.env.s,h.env.o,h.env.at,h.env.action,h.env.handle]);
  h.block("release",[S,U("o","mutbuf"),U("at"),U("handle")]);h.guard(h.cmp("ne",h.call("typed_saved219_snapshot",h.env.s,h.env.handle),h.c(0)),["s","o","at","handle"],"invalid",[h.env.s,h.env.o,h.env.at]);
  h.ret(h.call("typed_saved219_emit_response",h.env.s,h.env.o,h.env.at,h.call("saved_release",h.env.s,h.env.handle),h.c(0)));
  h.block("checked",[S,U("o","mutbuf"),U("at"),U("action"),U("handle")]);h.branch(h.cmp("eq",h.env.action,h.c(2)),"check",[h.env.s,h.env.o,h.env.at,h.env.handle],"unpack",[h.env.s,h.env.o,h.env.at,h.env.handle]);
  h.block("check",[S,U("o","mutbuf"),U("at"),U("handle")]);let present=h.cmp("ne",h.call("typed_saved219_checked",h.env.s,h.env.handle),h.c(0));
  h.ret(h.call("typed_saved219_emit_response",h.env.s,h.env.o,h.env.at,h.v("select",[present,h.c(1),h.c(0)]),h.c(0)));
  h.block("unpack",[S,U("o","mutbuf"),U("at"),U("handle")]);h.bind("startnode",h.call("getw",h.env.s,h.c(8)));h.bind("node",h.call("typed_saved219_unpack",h.env.s,h.env.handle));
  h.ret(h.call("typed_saved219_emit_response",h.env.s,h.env.o,h.env.at,h.call("rankn_created_result",h.env.s,h.env.node,h.env.startnode),h.c(0)));
  h.block("invalid",[S,U("o","mutbuf"),U("at")]);h.call("terror",h.env.s,h.c(9));h.jump("failed",[h.env.s,h.env.o,h.env.at]);
  h.block("bad",[S,U("o","mutbuf"),U("at")]);h.call("terror",h.env.s,h.c(7));h.jump("failed",[h.env.s,h.env.o,h.env.at]);
  h.block("failed",[S,U("o","mutbuf"),U("at")]);h.ret(h.call("typed_saved219_emit_response",h.env.s,h.env.o,h.env.at,h.c(0),h.c(0)));
 },"none");
 const oldAudit=parent.so_audit_records,auditCall='v389:u64 = call(v369,v387,v388) {"function":"private_hold"}';
 if(!oldAudit||oldAudit.split(auditCall).length!==2)throw Error("exact Saved hold audit call");
 bodies.so_audit_records=oldAudit.replace(auditCall,auditCall.replace('"private_hold"','"typed_saved219_audit_hold"'));
 derivations.push({kind:"replace-whole-function",name:"so_audit_records",before:oldAudit,after:bodies.so_audit_records,changes:["exact role-5 Saved private-hold validation call"]});
 bodies.typed_saved219_previous_command=parent.command.replace("fn command(","fn typed_saved219_previous_command(");
 make("command",[U("r","readbuf"),U("o","mutbuf"),S,U("rec"),U("at"),U("floor")],h=>{
  h.branch(h.cmp("eq",h.call("getr",h.env.r,h.env.rec),h.c(219)),"current",Object.values(h.env),"previous",Object.values(h.env));
  for(const [block,callee]of [["current","typed_saved219_command"],["previous","typed_saved219_previous_command"]]){h.block(block,[U("r","readbuf"),U("o","mutbuf"),S,U("rec"),U("at"),U("floor")]);h.ret(h.call(callee,...Object.values(h.env)));}
 },"none");
 derivations.push({kind:"replace-whole-function",name:"command",before:parent.command,after:bodies.command,retained_as:"typed_saved219_previous_command",retained_body:bodies.typed_saved219_previous_command});
 return {bodies,derivations,format:{wire:219,version:1,actions:{create:1,check:2,unpack:3,release:4},header_bytes:HEADER,metadata_bytes:"160 + 16 * rank",magic:MAGIC.toString(),rank:[0,64],dtypes:[0,1,2,4,5,6],max_numel:262144,max_storage_bytes:LIMIT,max_offset_bytes:LIMIT,no_ad:true,detached_unpack:true}};
};
