function verifyClosureRepair(V,P,oldRequest,aggregate,originalAggregate,core,G){
 const need=(b,m)=>{if(!b)throw Error(m)},eq=(a,b)=>V.canonical(a)===V.canonical(b),clone=x=>JSON.parse(JSON.stringify(x));
 const F=s=>{const a=[...s.matchAll(/^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n.*?^end\n/gms)],m=Object.fromEntries(a.map(x=>[x[1],x[0]]));need(a.length===Object.keys(m).length&&a.length===[...s.matchAll(/^fn /gm)].length,"whole complete function parse");return m;};
 const functions=F(aggregate),oldFunctions=F(originalAggregate);need(Object.keys(functions).length===1565,"1565");
 need(eq(V.pin(aggregate),G.intent.candidate)&&G.intent.candidate.sha256==="a45c015230aa3b449795c17f3e44b4f54c0c5a365b53ecc214ab890252925661","whole unchanged HIA candidate");
 const closure=(b,roots)=>{const seen=new Set(),ext=new Set(),todo=[...roots];while(todo.length){const n=todo.pop();if(seen.has(n))continue;if(!Object.hasOwn(b,n)){ext.add(n);continue;}seen.add(n);todo.push(...[...b[n].matchAll(/\{"function"\s*:\s*"([^"]+)"\}/g)].map(x=>x[1]));}return{defined:[...seen].sort(),external:[...ext].sort()};};
 const sets={},edges={};
 for(const key of ["tensor","command"]){
  const m=core.closure_manifest[key],c=closure(functions,[m.root]),old=closure(oldFunctions,[m.root]);
  need(eq(c.defined,m.defined)&&eq(c.external,m.external)&&eq(c,old),"complete old/current closure sets "+key);
  const ids={},counts={};for(const n of c.defined){ids[n]=V.pin(functions[n]);counts[n]={};for(const x of functions[n].matchAll(/\{"function"\s*:\s*"([^"]+)"\}/g))counts[n][x[1]]=(counts[n][x[1]]||0)+1;}
  need(eq(ids,m.bodies)&&eq(counts,m.direct_edge_counts),"every body/edge multiplicity "+key);
  need(Object.values(counts).reduce((s,row)=>s+Object.values(row).reduce((a,b)=>a+b,0),0)===m.total_direct_call_occurrences,"all direct-call occurrences "+key);
  sets[key]=c;edges[key]=counts;
 }
 need(sets.tensor.defined.length===92&&sets.command.defined.length===141&&eq(sets.tensor.external,["round_bf16","round_f16"])&&eq(sets.command.external,sets.tensor.external),"92/141 and exact external2");
 const extra=sets.command.defined.filter(n=>!sets.tensor.defined.includes(n));need(extra.length===49&&eq(extra,core.closure_manifest.command_minus_tensor),"49 command-only bodies");
 const delegation=closure(functions,core.composition.overlap_added);need(delegation.defined.length===1312&&eq(delegation.external,["rng_unit64","round_bf16","round_f16"]),"unchanged1312/3");
 need(eq(delegation.defined,core.closure_manifest.delegation.defined)&&eq(Object.fromEntries(delegation.defined.map(n=>[n,V.pin(functions[n])])),core.closure_manifest.delegation.bodies),"all1312 exact function memberships and complete body identities");
 need(core.project.includes('"entire1312 delegated function set/body identities and exact3 external helpers"'),"delegation full graph gate present in actual Python source");
 const oldProject=P.inline_files["project.py"].text;
 need(oldProject.includes('need(len(operation)==141 and len(operation_external)==2,"exact operation data path closure")'),"preserved original false predicate");
 need(!(sets.tensor.defined.length===141&&sets.tensor.external.length===2),"original exact failure independently reproduced as static condition");
 const graphGuard='need(len(delegation)==overlap["delegation_closure_defined_functions"]==1312 and len(delegation)+len(delegation_external)==overlap["delegation_closure_functions"]==1315 and delegation_external==sorted(overlap["external_support_functions"]),"separate complete delegated closure")';
 need(oldProject.includes(graphGuard)&&core.project.includes(graphGuard),"whole original delegation predicate unchanged");
 const externalGuard='need(external_sites(before)==external_sites(middle)==external_sites(final),"all prior external support call sites retained")';
 need(oldProject.includes(externalGuard)&&core.project.includes(externalGuard),"whole original external-site gate unchanged");
 function whole(d,label){let s=d.before_text;need(eq(V.pin(s),d.parent||d.before),label+" before pin");for(const e of d.edits){need(s.split(e.before).length===2,label+" unique forward");s=s.replace(e.before,e.after);}need(s===d.after_text,label+" whole forward");for(const e of [...d.edits].reverse()){need(s.split(e.after).length===2,label+" unique inverse");s=s.replace(e.after,e.before);}need(s===d.before_text,label+" whole inverse");need(eq(V.pin(d.after_text),d.candidate||d.after),label+" after pin");}
 whole(core.project_increment,"project increment");whole(core.project_full_derivation,"project whole ancestor");whole(G.controller_increment,"controller increment");whole(G.controller_derivation,"controller whole actual174c5");
 let unchanged=0,changed=[];const p=G.payload_object;
 for(const section of ["inline_files","auxiliary_files"]){
  need(eq(Object.keys(p[section]),Object.keys(P[section])),"same payload member names");
  for(const [n,r]of Object.entries(p[section])){
   need(eq(V.pin(r.text),{bytes:r.bytes,sha256:r.sha256,git_blob_sha1:r.git_blob_sha1})&&r.mode===P[section][n].mode,"whole pin/mode "+n);
   if(r.text===P[section][n].text)unchanged++;else changed.push(section+"/"+n);
  }
 }
 need(changed.length===8&&unchanged===31,"exact8 revised and31 unchanged payload bodies");
 const sc=G.source_contract,prior=JSON.parse(P.inline_files["source-contract.json"].text);
 need(eq(Object.keys(sc.local_inputs),Object.keys(prior.local_inputs))&&Object.keys(sc.local_inputs).length===260&&eq(sc.local_modes,prior.local_modes),"same260 local members/modes");
 const currentNames=new Set([...Object.keys(G.config.copy_files),...Object.keys(p.inline_files)]);
 need(currentNames.size===261&&eq([...currentNames].sort(),[...Object.keys(sc.local_inputs),"source-contract.json"].sort()),"entire261 population");
 need(eq(G.config.copy_files,JSON.parse(oldRequest.stdin).copy_files)&&Object.keys(G.config.copy_files).length===231,"all231 original copies unchanged");
 for(const [n,r]of Object.entries(p.inline_files))if(n!=="source-contract.json")need(sc.local_inputs[n]===r.sha256&&sc.local_modes[n]===r.mode,"exact contract changed row "+n);
 need(!Object.hasOwn(sc.local_inputs,"source-contract.json"),"no source-contract self hash");
 need(G.config.source_contract_sha256===V.sha256(V.js(sc))&&G.config.source_build_contract_sha256===V.sha256(V.js(G.build_contract))&&G.build_contract.source_contract_sha256===G.config.source_contract_sha256,"source/build/config forward pins");
 need(G.controller.includes("SOURCE_CONTRACT="+JSON.stringify(G.config.source_contract_sha256))&&G.controller.includes("BUILD_CONTRACT="+JSON.stringify(G.config.source_build_contract_sha256)),"controller two leaf pins");
 need(eq(G.config.materialization,{...V.pin(G.payload),mode:384,path:G.paths.payload})&&G.controller.includes("PAYLOAD=Path("+JSON.stringify(G.paths.payload)+")"),"one-way payload binding");
 need(V.utf8(G.payload).length<=4194304&&V.utf8(G.stdin).length<=1048576,"fixed payload/stdin bounds");
 need(G.request.stdin===G.stdin&&eq(G.request.args,["-I","-S","-B",G.paths.controller,V.sha256(G.stdin)]),"true file-entry argv");
 const before=clone(G.request);for(const k of ["args","stdin","idempotency_key"])before[k]=oldRequest[k];need(eq(before,oldRequest),"only3 original request fields");
 need(G.request.timeout_seconds===600&&G.request.cpu_quota_percent===100&&G.request.memory_max_bytes===4294967296&&eq(G.request.env,{})&&G.intent.Session_timeout_seconds===120,"unaltered original budgets");
 need(V.sha256(V.canonical(G.request))===G.intent.request_canonical_sha256,"exact request canon");
 need(!G.intent.remote_H_authorized&&!G.intent.execution_started&&!G.intent.automatic_retry&&G.intent.actual_SOURCE===null&&G.intent.actual_cold===null&&G.intent.actual_ELF===null&&G.intent.actual_native===null&&G.intent.actual_reference===null,"all actual unbound/no authority");
 need(sc.source_variants===18&&sc.source_identity_refusals===36&&sc.source_identity_positive_checks===2&&sc.typed_SSA_bodies===18&&sc.fixed_parser_regression_refusals===1&&sc.fixed_parameter_limit===16,"all original gates retained");
 need(P.inline_files["source_controls.py"].text===p.inline_files["source_controls.py"].text&&P.inline_files["frozen1565/verify_ssa18.py"].text===p.inline_files["frozen1565/verify_ssa18.py"].text,"all full control/SSA source unchanged");
 const frozenSourceNames=Object.keys(P.inline_files).filter(n=>n.startsWith("frozen1556/")||n.startsWith("frozen1565/")||n.startsWith("block-parameter-v2/"));
 need(frozenSourceNames.every(n=>P.inline_files[n].text===p.inline_files[n].text),"all frozen HIA/inverse/16-parameter evidence unchanged");
 return {schema:"scope.own1565-source-v3-complete-static-review-result.v1",status:"PASS_EXACT92_TENSOR141_COMMAND_SEPARATE_GRAPHS_AND_COMPLETE_SOURCE_INVERSES",HIA_candidate:V.pin(aggregate),whole_original1565:V.pin(originalAggregate),HIA_function_bodies_changed_by_this_revision:0,tensor_defined:92,command_defined:141,command_only:49,external:sets.tensor.external,delegation_defined:1312,delegation_external:delegation.external,tensor_direct_calls:1054,command_direct_calls:1608,all_body_identities_and_call_multiplicities_exact:true,all1312_delegation_membership_and_body_identities_exact:true,original19c10_predicate_false:true,old_and_corrected1565_graph_sets_identical:true,source_members:261,original_copies:231,payload_members:39,payload_changed:changed,payload_unchanged:unchanged,project_unchanged_helpers:core.project_increment.unchanged_helpers,controller_unchanged_helpers:G.controller_increment.unchanged_functions,all_original18_36_2_18_1_gates_retained:true,source_control_module_and_fixed_parser_unchanged:true,original_PARAMETER_LIMIT:16,request_changes:["args","stdin","idempotency_key"],request_canonical_sha256:G.intent.request_canonical_sha256,source_contract:V.pin(V.js(sc)),build_contract:V.pin(V.js(G.build_contract)),payload:V.pin(G.payload),controller:V.pin(G.controller),full_project:V.pin(core.project),Python_AST_executed:false,H_Torch_native_SOURCE_executed:false,qualification_transferred:false,local_executor_unavailable:true};
}
