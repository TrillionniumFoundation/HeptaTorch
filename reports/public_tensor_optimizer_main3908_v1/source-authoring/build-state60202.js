function buildOptimizerImport60202(I,U) {
"use strict";
 function make(name,signature){
  let next=0,blocks=[],active=null;const fresh=p=>(p||"v")+(next++),fmt=x=>x.map(a=>a.name+":"+a.type).join(",");
  const args=spec=>Object.entries(spec).map(([key,type])=>({key,type,name:fresh(key+"_")})),first=args(signature);
  function block(label,spec,emit){
   const ps=label==="start"?first:args(spec);active={label,params:ps,lines:[],terminated:false};
   const B={
    value(type,op,a=[],meta=null){if(active.terminated)throw Error("after terminator");const v={name:fresh("v"),type};active.lines.push("  "+v.name+":"+type+" = "+op+"("+a.map(x=>x.name).join(",")+")"+(meta?" "+JSON.stringify(meta):""));return v;},
    constant(x,t="u64"){return this.value(t,"const",[],{value:x});},call(n,a,t="u64"){return this.value(t,"call",a,{function:n});},
    add(a,b){return this.value("u64","int.add.wrap",[a,b]);},mul(a,b){return this.value("u64","int.mul.wrap",[a,b]);},
    eq(a,b){return this.value("bool","compare.eq",[a,b]);},ne(a,b){return this.value("bool","compare.ne",[a,b]);},
    lt(a,b){return this.value("bool","compare.lt",[a,b]);},le(a,b){return this.value("bool","compare.le",[a,b]);},
    and(a,b){return this.value("bool","bool.and",[a,b]);},or(a,b){return this.value("bool","bool.or",[a,b]);},
    select(c,a,b){return this.value(a.type,"select",[c,a,b]);},
    end(t){if(active.terminated)throw Error("two terminators");active.lines.push("  "+t);active.terminated=true;},
    jump(n,a){this.end("jump "+n+"("+a.map(x=>x.name).join(",")+")");},
    branch(c,a,x,b,y){this.end("branch "+c.name+" "+a+"("+x.map(v=>v.name).join(",")+") "+b+"("+y.map(v=>v.name).join(",")+")");},
    ret(v){this.end("ret("+v.name+")");}
   };
   emit(B,Object.fromEntries(ps.map(x=>[x.key,x])));
   if(!active.terminated)throw Error("missing terminator "+label);blocks.push(active);active=null;
  }
  return{block,finish(){return "fn "+name+"("+fmt(first)+") -> (u64) effects(read,write,trap) entry(start)\n"+blocks.map(b=>"block "+b.label+"("+fmt(b.params)+")\n"+b.lines.join("\n")+"\n").join("")+"end\n";}};
 }
const checks=[],need=(v,m)=>{if(!v)throw Error(m);checks.push({label:m,pass:true});};
need(I.opcode_census.opcode===60202&&I.opcode_census.hits.length===0,"new opcode absent from complete parent64");
const before=I.config.complete_sources,edits=[];
function edit(role,oldText,newText){const old=after[role];need(old.split(oldText).length===2,"unique complete "+role+" coordinate");after[role]=old.replace(oldText,newText);edits.push({role,oldText,newText,before:U.identity(old),after:U.identity(after[role])});}
const after={...before};
const F=make("optimizer_state60202_command",{q:"readbuf",o:"mutbuf",s:"mutbuf",rec:"u64",at:"u64",floor:"u64"});
const read=(b,e,ptr,n=0)=>b.call("getw",[e.s,n?b.add(ptr,b.constant(n)):ptr]);
const rr=(b,e,ptr,n=0)=>b.call("getr",[e.q,n?b.add(ptr,b.constant(n)):ptr]);
const pack=(spec,e)=>Object.keys(spec).map(k=>e[k]);
const base={q:"readbuf",o:"mutbuf",s:"mutbuf",at:"u64",floor:"u64",handle:"u64",algorithm:"u64",group:"u64",occurrence:"u64",mask:"u64",offset:"u64"};
F.block("start",{},(b,e)=>{
 const words=[];for(let i=1;i<8;i++)words.push(rr(b,e,e.rec,8*i));
 const [handle,algorithm,group,occurrence,mask,offset,reserved]=words;
 const kind=b.or(b.eq(algorithm,b.constant(0)),b.eq(algorithm,b.constant(2)));
 b.branch(b.and(kind,b.eq(reserved,b.constant(0))),"selectBlob",[e.q,e.o,e.s,e.at,e.floor,handle,algorithm,group,occurrence,mask,offset],"refuse",[e.o,e.s,e.at]);
});
F.block("selectBlob",base,(b,e)=>b.branch(b.eq(e.algorithm,b.constant(0)),"sgdBlob",pack(base,e),"adamBlob",pack(base,e)));
F.block("sgdBlob",base,(b,e)=>{
 const blob=b.call("optimizer_blob",[e.s,e.handle]);
 b.branch(b.ne(blob,b.constant(0)),"payload",[...pack(base,e),blob],"failed",[e.o,e.s,e.at]);
});
F.block("adamBlob",base,(b,e)=>{
 const blob=b.call("adam_scalar64_blob",[e.s,e.handle]);
 b.branch(b.ne(blob,b.constant(0)),"adamTag",[...pack(base,e),blob],"failed",[e.o,e.s,e.at]);
});
const withBlob={...base,blob:"u64"};
F.block("adamTag",withBlob,(b,e)=>b.branch(b.eq(read(b,e,e.blob,16),b.constant(258)),"payload",pack(withBlob,e),"refuse",[e.o,e.s,e.at]));
F.block("payload",withBlob,(b,e)=>{
 const ok=b.call("optimizer_payload",[e.q,e.s,e.offset,b.constant(32),e.floor]);
 b.branch(b.ne(ok,b.constant(0)),"occurrenceKind",pack(withBlob,e),"failed",[e.o,e.s,e.at]);
});
F.block("occurrenceKind",withBlob,(b,e)=>b.branch(b.eq(e.algorithm,b.constant(0)),"sgdOccurrence",pack(withBlob,e),"adamOccurrence",pack(withBlob,e)));
for(const [label,fn]of [["sgdOccurrence","optimizer_occurrence"],["adamOccurrence","owned_adam_occurrence"]]) F.block(label,withBlob,(b,e)=>{
 const occurrence=b.call(fn,[e.s,e.blob,e.group,e.occurrence]);
 b.branch(b.ne(occurrence,b.constant(0)),"keyKind",[e.q,e.o,e.s,e.at,e.algorithm,e.group,e.mask,e.offset,e.blob,occurrence],"failed",[e.o,e.s,e.at]);
});
const keyInput={q:"readbuf",o:"mutbuf",s:"mutbuf",at:"u64",algorithm:"u64",group:"u64",mask:"u64",offset:"u64",blob:"u64",occurrence:"u64"};
F.block("keyKind",keyInput,(b,e)=>b.branch(b.eq(e.algorithm,b.constant(0)),"sgdKey",pack(keyInput,e),"adamKey",pack(keyInput,e)));
F.block("sgdKey",keyInput,(b,e)=>{
 const key=b.call("optimizer_key",[e.s,e.blob,e.occurrence]),maskOK=b.or(b.eq(e.mask,b.constant(0)),b.eq(e.mask,b.constant(1)));
 b.branch(b.ne(key,b.constant(0)),"mask",[e.q,e.o,e.s,e.at,e.algorithm,e.mask,e.offset,key,maskOK],"failed",[e.o,e.s,e.at]);
});
F.block("adamKey",keyInput,(b,e)=>{
 const key=b.call("owned_adam_key",[e.s,e.blob,e.occurrence]);
 b.branch(b.ne(key,b.constant(0)),"adamMask",[...pack(keyInput,e),key],"failed",[e.o,e.s,e.at]);
});
F.block("adamMask",{...keyInput,key:"u64"},(b,e)=>{
 const gp=b.call("owned_adam_group_at",[e.s,e.blob,e.group]),flag=read(b,e,gp,40);
 const expected=b.select(b.eq(flag,b.constant(0)),b.constant(14),b.constant(30));
 const ok=b.or(b.eq(e.mask,b.constant(0)),b.eq(e.mask,expected));
 b.jump("mask",[e.q,e.o,e.s,e.at,e.algorithm,e.mask,e.offset,e.key,ok]);
});
const body={q:"readbuf",o:"mutbuf",s:"mutbuf",at:"u64",algorithm:"u64",mask:"u64",offset:"u64",key:"u64"};
F.block("mask",{...body,valid:"bool"},(b,e)=>b.branch(e.valid,"beginValidate",pack(body,e),"refuse",[e.o,e.s,e.at]));
F.block("beginValidate",body,(b,e)=>{
 const parameter=read(b,e,e.key),pointer=b.call("dptr",[e.s,parameter]);
 const f32=b.eq(b.call("tensor_dtype",[e.s,parameter]),b.constant(0));
 b.branch(f32,"field",[...pack(body,e),pointer,b.constant(0)],"refuse",[e.o,e.s,e.at]);
});
const loop={...body,parameter:"u64",field:"u64"};
const count=(b,e)=>b.select(b.eq(e.mask,b.constant(0)),b.constant(0),b.select(b.eq(e.algorithm,b.constant(0)),b.constant(1),b.select(b.eq(e.mask,b.constant(30)),b.constant(4),b.constant(3))));
F.block("field",loop,(b,e)=>b.branch(b.lt(e.field,b.constant(4)),"fieldHandle",pack(loop,e),"retainBegin",pack(body,e)));
F.block("fieldHandle",loop,(b,e)=>{
 const handle=rr(b,e,b.add(e.offset,b.mul(e.field,b.constant(8))));
 b.branch(b.lt(e.field,count(b,e)),"present",[...pack(loop,e),handle],"absent",[...pack(loop,e),handle]);
});
F.block("absent",{...loop,handle:"u64"},(b,e)=>b.branch(b.eq(e.handle,b.constant(0)),"nextField",pack(loop,e),"refuse",[e.o,e.s,e.at]));
F.block("present",{...loop,handle:"u64"},(b,e)=>{
 const node=b.call("public_node",[e.s,e.handle]);
 b.branch(b.ne(node,b.constant(0)),"tensor",[...pack(loop,e),node],"failed",[e.o,e.s,e.at]);
});
const tensor={...loop,node:"u64"};
F.block("tensor",tensor,(b,e)=>{
 const ptr=b.call("dptr",[e.s,e.node]),nograd=b.eq(read(b,e,ptr,40),b.constant(0)),f32=b.eq(b.call("tensor_dtype",[e.s,e.node]),b.constant(0));
 const distinct=b.ne(e.node,read(b,e,e.key)),ok=b.and(b.and(nograd,f32),distinct);
 b.branch(ok,"prior",[...pack(tensor,e),ptr,b.constant(0)],"refuse",[e.o,e.s,e.at]);
});
const prior={...tensor,pointer:"u64",previous:"u64"};
F.block("prior",prior,(b,e)=>b.branch(b.lt(e.previous,e.field),"comparePrior",pack(prior,e),"shapeKind",[...pack(tensor,e),e.pointer]));
F.block("comparePrior",prior,(b,e)=>{
 const handle=rr(b,e,b.add(e.offset,b.mul(e.previous,b.constant(8)))),node=b.call("public_node",[e.s,handle]);
 b.branch(b.and(b.ne(node,b.constant(0)),b.ne(node,e.node)),"nextPrior",pack(prior,e),"refuse",[e.o,e.s,e.at]);
});
F.block("nextPrior",prior,(b,e)=>b.jump("prior",[...pack(tensor,e),e.pointer,b.add(e.previous,b.constant(1))]));
const shape={...tensor,pointer:"u64"};
F.block("shapeKind",shape,(b,e)=>b.branch(b.and(b.eq(e.algorithm,b.constant(2)),b.eq(e.field,b.constant(0))),"scalarShape",pack(shape,e),"momentShape",pack(shape,e)));
F.block("scalarShape",shape,(b,e)=>b.branch(b.and(b.eq(read(b,e,e.pointer),b.constant(0)),b.eq(read(b,e,e.pointer,8),b.constant(1))),"nextField",pack(loop,e),"refuse",[e.o,e.s,e.at]));
F.block("momentShape",shape,(b,e)=>{
 const rank=read(b,e,e.parameter),same=b.eq(rank,read(b,e,e.pointer)),bounded=b.le(rank,b.constant(4));
 b.branch(b.and(same,bounded),"dimension",[...pack(shape,e),rank,b.constant(0)],"refuse",[e.o,e.s,e.at]);
});
const dims={...shape,rank:"u64",dimension:"u64"};
F.block("dimension",dims,(b,e)=>b.branch(b.lt(e.dimension,e.rank),"dimensionValue",pack(dims,e),"nextField",pack(loop,e)));
F.block("dimensionValue",dims,(b,e)=>{
 const delta=b.add(b.constant(96),b.mul(e.dimension,b.constant(8)));
 const left=read(b,e,b.add(e.pointer,delta)),right=read(b,e,b.add(e.parameter,delta));
 b.branch(b.eq(left,right),"nextDimension",pack(dims,e),"refuse",[e.o,e.s,e.at]);
});
F.block("nextDimension",dims,(b,e)=>b.jump("dimension",[...pack(shape,e),e.rank,b.add(e.dimension,b.constant(1))]));
F.block("nextField",loop,(b,e)=>b.jump("field",[...pack(body,e),e.parameter,b.add(e.field,b.constant(1))]));

F.block("retainBegin",body,(b,e)=>b.branch(b.ne(e.mask,b.constant(0)),"retainParameter",pack(body,e),"releaseBegin",pack(body,e)));
F.block("retainParameter",body,(b,e)=>{
 const ok=b.call("private_tensor_retain",[e.s,read(b,e,e.key),read(b,e,e.key,8)]);
 b.branch(b.ne(ok,b.constant(0)),"retainField",[...pack(body,e),b.constant(0)],"failed",[e.o,e.s,e.at]);
});
const reference={...body,field:"u64"};
F.block("retainField",reference,(b,e)=>b.branch(b.lt(e.field,count(b,e)),"retainValue",pack(reference,e),"releaseBegin",pack(body,e)));
F.block("retainValue",reference,(b,e)=>{
 const handle=rr(b,e,b.add(e.offset,b.mul(e.field,b.constant(8)))),node=b.call("public_node",[e.s,handle]),ptr=b.call("dptr",[e.s,node]),inc=read(b,e,ptr,320);
 const ok=b.call("private_tensor_retain",[e.s,node,inc]);
 b.branch(b.ne(ok,b.constant(0)),"retainNext",pack(reference,e),"failed",[e.o,e.s,e.at]);
});
F.block("retainNext",reference,(b,e)=>b.jump("retainField",[...pack(body,e),b.add(e.field,b.constant(1))]));
F.block("releaseBegin",body,(b,e)=>{
 const oldMask=read(b,e,e.key,24),oldCount=b.select(b.eq(oldMask,b.constant(0)),b.constant(0),b.select(b.eq(e.algorithm,b.constant(0)),b.constant(1),b.select(b.eq(oldMask,b.constant(30)),b.constant(4),b.constant(3))));
 b.branch(b.ne(oldMask,b.constant(0)),"releaseParameter",[...pack(body,e),oldCount],"writeBegin",pack(body,e));
});
const old={...body,oldCount:"u64"};
F.block("releaseParameter",old,(b,e)=>{
 const ok=b.call("private_tensor_release",[e.s,read(b,e,e.key),read(b,e,e.key,8)]);
 b.branch(b.ne(ok,b.constant(0)),"releaseField",[...pack(old,e),b.constant(0)],"failed",[e.o,e.s,e.at]);
});
const release={...old,field:"u64"};
F.block("releaseField",release,(b,e)=>b.branch(b.lt(e.field,e.oldCount),"releaseValue",pack(release,e),"writeBegin",pack(body,e)));
F.block("releaseValue",release,(b,e)=>{
 const slot=b.add(e.key,b.add(b.constant(32),b.mul(e.field,b.constant(16)))),node=read(b,e,slot),inc=read(b,e,slot,8);
 const ok=b.call("private_tensor_release",[e.s,node,inc]);
 b.branch(b.ne(ok,b.constant(0)),"releaseNext",pack(release,e),"failed",[e.o,e.s,e.at]);
});
F.block("releaseNext",release,(b,e)=>b.jump("releaseField",[...pack(old,e),b.add(e.field,b.constant(1))]));
F.block("writeBegin",body,(b,e)=>b.jump("writeField",[...pack(body,e),b.constant(0)]));
F.block("writeField",reference,(b,e)=>{
 const maximum=b.select(b.eq(e.algorithm,b.constant(0)),b.constant(1),b.constant(4));
 b.branch(b.lt(e.field,maximum),"writeSelect",pack(reference,e),"writeMask",pack(body,e));
});
F.block("writeSelect",reference,(b,e)=>b.branch(b.lt(e.field,count(b,e)),"writePresent",pack(reference,e),"writeAbsent",pack(reference,e)));
F.block("writePresent",reference,(b,e)=>{
 const handle=rr(b,e,b.add(e.offset,b.mul(e.field,b.constant(8)))),node=b.call("public_node",[e.s,handle]),ptr=b.call("dptr",[e.s,node]),inc=read(b,e,ptr,320);
 b.jump("writePair",[...pack(reference,e),node,inc]);
});
F.block("writeAbsent",reference,(b,e)=>b.jump("writePair",[...pack(reference,e),b.constant(0),b.constant(0)]));
F.block("writePair",{...reference,node:"u64",incarnation:"u64"},(b,e)=>{
 const slot=b.add(e.key,b.add(b.constant(32),b.mul(e.field,b.constant(16))));
 b.call("putw",[e.s,slot,e.node]);b.call("putw",[e.s,b.add(slot,b.constant(8)),e.incarnation]);
 b.jump("writeField",[...pack(body,e),b.add(e.field,b.constant(1))]);
});
F.block("writeMask",body,(b,e)=>{
 b.call("putw",[e.s,b.add(e.key,b.constant(24)),e.mask]);
 const ok=b.call("graph_collect",[e.s]);b.jump("emit",[e.o,e.s,e.at,ok]);
});
F.block("refuse",{o:"mutbuf",s:"mutbuf",at:"u64"},(b,e)=>{b.call("terror",[e.s,b.constant(7)]);b.jump("emit",[e.o,e.s,e.at,b.constant(0)]);});
F.block("failed",{o:"mutbuf",s:"mutbuf",at:"u64"},(b,e)=>b.jump("emit",[e.o,e.s,e.at,b.constant(0)]));
F.block("emit",{o:"mutbuf",s:"mutbuf",at:"u64",value:"u64"},(b,e)=>{
 const error=read(b,e,b.constant(0)),zero=b.constant(0),value=b.select(b.eq(error,zero),e.value,zero);
 b.call("putw",[e.o,e.at,b.constant(60202)]);b.call("putw",[e.o,b.add(e.at,b.constant(8)),error]);
 b.call("putw",[e.o,b.add(e.at,b.constant(16)),value]);b.call("putw",[e.o,b.add(e.at,b.constant(24)),zero]);
 b.ret(b.add(e.at,b.constant(32)));
});
after.state_import=F.finish();
edit("router","  branch v8 selected(v0,v1,v2,v3,v4,v5) previous(v0,v1,v2,v3,v4,v5)\n",
"  branch v8 selected(v0,v1,v2,v3,v4,v5) importSelect(v0,v1,v2,v3,v4,v5,v6)\n");
edit("router","block previous(v16:readbuf,v17:mutbuf,v18:mutbuf,v19:u64,v20:u64,v21:u64)\n",
"block importSelect(iq:readbuf,io:mutbuf,is:mutbuf,ir:u64,ia:u64,im:u64,icode:u64)\n"+
"  iopcode:u64 = const() {\"value\":60202}\n"+
"  imatch:bool = compare.eq(icode,iopcode)\n"+
"  branch imatch importCall(iq,io,is,ir,ia,im) previous(iq,io,is,ir,ia,im)\n"+
"block importCall(cq:readbuf,co:mutbuf,cs:mutbuf,cr:u64,ca:u64,cm:u64)\n"+
"  cresult:u64 = call(cq,co,cs,cr,ca,cm) {\"function\":\"optimizer_state60202_command\"}\n"+
"  ret(cresult)\n"+
"block previous(v16:readbuf,v17:mutbuf,v18:mutbuf,v19:u64,v20:u64,v21:u64)\n");
edit("validate",
"  branch v134 nextGroup(q_114,s_115,blob_116,algorithm_117,count_118,offset_119,width_120,ordinal_121) refuse(s_115)\n",
"  branch v134 nextGroup(q_114,s_115,blob_116,algorithm_117,count_118,offset_119,width_120,ordinal_121) emptyGroup(q_114,s_115,blob_116,algorithm_117,count_118,offset_119,width_120,ordinal_121,v127)\n");
edit("validate","block nextGroup(q_135:readbuf,s_136:mutbuf,blob_137:u64,algorithm_138:u64,count_139:u64,offset_140:u64,width_141:u64,ordinal_142:u64)\n",
"block emptyGroup(eq:readbuf,es:mutbuf,eb:u64,ea:u64,ec:u64,eo:u64,ew:u64,ei:u64,eg:u64)\n"+
"  e64:u64 = const() {\"value\":64}\n"+
"  efp:u64 = int.add.wrap(eg,e64)\n"+
"  ef:u64 = call(es,efp) {\"function\":\"getw\"}\n"+
"  e72:u64 = const() {\"value\":72}\n"+
"  enp:u64 = int.add.wrap(eg,e72)\n"+
"  en:u64 = call(es,enp) {\"function\":\"getw\"}\n"+
"  ee:u64 = int.add.wrap(ef,en)\n"+
"  jump emptyLoop(eq,es,eb,ea,ec,eo,ew,ei,ee,ef)\n"+
"block emptyLoop(lq:readbuf,ls:mutbuf,lb:u64,la:u64,lc:u64,lo:u64,lw:u64,li:u64,le:u64,lf:u64)\n"+
"  lm:bool = compare.lt(lf,le)\n"+
"  branch lm emptyEntry(lq,ls,lb,la,lc,lo,lw,li,le,lf) nextGroup(lq,ls,lb,la,lc,lo,lw,li)\n"+
"block emptyEntry(tq:readbuf,ts:mutbuf,tb:u64,ta:u64,tc:u64,to:u64,tw:u64,ti:u64,te:u64,tf:u64)\n"+
"  t96:u64 = const() {\"value\":96}\n"+
"  t80:u64 = const() {\"value\":80}\n"+
"  t24:u64 = const() {\"value\":24}\n"+
"  tgroups:u64 = call(ts,tb) {\"function\":\"getw\"}\n"+
"  tgs:u64 = int.mul.wrap(tgroups,t80)\n"+
"  th:u64 = int.add.wrap(tb,t96)\n"+
"  tbase:u64 = int.add.wrap(th,tgs)\n"+
"  tid:u64 = int.mul.wrap(tf,t96)\n"+
"  tent:u64 = int.add.wrap(tbase,tid)\n"+
"  tma:u64 = int.add.wrap(tent,t24)\n"+
"  tmask:u64 = call(ts,tma) {\"function\":\"getw\"}\n"+
"  tz:u64 = const() {\"value\":0}\n"+
"  tok:bool = compare.eq(tmask,tz)\n"+
"  tone:u64 = const() {\"value\":1}\n"+
"  tn:u64 = int.add.wrap(tf,tone)\n"+
"  branch tok emptyLoop(tq,ts,tb,ta,tc,to,tw,ti,te,tn) refuse(ts)\n"+
"block nextGroup(q_135:readbuf,s_136:mutbuf,blob_137:u64,algorithm_138:u64,count_139:u64,offset_140:u64,width_141:u64,ordinal_142:u64)\n");
const back={...after};delete back.state_import;
for(const e of [...edits].reverse()){need(back[e.role].split(e.newText).length===2,"unique inverse "+e.role);back[e.role]=back[e.role].replace(e.newText,e.oldText);}
for(const k of Object.keys(before))need(back[k]===before[k],"whole inverse "+k);
need(after.apply===before.apply&&after.command===before.command&&after.alias===before.alias,"three old new-config bodies wholly unchanged");
return {schema:"heptatorch.optimizer-state60202.authored-source.v1",status:"SOURCE_NOT_EXECUTED",
 complete_sources:after,complete_before:before,complete_source_edits:edits,complete_inverse:back,complete_checks:checks,
 input_contract:{opcode:60202,algorithm:[0,2],AdamW_tag:258,payload_handles:4,payload_bytes:32,
   allowed_masks:{SGD:[0,1],AdamW:[0,14,30]},state_dtype:"F32",rank:[0,1,2,3,4],
   group_and_occurrence:"original validators and canonical key",reference_order:"retain all replacement references, release all old references, write exact pairs and mask, original graph_collect",
   prewrite:"all incoming complete field, public lifetime, no-grad, dtype, shape and distinct Tensor identities validated",
   transaction:"original Owner frame rollback on ordinary error, including a later retain/release/collect failure",
   config_mode_change:"only after all states in that group are absent; a single ordinary frame can clear, reconfigure, then rebind existing native state Tensors"},
 actual_Python:false,actual_compiler:false,actual_native:false,old_image_qualification_reused:false};
}
