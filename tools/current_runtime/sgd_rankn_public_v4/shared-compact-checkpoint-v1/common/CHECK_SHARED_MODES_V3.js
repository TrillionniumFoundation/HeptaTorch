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
 }need(Object.keys(sig).length===173,"fixed whole original unit declaration population");return sig;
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
function evaluator(newFunctions,dispatchNames){
 function evaluate(f,start,args,primary,mode,operations,trace,depth=0){
  need(depth<=8,"bounded exact helper evaluation");const bm=Object.fromEntries(f.blocks.map(b=>[b.name,b]));let current=start,values=args,visits=0;
  const mapEdge=(edge,env)=>{
   let a=edge.args.map(n=>{need(Object.hasOwn(env,n),"edge value");return env[n];});
   if(primary&&primary.has(edge.to)&&mode!==null){
    need(a.length&&equal(a.at(-1),constant("u64",mode)),"immutable mode passed to original destination");
    a=a.slice(0,-1);
   }
   return {to:edge.to,args:a};
  };
  while(true){
   need(visits++<64,"acyclic added control region");
   const b=bm[current];need(b&&values.length===b.parameters.length,"evaluate exact block arity");
   const env={};for(let i=0;i<values.length;i++)env[b.parameters[i].name]=values[i];
   trace.push({function:f.name,block:b.name,parameters:b.parameters,values});
   for(const o of b.operations){
    const a=o.arguments.map(n=>{need(Object.hasOwn(env,n),"eval input");return env[n];});
    const folded=fold(o.operation,o.type,a,o.attributes);
    if(folded!==null){env[o.result]=folded;continue;}
    if(o.operation==="call"&&dispatchNames.has(o.attributes.function)){
     const helper=newFunctions[o.attributes.function];const terminal=evaluate(helper,helper.entry,a,null,null,operations,trace,depth+1);
     need(terminal.op==="ret"&&terminal.args.length===1,"dispatch helper one actual return");env[o.result]=terminal.args[0];continue;
    }
    const operation={operation:o.operation,type:o.type,arguments:a,attributes:o.attributes};
    operations.push(operation);env[o.result]={kind:"result",type:o.type,index:operations.length-1};
   }
   const t=b.terminal;
   if(t.op==="ret")return {op:"ret",args:t.args.map(n=>{need(Object.hasOwn(env,n),"return value");return env[n];})};
   if(t.op==="jump"){
    const e=mapEdge(t,env);
    if(primary?.has(e.to))return {op:"jump",...e};
    current=t.to;values=t.args.map(n=>env[n]);continue;
   }
   const cond=env[t.condition];need(cond?.type==="bool","evaluated branch type");
   if(isConstant(cond)){
    const edge=cond.value==="0"?t.no:t.yes,e=mapEdge(edge,env);
    if(primary?.has(e.to))return {op:"jump",...e};
    current=edge.to;values=edge.args.map(n=>env[n]);continue;
   }
   need(primary&&primary.has(t.yes.to)&&primary.has(t.no.to),"nonconstant branch targets original CFG only");
   return {op:"branch",condition:cond,yes:mapEdge(t.yes,env),no:mapEdge(t.no,env)};
  }
 }
 return evaluate;
}
function verify(input,generated,unit){
 const old={};for(const [name,text]of Object.entries(input.functions)){old[name]=readFunction(text);need(old[name].name===name,"old key");}
 need(equal(Object.keys(old).sort(),["r43_sgd_step_v2","r56_sgd_rankn_step_v4","r43_sgd_command_v2","r43_sgd_command_v3","r56_sgd_rankn_command_v4"].sort()),"fixed original five functions");
 for(const [name,f]of Object.entries(old))need(unit.split(f.text||input.functions[name]).length===2,"complete original body occurs exactly once");
 const newer={};for(const [name,text]of Object.entries(generated.new_functions)){newer[name]=readFunction(text);need(newer[name].name===name,"new key");}
 const coreNames=["r56_sgd_shared_step_v1","r56_sgd_shared_command_v1"],dispatchNames=new Set(Object.keys(newer).filter(n=>!old[n]&&!coreNames.includes(n)));
 need(dispatchNames.size===12&&Object.keys(newer).length===19,"complete new population");
 const sigs=allSignatures(unit);for(const [name,f]of Object.entries(newer)){if(sigs[name])need(equal(sigs[name],signature(f)),"all five original exported ABIs unchanged");sigs[name]=signature(f);}
 const typedRelations=Object.values(newer).map(f=>typed(f,sigs));
 const evaluate=evaluator(newer,dispatchNames),dispatchProof=[];
 for(const name of dispatchNames){
  const f=newer[name];need(f.parameters.at(-1).type==="u64","helper mode type");
  for(const mode of [2,3,4]){
   const args=f.parameters.slice(0,-1).map((p,index)=>({kind:"parameter",index,type:p.type}));args.push(constant("u64",mode));
   const operations=[],trace=[],terminal=evaluate(f,f.entry,args,null,null,operations,trace);
   need(operations.length===1&&operations[0].operation==="call"&&!dispatchNames.has(operations[0].attributes.function)&&!coreNames.includes(operations[0].attributes.function),"exactly one original callee, no other effect or opaque operation");
   need(equal(operations[0].arguments,args.slice(0,-1)),"all original arguments in original order");
   need(equal(terminal,{op:"ret",args:[{kind:"result",type:f.results[0],index:0}]}),"returns exact original callee result");
   dispatchProof.push({helper:name,mode,operations,terminal,trace});
  }
 }
 const expected=[
  ["r43_sgd_step_v2","r56_sgd_shared_step_v1",2],
  ["r56_sgd_rankn_step_v4","r56_sgd_shared_step_v1",4],
  ["r43_sgd_command_v2","r56_sgd_shared_command_v1",2],
  ["r43_sgd_command_v3","r56_sgd_shared_command_v1",3],
  ["r56_sgd_rankn_command_v4","r56_sgd_shared_command_v1",4]
 ];
 const proof=[],wrapperProof=[];
 for(const [name,cn,mode]of expected){
  const o=old[name],w=newer[name],core=newer[cn];
  need(equal(signature(o),signature(w))&&w.entry===o.entry&&equal(w.parameters,o.parameters),"original wrapper ABI and entry");
  need(w.blocks.length===1&&w.blocks[0].operations.length===2,"wrapper exact two statements");
  const [tag,call]=w.blocks[0].operations;
  need(tag.operation==="const"&&tag.type==="u64"&&equal(tag.arguments,[])&&equal(tag.attributes,{value:String(mode)}),"actual wrapper fixed mode");
  need(call.operation==="call"&&call.type==="u64"&&equal(call.attributes,{function:cn})&&equal(call.arguments,[...w.parameters.map(p=>p.name),tag.result]),"wrapper complete forwarded arguments");
  need(equal(w.blocks[0].terminal,{op:"ret",args:[call.result]}),"wrapper returns shared result");
  need(equal(core.parameters.slice(0,-1).map(p=>p.type),o.parameters.map(p=>p.type))&&core.parameters.at(-1).type==="u64"&&equal(core.results,o.results)&&core.effects===o.effects,"shared core complete ABI");
  wrapperProof.push({name,mode,core:cn,wrapper:w});
  const primary=new Set(o.blocks.map(b=>b.name));
  for(const b of o.blocks){
   const cb=core.blocks.find(x=>x.name===b.name);need(cb&&equal(cb.parameters.slice(0,-1).map(p=>p.type),b.parameters.map(p=>p.type))&&cb.parameters.at(-1).type==="u64","whole corresponding original block");
   const args=b.parameters.map((p,index)=>({kind:"parameter",index,type:p.type}));
   const originalOperations=[],originalTrace=[],newOperations=[],newTrace=[];
   const originalTerminal=evaluate(o,b.name,args,primary,null,originalOperations,originalTrace);
   const newTerminal=evaluate(core,b.name,[...args,constant("u64",mode)],primary,mode,newOperations,newTrace);
   need(equal(originalOperations,newOperations),"full ordered operations, calls and values: "+name+"/"+b.name);
   need(equal(originalTerminal,newTerminal),"full successor/return relation: "+name+"/"+b.name);
   proof.push({original:name,mode,core:cn,block:b.name,parameters:b.parameters,original_operations:originalOperations,derived_operations:newOperations,original_terminal:originalTerminal,derived_terminal:newTerminal,original_trace:originalTrace,derived_trace:newTrace});
  }
 }
 need(proof.length===115,"all 115 original blocks, no sample reduction");
 return {schema:"heptatorch.sgd.shared_modes.complete_typed_ssa_projection.v1",status:"PASS_COMPLETE_FIXED_MODE_SOURCE_PROJECTION_ONLY",counts:{original_functions:5,original_blocks:115,new_functions:19,new_helpers:14,dispatch_helpers:12,dispatch_mode_proofs:36,typed_blocks:typedRelations.reduce((n,r)=>n+r.blocks.length,0)},wrapperProof,typedRelations,dispatchProof,proof,scope:{u64_and_usize_bits:64,all_scalar_payloads_and_buffer_contents_symbolic:true,no_native_or_VM_run:true,old_first_trap_and_ordered_calls_preserved_under_original_callee_contracts:true,new_native_call_frames_and_global_machine_limits_require_actual_machine64:true,new_helpers_exported_not_independently_qualified:true,whole_Owner_or_runtime_qualification:false}};
}
