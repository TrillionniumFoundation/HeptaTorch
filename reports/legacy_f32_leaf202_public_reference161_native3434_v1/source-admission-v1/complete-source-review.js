function reviewPublicReference161SourceChains(input, identity) {
 const checks=[],need=(ok,label,detail=null)=>{if(!ok)throw Error("native161 source chains: "+label);checks.push({label,detail});};
 const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
 const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
 const files=input.complete_files,base=input.complete_baseline,contract=JSON.parse(files["contract.json"]),oldContract=JSON.parse(base["contract.json"]),provenance=JSON.parse(files["source-provenance.json"]);
 need(Object.keys(files).length===25&&Object.keys(contract.local_inputs).length===24,"exact complete25 production roster");
 for(const [name,pin]of Object.entries(contract.local_inputs))need(typeof files[name]==="string"&&same(identity(files[name]),pin),"whole local pin "+name,pin);
 need(same(identity(files["source-provenance.json"]),contract.source_provenance),"whole provenance independently contract-bound");
 need(same(contract.source,{bytes:11274792,sha256:"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"})&&contract.source_functions===3434,"same exact3434 source");
 need(contract.qualification==="HOLD"&&contract.runtime_qualified===false&&contract.full_pytorch_rewrite_complete===false&&contract.candidate_native===null&&contract.actual_native_run===null&&contract.actual_reference_run===null,"no future application execution inherited");
 const originals={};
 function apply(row,target=null){
  let raw=row.complete_original;need(same(identity(raw),row.ledger.original),"whole original source "+row.file,row.ledger.original);
  if(target&&same(identity(raw),target))return raw;
  for(const [i,s]of row.ledger.steps.entries()){
   const positions=[];for(let p=0;(p=raw.indexOf(s.before,p))>=0;p+=s.before.length)positions.push(p);
   need(s.before&&s.before!==s.after&&same(positions,s.positions)&&positions.length===s.count&&same(identity(raw),s.before_identity),"complete literal intervals "+row.file+":"+i);
   const old=raw;raw=raw.split(s.before).join(s.after);
   need(raw.split(s.after).length-1===s.count&&raw.split(s.after).join(s.before)===old&&same(identity(raw),s.after_identity),"whole forward/global inverse "+row.file+":"+i);
   let rev=raw;for(let j=positions.length-1;j>=0;j--){const p=positions[j]+j*(s.after.length-s.before.length);need(rev.slice(p,p+s.after.length)===s.after,"whole coordinate "+row.file+":"+i+":"+j);rev=rev.slice(0,p)+s.before+rev.slice(p+s.after.length);}
   need(rev===old,"whole coordinate restoration "+row.file+":"+i);
   if(target&&same(identity(raw),target))return raw;
  }
  if(target)throw Error("requested full intermediate source not found "+row.file);
  need(raw===files[row.file]&&same(identity(raw),row.ledger.current),"whole final receiving source "+row.file);
  for(const s of [...row.ledger.steps].reverse())raw=raw.split(s.after).join(s.before);
  need(raw===row.complete_original,"complete original restored "+row.file);
 }
 need(provenance.whole_source_derivations.length===12,"all12 complete derivation chains");
 for(const row of provenance.whole_source_derivations){apply(row);originals[row.file]=apply(row,oldContract.local_inputs[row.file]);}
 need(provenance.unchanged_entire_original_files.length===6,"six unchanged whole files");
 for(const row of provenance.unchanged_entire_original_files){
  need(files[row.file]===provenance.complete_original_sources[row.original_file]&&same(identity(files[row.file]),oldContract.local_inputs[row.file]),"whole immutable file "+row.file);
  originals[row.file]=files[row.file];
 }
 for(const name of ["fixtures.json","source-contract.json","source-public-events.json","source-model-origin.json","source-provenance.json","README.md"])
  if(base[name]!==undefined){need(same(identity(base[name]),oldContract.local_inputs[name]),"complete immutable old data "+name);originals[name]=base[name];}
 function definition(raw,name){
  need(/^[A-Za-z_][A-Za-z0-9_]*$/.test(name),"simple complete original Python definition name");
  const rows=[...raw.matchAll(new RegExp("^(?:async )?(?:def|class) "+name+"\\b","gm"))];
  need(rows.length===1,"unique original whole definition "+name);
  const lines=raw.slice(rows[0].index).split("\n");
  need(lines[0].trimEnd().endsWith(":"),"original protected one-line signature fully consumed "+name);
  let end=lines.length;for(let i=1;i<lines.length;i++)if(lines[i]&&!/^\s/.test(lines[i])&&!lines[i].startsWith("#")){end=i;break;}
  while(end>1&&(!lines[end-1].trim()||lines[end-1].startsWith("#")))end--;
  return lines.slice(0,end).join("\n")+"\n";
 }
 const protectedBodies=[];
 for(const row of provenance.protected_original_definitions)for(const name of row.names){
  const old=definition(provenance.complete_original_sources[row.original_file],name),now=definition(files[row.file],name);
  need(old===now,"whole protected original definition "+row.file+":"+name,identity(old));
  protectedBodies.push({file:row.file,name,identity:identity(old)});
 }
 need(definition(originals["observer.py"],"Memory")===definition(files["observer.py"],"Memory"),"entire original Memory class unchanged");
 const capture=definition(files["observer.py"],"capture_bound_public_reference");
 need(capture.includes("binding[45] == 1 and binding[48] == node and binding[49] == d[40]")&&capture.includes("d[25] == encoded and (count > 0 or allow_private)"),"bound reader requires exact private binding and original packed count");
 const inventory={};
 for(const [name,raw]of Object.entries(files))if(name.endsWith(".py")){
  need(/^[\x00-\x7f]*$/.test(raw)&&raw.endsWith("\n"),"complete ASCII Python source EOF "+name);
  const names=[...raw.matchAll(/^(?:async )?(?:def|class) ([A-Za-z_][A-Za-z0-9_]*)\b/gm)].map(x=>x[1]);
  need(new Set(names).size===names.length,"unique complete top-level definition set "+name);inventory[name]=names;
 }
 need(Object.keys(inventory).length===16,"all16 Python modules statically inventoried; not Python execution");
 return {complete_checks:checks,complete_original_files:originals,complete_protected_definitions:protectedBodies,complete_top_level_inventory:inventory};
}

