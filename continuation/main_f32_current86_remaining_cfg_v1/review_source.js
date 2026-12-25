function parseCompleteHIA(raw,unit=false,limits=true) {
 const need=(x,m)=>{if(!x)throw Error(m);},NAME="[A-Za-z_][A-Za-z_0-9]*";
 need(typeof raw==="string","complete HIA text");
 const first=/^hia-asm.v1 hepta.hia.program.v8 [A-Za-z_][A-Za-z_0-9]*\n/.exec(raw);need(first,"source header");
 let cursor=first[0].length,exports=[];
 if(raw.startsWith("exports(",cursor)){const end=raw.indexOf(")\n",cursor);need(end>=0,"exports end");exports=raw.slice(cursor+8,end).split(",");need(new Set(exports).size===exports.length&&exports.every(x=>new RegExp("^"+NAME+"$").test(x)),"exports");cursor=end+2;}
 need(Boolean(exports.length)===unit,"exports domain");
 const definitions={},imports={},signatures={},calls={},callSites={},order=[],offsets={};
 const HEADER=new RegExp("fn ("+NAME+")\\(([^\\n]*)\\) -> \\(([^\\n]*)\\) effects\\(([^\\n]*)\\) (external\\(\\)|entry\\("+NAME+"\\))\\n","y");
 while(cursor<raw.length){HEADER.lastIndex=cursor;const m=HEADER.exec(raw);need(m,"top-level at "+cursor);
 const name=m[1];need(!Object.hasOwn(signatures,name),"duplicate "+name);
 const params=m[2]?m[2].split(","):[],results=m[3]?m[3].split(","):[],effects=m[4]?m[4].split(","):[];
 need(params.every(x=>new RegExp("^"+NAME+":"+NAME+"$").test(x)),"params");need(params.length<=16&&results.length<=3&&new Set(effects).size===effects.length,"signature limits");
 signatures[name]=[params.map(x=>x.split(":")[1]),results,effects.slice().sort()];
 if(m[5]==="external()"){imports[name]=signatures[name];cursor=HEADER.lastIndex;continue;}
 const end=raw.indexOf("\nend\n",HEADER.lastIndex);need(end>=0,"function end "+name);
 const body=raw.slice(cursor,end+5),blocks=[...body.matchAll(/^block [A-Za-z_][A-Za-z_0-9]*\(([^\n]*)\)$/gm)];
 need(blocks.length>0&&blocks.length<=256,"block count "+name);need(blocks.every(x=>!x[1]||x[1].split(",").length<=16),"block parameters");
 const sites=[...body.matchAll(/\{"function"\s*:\s*"([A-Za-z_][A-Za-z_0-9]*)"\}/g)].map(x=>x[1]);
 need(sites.length===body.split(" = call(").length-1,"call grammar "+name);
 definitions[name]=body;offsets[name]=cursor;calls[name]=Array.from(new Set(sites));callSites[name]=sites;order.push(name);cursor=end+5;
 }
 need(order.length>0,"empty definitions");need(exports.every(n=>Object.hasOwn(definitions,n)),"export not defined");
 need(unit||Object.keys(imports).length===0,"aggregate import");
 const stats={functions:order.length,signatures:Object.keys(signatures).length,imports:Object.keys(imports).length,blocks:(raw.match(/^block /gm)||[]).length,instructions:raw.split(" = ").length-1,source_bytes:raw.length};
 if(unit&&limits)need(stats.source_bytes<=1048576&&stats.signatures<=256&&stats.blocks<=2560&&stats.instructions<=8192,"unit cap");
 if(unit)for(const name of order)need(calls[name].every(t=>Object.hasOwn(signatures,t)),"undeclared call "+name);
 return {header:first[0],exports,definitions,imports,signatures,calls,callSites,order,offsets,stats};
}
function completePythonDefinitions(raw){
 const lines=raw.match(/[^\n]*\n|[^\n]+$/g)||[],st=[];let offset=0,quote=null,triple=false,depth=0,continued=false;
 for(const line of lines){
  const wasOpen=quote!==null||depth!==0||continued;
  if(!wasOpen&&line.trim()&&!line.trimStart().startsWith("#")){
   if(/^\t/.test(line))throw Error("tab-indented Python outside declared source subset");
   st.push({offset,indent:/^ */.exec(line)[0].length,line});
  }
  continued=false;let last="";
  for(let i=0;i<line.length;i++){const c=line[i];
   if(quote){if(c==="\\"){i++;continue;}if(triple){if(line.slice(i,i+3)===quote.repeat(3)){quote=null;triple=false;i+=2;}}else if(c===quote)quote=null;continue;}
   if(c==="#")break;
   if(c==="'"||c==='"'){quote=c;triple=line.slice(i,i+3)===c.repeat(3);if(triple)i+=2;continue;}
   if("([{".includes(c))depth++;else if(")]}".includes(c))depth--;
   if(!/\s/.test(c))last=c;
  }
  if(depth<0)throw Error("unbalanced known Python source");
  continued=!quote&&last==="\\";
  offset+=line.length;
 }
 if(quote||depth||continued)throw Error("incomplete known Python source");
 const parents=[],counts={},result=[];
 for(let i=0;i<st.length;i++){const s=st[i],m=/^ *(?:(async) )?(def|class) ([A-Za-z_][A-Za-z_0-9]*)[(:]/.exec(s.line);
  if(!m)continue;while(parents.length&&parents.at(-1).indent>=s.indent)parents.pop();
  const base=[...parents.map(x=>x.name),m[3]].join("."),occ=(counts[base]=(counts[base]||0)+1),name=base+(occ>1?"#"+occ:"");
  let start=s.offset,k=i-1;while(k>=0&&st[k].indent===s.indent&&/^ *@/.test(st[k].line)){start=st[k].offset;k--;}
  let end=raw.length;for(let j=i+1;j<st.length;j++){if(st[j].indent<=s.indent){end=st[j].offset;break;}}
  while(end>start&&/\s/.test(raw[end-1]))end--;
  if(raw[end]==="\n")end++;
  result.push({name,base,kind:m[2],indent:s.indent,start,end,body:raw.slice(start,end)});
  parents.push({name:m[3],indent:s.indent});
 }
 return result;
}


function verifyOriginalTransparentCFG(before,after,spec,expectedEffect,expectedPrefix,H){
 let checks=0;
 const need=(ok,message)=>{if(!ok)throw Error(message);checks++;};
 function equal(a,b){if(a===b)return true;if(a===null||b===null||typeof a!==typeof b)return false;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>equal(v,b[i]));if(typeof a==="object"){const x=Object.keys(a).sort(),y=Object.keys(b).sort();return equal(x,y)&&x.every(k=>equal(a[k],b[k]));}return false;}
 const pin=b=>{const p=H.identity(b);return {bytes:p.bytes,sha256:p.sha256};};
 function parse(raw,name){
  const lines=raw.match(/[^\n]*\n/g)||[],head=lines[0],m=/entry\((\w+)\)\n$/.exec(head||"");
  need(lines.join("")===raw&&head.startsWith("fn "+name+"(")&&lines.at(-1)==="end\n"&&m,"complete function parse");
  const blocks={},order=[];let current=null;
  for(const line of lines.slice(1,-1)){const h=/^block (\w+)\(([^()]*)\)\n$/.exec(line);
   if(h){need(!Object.hasOwn(blocks,h[1]),"unique block");const params=h[2]?h[2].split(",").map(z=>z.split(":")):[];need(params.every(z=>z.length===2),"parameter grammar");blocks[h[1]]={header:line,params,lines:[]};order.push(h[1]);current=h[1];}
   else{need(current&&line.startsWith("  "),"block line");blocks[current].lines.push(line);}
  }
  need(blocks[m[1]]&&order.every(n=>blocks[n].lines.length),"entry and complete blocks");return {head,entry:m[1],blocks,order};
 }
 function operation(line){const m=/^  (\w+):(\w+) = (\S+)\(([^()]*)\)(?: (\{.*\}))?\n$/.exec(line);need(m,"complete operation");return {n:m[1],t:m[2],op:m[3],args:m[4]?m[4].split(","):[],ann:m[5]||null};}
 function edge(s){const m=/^(\w+)\(([^()]*)\)$/.exec(s);need(m,"edge");return {edge:m[1],args:m[2]?m[2].split(","):[]};}
 function term(s){const t=s.trim();if(t.startsWith("jump "))return edge(t.slice(5));if(t.startsWith("branch ")){const m=/^branch (\w+) (\w+\([^()]*\)) (\w+\([^()]*\))$/.exec(t);need(m,"branch");return {condition:m[1],true:edge(m[2]),false:edge(m[3])};}const m=/^ret\((\w+)\)$/.exec(t);need(m,"return");return {return:m[1]};}
 function children(t){return "edge"in t?[t.edge]:"return"in t?[]:[...children(t.true),...children(t.false)];}
 function typed(P){
  const all={},envs={};
  for(const name of P.order){const b=P.blocks[name],env=Object.fromEntries(b.params);need(Object.keys(env).length===b.params.length,"unique parameters");
   for(const[n,t]of b.params){need(!Object.hasOwn(all,n),"whole unique SSA parameter");all[n]=t;}
   for(const line of b.lines.slice(0,-1)){const x=operation(line);need(!Object.hasOwn(env,x.n)&&!Object.hasOwn(all,x.n)&&x.args.every(a=>Object.hasOwn(env,a)),"complete local SSA");
    if(x.op==="const")need(x.t==="u64"&&x.args.length===0&&equal(Object.keys(JSON.parse(x.ann)),["value"]),"original typed const");
    if(x.op==="call")need(equal(Object.keys(JSON.parse(x.ann)),["function"]),"original typed call annotation");
    env[x.n]=x.t;all[x.n]=x.t;
   }
   const visit=t=>{if("return"in t){need(env[t.return]==="u64","typed return");return;}if("edge"in t){need(P.blocks[t.edge],"existing edge");const dest=P.blocks[t.edge].params;need(dest.length===t.args.length&&dest.every(([,ty],i)=>Object.hasOwn(env,t.args[i])&&env[t.args[i]]===ty),"all typed edge arguments");return;}need(env[t.condition]==="bool","typed branch");visit(t.true);visit(t.false);};
   visit(term(b.lines.at(-1)));envs[name]=env;
  }return{all,envs};
 }
 function dominators(P){
  const succ={},seen=new Set(),todo=[P.entry],pred={};
  for(const n of P.order){succ[n]=children(term(P.blocks[n].lines.at(-1)));pred[n]=new Set();}
  while(todo.length){const n=todo.pop();if(seen.has(n))continue;need(P.blocks[n],"reachable target exists");seen.add(n);todo.push(...succ[n]);}
  need(seen.size===P.order.length,"all blocks reachable");for(const n of P.order)for(const s of succ[n])pred[s].add(n);
  const d=Object.fromEntries(P.order.map(n=>[n,new Set(n===P.entry?[n]:P.order)]));let changed=true;
  while(changed){changed=false;for(const n of P.order){if(n===P.entry)continue;need(pred[n].size>0,"nonentry predecessors");const ps=[...pred[n]],q=new Set([n,...[...d[ps[0]]].filter(v=>ps.every(p=>d[p].has(v)))]);if(!equal([...q].sort(),[...d[n]].sort())){d[n]=q;changed=true;}}}
  return Object.fromEntries(P.order.map(n=>[n,[...d[n]].sort()]));
 }
 function canonical(b){
  const t=term(b.lines.at(-1));if(!("return"in t))return null;const env=Object.fromEntries(b.params.map(([n],i)=>[n,"p"+i])),ops=[];
  for(const[i,line]of b.lines.slice(0,-1).entries()){const x=operation(line);need(x.args.every(a=>Object.hasOwn(env,a)),"terminal complete SSA");ops.push({result_type:x.t,opcode:x.op,arguments:x.args.map(a=>env[a]),annotation_exact:x.ann});env[x.n]="r"+i;}
  need(Object.hasOwn(env,t.return),"terminal defined return");return {parameter_types:b.params.map(([,t])=>t),ordered_operations:ops,return:env[t.return]};
 }
 function substitute(t,env){const get=n=>Object.hasOwn(env,n)?env[n]:n;if("edge"in t)return {edge:t.edge,args:t.args.map(get)};if("return"in t)return{return:get(t.return)};return {condition:get(t.condition),true:substitute(t.true,env),false:substitute(t.false,env)};}
 function expand(t,P,pure,aliases,facts={},visited=[]){
  if("return"in t)return t;if("edge"in t){const n=t.edge;if(Object.hasOwn(aliases,n))return {edge:aliases[n],args:t.args};if(!pure.has(n))return t;
   need(!visited.includes(n),"transparent cycle absent");const b=P.blocks[n];need(b.lines.length===1&&b.params.length===t.args.length,"complete pure block");const env=Object.fromEntries(b.params.map(([p],i)=>[p,t.args[i]]));need(Object.keys(env).length===b.params.length,"unique pure parameters");return expand(substitute(term(b.lines[0]),env),P,pure,aliases,facts,[...visited,n]);
  }
  const c=t.condition;if(Object.hasOwn(facts,c))return expand(facts[c]?t.true:t.false,P,pure,aliases,facts,visited);
  const left=expand(t.true,P,pure,aliases,{...facts,[c]:true},visited),right=expand(t.false,P,pure,aliases,{...facts,[c]:false},visited);return equal(left,right)?left:{condition:c,true:left,false:right};
 }
 function render(t){if("edge"in t)return t.edge+"("+t.args.join(",")+")";if("return"in t)return"ret("+t.return+")";need("edge"in t.true&&"edge"in t.false,"renderable local branch");return "branch "+t.condition+" "+render(t.true)+" "+render(t.false);}
 const terminator=t=>"  "+("edge"in t?"jump ":"")+render(t)+"\n";
 function independentBoundary(P,start,pure,aliases,valuation){
  const b=P.blocks[start];let env=Object.fromEntries(b.params.map(([n])=>[n,Object.hasOwn(valuation,n)?valuation[n]:["SSA",n]]));
  for(const line of b.lines.slice(0,-1)){const x=operation(line);env[x.n]=Object.hasOwn(valuation,x.n)?valuation[x.n]:["SSA",x.n];}
  let n=start;const visited=new Set();
  while(true){const raw=P.blocks[n].lines.at(-1).trim();if(raw.startsWith("ret("))return ["return",env[raw.slice(4,-1)]];
   let chosen;if(raw.startsWith("jump "))chosen=raw.slice(5);else{const z=/^branch (\w+) (\w+\([^()]*\)) (\w+\([^()]*\))$/.exec(raw);need(z&&typeof env[z[1]]==="boolean","independent abstract boolean");chosen=env[z[1]]?z[2]:z[3];}
   const e=edge(chosen),args=e.args.map(a=>{need(Object.hasOwn(env,a),"independent defined edge");return env[a];}),dest=e.edge;
   if(Object.hasOwn(aliases,dest))return ["edge",aliases[dest],args];if(!pure.has(dest))return ["edge",dest,args];
   need(!visited.has(dest),"independent transparent cycle absent");visited.add(dest);n=dest;need(P.blocks[n].lines.length===1,"independent pure block");env=Object.fromEntries(P.blocks[n].params.map(([p],i)=>[p,args[i]]));
  }
 }
 function valuations(names){const out=[];for(let mask=0;mask<2**names.length;mask++)out.push(Object.fromEntries(names.map((n,i)=>[n,Boolean(mask&(2**(names.length-1-i)))])));return out;}
 function prefixProof(P,gate,required,arbitrary){
  const initial=P.blocks[P.entry].params.map(([n])=>n);need(required.every(n=>initial.includes(n))&&new Set(required).size===required.length,"original tensor parameters");const rows=[],prefix=new Set(),comparisons={};
  for(const truth of valuations(required)){
   let env=Object.fromEntries(initial.map(n=>[n,["argument",n]])),node=P.entry;const visited=[],calls=[];let stopped=false;
   for(let count=0;count<32;count++){
    if(node===gate){stopped=true;break;}need(!visited.includes(node),"acyclic complete prefix");visited.push(node);prefix.add(node);const b=P.blocks[node];
    for(const line of b.lines.slice(0,-1)){const x=operation(line),a=x.args.map(n=>env[n]);
     if(x.op==="const"){const value=JSON.parse(x.ann).value;need(Number.isSafeInteger(value)&&value>=0,"prefix exact integer");env[x.n]=arbitrary?["constant",value]:value;}
     else if(x.op==="call"){need(equal(JSON.parse(x.ann),{function:"valid_f32"})&&a.length===2&&a[1][0]==="argument"&&Object.hasOwn(truth,a[1][1]),"original valid_f32 argument");const arg=a[1][1];
      if(arbitrary){need(!calls.includes(arg),"one guard per input");calls.push(arg);env[x.n]=["guard",arg];}
      else{calls.push({node:arg,block:node,success:truth[arg],whole_operation:line});env[x.n]=truth[arg]?29:0;}
     }else{
      need(x.op==="compare.eq"||x.op==="compare.ne","only zero prefix comparisons");let eq;
      if(arbitrary){if(a[0][0]==="guard"&&equal(a[1],["constant",0]))eq=!truth[a[0][1]];else if(a[1][0]==="guard"&&equal(a[0],["constant",0]))eq=!truth[a[1][1]];else{need(a[0][0]==="constant"&&a[1][0]==="constant","complete zero partition");eq=a[0][1]===a[1][1];}comparisons[node+"::"+x.n]=line;}else eq=equal(a[0],a[1]);
      env[x.n]=x.op==="compare.eq"?eq:!eq;
     }
    }
    let t=term(b.lines.at(-1));if("return"in t){node=null;stopped=true;break;}if("condition"in t){need(typeof env[t.condition]==="boolean","prefix bool");t=env[t.condition]?t.true:t.false;}
    const values=t.args.map(a=>env[a]);node=t.edge;need(P.blocks[node].params.length===values.length,"prefix edge arity");env=Object.fromEntries(P.blocks[node].params.map(([p],i)=>[p,values[i]]));
   }
   need(stopped&&(node===gate)===Object.values(truth).every(Boolean),"complete bounded prefix gate equivalence");
   rows.push(arbitrary?{zero_nonzero_assignment:truth,original_prefix_path:visited,guard_calls_in_order:calls,gate_reached:node===gate}:{valid_f32_success_assignment:truth,prefix_path:visited,calls_in_original_order:calls,gate_reached:node===gate});
  }
  return arbitrary?{before:pin(before),after:pin(after),gate,required_arguments:required,whole_zero_comparisons:comparisons,rows,arbitrary_u64_guard_results_partitioned_only_by_zero:true,no_numeric_memory_native_execution:true}:{gate,required_original_tensor_arguments:required,truth_rows:rows,prefix_blocks:[...prefix].sort(),all_gate_paths_require_all_F32_success:true,valid_returns_any_nonzero_success_representative:29};
 }
 const name=spec.name,gate=spec.gate,P=parse(before,name),Q=parse(after,name),types=typed(P),oldDom=dominators(P),newTypes=typed(Q),newDom=dominators(Q);
 need(P.head===Q.head&&P.entry===Q.entry&&gate!==P.entry&&P.blocks[gate],"whole original ABI/entry/gate");
 const prefix=prefixProof(P,gate,spec.tensor_parameters,false),protectedBlocks=new Set([...prefix.prefix_blocks,gate]),terminalIndex=new Map(),aliases={},terminalProofs={};
 const key=v=>{const sort=x=>Array.isArray(x)?x.map(sort):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,sort(x[k])])):x;return JSON.stringify(sort(v));};
 for(const n of P.order){const b=P.blocks[n],c=canonical(b);if(c===null)continue;const k=key(c);if(!terminalIndex.has(k)){terminalIndex.set(k,n);continue;}const canonicalName=terminalIndex.get(k);
  if(protectedBlocks.has(n)||!oldDom[n].includes(gate))continue;need(!Object.hasOwn(aliases,canonicalName)&&equal(canonical(P.blocks[canonicalName]),c),"exact ordered terminal equivalence");aliases[n]=canonicalName;
  const cb=P.blocks[canonicalName];need(cb.params.length===b.params.length,"terminal parameter arity");terminalProofs[n]={canonical_block:canonicalName,parameter_position_mapping:b.params.map(([a,t],i)=>{need(t===cb.params[i][1],"terminal parameter types");return {source:a,canonical:cb.params[i][0],type:t};}),complete_original_block:b.header+b.lines.join(""),complete_canonical_block:cb.header+cb.lines.join(""),ordered_alpha_normal_form:c,arbitrary_parameters_same_reads_writes_calls_FP_checked_errors_and_return:true};
 }
 let pure=new Set(),changed=true;const candidates=P.order.filter(n=>!protectedBlocks.has(n)&&!Object.hasOwn(aliases,n)&&P.blocks[n].lines.length===1&&!("return"in term(P.blocks[n].lines[0]))&&oldDom[n].includes(gate)),rejected={};
 while(changed){changed=false;for(const n of candidates){if(pure.has(n))continue;const proposal=new Set([...pure,n]);let valid=true;try{for(const bn of P.order)if(!proposal.has(bn)&&!Object.hasOwn(aliases,bn))terminator(expand(term(P.blocks[bn].lines.at(-1)),P,proposal,aliases));}catch(error){valid=false;rejected[n]=String(error.message);}if(!valid)continue;pure=proposal;changed=true;delete rejected[n];}}
 need(Object.keys(rejected).length===0&&equal(expectedEffect.unexpanded_pure_candidates,{}),"all selected original pure candidates fully expandable");
 const removed=new Set([...pure,...Object.keys(aliases)]);need(removed.size>0,"nonempty original change");const routes={},chunks=[];
 for(const n of P.order){if(removed.has(n))continue;const b=P.blocks[n],normalized=expand(term(b.lines.at(-1)),P,pure,aliases),replacement=terminator(normalized);chunks.push(b.header+b.lines.slice(0,-1).join("")+replacement);if(replacement!==b.lines.at(-1)){need(oldDom[n].includes(gate),"changed original edge dominated by gate");routes[n]={before:b.lines.at(-1),after:replacement,expanded_boundary:normalized};}}
 need(P.head+chunks.join("")+"end\n"===after,"entire after recomputed from original algorithm");
 need(equal(Q.order,P.order.filter(n=>!removed.has(n))),"exact surviving block order");
 for(const n of Q.order){const a=P.blocks[n],b=Q.blocks[n];need(a.header===b.header&&equal(a.lines.slice(0,-1),b.lines.slice(0,-1)),"all surviving opaque operations untouched");}
 for(const n of protectedBlocks){need(Q.blocks[n],"protected block retained");if(n!==gate)need(equal(Q.blocks[n],P.blocks[n]),"prefix whole block unchanged");}
 for(const n of Object.keys(routes))need(newDom[n].includes(gate),"new route still dominated");
 for(const n of P.order)if(!oldDom[n].includes(gate))need(equal(P.blocks[n],Q.blocks[n]),"every non-F32 other block preserved");
 const boundaries={},enumerations=[];let enumerationRows=0;
 for(const n of Q.order){const left=expand(term(P.blocks[n].lines.at(-1)),P,pure,aliases),right=expand(term(Q.blocks[n].lines.at(-1)),Q,new Set(),{});need(equal(left,right),"arbitrary SSA symbolic boundary");boundaries[n]=left;
  const bools=Object.entries(types.envs[n]).filter(([,t])=>t==="bool").map(([v])=>v);need(bools.length<=12,"original bounded static bool population");const rows=[];
  for(const valuation of valuations(bools)){const a=independentBoundary(P,n,pure,aliases,valuation),b=independentBoundary(Q,n,new Set(),{},valuation);need(equal(a,b),"independent complete boolean boundary");enumerationRows++;if(routes[n])rows.push({booleans:valuation,boundary:a});}
  if(routes[n])enumerations.push({block:n,rows});
 }
 let inverse=Q.head;for(const n of P.order){const b=P.blocks[n];if(removed.has(n))inverse+=b.header+b.lines.join("");else inverse+=Q.blocks[n].header+Q.blocks[n].lines.slice(0,-1).join("")+(routes[n]?.before||Q.blocks[n].lines.at(-1));}inverse+="end\n";need(inverse===before,"complete function inverse");
 const calls=raw=>[...raw.matchAll(/\{"function":"([^"]+)"\}/g)].map(m=>m[1]),oldCalls=calls(before),newCalls=calls(after);need(equal([...new Set(oldCalls)].sort(),[...new Set(newCalls)].sort()),"unchanged static target set");
 const removedCalls=Object.keys(aliases).flatMap(n=>P.blocks[n].lines.slice(0,-1).filter(line=>line.includes(" = call(")));
 const proof={schema:"heptatorch.F32-transparent-CFG-whole-boundary.r46.v1",target:name,before:pin(before),after:pin(after),whole_before:before,whole_after:after,entry_and_ABI_preserved:true,F32_gate:prefix,pure_removed_blocks:P.order.filter(n=>pure.has(n)),duplicate_terminal_aliases:aliases,terminal_effect_bisimulation:terminalProofs,removed_whole_blocks:Object.fromEntries(P.order.filter(n=>removed.has(n)).map(n=>[n,P.blocks[n].header+P.blocks[n].lines.join("")])),terminator_inverse:routes,arbitrary_SSA_symbolic_boundaries:boundaries,independent_boolean_enumeration:enumerations,complete_function_inverse:true,all_remaining_block_headers_and_nonterminator_lines_identical:true,all_non_F32_prefix_and_other_blocks_whole_bytes_unchanged:true,terminal_operations_shared_only_under_exact_ordered_alpha_equivalence:true,dynamic_memory_FP_error_and_checked_operation_order_preserved:true,all_call_target_names_unchanged:true,static_call_sites_before:oldCalls.length,static_call_sites_after:newCalls.length,shared_terminal_call_lines:removedCalls,before_blocks:P.order.length,after_blocks:Q.order.length,before_nonterminator_instructions:P.order.reduce((s,n)=>s+P.blocks[n].lines.length-1,0),after_nonterminator_instructions:Q.order.reduce((s,n)=>s+Q.blocks[n].lines.length-1,0),before_dominators:oldDom,after_dominators:newDom,unexpanded_pure_candidates:rejected};
 need(equal(proof,expectedEffect),"entire original effect JSON recomputed");
 const arbitrary=prefixProof(P,gate,spec.tensor_parameters,true);need(equal(arbitrary,expectedPrefix),"entire original arbitrary-zero/nonzero prefix recomputed");
 return {name,checks,before:H.identity(before),after:H.identity(after),gate,blocks:[P.order.length,Q.order.length],instructions:[proof.before_nonterminator_instructions,proof.after_nonterminator_instructions],calls:[oldCalls.length,newCalls.length],pure_removed:proof.pure_removed_blocks,terminal_aliases:aliases,arbitrary_SSA_boundary_rows:enumerationRows,full_effect_equal:true,full_arbitrary_prefix_equal:true,complete_inverse:true,original_typed_before_after:true};
}
function restoreCompleteConvParent(I, fixed, H, need, equal){
 const RUNTIME="tools/current_runtime/source/runtime.hepta",MANIFEST="tools/current_runtime/source/manifest.json";
 const PD=JSON.parse(fixed(I.derivation)),FI=JSON.parse(fixed(I.parent_input)),FD=JSON.parse(fixed(FI.derivation));
 const AI=JSON.parse(fixed(FI.parent_input)),AD=JSON.parse(fixed(AI.derivation)),CI=JSON.parse(fixed(AI.parent_input)),CD=JSON.parse(fixed(CI.derivation)),SI=JSON.parse(fixed(CI.parent_input)),SD=JSON.parse(fixed(SI.derivation)),RI=JSON.parse(fixed(FD.original_recovery_input));
 const originalManifest=JSON.parse(fixed(RI.history.export_manifest)),source={};
 const id3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 for(const[n,row]of Object.entries(originalManifest.domains.parent82)){
  if(n===RUNTIME)continue;let offset=0;const chunks=[];
  for(const part of row.parts){need(part.offset===offset,"whole original part offset:"+n);const pin=RI.parts[part.blob_sha];need(pin&&equal(id3(pin),id3(part)),"whole original part identity");chunks.push(fixed(pin));offset+=part.bytes;}
  const raw=chunks.join("");need(offset===row.original.bytes&&equal(H.identity(raw),id3(row.original))&&equal(H.identity(raw),FD.original_main_source82[n]),"complete original source file:"+n);source[n]=raw;
 }
 const pm=JSON.parse(fixed(PD.source4393_parts));let offset=0;
 source[RUNTIME]=pm.parts.map((p,i)=>{need(p.ordinal===i&&p.byte_offset===offset,"whole4393 part order");const raw=fixed(p.pin);offset+=p.pin.bytes;return raw;}).join("");
 need(offset===SD.after_runtime.bytes&&equal(H.identity(source[RUNTIME]),SD.after_runtime),"complete4393 aggregate");
 for(const row of SD.after_file_pins.units)source[row.source_path]=fixed(row.pin);
 source["tools/current_runtime/build.py"]=fixed(SD.after_file_pins.builder);source[MANIFEST]=fixed(SD.after_file_pins.manifest);
 const replace=(raw,b,a,label)=>{need(b&&a&&b!==a&&raw.split(b).length===2,"unique whole predecessor:"+label);const out=raw.replace(b,a);need(out.split(a).length===2&&out.replace(a,b)===raw,"whole local inverse:"+label);return out;};
 for(const D of [AD,FD,PD]){
  const prior=source[RUNTIME];for(const row of D.changed_functions)source[RUNTIME]=replace(source[RUNTIME],fixed(row.before),fixed(row.after),"ancestor:"+row.name);
  for(const row of D.added_functions||[D.added_function])source[RUNTIME]+=fixed(row.definition);
  need(equal(H.identity(source[RUNTIME]),D.after_runtime),"whole retained ancestor aggregate");
  let inverse=source[RUNTIME];for(const row of (D.added_functions||[D.added_function]).slice().reverse()){const b=fixed(row.definition);need(inverse.endsWith(b),"complete appended ancestor inverse");inverse=inverse.slice(0,-b.length);}for(const row of D.changed_functions.slice().reverse())inverse=replace(inverse,fixed(row.after),fixed(row.before),"ancestor inverse:"+row.name);
  need(inverse===prior,"complete ancestor aggregate inverse");
  for(const row of D.after_files)if(row.domain!=="client14")source[row.source_path]=fixed(row.pin);
  for(const[n,b]of Object.entries(source))need(equal(H.identity(b),D.source82_after[n]),"whole ancestor source identity:"+n);
 }
 const clients={};for(const row of CD.after_files)clients[row.name]=fixed(row.pin);
 for(const row of AD.after_files)if(row.domain==="client14")clients[row.source_path]=fixed(row.pin);
 for(const[n,b]of Object.entries(clients))need(equal(H.identity(b),PD.client14[n]),"whole current client:"+n);
 need(Object.keys(source).length===82&&Object.keys(clients).length===14,"separate complete82 and14 domains");
 return {source,clients,parent_derivation:PD};
}

