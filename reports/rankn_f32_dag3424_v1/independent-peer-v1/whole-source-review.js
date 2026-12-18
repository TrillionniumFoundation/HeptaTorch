function reviewDag3424LiteralDerivations(p,base,forward,ordinary,identity){
 const need=(v,m)=>{if(!v)throw Error("3424 literal peer: "+m);},canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x,equal=(a,b,m)=>need(JSON.stringify(canonical(a))===JSON.stringify(canonical(b)),m),ev=s=>new Function("return ("+s+");")(),pin=(raw,w,m)=>equal(identity(raw),{bytes:w.bytes,sha256:w.sha256},m);
 need(p.complete_original_parser===base.complete_parser&&p.complete_original_rng03===base.original_rng03.complete_source,"entire original parser/rng");
 const old14={...base.complete_private_derivation.functions,...base.complete_admission_derivation.functions,ranknf32dag_words:base.complete_words_packet.complete_source,ranknf32dag_input:base.complete_new_input_body},rows=Object.fromEntries(base.complete_sources.map(x=>[x.name,x]));
 need(Object.keys(old14).length===14,"14 existing helpers");
 for(const[n,b]of Object.entries(old14)){need(rows[n].complete_body===b,"existing whole helper "+n);pin(b,rows[n].identity,"existing helper pin "+n);}
 const f=ev(forward.complete_emitter)(forward.complete_original_inputs,identity);equal(f,forward.complete_derivation,"complete forward generation");
 const c=ev(ordinary.complete_clone_generator)(ordinary.complete_original_clone_inputs,identity);equal(c,ordinary.complete_clone_derivation,"complete scheduler clones");
 const e=ev(ordinary.complete_execute_emitter)();equal(e,ordinary.complete_execute_derivation,"complete ordinary worker");
 const b=ev(ordinary.complete_backward_emitter)(ordinary.complete_original_backward_command);equal(b,ordinary.complete_backward_derivation,"complete backward wrapper");
 const additions={...old14,...f.functions,...c.functions,...e.functions,...b.functions},replacements={...f.replacements,...b.replacements};
 need(Object.keys(additions).length===30&&Object.keys(replacements).length===5,"30 plus5");equal(additions,p.complete_additions,"every complete new body");equal(replacements,p.complete_replacements,"every replacement body");
 function ledger(row){
  let current=row.complete_original,positional=current;const stages=[];
  for(const x of row.edits){pin(current,x.original,"whole before");const found=[];let at=0;for(;;){at=current.indexOf(x.before,at);if(at<0)break;found.push(at);at+=x.before.length;}
   equal(found,x.positions,"all forward offsets");need(found.length===x.occurrences&&x.before.length>0,"literal occurrences");const next=current.split(x.before).join(x.after);
   let end=0,pieces=[];for(const at of found){pieces.push(positional.slice(end,at),x.after);end=at+x.before.length;}pieces.push(positional.slice(end));positional=pieces.join("");need(next===positional,"two full forwards");pin(next,x.derived,"whole after");current=next;
   stages.push({original:x.original,derived:x.derived,before:identity(x.before),after:identity(x.after),occurrences:x.occurrences});
  }
  need(current===row.complete_derived&&positional===current,"entire derived body");let global=current,coordinate=current;
  for(const x of [...row.edits].reverse()){need(x.after&&global.split(x.after).length-1===x.occurrences,"global inverse count");global=global.split(x.after).join(x.before);
   for(let i=x.positions.length-1;i>=0;i--){const at=x.positions[i]+i*(x.after.length-x.before.length);need(coordinate.slice(at,at+x.after.length)===x.after,"inverse interval");coordinate=coordinate.slice(0,at)+x.before+coordinate.slice(at+x.after.length);}
   need(global===coordinate,"two full inverses");pin(global,x.original,"whole inverse pin");
  }
  need(global===row.complete_original&&coordinate===row.complete_original,"full original recovered");
  return{original_name:row.original_name,derived_name:row.derived_name,original:identity(row.complete_original),derived:identity(row.complete_derived),stages,two_forward_and_two_inverse:true};
 }
 const transactions=[...f.ledgers.filter(x=>x.edits),...c.ledgers].map(ledger),aliases=[];
 for(const[old,name]of[["ranknmmad3128_node","ranknf32dag_previous_node"],["ranknmmad3128_selected","ranknf32dag_previous_selected"],["command_argument","ranknf32dag_previous_command_argument"],["backward_command","ranknf32dag_previous_backward_command"]]){
  const original=old==="backward_command"?ordinary.complete_original_backward_command:forward.complete_original_inputs[old],now=additions[name],a="fn "+old+"(",z="fn "+name+"(";
  need(original.startsWith(a)&&original.split(a).length===2&&original.replace(a,z)===now&&now.split(z).length===2&&now.replace(z,a)===original,"only declaration alias "+name);
  aliases.push({original_name:old,name,original:identity(original),derived:identity(now),declaration_only_whole_inverse:true});
 }
 const d=forward.complete_original_inputs.softmin_protocol_previous_command,now=replacements.softmin_protocol_previous_command,a='{"function":"matmul"}',z='{"function":"ranknf32dag_public_matmul"}';
 need(d.split(a).length===2&&d.replace(a,z)===now&&now.split(z).length===2&&now.replace(z,a)===d,"only single public dispatcher callee");
 const signature=raw=>{const m=/^fn \w+\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\(\w+\)\n/.exec(raw);need(m,"full signature");return[m[1]?m[1].split(",").map(x=>x.split(":")[1]):[],m[2]?m[2].split(","):[],m[3]?m[3].split(",").sort():[]];},ABIs=[];
 for(const x of p.complete_whole_composition_report.complete_whole_edit_ledger.filter(x=>x.kind==="replace")){need(replacements[x.name]===x.after,"whole replacement ledger");equal(signature(x.before),signature(x.after),"unchanged original ABI "+x.name);ABIs.push({name:x.name,original:identity(x.before),derived:identity(x.after),signature:signature(x.after)});}
 const suffix=Object.values(p.complete_additions).join("");pin(suffix,p.complete_whole_composition_report.complete_appended_suffix_identity,"whole exact suffix");
 return{status:"PASS_COMPONENT_LITERAL_DERIVATIONS_PARENT_BINDING_PENDING",existing14:Object.entries(old14).map(([name,body])=>({name,...identity(body)})),all30_additions_and5_replacements_whole_equal:true,complete_forward_scheduler_execution_backward_generator_results_equal:true,transactions,edits:transactions.reduce((n,x)=>n+x.stages.length,0),aliases,five_original_ABIs:ABIs,exact_single_public_matmul_callsite_change:true,global_matmul_not_replaced:true,whole_added_suffix:identity(suffix),whole_parent_binding:false,Python:false,HIA_VM:false,native:false,Torch:false};
}