function replayPublicReference161AllGenerators(input, originals, identity) {
 const checks=[],need=(ok,label,detail=null)=>{if(!ok)throw Error("native161 generator replay: "+label);checks.push({label,detail});};
 const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
 const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b)),ev=code=>new Function("return ("+code+");")();
 const files=input.complete_files,base=input.complete_baseline,p=input.complete_programs;
 const data=ev(p.data)(JSON.parse(base["fixtures.json"]),input.complete_extension_plan,JSON.parse(base["source-contract.json"]),input.complete_current_source_inputs,identity);
 need(JSON.stringify(data.source_contract)+"\n"===files["source-contract.json"],"complete92 full-body HIA contract regenerated");
 const sc=data.source_contract;need(sc.functions===3434&&sc.complete_function_order.length===92&&Object.keys(sc.complete_functions).length===92,"whole3434 count and selected92 contract count distinct");
 for(const name of sc.complete_function_order){const row=sc.complete_functions[name];need(row.body.startsWith("fn "+name+"(")&&row.body.endsWith("end\n")&&same(identity(row.body),{bytes:row.bytes,sha256:row.sha256}),"entire selected HIA body "+name,{bytes:row.bytes,sha256:row.sha256});}
 const actual=ev(p.actual_binder)(data,input.complete_actual_report,input.actual_binding_metadata,p.wire_encoder,identity);
 for(const [name,raw]of Object.entries(actual.files))need(raw===files[name],"complete actual-source binding output "+name,identity(raw));
 need(same(actual.actual_source_counts,{public_commands:161,entry_trials:162,complete_states:72,tensor_observations:29,source_refusals:21,additional_lifecycle_steps:39,additional_lifecycle_captures:20}),"exact received SOURCE counts");
 const origin=JSON.parse(actual.files["source-model-origin.json"]),fixture=JSON.parse(actual.files["fixtures.json"]),item=fixture.cases[0],oldItem=JSON.parse(base["fixtures.json"]).cases[0];
 need(same(item.recipe,oldItem.recipe)&&same(item.reference,oldItem.reference),"whole original case inputs operations seeds and exact mathematics unchanged");
 const orig=item.plan.complete_noninitial_event_templates.filter(row=>row.original_profile==="original-active122");
 const strip=row=>{const out={...row};for(const k of ["ordinal","original_profile","source_request","source_response","source_owner_unchanged"])delete out[k];return out;};
 need(orig.length===122&&same(orig.map(strip),oldItem.plan.complete_noninitial_event_templates.map(strip)),"all original122 commands preserve exact order and semantics");
 need(orig.filter(row=>row.expected_status).length===16,"all16 original refusal statuses preserved");
 const extra=item.plan.complete_noninitial_event_templates.filter(row=>row.original_profile==="canonical91-owned141");
 need(extra.length===39&&extra.filter(row=>row.expected_status).length===5&&extra.filter(row=>row.kind==="owned_acquire").length===2,"exact39 normal events withtwo owned andfive closed-token boundaries");
 for(const [ordinal,row]of actual.complete_source_wire_checks.entries())need(row.ordinal===ordinal&&row.whole_request_equal&&row.whole_response_extent_checked,"complete received source frame "+ordinal,{request:row.request,response:row.response,status:row.status});
 const events=JSON.parse(files["source-public-events.json"]),refused=events.complete161_public_source_histories.filter(x=>x.status!=="0");
 need(events.root_publication==="bf3d28bfadfffbaf3b7c84288a8764b940cae50f"&&events.complete161_public_source_histories.length===161,"whole actual source publication bound");
 need(refused.length===21&&refused.every(x=>same(x.before,x.after)),"all21 received refusals preserve complete committed Owner identity");
 const runtime=ev(p.runtime)(originals,identity),observer=ev(p.observer)(originals["observer.py"],identity);
 const cases=ev(p.cases)(originals["cases.py"],input.complete_native_helper,input.complete_source_wire_python,actual.files["fixtures.json"],files["source-contract.json"],input.complete_extension_plan,identity);
 const torch=ev(p.torch)(originals["torch_case.py"],input.complete_Torch_helper,identity);
 const sourceCheck=ev(p.source_check)(originals["check.py"],runtime.complete_files["common.py"],origin,identity);
 const receiving={...runtime.complete_files,...actual.files,"observer.py":observer.complete_current,"cases.py":cases.complete_current,"torch_case.py":torch.complete_current,"check.py":sourceCheck.complete_current,"source-contract.json":files["source-contract.json"]};
 need(Object.keys(receiving).length===22,"complete22 generated runtime/data inputs");
 const merged=ev(p.provenance)(base["source-provenance.json"],receiving,[...runtime.whole_source_derivations,cases,torch,sourceCheck],input.evidence,identity);
 const metadata=ev(p.metadata)(base["contract.json"],base["README.md"],merged,input.evidence,identity);
 for(const [name,raw]of Object.entries(metadata.complete_files))need(raw===files[name],"entire final production regenerated "+name,identity(raw));
 const workflow=ev(p.workflow)(base.workflow,files,identity);
 need(workflow.complete_current===input.complete_workflow,"whole independent21-step workflow regenerated",identity(input.complete_workflow));
 return {complete_checks:checks,complete_profile_derivation_replay:merged.complete_profile_source_inverses,
  complete_source161_wire_checks:actual.complete_source_wire_checks,actual_source_counts:actual.actual_source_counts,
  complete_workflow_derivation:workflow};
}

