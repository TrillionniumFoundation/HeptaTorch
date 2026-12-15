"use strict";
const {H,U}=require("./hia-emitter.js");
module.exports=function buildOriginal220(parent){
 const bodies={},derivations=[],S=U("s","mutbuf"),SN=[S,U("node")],SH=[S,U("handle")];
 const MAGIC=0x31303232564f5448n,BYTES=192;
 const make=(name,args,fn,bad="zero")=>{const h=new H(name,args);fn(h);return bodies[name]=h.finish(bad);};
 const req=(h,c,carry=Object.keys(h.env),bad="bad")=>h.guard(c,carry,bad,[h.env.s]);
 const exact=(text,from,to)=>{if(text.split(from).length!==2)throw Error("nonunique edit: "+from);return text.replace(from,to);};
 const derive=(name,old,changes)=>{let text=exact(parent[old],"fn "+old+"(","fn "+name+"(");for(const [a,b]of changes)text=exact(text,a,b);bodies[name]=text;derivations.push({kind:"new-derived-function",name,parent:old,before:parent[old],after:text,changes});return text;};
 const replace=(name,changes)=>{let text=parent[name];for(const [a,b]of changes)text=exact(text,a,b);bodies[name]=text;derivations.push({kind:"replace-function",name,before:parent[name],after:text,changes});};
 // A distinct 192-byte Hold stores the original descriptor identity, not a
 // detached alias. Storage and Version in the Saved row are borrowed through
 // its one private Tensor reference; captured Version equality is separate.
 make("typed_saved220_hold",[S,U("hold")],h=>{
  h.bind("row",h.call("so_slot_lookup",h.env.s,h.c(6),h.env.hold));h.guard(h.cmp("ne",h.env.row,h.c(0)));
  h.guard(h.cmp("eq",h.ug(h.env.row,24),h.c(1)));
  for(const f of [32,40,48,56])h.guard(h.cmp("eq",h.ug(h.env.row,f),h.c(0)));
  h.bind("meta",h.call("private_hold",h.env.s,h.env.hold,h.c(BYTES)));h.guard(h.cmp("ne",h.env.meta,h.c(0)),["s","meta"]);
  for(const [f,v]of [[0,MAGIC],[8,1],[16,1],[72,BYTES]])h.guard(h.cmp("eq",h.get(h.env.meta,f),h.c(v)));
  h.bind("dtype",h.get(h.env.meta,80));h.guard(h.and(h.cmp("le",h.env.dtype,h.c(6)),h.cmp("ne",h.env.dtype,h.c(3))));
  h.guard(h.cmp("le",h.get(h.env.meta,88),h.c(64)));
  for(let f=96;f<BYTES;f+=8)h.guard(h.cmp("eq",h.get(h.env.meta,f),h.c(0)));
  h.ret(h.env.meta);
 });
 make("typed_saved220_snapshot",SH,h=>{
  h.bind("row",h.call("so_saved_live",h.env.s,h.env.handle));h.guard(h.cmp("ne",h.env.row,h.c(0)));
  h.bind("meta",h.call("typed_saved220_hold",h.env.s,h.ug(h.env.row,56)));h.guard(h.cmp("ne",h.env.meta,h.c(0)));
  h.guard(h.cmp("eq",h.get(h.env.meta,24),h.env.handle));
  for(const [mf,rf]of [[48,32],[56,16],[64,24]])h.guard(h.cmp("eq",h.get(h.env.meta,mf),h.ug(h.env.row,rf)));
  h.bind("node",h.get(h.env.meta,32));h.bind("p",h.call("rankn_previous_private_tensor",h.env.s,h.env.node,h.get(h.env.meta,40)));h.guard(h.cmp("ne",h.env.p,h.c(0)));
  h.guard(h.cmp("gt",h.get(h.env.p,312),h.c(0)));
  for(const f of [24,32,40,88,384,392,400,408,640,648,656,664])h.guard(h.cmp("eq",h.get(h.env.p,f),h.c(0)));
  for(const [mf,pf]of [[80,576],[88,0],[56,216],[64,224]])h.guard(h.cmp("eq",h.get(h.env.meta,mf),h.get(h.env.p,pf)));
  h.guard(h.cmp("eq",h.ug(h.env.row,40),h.get(h.env.p,232)));
  h.bind("tr",h.call("so_tensor_live",h.env.s,h.get(h.env.p,192)));h.guard(h.cmp("ne",h.env.tr,h.c(0)));
  h.guard(h.cmp("eq",h.ug(h.env.tr,48),h.env.node));h.guard(h.cmp("eq",h.ug(h.env.row,48),h.ug(h.env.tr,40)));
  h.ret(h.env.meta);
 });
 // Returns count+1, with zero reserved for structural failure. The bounded
 // census uses the actual role-5 generation and validates every selected row.
 make("typed_saved220_count",SN,h=>{
  h.bind("cap",h.call("so_uget",h.env.s,h.c(16)));h.guard(h.cmp("le",h.env.cap,h.c(65536)));
  h.jump("loop",[h.env.s,h.env.node,h.env.cap,h.c(1),h.c(0)]);
  const a=[S,U("node"),U("cap"),U("index"),U("count")];h.block("loop",a);
  h.branch(h.cmp("le",h.env.index,h.env.cap),"row",Object.values(h.env),"done",[h.env.count]);h.block("row",a);
  h.bind("row",h.call("so_slot_at",h.env.s,h.c(5),h.env.index));
  h.branch(h.cmp("eq",h.ug(h.env.row,8),h.c(1)),"live",Object.values(h.env),"next",[h.env.s,h.env.node,h.env.cap,h.env.index,h.env.count]);
  h.block("live",[...a,U("row")]);h.bind("meta",h.call("typed_saved220_hold",h.env.s,h.ug(h.env.row,56)));
  h.branch(h.cmp("ne",h.env.meta,h.c(0)),"saved",Object.values(h.env),"next",[h.env.s,h.env.node,h.env.cap,h.env.index,h.env.count]);
  h.block("saved",[...a,U("row"),U("meta")]);h.bind("token",h.call("so_handle",h.c(5),h.env.index,h.ug(h.env.row)));
  h.guard(h.cmp("eq",h.call("typed_saved220_snapshot",h.env.s,h.env.token),h.env.meta));
  let one=h.v("select",[h.cmp("eq",h.get(h.env.meta,32),h.env.node),h.c(1),h.c(0)]);
  h.jump("next",[h.env.s,h.env.node,h.env.cap,h.env.index,h.add(h.env.count,one)]);
  h.block("next",a);h.jump("loop",[h.env.s,h.env.node,h.env.cap,h.add(h.env.index,h.c(1)),h.env.count]);
  h.block("done",[U("count")]);h.ret(h.add(h.env.count,h.c(1)));
 });
 // The old geometry validator is preserved. This private copy removes only
 // its blanket high-rank private-ref zero; root() supplies an exact census.
 derive("typed_saved220_geometry","rankn_views_geometry_valid",[["v210:u64 = bit.or(v206,v209)","v210:u64 = bit.or(v206,v206)"]]);
 make("typed_saved220_root",SN,h=>{
  h.guard(h.cmp("eq",h.call("typed_saved220_geometry",h.env.s,h.env.node),h.c(1)));
  for(const f of [24,32,40,48,56,88,248,256,264,272,280,288,296,328,360,384,392,400,408,416,424,432,440,448,456,464,472,480,488,496,504,512,520,528,536,544,552,560,568,584,592,608,624,632,640,648,656,664])h.guard(h.cmp("eq",h.word(h.env.node,f),h.c(0)));
  h.bind("count",h.call("typed_saved220_count",h.env.s,h.env.node));h.guard(h.cmp("gt",h.env.count,h.c(0)));
  h.bind("private",h.word(h.env.node,312));h.guard(h.cmp("eq",h.env.count,h.add(h.env.private,h.c(1))));
  h.bind("children",h.word(h.env.node,600));h.bind("total",h.word(h.env.node,208));
  h.guard(h.and(h.cmp("le",h.env.children,h.c(4294967295)),h.cmp("le",h.env.total,h.c(4294967295)),h.cmp("eq",h.env.total,h.add(h.env.private,h.env.children)),h.cmp("le",h.word(h.env.node,616),h.env.children)));
  h.ret(h.c(1));
 });
 make("typed_saved220_private",[S,U("node"),U("incarnation")],h=>{
  h.bind("p",h.call("rankn_previous_private_tensor",h.env.s,h.env.node,h.env.incarnation));h.guard(h.cmp("ne",h.env.p,h.c(0)));
  h.guard(h.cmp("eq",h.call("typed_saved220_root",h.env.s,h.env.node),h.c(1)));h.ret(h.env.p);
 });
 for(const suffix of ["retain","release"])derive("typed_saved220_private_"+suffix,"private_tensor_"+suffix,[["\"function\":\"private_tensor\"","\"function\":\"typed_saved220_private\""]]);
 // Fall through to all original behavior first. New fallback only admits
 // the structurally witnessed no-AD root with a positive Saved-private count.
 for(const old of ["rankn_views_geometry_valid","rankn_views_metadata_valid","rankn_views_base_private"]){
  const previous="typed_saved220_previous_"+old;derive(previous,old,[]);
  const args=old==="rankn_views_base_private"?[S,U("node"),U("incarnation")]:SN;
  make(old,args,h=>{
   h.bind("old",h.call(previous,...Object.values(h.env)));h.branch(h.cmp("ne",h.env.old,h.c(0)),"old",[h.env.old],"new",args.map(([n])=>h.env[n]));
   h.block("old",[U("value")]);h.ret(h.env.value);h.block("new",args);
   h.guard(h.and(h.cmp("gt",h.env.node,h.c(0)),h.cmp("lt",h.env.node,h.call("getw",h.env.s,h.c(8)))));
   h.guard(h.cmp("gt",h.word(h.env.node,312),h.c(0)));
   h.guard(h.cmp("eq",h.call("typed_saved220_root",h.env.s,h.env.node),h.c(1)));
   if(old==="rankn_views_metadata_valid")h.guard(h.cmp("eq",h.word(h.env.node,616),h.c(0)));
   if(old==="rankn_views_base_private"){
    h.guard(h.cmp("gt",h.word(h.env.node,600),h.c(0)));
    h.ret(h.call("rankn_previous_private_tensor",h.env.s,h.env.node,h.env.incarnation));
   }else h.ret(h.c(1));
  });
  derivations.push({kind:"replace-function-with-delegate",name:old,before:parent[old],after:bodies[old],retained_as:previous,retained_body:bodies[previous]});
 }
 make("typed_saved220_admit",SN,h=>{
  h.guard(h.cmp("eq",h.call("typed_saved219_admit",h.env.s,h.env.node),h.c(1)),["s","node"],"failed",[]);
  h.guard(h.cmp("eq",h.call("typed_saved220_root",h.env.s,h.env.node),h.c(1)),["s","node"],"unsupported",[h.env.s]);h.ret(h.c(1));
  h.block("unsupported",[S]);h.ret(h.call("terror",h.env.s,h.c(7)));h.block("failed",[]);h.ret(h.c(0));
 },"none");
 make("typed_saved220_audit_private",[S],h=>{
  h.bind("cap",h.call("so_uget",h.env.s,h.c(16)));h.guard(h.cmp("le",h.env.cap,h.c(65536)),["s","cap"],"bad",[]);
  h.jump("loop",[h.env.s,h.env.cap,h.c(1)]);const a=[S,U("cap"),U("index")];h.block("loop",a);
  h.branch(h.cmp("le",h.env.index,h.env.cap),"row",Object.values(h.env),"done",[]);h.block("row",a);
  h.bind("row",h.call("so_slot_at",h.env.s,h.c(5),h.env.index));
  h.branch(h.cmp("eq",h.ug(h.env.row,8),h.c(1)),"live",Object.values(h.env),"next",[h.env.s,h.env.cap,h.env.index]);
  h.block("live",[...a,U("row")]);h.bind("meta",h.call("typed_saved220_hold",h.env.s,h.ug(h.env.row,56)));
  h.branch(h.cmp("ne",h.env.meta,h.c(0)),"saved",Object.values(h.env),"next",[h.env.s,h.env.cap,h.env.index]);
  h.block("saved",[...a,U("row"),U("meta")]);h.bind("token",h.call("so_handle",h.c(5),h.env.index,h.ug(h.env.row)));
  h.guard(h.cmp("eq",h.call("typed_saved220_snapshot",h.env.s,h.env.token),h.env.meta));
  h.bind("p",h.call("dptr",h.env.s,h.get(h.env.meta,32)));h.bind("refs",h.get(h.env.p,336));h.guard(h.cmp("lt",h.env.refs,h.c(4294967295)));
  h.put(h.env.p,336,h.add(h.env.refs,h.c(1)));h.jump("next",[h.env.s,h.env.cap,h.env.index]);
  h.block("next",a);h.jump("loop",[h.env.s,h.env.cap,h.add(h.env.index,h.c(1))]);h.block("done",[]);h.ret(h.c(0));
  h.block("bad",[]);h.ret(h.c(9));
 },"none");
 make("typed_saved220_create",SN,h=>{
  h.guard(h.cmp("eq",h.call("typed_saved220_admit",h.env.s,h.env.node),h.c(1)),["s","node"],"failed",[]);
  h.guard(h.cmp("eq",h.call("storage_capacity",h.env.s,h.c(5),h.c(0)),h.c(1)),["s","node"],"failed",[]);
  h.bind("meta",h.call("alloc",h.env.s,h.c(BYTES)));h.guard(h.cmp("ne",h.env.meta,h.c(0)),["s","node","meta"],"failed",[]);
  h.bind("hold",h.call("getw",h.env.s,h.c(80)));h.bind("uid",h.word(h.env.node,320));
  h.guard(h.cmp("eq",h.call("typed_saved220_private_retain",h.env.s,h.env.node,h.env.uid),h.c(1)),["s","node","meta","hold","uid"],"failed",[]);
  h.bind("handle",h.call("so_slot_new",h.env.s,h.c(5)));h.bind("row",h.call("so_slot_lookup",h.env.s,h.c(5),h.env.handle));req(h,h.cmp("ne",h.env.row,h.c(0)));
  h.bind("tr",h.call("so_tensor_live",h.env.s,h.word(h.env.node,192)));req(h,h.cmp("ne",h.env.tr,h.c(0)));
  h.up(h.env.row,16,h.word(h.env.node,216));h.up(h.env.row,24,h.word(h.env.node,224));h.up(h.env.row,32,h.call("tversion",h.env.s,h.env.node));
  h.up(h.env.row,40,h.word(h.env.node,232));h.up(h.env.row,48,h.ug(h.env.tr,40));h.up(h.env.row,56,h.env.hold);
  for(const [f,v]of [[0,MAGIC],[8,1],[16,1],[72,BYTES]])h.put(h.env.meta,f,h.c(v));
  h.put(h.env.meta,24,h.env.handle);h.put(h.env.meta,32,h.env.node);h.put(h.env.meta,40,h.env.uid);h.put(h.env.meta,48,h.ug(h.env.row,32));
  h.put(h.env.meta,56,h.word(h.env.node,216));h.put(h.env.meta,64,h.word(h.env.node,224));h.put(h.env.meta,80,h.word(h.env.node,576));h.put(h.env.meta,88,h.word(h.env.node,0));
  for(let f=96;f<BYTES;f+=8)h.put(h.env.meta,f,h.c(0));
  req(h,h.cmp("eq",h.call("typed_saved220_snapshot",h.env.s,h.env.handle),h.env.meta),["s","node","handle"]);
  req(h,h.cmp("eq",h.call("typed_saved220_root",h.env.s,h.env.node),h.c(1)),["s","handle"]);h.ret(h.env.handle);
  h.block("failed",[]);h.ret(h.c(0));
 },"terror");
 make("typed_saved220_checked",SH,h=>{
  h.bind("meta",h.call("typed_saved220_snapshot",h.env.s,h.env.handle));req(h,h.cmp("ne",h.env.meta,h.c(0)));
  req(h,h.cmp("eq",h.call("typed_saved220_root",h.env.s,h.get(h.env.meta,32)),h.c(1)));
  h.guard(h.cmp("eq",h.call("graph_saved_check",h.env.s,h.env.handle),h.c(1)),["s","meta"],"failed",[]);
  h.ret(h.env.meta);h.block("failed",[]);h.ret(h.c(0));
 },"terror");
 derive("typed_saved220_publish","retained_publish_original",[["\"function\":\"valid\"","\"function\":\"typed_saved220_root\""]]);
 make("typed_saved220_unpack",SH,h=>{
  h.bind("meta",h.call("typed_saved220_checked",h.env.s,h.env.handle));h.guard(h.cmp("ne",h.env.meta,h.c(0)),["s","meta"],"failed",[]);
  h.bind("node",h.get(h.env.meta,32));h.bind("word",h.word(h.env.node,200));
  h.branch(h.cmp("eq",h.env.word,h.c(0)),"republish",[h.env.s,h.env.node],"existing",[h.env.s,h.env.node,h.env.word]);
  h.block("republish",SN);h.ret(h.call("typed_saved220_publish",h.env.s,h.env.node));
  h.block("existing",[...SN,U("word")]);req(h,h.cmp("gt",h.call("native_softmin_protocol_public_count",h.env.word),h.c(0)),["s","node"]);
  h.ret(h.call("native_softmin_protocol_public_acquire",h.env.s,h.env.node,h.c(1)));
  h.block("failed",[]);h.ret(h.c(0));
 },"terror");
 make("typed_saved220_release",SH,h=>{
  h.bind("meta",h.call("typed_saved220_snapshot",h.env.s,h.env.handle));req(h,h.cmp("ne",h.env.meta,h.c(0)));
  h.bind("hold",h.ug(h.call("so_saved_live",h.env.s,h.env.handle),56));
  h.guard(h.cmp("eq",h.call("typed_saved220_private_release",h.env.s,h.get(h.env.meta,32),h.get(h.env.meta,40)),h.c(1)),["s","handle","hold"],"failed",[]);
  req(h,h.cmp("eq",h.call("so_slot_drop",h.env.s,h.c(5),h.env.handle),h.c(0)),["s","hold"]);
  h.guard(h.cmp("eq",h.call("hold_release",h.env.s,h.env.hold),h.c(1)),["s"],"failed",[]);
  h.ret(h.c(1));h.block("failed",[]);h.ret(h.c(0));
 },"terror");
 // Collection belongs at the public command boundary. Generic Saved release
 // is itself called by graph collection, so it must never recurse into GC.
 make("typed_saved220_collect_release",SH,h=>{
  h.guard(h.cmp("eq",h.call("typed_saved220_release",h.env.s,h.env.handle),h.c(1)),["s"],"failed",[]);
  h.ret(h.call("graph_collect",h.env.s));h.block("failed",[]);h.ret(h.c(0));
 },"none");
 make("typed_saved220_audit_hold",[S,U("hold"),U("legacy_bytes")],h=>{
  h.bind("old",h.call("typed_saved219_audit_hold",h.env.s,h.env.hold,h.env.legacy_bytes));
  h.branch(h.cmp("ne",h.env.old,h.c(0)),"old",[h.env.old],"new",[h.env.s,h.env.hold]);h.block("old",[U("pointer")]);h.ret(h.env.pointer);
  h.block("new",[S,U("hold")]);h.bind("meta",h.call("typed_saved220_hold",h.env.s,h.env.hold));h.guard(h.cmp("ne",h.env.meta,h.c(0)));
  h.guard(h.cmp("eq",h.call("typed_saved220_snapshot",h.env.s,h.get(h.env.meta,24)),h.env.meta));h.ret(h.env.meta);
 });
 make("typed_saved220_borrowed_row",[S,U("kind"),U("row")],h=>{
  h.guard(h.cmp("eq",h.env.kind,h.c(5)));h.bind("meta",h.call("typed_saved220_hold",h.env.s,h.ug(h.env.row,56)));h.guard(h.cmp("ne",h.env.meta,h.c(0)));
  h.bind("token",h.get(h.env.meta,24));h.guard(h.cmp("eq",h.call("so_saved_live",h.env.s,h.env.token),h.env.row));
  h.guard(h.cmp("eq",h.call("typed_saved220_snapshot",h.env.s,h.env.token),h.env.meta));h.ret(h.c(1));
 });
 // Compatibility release chooses the distinct format; the entire old release
 // is delegated for every legacy Saved, including null. No borrowed handle is
 // ever passed to legacy Storage/Version decrements.
 derive("typed_saved220_previous_release","saved_release",[]);
 make("saved_release",SH,h=>{
  h.bind("meta",h.call("typed_saved220_snapshot",h.env.s,h.env.handle));
  h.branch(h.cmp("ne",h.env.meta,h.c(0)),"current",[h.env.s,h.env.handle],"previous",[h.env.s,h.env.handle]);
  for(const [block,callee]of [["current","typed_saved220_release"],["previous","typed_saved220_previous_release"]]){h.block(block,SH);h.ret(h.call(callee,h.env.s,h.env.handle));}
 },"none");
 derivations.push({kind:"replace-function-with-delegate",name:"saved_release",before:parent.saved_release,after:bodies.saved_release,retained_as:"typed_saved220_previous_release",retained_body:bodies.typed_saved220_previous_release});
 replace("optimizer_audit",[[
  "block b31(v241:mutbuf,v246:u64)\n  v408:u64 = const() {\"value\":1}\n  jump b45(v241,v408,v246)\n",
  "block b31(v241:mutbuf,v246:u64)\n  sv220_zero:u64 = const() {\"value\":0}\n  sv220_clean:bool = compare.eq(v246,sv220_zero)\n  branch sv220_clean sv220_private(v241) sv220_finish(v241,v246)\nblock sv220_private(sv220_s:mutbuf)\n  sv220_error:u64 = call(sv220_s) {\"function\":\"typed_saved220_audit_private\"}\n  jump sv220_finish(sv220_s,sv220_error)\nblock sv220_finish(sv220_fs:mutbuf,sv220_fe:u64)\n  v408:u64 = const() {\"value\":1}\n  jump b45(sv220_fs,v408,sv220_fe)\n"
 ]]);
 replace("so_audit_records",[[
  "block b27(v207:mutbuf,v208:u64,v209:u64,v210:u64)\n",
  "block b27(sv220_as:mutbuf,sv220_ak:u64,sv220_ai:u64,sv220_ar:u64)\n  sv220_borrowed:u64 = call(sv220_as,sv220_ak,sv220_ar) {\"function\":\"typed_saved220_borrowed_row\"}\n  sv220_one:u64 = const() {\"value\":1}\n  sv220_skip:bool = compare.eq(sv220_borrowed,sv220_one)\n  branch sv220_skip b31(sv220_as,sv220_ak,sv220_ai,sv220_ar) sv220_owned(sv220_as,sv220_ak,sv220_ai,sv220_ar)\nblock sv220_owned(v207:mutbuf,v208:u64,v209:u64,v210:u64)\n"
 ],["v389:u64 = call(v369,v387,v388) {\"function\":\"typed_saved219_audit_hold\"}","v389:u64 = call(v369,v387,v388) {\"function\":\"typed_saved220_audit_hold\"}"]]);
 derive("typed_saved220_emit_response","typed_saved219_emit_response",[["{\"value\":219}","{\"value\":220}"]]);
 let command=parent.typed_saved219_command.replaceAll("typed_saved219_","typed_saved220_");
 command=exact(command,'"function":"saved_release"','"function":"typed_saved220_collect_release"');
 command=exact(command,"  v65:u64 = const() {\"value\":8}\n  v66:u64 = call(unpack_s,v65) {\"function\":\"getw\"}\n","");
 command=exact(command,"  v68:u64 = call(unpack_s,v67,v66) {\"function\":\"rankn_created_result\"}\n","");
 command=exact(command,"call(unpack_s,unpack_o,unpack_at,v68,v69)","call(unpack_s,unpack_o,unpack_at,v67,v69)");
 bodies.typed_saved220_command=command;derivations.push({kind:"new-derived-function",name:"typed_saved220_command",parent:"typed_saved219_command",before:parent.typed_saved219_command,after:command,changes:["wire-specific callees","unpack returns acquired original public handle, not new-descriptor publication"]});
 derive("typed_saved220_previous_command","command",[]);
 make("command",[U("r","readbuf"),U("o","mutbuf"),S,U("rec"),U("at"),U("floor")],h=>{
  h.branch(h.cmp("eq",h.call("getr",h.env.r,h.env.rec),h.c(220)),"current",Object.values(h.env),"previous",Object.values(h.env));
  for(const [block,callee]of [["current","typed_saved220_command"],["previous","typed_saved220_previous_command"]]){h.block(block,[U("r","readbuf"),U("o","mutbuf"),S,U("rec"),U("at"),U("floor")]);h.ret(h.call(callee,...Object.values(h.env)));}
 },"none");
 derivations.push({kind:"replace-function-with-delegate",name:"command",before:parent.command,after:bodies.command,retained_as:"typed_saved220_previous_command",retained_body:bodies.typed_saved220_previous_command});
 return {bodies,derivations,format:{wire:220,version:1,actions:{create:1,check:2,unpack:3,release:4},magic:MAGIC.toString(),hold_bytes:BYTES,rank:[0,64],dtypes:[0,1,2,4,5,6],max_numel:262144,max_storage_bytes:1073741824,max_offset_bytes:1073741824,scope:"original-noAD-root",saved_owns:"one private original Tensor reference (descriptor312 and208)",saved_storage_version:"borrowed through retained Tensor row",unpack:"same descriptor and UID; acquire public reference or republish a fresh public token after all prior public handles are released",autograd_restoration:false}};
};