function reviewDag3424TypedExtensionsAndBounds(p,base,ordinary,identity){
 const need=(v,m)=>{if(!v)throw Error("3424 bounds peer: "+m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),ev=s=>new Function("return ("+s+");")(),chain=[];
 for(const[i,d]of p.complete_typed_reviewer_derivations.entries()){
  need(d.complete_original.split(d.before).length===2&&d.complete_original.replace(d.before,d.after)===d.complete_derived&&d.complete_derived.split(d.after).length===2&&d.complete_derived.replace(d.after,d.before)===d.complete_original,"whole typed extension inverse "+i);
  if(i)need(p.complete_typed_reviewer_derivations[i-1].complete_derived===d.complete_original,"complete reviewer continuity");
  chain.push({original:identity(d.complete_original),derived:identity(d.complete_derived),before:identity(d.before),after:identity(d.after),whole_forward_inverse:true});
 }
 need(p.complete_typed_reviewer_derivations[0].complete_original===base.complete_typed_reviewer&&p.complete_typed_reviewer_derivations.at(-1).complete_derived===p.complete_typed_reviewer,"base-to-final complete reviewer");
 const review=ev(p.complete_typed_reviewer),controls=[];
 for(const[index,row]of p.typed_primitive_controls.entries()){
  const raw=row.complete_source||'fn literal() -> (u64) effects() entry(start)\nblock start()\n  z:u64 = const() {"value":'+row.value+'}\n  ret(z)\nend\n';let result=null,error=null;try{result=review(raw,{});}catch(e){error=e.message;}
  need(eq(result,row.result??null)&&error===(row.error??null),"complete original typed control "+index);
  controls.push({index,complete_source:raw,identity:identity(raw),literal_source_reconstructed:row.complete_source===undefined,result,error});
 }
 need(controls.length===24&&controls.filter(x=>x.result).length===8,"existing24 controls /8 positive");
 const parser=ev(p.complete_original_parser)(identity),checks=Object.entries({...p.complete_additions,...p.complete_replacements}).map(([name,body])=>({name,...identity(body),...parser.originalFunctionChecks(name,body)}));
 need(checks.length===35&&checks.every(x=>x.highest_slot<=2047&&x.blocks<=256),"all35 original slot/block bounds");
 let maxParams=0;for(const raw of Object.values({...p.complete_additions,...p.complete_replacements}))for(const m of raw.matchAll(/^(?:fn \w+|block \w+)\(([^)]*)\)/gm)){const n=m[1]?m[1].split(",").length:0;need(n<=16,"original16 parameter bound");maxParams=Math.max(maxParams,n);}
 const cp=ordinary.capacity_proof,limit=BigInt(cp.original_strict_root_limit),root=limit-1n,slots=root+1n,max=(1n<<64n)-1n,old=24n+40n*slots,now=56n+40n*slots;
 need(limit===461168601842738788n&&String(root)===cp.largest_root&&String(slots)===cp.slots&&String(max)===cp.u64_max,"original exact capacity bound");
 need(String(old)===cp.original_work_bytes&&String(now)===cp.new_with_private_32B_stats&&String(max-now)===cp.remaining_margin&&String(2n*root)===cp.maximum_edges&&max-now===39n,"full exact capacity arithmetic");
 const worker=p.complete_additions.ranknf32dag_execute;
 for(const word of ["461168601842738788","56","40"])need(worker.includes('{"value":'+word+'}'),"actual source capacity literal "+word);
 const calls=[...worker.matchAll(/\{"function":"(\w+)"\}/g)].map(m=>m[1]);
 need(calls.includes("ranknf32dag_check")&&calls.includes("ranknmmad3128_seed")&&calls.includes("ranknf64partial_clear")&&calls.includes("hold_release")&&calls.includes("finish_command"),"complete original prerequisite and finish interfaces");
 need(!calls.includes("ranknf64partial_emit")&&!calls.includes("ranknf64partial_execute"),"no partial-success error conversion path");
 const check=p.complete_additions.ranknf32dag_check;
 need((check.match(/\{"function":"graph_saved_check"\}/g)||[]).length===2&&check.includes('{"value":7}')&&check.includes('{"value":9}'),"both Saved checks and explicit freed/corrupt errors");
 return{status:"PASS_COMPLETE_TYPED_EXTENSIONS_AND_BOUNDS_ONLY",three_whole_reviewer_derivations:chain,existing24_controls:controls,positive_count:8,refusal_count:16,all35_original_checks:checks,maximum_new_or_changed_function_block_params:maxParams,maximum_new_or_changed_SSA_slot:Math.max(...checks.map(x=>x.highest_slot)),max_allowed_params:16,max_allowed_SSA_slot:2047,
 exact_work_capacity:{...cp,recomputed_remaining_margin:String(max-now),single_allocation_private_statistics_bytes:32,strict_original_root_limit_preserved:true},
 ordinary_worker_has_original_Saved_and_seed_checks:true,ordinary_worker_preserves_errors_and_outer_transaction_rollback:true,ordinary_worker_has_no_partial_result_conversion:true,
 all35_actual_whole_parent_callee_ABIs_checked:false,whole_parent_binding:false,Python:false,HIA_VM:false,native:false,Torch:false};
}