function reviewPublicReference161RuntimeInterfaces(input, wfd, identity) {
 const checks=[],need=(ok,label,detail=null)=>{if(!ok)throw Error("native161 interfaces: "+label);checks.push({label,detail});};
 const norm=v=>Array.isArray(v)?v.map(norm):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,norm(v[k])])):v;
 const same=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b)),f=input.complete_files,c=JSON.parse(f["contract.json"]),old=JSON.parse(input.complete_baseline["contract.json"]);
 const wf=JSON.parse(input.complete_workflow),ow=JSON.parse(input.complete_baseline.workflow),s=wf.jobs.native.steps;
 need(s.length===21&&wf.jobs.native["timeout-minutes"]===ow.jobs.native["timeout-minutes"]&&wf.concurrency["cancel-in-progress"]===false,"original21 steps budget and no cancellation");
 for(const i of wfd.unchanged_complete_step_indices)need(same(s[i],ow.jobs.native.steps[i]),"whole original source/cold/archive step "+i);
 const ids=s.filter(x=>x.id).map(x=>x.id);need(new Set(ids).size===ids.length&&ids.every(x=>/^[A-Za-z_][A-Za-z0-9_]*$/.test(x)),"unique conventional IDs");
 for(const m of input.complete_workflow.matchAll(/steps\.([A-Za-z_][A-Za-z0-9_]*)\./g))need(ids.includes(m[1]),"existing step reference "+m[1]);
 need(!Object.values(wf.jobs.native.env||{}).some(v=>String(v).includes("runner.temp")),"runner.temp only in step contexts");
 const pins=JSON.parse(s[5].run.match(/^expected = (.+)$/m)[1]);need(Object.keys(pins).length===26,"complete26 receiving pins");
 for(const [name,raw]of Object.entries(f))need(same(pins[c.dedicated_namespace+"/"+name],identity(raw)),"whole receiving pin "+name);
 need(same(pins["tools/current_runtime/current_f32_small_reduce_validation_v1/common.py"],{bytes:9237,sha256:"ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188"}),"original custody common");
 need(s[7].run.includes(JSON.stringify(identity(f["common.py"])))&&s[7].run.includes("900"),"new common and original source900");
 need(s[13].if==="always() && steps.affinity_cold.outcome == 'success' && steps.public_reference161_source.outcome == 'success'","actual cold and source success required");
 need(c.application_workflow_path===".github/workflows/hia-affinity3434-public-reference161-application.yml"&&s[0].with["sparse-checkout"].split("\n").includes(c.application_workflow_path)&&s[0].with["sparse-checkout"].split("\n").includes(c.dedicated_namespace),"new namespace and workflow materialized");
 for(const flag of ["--producer-root","--native-baseline","--upstream","--source","--cold","--private-root","--output"])need(s[13].run.includes(flag),"actual CLI "+flag);
 for(const i of [14,15,16,17,18,19,20])need(s[i].if==="always()","complete failure evidence path "+i);
 for(const k of ["baseline_commit","source","source_functions","qualification","runtime_qualified","full_pytorch_rewrite_complete","candidate_native","actual_native_run","actual_reference_run","native_gate","original69_ABI","reference","supervision_seconds","source_gate_timeout_seconds","archive","original_stage_inputs","producer_inputs"])need(same(c[k],old[k]),"whole unchanged budget/custody "+k);
 need(c.native_gate.units===62&&c.native_gate.cold_builds===2&&c.native_gate.compiler_linker_children===126&&c.native_gate.complete_base_pin_count===215&&c.native_gate.complete_repository_pin_count===29&&c.native_gate.complete_local_pin_count===11,"original62x2/126 and215/29/11");
 need(same(c.planned_population.per_cold,{public_frames:162,public_commands:161,refusals:21,owner_observations:204,tensors:50,wrong_seed57_refusals:1,freed57_refusals:1,stale147_refusals:14,closed202_refusals:5,active202_query_read_frames:12,active_binding_observations:6,additional_publication_commands:39,explicit_owned141_calls:2}),"single-image population");
 need(c.planned_population.public_frames===324&&c.planned_population.whole_owner_reads===408&&c.planned_population.complete_tensor_comparisons===100&&c.planned_population.actual_refusals_if_all_cases_pass===42,"paired native population");
 need(c.planned_population.reference_report_wire_only_events===5&&c.planned_population.semantic_reference_exceptions===2&&c.reference.git_version==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","five binary boundaries andtwo actual exceptions onfixedTorch");
 for(const [name,literal,label]of [
  ["cases.py",'run.memory.capture_bound_public_reference(run.memory.Memory(raw), token, leaf, allow)',"actual bound observer"],
  ["cases.py",'need(bytes(expected) == after, "every actual Owner byte equals the exact original-writer delta: " + label)',"whole real Owner delta comparison"],
  ["cases.py",'expected_bytes_used_only_for_comparison=True',"no Owner injection"],
  ["cases.py",'api["create"](event["constructor_role"], plan["constructor"])',"real constructor"],
  ["cases.py",'api["call"](words, event["label"], event["expected_status"], event.get("readonly", False))',"all extra actual calls"],
  ["cases.py",'held["b"] = new',"actual republished token retained"],
  ["cases.py",'and len(report["republications"]) == 2',"both republications"],
  ["cases.py",'owned_payload_references_acquired=2, owned_payload_references_released=2',"two acquisitions and releases"],
  ["torch_case.py",'torch.autograd.grad(',"actual Engine API"],
  ["torch_case.py",'native_wire_only_events',"binary boundaries separate"],
  ["reference.py",'actual_semantic == 2 and actual_wire == 5',"complete reference populations"],
  ["native.py",'complete_or_partial_publication_lifecycle',"partial native failure retained"],
  ["reference.py",'complete_or_partial_publication_lifecycle',"partial Torch failure retained"],
  ["qualify.py",'and pure["public_frames"] == 324 and pure["complete_owner_observations"] == 408',"full paired frame and Owner qualification"],
  ["qualify.py",'and pure["original_refusals"] == 42',"all actual42 refusals"],
  ["qualify.py",'tensors == 100 and frames == 324 and refusals == 42 and len(states) == 204',"all whole paired observations"],
  ["cold_binding.py",'complete_public_reference161_contract_source',"current HIA contract custody"],
  ["native.py",'normal_source == binding["complete_public_reference161_contract_source"]',"native92 source equality"],
  ["replay.py",'binding["complete_public_reference161_contract_source"]',"same replay92 source"],
  ["check.py",'len(result["complete_frames"]) == 161',"all161 actual source frames"],
  ["check.py",'and result["closed202_refusals"] == 5 and result["total_refusals"] == 21',"all original16 plusnew5 source refusals"]
 ])need(f[name].includes(literal),label);
 need(/retain_graph=False,\s*create_graph=False,\s*allow_unused=False/.test(f["torch_case.py"]),"exact actual same-edge Engine flags");
 need(f["torch_case.py"].includes("Python_reference_count_interpreted_as_HIA_raw200")&&f["torch_case.py"].includes("actual_native_count_or_slot_changes_synthesized"),"Python identity distinct from native counters");
 for(const name of ["native.py","replay.py","reference.py","run.py","cold_binding.py","qualify.py","check.py","stage.py"])need(f[name].includes('COMMON_SHA = "'+identity(f["common.py"]).sha256+'"'),"actual whole common pin "+name);
 need(f["check.py"].includes('value["source_model_evidence"]["whole_report"]')&&f["check.py"].includes('"complete_states":72'),"complete actual SOURCE report and72 states bound");
 need(input.complete_roster.files.length===26,"all26 external blob records");
 for(const row of input.complete_roster.files){const raw=row.path===c.application_workflow_path?input.complete_workflow:f[row.path.slice(c.dedicated_namespace.length+1)];need(typeof raw==="string"&&same(identity(raw),{bytes:row.bytes,sha256:row.sha256})&&row.whole_remote_bytes_equal===true,"complete immutable receipt "+row.path);}
 need(input.complete_roster.total_bytes===Object.values(f).reduce((a,x)=>a+identity(x).bytes,0)+identity(input.complete_workflow).bytes,"whole byte census");
 return {complete_checks:checks,complete_planned_population:c.planned_population,workflow_identity:identity(input.complete_workflow),runtime_qualified:false};
}