function auditSelectedCalls(parsed,names,need,equal){
 const rows=[];
 for(const name of names){const raw=parsed.definitions[name],sig=parsed.signatures[name],ms=[...raw.matchAll(/^block (\w+)\(([^()]*)\)\n/gm)];let calls=0;
  const head=/^fn \w+\(([^()]*)\).*entry\((\w+)\)\n/.exec(raw);need(head,"complete selected function header");
  const blocks={};for(let i=0;i<ms.length;i++){const m=ms[i],params=m[2]?m[2].split(",").map(s=>s.split(":")):[],end=i+1<ms.length?ms[i+1].index:raw.length-4,lines=raw.slice(m.index+m[0].length,end).match(/[^\n]*\n/g)||[];blocks[m[1]]={params,lines};}
  need(equal(blocks[head[2]].params.map(x=>x[1]),sig[0])&&equal(sig[1],["u64"]),"exact selected entry/results");
  for(const bn of Object.keys(blocks)){const b=blocks[bn],env=Object.fromEntries(b.params);for(const line of b.lines.slice(0,-1)){const m=/^  (\w+):(\w+) = (\S+)\(([^()]*)\)(?: (\{.*\}))?\n$/.exec(line);need(m,"complete selected operation");const args=m[4]?m[4].split(","):[];need(args.every(a=>Object.hasOwn(env,a)),"selected local SSA");
    if(m[3]==="call"){const target=JSON.parse(m[5]).function,s=parsed.signatures[target];need(s&&equal(args.map(a=>env[a]),s[0])&&equal([m[2]],s[1])&&s[2].every(e=>sig[2].includes(e)),"complete call ABI/effects:"+name+"/"+target);calls++;}
    env[m[1]]=m[2];}}
  rows.push({name,functions:1,blocks:ms.length,complete_call_ABIs_checked:calls,whole_source_ABI_effects:true});
 }
 return rows;
}
function reviewWholeUnits(source,runtime,H,need,equal){
 const UP="tools/current_runtime/source/",manifest=JSON.parse(source[UP+"manifest.json"]),records=[],units={},owners={},providers={},dependencies={};let external=0;
 need(manifest.units.length===64&&manifest.units[0].name==="rng03"&&manifest.units.at(-1).name==="owners","all64 ordered units");
 for(const u of manifest.units){const body=source[UP+u.path],p=parseCompleteHIA(body,true),identity=H.identity(body);need(identity.sha256===u.sha256,"full manifest unit identity:"+u.name);
  units[u.name]=p;for(const n of p.exports){need(!providers[n],"unique global export");providers[n]={owner:u.name,sig:p.signatures[n]};}
  if(!["rng03","owners"].includes(u.name))for(const n of p.order){need(!owners[n]&&p.definitions[n]===runtime.definitions[n],"whole unique runtime owner:"+n);owners[n]=u.name;}
  let x=0;for(const sites of Object.values(p.callSites))for(const t of sites)if(t in p.imports)x++;external+=x;
  records.push({name:u.name,path:u.path,identity,counts:p.stats,external_calls:x});
 }
 need(equal(Object.keys(owners).sort(),[...runtime.order].sort()),"all runtime functions owned exactly once");
 for(const[n,p]of Object.entries(units)){const deps=new Set;for(const[t,sig]of Object.entries(p.imports)){const e=providers[t];need(e&&e.owner!==n&&equal(e.sig,sig),"complete provider import signature:"+n+"/"+t);deps.add(e.owner);}dependencies[n]=[...deps].sort();}
 const done=new Set,layers=[];while(done.size<64){const next=manifest.units.map(u=>u.name).filter(n=>!done.has(n)&&dependencies[n].every(d=>done.has(d)));need(next.length>0,"acyclic module layer");layers.push(next);next.forEach(n=>done.add(n));}
 return {units,owners,records,external,dependencies,layers};
}

