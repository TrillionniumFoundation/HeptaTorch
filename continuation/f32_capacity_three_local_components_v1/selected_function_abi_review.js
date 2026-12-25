function createSelectedFunctionABIReview(G,need,equal,hash){
"use strict";
function typedSelected(parsed,name){
const raw=parsed.definitions[name],[head,rows]=G.splitFunction(raw),entry=/ entry\((\w+)\)$/.exec(head)[1],blocks=Object.fromEntries(rows.map(([n,p,l])=>[n,{params:p,lines:l}])),allTypes={},environments={},calls=[];
need(equal(blocks[entry].params.map(p=>p[1]),parsed.signatures[name][0])&&equal(parsed.signatures[name][1],["u64"]),"complete selected entry/result");
for(const[n,b]of Object.entries(blocks)){
const env=Object.fromEntries(b.params);need(Object.keys(env).length===b.params.length,"unique block parameters");
for(const[p,t]of b.params){need(!Object.hasOwn(allTypes,p),"global SSA parameter uniqueness");allTypes[p]=t;}
for(const l of b.lines.slice(1,-1)){
const[dst,t,op,args,attrs]=G.instruction(l);need(!Object.hasOwn(env,dst)&&!Object.hasOwn(allTypes,dst)&&args.every(a=>Object.hasOwn(env,a)),"complete selected SSA");
if(op==="const")need(t==="u64"&&!args.length&&equal(Object.keys(attrs),["value"]),"original typed constant gate");
if(op==="call"){need(equal(Object.keys(attrs),["function"]),"original typed call annotation");const s=parsed.signatures[attrs.function];need(s&&equal(args.map(a=>env[a]),s[0])&&equal([t],s[1])&&s[2].every(e=>parsed.signatures[name][2].includes(e)),"all selected call argument/result/effect contracts");calls.push({block:n,function:attrs.function,arguments:args.map(a=>env[a]),returns:t});}
env[dst]=t;allTypes[dst]=t;
}
const term=G.parseTerm(b.lines.at(-1));if(term.kind==="ret")need(term.args.length===1&&env[term.args[0]]==="u64","original selected return");else{if(term.kind==="branch")need(env[term.condition]==="bool","typed branch condition");for(const[dest,args]of term.edges){need(Object.hasOwn(blocks,dest)&&args.length===blocks[dest].params.length,"typed edge arity");need(args.every((a,i)=>Object.hasOwn(env,a)&&env[a]===blocks[dest].params[i][1]),"all selected edge operand types");}}environments[n]=env;
}
const successors=Object.fromEntries(Object.entries(blocks).map(([n,b])=>[n,(G.parseTerm(b.lines.at(-1)).edges||[]).map(e=>e[0])])),seen=new Set(),pending=[entry];
while(pending.length){const n=pending.pop();if(seen.has(n))continue;seen.add(n);pending.push(...successors[n]);}need(equal([...seen].sort(),Object.keys(blocks).sort()),"all selected blocks reachable");
const predecessors=Object.fromEntries(Object.keys(blocks).map(n=>[n,new Set()]));for(const[n,s]of Object.entries(successors))for(const x of s)predecessors[x].add(n);
const dom=Object.fromEntries(Object.keys(blocks).map(n=>[n,new Set(n===entry?[entry]:Object.keys(blocks))]));let changed=true;
while(changed){changed=false;for(const n of Object.keys(blocks)){if(n===entry)continue;need(predecessors[n].size>0,"reachable predecessor");const ps=[...predecessors[n]],intersection=[...dom[ps[0]]].filter(x=>ps.every(p=>dom[p].has(x))),q=new Set([n,...intersection]);if(!equal([...q].sort(),[...dom[n]].sort())){dom[n]=q;changed=true;}}}
return{name,whole_function:hash(raw),blocks:rows.length,dominators:Object.fromEntries(Object.entries(dom).map(([n,s])=>[n,[...s].sort()])),complete_call_ABIs:calls,SSA_edge_and_return_types:true};
}
return typedSelected;
}
