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
 }need(Object.keys(sig).length===184,"fixed complete 95-definition plus 89-import unit declaration population");return sig;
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

function verifySharedLoops(input,generated,parentUnit,candidateUnit){
 const old=Object.fromEntries(Object.entries(input.functions).map(([n,t])=>{const f=readFunction(t);need(f.name===n&&parentUnit.split(t).length===2,"whole fixed original body");return[n,f];}));
 const newer=Object.fromEntries(Object.entries(generated.functions).map(([n,t])=>{const f=readFunction(t);need(f.name===n&&candidateUnit.split(t).length===2,"whole new body");return[n,f];}));
 const specs=[
 ["r43_sgd_fill_v2","r56_sgd_rankn_fill_v4","r56_sgd_shared_fill_loop_v1","r56_sgd_shared_call_3_v1"],
 ["r43_sgd_scale_tensor_v2","r56_sgd_rankn_scale_tensor_v4","r56_sgd_shared_scale_loop_v1","r56_sgd_shared_call_4_v1"],
 ["r43_sgd_add_tensor_v2","r56_sgd_rankn_add_tensor_v4","r56_sgd_shared_add_loop_v1","r56_sgd_shared_call_5_v1"],
 ["r43_sgd_add_new_v2","r56_sgd_rankn_add_new_v4","r56_sgd_shared_add_new_loop_v1","r56_sgd_shared_call_6_v1"]];
 const accessSpecs=[
 ["r56_sgd_rankn_cached_get_v4","r56_sgd_shared_mode_get_v1","tget",[0,1,2]],
 ["r56_sgd_rankn_cached_store_v4","r56_sgd_shared_mode_store_v1","r43_sgd_store_v2",[0,1,2,3,4]],
 ["r56_sgd_rankn_overlap_v4","r56_sgd_shared_mode_overlap_v1","integer_inplace_overlap",[0,1,2]]];
 const expectedNew=[...accessSpecs.map(x=>x[1]),...specs.flatMap(x=>x.slice(0,3)),"r56_sgd_shared_step_v1"].sort();
 const expectedRemoved=[...accessSpecs.map(x=>x[0]),...specs.map(x=>x[3])].sort();
 need(equal(Object.keys(newer).sort(),expectedNew)&&equal([...generated.removed_functions].sort(),expectedRemoved),"exact new and removed populations");
 need(Object.keys(old).length===16,"all sixteen complete original functions");
 const sigs=allSignatures(candidateUnit);for(const f of Object.values(newer))need(equal(sigs[f.name],signature(f)),"all current unit ABI definitions");
 const typedRelations=Object.values(newer).map(f=>typed(f,sigs));
 const accessorProof=[],accessByName={};
 for(const [oldName,newName,legacy,indexes]of accessSpecs){
  const o=old[oldName],n=newer[newName],gate=n.blocks[0];
  need(n.entry===gate.name&&gate.name==="mode_select"&&n.blocks.length===o.blocks.length+1,"accessor single new initial guard");
  need(equal(n.blocks.slice(1),o.blocks),"every old accessor block and ordered operation byte-token identical");
  need(equal(signature(n),{parameters:[...signature(o).parameters,"u64"],results:o.results,effects:o.effects}),"accessor exact extra mode ABI");
  need(gate.operations.length===2,"mode guard has only two pure operations");
  const [tag,test]=gate.operations;need(tag.operation==="const"&&tag.type==="u64"&&equal(tag.attributes,{value:"4"})&&tag.arguments.length===0,"guard exact four");
  need(test.operation==="compare.eq"&&test.type==="bool"&&equal(test.arguments,[gate.parameters.at(-1).name,tag.result])&&equal(test.attributes,{}),"mode compare before all reads");
  const t=gate.terminal;
  need(t.op==="branch"&&t.condition===test.result&&t.yes.to===o.entry&&equal(t.yes.args,gate.parameters.slice(0,-1).map(p=>p.name))&&t.no.to==="old"&&equal(t.no.args,indexes.map(i=>gate.parameters[i].name)),"exact original entry or legacy branch arguments");
  const legacyBlock=o.blocks.find(b=>b.name==="old");need(legacyBlock&&legacyBlock.operations.length===1,"legacy has exactly original opaque call");
  const call=legacyBlock.operations[0];need(call.operation==="call"&&call.type==="u64"&&equal(call.arguments,legacyBlock.parameters.map(p=>p.name))&&equal(call.attributes,{function:legacy})&&equal(legacyBlock.terminal,{op:"ret",args:[call.result]}),"legacy exact original operation and return");
  accessByName[newName]={oldName,legacy,indexes};
  accessorProof.push({oldName,newName,legacy,indexes,complete_original:o,complete_new:n,scope:"The pure initial mode guard precedes every descriptor read; mode 4 executes the original complete accessor, other modes execute its original legacy call."});
 }
 function evaluate(f,start,args,primary,project,normalize){
  const blocks=Object.fromEntries(f.blocks.map(b=>[b.name,b])),operations=[],trace=[];let current=start,values=args,visits=0;
  const edges=e=>{const a=e.args.map(v=>{need(Object.hasOwn(environment,v),"complete edge value");return environment[v];});return project(e.to,a);};let environment={};
  while(true){
   need(visits++<32,"bounded added acyclic region");
   const b=blocks[current];need(b&&values.length===b.parameters.length,"complete block argument arity");
   environment=Object.fromEntries(b.parameters.map((p,i)=>[p.name,values[i]]));trace.push({block:b.name,parameters:b.parameters,values,ordered_source:b.operations,terminal:b.terminal});
   for(const o of b.operations){
    let a=o.arguments.map(v=>{need(Object.hasOwn(environment,v),"complete operation value");return environment[v];});
    const v=fold(o.operation,o.type,a,o.attributes);if(v!==null){environment[o.result]=v;continue;}
    let attrs=o.attributes;if(o.operation==="call"&&normalize){const normalized=normalize(o,a);if(normalized){a=normalized.arguments;attrs=normalized.attributes;}}
    operations.push({operation:o.operation,type:o.type,arguments:a,attributes:attrs});
    environment[o.result]={kind:"result",type:o.type,index:operations.length-1};
   }
   const t=b.terminal;
   if(t.op==="ret")return{operations,terminal:{op:"ret",args:t.args.map(v=>{need(Object.hasOwn(environment,v),"return value");return environment[v];})},trace};
   if(t.op==="jump"){
    const raw=t.args.map(v=>environment[v]);if(primary.has(t.to))return{operations,terminal:{op:"jump",...edges(t)},trace};current=t.to;values=raw;continue;
   }
   const cond=environment[t.condition];need(cond?.type==="bool","typed branch condition");
   if(isConstant(cond)){const e=cond.value==="0"?t.no:t.yes;if(primary.has(e.to))return{operations,terminal:{op:"jump",...edges(e)},trace};current=e.to;values=e.args.map(v=>environment[v]);continue;}
   need(primary.has(t.yes.to)&&primary.has(t.no.to),"nonconstant condition retains original CFG targets");
   return{operations,terminal:{op:"branch",condition:cond,yes:edges(t.yes),no:edges(t.no)},trace};
  }
 }
 const loopProof=[],wrapperProof=[],dispatchProof=[],visitedSynthetic=new Set();
 for(const [legacyName,modernName,coreName,dispatchName]of specs){
  const legacy=old[legacyName],modern=old[modernName],core=newer[coreName];
  need(equal(legacy.blocks.map(b=>b.name),modern.blocks.map(b=>b.name)),"same complete original block population");
  const primary=new Set(modern.blocks.map(b=>b.name)),coreByName=Object.fromEntries(core.blocks.map(b=>[b.name,b]));
  need(core.blocks.length===modern.blocks.length+2,"only two snapshot selector arms");
  need(equal(core.parameters.slice(0,-1),modern.parameters)&&core.parameters.at(-1).type==="u64","core ABI exact original plus mode");
  for(const [name,mode]of[[legacyName,2],[modernName,4]]){
   const f=old[name],w=newer[name];need(equal(signature(w),signature(f))&&equal(w.parameters,f.parameters)&&w.entry===f.entry,"old wrapper full ABI");
   need(w.blocks.length===1&&w.blocks[0].operations.length===2,"wrapper only literal and call");
   const b=w.blocks[0],[tag,call]=b.operations;
   need(tag.operation==="const"&&tag.type==="u64"&&equal(tag.attributes,{value:String(mode)})&&tag.arguments.length===0,"wrapper immutable exact mode");
   need(call.operation==="call"&&call.type==="u64"&&equal(call.arguments,[...f.parameters.map(p=>p.name),tag.result])&&equal(call.attributes,{function:coreName})&&equal(b.terminal,{op:"ret",args:[call.result]}),"wrapper exact core call and return");
   wrapperProof.push({name,mode,full_original:f,full_wrapper:w,coreName});
  }
  for(const mode of[2,3,4]){
   const target=mode===4?modern:legacy,targetBlocks=Object.fromEntries(target.blocks.map(b=>[b.name,b]));
   const project=(to,args)=>{
    need(equal(args.at(-1),constant("u64",mode)),"immutable mode on every original CFG edge");let rest=args.slice(0,-1);const ob=targetBlocks[to];
    need(ob,"original target");
    if(mode!==4){for(const x of rest.slice(ob.parameters.length))need(equal(x,constant("u64",0)),"legacy cache zero induction on every edge");rest=rest.slice(0,ob.parameters.length);}
    need(rest.length===ob.parameters.length,"complete projected argument population");return{to,args:rest};
   };
   const normalize=(op,args)=>{
    const a=accessByName[op.attributes.function];if(!a)return null;
    need(equal(args.at(-1),constant("u64",mode)),"accessor exact immutable mode");
    const oldArgs=args.slice(0,-1);
    return mode===4?{arguments:oldArgs,attributes:{function:a.oldName}}:{arguments:a.indexes.map(i=>oldArgs[i]),attributes:{function:a.legacy}};
   };
   for(const ob of target.blocks){
    const mb=modern.blocks.find(b=>b.name===ob.name),nb=coreByName[ob.name];need(nb&&equal(nb.parameters.slice(0,-1),mb.parameters)&&nb.parameters.at(-1).type==="u64","whole original block parameters plus exact mode");
    need(equal(mb.parameters.slice(0,ob.parameters.length),ob.parameters),"legacy original parameter prefix");
    const args=ob.parameters.map((p,i)=>({kind:"parameter",index:i,type:p.type}));
    const newArgs=[...args,...mb.parameters.slice(ob.parameters.length).map(p=>{need(p.type==="u64"&&p.name.includes("_cached_"),"only new scalar cache parameters");return constant("u64",0);}),constant("u64",mode)];
    const before=evaluate(target,ob.name,args,primary,(to,a)=>({to,args:a}),null);
    const after=evaluate(core,ob.name,newArgs,primary,project,normalize);
    need(equal(before.operations,after.operations),"complete ordered operations and original opaque calls "+coreName+"/"+mode+"/"+ob.name);
    need(equal(before.terminal,after.terminal),"complete original branch/return relation "+coreName+"/"+mode+"/"+ob.name);
    for(const t of after.trace)if(!primary.has(t.block))visitedSynthetic.add(coreName+"/"+t.block);
    loopProof.push({core:coreName,old:target.name,mode,block:ob.name,original_parameters:ob.parameters,source_core_parameters:nb.parameters,before,after});
   }
   const dispatch=old[dispatchName],args=dispatch.parameters.slice(0,-1).map((p,i)=>({kind:"parameter",index:i,type:p.type}));args.push(constant("u64",mode));
   const observed=evaluate(dispatch,dispatch.entry,args,new Set(),(to,a)=>({to,args:a}),null);
   need(observed.operations.length===1&&equal(observed.operations[0],{operation:"call",type:"u64",arguments:args.slice(0,-1),attributes:{function:target.name}})&&equal(observed.terminal,{op:"ret",args:[{kind:"result",type:"u64",index:0}]}),"removed dispatcher exact selected old loop");
   dispatchProof.push({dispatch:dispatchName,core:coreName,mode,observed});
  }
  for(const b of core.blocks)if(!primary.has(b.name))need(visitedSynthetic.has(coreName+"/"+b.name),"all added blocks covered");
 }
 const priorStep=input.functions.r56_sgd_shared_step_v1,newStep=generated.functions.r56_sgd_shared_step_v1;
 let reversedStep=newStep,total=0;
 for(const spec of specs){const from='{"function":"'+spec[2]+'"}',to='{"function":"'+spec[3]+'"}';const count=reversedStep.split(from).length-1;need(count>=1,"actual step site");total+=count;reversedStep=reversedStep.split(from).join(to);}
 need(total===6&&reversedStep===priorStep,"whole step exactly six callee replacements and full inverse");
 let expected=parentUnit;
 for(const name of expectedRemoved){const body=input.functions[name];need(expected.split(body).length===2,"whole removed body once");expected=expected.replace(body,"");}
 for(const [name,body]of Object.entries(generated.functions)){if(input.functions[name]){need(expected.split(input.functions[name]).length===2,"whole retained replacement once");expected=expected.replace(input.functions[name],body);}else expected+=body;}
 const oldExports=parentUnit.match(/^exports\(([^\n]*)\)\n/m);need(oldExports,"whole original exports");
 const priorExports=oldExports[1]?oldExports[1].split(","):[];
 need(priorExports.length===95&&new Set(priorExports).size===95,"complete original95 exports");
 const addedNames=Object.keys(generated.functions).filter(n=>!input.functions[n]);
 const nextExports=[...priorExports.filter(n=>!expectedRemoved.includes(n)),...addedNames];
 need(nextExports.length===95&&new Set(nextExports).size===95,"complete new95 exports");
 const newExportLine="exports("+nextExports.join(",")+")\n";
 need(expected.split(oldExports[0]).length===2,"one whole original export header");
 expected=expected.replace(oldExports[0],newExportLine);
 need(expected===candidateUnit,"complete unit forward source relation including exports");
 const actualExports=candidateUnit.match(/^exports\(([^\n]*)\)\n/m);
 need(actualExports&&actualExports[0]===newExportLine,"exact complete candidate exports");
 for(const n of expectedRemoved)need(!nextExports.includes(n),"removed private export absent");
 for(const n of addedNames)need(nextExports.includes(n),"all new physical exports explicit");
 const parentSigs=allSignatures(parentUnit);
 for(const [name,sig]of Object.entries(parentSigs))if(!expectedRemoved.includes(name))need(equal(sig,sigs[name]),"every retained complete-unit ABI unchanged");
 for(const name of expectedRemoved)need(!sigs[name]&&!candidateUnit.includes('{"function":"'+name+'"}'),"no removed declaration or call");
 return{schema:"heptatorch.complete_shared_loop_source_proof.v1",status:"PASS_ALL_FOUR_FULL_LOOP_PAIRS_AND_MODE_FIRST_ACCESSORS_SOURCE_ONLY",counts:{original_functions:16,new_functions:16,unit_declarations:184,accessors:3,loop_pairs:4,wrapper_functions:8,mode_block_relations:loopProof.length,dispatch_mode_relations:dispatchProof.length,covered_added_blocks:visitedSynthetic.size,max_parameters:Math.max(...typedRelations.flatMap(x=>x.blocks.map(b=>b.parameters.length)))},typedRelations,accessorProof,wrapperProof,loopProof,dispatchProof,complete_export_relation:{before:oldExports[0],after:newExportLine,retained:88,removed:expectedRemoved,added:addedNames,new_exports_independently_qualified:false},whole_shared_step_relation:{before:priorStep,after:newStep,changed_calls:6},scope:{u64_usize_bits:64,all_original_scalar_payloads_and_buffer_contents_symbolic:true,legacy_no_added_metadata_reads:true,first_trap_and_ordered_memory_calls_preserved_under_original_callee_contracts:true,new_native_stack_image_and_public_execution_pending:true,arbitrary_new_exported_mode_not_qualified:true,Owner_cached_metadata_admission_not_proven_here:true}};
}
