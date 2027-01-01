"use strict";
function need(x,m){if(!x)throw Error(m);}
function equal(a,b){return JSON.stringify(a)===JSON.stringify(b);}
function readFunction(text){
 need(typeof text==="string"&&text.endsWith("\n"),"whole LF function");
 const lines=text.slice(0,-1).split("\n");
 const hm=/^fn ([A-Za-z0-9_]+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)$/.exec(lines[0]);need(hm,"strict header");
 const params=s=>s===""?[]:s.split(",").map(z=>{const q=z.split(":");need(q.length===2&&/^\w+$/.test(q[0])&&["readbuf","mutbuf","u64","usize","u8","bool"].includes(q[1]),"strict typed parameter");return {name:q[0],type:q[1]};});
 const f={name:hm[1],parameters:params(hm[2]),results:hm[3].split(",").filter(Boolean),effects:hm[4],entry:hm[5],blocks:[]};let block=null;
 need(lines.pop()==="end","single final end");
 for(const line of lines.slice(1)){
  const bm=/^block (\w+)\(([^)]*)\)$/.exec(line);
  if(bm){need(!block||block.terminal,"terminated previous block");block={name:bm[1],parameters:params(bm[2]),operations:[],terminal:null};need(!f.blocks.some(b=>b.name===block.name),"unique block");f.blocks.push(block);continue;}
  need(block&&!block.terminal,"block statement position");
  const om=/^  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);
  if(om){let attributes=om[5]?JSON.parse(om[5]):{};if(om[3]==="const"){const c=/^\{"value":([0-9]+)\}$/.exec(om[5]||"");need(c,"whole decimal integer literal");attributes={value:c[1]};}block.operations.push({result:om[1],type:om[2],operation:om[3],arguments:om[4]?om[4].split(","):[],attributes});continue;}
  const args=s=>s?s.split(","):[];
  let t=/^  ret\(([^)]*)\)$/.exec(line);
  if(t){block.terminal={op:"ret",args:args(t[1])};continue;}
  t=/^  jump (\w+)\(([^)]*)\)$/.exec(line);
  if(t){block.terminal={op:"jump",to:t[1],args:args(t[2])};continue;}
  t=/^  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(line);
  need(t,"strict complete statement "+line);block.terminal={op:"branch",condition:t[1],yes:{to:t[2],args:args(t[3])},no:{to:t[4],args:args(t[5])}};
 }
 need(f.blocks.length&&f.blocks.every(b=>b.terminal),"full CFG");
 need(equal(f.parameters,f.blocks.find(b=>b.name===f.entry)?.parameters),"exact header and entry parameters");
 return f;
}
function signature(f){return {parameters:f.parameters.map(p=>p.type),results:f.results,effects:f.effects};}
function allSignatures(unit,expected=185){
 const sig={};for(const line of unit.split("\n")){
  if(!line.startsWith("fn "))continue;
  const m=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (?:entry\([^)]*\)|external\(\))$/.exec(line);need(m,"whole definition or original external declaration header");
  need(!sig[m[1]],"unique complete-unit declaration");
  sig[m[1]]={parameters:m[2]?m[2].split(",").map(x=>x.split(":")[1]):[],results:m[3]?m[3].split(","):[],effects:m[4]};
 }need(Object.keys(sig).length===expected,"fixed complete 95-definition plus 89-import unit declaration population");return sig;
}
function typed(f,sigs){
 const definitions=new Set(),blockMap=Object.fromEntries(f.blocks.map(b=>[b.name,b])),summary=[];
 need(f.parameters.length<=16&&f.results.length<=3&&f.blocks.length<=256,"original per-function caps");
 for(const b of f.blocks){
  need(b.parameters.length<=16,"original block parameter cap");const env={};
  function declare(n,t){need(!definitions.has(n),"globally unique SSA "+f.name+"/"+n);definitions.add(n);env[n]=t;}
  for(const p of b.parameters)declare(p.name,p.type);
  for(const o of b.operations){
   const ts=o.arguments.map(n=>{need(Object.hasOwn(env,n),"block-local SSA definition "+f.name+"/"+n);return env[n];}),attrs=o.attributes;let result;
   if(o.operation==="const"){need(ts.length===0&&Object.keys(attrs).length===1&&Object.hasOwn(attrs,"value")&&typeof attrs.value==="string"&&/^[0-9]+$/.test(attrs.value)&&BigInt(attrs.value)<(1n<<integerBits(o.type)),"constant");result=o.type;need(["u64","usize","u8","bool"].includes(result),"scalar constant");if(result==="bool")need(BigInt(attrs.value)<=1n,"bool constant");}
   else if(o.operation==="call"){
    need(Object.keys(attrs).length===1&&typeof attrs.function==="string","call attribute");const s=sigs[attrs.function];need(s&&equal(ts,s.parameters)&&s.results.length===1,"exact callee typed ABI "+f.name+"/"+attrs.function);result=s.results[0];
   }else if(o.operation==="buffer.len"){need(ts.length===1&&["readbuf","mutbuf"].includes(ts[0])&&Object.keys(attrs).length===0,"buffer.len");result="usize";}
   else if(o.operation==="int.cast"){need(ts.length===1&&["u64","usize","u8"].includes(ts[0])&&["u64","usize","u8"].includes(o.type)&&equal(attrs,{mode:"wrap"}),"wrap cast");result=o.type;}
   else if(/^compare\.(eq|ne|lt|le|gt|ge)$/.test(o.operation)){need(ts.length===2&&ts[0]===ts[1]&&["u64","usize","u8","bool"].includes(ts[0])&&!Object.keys(attrs).length,"typed comparison");result="bool";}
   else if(/^bool\.(and|or)$/.test(o.operation)){need(equal(ts,["bool","bool"])&&!Object.keys(attrs).length,"typed bool");result="bool";}
   else if(/^bit\.(and|or|xor)$/.test(o.operation)||/^int\.(add|sub|mul)\.wrap$/.test(o.operation)){need(ts.length===2&&ts[0]===ts[1]&&["u64","usize","u8"].includes(ts[0])&&!Object.keys(attrs).length,"typed total integer");result=ts[0];}
   else if(o.operation==="select"){need(ts.length===3&&ts[0]==="bool"&&ts[1]===ts[2]&&!Object.keys(attrs).length,"typed select");result=ts[1];}
   else throw Error("unchecked operation "+o.operation);
   need(result===o.type,"assignment type");declare(o.result,o.type);
  }
  function edge(e){const dest=blockMap[e.to];need(dest,"declared edge target");need(equal(e.args.map(n=>{need(Object.hasOwn(env,n),"edge defined argument");return env[n];}),dest.parameters.map(p=>p.type)),"full ordered block arguments");}
  const t=b.terminal;
  if(t.op==="ret")need(equal(t.args.map(n=>{need(Object.hasOwn(env,n),"return defined");return env[n];}),f.results),"return types");
  else if(t.op==="jump")edge(t);
  else{need(env[t.condition]==="bool","branch condition bool");edge(t.yes);edge(t.no);}
  summary.push({block:b.name,parameters:b.parameters,ordered_operations:b.operations,terminal:b.terminal});
 }
 return {name:f.name,signature:signature(f),global_SSA_names:definitions.size,blocks:summary};
}
const integerBits=t=>t==="u8"?8n:t==="bool"?1n:64n;
const constant=(type,value)=>({kind:"constant",type,value:String(value)});
const isConstant=x=>x&&x.kind==="constant";
function fold(operation,type,args,attrs){
 if(operation==="const")return constant(type,attrs.value);
 if(operation==="select"&&isConstant(args[0]))return args[args[0].value==="0"?2:1];
 if(!args.every(isConstant))return null;
 const n=args.map(a=>BigInt(a.value)),mod=1n<<integerBits(type),wrap=x=>((x%mod)+mod)%mod;
 let value=null;
 if(operation==="int.add.wrap")value=wrap(n[0]+n[1]);
 if(operation==="int.sub.wrap")value=wrap(n[0]-n[1]);
 if(operation==="int.mul.wrap")value=wrap(n[0]*n[1]);
 if(operation==="bit.and")value=n[0]&n[1];
 if(operation==="bit.or")value=n[0]|n[1];
 if(operation==="bit.xor")value=n[0]^n[1];
 if(operation==="int.cast"&&attrs.mode==="wrap")value=wrap(n[0]);
 if(operation==="bool.and")value=(n[0]!==0n&&n[1]!==0n)?1n:0n;
 if(operation==="bool.or")value=(n[0]!==0n||n[1]!==0n)?1n:0n;
 if(operation==="compare.eq")value=n[0]===n[1]?1n:0n;
 if(operation==="compare.ne")value=n[0]!==n[1]?1n:0n;
 if(operation==="compare.lt")value=n[0]<n[1]?1n:0n;
 if(operation==="compare.le")value=n[0]<=n[1]?1n:0n;
 if(operation==="compare.gt")value=n[0]>n[1]?1n:0n;
 if(operation==="compare.ge")value=n[0]>=n[1]?1n:0n;
 return value===null?null:constant(type,value);
}

