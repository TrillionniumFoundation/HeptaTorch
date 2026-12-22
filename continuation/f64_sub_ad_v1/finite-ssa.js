"use strict";
function createF64ViewCloneSSAReviewer(U){
 function run(bodies,headers){
  const checks=[],rows=[];
  function need(ok,label){checks.push({label,pass:!!ok});if(!ok){const e=Error(label);e.complete_partial_result={checks,rows};throw e;}}
  function typed(text){if(!text)return[];return text.split(",").map(p=>{const m=/^([A-Za-z_][A-Za-z_0-9]*):([A-Za-z_][A-Za-z_0-9]*)$/.exec(p);need(m!==null,"complete typed declaration "+p);return{name:m[1],type:m[2]};});}
  for(const [name,raw]of Object.entries(bodies)){
   const h=/^fn ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(([^)]*)\)\n/.exec(raw);
   need(h&&h[1]===name&&raw.endsWith("\nend\n"),name+" complete entry body");
   const fnargs=typed(h[2]),returns=h[3]?h[3].split(","):[],blocks={},seen=new Set(),slots=new Set(fnargs.map(x=>x.name));
   const matches=[...raw.matchAll(/^block ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\)\n/gm)];
   need(matches.length>0&&matches.length<=256,name+" original per-function blocks");
   for(let i=0;i<matches.length;i++){const m=matches[i],args=typed(m[2]);need(!blocks[m[1]],name+" unique block "+m[1]);need(args.length<=16,name+" block argument bound");for(const a of args){need(!seen.has(a.name),name+" unique block SSA "+a.name);seen.add(a.name);slots.add(a.name);}blocks[m[1]]={name:m[1],args,lines:raw.slice(m.index+m[0].length,i+1<matches.length?matches[i+1].index:raw.length-4).split("\n").filter(Boolean)};}
   need(blocks[h[5]]&&JSON.stringify(blocks[h[5]].args)===JSON.stringify(fnargs),name+" exact entry parameter ABI");
   const calls=[],edges=[];let instructionCount=0;
   for(const block of Object.values(blocks)){
    const local=new Map(block.args.map(x=>[x.name,x.type]));let terminal=false;
    function use(n){need(local.has(n),name+"/"+block.name+" locally bound SSA "+n);return local.get(n);}
    function target(n,args){need(blocks[n]!==undefined,name+" known target "+n);const want=blocks[n].args;need(args.length===want.length,name+" complete target arity");for(let i=0;i<args.length;i++)need(use(args[i])===want[i].type,name+" complete typed edge "+n+"/"+i);edges.push({from:block.name,to:n,arguments:args});}
    for(const line of block.lines){
     need(!terminal,name+"/"+block.name+" no code after terminator");
     let m;
     if((m=/^  jump ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\)$/.exec(line))){target(m[1],m[2]?m[2].split(","):[]);terminal=true;continue;}
     if((m=/^  branch ([A-Za-z_][A-Za-z_0-9]*) ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\) ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\)$/.exec(line))){need(use(m[1])==="bool",name+" boolean branch");target(m[2],m[3]?m[3].split(","):[]);target(m[4],m[5]?m[5].split(","):[]);terminal=true;continue;}
     if((m=/^  ret\(([^)]*)\)$/.exec(line))){const args=m[1]?m[1].split(","):[];need(args.length===returns.length,name+" whole return count");for(let i=0;i<args.length;i++)need(use(args[i])===returns[i],name+" return ABI "+i);terminal=true;continue;}
     m=/^  (.+) = ([A-Za-z_][A-Za-z_0-9.]*)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);
     need(m!==null,name+"/"+block.name+" complete instruction "+line);
     let lhs=m[1];if(lhs.startsWith("(")){need(lhs.endsWith(")"),name+" complete result tuple");lhs=lhs.slice(1,-1);}
     const out=lhs==="_"?[]:typed(lhs),op=m[2],args=m[3]?m[3].split(","):[],types=args.map(use),attr=m[4]?JSON.parse(m[4]):null;
     for(const x of out){need(!seen.has(x.name),name+" unique instruction SSA "+x.name);seen.add(x.name);slots.add(x.name);}
     if(op==="call"){need(attr&&Object.keys(attr).length===1&&typeof attr.function==="string"&&headers[attr.function],name+" exact callee");const abi=headers[attr.function];need(JSON.stringify(types)===JSON.stringify(abi.parameters),name+" complete call input ABI "+attr.function);need(JSON.stringify(out.map(x=>x.type))===JSON.stringify(abi.results),name+" complete call output ABI "+attr.function);calls.push({block:block.name,target:attr.function,arguments:args,argument_types:types,results:out});}
     else if(op==="const"){const literal=/^\{"value":(0|[1-9][0-9]*)\}$/.exec(m[4]||"");need(args.length===0&&out.length===1&&out[0].type==="u64"&&literal&&BigInt(literal[1])<=18446744073709551615n,name+" exact lexical u64 literal");}
     else if(op.startsWith("compare.")){need(args.length===2&&types[0]===types[1]&&out.length===1&&out[0].type==="bool",name+" typed comparison");}
     else if(op==="bool.and"||op==="bool.or"){need(args.length===2&&types.every(t=>t==="bool")&&out.length===1&&out[0].type==="bool",name+" typed boolean");}
     else if(op==="bool.not"){need(args.length===1&&types[0]==="bool"&&out.length===1&&out[0].type==="bool",name+" typed boolean negation");}
     else if(op.startsWith("int.")||op==="bit.and"||op==="bit.or"||op==="bit.xor"){need(args.length===2&&types.every(t=>t==="u64")&&out.length===1&&out[0].type==="u64",name+" typed integer operation");}
     else if(op==="select"){need(args.length===3&&types[0]==="bool"&&types[1]===types[2]&&out.length===1&&out[0].type===types[1],name+" typed selection");}
     else need(false,name+" unsupported new instruction "+op);
     for(const x of out)local.set(x.name,x.type);instructionCount++;
    }
    need(terminal,name+"/"+block.name+" complete terminal");
   }
   const reachable=new Set(),queue=[h[5]];while(queue.length){const n=queue.shift();if(reachable.has(n))continue;reachable.add(n);for(const e of edges)if(e.from===n)queue.push(e.to);}
   need(reachable.size===matches.length,name+" all defined blocks reachable");
   const highest=Math.max(0,slots.size-1);need(highest<=2047,name+" original highest SSA slot bound");
   rows.push({name,whole_body:U.identity(raw),blocks:matches.length,instructions:instructionCount,highest_ssa_slot:highest,complete_calls:calls,complete_edges:edges,all_local_SSA_and_typed_edges_checked:true});
  }
  return{schema:"heptatorch.f64-view-clone-reuse.complete-SSA-review.v1",status:"PASS_FINITE_SOURCE_SSA_TYPED_CALLS",functions:rows.length,checks:checks.length,complete_checks:checks,complete_function_results:rows,actual_CPython:false,actual_native:false,actual_Torch:false,compiler_typechecking_still_required:true};
 }
 return{run};
}