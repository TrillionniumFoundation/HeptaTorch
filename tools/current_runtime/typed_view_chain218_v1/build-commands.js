"use strict";
module.exports = function buildTypedChain218Commands(baseBuild,numericBuild,parentBodies){
 const r=numericBuild(baseBuild,parentBodies),H=r.H,U=(n,t="u64")=>[n,t],SN=[U("s","mutbuf"),U("node")];
 function checked(name,args,fn,bad="zero"){const h=new H(name,args);fn(h);h.finish(bad);}
 function rename(old,name){return old.replace(/^fn \w+\(/,"fn "+name+"(");}
 function retainOld(name,backup){r.bodies[backup]=rename(parentBodies[name],backup);return backup;}
 for(const name of ["u1542_rankn_adview_descriptor_valid","u1542_rankn_adview_public_state_valid"]){
   const prior=retainOld(name,"tad218_previous_"+name);
   checked(name,SN,h=>{
     const old=h.call(prior,h.env.s,h.env.node);
     h.branch(h.cmp("eq",old,h.c(1)),"yes",[],"extended",[h.env.s,h.env.node]);
     h.block("yes",[]);h.ret(h.c(1));
     h.block("extended",SN);h.ret(h.call("tad218_node_valid",h.env.s,h.env.node));
   },"none");
 }
 retainOld("tensor_row_release","tad218_previous_tensor_row_release");
 checked("tensor_row_release",SN,h=>{
   const held=h.cmp("gt",h.word(h.env.node,208),h.c(0));
   h.branch(held,"held",[h.env.s,h.env.node],"previous",[h.env.s,h.env.node]);
   h.block("held",SN);
   const isview=h.cmp("eq",h.call("tad218_view_local",h.env.s,h.env.node),h.c(1));
   h.branch(isview,"keep",[],"previous",[h.env.s,h.env.node]);
   h.block("keep",[]);h.ret(h.c(1));
   h.block("previous",SN);h.ret(h.call("tad218_previous_tensor_row_release",h.env.s,h.env.node));
 },"none");
 r.bodies.tad218_create_view=rename(parentBodies.u1542_rankn_adview_create,"tad218_create_view")
   .replace('"function":"u1542_rankn_adview_base_valid"','"function":"tad218_chain_current"')
   .replace('"function":"u1542_rankn_adview_public_state_valid"','"function":"tad218_chain_current"');
 r.bodies.tad218_emit_response=rename(parentBodies.typed_autograd217_emit_response,"tad218_emit_response")
   .replace('{"value":217}','{"value":218}');
 checked("tad218_lookup",[U("s","mutbuf"),U("handle")],h=>{
   h.bind("node",h.call("rankn_previous_public_node",h.env.s,h.env.handle));
   h.guard(h.cmp("ne",h.env.node,h.c(0)),Object.keys(h.env),"bad",[h.env.s]);
   h.guard(h.cmp("eq",h.call("tad218_node_valid",h.env.s,h.env.node),h.c(1)),Object.keys(h.env),"bad",[h.env.s]);
   h.ret(h.env.node);
 },"terror");
 const A=[U("r","readbuf"),U("o","mutbuf"),U("s","mutbuf"),U("rec"),U("at"),U("floor")];
 checked("tad218_command",A,h=>{
   function get(k){return h.call("getr",h.env.r,h.bin("int.add.wrap",h.env.rec,h.c(k)));}
   h.bind("version",get(8));h.bind("action",get(16));h.bind("handle",get(24));h.bind("arg",get(32));h.bind("length",get(40));
   const reserved=h.bin("bit.or",get(48),get(56));
   const valid=h.and(h.cmp("eq",h.env.version,h.c(1)),h.cmp("ge",h.env.action,h.c(1)),h.cmp("le",h.env.action,h.c(3)),h.cmp("eq",reserved,h.c(0)));
   h.guard(valid,["r","o","s","at","floor","action","handle","arg","length"],"bad",[h.env.s,h.env.o,h.env.at]);
   h.guard(h.cmp("ne",h.call("rankn_response_space",h.env.s,h.env.o,h.env.at,h.c(0)),h.c(0)),Object.keys(h.env),"failed",[h.env.s,h.env.o,h.env.at]);
   h.bind("node",h.call("tad218_lookup",h.env.s,h.env.handle));
   h.guard(h.cmp("ne",h.env.node,h.c(0)),Object.keys(h.env),"failed",[h.env.s,h.env.o,h.env.at]);
   h.branch(h.cmp("eq",h.env.action,h.c(1)),"view",[h.env.r,h.env.o,h.env.s,h.env.at,h.env.floor,h.env.node,h.env.arg,h.env.length],"binary",[h.env.o,h.env.s,h.env.at,h.env.action,h.env.node,h.env.arg,h.env.length]);
   h.block("view",[U("r","readbuf"),U("o","mutbuf"),U("s","mutbuf"),U("at"),U("floor"),U("node"),U("offset"),U("length")]);
   h.guard(h.cmp("eq",h.call("rankn_wire_range",h.env.r,h.env.offset,h.env.length,h.env.floor),h.c(1)),Object.keys(h.env),"bad",[h.env.s,h.env.o,h.env.at]);
   h.bind("start",h.call("getw",h.env.s,h.c(8)));
   const nv=h.call("tad218_create_view",h.env.r,h.env.s,h.env.offset,h.env.length,h.env.node);
   const vh=h.call("rankn_created_result",h.env.s,nv,h.env.start);
   h.ret(h.call("tad218_emit_response",h.env.s,h.env.o,h.env.at,vh,h.c(0)));
   h.block("binary",[U("o","mutbuf"),U("s","mutbuf"),U("at"),U("action"),U("node"),U("arg"),U("length")]);
   h.guard(h.cmp("eq",h.env.length,h.c(0)),Object.keys(h.env),"bad",[h.env.s,h.env.o,h.env.at]);
   h.branch(h.cmp("eq",h.env.action,h.c(2)),"add",[h.env.o,h.env.s,h.env.at,h.env.node,h.env.arg],"backward",[h.env.o,h.env.s,h.env.at,h.env.node,h.env.arg]);
   h.block("add",[U("o","mutbuf"),U("s","mutbuf"),U("at"),U("node"),U("arg")]);
   h.bind("right",h.call("tad218_lookup",h.env.s,h.env.arg));
   h.guard(h.cmp("ne",h.env.right,h.c(0)),Object.keys(h.env),"failed",[h.env.s,h.env.o,h.env.at]);
   h.bind("start",h.call("getw",h.env.s,h.c(8)));
   const sum=h.call("tad218_create_add",h.env.s,h.env.node,h.env.right);
   const sh=h.call("rankn_created_result",h.env.s,sum,h.env.start);
   h.ret(h.call("tad218_emit_response",h.env.s,h.env.o,h.env.at,sh,h.c(0)));
   h.block("backward",[U("o","mutbuf"),U("s","mutbuf"),U("at"),U("node"),U("arg")]);
   h.bind("seed",h.call("u1555_rankn_lookup",h.env.s,h.env.arg));
   h.guard(h.cmp("ne",h.env.seed,h.c(0)),Object.keys(h.env),"failed",[h.env.s,h.env.o,h.env.at]);
   const br=h.call("tad218_backward",h.env.s,h.env.node,h.env.seed);
   h.ret(h.call("tad218_emit_response",h.env.s,h.env.o,h.env.at,br,h.c(0)));
   h.block("bad",[U("s","mutbuf"),U("o","mutbuf"),U("at")]);h.call("terror",h.env.s,h.c(7));h.jump("failed",[h.env.s,h.env.o,h.env.at]);
   h.block("failed",[U("s","mutbuf"),U("o","mutbuf"),U("at")]);h.ret(h.call("tad218_emit_response",h.env.s,h.env.o,h.env.at,h.c(0),h.c(0)));
 },"none");
 retainOld("command","tad218_previous_command");
 checked("command",A,h=>{
   const opcode=h.call("getr",h.env.r,h.env.rec);
   h.branch(h.cmp("eq",opcode,h.c(218)),"current",Object.values(h.env),"previous",Object.values(h.env));
   h.block("current",A);h.ret(h.call("tad218_command",...Object.values(h.env)));
   h.block("previous",A);h.ret(h.call("tad218_previous_command",...Object.values(h.env)));
 },"none");
 return r;
};