async function reviewRemainingCFGSource(IO,H){
 const INPUT={"path":"continuation/main_f32_current86_remaining_cfg_v1/input.json","blob_sha":"3c4e59b2ab46ae818df1dabb2390182c11b3c6c0","bytes":156111,"sha256":"96caaa3adf87f58716359f64017ff759672db311709c734269f776dcc1ef36f1"};
 const baseH=H,memo=new Map();H={...H,identity(raw){if(!memo.has(raw))memo.set(raw,baseH.identity(raw));return memo.get(raw);}};
 let checks=0;const reads=new Map(),raws=new Map(),need=(ok,label)=>{if(!ok)throw Error(label);checks++;};
 function equal(a,b){if(a===b)return true;if(a===null||b===null||typeof a!==typeof b)return false;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>equal(v,b[i]));if(typeof a==="object"){const x=Object.keys(a).sort(),y=Object.keys(b).sort();return equal(x,y)&&x.every(k=>equal(a[k],b[k]));}return false;}
 const id3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 function sorted(v){return Array.isArray(v)?v.map(sorted):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,sorted(v[k])])):v;}
 const encode=v=>JSON.stringify(sorted(v),null,2)+"\n";
 async function read(pin){const raw=await IO.read(pin);need(equal(H.identity(raw),id3(pin)),"complete three-identity read:"+pin.path);reads.set(pin.path+"\0"+pin.blob_sha,pin);raws.set(pin.path,raw);return raw;}
 const I=JSON.parse(await read(INPUT));
 need(I.file_count===451&&I.python_files===53&&I.full_file_bytes===75161335&&I.files.length===451&&new Set(I.files.map(p=>p.path)).size===451&&I.files.filter(p=>p.path.endsWith(".py")).length===53&&I.files.reduce((n,p)=>n+p.bytes,0)===I.full_file_bytes,"complete451 runtime census");
 for(let i=0;i<I.files.length;i+=6){const pins=I.files.slice(i,i+6),rows=await Promise.allSettled(pins.map(read));for(const r of rows)if(r.status!=="fulfilled")throw r.reason;}
 const fixed=pin=>{const raw=raws.get(pin.path);need(typeof raw==="string"&&equal(H.identity(raw),id3(pin)),"fixed role:"+pin.path);return raw;};
 const D=JSON.parse(fixed(I.derivation)),PI=JSON.parse(fixed(I.parent_input)),PD=JSON.parse(fixed(D.parent_derivation));
 need(equal(D.parent_input,I.parent_input)&&equal(D.parent_program,I.parent_program)&&equal(D.parent_ready,I.parent_ready)&&equal(PI.program,I.parent_program)&&equal(PI.derivation,D.parent_derivation),"exact4396 parent roles");
 for(const p of PI.files)need(equal(I.files.find(q=>q.path===p.path),p),"all397 parent runtime files unchanged");
 need(PI.file_count===397&&PI.python_files===48&&PI.full_file_bytes===72671117,"frozen parent runtime census");
 need(equal(D.source82_before,PD.source82_after)&&equal(D.client14,PD.client14)&&equal(D.before_runtime,PD.after_runtime)&&equal(D.before_counts,PD.after_counts)&&equal(I.source82,D.source82_after)&&equal(I.client14,D.client14)&&equal(I.source_runtime,D.after_runtime),"exact parent and candidate domains");
 const prior=restoreCompleteConvParent(PI,fixed,H,need,equal),before=prior.source,clients=prior.clients;
 const RUNTIME="tools/current_runtime/source/runtime.hepta",MANIFEST="tools/current_runtime/source/manifest.json",UP="tools/current_runtime/source/";
 need(equal(H.identity(before[RUNTIME]),D.before_runtime)&&Object.keys(before).length===82&&Object.keys(clients).length===14,"whole4396 parent and current14");
 const old=parseCompleteHIA(before[RUNTIME],false,false),after={...before},original={};
 for(const[p,pin]of Object.entries(D.original_capsule_files)){need(p.startsWith(D.original_capsule_prefix),"fixed original capsule path domain");original[p.slice(D.original_capsule_prefix.length)]=fixed(pin);}
 need(Object.keys(original).length===57,"all57 whole original CFG materials");
 const E=JSON.parse(original["SOURCE_INDEX.json"]),V=E.variants["ten-transparent-cfg"],specs=JSON.parse(original[V.specifications.path]),prefixes=JSON.parse(original[V.arbitrary_zero_nonzero_proofs.path]);
 need(equal(Object.keys(E.variants),["ten-transparent-cfg"])&&equal(E.limits,D.original14_limits)&&equal(I.original14_limits,D.original14_limits)&&Object.keys(D.original14_limits).length===14,"all14 unchanged original limits");
 const selected=specs.filter(s=>s.name!=="conv2d_tracking_core_r46_v1");
 need(specs.length===10&&selected.length===9&&equal(specs.map(s=>s.name).sort(),Object.keys(V.changed).sort())&&equal(selected.map(s=>s.name),D.original_ten_specs_selected_names)&&equal(D.original_ten_specs_excluded_names,["conv2d_tracking_core_r46_v1"]),"complete ten source specification and exact nine selection");
 need(equal(D.changed_functions.map(r=>r.name).sort(),selected.map(s=>s.name).sort()),"exact selected complete changes");
 const replace=(raw,b,a,label)=>{need(b&&a&&b!==a&&raw.split(b).length===2,"whole unique before:"+label);const out=raw.replace(b,a);need(out.split(a).length===2&&out.replace(a,b)===raw,"whole replacement inverse:"+label);return out;};
 for(const r of D.changed_functions){const v=V.changed[r.name],b=fixed(r.before),a=fixed(r.after);need(b===original[v.before.path]&&b===old.definitions[r.name]&&a===original[v.after.path]&&r.owner===v.owner&&r.source_path===UP+"units/"+r.owner+".hepta","exact original before/after owner:"+r.name);for(const rel of [RUNTIME,r.source_path])after[rel]=replace(after[rel],b,a,r.name);}
 const manifest=JSON.parse(before[MANIFEST]);manifest.name+=D.manifest_name_suffix;
 for(const k of ["functions","blocks","instructions"])manifest.runtime[k]=D.after_counts[k];
 manifest.runtime.sha256=H.identity(after[RUNTIME]).sha256;for(const u of manifest.units)u.sha256=H.identity(after[UP+u.path]).sha256;after[MANIFEST]=encode(manifest);
 for(const[n,b]of Object.entries(after))need(equal(H.identity(b),D.source82_after[n]),"whole candidate source:"+n);
 for(const r of D.after_files)need(after[r.source_path]===fixed(r.pin),"whole fixed after file:"+r.source_path);
 for(const[n,b]of Object.entries(clients))need(equal(H.identity(b),D.client14[n]),"whole unchanged public14:"+n);
 const changedPaths=Object.keys(before).filter(n=>before[n]!==after[n]).sort();need(equal(changedPaths,[...D.changed_source_paths].sort())&&changedPaths.length===6&&Object.keys(before).length-changedPaths.length===76,"six changed and76 whole preserved SOURCE files");
 const inverse={...after};for(const r of D.changed_functions.slice().reverse())for(const rel of [RUNTIME,r.source_path])inverse[rel]=replace(inverse[rel],fixed(r.after),fixed(r.before),"inverse:"+r.name);
 const im=JSON.parse(after[MANIFEST]);need(im.name.endsWith(D.manifest_name_suffix),"exact inverse manifest suffix");im.name=im.name.slice(0,-D.manifest_name_suffix.length);for(const k of ["functions","blocks","instructions"])im.runtime[k]=D.before_counts[k];im.runtime.sha256=H.identity(inverse[RUNTIME]).sha256;for(const u of im.units)u.sha256=H.identity(inverse[UP+u.path]).sha256;inverse[MANIFEST]=encode(im);
 need(Object.keys(before).every(n=>before[n]===inverse[n]),"all82 whole inverse");
 const candidate=parseCompleteHIA(after[RUNTIME],false,false),names=new Set(selected.map(s=>s.name));
 need(equal(old.order,candidate.order)&&equal(old.signatures,candidate.signatures),"all4396 function order/ABI/effects preserved");
 let sameFunctions=0;for(const n of old.order){need(old.definitions[n].split("\n",1)[0]===candidate.definitions[n].split("\n",1)[0],"whole original function header:"+n);if(!names.has(n)){need(old.definitions[n]===candidate.definitions[n],"unchanged whole function:"+n);sameFunctions++;}}
 need(sameFunctions===4387&&candidate.stats.functions===4396&&candidate.stats.blocks===44803&&candidate.stats.instructions===208973,"same4396 functions with exact updated counts");
 const A=reviewWholeUnits(before,old,H,need,equal),B=reviewWholeUnits(after,candidate,H,need,equal);
 need(A.external===24247&&B.external===24242&&equal(A.dependencies,B.dependencies)&&equal(B.dependencies,D.module_plan.dependencies)&&equal(B.layers,D.module_plan.topological_layers)&&equal(B.records,D.module_plan.complete_units),"full64 current module graph and exact24242 static calls");
 const changedUnits=[];for(const n of Object.keys(A.units)){const a=A.units[n],b=B.units[n];need(equal(a.imports,b.imports)&&equal(a.exports,b.exports)&&equal(a.signatures,b.signatures),"every old module ABI/import/export:"+n);need(equal(Object.keys(a.definitions),Object.keys(b.definitions)),"every unit's function order");if(before[UP+"units/"+n+".hepta"]!==after[UP+"units/"+n+".hepta"])changedUnits.push(n);}
 need(changedUnits.length===4&&equal([...changedUnits].sort(),[...D.module_plan.changed_units].sort())&&equal(A.owners,B.owners),"four changed and60 whole preserved units with same owners");
 for(const r of D.original9_current86_changes)need(equal(H.identity(candidate.definitions[r.name]),r.after),"complete current86 retained repair:"+r.name);
 for(const r of D.retained_conv_pair_functions)need(candidate.definitions[r.name]===old.definitions[r.name]&&equal(H.identity(candidate.definitions[r.name]),id3(r.after)),"complete retained Conv pair body:"+r.name);
 need(candidate.definitions.reduce===old.definitions.reduce&&after[D.whole_fourteen_Silu_unit.source_path]===before[D.whole_fourteen_Silu_unit.source_path],"complete retained AdamW/fourteen unit");
 const PLACE={"path":"continuation/main_f32_current86_remaining_cfg_v1/original-capsule-paths.json","blob_sha":"11122cd5fbf5d6ef729813fe674ce8d31f5f2c4b","bytes":28114,"sha256":"9938f992914eefd41efd9c27717e1db9755c07293cd601b5713c540a273aa28e"};

 const tuple=a=>"("+a.map(t=>"b'"+t+"'").join(", ")+(a.length===1?",":"")+")",abi=s=>"("+s.map(tuple).join(", ")+")";
 const matrix=[],semantic=[];let pure=0,aliases=0,beforeBlocks=0,afterBlocks=0,removedExternal=0;
 for(const spec of selected){
  const n=spec.name,r=V.changed[n],scope=JSON.parse(original[r.scope.path]),effect=JSON.parse(original[r.effect.path]),body=original[r.before.path],following=original[r.after.path];
  need(body===old.definitions[n]&&following===candidate.definitions[n]&&A.owners[n]===r.owner&&scope.target===n&&scope.owner===r.owner&&scope.typed_ABI===abi(old.signatures[n]),"complete original target/owner/ABI:"+n);
  const actual={};for(const[u,p]of Object.entries(A.units))for(const caller of p.order){const count=p.callSites[caller].filter(t=>t===n).length;if(count){const id=H.identity(p.definitions[caller]);actual[u+"::"+caller]={function:{bytes:id.bytes,sha256:id.sha256},call_count:count,typed_ABI:abi(p.signatures[caller])};}}
  need(equal(actual,scope.all_actual_unit_callers),"all original complete caller scopes:"+n);
  const oldPin=H.identity(body),newPin=H.identity(following);need(equal(scope.complete_before,{bytes:oldPin.bytes,sha256:oldPin.sha256})&&equal(scope.complete_after,{bytes:newPin.bytes,sha256:newPin.sha256})&&equal(scope.gate_proof,effect.F32_gate),"whole scope identities and gate:"+n);
  for(const[gn,p]of Object.entries(scope.original_guard_helpers)){const raw=old.definitions[gn],id=H.identity(raw);need(raw===candidate.definitions[gn]&&raw===original[V.guards[gn].path]&&equal(p,{bytes:id.bytes,sha256:id.sha256}),"whole original guard:"+n+"/"+gn);}
  const sem=verifyOriginalTransparentCFG(body,following,spec,effect,prefixes[n],H);semantic.push(sem);
  const imports=A.units[A.owners[n]].imports,x=effect.shared_terminal_call_lines.reduce((s,line)=>s+[...line.matchAll(/\{"function":"([^"]+)"\}/g)].filter(m=>m[1]in imports).length,0);
  removedExternal+=x;pure+=effect.pure_removed_blocks.length;aliases+=Object.keys(effect.duplicate_terminal_aliases).length;beforeBlocks+=effect.before_blocks;afterBlocks+=effect.after_blocks;
  matrix.push({name:n,owner:r.owner,whole_before:oldPin,whole_after:newPin,complete_before_match:true,complete_original_caller_scope_match:true,caller_records:actual,caller_count:Object.keys(actual).length,original_scope_pin:D.original_capsule_files[D.original_capsule_prefix+r.scope.path],original_effect_pin:D.original_capsule_files[D.original_capsule_prefix+r.effect.path],whole_guards_match:true,whole_effect_and_arbitrary_prefix_match:true,source_byte_delta:newPin.bytes-oldPin.bytes,block_delta:effect.after_blocks-effect.before_blocks,instruction_delta:effect.after_nonterminator_instructions-effect.before_nonterminator_instructions,external_call_delta:-x,eligible_under_all_original_selected_SOURCE_gates:true});
 }
 need(pure===12&&aliases===16&&beforeBlocks===152&&afterBlocks===124&&removedExternal===5&&matrix.reduce((n,r)=>n+r.source_byte_delta,0)===-2901,"complete nine source totals");
 const typedBefore=auditSelectedCalls(old,selected.map(s=>s.name),need,equal),typedAfter=auditSelectedCalls(candidate,selected.map(s=>s.name),need,equal);
 for(const role of ["reader_repair","measurement_repair"]){const repair=JSON.parse(original[V[role].path]),b=original[repair.before.path],a=original[repair.after.path];let raw=b;
  need(equal({bytes:b.length,sha256:H.identity(b).sha256},{bytes:repair.before.bytes,sha256:repair.before.sha256})&&equal({bytes:a.length,sha256:H.identity(a).sha256},{bytes:repair.after.bytes,sha256:repair.after.sha256}),"whole historical repair before/after");
  for(const r of repair.edits){need(raw.split(r.before).length===2,"history unique before");raw=raw.replace(r.before,r.after);}need(raw===a,"complete original history forward");for(const r of repair.edits.slice().reverse()){need(raw.split(r.after).length===2,"history unique after");raw=raw.replace(r.after,r.before);}need(raw===b,"complete original history inverse");}
 const history=JSON.parse(original[V.history.path]);need(history.records.length===6&&history.records.filter(r=>r.exit_code!==0).length===2&&history.no_original_failure_erased===true&&history.behavior_qualified===false,"original six history rows and two failures");
 for(const r of history.records){need(r.complete===true&&r.durable===true&&r.terminal===true,"whole original terminal history");for(const role of ["public_stdout","public_stderr"]){if(!r[role])continue;const p=r[role],raw=original[p.path],id=H.identity(raw);need(id.bytes===p.bytes&&id.sha256===p.sha256,"complete fixed historical stream");}}
 const program=fixed(I.program),parentProgram=fixed(I.parent_program),defs=completePythonDefinitions(program),pdefs=completePythonDefinitions(parentProgram),def=n=>{const rows=defs.filter(d=>d.name===n);need(rows.length===1,"unique complete Python function:"+n);return rows[0].body;};
 for(const name of ["require","identity","initial_read","module"])need(def(name)===pdefs.find(d=>d.name===name).body,"whole unchanged original producer helper:"+name);
 need(equal(JSON.parse(/^PARENT = (.+)$/m.exec(program)[1]),I.parent_program)&&equal(JSON.parse(/^PARENT_INPUT = (.+)$/m.exec(program)[1]),I.parent_input),"literal exact parent initial pins");
 const binder=def("bind"),constructor=def("construct"),verify=def("verify_hia"),calculate=def("calculate"),reader=def("read_source"),runner=def("run_source"),main=def("main");
 need(binder.includes('conv_binding = P.bind(root, root / PARENT_INPUT["path"], PARENT_INPUT["sha256"])')&&binder.includes("return root, P, R, conv_binding, I, input_fact"),"original full parent binding and six slots");
 need(constructor.indexOf("parent = P.read_source(*conv_binding, recovery_output, source_output,")>=0&&constructor.indexOf("parent = P.read_source")<constructor.indexOf("before = A.whole_tree")&&constructor.includes('A = conv_binding[3][1]')&&constructor.includes('require(inverse == before, "all82 complete source bytes inverse to4396")'),"complete parent first, exact helper index and whole source inverse");
 need(verify.includes("projected, effect = G.apply(body, spec)")&&verify.includes('J.enc(effect) == cfg[row["effect"]["path"]]')&&verify.includes("prefix = J.arbitrary_prefix(G, body, projected, effect)")&&verify.includes('J.verify_repair_history(root / D["original_capsule_prefix"], V)')&&verify.includes('for unit, _, parsed in old_units:')&&verify.includes('R.same(actual, scope["all_actual_unit_callers"])')&&verify.includes("typed_before = verify_typed")&&verify.includes("typed_after = verify_typed"),"all original transform/effect/prefix/history and before-scope gates executed");
 need(calculate.includes('A.check_sources(B, R, conv_output / "source82", before)')&&calculate.includes('A.check_sources(B, R, output / "source82", after)')&&calculate.includes("C = conv_binding[3][3][1]")&&calculate.includes('C.import_complete_client(R, output, D["client14"])')&&calculate.includes('parent["report"]["value"]["actual_python_source_import"]'),"original two physical builder gates and complete current client reader");
 for(const name of ["calculate","run_source","read_source"]){const raw=def(name),h=raw.slice(0,raw.indexOf("):")+2).replace(/\s+/g," ");need(h.slice(h.indexOf("(")+1,h.lastIndexOf(")")).split(",").map(x=>x.trim()).length===13,"thirteen positional arguments:"+name);}
 need(reader.includes("raw == R.encode(value) and R.same(R.decode(raw), value)")&&runner.includes("return read_source(")&&main.includes('"conv-output"')&&main.includes("(*bound, *previous, output)")&&main.includes('choices=("run", "read")'),"independent whole report readback and executable thirteen-argument CLI");
 const placement=JSON.parse(await read(PLACE));
 need(placement.original_capsule_tree==="b7bed10df5aff5020a1a77a4f675af8ff486e94b"&&placement.files.length===57&&placement.explicit_new_original_payload.length===45,"complete fixed-tree original path proof and explicit45 payload");
 for(const[p,pin]of Object.entries(D.original_capsule_files)){const row=placement.files.find(r=>r.path===p);need(row&&row.mode==="100644"&&equal(id3(row),id3(pin)),"full original capsule path identity");}
 need(placement.explicit_new_original_payload.every(p=>!PI.files.some(r=>r.path===p))&&placement.paths_already_in_parent_runtime===12,"new original paths distinct from prior397");
 const whole=[...reads.values()].sort((a,b)=>a.path===b.path?(a.blob_sha<b.blob_sha?-1:a.blob_sha>b.blob_sha?1:0):(a.path<b.path?-1:1));
 const semanticChecks=semantic.reduce((s,r)=>s+r.checks,0);
 return {schema:"heptatorch.main-f32-current86.remaining-cfg9.complete-hosted-review.v1",status:"PASS_COMPLETE_REMAINING_NINE_CFG_SOURCE_COMPOSITION_REVIEW",check_count:checks+semanticChecks,source_checks:checks,semantic_checks:semanticChecks,whole_read_count:whole.length,whole_read_bytes:whole.reduce((s,p)=>s+p.bytes,0),whole_inputs:whole,input:INPUT,program:I.program,derivation:I.derivation,parent_ready:I.parent_ready,source:{before:D.before_runtime,after:D.after_runtime,before_counts:D.before_counts,after_counts:D.after_counts,source82:D.source82_after,changed_paths:changedPaths,unchanged_source_files:76,whole82_inverse:true,old_function_headers_and_ABIs_preserved:4396,whole_other_functions_preserved:4387},selected_functions:matrix,original_effect_replays:semantic,typed_complete_before:typedBefore,typed_complete_after:typedAfter,module_plan:{units:64,external_calls:24242,changed_units:changedUnits,whole_unchanged_units:60,all_imports_exports_signatures_and_edges_preserved:true,complete_units:B.records,dependencies:B.dependencies,topological_layers:B.layers},public_client14:{identities:D.client14,files:14,bytes:Object.values(clients).reduce((s,b)=>s+b.length,0),whole_unchanged:true},production_interface:{binding_slots:6,run_and_read_arguments:13,parent_read_arguments:12,complete_parent_read_first:true,two_original_builder_gates:true,all9_original_apply_prefix_typed_scope_gates_executed_in_code:true,original_history_records:6,original_history_failures:2,full_report_recalculation_and_byte_comparison:true,prior397_runtime_pins_retained:true,runtime_files:451,Python_files:53,runtime_bytes:75161335},original_capsule_placement:PLACE,boundaries:{hosted_JavaScript_only:true,actual_CPython_executed:false,actual_compiler_executed:false,actual_linker_executed:false,actual_native_executed:false,actual_Torch_executed:false,qualification_transferred:false,native_image_savings_not_measured:true,all14_limits_unchanged:true,no_new_runtime_test_population:true,prior4396_main_entry_not_reexecuted:true,refs_written:false}};
}
