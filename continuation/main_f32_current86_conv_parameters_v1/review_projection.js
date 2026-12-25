
function auditConvParameterChain(originals,prefixes,H,need,equal,unitSignatures){
 const [mp,pp]=prefixes,HELPER="capacity_f32_conv2d_forward_body_r46_v1";
 const get=(p,n)=>{const x=originals[p+n];need(x&&typeof x.raw==="string","complete original "+p+n);return x.raw;};
 const json=(p,n)=>JSON.parse(get(p,n)),id2=raw=>{const x=H.identity(raw);return {bytes:x.bytes,sha256:x.sha256};};
 const canonical=x=>x===null||typeof x!=="object"?x:Array.isArray(x)?x.map(canonical):Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])]));
 const pyenc=x=>JSON.stringify(canonical(x),null,2)+"\n";
 function parse(raw){
  const first=raw.indexOf("\n")+1,head=raw.slice(0,first),entry=/entry\((\w+)\)\n$/.exec(head)?.[1];
  need(head.startsWith("fn "+HELPER+"(")&&entry&&raw.endsWith("end\n"),"whole Conv helper grammar");
  const bs={},order=[];let current=null;
  for(const line of raw.slice(first,-4).match(/[^\n]*\n/g)||[]){
   const b=/^block (\w+)\(([^()]*)\)\n$/.exec(line);
   if(b){need(!bs[b[1]],"unique block");current=b[1];order.push(current);bs[current]={header:line,params:b[2]?b[2].split(",").map(x=>x.split(":")):[],lines:[]};}
   else{need(current&&line.startsWith("  "),"whole instruction line");bs[current].lines.push(line);}
  }
  need(order.length===36&&bs[entry],"original complete36 blocks");
  return {raw,head,entry,bs,order};
 }
 function operation(line){
  const m=/^  (\w+):(\w+) = ([\w.]+)\(([^()]*)\)(?: (\{.*\}))?\n$/.exec(line);
  need(m,"complete original operation");return {name:m[1],type:m[2],opcode:m[3],args:m[4]?m[4].split(","):[],annotation:m[5]};
 }
 function edge(text){const m=/^(\w+)\(([^()]*)\)$/.exec(text);need(m,"complete edge");return {edge:m[1],args:m[2]?m[2].split(","):[]};}
 function term(line){const s=line.trim();if(s.startsWith("jump "))return edge(s.slice(5));let m=/^branch (\w+) (\w+\([^()]*\)) (\w+\([^()]*\))$/.exec(s);if(m)return {condition:m[1],true:edge(m[2]),false:edge(m[3])};m=/^ret\((\w+)\)$/.exec(s);need(m,"complete return");return {return:m[1]};}
 const edges=t=>"edge"in t?[t]:"return"in t?[]:[...edges(t.true),...edges(t.false)];
 function analyze(P,synchronous){
  const direct={},uses={},succ={},live={};
  for(const n of P.order){
   const b=P.bs[n],own=new Set(b.params.map(z=>z[0])),used=new Set(),sites=[];
   for(const line of b.lines.slice(0,-1)){const op=operation(line);op.args.forEach(a=>used.add(a));sites.push({line,arguments:op.args});}
   const t=term(b.lines.at(-1));if("condition"in t)used.add(t.condition);if("return"in t)used.add(t.return);
   direct[n]=[...own].filter(x=>used.has(x)).sort();live[n]=new Set(direct[n]);succ[n]=edges(t);uses[n]=sites;
  }
  live[P.entry]=new Set(P.bs[P.entry].params.map(z=>z[0]));
  const snapshot=ls=>Object.fromEntries(P.order.map(n=>[n,[...ls[n]].sort()])),states=[snapshot(live)],rounds=[];
  const total=P.order.reduce((s,n)=>s+P.bs[n].params.length,0);let iterations=0;
  while(true){
   const previous=snapshot(live),next=Object.fromEntries(P.order.map(n=>[n,new Set(live[n])]));
   const target=synchronous?next:live,read=synchronous?live:live;
   for(const n of P.order){
    const own=new Set(P.bs[n].params.map(z=>z[0]));
    for(const e of succ[n]){const dest=P.bs[e.edge].params;need(e.args.length===dest.length,"whole original edge arity");
     dest.forEach(([p],i)=>{if(read[e.edge].has(p)&&own.has(e.args[i]))target[n].add(e.args[i]);});}
   }
   if(synchronous)for(const n of P.order)live[n]=next[n];
   const after=snapshot(live),round={};
   for(const n of P.order){need(previous[n].every(x=>live[n].has(x)),"monotone complete parameter lattice");const delta=after[n].filter(x=>!previous[n].includes(x));if(delta.length)round[n]=delta;}
   rounds.push(round);states.push(after);iterations++;
   if(equal(previous,after))break;
   need(iterations<=(synchronous?total+1:P.order.length+1),"original finite fixed-point bound");
  }
  return {live:snapshot(live),direct,uses,edges:succ,iterations,rounds,states,total};
 }
 function project(P,keep,method){
  const projection=[],chunks=[];
  for(const n of P.order){
   const b=P.bs[n],ps=b.params.map(([name,type])=>({name,type})),retained=ps.filter(x=>keep[n].includes(x.name)),removed=ps.filter(x=>!keep[n].includes(x.name));
   projection.push({block:n,before:ps,retained,removed});
   chunks.push("block "+n+"("+retained.map(x=>x.name+":"+x.type).join(",")+")\n");
   for(let line of b.lines){
    if(/^  (?:jump|branch) /.test(line))line=line.replace(/(\w+)\(([^()]*)\)/g,(_,dst,args)=>{const a=args?args.split(","):[];need(a.length===P.bs[dst].params.length,"projection edge arity");return dst+"("+a.filter((x,i)=>keep[dst].includes(P.bs[dst].params[i][0])).join(",")+")";});
    chunks.push(line);
   }
  }
  const result=P.head+chunks.join("")+"end\n";
  return {raw:result,projection:{method,before:P.raw,after:result,parameter_projection:projection}};
 }
 function typed(P){
  const all=new Set(),calls=[];
  for(const n of P.order){const b=P.bs[n],env=Object.fromEntries(b.params);
   need(Object.keys(env).length===b.params.length,"distinct block parameters");
   for(const [v]of b.params){need(!all.has(v),"global SSA block parameter");all.add(v);}
   for(const line of b.lines.slice(0,-1)){const z=operation(line);need(!all.has(z.name)&&!Object.hasOwn(env,z.name)&&z.args.every(a=>Object.hasOwn(env,a)),"all original SSA operands");all.add(z.name);
    if(z.opcode==="call"){const name=JSON.parse(z.annotation).function,sig=unitSignatures[name];need(sig&&equal(z.args.map(a=>env[a]),sig[0])&&equal([z.type],sig[1]),"complete typed call "+name);need(sig[2].every(e=>unitSignatures[HELPER][2].includes(e)),"call effects");calls.push({block:n,function:name,arguments:z.args.map(a=>env[a]),returns:z.type});}
    env[z.name]=z.type;
   }
   const t=term(b.lines.at(-1));if("condition"in t)need(env[t.condition]==="bool","branch bool");if("return"in t)need(env[t.return]==="u64","return type");
   for(const e of edges(t))need(equal(e.args.map(a=>env[a]),P.bs[e.edge].params.map(z=>z[1])),"complete edge types");
  }
  need(equal(P.bs[P.entry].params.map(z=>z[1]),unitSignatures[HELPER][0]),"original entry ABI");
  const seen=new Set(),todo=[P.entry];while(todo.length){const n=todo.pop();if(seen.has(n))continue;seen.add(n);todo.push(...edges(term(P.bs[n].lines.at(-1))).map(e=>e.edge));}
  need(seen.size===36,"all original blocks reachable");return calls;
 }

 function compareProjection(P,Q,removed,mode){
  need(P.head===Q.head&&P.entry===Q.entry&&equal(P.order,Q.order),"complete projection header and block order");
  let deleted=0;const proofs={};
  for(const n of P.order){
   const a=P.bs[n],b=Q.bs[n],gone=removed[n]||[];
   need(equal(b.params,a.params.filter(x=>!gone.includes(x[0])))&&equal(a.lines.slice(0,-1),b.lines.slice(0,-1)),"whole retained parameters and opaque operations:"+n);
   function paired(x,y){
    if("return"in x){need(equal(x,y),"original return unchanged");return;}
    if("condition"in x){need(x.condition===y.condition,"original branch condition");paired(x.true,y.true);paired(x.false,y.false);return;}
    need(x.edge===y.edge,"original successor");const drop=removed[x.edge]||[],mask=P.bs[x.edge].params.map(z=>!drop.includes(z[0]));need(x.args.length===mask.length&&equal(y.args,x.args.filter((_,i)=>mask[i]))&&!y.args.some(z=>gone.includes(z)),"corresponding parameter/edge deletion");deleted+=mask.filter(x=>!x).length;
   }
   paired(term(a.lines.at(-1)),term(b.lines.at(-1)));
   for(const line of b.lines)for(const v of gone)need(!new RegExp("\\b"+v+"\\b").test(line),"removed variable not referenced");
   const z={original_parameters:a.params,retained_parameters:b.params,[mode?"removed_mode_parameters":"removed_parameters"]:gone.slice().sort(),complete_original_noncontrol_operations:a.lines.slice(0,-1),complete_projected_noncontrol_operations:b.lines.slice(0,-1),original_terminator:a.lines.at(-1),projected_terminator:b.lines.at(-1)};
   if(mode)z.all_opaque_FP_checked_reads_writes_errors_and_branch_conditions_unchanged=true;
   proofs[n]=z;
  }
  const recovered=Q.head+Q.order.map(n=>P.bs[n].header+Q.bs[n].lines.slice(0,-1).join("")+P.bs[n].lines.at(-1)).join("")+"end\n";
  need(recovered===P.raw,"complete helper inverse");
  return {proofs,deleted};
 }
 const MV=Object.values(json(mp,"SOURCE_INDEX.json").variants)[0],PV=Object.values(json(pp,"SOURCE_INDEX.json").variants)[0];
 const md=json(mp,MV.projection.details.path),pd=json(pp,PV.projection.details.path),fp=json(pp,PV.projection.fixed_point.path),inventory=json(pp,PV.projection.inventory.path),history=json(pp,PV.projection.history.path),historicalMD=json(pp,PV.projection.mode_details.path),dd=json(pp,PV.projection.mode_derivation.path),sc=json(pp,PV.projection.scope.path);
 const original=get(mp,MV.changed[HELPER].before.path),middle=get(mp,MV.changed[HELPER].after.path),after=get(pp,PV.changed[HELPER].after.path);
 need(original===md.whole_before&&middle===md.whole_projected_static_only&&middle===get(pp,PV.changed[HELPER].before.path)&&after===pd.whole_projected_static_only&&middle===pd.whole_before,"three complete frozen helper states");
 const P=parse(original),M=parse(middle),Q=parse(after),base=analyze(P,false),baseIndependent=analyze(P,true),post=analyze(M,false),independent=analyze(M,true);
 need(equal(base.live,baseIndependent.live)&&equal(base.live,md.complete_fixed_point_parameters)&&equal(baseIndependent.rounds,md.independent_fixed_point_rounds),"original complete mode least-fixed point");
 const dead={},keepMode={},directModes={};
 for(const n of P.order){
  const ps=P.bs[n].params,modes=ps.filter(z=>z[0].startsWith("cap_mode_"));
  need(modes.length===1&&ps.at(-1)[0]===modes[0][0],"one final original mode parameter");
  if(!base.live[n].includes(modes[0][0]))dead[n]=modes[0][0];
  keepMode[n]=ps.map(z=>z[0]).filter(x=>x!==dead[n]);
  const direct=P.bs[n].lines.slice(0,-1).filter(line=>operation(line).args.some(a=>a.startsWith("cap_mode_")));
  if(direct.length)directModes[n]=direct;
 }
 need(equal(dead,md.dead_mode_parameters)&&Object.keys(dead).length===10&&equal(directModes,md.direct_mode_reads),"all original dead modes and direct reads");
 const modeRender=project(P,keepMode,"restricted subset of the complete fixed-point solution: remove only dead cap_mode_* block parameters; retain every other original parameter");
 need(modeRender.raw===middle&&pyenc(modeRender.projection)===get(mp,md.parameter_verifier.path),"whole original mode renderer and verifier value");
 const modeRemoved=Object.fromEntries(Object.entries(dead).map(([k,v])=>[k,[v]])),modeCompare=compareProjection(P,M,modeRemoved,true);
 need(modeCompare.deleted===29&&equal(modeCompare.proofs,md.all_block_proofs),"all original mode blocks and29 edges");
 const postRender=project(M,independent.live,"complete fixed-point block parameter liveness; every original noncontrol instruction retained");
 need(postRender.raw===after&&equal(independent.live,post.live)&&equal(base.live,post.live),"complete post-mode and original pair fixed points");
 const removed={},inv={};
 for(const n of M.order){
  const b=M.bs[n],params=b.params.map(([name,type])=>({name,type})),gone=params.filter(x=>!independent.live[n].includes(x.name)).map(x=>x.name);
  if(gone.length)removed[n]=gone;
  inv[n]={parameters:params,directly_used_parameters:independent.direct[n],complete_noncontrol_use_sites:independent.uses[n],original_terminator:b.lines.at(-1),successor_edges:independent.edges[n],live_fixed_point:independent.live[n],dead_parameters:gone,preserved_entry_ABI:n===M.entry};
 }
 need(!removed[M.entry]&&Object.values(removed).flat().length===11&&!Object.values(removed).flat().some(x=>x.startsWith("cap_mode_")),"distinct eleven nonmode removals and preserved entry");
 need(pyenc(inv)===get(pp,PV.projection.inventory.path),"complete original parameter inventory bytes");
 const producer=get(pp,PV.projection.producer.path),segStart=producer.indexOf("def parseblocks(t):"),segEnd=producer.indexOf('projection_pin=parameter_verify(new_projection,"combined")',segStart),segment=producer.slice(segStart,segEnd);
 need(segStart>=0&&segEnd>segStart&&segment===md.exact_liveness_producer_segment&&segment===historicalMD.exact_liveness_producer_segment,"complete original liveness producer segment");
 const fpValue={method:"original complete producer plus independent synchronous monotone least-fixed-point solution",producer:PV.projection.producer,exact_original_segment:segment,original_iterations:post.iterations,independent_rounds:independent.rounds,independent_states:independent.states,direct_uses:independent.direct,successor_edges:independent.edges,entry_parameters_preserved:M.bs[M.entry].params.map(x=>x[0]),finite_parameter_lattice_size:independent.total,complete_solution:independent.live,fixed_point_reached:true,original_and_independent_solutions_equal:true};
 need(pyenc(fpValue)===get(pp,PV.projection.fixed_point.path)&&independent.total===323,"whole synchronous fixed-point trace and323 parameter lattice");
 const cmp=compareProjection(M,Q,removed,false);need(cmp.deleted===32,"32 corresponding post-mode edge arguments");
 need(pyenc(postRender.projection)===get(pp,pd.original_parameter_verifier.path),"complete original post-mode verifier bytes");
 const full={helper:HELPER,whole_before:middle,whole_projected_static_only:after,before:id2(middle),projected:id2(after),complete_parameter_projection:postRender.projection,all_block_proofs:cmp.proofs,removed_parameters:removed,removed_parameter_count:11,removed_edge_arguments:32,entry_ABI_unchanged:true,all_noncontrol_instructions_conditions_destinations_call_order_unchanged:true,whole_reverse_exact:true,original_parameter_verifier:pd.original_parameter_verifier,source_candidate_not_written:true};
 need(pyenc(full)===get(pp,PV.projection.details.path),"whole original final projection proof bytes");
 const historical=compareProjection(P,M,modeRemoved,false),historicalValue={source:sc.source,derivation:PV.projection.mode_derivation,original_details:PV.projection.mode_details,whole_before:original,whole_after:middle,original_removed_parameters:modeRemoved,removed_parameter_count:10,removed_edge_arguments:29,all_block_proofs:historical.proofs,full_original_liveness_replayed:true,original_parameter_verifier:history.original_parameter_verifier,not_counted_again_in_new_projection:true};
 need(pyenc(historicalValue)===get(pp,PV.projection.history.path),"whole original published mode history");
 need(pyenc(modeRender.projection)===get(pp,historicalMD.parameter_verifier.path)&&get(pp,historicalMD.parameter_verifier.path)===get(mp,md.parameter_verifier.path),"both original history/current mode verifier copies");
 need(equal(dd.transform.details,PV.projection.mode_details)&&equal(dd.transform.producer,PV.projection.producer)&&equal(dd.transform.validator,PV.projection.validator),"original historical transform bindings");
 for(const p of prefixes){
  const v=Object.values(json(p,"SOURCE_INDEX.json").variants)[0],x=json(p,v.transform_extraction.path);
  need(x.public_prefix+x.selected_function===get(p,v.transform.path),"complete original transform extraction");
 }
 const typedStates=[typed(P),typed(M),typed(Q)];need(equal(typedStates[0],typedStates[1])&&equal(typedStates[1],typedStates[2]),"all typed call order and contracts preserved");
 return {helper:HELPER,states:[H.identity(original),H.identity(middle),H.identity(after)],mode_dead_parameters:dead,post_dead_parameters:removed,edge_arguments_removed:[29,32],whole_source_delta:after.length-original.length,blocks:36,original_mode_fixed_point_iterations:base.iterations,post_mode_fixed_point_iterations:post.iterations,post_mode_synchronous_rounds:independent.rounds.length,post_mode_lattice_parameters:323,complete_block_proofs:[H.identity(pyenc(modeCompare.proofs)),H.identity(pyenc(cmp.proofs))],complete_original_proof_files:[MV.projection.details,PV.projection.details,PV.projection.fixed_point,PV.projection.inventory,PV.projection.history],typed_calls:typedStates[0],all_original_projection_values_recomputed:true,CPython_executed:false};
}