function bind3424WholeInputs(p,parent,candidate,base14,forward,ordinary,id) {
 const need=(v,m)=>{if(!v)throw Error("3424 whole input review: "+m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const pr=new Function("return ("+p.complete_original_parser+");")()(id),before=pr.strictSource(parent),after=pr.strictSource(candidate);
 const changed=Object.keys(p.complete_replacements),added=Object.keys(p.complete_additions);
 need(before.functions===3394&&after.functions===3424,"complete function counts");
 need(eq(after.order,before.order.concat(added)),"entire original order");
 const unchanged=[],abis=[],donors=[];
 for(const name of before.order){
  need(eq(before.signatures[name],after.signatures[name]),"whole original ABI "+name);
  abis.push({name,signature:before.signatures[name]});
  if(changed.includes(name))need(after.definitions[name]===p.complete_replacements[name],"whole replacement "+name);
  else{need(before.definitions[name]===after.definitions[name],"whole original body "+name);unchanged.push({name,identity:id(before.definitions[name])});}
 }
 need(unchanged.length===3389&&eq(unchanged,p.complete_whole_composition_report.complete_unchanged_original_function_roster),"all3389 exact unchanged function roster");
 for(const name of added)need(!Object.hasOwn(before.definitions,name)&&after.definitions[name]===p.complete_additions[name],"whole fresh addition "+name);
 for(const row of base14.complete_sources){
  need(["new","whole3394","original_rng03"].includes(row.origin),"explicit source phase/module");
  let actual;
  if(row.origin==="new"){need(Object.hasOwn(p.complete_additions,row.name),"new body belongs to additions");actual=after.definitions[row.name];}
  else if(row.origin==="whole3394")actual=before.definitions[row.name];
  else {const matches=[...p.complete_original_rng03.matchAll(/^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n[\s\S]*?^end\n/gm)].filter(m=>m[1]===row.name);need(matches.length===1,"unique complete rng donor");actual=matches[0][0];}
  need(actual===row.complete_body,"complete base14 bound body "+row.name);
  donors.push({kind:row.origin,name:row.name,identity:id(row.complete_body)});
 }
 for(const [kind,map]of [["forward",forward.complete_original_inputs],["ordinary57",ordinary.complete_original_clone_inputs]]){
  for(const [name,body]of Object.entries(map)){need(before.definitions[name]===body,"whole original donor "+kind+"/"+name);donors.push({kind,name,identity:id(body)});}
 }
 need(before.definitions.backward_command===ordinary.complete_original_backward_command,"whole backward donor");
 donors.push({kind:"ordinary57-backward",name:"backward_command",identity:id(ordinary.complete_original_backward_command)});
 const typedFn=new Function("return ("+p.complete_typed_reviewer+");")();
 const typed=added.concat(p.complete_whole_composition_report.changed).map(n=>typedFn(after.definitions[n],after.signatures));
 need(eq(typed,p.complete_whole_composition_report.all35_added_or_changed_typed),"all35 actual complete-source typed results");
 return {before,after,report:{parent:id(parent),candidate:id(candidate),complete_original_ABI_roster:abis,all3394_original_ABIs_equal:true,complete_unchanged_original_roster:unchanged,unchanged_original_count:3389,changed,added,complete_donor_bindings:donors,all35_typed_against_actual_whole_candidate:typed}};
}

function review3424WholeStages(parent,candidate,p,id) {
 const need=(v,m)=>{if(!v)throw Error("3424 independent complete stages: "+m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const ledger=p.complete_whole_composition_report.complete_whole_edit_ledger,added=Object.keys(p.complete_additions);let current=parent,previous=id(parent);const proof=[];
 need(ledger.length===6,"exact six transactions");
 for(let i=0;i<ledger.length;i++){
  const e=ledger[i],original=current;need(eq(previous,e.original),"whole predecessor SHA "+i);let next;
  if(e.kind==="replace"){
   need(p.complete_replacements[e.name]===e.after,"entire replacement body "+i);
   need(original.indexOf(e.before)===e.offset&&original.split(e.before).length===2,"unique complete original "+i);
   const c=original.slice(0,e.offset)+e.after+original.slice(e.offset+e.before.length),g=original.replace(e.before,e.after);
   need(c===g,"two complete forward constructions "+i);
   need(g.split(e.after).length===2&&g.replace(e.after,e.before)===original,"whole global inverse "+i);
   need(c.slice(0,e.offset)+e.before+c.slice(e.offset+e.after.length)===original,"whole coordinate inverse "+i);next=c;
  }else{
   need(i===5&&e.kind==="append"&&e.before===""&&e.offset===original.length,"one final suffix append");
   need(e.after===added.map(n=>p.complete_additions[n]).join(""),"thirty complete suffix bodies");
   next=original+e.after;need(next.slice(0,e.offset)===original&&next.slice(e.offset)===e.after,"entire suffix inverse");
  }
  const nextPin=id(next);need(eq(nextPin,e.derived),"whole successor SHA "+i);
  proof.push({index:i,name:e.name??null,kind:e.kind,offset:e.offset,before_body:id(e.before),after_body:id(e.after),original:previous,derived:nextPin,independent_full_forward_and_inverse:true});
  current=next;previous=nextPin;
 }
 need(current===candidate,"entire independently composed candidate equals complete literal");
 return proof;
}

function review3424ModuleGraph(after,p,id) {
 const need=(v,m)=>{if(!v)throw Error("3424 module-qualified closure: "+m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const pr=new Function("return ("+p.complete_original_parser+");")()(id),rng=p.complete_original_rng03,m=/^exports\(([^)]*)\)\n/m.exec(rng);
 need(m&&m[1].split(",").length===9,"original nine rng exports");
 const exported=m[1].split(","),rp=pr.strictSource(rng.slice(0,m.index)+rng.slice(m.index+m[0].length));
 need(rp.functions===18,"complete separate module18");
 const modules={aggregate:after,rng03:rp},edges=new Map(),counts={aggregate:0,rng03:0},cross=[];
 for(const [module,parsed]of Object.entries(modules))for(const name of parsed.order)edges.set(module+"::"+name,new Set());
 for(const [module,parsed]of Object.entries(modules))for(const name of parsed.order){
  const body=parsed.definitions[name],source=module+"::"+name,calls=[...body.matchAll(/ = call\(([^)]*)\) \{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}/g)];
  need(calls.length===body.split(" = call(").length-1,"whole call census "+source);
  for(const call of calls){
   const target=call[2],arity=call[1]?call[1].split(",").length:0;let targetModule;
   if(Object.hasOwn(parsed.definitions,target))targetModule=module;
   else{need(module==="aggregate"&&exported.includes(target)&&Object.hasOwn(rp.definitions,target),"module-local or exported resolution "+source+" → "+target);targetModule="rng03";cross.push({from:source,to:targetModule+"::"+target,arity});}
   need(modules[targetModule].signatures[target][0].length===arity,"actual resolved arity "+source+" → "+target);
   edges.get(source).add(targetModule+"::"+target);counts[module]++;
  }
 }
 const active=new Set(),depth=new Map();
 function visit(n){if(depth.has(n))return depth.get(n);need(!active.has(n),"complete cycle refusal");active.add(n);let d=1;for(const c of edges.get(n))d=Math.max(d,1+visit(c));active.delete(n);depth.set(n,d);return d;}
 for(const name of edges.keys())visit(name);
 const overlaps=rp.order.filter(n=>Object.hasOwn(after.definitions,n)).map(name=>({name,aggregate_identity:id(after.definitions[name]),rng03_identity:id(rp.definitions[name]),resolution:"Resolve each module's own local function first. Only the original nine rng03 exported names are imports of the aggregate."}));
 const external=Array.from(new Set(cross.map(r=>r.to.split("::")[1]))).sort();
 need(eq(external,Object.keys(p.complete_whole_composition_report.whole_aggregate_call_graph.external).sort()),"original aggregate external set");
 return {original_separate_rng03:id(rng),aggregate_definitions:after.functions,rng03_definitions:rp.functions,distinct_module_definitions:edges.size,rng_exports:exported,calls:counts,unique_edges:[...edges.values()].reduce((s,v)=>s+v.size,0),aggregate_external_names:external,complete_cross_module_calls:cross,all_calls_resolved:true,acyclic:true,longest_static_function_node_path:Math.max(...depth.values()),original_overlapping_local_names:overlaps,no_native_link_execution_or_runtime_stack_claim:true,original_rng_not_appended_to_aggregate:true};
}

function reviewWholeDag3424(input) {
 const id=new Function(input.identityCode)().identity,ev=s=>new Function("return ("+s+");")();
 const p=input.capsule,eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const literal=reviewDag3424LiteralDerivations(p,input.base14,input.forward,input.ordinary57,id);
 const bounds=reviewDag3424TypedExtensionsAndBounds(p,input.base14,input.ordinary57,id);
 const replay=ev(p.complete_composer)({identityCode:p.complete_identity_utility,parserCode:p.complete_original_parser,typedReviewerCode:p.complete_typed_reviewer,complete_parent:input.complete_parent,complete_additions:p.complete_additions,complete_replacements:p.complete_replacements,complete_original_rng03:p.complete_original_rng03});
 if(replay.candidate!==input.complete_candidate||!eq(replay.report,p.complete_whole_composition_report))throw Error("whole author composition or complete report unequal");
 const bound=bind3424WholeInputs(p,input.complete_parent,input.complete_candidate,input.base14,input.forward,input.ordinary57,id);
 const stages=review3424WholeStages(input.complete_parent,input.complete_candidate,p,id);
 const modules=review3424ModuleGraph(bound.after,p,id);
 return {schema:"heptatorch.independent3424.complete-review-result.v1",status:"PASS_WHOLE_SOURCE_ABI_DERIVATIONS_AND_MODULE_CLOSURE_ONLY",complete_literal_derivation_review:literal,complete_typed_and_bound_review:bounds,complete_whole_binding_review:bound.report,complete_independent_stage_proofs:stages,complete_module_qualified_call_graph:modules,author_entire_report_reexecuted_and_equal:true,author_entire_report_identity:id(JSON.stringify(replay.report,null,2)+"\n"),boundaries:{HIA_VM:false,Python:false,native:false,Torch:false,application_execution_not_inherited:true,original_case15_failure_not_relabelled:true,original9_rng_exports_and_native_module_separation_preserved:true,static_graph_path_is_not_a_native_stack_bound:true}};
}
