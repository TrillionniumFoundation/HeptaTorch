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
function allSignatures(unit){
 const sig={};for(const line of unit.split("\n")){
  if(!line.startsWith("fn "))continue;
  const m=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (?:entry\([^)]*\)|external\(\))$/.exec(line);need(m,"whole definition or original external declaration header");
  need(!sig[m[1]],"unique complete-unit declaration");
  sig[m[1]]={parameters:m[2]?m[2].split(",").map(x=>x.split(":")[1]):[],results:m[3]?m[3].split(","):[],effects:m[4]};
 }need(Object.keys(sig).length===179,"fixed whole F64 parent unit declaration population");return sig;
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

function pureOperation(op){return op==="const"||op==="select"||op==="int.cast"||/^(compare\.(eq|ne|lt|le|gt|ge)|bool\.(and|or)|bit\.(and|or|xor)|int\.(add|sub|mul)\.wrap)$/.test(op);}
function expression(op,type,args,attrs={}){
 const folded=fold(op,type,args,attrs);
 return folded===null?{kind:"expression",type,operation:op,arguments:args,attributes:attrs}:folded;
}
function exchangeAddress(args){return expression("int.add.wrap","u64",[args[9],expression("int.mul.wrap","u64",[args[11],constant("u64",8)])]);}
function projectWidthBlock(f,b,args,configuration){
 const {derived,width,sharedToOriginal,widthBlocks,permutation}=configuration;
 need(args.length===b.parameters.length,"whole block argument vector");const env={};b.parameters.forEach((p,i)=>env[p.name]=args[i]);
 const events=[],pure=[];
 for(const o of b.operations){
  const values=o.arguments.map(n=>{need(Object.hasOwn(env,n),"whole block input "+n);return env[n];});
  if(pureOperation(o.operation)){
   env[o.result]=expression(o.operation,o.type,values,o.attributes);pure.push({source:o,value:env[o.result]});continue;
  }
  let attrs=o.attributes,a=values;
  if(o.operation==="call"&&sharedToOriginal[attrs.function]){
   need(derived&&a.length&&isConstant(a.at(-1))&&["4","8"].includes(a.at(-1).value),"constant width on shared call");
   const w=Number(a.at(-1).value);attrs={function:sharedToOriginal[attrs.function][w]};a=a.slice(0,-1);
  }
  const event={operation:o.operation,type:o.type,arguments:a,attributes:attrs};events.push(event);env[o.result]={kind:"result",type:o.type,index:events.length-1};
 }
 function edge(e){
  let values=e.args.map(n=>{need(Object.hasOwn(env,n),"edge input");return env[n];});
  if(derived&&widthBlocks.has(e.to)){need(equal(values.at(-1),constant("u64",width)),"immutable width edge");values=values.slice(0,-1);}
  let addressInvariant=null;
  if(permutation&&e.to==="exchange"&&!derived){
   need(values.length===16&&equal(values[12],exchangeAddress(values)),"whole incoming wrapping address invariant");
   addressInvariant={entire_original_edge_values:values,expected_address:exchangeAddress(values),actual_address:values[12]};values=values.slice();values.splice(12,1);
  }
  return {to:e.to,args:values,...(addressInvariant?{addressInvariant}: {})};
 }
 const t=b.terminal;let terminal;
 if(t.op==="ret")terminal={op:"ret",args:t.args.map(n=>env[n])};
 else if(t.op==="jump")terminal={op:"jump",...edge(t)};
 else terminal={op:"branch",condition:env[t.condition],yes:edge(t.yes),no:edge(t.no)};
 return {events,terminal,pure};
}
function cleanTerminal(t){
 const z=JSON.parse(JSON.stringify(t));delete z.addressInvariant;if(z.yes)delete z.yes.addressInvariant;if(z.no)delete z.no.addressInvariant;return z;
}
function verifyWidth(input,generated,unit){
 const suffixes=["layout","reorder","permutation","compare","operand_compare","byte_stride"],counts=[9,8,12,3,7,4];
 const old={},newer={},sharedToOriginal={},blocksWithWidth={},sourceRelations=[];
 for(let i=0;i<suffixes.length;i++){
  const suffix=suffixes[i],n32="r56_sgd_rankn_f32_cached_"+suffix+"_v4",n64=n32.replace("_f32_","_f64_"),shared="r56_sgd_rankn_shared_cached_"+suffix+"_v4";
  for(const n of [n32,n64]){need(typeof input.functions[n]==="string"&&unit.split(input.functions[n]).length===2,"whole original function in fixed source");old[n]=readFunction(input.functions[n]);need(old[n].name===n&&old[n].blocks.length===counts[i],"exact original role/block count");}
  newer[shared]=readFunction(generated.functions[shared]);need(newer[shared].name===shared&&newer[shared].blocks.length===counts[i],"whole shared role and complete block count");
  sharedToOriginal[shared]={4:n32,8:n64};blocksWithWidth[shared]=new Set();
  for(const b of newer[shared].blocks){
   const ob=old[n32].blocks.find(x=>x.name===b.name);need(ob,"every derived original block");
   let expected=ob.parameters.map(p=>({...p}));if(suffix==="permutation"&&b.name==="exchange"){need(expected.length===16&&expected[12].name==="ex_first_at","exact old exchange formal");expected.splice(12,1);}
   if(b.parameters.length===expected.length+1){need(b.parameters.at(-1).type==="u64"&&b.parameters.at(-1).name==="shared_bytes_"+b.name,"explicit fresh width");blocksWithWidth[shared].add(b.name);}
   need(equal(b.parameters.slice(0,expected.length),expected)&&[expected.length,expected.length+1].includes(b.parameters.length),"complete ordered block parameter relation");
  }
  need(blocksWithWidth[shared].has(newer[shared].entry),"fixed width enters shared function");
  for(const n of [n32,n64]){
   need(equal(newer[shared].parameters.slice(0,-1),old[n].parameters)&&equal(newer[shared].results,old[n].results)&&newer[shared].effects===old[n].effects,"whole corresponding original signature");
   if(suffix==="permutation"){
    need(old[n].entry!=="exchange","exchange is not an external function entry");const edges=[];
    for(const b of old[n].blocks){const t=b.terminal;if(t.op==="jump"&&t.to==="exchange")edges.push({from:b.name,arm:"jump",args:t.args});if(t.op==="branch")for(const arm of ["yes","no"])if(t[arm].to==="exchange")edges.push({from:b.name,arm,args:t[arm].args});}
    need(edges.length===1&&edges[0].from==="compare_pair"&&edges[0].arm==="yes","complete unique incoming exchange edge");
    sourceRelations.push({original:n,sole_exchange_entry:edges[0],reason:"The removed ex_first_at value is constrained by this sole predecessor on every reachable exchange visit."});
   }
  }
 }
 need(Object.keys(input.functions).length===12&&Object.keys(generated.functions).length===6,"complete12 to6 population");
 const callerNames=["r56_sgd_rankn_make_v4","r56_sgd_rankn_pointwise_layout_v4"];
 need(equal(Object.keys(input.callers).sort(),callerNames.slice().sort())&&equal(Object.keys(generated.callers).sort(),callerNames.slice().sort()),"two whole callers");
 for(const n of callerNames){need(unit.split(input.callers[n]).length===2,"whole original caller in parent");old[n]=readFunction(input.callers[n]);newer[n]=readFunction(generated.callers[n]);need(equal(signature(old[n]),signature(newer[n]))&&equal(old[n].parameters,newer[n].parameters)&&old[n].entry===newer[n].entry,"caller ABI preserved");}
 const sigs=allSignatures(unit);for(const [n,f]of Object.entries(newer))sigs[n]=signature(f);
 const typedProof=Object.values(newer).map(f=>typed(f,sigs));
 const dependencies={};for(const n of Object.keys(sharedToOriginal))dependencies[n]=[...new Set(newer[n].blocks.flatMap(b=>b.operations.filter(o=>o.operation==="call"&&sharedToOriginal[o.attributes.function]).map(o=>o.attributes.function)))];
 const seen=new Set(),active=new Set(),order=[];
 function visit(n){need(!active.has(n),"acyclic complete width helper dependency");if(seen.has(n))return;active.add(n);for(const c of dependencies[n])visit(c);active.delete(n);seen.add(n);order.push(n);}
 for(const n of Object.keys(dependencies))visit(n);
 const proof=[];
 for(const shared of order){
  const f=newer[shared],isPermutation=shared.includes("_permutation_");
  for(const width of [4,8]){
   const original=old[sharedToOriginal[shared][width]];
   for(const b of original.blocks){
    const nb=f.blocks.find(x=>x.name===b.name);let args=b.parameters.map((p,index)=>({kind:"parameter",index,type:p.type}));
    if(isPermutation&&b.name==="exchange")args[12]=exchangeAddress(args);
    const newerArgs=args.slice();if(isPermutation&&b.name==="exchange")newerArgs.splice(12,1);if(blocksWithWidth[shared].has(b.name))newerArgs.push(constant("u64",width));
    const a=projectWidthBlock(original,b,args,{derived:false,width,sharedToOriginal,widthBlocks:new Set(),permutation:isPermutation});
    const z=projectWidthBlock(f,nb,newerArgs,{derived:true,width,sharedToOriginal,widthBlocks:blocksWithWidth[shared],permutation:isPermutation});
    need(equal(a.events,z.events),"full ordered calls/read/write/trap operands "+original.name+"/"+b.name);
    need(equal(cleanTerminal(a.terminal),cleanTerminal(z.terminal)),"complete exact successor/return "+original.name+"/"+b.name);
    proof.push({original:original.name,shared,width,block:b.name,original_parameters:b.parameters,derived_parameters:nb.parameters,original_input_domain:args,derived_inputs:newerArgs,original:a,derived:z});
   }
  }
 }
 need(proof.length===86,"all86 original width-helper blocks");
 const callerProof=[];
 for(const name of callerNames){
  const f=old[name],g=newer[name];need(f.blocks.length===g.blocks.length&&equal(f.blocks.map(b=>b.name),g.blocks.map(b=>b.name)),"whole caller block population");
  for(const b of f.blocks){
   const nb=g.blocks.find(x=>x.name===b.name);need(equal(b.parameters,nb.parameters),"whole ordered caller parameters");
   const args=b.parameters.map((p,index)=>({kind:"parameter",index,type:p.type}));
   const a=projectWidthBlock(f,b,args,{derived:false,width:null,sharedToOriginal,widthBlocks:new Set(),permutation:false});
   const z=projectWidthBlock(g,nb,args,{derived:true,width:null,sharedToOriginal,widthBlocks:new Set(),permutation:false});
   need(equal(a.events,z.events)&&equal(cleanTerminal(a.terminal),cleanTerminal(z.terminal)),"complete caller event/edge relation "+name+"/"+b.name);
   callerProof.push({name,block:b.name,original:a,derived:z});
  }
 }
 return {schema:"heptatorch.complete_symbolic_width_cache_source_relation.v1",status:"PASS_12_TO_6_COMPLETE_SOURCE_AND_TWO_CALLERS_ONLY",sourceRelations,typedProof,dependency_order:order,dependencies,proof,callerProof,counts:{original_helpers:12,new_helpers:6,width_specializations:12,original_helper_blocks:86,caller_functions:2,caller_blocks:callerProof.length,max_new_block_parameters:Math.max(...typedProof.flatMap(x=>x.blocks.map(b=>b.parameters.length)))},scope:{u64_and_usize_bits:64,pure_total_wrapping_arithmetic:true,all_source_calls_and_their_order_preserved_by_complete_width_specialization:true,exchange_address_constraint_has_exact_sole_predecessor:true,no_new_buffer_read_write_or_first_trap:true,original_mode_helpers_not_rerun:true,native_executed:false,whole_runtime_calls_and_imports_pending:true,arbitrary_exported_width_not_qualified:true,Owner_qualification:false}};
}
