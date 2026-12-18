function reviewNormal99Production(subject, inputs, identity) {
"use strict";
const checks=[],need=(ok,label,evidence={})=>{if(!ok)throw Error("normal99 publication review: "+label);checks.push({label,...evidence});};
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const files=subject.complete_files,contract=JSON.parse(files["contract.json"]),provenance=JSON.parse(files["source-provenance.json"]);
const code=source=>new Function("return ("+source+");")();
const originalCore={};
for(const name of ["fixture.json","public-plan.json","source-contract.json","cases.py","boundary.py","torch_case.py","source-model-origin.json","source-public-events.json"]){
 originalCore[name]=provenance.complete_original_sources["core-draft/"+name]??files[name];
}
const correction=code(subject.complete_generators.core_templates)(originalCore,identity);
const drivers=code(subject.complete_generators.drivers)({old:inputs.old,shared:inputs.shared.complete_files,core:correction.files},identity);
const controls=code(subject.complete_generators.control)({old:inputs.old,drivers},identity);
const sourceCheck=code(subject.complete_generators.source_check)(inputs.old["check.py"],identity(controls.files["common.py"]).sha256,subject.complete_generators.source_check_main,identity);
controls.files["check.py"]=sourceCheck.raw;controls.ledgers["check.py"]=sourceCheck.ledger;
Object.assign(controls.ledgers,correction.ledgers);controls.core_corrections=correction;
const regenerated=code(subject.complete_generators.publication)({result:controls,old:inputs.old,shared:inputs.shared.complete_files,producer:inputs.producer,sourceIndex:inputs.sourceIndex},identity);
need(equal(Object.keys(regenerated.files),Object.keys(files))&&Object.keys(files).length===27,"exact complete 27-file namespace");
for(const [name,raw]of Object.entries(files)){
 need(regenerated.files[name]===raw,"entire receiving source regenerated: "+name,identity(raw));
 const row=subject.complete_roster.files.find(row=>row.path===subject.namespace+"/"+name);
 need(row&&row.bytes===identity(raw).bytes&&row.sha256===identity(raw).sha256,"entire publication blob pin: "+name,{blob:row.blob});
 if(name!=="contract.json")need(equal(contract.local_inputs[name],identity(raw)),"full local dependency pin: "+name);
}
need(equal(regenerated.contract,contract)&&equal(regenerated.provenance,provenance),"whole exact contract and provenance generation");
need(equal(Object.keys(contract.local_inputs).sort(),Object.keys(files).filter(n=>n!=="contract.json").sort()),"closed local source inventory");
need(contract.dedicated_namespace==="tests/legacy_f32_leaf202_catstack99_native3434_v1"
 &&contract.application_workflow_path===".github/workflows/hia-affinity3434-original-applications.yml","exact independent profile paths");
need(contract.native_gate.publication_commit==="7dc9d95d44b0cbf24b24db2b1d40d42a2e878459"
 &&contract.native_gate.existing_images_only===true&&contract.native_gate.compiler_or_linker_reexecution_by_profile===false,"only same actual shared cold images");
need(contract.native_gate.complete_base_pin_count===215&&contract.native_gate.complete_repository_pin_count===29&&contract.native_gate.complete_local_pin_count===11
 &&contract.native_gate.units===62&&contract.native_gate.cold_builds===2&&contract.native_gate.compiler_linker_children===126,"complete unchanged original cold/source input population");
for(const [path,raw]of Object.entries(inputs.producer.complete_files))need(equal(contract.producer_inputs[path],identity(raw)),"full shared producer pin: "+path);
const oldContract=JSON.parse(inputs.old["contract.json"]);
for(const field of ["reference","supervision_seconds","archive","original_stage_inputs","source_gate_timeout_seconds","original69_ABI"])
 need(equal(contract[field],oldContract[field]),"entire original policy unchanged: "+field);
for(const field of ["limits","source_partition_limits"])
 need(equal(contract.native_gate[field==="limits"?"original_limits":field],inputs.producer.contract[field]),"all original hard source/native limits: "+field);
need(contract.candidate_native===null&&contract.actual_native_run===null&&contract.actual_reference_run===null
 &&contract.qualification==="HOLD"&&contract.runtime_qualified===false&&contract.full_pytorch_rewrite_complete===false,"future native/reference identities unset and no qualification transfer");
function top(raw,name){
 const re=new RegExp("^(?:def|class) "+name+"(?:\\(|:)","gm"),matches=[...raw.matchAll(re)];
 need(matches.length===1,"one whole original Python definition: "+name);
 const at=matches[0].index,tail=raw.slice(at+matches[0][0].length);
 const next=/^(?:def |class |if __name__)/m.exec(tail);
 return raw.slice(at,next?at+matches[0][0].length+next.index:raw.length);
}
for(const row of provenance.protected_original_definitions){
 const before=provenance.complete_original_sources[row.original_file];
 for(const name of row.names)need(top(before,name)===top(files[row.file],name),"whole original protected region "+row.file+":"+name);
}
for(const row of provenance.unchanged_entire_original_files)need(files[row.file]===provenance.complete_original_sources[row.original_file],"unchanged complete original implementation "+row.file);
let transactions=0;
for(const row of provenance.whole_source_derivations){
 let current=row.complete_original;
 for(const s of row.ledger.steps){
  need(equal(identity(current),s.before_identity)&&current.split(s.before).length-1===s.count,row.file+" complete before source");
  const original=current;current=current.split(s.before).join(s.after);
  need(equal(identity(current),s.after_identity)&&current.split(s.after).join(s.before)===original,row.file+" full forward/global inverse");
  let inverse=current;
  for(let i=s.positions.length-1;i>=0;i--){const at=s.positions[i]+i*(s.after.length-s.before.length);need(inverse.slice(at,at+s.after.length)===s.after,row.file+" exact inverse position");inverse=inverse.slice(0,at)+s.before+inverse.slice(at+s.after.length);}
  need(inverse===original,row.file+" complete coordinate inverse");transactions++;
 }
 need(current===files[row.file],"whole final derived source: "+row.file);
}
need(provenance.whole_source_derivations.length===13,"all ten original module derivations and three author-template fixes");
need(files["cases.py"].includes('resolve("$" + "{" + name + "}", handles)')
 &&files["torch_case.py"].includes('word.startswith("$" + "{") and word.endswith("}")')
 &&files["boundary.py"].includes('event["words"][1] == "$" + "{" + role + "}"'),"all three corrected complete literal symbolic-role expressions");
for(const [name,bad]of [["cases.py",'resolve(" + name + ", handles)'],["torch_case.py",'word.startswith(") and word.endswith(")'],["boundary.py",'event["words"][1] == " + role + "']])
 need(!files[name].includes(bad),"preserved failed literal removed only from candidate: "+name);
need(files["boundary.py"].includes("gd[29] + 8 <= sw[3]")&&files["boundary.py"].includes('public_count(d[25])')
 &&files["boundary.py"].includes("if index != 5:")&&files["boundary.py"].includes('conservation["Storage_referrers"]')
 &&files["boundary.py"].includes('conservation["Version_referrers"]'),"explicit shared slice bounds and independent all-row reference counts preserved");
need(files["cases.py"].includes('source_growth_trials_sent_as_native_requests=False')
 &&files["cases.py"].includes('expected_Owner_bytes_injected=False')
 &&!files["cases.py"].includes("source-public-events.json"),"source trace used only in preflight, never as native input or Owner");
need(files["native.py"].includes('adapter.boundary = boundary')&&files["replay.py"].includes('replay.boundary = boundary'),"same readonly cases and boundary interface for actual and complete pure replay");
need(files["stage.py"].includes('prefix = "'+subject.namespace+'/"')
 &&files["qualify.py"].includes('"'+subject.namespace+'/reference.py"'),"actual private source and staging path closed");
const fixture=JSON.parse(files["fixture.json"]),plan=JSON.parse(files["public-plan.json"]),origin=JSON.parse(files["source-model-origin.json"]),evidence=JSON.parse(files["source-public-events.json"]);
need(files["fixture.json"]===inputs.sourceInput.complete_fixture_raw&&files["public-plan.json"]===inputs.sourceInput.complete_public_plan_raw,"entire original fixture and all99 public rows unchanged");
need(equal(JSON.parse(files["source-contract.json"]).original49_complete_functions,inputs.sourcePreparation.complete_preparation_input.complete_original_source_functions),"all49 complete original source witnesses unchanged");
for(const [name,row]of Object.entries(JSON.parse(files["source-contract.json"]).original49_complete_functions))
 need(equal(identity(row.body),row.identity)&&row.body.startsWith("fn "+name+"(")&&row.body.endsWith("\nend\n"),"whole named original HIA witness "+name);
need(equal(origin.complete_report_index,inputs.sourceIndex)&&equal(origin.whole_original_report,inputs.sourceIndex.whole),"entire original source report index and whole identity");
const actual=inputs.sourceActual;
need(equal(actual.complete_fixture,fixture)&&equal(actual.complete_original_public_plan,plan)
 &&equal(actual.execution_code_identities,inputs.sourceInput.fixed_code_identities),"actual source case binds all unchanged fixture/plan/executed code bytes");
need(equal(actual.public_source_histories,evidence.complete99_public_source_histories)
 &&equal(actual.all_returned_public_handles,evidence.complete_actual_returned_public_handles),"all original99 actual source histories copied in full");
need(actual.status==="PASS_NORMAL_PUBLIC_CAT_STACK_VARIABLE_PARENT_SOURCE_CASE"
 &&actual.failed_stage===null&&actual.error===null&&actual.remaining_public_reference_roles.length===0,"complete upstream normal source case succeeded, no native/Torch inference");
const bytes=s=>Uint8Array.from(s.match(/../g)||[],x=>parseInt(x,16)),hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");
const put=(b,at,v)=>{v=BigInt(v);for(let j=0;j<8;j++){b[at+j]=Number(v&255n);v>>=8n;}};
const get=(b,at)=>{let v=0n;for(let j=7;j>=0;j--)v=v*256n+BigInt(b[at+j]);return v;};
const handles={},wireChecks=[];
for(let index=0;index<99;index++){
 const event=plan.events[index],history=evidence.complete99_public_source_histories[index];
 const resolve=word=>{const m=/^\$\{([^}]+)\}$/.exec(word);return m?BigInt(handles[m[1]]):BigInt(word);};
 let payload=new Uint8Array();
 if(event.payload.kind==="literal-f32")payload=bytes(event.payload.hex);
 else if(event.payload.kind==="public-handle-list"){payload=new Uint8Array(8+8*event.payload.count);put(payload,0,event.payload.count);event.payload.roles.forEach((name,i)=>put(payload,8+8*i,handles[name]));}
 else need(event.payload.kind==="none","original normal payload form "+index);
 const request=new Uint8Array(96+payload.length);request.set(Array.from("HTORCH03",x=>x.charCodeAt(0)));put(request,8,1);put(request,16,request.length);
 event.words.forEach((word,i)=>put(request,32+8*i,resolve(word)));request.set(payload,96);
 need(event.index===index&&event.label===history.label&&event.expected_status===history.status&&history.status==="0"
 &&hex(request)===history.request_hex&&equal(identity(request),history.request),"entire original99 request "+index);
 const response=bytes(history.response_hex);
 need(String.fromCharCode(...response.slice(0,8))==="HTORSP03"&&get(response,8)===3n&&get(response,16)===1n&&get(response,24)===0n
 &&get(response,32)===BigInt(event.words[0])&&get(response,40)===0n&&response.length===64+Number(get(response,56))
 &&equal(identity(response),history.response),"complete original successful reply and EOF "+index);
 if(event.bind_result){const value=get(response,48);need(value>0n&&(value>>24n&255n)===1n&&!Object.values(handles).includes(String(value)),"actual returned full public token "+index);handles[event.bind_result]=String(value);}
 else need(get(response,48)===resolve(event.expected_value),"complete planned successful value "+index);
 if(event.whole_owner_unchanged)need(equal(history.before,history.after),"whole read-only source endpoints "+index);
 if((event.words[0]==="147"||event.words[0]==="202")&&event.words[2]==="3")
  need(hex(response.slice(64))===event.expected_tensor.logical_hex,"all actual logical read bytes "+index);
 wireChecks.push({index,label:event.label,request:identity(request),response:identity(response)});
}
need(equal(handles,evidence.complete_actual_returned_public_handles),"all10 actual returned source handles");
need(plan.events.filter(x=>x.ordinary_original57).length===2&&plan.events.filter(x=>x.words[0]==="92").length===4
 &&plan.events.filter(x=>x.words[0]==="202"&&["2","3"].includes(x.words[2])).length===24,"all real two backwards, four clears and24 compatibility queries/reads");
