(function(U,bodies,functions){
"use strict";
const need=(v,m)=>{if(!v)throw Error(m)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function parse(text){
 const h=/^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)\n/.exec(text);
 need(h,"function header");const blocks={},order=[];let block=null;
 for(const line of text.slice(h[0].length).trimEnd().split("\n")){
  if(line==="end")continue;
  const b=/^block (\w+)\(([^)]*)\)$/.exec(line);
  if(b){need(!(b[1]in blocks),"unique block");block={name:b[1],parameters:b[2]?b[2].split(",").map(p=>{const r=/^(\w+):(\w+)$/.exec(p);need(r,"typed parameter");return{name:r[1],type:r[2]}}):[],instructions:[],terminator:null};blocks[b[1]]=block;order.push(b[1]);continue}
  need(block&&!block.terminator,"ordered body");const t=line.trim();
  const m=/^([^=]+?) = ([\w.]+)\(([^)]*)\)(?: (.*))?$/.exec(t);
  if(m){const definitions=m[1].split(",").map(x=>{const d=/^(\w+):(\w+)$/.exec(x);need(d,"typed result");return{name:d[1],type:d[2]}});block.instructions.push({text:line,definitions,op:m[2],arguments:m[3]?m[3].split(","):[],attributes:m[4]?JSON.parse(m[4]):null});continue}
  let edges=[],kind,condition=null,arguments1=[];
  let j=/^jump (\w+)\(([^)]*)\)$/.exec(t),br=/^branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)$/.exec(t),r=/^ret\(([^)]*)\)$/.exec(t);
  if(j){kind="jump";edges=[{target:j[1],arguments:j[2]?j[2].split(","):[]}];}
  else if(br){kind="branch";condition=br[1];edges=[{target:br[2],arguments:br[3]?br[3].split(","):[]},{target:br[4],arguments:br[5]?br[5].split(","):[]}];}
  else if(r){kind="ret";arguments1=r[1]?r[1].split(","):[];}
  else throw Error("unknown line: "+line);
  block.terminator={text:line,kind,condition,arguments:arguments1,edges};
 }
 need(order.length&&order.includes(h[5]),"entry exists");
 return{name:h[1],header:h[0],parameters:h[2]?h[2].split(",").map(p=>p.split(":")[1]):[],results:h[3]?h[3].split(","):[],effects:h[4]?h[4].split(","):[],entry:h[5],blocks,order};
}
function signature(text){const m=/^fn \w+\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\)/.exec(text);need(m,"dependency signature");return{parameters:m[1]?m[1].split(",").map(x=>x.split(":")[1]):[],results:m[2]?m[2].split(","):[]};}
function typed(fn,max){
 const rows=[];
 for(const name of fn.order){
  const b=fn.blocks[name],types={};need(b.parameters.length<=max,"fixed block parameter bound");
  for(const p of b.parameters){need(!(p.name in types),"unique param");types[p.name]=p.type}
  for(const i of b.instructions){
   const inputs=i.arguments.map(a=>{need(a in types,"block local defined operand");return types[a]});
   const output=i.definitions.map(d=>d.type);
   if(i.op==="call"){need(i.attributes&&i.attributes.function in functions,"known complete call body");const s=signature(functions[i.attributes.function]);need(eq(inputs,s.parameters)&&eq(output,s.results),"call types");}
   else if(i.op==="const"){need(!inputs.length&&output.length===1&&i.attributes&&Object.keys(i.attributes).length===1,"constant");}
   else if(i.op.startsWith("compare.")){need(inputs.length===2&&inputs[0]===inputs[1]&&eq(output,["bool"]),"compare types");}
   else if(i.op.startsWith("int.")){need(eq(inputs,["u64","u64"])&&eq(output,["u64"]),"integer operation types");}
   else if(i.op.startsWith("bit.")){need(eq(inputs,["u64","u64"])&&eq(output,["u64"]),"bit operation types");}
   else if(i.op.startsWith("bool.")){need(eq(inputs,["bool","bool"])&&eq(output,["bool"]),"boolean operation types");}
   else if(i.op==="select"){need(inputs.length===3&&inputs[0]==="bool"&&inputs[1]===inputs[2]&&eq(output,[inputs[1]]),"select types");}
   else throw Error("unsupported checked opcode "+i.op);
   for(const d of i.definitions){need(!(d.name in types),"no redefinition");types[d.name]=d.type;}
  }
  const t=b.terminator;need(t,"one terminator");
  if(t.kind==="branch")need(types[t.condition]==="bool","typed branch condition");
  if(t.kind==="ret")need(eq(t.arguments.map(x=>types[x]),fn.results),"return types");
  for(const e of t.edges){need(e.target in fn.blocks,"target exists");need(eq(e.arguments.map(x=>types[x]),fn.blocks[e.target].parameters.map(x=>x.type)),"complete edge arity/type");rows.push({from:name,to:e.target,arguments:e.arguments,parameters:fn.blocks[e.target].parameters,types:e.arguments.map(x=>types[x])});}
 }
 return rows;
}

const rows=[];
for(const [name,text] of Object.entries(bodies)){
 const fn=parse(text);need(fn.name===name,"exact function name");
 need(eq(fn.parameters,fn.blocks[fn.entry].parameters.map(x=>x.type)),"complete entry signature");
 const edges=typed(fn,16);
 rows.push({name,...U.pin(text),blocks:fn.order.length,instructions:fn.order.reduce((n,k)=>n+fn.blocks[k].instructions.length,0),edges:edges.length,maximum_block_parameters:Math.max(...fn.order.map(k=>fn.blocks[k].parameters.length)),full_calls:[...new Set(fn.order.flatMap(k=>fn.blocks[k].instructions.filter(x=>x.op==="call").map(x=>x.attributes.function)))].sort()});
}
return {schema:"heptatorch.transpose-copy168.block-types.v1",status:"PASS_SOURCE_STRUCTURAL_TYPES_ONLY",functions:rows,executed_HIA:false,compiler:false,Tensor:false,Oracle:false};
})