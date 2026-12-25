function verifyOriginalPoolCFG(before,after,spec,expectedEffect,expectedPrefix,H){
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
 function poolPrefixProof(P,gate){
  need(equal(pin(before),{bytes:14937,sha256:"1d83fc8ea4e4fcb8a497a21bc0b714c4cadce2dd4c8d4648316ffc7804061a97"}),"complete fixed Pool before");
  need(P.entry==="b0"&&gate==="b14","complete fixed Pool entry/gate");
  need(equal(P.blocks.b0.lines,['  v7:u64 = const() {"value":0}\n','  v8:u64 = call(v0,v2) {"function":"valid_f32"}\n','  v9:bool = compare.eq(v8,v7)\n','  branch v9 b1(v0) b2(v0,v1,v2,v3,v4,v5,v6,v7)\n']),"literal zero valid_f32 prefix");
  need(equal(P.blocks.b1.lines,['  v28:u64 = const() {"value":0}\n','  ret(v28)\n']),"zero prefix returns zero");
  need(equal(P.blocks.b12.lines,['  v147:u64 = call(v136,v138) {"function":"dptr"}\n','  v148:u64 = call(v136,v147) {"function":"r43_local_getw_scan3920v1_19"}\n','  v149:u64 = const() {"value":4}\n','  v150:bool = compare.ne(v148,v149)\n','  branch v150 b13(v136) b14(v136,v137,v138,v139,v140,v141,v142,v144,v147)\n']),"complete rank4 descriptor check");
  need(equal(P.blocks.b13.lines,['  v171:u64 = const() {"value":2}\n','  v172:u64 = call(v151,v171) {"function":"terror"}\n','  ret(v172)\n']),"original rank refusal whole block");
  const dom=dominators(P);need(["b0","b2","b12","b14"].every(n=>dom[gate].includes(n)),"original rank4 dominators");
  const edges=t=>"return"in t?[]:"edge"in t?[t]:[...edges(t.true),...edges(t.false)];
  const incoming=Object.fromEntries(P.order.map(n=>[n,[]]));
  for(const n of P.order)for(const e of edges(term(P.blocks[n].lines.at(-1))))incoming[e.edge].push(n);
  need(equal(incoming[gate],["b12"]),"unique original rank4 gate predecessor");
  const key=p=>JSON.stringify(p),orig={};
  for(const[n]of P.blocks[P.entry].params)orig[n]=new Set([key(["entry",n])]);
  for(const n of P.order){const b=P.blocks[n];for(const[p]of b.params)if(!Object.hasOwn(orig,p))orig[p]=new Set();for(const line of b.lines.slice(0,-1)){const x=operation(line);orig[x.n]=new Set([key(["operation",x.n])]);}}
  let stable=false;
  for(let iteration=0;iteration<=Object.keys(orig).length;iteration++){
   let changed=false;
   for(const n of P.order)for(const e of edges(term(P.blocks[n].lines.at(-1)))){const params=P.blocks[e.edge].params;need(params.length===e.args.length,"whole origin edge arity");for(let i=0;i<params.length;i++){const dest=params[i][0],arg=e.args[i];need(orig[dest]&&orig[arg],"whole original SSA origin");for(const v of orig[arg])if(!orig[dest].has(v)){orig[dest].add(v);changed=true;}}}
   if(!changed){stable=true;break;}
  }
  need(stable,"complete original origin fixed point");
  const sorted=s=>[...s].sort().map(JSON.parse);
  need(equal(sorted(orig.v138),[["entry","v2"]])&&equal(sorted(orig.v163),[["entry","v2"]])&&equal(sorted(orig.v170),[["operation","v147"]]),"actual descriptor originates from original input");
  const protectedBlocks=P.order.filter(n=>!dom[n].includes(gate));
  need(equal(protectedBlocks,Array.from({length:14},(_,i)=>"b"+i)),"all original pre-gate blocks preserved");
  const whole=n=>P.blocks[n].header+P.blocks[n].lines.join("");
  return{schema:"heptatorch.ordinary-F32-pool-rank4-prefix.r46.v1",entry:P.entry,gate,prefix_blocks:protectedBlocks,required_actual_tensor_arguments:["v2"],arbitrary_valid_f32_return_partition:[{return_class:"zero",next_block:"b1",gate_reachable:false},{return_class:"any nonzero u64",next_block:"b2",gate_requires_additional_original_parameter_and_rank_checks:true}],complete_literal_zero_prefix:whole("b0"),actual_rank_descriptor_from_original_input:sorted(orig.v138),complete_rank4_test:whole("b12"),exact_rank_success_false_edge:term(P.blocks.b12.lines.at(-1)).false,complete_prefix_whole:Object.fromEntries(protectedBlocks.map(n=>[n,whole(n)])),original_unknown_parameter_check_results_not_assumed:true,all_changed_blocks_must_be_dominated_by_rank4_success:true,no_numeric_nonzero_representative_or_native_input_used:true};
 }
 const name=spec.name,gate=spec.gate,P=parse(before,name),Q=parse(after,name),types=typed(P),oldDom=dominators(P),newTypes=typed(Q),newDom=dominators(Q);
 need(P.head===Q.head&&P.entry===Q.entry&&gate!==P.entry&&P.blocks[gate],"whole original ABI/entry/gate");
 const prefix=poolPrefixProof(P,gate),protectedBlocks=new Set([...prefix.prefix_blocks,gate]),terminalIndex=new Map(),aliases={},terminalProofs={};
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
 const arbitrary=poolPrefixProof(P,gate);need(equal(arbitrary,expectedPrefix),"entire original Pool rank4 zero-partition prefix recomputed");
 return {name,checks,before:H.identity(before),after:H.identity(after),gate,blocks:[P.order.length,Q.order.length],instructions:[proof.before_nonterminator_instructions,proof.after_nonterminator_instructions],calls:[oldCalls.length,newCalls.length],pure_removed:proof.pure_removed_blocks,terminal_aliases:aliases,arbitrary_SSA_boundary_rows:enumerationRows,full_effect_equal:true,full_original_rank4_prefix_equal:true,complete_inverse:true,original_typed_before_after:true};
}
