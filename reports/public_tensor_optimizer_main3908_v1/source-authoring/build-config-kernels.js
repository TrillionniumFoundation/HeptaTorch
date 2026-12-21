function buildOptimizerConfigKernels(oldCommand,U) {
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
 let F=make("optimizer_config60201_validate",{q:"readbuf",s:"mutbuf",blob:"u64",algorithm:"u64",count:"u64",offset:"u64",width:"u64"});
 const carry={q:"readbuf",s:"mutbuf",blob:"u64",algorithm:"u64",count:"u64",offset:"u64",width:"u64",ordinal:"u64"},vals=e=>Object.keys(carry).map(k=>e[k]);
 F.block("start",{},(b,e)=>b.jump("group",[...Object.keys(carry).slice(0,-1).map(k=>e[k]),b.constant(0)]));
 F.block("group",carry,(b,e)=>b.branch(b.lt(e.ordinal,e.count),"row",vals(e),"done",[]));
 F.block("row",carry,(b,e)=>{
  const rowBytes=b.mul(b.add(e.width,b.constant(1)),b.constant(8)),at=b.add(e.offset,b.mul(e.ordinal,rowBytes));
  const ordinal=b.call("getr",[e.q,at]),config=b.add(at,b.constant(8));
  b.branch(b.eq(ordinal,e.ordinal),"field",[...vals(e),config,b.constant(0)],"refuse",[e.s]);
 });
 const fields={...carry,config:"u64",field:"u64"},fv=e=>Object.keys(fields).map(k=>e[k]);
 F.block("field",fields,(b,e)=>b.branch(b.lt(e.field,e.width),"word",fv(e),"structure",vals(e).concat(e.config)));
 F.block("word",fields,(b,e)=>{
  const at=b.add(e.config,b.mul(e.field,b.constant(8))),word=b.call("getr",[e.q,at]);
  b.branch(b.eq(e.algorithm,b.constant(0)),"sgd",[...fv(e),word],"adam",[...fv(e),word]);
 });
 for(const[label,fn]of[["sgd","optimizer_word"],["adam","adam_scalar64_word"]]){
  F.block(label,{...fields,word:"u64"},(b,e)=>{const ok=b.call(fn,[e.s,e.field,e.word]);b.branch(b.ne(ok,b.constant(0)),"nextField",fv(e),"failed",[]);});
 }
 F.block("nextField",fields,(b,e)=>b.jump("field",[...vals(e),e.config,b.add(e.field,b.constant(1))]));
 F.block("structure",{...carry,config:"u64"},(b,e)=>b.branch(b.eq(e.algorithm,b.constant(2)),"amsgrad",[...vals(e),e.config],"nextGroup",vals(e)));
 F.block("amsgrad",{...carry,config:"u64"},(b,e)=>{
  const group=b.add(b.add(e.blob,b.constant(96)),b.mul(e.ordinal,b.constant(80)));
  const oldFlag=b.call("getw",[e.s,b.add(group,b.constant(40))]),newFlag=b.call("getr",[e.q,b.add(e.config,b.constant(40))]);
  b.branch(b.eq(oldFlag,newFlag),"nextGroup",vals(e),"refuse",[e.s]);
 });
 F.block("nextGroup",carry,(b,e)=>b.jump("group",[...Object.keys(carry).slice(0,-1).map(k=>e[k]),b.add(e.ordinal,b.constant(1))]));
 F.block("refuse",{s:"mutbuf"},(b,e)=>b.ret(b.call("terror",[e.s,b.constant(7)])));
 F.block("failed",{},b=>b.ret(b.constant(0)));F.block("done",{},b=>b.ret(b.constant(1)));
 const validate=F.finish();
 F=make("optimizer_config60201_apply",{q:"readbuf",s:"mutbuf",handle:"u64",algorithm:"u64",count:"u64",offset:"u64",minimum:"u64"});
 const input={q:"readbuf",s:"mutbuf",handle:"u64",algorithm:"u64",count:"u64",offset:"u64",minimum:"u64"},iv=e=>Object.keys(input).map(k=>e[k]);
 F.block("start",{},(b,e)=>{
  const countOK=b.and(b.ne(e.count,b.constant(0)),b.le(e.count,b.constant(1024)));
  const kindOK=b.or(b.eq(e.algorithm,b.constant(0)),b.eq(e.algorithm,b.constant(2)));
  b.branch(b.and(countOK,kindOK),"kind",iv(e),"refuse",[e.s]);
 });
 F.block("kind",input,(b,e)=>b.branch(b.eq(e.algorithm,b.constant(0)),"sgd",iv(e),"adam",iv(e)));
 F.block("sgd",input,(b,e)=>{
  const blob=b.call("optimizer_blob",[e.s,e.handle]);
  b.branch(b.ne(blob,b.constant(0)),"ready",[e.q,e.s,blob,e.algorithm,e.count,e.offset,e.minimum,b.constant(6),b.constant(64),b.constant(64)],"failed",[]);
 });
 F.block("adam",input,(b,e)=>{
  const blob=b.call("adam_scalar64_blob",[e.s,e.handle]);
  b.branch(b.ne(blob,b.constant(0)),"adamTag",[...iv(e),blob],"failed",[]);
 });
 F.block("adamTag",{...input,blob:"u64"},(b,e)=>{
  const tag=b.call("getw",[e.s,b.add(e.blob,b.constant(16))]);
  b.branch(b.eq(tag,b.constant(258)),"ready",[e.q,e.s,e.blob,e.algorithm,e.count,e.offset,e.minimum,b.constant(8),b.constant(96),b.constant(80)],"refuse",[e.s]);
 });
 const ready={q:"readbuf",s:"mutbuf",blob:"u64",algorithm:"u64",count:"u64",offset:"u64",minimum:"u64",width:"u64",header:"u64",groupBytes:"u64"},rv=e=>Object.keys(ready).map(k=>e[k]);
 F.block("ready",ready,(b,e)=>{const actual=b.call("getw",[e.s,e.blob]);b.branch(b.eq(actual,e.count),"payload",rv(e),"refuse",[e.s]);});
 F.block("payload",ready,(b,e)=>{
  const bytes=b.mul(b.mul(e.count,b.add(e.width,b.constant(1))),b.constant(8));
  const valid=b.call("optimizer_payload",[e.q,e.s,e.offset,bytes,e.minimum]);
  b.branch(b.ne(valid,b.constant(0)),"validate",rv(e),"failed",[]);
 });
 F.block("validate",ready,(b,e)=>{
  const valid=b.call("optimizer_config60201_validate",[e.q,e.s,e.blob,e.algorithm,e.count,e.offset,e.width]);
  b.branch(b.ne(valid,b.constant(0)),"writeGroup",[...rv(e),b.constant(0)],"failed",[]);
 });
 const loop={...ready,ordinal:"u64"},lv=e=>Object.keys(loop).map(k=>e[k]);
 F.block("writeGroup",loop,(b,e)=>b.branch(b.lt(e.ordinal,e.count),"writeBegin",lv(e),"done",[]));
 F.block("writeBegin",loop,(b,e)=>{
  const group=b.add(b.add(e.blob,e.header),b.mul(e.ordinal,e.groupBytes));
  const rowBytes=b.mul(b.add(e.width,b.constant(1)),b.constant(8));
  const config=b.add(b.add(e.offset,b.mul(e.ordinal,rowBytes)),b.constant(8));
  b.jump("writeField",[...lv(e),group,config,b.constant(0)]);
 });
 const wf={...loop,group:"u64",config:"u64",field:"u64"},wv=e=>Object.keys(wf).map(k=>e[k]);
 F.block("writeField",wf,(b,e)=>b.branch(b.lt(e.field,e.width),"writeWord",wv(e),"nextGroup",lv(e)));
 F.block("writeWord",wf,(b,e)=>{
  const offset=b.mul(e.field,b.constant(8)),value=b.call("getr",[e.q,b.add(e.config,offset)]);
  b.call("putw",[e.s,b.add(e.group,offset),value]);
  b.jump("writeField",[...lv(e),e.group,e.config,b.add(e.field,b.constant(1))]);
 });
 F.block("nextGroup",loop,(b,e)=>b.jump("writeGroup",[...rv(e),b.add(e.ordinal,b.constant(1))]));
 F.block("refuse",{s:"mutbuf"},(b,e)=>b.ret(b.call("terror",[e.s,b.constant(7)])));
 F.block("failed",{},b=>b.ret(b.constant(0)));F.block("done",{},b=>b.ret(b.constant(1)));
 const apply=F.finish();
 F=make("optimizer_config60201_command",{r:"readbuf",o:"mutbuf",s:"mutbuf",rec:"u64",at:"u64",floor:"u64"});
 F.block("start",{},(b,e)=>{
  const values=[];for(let i=1;i<8;i++)values.push(b.call("getr",[e.r,b.add(e.rec,b.constant(i*8))]));
  const z=b.constant(0),a=b.eq(values[4],z),c=b.eq(values[5],z),d=b.eq(values[6],z);
  b.branch(b.and(b.and(a,c),d),"apply",[e.r,e.o,e.s,e.at,e.floor,...values.slice(0,4)],"refuse",[e.o,e.s,e.at]);
 });
 F.block("apply",{r:"readbuf",o:"mutbuf",s:"mutbuf",at:"u64",floor:"u64",handle:"u64",algorithm:"u64",count:"u64",offset:"u64"},(b,e)=>{
  const result=b.call("optimizer_config60201_apply",[e.r,e.s,e.handle,e.algorithm,e.count,e.offset,e.floor]);b.jump("emit",[e.o,e.s,e.at,result]);
 });
 F.block("refuse",{o:"mutbuf",s:"mutbuf",at:"u64"},(b,e)=>{const x=b.call("terror",[e.s,b.constant(7)]);b.jump("emit",[e.o,e.s,e.at,x]);});
 F.block("emit",{o:"mutbuf",s:"mutbuf",at:"u64",result:"u64"},(b,e)=>{
  const z=b.constant(0),error=b.call("getw",[e.s,z]),result=b.select(b.eq(error,z),e.result,z);
  b.call("putw",[e.o,e.at,b.constant(60201)]);b.call("putw",[e.o,b.add(e.at,b.constant(8)),error]);
  b.call("putw",[e.o,b.add(e.at,b.constant(16)),result]);b.call("putw",[e.o,b.add(e.at,b.constant(24)),z]);
  b.ret(b.add(e.at,b.constant(32)));
 });
 const command=F.finish(),edits=[
  ['{"value":60200}','{"value":60201}'],
  ['"state_copy60200_command"','"optimizer_config60201_command"'],
  ['"state_copy60200_previous_command"','"optimizer_config60201_previous_command"']
 ];
 let router=oldCommand;for(const[a,b]of edits){if(router.split(a).length!==2)throw Error("router anchor");router=router.replace(a,b);}
 const alias=oldCommand.replace("fn command(","fn optimizer_config60201_previous_command(");
 let inverse=router;for(const[a,b]of [...edits].reverse())inverse=inverse.replace(b,a);
 if(inverse!==oldCommand||alias.replace("fn optimizer_config60201_previous_command(","fn command(")!==oldCommand)throw Error("whole router inverse");
 return {schema:"heptatorch.optimizer-config60201.authored-source.v1",
  complete_sources:{validate,apply,command,router,alias},
  complete_router_derivation:{before:oldCommand,after:router,alias,edits,complete_inverse:inverse},
  semantics:{one_frame:true,all_validation_before_group_writes:true,group_config_starts_at_zero:true,
    SGD_width:6,AdamW_width:8,SGD_header_and_group:[64,64],AdamW_header_and_group:[96,80],
    maximum_groups:1024,algorithm_selectors:[0,2],AdamW_tag:258,AMSGrad_structural_change:false,
    membership_or_state_or_tensor_Version_write:false,Python_tensor_arithmetic:false},
  actual_parser:false,actual_compiler:false,actual_native:false};
}