function verifyPureNanTail(input,generated,parentUnit,candidateUnit){
 const helperName="r56_sgd_nan_tail_value_v1",names=["r56_sgd_shared_fill_loop_v1","r56_sgd_shared_add_loop_v1"];
 need(equal(Object.keys(input.functions).sort(),[...names].sort()),"fixed two original loops");
 need(equal(Object.keys(generated.functions).sort(),[...names,helperName].sort()),"only exact two replacements and one pure helper");
 const originals=Object.fromEntries(names.map(n=>[n,readFunction(input.functions[n])])),newer=Object.fromEntries(Object.entries(generated.functions).map(([n,b])=>[n,readFunction(b)]));
 const oldSigs=allSignatures(parentUnit,184),newSigs=allSignatures(candidateUnit,185),helper=newer[helperName];
 need(helper.name===helperName&&helper.parameters.length===6&&helper.parameters.every(p=>p.type==="u64")&&equal(helper.results,["u64"])&&helper.effects===""&&helper.blocks.length===1&&helper.entry===helper.blocks[0].name,"total pure six-u64 helper");
 const allowed=new Set(["const","compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge","bool.and","bool.or","bit.and","bit.or","bit.xor","int.add.wrap","int.sub.wrap","int.mul.wrap","select"]);
 need(helper.blocks[0].operations.every(o=>allowed.has(o.operation))&&helper.blocks[0].terminal.op==="ret","no memory, call, division, checked op, shift or control edge in helper");
 const typedRelations=Object.values(newer).map(f=>typed(f,newSigs));
 const expression=(o,args)=>{
  const v=fold(o.operation,o.type,args,o.attributes);if(v!==null)return v;
  if(o.operation==="bool.and"||o.operation==="bool.or"){
   for(let i=0;i<2;i++)if(isConstant(args[i])){
    need(args[i].type==="bool"&&["0","1"].includes(args[i].value),"canonical bool constant");
    if(o.operation==="bool.and")return args[i].value==="0"?constant("bool",0):args[1-i];
    return args[i].value==="1"?constant("bool",1):args[1-i];
   }
  }
  need(allowed.has(o.operation),"only complete total pure scalar expression");
  return{kind:"expression",operation:o.operation,type:o.type,arguments:args,attributes:o.attributes};
 };
 function evaluate(b,args,expand){
  const env=Object.fromEntries(b.parameters.map((p,i)=>[p.name,args[i]])),events=[],expanded=[];
  for(const o of b.operations){
   const values=o.arguments.map(n=>{need(Object.hasOwn(env,n),"whole block SSA");return env[n];});
   if(o.operation==="call"){
    if(expand&&o.attributes.function===helperName){
     const hb=helper.blocks[0],he=Object.fromEntries(hb.parameters.map((p,i)=>[p.name,values[i]])),steps=[];
     need(values.length===6,"whole helper call arity");
     for(const ho of hb.operations){const ha=ho.arguments.map(n=>{need(Object.hasOwn(he,n),"whole helper SSA");return he[n];});he[ho.result]=expression(ho,ha);steps.push({operation:ho,value:he[ho.result]});}
     need(hb.terminal.args.length===1,"single helper return");env[o.result]=he[hb.terminal.args[0]];expanded.push({whole_call:o,actual_arguments:values,steps,result:env[o.result]});
    }else{events.push({operation:o.operation,type:o.type,arguments:values,attributes:o.attributes});env[o.result]={kind:"original_call_result",index:events.length-1,type:o.type};}
   }else env[o.result]=expression(o,values);
  }
  const edge=e=>({to:e.to,args:e.args.map(n=>{need(Object.hasOwn(env,n),"whole edge value");return env[n];})}),t=b.terminal;let terminal;
  if(t.op==="ret")terminal={op:"ret",args:t.args.map(n=>{need(Object.hasOwn(env,n),"whole return value");return env[n];})};
  else if(t.op==="jump")terminal={op:"jump",...edge(t)};
  else terminal={op:"branch",condition:env[t.condition],yes:edge(t.yes),no:edge(t.no)};
  return{events,terminal,expanded,whole_ordered_source:b.operations};
 }
 const proof=[];
 for(const n of names){
  const before=originals[n],after=newer[n];
  need(parentUnit.split(input.functions[n]).length===2&&candidateUnit.split(generated.functions[n]).length===2,"complete old/new function once");
  need(equal(before.parameters,after.parameters)&&equal(signature(before),signature(after))&&before.entry===after.entry,"complete retained ABI and entry");
  need(equal(before.blocks.map(b=>b.name),after.blocks.map(b=>b.name)),"same complete CFG blocks");
  for(let i=0;i<before.blocks.length;i++){
   const a=before.blocks[i],b=after.blocks[i];need(equal(a.parameters,b.parameters),"same complete block parameters");
   const args=a.parameters.map((p,i)=>({kind:"parameter",index:i,type:p.type})),old=evaluate(a,args,false),now=evaluate(b,args,true);
   need(equal(old.events,now.events),"all original calls and ordered effects "+n+"/"+a.name);
   need(equal(old.terminal,now.terminal),"all original whole branch/return arguments "+n+"/"+a.name);
   proof.push({function:n,block:a.name,parameters:a.parameters,before:old,after:now});
  }
 }
 need(proof.reduce((n,r)=>n+r.after.expanded.length,0)===2,"exactly two complete pure helper substitutions");
 let expected=parentUnit;for(const n of names)expected=expected.replace(input.functions[n],generated.functions[n]);expected+=generated.functions[helperName];
 const oldExport=parentUnit.match(/^exports\(([^\n]*)\)\n/m);need(oldExport,"original export header");
 const nextExport="exports("+oldExport[1]+","+helperName+")\n";expected=expected.replace(oldExport[0],nextExport);
 need(expected===candidateUnit,"whole unit forward relation");
 for(const[n,s]of Object.entries(oldSigs))need(equal(s,newSigs[n]),"every retained unit ABI");
 const exports=nextExport.slice(8,-2).split(",");need(exports.length===96&&new Set(exports).size===96&&exports.at(-1)===helperName,"all96 explicit physical exports");
 let reversed=candidateUnit.replace(nextExport,oldExport[0]);need(reversed.endsWith(generated.functions[helperName]),"complete appended helper suffix");reversed=reversed.slice(0,-generated.functions[helperName].length);
 for(const n of [...names].reverse())reversed=reversed.replace(generated.functions[n],input.functions[n]);need(reversed===parentUnit,"complete whole unit inverse");
 return{schema:"heptatorch.sgd_nan_tail_complete_pure_expression_proof.v1",status:"PASS_ALL_384_BIT_SCALAR_INPUTS_BY_COMPLETE_TYPED_EXPRESSION_EQUALITY",counts:{symbolic_u64_inputs:6,input_bits:384,whole_functions:3,original_block_relations:proof.length,exact_helper_expansions:2,helper_operations:helper.blocks[0].operations.length,all_unit_declarations:185,all_exports:96},typedRelations,complete_helper:helper,proof,whole_export_relation:{before:oldExport[0],after:nextExport},scope:{all_u64_values_and_NaN_bit_patterns:true,ordered_original_memory_and_other_calls_unchanged:true,pure_total_operations_only:true,boolean_constant_identity_used:"bool.and(true,x)=x; bool.and(false,x)=false; bool.or(true,x)=true; bool.or(false,x)=x",native_stack_and_machine_image_not_qualified:true,Owner_qualified:false}};
}