function reviewPublicReference161Publication(input, identity) {
 const source=reviewPublicReference161SourceChains(input,identity);
 const regenerated=replayPublicReference161AllGenerators(input,source.complete_original_files,identity);
 const interfaces=reviewPublicReference161RuntimeInterfaces(input,regenerated.complete_workflow_derivation,identity);
 const checks=[...source.complete_checks,...regenerated.complete_checks,...interfaces.complete_checks];
 return {schema:"heptatorch.public-reference161.complete-hosted-publication-source-review.v1",
  status:"PASS_COMPLETE_SOURCE161_NATIVE_PROFILE_AND_INDEPENDENT_WORKFLOW_REVIEW",
  source:JSON.parse(input.complete_files["contract.json"]).source,
  complete_production_files:Object.fromEntries(Object.entries(input.complete_files).map(([k,raw])=>[k,identity(raw)])),
  complete_workflow:identity(input.complete_workflow),complete_checks:checks,check_count:checks.length,
  complete_source_reconstruction:regenerated.complete_profile_derivation_replay,
  complete_original_protected_definitions:source.complete_protected_definitions,
  complete_source161_wire_checks:regenerated.complete_source161_wire_checks,
  actual_source_counts:regenerated.actual_source_counts,
  complete_python_top_level_inventory:source.complete_top_level_inventory,
  actual_native_population_is_still_a_plan:interfaces.complete_planned_population,
  old_workflows_changed:false,HIA_executed:false,Python_executed:false,native_executed:false,Torch_executed:false,
  Python_syntax_and_CodeType_verification_deferred_to_actual_source_gate:true,
  qualification:"HOLD",full_PyTorch_rewrite_qualified:false};
}
