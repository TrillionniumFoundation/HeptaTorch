"use strict";
const {H,U}=require("./hia-emitter.js");
const MAGIC=0x3138323256415448n, BYTES=192, PREFIX="saved_adleaf228_";
module.exports=function build(parent){
 const bodies={},derivations=[],S=U("s","mutbuf"),SN=[S,U("node")],SH=[S,U("handle")];
 const make=(name,args,code,bad="zero")=>{const h=new H(name,args);code(h);bodies[name]=h.finish(bad);};
 const exact=(text,from,to)=>{if(from===to||text.split(from).length!==2)throw Error("nonunique edit: "+from);return text.replace(from,to);};
 const derive=(name,old,changes=[])=>{let text=exact(parent[old],"fn "+old+"(","fn "+name+"(");for(const[a,b]of changes)text=exact(text,a,b);bodies[name]=text;derivations.push({kind:"new-derived-function",name,parent:old,before:parent[old],after:text,changes});};
 const replace=(name,changes)=>{let text=parent[name];for(const[a,b]of changes)text=exact(text,a,b);bodies[name]=text;derivations.push({kind:"replace-function",name,before:parent[name],after:text,changes});};
 const clone220=(suffix)=>{const old="typed_saved220_"+suffix,name=PREFIX+suffix;const before=parent[old],after=before.replaceAll("typed_saved220_",PREFIX);if(before===after)throw Error(old);bodies[name]=after;derivations.push({kind:"whole-function-namespace-copy",name,parent:old,before,after,namespace:{before:"typed_saved220_",after:PREFIX}});};
 const req=(h,c,carry=Object.keys(h.env))=>h.guard(c,carry,"bad",[h.env.s]);

 // No hooks and saved_original=true: retain the existing leaf descriptor.
 // The hold does not freeze mutable AD state (.grad or requires_grad).
 make(PREFIX+"hold",[S,U("hold")],h=>{
  h.bind("row",h.call("so_slot_lookup",h.env.s,h.c(6),h.env.hold));h.guard(h.cmp("ne",h.env.row,h.c(0)));
  h.guard(h.cmp("eq",h.ug(h.env.row,24),h.c(1)));
  for(const f of [32,40,48,56])h.guard(h.cmp("eq",h.ug(h.env.row,f),h.c(0)));
  h.bind("meta",h.call("private_hold",h.env.s,h.env.hold,h.c(BYTES)));h.guard(h.cmp("ne",h.env.meta,h.c(0)),["s","meta"]);
  for(const[f,v]of [[0,MAGIC],[8,1],[16,1],[72,BYTES],[80,0]])h.guard(h.cmp("eq",h.get(h.env.meta,f),h.c(v)));
  h.guard(h.cmp("le",h.get(h.env.meta,88),h.c(4)));
  for(let f=96;f<BYTES;f+=8)h.guard(h.cmp("eq",h.get(h.env.meta,f),h.c(0)));
  h.ret(h.env.meta);
 });
 // A leaf's accumulator identity is its retained node+UID. The existing
 // descriptor384/392 reference owns its actual gradient Tensor, independently
 // of any public gradient handle. Validate that binding without replacing it.
 make(PREFIX+"gradient_state",SN,h=>{
  h.bind("gradient",h.word(h.env.node,384));
  h.branch(h.cmp("eq",h.env.gradient,h.c(0)),"absent",[h.env.s,h.env.node],"present",Object.values(h.env));
  h.block("absent",SN);h.guard(h.and(h.cmp("eq",h.word(h.env.node,392),h.c(0)),h.cmp("eq",h.word(h.env.node,360),h.c(0))));h.ret(h.c(1));
  h.block("present",[...SN,U("gradient")]);h.guard(h.cmp("eq",h.word(h.env.node,360),h.c(1)));
  h.bind("gp",h.call("private_tensor",h.env.s,h.env.gradient,h.word(h.env.node,392)));h.guard(h.cmp("ne",h.env.gp,h.c(0)));
  for(const f of [24,32,40,408,576,640,648,656,664])h.guard(h.cmp("eq",h.get(h.env.gp,f),h.c(0)));
  h.guard(h.cmp("gt",h.get(h.env.gp,400),h.c(0)));
  h.guard(h.cmp("eq",h.call("gradient_shape_matches",h.env.s,h.env.node,h.env.gradient),h.c(1)));
  h.ret(h.c(1));
 });
 // This first domain is a normal F32 leaf with inline rank0..4 geometry.
 // Edge refcounts88/208, private refs312 and live gradient384/392 are retained
 // and audited by the original graph/optimizer audits, not forced to zero.
 make(PREFIX+"root",SN,h=>{
  h.guard(h.cmp("eq",h.call("rankn_views_geometry_valid",h.env.s,h.env.node),h.c(1)));
  h.guard(h.and(h.cmp("le",h.word(h.env.node,0),h.c(4)),h.cmp("le",h.word(h.env.node,8),h.c(262144)),h.cmp("eq",h.word(h.env.node,576),h.c(0)),h.cmp("le",h.word(h.env.node,32),h.c(1))));
  for(const f of [24,40,48,56,248,256,264,272,280,288,296,328,400,408,416,424,432,440,448,456,464,472,480,488,496,504,512,520,528,536,544,552,560,568,584,592,608,624,632,640,648,656,664])h.guard(h.cmp("eq",h.word(h.env.node,f),h.c(0)));
  h.bind("private",h.word(h.env.node,312));h.bind("total",h.word(h.env.node,208));
  h.guard(h.and(h.cmp("le",h.env.private,h.env.total),h.cmp("le",h.env.total,h.c(4294967295))));
  h.guard(h.cmp("eq",h.call(PREFIX+"gradient_state",h.env.s,h.env.node),h.c(1)));
  h.ret(h.c(1));
 });
 make(PREFIX+"snapshot",SH,h=>{
  h.bind("row",h.call("so_saved_live",h.env.s,h.env.handle));h.guard(h.cmp("ne",h.env.row,h.c(0)));
  h.bind("meta",h.call(PREFIX+"hold",h.env.s,h.ug(h.env.row,56)));h.guard(h.cmp("ne",h.env.meta,h.c(0)));
  h.guard(h.cmp("eq",h.get(h.env.meta,24),h.env.handle));
  for(const[mf,rf]of [[48,32],[56,16],[64,24]])h.guard(h.cmp("eq",h.get(h.env.meta,mf),h.ug(h.env.row,rf)));
  h.bind("node",h.get(h.env.meta,32));h.bind("p",h.call("rankn_previous_private_tensor",h.env.s,h.env.node,h.get(h.env.meta,40)));h.guard(h.cmp("ne",h.env.p,h.c(0)));
  h.guard(h.cmp("gt",h.get(h.env.p,312),h.c(0)));
  h.guard(h.cmp("eq",h.call(PREFIX+"root",h.env.s,h.env.node),h.c(1)));
  for(const[mf,pf]of [[80,576],[88,0],[56,216],[64,224]])h.guard(h.cmp("eq",h.get(h.env.meta,mf),h.get(h.env.p,pf)));
  h.guard(h.cmp("eq",h.ug(h.env.row,40),h.get(h.env.p,232)));
  h.bind("tr",h.call("so_tensor_live",h.env.s,h.get(h.env.p,192)));h.guard(h.cmp("ne",h.env.tr,h.c(0)));
  h.guard(h.cmp("eq",h.ug(h.env.tr,48),h.env.node));h.guard(h.cmp("eq",h.ug(h.env.row,48),h.ug(h.env.tr,40)));
  h.ret(h.env.meta);
 });
 make(PREFIX+"private",[...SN,U("incarnation")],h=>{
  h.bind("p",h.call("rankn_previous_private_tensor",h.env.s,h.env.node,h.env.incarnation));h.guard(h.cmp("ne",h.env.p,h.c(0)));
  h.guard(h.cmp("eq",h.call(PREFIX+"root",h.env.s,h.env.node),h.c(1)));h.ret(h.env.p);
 });
 for(const suffix of ["retain","release"])derive(PREFIX+"private_"+suffix,"private_tensor_"+suffix,[["\"function\":\"private_tensor\"","\"function\":\""+PREFIX+"private\""]]);
 make(PREFIX+"admit",SN,h=>{
  h.guard(h.cmp("eq",h.call(PREFIX+"root",h.env.s,h.env.node),h.c(1)),["s","node"],"unsupported",[h.env.s]);
  h.guard(h.cmp("eq",h.word(h.env.node,32),h.c(1)),["s","node"],"unsupported",[h.env.s]);h.ret(h.c(1));
  h.block("unsupported",[S]);h.ret(h.call("terror",h.env.s,h.c(7)));
 },"none");
 for(const suffix of ["create","checked","publish","unpack","release","collect_release","command"])clone220(suffix);
 // Only the hold format identifier changes in the otherwise whole create body.
 {const n=PREFIX+"create",old=bodies[n],before='{"value":'+0x31303232564f5448n+'}',after='{"value":'+MAGIC+'}';bodies[n]=exact(old,before,after);derivations.push({kind:"new-create-magic",name:n,before:old,after:bodies[n],changes:[[before,after]]});}
 derive(PREFIX+"emit_response","typed_saved220_emit_response",[['{"value":220}','{"value":228}']]);
 // The original optimizer audit enumerates all other private owners. Add our
 // Saved census before the existing exact336==312 comparison and reset loop.
 clone220("audit_private");
 {const n=PREFIX+"audit_private",before=bodies[n];const marker="block start(s:mutbuf)\n";const after="block start(s:mutbuf)\n  ad228_old_error:u64 = call(s) {\"function\":\"typed_saved220_audit_private\"}\n  ad228_zero:u64 = const() {\"value\":0}\n  ad228_old_ok:bool = compare.eq(ad228_old_error,ad228_zero)\n  branch ad228_old_ok ad228_scan(s) bad()\nblock ad228_scan(s_scan:mutbuf)\n";
  let body=exact(before,marker,after);body=exact(body,'  v1:u64 = call(s,v0) {"function":"so_uget"}','  v1:u64 = call(s_scan,v0) {"function":"so_uget"}');body=exact(body,'  branch v3 g0(s,v1) bad()','  branch v3 g0(s_scan,v1) bad()');bodies[n]=body;derivations.push({kind:"old-plus-new-private-census",name:n,before,after:body});}
 make(PREFIX+"audit_hold",[S,U("hold"),U("legacy_bytes")],h=>{
  h.bind("old",h.call("typed_saved220_audit_hold",h.env.s,h.env.hold,h.env.legacy_bytes));h.branch(h.cmp("ne",h.env.old,h.c(0)),"old",[h.env.old],"new",[h.env.s,h.env.hold]);
  h.block("old",[U("pointer")]);h.ret(h.env.pointer);h.block("new",[S,U("hold")]);h.bind("meta",h.call(PREFIX+"hold",h.env.s,h.env.hold));h.guard(h.cmp("ne",h.env.meta,h.c(0)));
  h.guard(h.cmp("eq",h.call(PREFIX+"snapshot",h.env.s,h.get(h.env.meta,24)),h.env.meta));h.ret(h.env.meta);
 });
 clone220("borrowed_row");
 {const n=PREFIX+"borrowed_row",before=bodies[n],from="block start(s:mutbuf,kind:u64,row:u64)\n",to="block start(s:mutbuf,kind:u64,row:u64)\n  ad228_old:u64 = call(s,kind,row) {\"function\":\"typed_saved220_borrowed_row\"}\n  ad228_one:u64 = const() {\"value\":1}\n  ad228_old_ok:bool = compare.eq(ad228_old,ad228_one)\n  branch ad228_old_ok ad228_old_done() ad228_new(s,kind,row)\nblock ad228_old_done()\n  ad228_success:u64 = const() {\"value\":1}\n  ret(ad228_success)\nblock ad228_new(ad228_s:mutbuf,ad228_kind:u64,ad228_row:u64)\n";
  let body=exact(before,from,to);body=exact(body,"  v1:bool = compare.eq(kind,v0)","  v1:bool = compare.eq(ad228_kind,v0)");body=exact(body,"  branch v1 g0(s,kind,row) bad()","  branch v1 g0(ad228_s,ad228_kind,ad228_row) bad()");bodies[n]=body;derivations.push({kind:"old-plus-new-borrowed-census",name:n,before,after:body});}
 derive(PREFIX+"previous_saved_release","saved_release");
 make("saved_release",SH,h=>{
  h.bind("meta",h.call(PREFIX+"snapshot",h.env.s,h.env.handle));h.branch(h.cmp("ne",h.env.meta,h.c(0)),"current",[h.env.s,h.env.handle],"previous",[h.env.s,h.env.handle]);
  for(const[b,callee]of [["current",PREFIX+"release"],["previous",PREFIX+"previous_saved_release"]]){h.block(b,SH);h.ret(h.call(callee,h.env.s,h.env.handle));}
 },"none");
 derivations.push({kind:"replace-function-with-delegate",name:"saved_release",before:parent.saved_release,after:bodies.saved_release,retained_as:PREFIX+"previous_saved_release",retained_body:bodies[PREFIX+"previous_saved_release"]});
 replace("optimizer_audit",[['"function":"typed_saved220_audit_private"','"function":"'+PREFIX+'audit_private"']]);
 replace("so_audit_records",[['"function":"typed_saved220_borrowed_row"','"function":"'+PREFIX+'borrowed_row"'],['"function":"typed_saved220_audit_hold"','"function":"'+PREFIX+'audit_hold"']]);
 derive(PREFIX+"previous_command","command");
 make("command",[U("r","readbuf"),U("o","mutbuf"),S,U("rec"),U("at"),U("floor")],h=>{
  h.branch(h.cmp("eq",h.call("getr",h.env.r,h.env.rec),h.c(228)),"current",Object.values(h.env),"previous",Object.values(h.env));
  for(const[b,callee]of [["current",PREFIX+"command"],["previous",PREFIX+"previous_command"]]){h.block(b,[U("r","readbuf"),U("o","mutbuf"),S,U("rec"),U("at"),U("floor")]);h.ret(h.call(callee,...Object.values(h.env)));}
 },"none");
 derivations.push({kind:"replace-function-with-delegate",name:"command",before:parent.command,after:bodies.command,retained_as:PREFIX+"previous_command",retained_body:bodies[PREFIX+"previous_command"]});
 return {bodies,derivations,format:{wire:228,version:1,magic:MAGIC.toString(),hold_bytes:BYTES,actions:{create:1,check:2,unpack:3,release:4},domain:{dtype:"Float32",dtype_code:0,rank:[0,4],max_numel:262144,nonview:true,leaf:true,requires_grad_at_save:true,hooks:false,nonleaf_restore:false,forward_ad:false},identity:"same original node+UID, dynamically retained actual gradient binding384/392",requires_grad_after_save:"current0or1 is retained; not frozen by Saved",stale_version:"check/unpack fail through original graph_saved_check; release remains possible",accounting:"old graph208 total and optimizer336==312 audits plus one new Saved-private entry; original graph and numerical bodies unchanged"}};
};
