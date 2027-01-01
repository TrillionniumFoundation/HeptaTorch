"use strict";
function assert(v,m){if(!v)throw Error(m);}
function parse(text){
 assert(typeof text==="string"&&text.endsWith("\n"),"complete LF body");
 const ls=text.split("\n"),head=ls.shift();
 const h=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)$/.exec(head);
 assert(h,"complete function header");
 const params=s=>s?s.split(",").map(x=>{const m=/^(\w+):(readbuf|mutbuf|u64|usize|u8|bool)$/.exec(x);assert(m,"typed parameter "+x);return{name:m[1],type:m[2]};}):[];
 const f={name:h[1],params:params(h[2]),returns:h[3].split(",").filter(Boolean),effects:h[4],entry:h[5],blocks:[],text};
 let b=null,ended=false;
 for(const l of ls){
  if(l==="end"){assert(b&&!ended,"end body");ended=true;continue;}
  if(l===""){assert(ended,"no blank inside function");continue;}
  assert(!ended,"no text after end");
  const bm=/^block (\w+)\(([^)]*)\)$/.exec(l);
  if(bm){b={name:bm[1],params:params(bm[2]),ops:[],term:null};assert(!f.blocks.some(x=>x.name===b.name),"unique block");f.blocks.push(b);continue;}
  assert(b&&!b.term,"line before block or after terminator");
  const om=/^  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(l);
  if(om){let attrs=om[5]?JSON.parse(om[5]):{};if(om[3]==="const"){const c=/^\{"value":([0-9]+)\}$/.exec(om[5]||"");assert(c,"exact decimal constant token");attrs={value:c[1]};}b.ops.push({out:om[1],type:om[2],opcode:om[3],args:om[4]?om[4].split(","):[],attrs});continue;}
  let tm=/^  ret\(([^)]*)\)$/.exec(l);
  if(tm){b.term={kind:"ret",args:tm[1]?tm[1].split(","):[]};continue;}
  tm=/^  jump (\w+)\(([^)]*)\)$/.exec(l);
  if(tm){b.term={kind:"jump",target:tm[1],args:tm[2]?tm[2].split(","):[]};continue;}
  tm=/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(l);
  if(tm){b.term={kind:"branch",cond:tm[1],yes:{target:tm[2],args:tm[3]?tm[3].split(","):[]},no:{target:tm[4],args:tm[5]?tm[5].split(","):[]}};continue;}
  throw Error("unsupported full line: "+l);
 }
 assert(ended&&f.blocks.length&&f.blocks.every(x=>x.term),"complete CFG");
 const e=f.blocks.find(x=>x.name===f.entry);assert(e&&JSON.stringify(e.params)===JSON.stringify(f.params),"header-entry exact tuple");
 return f;
}
function render(f){
 const pp=a=>a.map(x=>x.name+":"+x.type).join(",");
 let s="fn "+f.name+"("+pp(f.params)+") -> ("+f.returns.join(",")+") effects("+f.effects+") entry("+f.entry+")\n";
 for(const b of f.blocks){
  s+="block "+b.name+"("+pp(b.params)+")\n";
  for(const o of b.ops)s+="  "+o.out+":"+o.type+" = "+o.opcode+"("+o.args.join(",")+")"+(Object.keys(o.attrs).length?" "+(o.opcode==="const"?'{"value":'+String(o.attrs.value)+'}':JSON.stringify(o.attrs)):"")+"\n";
  const t=b.term,edge=e=>e.target+"("+e.args.join(",")+")";
  if(t.kind==="ret")s+="  ret("+t.args.join(",")+")\n";
  else if(t.kind==="jump")s+="  jump "+edge(t)+"\n";
  else s+="  branch "+t.cond+" "+edge(t.yes)+" "+edge(t.no)+"\n";
 }
 return s+"end\n";
}
function canonical(f){
 const out=JSON.parse(JSON.stringify(f));delete out.text;
 for(const b of out.blocks){
  const names={};b.params.forEach((p,i)=>{names[p.name]=b.name+"_p"+i;p.name=names[p.name];});
  b.ops.forEach((o,i)=>{names[o.out]=b.name+"_v"+i;});
  const rn=n=>{assert(Object.hasOwn(names,n),"block-local definition "+n);return names[n];};
  b.ops.forEach(o=>{o.args=o.args.map(rn);o.out=rn(o.out);});
  const t=b.term;if(t.kind==="branch"){t.cond=rn(t.cond);t.yes.args=t.yes.args.map(rn);t.no.args=t.no.args.map(rn);}else t.args=t.args.map(rn);
 }
 out.params=out.blocks.find(b=>b.name===out.entry).params.map(x=>({...x}));
 return out;
}
function ABI(f){return {parameters:f.params.map(p=>p.type),returns:f.returns,effects:f.effects};}
function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
function generate(input){
 const defs=input.functions,source={};for(const [n,s]of Object.entries(defs)){source[n]=parse(s);assert(source[n].name===n,"source key");}
 const groups=[
  {name:"r56_sgd_shared_step_v1",modes:[2,3,4],names:["r43_sgd_step_v2","r43_sgd_step_v2","r56_sgd_rankn_step_v4"]},
  {name:"r56_sgd_shared_command_v1",modes:[2,3,4],names:["r43_sgd_command_v2","r43_sgd_command_v3","r56_sgd_rankn_command_v4"]}
 ];
 const helpers=[],helperByKey={},relations=[],wrappers=[];
 let seq=0;
 const fresh=prefix=>prefix+"_"+(seq++);
 function dispatcher(modes,ops,argTypes){
  assert(ops.every(o=>o.opcode==="call"&&same(o.args,ops[0].args)&&o.type===ops[0].type),"call variants");
  const key=JSON.stringify({modes,callees:ops.map(o=>o.attrs.function),argTypes,result:ops[0].type});
  if(helperByKey[key])return helperByKey[key];
  const name="r56_sgd_shared_call_"+helpers.length+"_v1";
  const ps=argTypes.map((type,i)=>({name:"a"+i,type})),mode={name:"mode",type:"u64"};
  const groupsByCall=[];for(let i=0;i<modes.length;i++){const c=ops[i].attrs.function;let x=groupsByCall.find(x=>x.callee===c);if(!x){x={callee:c,modes:[]};groupsByCall.push(x);}x.modes.push(modes[i]);}
  const f={name,params:[...ps,mode],returns:[ops[0].type],effects:"read,write,trap",entry:"entry",blocks:[]};
  assert(groupsByCall.length===2,"two exact source callee variants");
  const choice=groupsByCall.slice().sort((a,b)=>a.modes.length-b.modes.length)[0];
  assert(choice.modes.length===1,"one exact selected mode");
  const other=groupsByCall.find(x=>x!==choice);
  const ep=ps.map(v=>({name:"entry_"+v.name,type:v.type})),em={name:"entry_mode",type:"u64"};
  f.blocks.push({name:"entry",params:[...ep,em],ops:[
   {out:"entry_tag",type:"u64",opcode:"const",args:[],attrs:{value:choice.modes[0]}},
   {out:"entry_selected",type:"bool",opcode:"compare.eq",args:[em.name,"entry_tag"],attrs:{}}
  ],term:{kind:"branch",cond:"entry_selected",yes:{target:"selected",args:ep.map(x=>x.name)},no:{target:"other",args:ep.map(x=>x.name)}}});
  for(const [bn,c]of [["selected",choice],["other",other]]){
   const cp=ps.map(v=>({name:bn+"_"+v.name,type:v.type}));
   f.blocks.push({name:bn,params:cp,ops:[{out:bn+"_result",type:ops[0].type,opcode:"call",args:cp.map(x=>x.name),attrs:{function:c.callee}}],term:{kind:"ret",args:[bn+"_result"]}});
  }
  f.params=f.blocks[0].params.map(x=>({...x}));
  helpers.push(f);helperByKey[key]=name;return name;
 }
 for(const g of groups){
  const originals=g.names.map(n=>source[n]);assert(originals.every(f=>f&&same(ABI(f),ABI(originals[0]))),"group same complete ABI");
  const fs=originals.map(canonical),f={name:g.name,params:[],returns:fs[0].returns,effects:fs[0].effects,entry:fs[0].entry,blocks:[]};
  const blockNames=[...new Set(fs.flatMap(f=>f.blocks.map(b=>b.name)))];
  for(const bn of blockNames){
   const variants=fs.map((f,i)=>({mode:g.modes[i],block:f.blocks.find(b=>b.name===bn)})).filter(x=>x.block);
   const first=variants[0].block;assert(variants.every(x=>same(x.block.params,first.params)),"shared block typed params "+bn);
   const params=first.params.map(x=>({...x})),mode={name:bn+"_mode",type:"u64"};
   const env=Object.fromEntries(params.map(x=>[x.name,x.type]));env[mode.name]="u64";
   const common={name:bn,params:[...params,mode],ops:[],term:null};
   let index=0;
   while(variants.every(x=>index<x.block.ops.length)){
    const ops=variants.map(x=>x.block.ops[index]),o=ops[0];
    if(ops.every(x=>same(x,o))){common.ops.push(JSON.parse(JSON.stringify(o)));env[o.out]=o.type;index++;continue;}
    const shape=x=>({out:x.out,type:x.type,opcode:x.opcode,args:x.args});
    if(ops.every(x=>same(shape(x),shape(o)))&&o.opcode==="call"&&ops.every(x=>Object.keys(x.attrs).length===1&&typeof x.attrs.function==="string")){
     const callee=dispatcher(variants.map(x=>x.mode),ops,o.args.map(a=>{assert(env[a],"defined call arg");return env[a];}));
     common.ops.push({...o,args:[...o.args,mode.name],attrs:{function:callee}});env[o.out]=o.type;index++;continue;
    }
    if(ops.every(x=>same(shape(x),shape(o)))&&o.opcode==="const"&&o.type==="u64"&&ops.every(x=>Object.keys(x.attrs).length===1&&/^[0-9]+$/.test(String(x.attrs.value))&&BigInt(x.attrs.value)<(1n<<64n))){
     const unique=[...new Set(ops.map(x=>x.attrs.value))];
     const names=unique.map(value=>{const out=fresh(bn+"_bridge_value");common.ops.push({out,type:"u64",opcode:"const",args:[],attrs:{value}});env[out]="u64";return out;});
     let value=names.at(-1);
     for(let vi=unique.length-2;vi>=0;vi--){
      const accepted=variants.filter((x,i)=>ops[i].attrs.value===unique[vi]).map(x=>x.mode);let cond=null;
      for(const tag of accepted){
       const k=fresh(bn+"_bridge_mode"),c=fresh(bn+"_bridge_test");
       common.ops.push({out:k,type:"u64",opcode:"const",args:[],attrs:{value:tag}},{out:c,type:"bool",opcode:"compare.eq",args:[mode.name,k],attrs:{}});
       if(cond){const q=fresh(bn+"_bridge_or");common.ops.push({out:q,type:"bool",opcode:"bool.or",args:[cond,c],attrs:{}});cond=q;}else cond=c;
      }
      const out=vi===0?o.out:fresh(bn+"_bridge_select");
      common.ops.push({out,type:"u64",opcode:"select",args:[cond,names[vi],value],attrs:{}});env[out]="u64";value=out;
     }
     assert(value===o.out,"mode constant final assignment");index++;continue;
    }
    break;
   }
   const tailGroups=[];
   for(const v of variants){
    const tail={ops:v.block.ops.slice(index),term:v.block.term},key=JSON.stringify(tail);
    let t=tailGroups.find(t=>t.key===key);if(!t){t={key,tail,modes:[]};tailGroups.push(t);}t.modes.push(v.mode);
   }
   const withModeEdge=t=>{
    const q=JSON.parse(JSON.stringify(t));
    if(q.kind==="branch"){q.yes.args.push(mode.name);q.no.args.push(mode.name);}
    else if(q.kind==="jump")q.args.push(mode.name);return q;
   };
   if(tailGroups.length===1){
    common.ops.push(...JSON.parse(JSON.stringify(tailGroups[0].tail.ops)));
    common.term=withModeEdge(tailGroups[0].tail.term);
    f.blocks.push(common);continue;
   }
   f.blocks.push(common);
   const external=new Set();
   for(const tg of tailGroups){
    const defined=new Set();
    for(const o of tg.tail.ops){for(const a of o.args)if(!defined.has(a))external.add(a);defined.add(o.out);}
    const t=tg.tail.term,args=t.kind==="branch"?[t.cond,...t.yes.args,...t.no.args]:t.args;
    for(const a of args)if(!defined.has(a))external.add(a);
   }
   const live=[...external].map(name=>{assert(env[name],"live tail value "+name);return{name,type:env[name]};});
   const pass=[...live.map(x=>x.name),mode.name];
   function emitChoice(i,parent){
    const tg=tailGroups[i],tn=bn+"_mode_tail_"+i;
    const tailParams=[...live.map((p,j)=>({name:tn+"_p"+j,type:p.type})),{name:tn+"_mode",type:"u64"}];
    const rename=Object.fromEntries([...live.map((p,j)=>[p.name,tailParams[j].name]),[mode.name,tailParams.at(-1).name]]);
    const tailOps=tg.tail.ops.map((o,j)=>{const out=tn+"_v"+j;const r={...o,out,args:o.args.map(a=>{assert(rename[a],"tail mapped input");return rename[a];})};rename[o.out]=out;return r;});
    const t=withModeEdge(tg.tail.term);const rn=a=>{assert(rename[a],"tail terminal mapped");return rename[a];};
    if(t.kind==="branch"){t.cond=rn(t.cond);t.yes.args=t.yes.args.map(rn);t.no.args=t.no.args.map(rn);}else t.args=t.args.map(rn);
    f.blocks.push({name:tn,params:tailParams,ops:tailOps,term:t});
    const parentPass=parent===common?pass:parent.params.map(x=>x.name),parentMode=parentPass.at(-1);
    if(i===tailGroups.length-1){parent.term={kind:"jump",target:tn,args:parentPass};return;}
    let cond=null;
    for(const tag of tg.modes){
     const k=fresh(bn+"_tail_tag"),c=fresh(bn+"_tail_test");
     parent.ops.push({out:k,type:"u64",opcode:"const",args:[],attrs:{value:tag}},{out:c,type:"bool",opcode:"compare.eq",args:[parentMode,k],attrs:{}});
     if(cond){const o=fresh(bn+"_tail_or");parent.ops.push({out:o,type:"bool",opcode:"bool.or",args:[cond,c],attrs:{}});cond=o;}else cond=c;
    }
    const cn=bn+"_mode_choose_"+(i+1),cp=parentPass.map((n,j)=>({name:cn+"_p"+j,type:j===parentPass.length-1?"u64":live[j].type}));
    const next={name:cn,params:cp,ops:[],term:null};
    parent.term={kind:"branch",cond,yes:{target:tn,args:parentPass},no:{target:cn,args:parentPass}};
    f.blocks.push(next);emitChoice(i+1,next);
   }
   emitChoice(0,common);
  }
  f.params=f.blocks.find(b=>b.name===f.entry).params.map(x=>({...x}));
  helpers.push(f);
  const seen=new Set();
  for(let i=0;i<originals.length;i++){
   const original=originals[i];if(seen.has(original.name))continue;seen.add(original.name);
   const mode=g.modes[i],ps=original.params.map(x=>({...x})),m="shared_fixed_mode",r="shared_result";
   const wrapper={name:original.name,params:ps,returns:original.returns,effects:original.effects,entry:original.entry,blocks:[{name:original.entry,params:ps.map(x=>({...x})),ops:[{out:m,type:"u64",opcode:"const",args:[],attrs:{value:mode}},{out:r,type:"u64",opcode:"call",args:[...ps.map(x=>x.name),m],attrs:{function:g.name}}],term:{kind:"ret",args:[r]}}]};
   wrappers.push(wrapper);relations.push({original:original.name,core:g.name,mode,original_text:defs[original.name],wrapper_text:render(wrapper)});
  }
 }
 const all=[...wrappers,...helpers];
 for(const f of all){const text=render(f);assert(render(parse(text))===text,"complete new parse round trip");assert(f.params.length<=16&&f.blocks.every(b=>b.params.length<=16),"original native parameter limit");}
 return {schema:"heptatorch.sgd.shared_fixed_mode_candidate.v1",relations,new_functions:Object.fromEntries(all.map(f=>[f.name,render(f)])),groups,scope:{native_executed:false,all_inputs_complete_source_relation_pending:true,original_public_function_ABIs_preserved:true,core_exports_not_independently_qualified:true,new_call_frames_require_full_machine64:true}};
}
