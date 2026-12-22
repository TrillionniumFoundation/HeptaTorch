"use strict";
function verifyPermuteSource(component, originalUnits) {
 let checks=0; const facts=[]; const need=(ok,label)=>{checks++;if(!ok)throw Error(label);};
 const parameters=text=>text?text.split(",").map(x=>{const p=x.split(":");need(p.length===2,"typed parameter");return {name:p[0],type:p[1]};}):[];
 const headers=new Map();
 function signature(line){const m=line.match(/^fn ([A-Za-z0-9_]+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (entry\(([^)]+)\)|external\(\))$/);need(!!m,"actual ABI header");return {name:m[1],parameters:parameters(m[2]),returns:m[3]?m[3].split(","):[],entry:m[6]||null,header:line};}
 for(const unit of Object.values(originalUnits)){const local=new Set();for(const line of unit.split("\n"))if(line.startsWith("fn ")){const s=signature(line);need(!local.has(s.name),"unique unit signature");local.add(s.name);if(headers.has(s.name)){const a=headers.get(s.name);need(a.parameters.map(x=>x.type).join(",")===s.parameters.map(x=>x.type).join(",")&&a.returns.join(",")===s.returns.join(","),"consistent actual signature "+s.name);}else headers.set(s.name,s);}}
 for(const row of component.complete_replacements){
  const lines=row.complete_after.trimEnd().split("\n"),fn=signature(lines[0]);need(fn.header===signature(row.complete_before.split("\n")[0]).header,"unchanged ABI and effects");
  const blocks=new Map();let current=null,ended=false;const defs=new Set();
  for(let i=1;i<lines.length;i++){const line=lines[i];if(line==="end"){need(i===lines.length-1,"terminal end");ended=true;continue;}const b=line.match(/^block ([A-Za-z0-9_]+)\(([^)]*)\)$/);if(b){need(!blocks.has(b[1]),"unique block");current={name:b[1],parameters:parameters(b[2]),lines:[]};blocks.set(b[1],current);continue;}need(current&&line.startsWith("  "),"instruction within block");current.lines.push(line.trim());}
  need(ended&&blocks.has(fn.entry),"entry exists");need(blocks.size<=256,"fixed blocks/function limit");need(blocks.get(fn.entry).parameters.map(x=>x.type).join(",")===fn.parameters.map(x=>x.type).join(","),"entry ABI");let calls=0,instructions=0;const callees=new Set();
  for(const block of blocks.values()){
   const scope=new Map();for(const p of block.parameters){need(!defs.has(p.name),"unique SSA parameter "+p.name);defs.add(p.name);scope.set(p.name,p.type);}let terminal=false;
   const get=n=>{need(scope.has(n),"defined block-local value "+fn.name+"/"+block.name+"/"+n);return scope.get(n);};
   const args=t=>t?t.split(","):[];
   const target=(name,a)=>{need(blocks.has(name),"defined branch target");const p=blocks.get(name).parameters;need(a.length===p.length,"branch arity "+name);a.forEach((n,i)=>need(get(n)===p[i].type,"branch type "+name));};
   for(const line of block.lines){need(!terminal,"no instructions after terminator");instructions++;
    let m=line.match(/^branch ([A-Za-z0-9_]+) ([A-Za-z0-9_]+)\(([^)]*)\) ([A-Za-z0-9_]+)\(([^)]*)\)$/);if(m){need(get(m[1])==="bool","branch condition");target(m[2],args(m[3]));target(m[4],args(m[5]));terminal=true;continue;}
    m=line.match(/^jump ([A-Za-z0-9_]+)\(([^)]*)\)$/);if(m){target(m[1],args(m[2]));terminal=true;continue;}
    m=line.match(/^ret\(([^)]*)\)$/);if(m){const a=args(m[1]);need(a.length===fn.returns.length,"return arity");a.forEach((n,i)=>need(get(n)===fn.returns[i],"return type"));terminal=true;continue;}
    m=line.match(/^([A-Za-z0-9_]+):([A-Za-z0-9_]+) = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?$/);need(!!m,"actual instruction syntax "+line);
    const [,name,type,op,argtext,attrs]=m,a=args(argtext),types=a.map(get);need(!defs.has(name),"unique SSA result "+name);
    if(op==="const"){need(a.length===0&&type==="u64","u64 constant");const v=JSON.parse(attrs);need(typeof v.value==="number"&&v.value>=0,"literal unsigned value");}
    else if(op==="call"){calls++;const d=JSON.parse(attrs);need(Object.keys(d).length===1&&typeof d.function==="string","call metadata");need(headers.has(d.function),"actual callee "+d.function);const s=headers.get(d.function);need(s.parameters.length===a.length,"call arity "+d.function);s.parameters.forEach((p,i)=>need(p.type===types[i],"call type "+d.function));need(s.returns.length===1&&s.returns[0]===type,"call result "+d.function);const buffers=a.filter((n,i)=>["mutbuf","readbuf"].includes(s.parameters[i].type));need(buffers.length<=1 || (fn.name==="to_command" && new Set(buffers).size===buffers.length && row.complete_before.includes(line)),"single-buffer call or unchanged distinct-buffer command call");callees.add(d.function);}
    else if(op.startsWith("compare."))need(a.length===2&&types[0]===types[1]&&type==="bool"&&["u64","bool"].includes(types[0]),"typed comparison");
    else if(op.startsWith("bool."))need(a.length===2&&types.every(t=>t==="bool")&&type==="bool","boolean operation");
    else if(op.startsWith("int.")||op.startsWith("bit."))need(a.length===2&&types.every(t=>t==="u64")&&type==="u64","integer operation");
    else if(op==="select")need(a.length===3&&types[0]==="bool"&&types[1]===types[2]&&type===types[1],"select type");
    else need(false,"unreviewed opcode "+op);
    defs.add(name);scope.set(name,type);
   }need(terminal,"explicit terminator");
  }facts.push({name:fn.name,blocks:blocks.size,instructions,calls,complete_callees:[...callees].sort(),ssa_names:defs.size});
 }
 const metrics=[];for(const [label,unit] of Object.entries(originalUnits)){let after=unit;const rows=component.complete_replacements.filter(r=>r.placement.path.endsWith("_"+label+".hepta"));for(const row of rows){need(after.split(row.complete_before).length===2,"unique actual whole-unit body");after=after.replace(row.complete_before,row.complete_after);}for(const d of component.required_external_declarations||[]){if(d.consumer_unit.path.endsWith("_"+label+".hepta")){need(!after.includes(d.abi),"missing import is explicitly added once");after=d.abi+"\n"+after;}}const signatures=(after.match(/^fn /gm)||[]).length,instructions=(after.match(/^  \S/gm)||[]).length,blocks=(after.match(/^block /gm)||[]).length;need(signatures<=256&&instructions<=8192&&blocks<=2560,"local fixed signature/block/instruction caps");const external=new Set(after.split("\n").filter(l=>l.startsWith("fn ")&&l.endsWith(" external()")).map(l=>l.slice(3,l.indexOf("("))));const callLines=after.split("\n").filter(l=>l.includes(" = call("));metrics.push({unit:label,signatures,instructions,blocks,calls:callLines.length,external_calls:callLines.filter(l=>external.has(JSON.parse(l.slice(l.indexOf("{"))).function)).length,complete_replacements:rows.length});}
 return {schema:"heptatorch.native-permute.finite-source-ssa-review.v1",classification:"HOSTED_JAVASCRIPT_SOURCE_ONLY",checks,functions:facts,local_unit_metrics:metrics,actual_compiler:false,full64_graph:false,scope:"Six complete bodies; actual three-unit ABI declarations, block-local SSA and typed edges, single-buffer kernel calls and exact unchanged distinct-buffer command calls, unchanged ABI/effects, and local fixed caps. Not compiler execution or the full main/probe graph."};
}
return verifyPermuteSource;
