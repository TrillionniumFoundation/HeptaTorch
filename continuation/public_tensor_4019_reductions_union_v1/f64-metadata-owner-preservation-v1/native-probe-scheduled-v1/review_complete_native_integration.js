async function reviewScheduledNative(H, IO, G, inputPin) {
 const inputRaw=await IO.read(inputPin), I=JSON.parse(inputRaw);
 const helperRaw=await IO.read(I.helper);
 const T=Function(helperRaw+";return createScheduledTools")()(H);
 const checks=[], whole=new Map(), paths=new Map(), routeResults=[], definitionResults=[];
 function check(ok,label,detail=null){if(!ok)throw Error("scheduled native review: "+label);checks.push({label,status:"PASS",...(detail===null?{}:{detail})});}
 function isPin(p){return p&&typeof p==="object"&&!Array.isArray(p)&&T.eq(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"])&&typeof p.path==="string"&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256);}
 function id(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
 async function read(p){check(isPin(p),"whole source pin "+p.path);check(p.bytes<=1048576,"no oversized aggregate request "+p.path);const previous=paths.get(p.path);if(previous)check(T.eq(previous,p),"one source path identity "+p.path);else paths.set(p.path,p);if(!whole.has(p.blob_sha)){const raw=await IO.read(p);check(T.eq(H.identity(raw),id(p)),"whole three identities "+p.path);whole.set(p.blob_sha,{pin:p,raw});}return whole.get(p.blob_sha).raw;}
 async function json(p){return JSON.parse(await read(p));}
 const X={},O={},A={};
 for(const [role,pin] of Object.entries(I.outputs)){const raw=await read(pin);X[role]={pin,raw,...(pin.path.endsWith(".json")?{value:JSON.parse(raw)}:{})};}
 for(const [role,pin] of Object.entries(I.originals)){const raw=await read(pin);O[role]={pin,raw,...(pin.path.endsWith(".json")?{value:JSON.parse(raw)}:{})};}
 for(const [role,pin] of Object.entries(I.dependencies)){const raw=await read(pin);A[role]={pin,raw,...(pin.path.endsWith(".json")?{value:JSON.parse(raw)}:{})};}
 check(I.schema==="heptatorch.native130.complete-hosted-integration-review-input.v1","exact review schema");
 check(Object.keys(X).length===46,"all 46 immutable implementation and proof payloads");
 function pins(v){if(isPin(v))return [v];if(Array.isArray(v))return v.flatMap(pins);if(v&&typeof v==="object")return Object.values(v).flatMap(pins);return [];}
 async function route(group,row,before=row.before,after=row.after){
  check(T.eq(row.before,before)&&T.eq(row.after,after),"fixed route endpoints "+group);
  const edits=row.edits||row.ordered_literal_edits;
  check(Array.isArray(edits)&&edits.length>0&&(row.whole_forward_inverse===true||(row.complete_forward_equal===true&&row.complete_inverse_equal===true&&row.literal_count===edits.length)),"full route evidence "+group);
  const left=await read(before),right=await read(after);
  for(const [index,e] of edits.entries()){
   const a=e.offset_in_current_before_bytes??e.offset_bytes,b=e.offset_in_current_after_bytes??e.offset_bytes;
   check(Number.isSafeInteger(a)&&a>=0&&a===b&&e.before!==e.after&&e.before.length>0,"literal exact offset and nonempty before "+group+"/"+index);
   if(e.before_identity)check(T.eq(H.identity(e.before),e.before_identity),"literal before identity "+group+"/"+index);
   if(e.after_identity)check(T.eq(H.identity(e.after),e.after_identity),"literal after identity "+group+"/"+index);
  }
  check(T.fullReplay(left,right,edits),"complete forward and inverse bytes "+group);
  routeResults.push({group,before,after,literal_count:edits.length,complete_forward_equal:true,complete_inverse_equal:true});
 }
 const S=X.source_input.value,F=T.constant(X.source_collectors.raw,"FIXED").value;
 check(T.eq(S.program,X.source_collectors.pin)&&T.eq(S.fixed,F),"current SOURCE program and complete FIXED");
 const labels=["core_mean","core_typed","public_mean","public_interfaces","f32","arg"],fixtures={},pool=new Map();
 function add(p){if(!isPin(p))throw Error("source pool invalid full pin");const old=pool.get(p.path);if(old&&!T.eq(old,p))throw Error("source pool identity conflict "+p.path);pool.set(p.path,p);}
 pins(F).forEach(add);
 for(const label of labels){
  const f=fixtures[label]=await json(F[label].fixture);
  check(T.eq(f.programs.driver,F[label].driver)&&f.files.length===F[label].declared_files&&new Set(f.files.map(p=>p.path)).size===f.files.length,"closed collector fixture "+label);
  check(f.candidate_installation_admitted===false&&f.actual_native===false&&f.actual_Torch===false&&f.full_PyTorch_qualification===false,"collector fixture qualification boundary "+label);
  f.files.forEach(add);
 }
 for(const [key,field,count,schema] of [["core_ready","pin",18,"heptatorch.f64-metadata-owner-preservation.core-and-seven-adapter-bindings.v1"],["public_ready","after",17,"heptatorch.f64-metadata-owner-preservation.public-numeric-bindings-ready.v1"]]){
  const r=await json(F[key]);check(r.schema===schema&&r.files.length===count,"whole READY population "+key);
  for(const row of r.files){check(T.eq(Object.keys(row).sort(),["before",field,"role"].sort())&&row.before===null,"exact READY row schema "+key+"/"+row.role);add(row[field]);}
 }
 const proof={};
 for(const key of ["core_program_proof","core_collector_proof","public_collector_proof","adapter_proof","scalar_api_proof"]){proof[key]=await json(F[key]);pins(proof[key]).forEach(add);}
 for(const label of ["public_mean","public_interfaces","f32","arg"]){const q=await json(F[label].fixture_derivation);pins(q).forEach(add);}
 add(X.source_collectors.pin);
 const byteSorted=[...pool.keys()].sort().map(p=>pool.get(p));
 check(T.eq(byteSorted,S.files)&&S.complete_input_count===718&&S.files.length===718,"complete reconstructed 718 SOURCE closure");
 check(S.files.filter(p=>p.path.endsWith(".py")).length===S.complete_python_count&&S.complete_python_count===289,"current SOURCE 289 Python declarations");
 const expectedCore={core_runtime:fixtures.core_mean.programs.runtime_candidate,core_qualifier:fixtures.core_mean.programs.qualifier,core_component:fixtures.core_mean.runtime_loading_component};
 check(T.eq(proof.core_program_proof.routes.map(r=>r.role),Object.keys(expectedCore)),"exact three core loading route roles");
 for(const row of proof.core_program_proof.routes)await route("SOURCE/core-program/"+row.role,row,row.before,expectedCore[row.role]);
 const coreOutputs={core_mean_driver:F.core_mean.driver,core_typed_driver:F.core_typed.driver,core_mean_fixture:F.core_mean.fixture,core_typed_fixture:F.core_typed.fixture};
 check(T.eq(proof.core_collector_proof.routes.map(r=>r.role),Object.keys(coreOutputs)),"exact four core collector route roles");
 for(const row of proof.core_collector_proof.routes)await route("SOURCE/core-collector/"+row.role,row,row.before,coreOutputs[row.role]);
 const publicLabels={public_mean:"public_mean",public_interfaces:"public_interfaces",f32_mean100:"f32",arg164:"arg"};
 check(T.eq(proof.public_collector_proof.rows.map(r=>r.role),Object.keys(publicLabels)),"exact four public collector route roles");
 for(const row of proof.public_collector_proof.rows){
  const label=publicLabels[row.role];await route("SOURCE/public-driver/"+label,row,row.before,F[label].driver);
  const q=await json(F[label].fixture_derivation);await route("SOURCE/public-fixture/"+label,q,fixtures[label].owner_immediate_predecessor_numeric_fixture,F[label].fixture);
  const parent=await json(q.before),current=fixtures[label];
  const same=Object.keys(parent).filter(k=>k in current&&T.eq(parent[k],current[k]));
  check(T.eq(same,q.unchanged_original_field_names)&&Object.keys(parent).every(k=>k in current),"complete original unchanged fixture fields "+label);
  for(const key of ["plan","paired_cases","native_only_controls","fixed_reference"])check(T.eq(parent[key],current[key]),"entire original numeric field "+label+"/"+key);
  check(T.eq(parent.programs.suite,current.programs.suite),"entire original numerical suite "+label);
 }
 check(proof.adapter_proof.rows.length===7,"seven complete adapter routes");
 for(const row of proof.adapter_proof.rows){const fixed=F.original_adapters[row.role];check(row.profile===fixed.profile,"exact adapter profile "+row.role);await route("SOURCE/adapter/"+row.role,row,fixed.before,fixed.after);}
 const sc=proof.scalar_api_proof;
 const scalar={before:sc.before.pin,after:sc.after.pin,edits:sc.edits,whole_forward_inverse:sc.whole_forward_inverse};
 check(await read(scalar.before)===sc.before.source&&await read(scalar.after)===sc.after.source,"complete scalar original source strings");
 await route("SOURCE/scalar-api",scalar,scalar.before,F.scalar_api);
 await route("SOURCE/numeric-binding",proof.public_collector_proof.numeric_binding_verifier_route,F.previous_numeric_bindings,F.numeric_bindings);
 check(routeResults.length===24,"all original 24 actual SOURCE routes");
 for(const role of ["readback_derivation","source_layout_derivation","integration_derivation"])for(const row of X[role].value.routes)await route(role+"/"+row.role,row);
 for(const role of ["layout_input_derivation","checkout_derivation","workflow_derivation"])await route(role,X[role].value.route);
 const coordinator=X.coordinator_derivation.value;
 await route("coordinator/original",coordinator.original_route,O.coordinator.pin,X.coordinator.pin);
 await route("coordinator/root-bounded",coordinator.scheduled_root_route,A.scheduler_coordinator.pin,X.coordinator.pin);
 function sameDefs(role,allowed){
  const before=T.custodyRegions(O[role].raw),after=T.custodyRegions(X[role].raw);
  check(T.eq(Object.keys(before),Object.keys(after)),"entire original definition roster "+role);
  const changed=Object.keys(before).filter(k=>before[k]!==after[k]);check(T.eq(changed,allowed),"only approved whole definitions changed "+role);
  for(const name of Object.keys(before))if(!allowed.includes(name))check(before[name]===after[name],"complete definition preserved "+role+"/"+name);
  definitionResults.push({role,complete_count:Object.keys(before).length,changed,unchanged:Object.keys(before).filter(k=>!allowed.includes(k)).map(name=>({name,identity:H.identity(before[name])}))});
 }
 sameDefs("numeric_bindings",[]);
 sameDefs("public_mean_driver",["public_source_inputs"]);sameDefs("public_interfaces_driver",["public_source_inputs"]);
 sameDefs("f32_driver",[]);sameDefs("arg_driver",[]);
 sameDefs("source_collectors",["execute_public_source","main"]);
 const sourceDefs=T.custodyRegions(X.source_collectors.raw),gateDefs=T.custodyRegions(X.scheduled_source.raw);
 const custody=["need","identity","wanted","decode","encode","physical","whole","write","error_record","Inputs","source_module"];
 for(const name of custody)check(sourceDefs[name]===gateDefs[name],"complete original custody copied to new gate "+name);
 for(const role of ["core_join","public_join","reduction_join","unified_join","archive"]){
  const before=T.constant(O[role].raw,"FIXED"),after=T.constant(X[role].raw,"FIXED");
  check(X[role].raw.replace(after.line,before.line)===O[role].raw,"all full source bytes outside exact FIXED unchanged "+role);
 }
 for(const role of ["public_mean_fixture","public_interfaces_fixture","f32_fixture","arg_fixture"]){
  const current=X[role].value,old=O[role].value;
  check(T.eq(current.files.slice(0,old.files.length),old.files)&&current.files.length===old.files.length+8,"entire old fixture prefix plus exact eight "+role);
 }

 const bind=X.scheduled_input.value;
 check(T.eq(bind.program,X.scheduled_source.pin)&&T.eq(bind.source_program,X.source_collectors.pin)&&T.eq(bind.source_input,X.source_input.pin)&&T.eq(bind.coordinator,X.coordinator.pin),"new SOURCE gate exact current endpoints");
 const anchor='\nlaunch="$UNION_SCOPE/collector-launch"\n',oldCoordinator=O.coordinator.raw,newCoordinator=X.coordinator.raw,rootCoordinator=A.scheduler_coordinator.raw,tail=A.scheduler_tail.raw;
 check(oldCoordinator.indexOf(anchor)===oldCoordinator.lastIndexOf(anchor)&&oldCoordinator.indexOf(anchor)>0,"one original complete tail boundary");
 check(oldCoordinator.slice(0,oldCoordinator.indexOf(anchor))===rootCoordinator.slice(0,rootCoordinator.indexOf(anchor)),"root scheduler entire original prefix");
 check(T.eq(H.identity(oldCoordinator.slice(0,oldCoordinator.indexOf(anchor))),coordinator.original_prefix)&&coordinator.exact_original_prefix_bytes===26701,"original 26701 byte function prefix");
 check(newCoordinator.slice(newCoordinator.indexOf(anchor))===tail&&rootCoordinator.slice(rootCoordinator.indexOf(anchor))===tail&&H.identity(tail).bytes===3254,"same full 3254 byte bounded scheduler tail");
 check(coordinator.complete_seven_functions.length===7&&coordinator.max_parallel_collectors===2,"exact seven functions and bounded two");
 for(const row of coordinator.complete_seven_functions){
  check(oldCoordinator.includes(row.before)&&newCoordinator.includes(row.after)&&oldCoordinator.split(row.before).length===2&&newCoordinator.split(row.after).length===2,"one whole original and current collector function "+row.name);
  check(T.eq(H.identity(row.before),row.before_identity)&&T.eq(H.identity(row.after),row.after_identity),"complete collector function identities "+row.name);
  let current=row.before;
  for(const edit of row.replacements){
   const authorized=bind.fixed_pin_bindings.find(p=>T.eq(p.before,edit.pin_before)&&T.eq(p.after,edit.pin_after));
   check(!!authorized&&["path","blob_sha","sha256"].includes(edit.field)&&edit.before===edit.pin_before[edit.field]&&edit.after===edit.pin_after[edit.field],"exact authorized collector pin replacement "+row.name+"/"+edit.field);
   const count=current.split(edit.before).length-1;
   check(count===edit.occurrences&&count>0,"exact complete collector literal occurrences "+row.name+"/"+edit.field);
   current=current.split(edit.before).join(edit.after);
  }
  check(current===row.after,"only fixed pin substitutions in entire collector function "+row.name);
 }
 check(T.eq(coordinator.original_limits,{child_seconds:600,outer_seconds:3600,cleanup_seconds:30,seal_seconds:60,postvalidation_seconds:300,step_minutes:75}),"complete original process limits");
 check(T.eq([coordinator.native_comparisons,coordinator.native_controls,coordinator.empty_Owner_proofs,coordinator.native_processes,coordinator.reference_processes,coordinator.cold_builds],[1320,180,74,14,7,2]),"unchanged seven family numerical populations");
 for(const role of ["core_outer","public_outer","reductions_outer"]){
  const left=O[role].value,right=X[role].value;
  check(T.eq(right.limits,left.limits)&&T.eq(right.limits,{execution_seconds:3600,cleanup_seconds:30,seal_seconds:60}),"same complete outer deadlines "+role);
  check(T.eq(left.original_process,right.original_process)&&T.eq(left.wrapper,right.wrapper)&&T.eq(left.claim_boundary,right.claim_boundary),"whole original supervisor and claim boundary "+role);
 }
 function emitterRoles(raw){const m=raw.match(/^ROLES=json.loads\(r'''([^\n]*)'''\)$/m);check(!!m,"entire original raw-literal role table");return {line:m[0],value:JSON.parse(m[1])};}
 const oldRoles=emitterRoles(O.emitter.raw),newRoles=emitterRoles(X.emitter.raw),emission=X.integration_derivation.value.emission_scope;
 check(X.emitter.raw.replace(newRoles.line,oldRoles.line)===O.emitter.raw,"complete emitter outside role table unchanged");
 check(T.eq(oldRoles.value,emission.original)&&T.eq(newRoles.value,emission.current),"complete original and current emission roles");
 for(const key of ["source","native"]){
  check(newRoles.value[key].length===(key==="source"?35:84)&&emission.additions[key].length===(key==="source"?9:3),"exact additional emission populations "+key);
  const priorSet=new Set(oldRoles.value[key].map(x=>JSON.stringify(x))),newSet=new Set(newRoles.value[key].map(x=>JSON.stringify(x)));
  check(oldRoles.value[key].every(x=>newSet.has(JSON.stringify(x))),"all prior emitter roles retained "+key);
  check(T.eq(newRoles.value[key].filter(x=>!priorSet.has(JSON.stringify(x))),emission.additions[key]),"exact additional original complete roles "+key);
  check(T.eq(newRoles.value[key].filter(x=>priorSet.has(JSON.stringify(x))),oldRoles.value[key]),"all original roles preserve order "+key);
 }
 check(X.emitter.raw.includes("LIMIT=2097152")&&emission.limit_bytes===2097152,"unchanged entire rendered console budget");
 const Q=X.checkout.value,L=X.layout_input.value,oldQ=O.checkout.value,oldL=O.layout_input.value;
 check(T.eq(Q.files.slice(0,oldQ.files.length),oldQ.files)&&oldQ.files.length===1047&&Q.files.length===1115,"all 1047 old checkout files as whole exact prefix");
 check(new Set(Q.files.map(p=>p.path)).size===1115&&Q.file_count===1115&&Q.physical_files_including_inventory===1116,"entire checkout physical population");
 check(Q.files.filter(p=>p.path.endsWith(".py")).length===392&&Q.full_Python_programs_per_checkout===392,"all 392 complete Python paths declared");
 check(Q.files.filter(p=>p.path.endsWith(".sh")).length===6&&Q.full_shell_programs_per_checkout===6,"all six shell paths declared");
 check(T.eq(Q.retained_numeric_scope,oldQ.retained_numeric_scope)&&T.eq(Q.retained_deadlines,oldQ.retained_deadlines)&&T.eq(Q.common_build_fixture,oldQ.common_build_fixture),"unchanged numeric scope deadlines and common build");
 check(T.eq(L.files.slice(0,oldL.files.length),oldL.files)&&oldL.files.length===747&&L.files.length===800,"all 747 old layout files plus current exact dependencies");
 check(L.complete_physical_files===800&&L.complete_python_files===325&&L.files.filter(p=>p.path.endsWith(".py")).length===325,"complete layout population 800 and 325");
 const qMap=new Map(Q.files.map(p=>[p.path,p]));
 for(const pin of [...S.files,...L.files,...A.public_probe_closure.value.all_runtime_source_dependencies,A.public_probe_input.pin]){
  check(T.eq(qMap.get(pin.path),pin),"entire required dependency in current checkout "+pin.path);
 }

 function steps(raw){const matches=[...raw.matchAll(/^      - name: (.+)$/gm)];return matches.map((m,i)=>({name:m[1],raw:raw.slice(m.index,matches[i+1]?.index??raw.length)}));}
 const oldSteps=steps(O.workflow.raw),newSteps=steps(X.workflow.raw),names=newSteps.map(x=>x.name);
 check(oldSteps.length===72&&newSteps.length===75&&new Set(names).size===75,"complete 72 inherited plus three new workflow steps");
 const indexOrder=oldSteps.map(s=>names.indexOf(s.name));
 check(indexOrder.every((n,i)=>n>=0&&(i===0||n>indexOrder[i-1])),"all original workflow steps preserve order");
 const changed=[5,9,20,21,22,24,25,64,65,66,67,68];
 for(const [i,s] of oldSteps.entries())check((s.raw!==newSteps[indexOrder[i]].raw)===changed.includes(i),"exact original step preservation or approved change "+i);
 for(const index of [10,12,13,14,15,16,34,35,52,57])check(oldSteps[index].raw===newSteps[indexOrder[index]].raw,"whole retained36 or common build step unchanged "+index);
 const numericStep=newSteps[indexOrder[64]].raw;
 check(numericStep.includes("timeout-minutes: 75")&&["public_probe_source","bounded_scheduler_source","scheduled_bindings"].every(id=>numericStep.includes("steps."+id+".outcome == 'success'")),"original 75 minute numeric step and all three new mandatory SOURCE gates");
 check(Q.workflow_path===X.workflow.pin.path&&L.workflow_path===X.workflow.pin.path&&X.workflow.raw.startsWith("name: Unified4005 F64 MSE scalar view44 native\n"),"actual workflow exact path and compiler required name");
 for(const role of ["scheduled_source","scheduled_input","source_collectors","source_input","coordinator","checkout"]){
  check(X.workflow.raw.includes(X[role].pin.path)&&X.workflow.raw.includes(X[role].pin.sha256),"current whole executable and argument pin in workflow "+role);
 }
 check(X.workflow.raw.includes("public-source/controls/source-controls-report.json")&&!X.workflow.raw.includes("public-source/controls/source-report.json"),"exact existing public SOURCE report filename");
 function embedded(raw,indent){
  const rows=[];let tag=null,body="",start=0;
  for(const [index,line] of (raw.match(/[^\n]*\n|[^\n]+$/g)||[]).entries()){
   if(tag===null){const m=line.match(/<<'(PY|PROOF_SOURCE)'\s*$/);if(m){tag=m[1];start=index+1;body="";}}
   else if(line.trim()===tag){rows.push({start_line:start,delimiter:tag,identity:H.identity(body)});tag=null;}
   else{const margin=" ".repeat(indent);if(!(line.startsWith(margin)||line.trim()===""))throw Error("whole embedded indentation "+index);body+=line.startsWith(margin)?line.slice(indent):line;}
  }
  if(tag!==null)throw Error("unterminated whole Python heredoc");
  return rows;
 }
 const workflowEmbedded=embedded(X.workflow.raw,10),shellEmbedded=[];
 for(const pin of Q.files.filter(p=>p.path.endsWith(".sh"))){const raw=await read(pin);shellEmbedded.push({pin,embedded:embedded(raw,0)});}
 check(workflowEmbedded.length===21&&Q.workflow_embedded_Python_count===21,"all 21 complete current workflow Python bodies retained");
 check(shellEmbedded.reduce((n,r)=>n+r.embedded.length,0)===10&&Q.shell_embedded_Python_count===10,"all ten complete shell Python bodies retained");
 const inline=raw=>[...raw.matchAll(/\bpython3\.12\b[^\n]*?\s-c\s+'([^']*)'/g)].map(m=>m[1]);
 check(inline(X.workflow.raw).length===2&&T.eq(inline(X.workflow.raw),inline(O.workflow.raw))&&Q.workflow_inline_command_Python_count===2,"both original complete inline Python commands unchanged");
 const closure=X.path_closure.value,rows=[...Q.files,X.checkout.pin,X.workflow.pin],sorted=rows.slice().sort((a,b)=>a.path.localeCompare(b.path,"en"));
 check(T.eq(closure.base,I.source_tree_base)&&closure.files.length===1117&&T.eq(closure.files.map(r=>r.pin),sorted),"whole exact physical checkout and workflow path census");
 let existing=0,fresh=0;
 for(const row of closure.files){
  const entry=await G.readPath(closure.base.tree,row.path);
  if(row.before===null){check(entry===null&&row.scope==="new_current_immutable_payload","new immutable publication path absent "+row.path);fresh++;}
  else{check(entry?.sha===row.pin.blob_sha&&entry.sha===row.before&&entry.type==="blob"&&entry.mode===row.mode&&row.scope==="retained_exact_tree_binding","complete current tree input binding "+row.path);existing++;}
 }
 check(existing===1076&&fresh===41&&T.eq(closure.counts,{files:1117,existing:1076,new:41,trees:306}),"all current physical dependency paths close");
 check(await G.readPath(closure.base.tree,I.namespace.slice(0,-1))===null,"new implementation namespace absent from fixed base");
 const limits={author_actual_CPython:false,author_actual_Bash:false,author_actual_HIA_compiler:false,author_actual_native:false,author_actual_Torch:false,actual_numeric_qualification:false,full_PyTorch_qualification:false,old_failed_native_reclassified:false,old_oversized_aggregates_whole_read:false,all_retained_legacy_bodies_claimed_whole:false,CI_must_read_physical_check_and_compile_every_declared_source_before_native:true};
 return {schema:"heptatorch.native130.complete-hosted-integration-review.v1",status:"PASS_COMPLETE_HOSTED_LITERAL_CLOSURE_PENDING_ACTUAL_SOURCE_AND_NATIVE",input:inputPin,helper:I.helper,source_tree_base:I.source_tree_base,output_count:46,check_count:checks.length,checks,complete_routes:routeResults,complete_route_count:routeResults.length,complete_literal_count:routeResults.reduce((n,r)=>n+r.literal_count,0),complete_definition_preservation:definitionResults,whole_unique_source_inputs:[...whole.values()].map(x=>x.pin),whole_unique_source_input_count:whole.size,whole_unique_source_input_bytes:[...whole.values()].reduce((n,x)=>n+x.pin.bytes,0),workflow_embedded_python:workflowEmbedded,shell_embedded_python:shellEmbedded,workflow_inline_python:inline(X.workflow.raw).map(raw=>({raw,identity:H.identity(raw)})),source_scope:{files:718,Python:289,literal_routes:24,public_files:624,public_Python:246,planned_current_binding_controls:13},checkout_scope:{files:1115,physical_including_inventory:1116,Python:392,shell:6,workflow_embedded_Python:21,shell_embedded_Python:10,inline_Python:2,retained_old_prefix:1047},current_tree_path_counts:{files:1117,existing,fresh},numeric_scope:Q.retained_numeric_scope,deadlines:Q.retained_deadlines,limits};
}