need(equal(actual.counts,{public_commands:99,entry_attempts:100,complete_states:29,public_query_read_pairs:32,boundaries:9,returned_public_references:10}),"source entry/capacity census distinct from native public initialization");
const math={};
for(const operation of fixture.operations){
 const seed=fixture.seeds[operation.name].values;
 const expected={a:[seed[0]+seed[4],seed[1]+seed[5]],b:[seed[2],seed[3]]};
 math[operation.name]=expected;
 for(const role of ["a","b"]){
  const raw=new Uint8Array(8),dv=new DataView(raw.buffer);expected[role].forEach((v,i)=>dv.setFloat32(i*4,v,true));
  need(equal(plan.reference.gradients[operation.name][role].values,expected[role])
   &&plan.reference.gradients[operation.name][role].logical_hex===hex(raw),"independent duplicate-parent exact F32 gradient "+operation.name+":"+role);
 }
}
need(contract.planned_population.native_processes===2&&contract.planned_population.public_frames===200
 &&contract.planned_population.whole_owner_reads===200&&contract.planned_population.complete_tensor_comparisons===64
 &&contract.planned_population.per_cold.public_frames===100,"planned actual two-image population from original initializer plus99 events");
return {schema:"heptatorch.catstack99.complete-production-author-source-review.v1",status:"PASS_COMPLETE_SOURCE_PUBLICATION_REPLAY_ONLY",
 complete_checks:checks,check_count:checks.length,complete_source_transactions:transactions,
 complete_original99_wire_checks:wireChecks,complete_independent_exact_F32_gradients:math,
 complete_files:Object.fromEntries(Object.entries(files).map(([name,raw])=>[name,identity(raw)])),
 original_source_model_complete_report_bound:inputs.sourceIndex.whole,
 original_native_process_EOF_custody_and14_fields_preserved:true,original_cold_and_runtime_budgets_preserved:true,
 fixed_input_slot_pool_growth_unchanged:true,source_Owner_injected:false,original99_VM_reexecuted:false,
 Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}