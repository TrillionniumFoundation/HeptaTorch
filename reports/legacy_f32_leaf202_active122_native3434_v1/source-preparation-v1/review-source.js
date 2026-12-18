function reviewActive122Profile(subject, inputs, identity) {
"use strict";
const checks=[],need=(ok,label,evidence={})=>{if(!ok)throw Error("active122 source review: "+label);checks.push({label,...evidence});};
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),ev=s=>new Function("return ("+s+");")();
const files=subject.complete_files,contract=JSON.parse(files["contract.json"]),provenance=JSON.parse(files["source-provenance.json"]);
const oldFiles=inputs.normal.complete_files,normal={files:oldFiles,contract:JSON.parse(oldFiles["contract.json"])};
const coreFiles=inputs.core.files,core={files:coreFiles,fixture:JSON.parse(coreFiles["fixtures.json"]),sourceContract:JSON.parse(coreFiles["source-contract.json"]),origin:JSON.parse(coreFiles["source-model-origin.json"]),publicEvents:JSON.parse(coreFiles["source-public-events.json"])};
need(Object.keys(files).length===25&&subject.namespace==="tests/legacy_f32_leaf202_active122_native3434_v1","one complete independent25-file profile");
for(const [name,raw]of Object.entries(coreFiles))need(files[name]===raw,"entire previously frozen core preserved "+name,identity(raw));
const cases=ev(inputs.core.complete_case_generator)(inputs.current22Cases,{files:coreFiles,complete_helpers:inputs.core.complete_case_helpers},identity);
const torch=ev(inputs.core.complete_Torch_generator)(inputs.current22Torch,identity);
const drivers=ev(subject.complete_generators.drivers)(oldFiles,{files:coreFiles,cases:cases.source,torch:torch.source},identity);
const check=ev(subject.complete_generators.source_check)(oldFiles["check.py"],drivers.common_hash,identity);
const recreated=ev(subject.complete_generators.assembly)({normal,core,cases,torch,drivers,check,current22Cases:inputs.current22Cases,current22Torch:inputs.current22Torch,locators:subject.complete_original_current22_locators,readme:subject.complete_readme},identity);
need(eq(Object.keys(files),Object.keys(recreated.files)),"whole final25-file census from full generators");
for(const [name,raw]of Object.entries(files)){
 need(recreated.files[name]===raw,"whole final file regenerated "+name,identity(raw));
 if(name!=="contract.json")need(eq(contract.local_inputs[name],identity(raw)),"whole local input pin "+name);
 if(subject.complete_roster){
  const row=subject.complete_roster.files.find(x=>x.path===subject.namespace+"/"+name);
  need(row&&row.bytes===identity(raw).bytes&&row.sha256===identity(raw).sha256,"whole immutable receiving blob pin "+name,{blob:row.blob});
 }
}
need(eq(contract,recreated.contract)&&eq(provenance,recreated.provenance),"complete contract and derivation provenance");
need(eq(Object.keys(contract.local_inputs).sort(),Object.keys(files).filter(x=>x!=="contract.json").sort()),"no missing or extra local input");
need(contract.application_workflow_path===null&&contract.workflow_integration.existing36_step_workflow_changed===false,"new candidate changes no frozen application workflow");
for(const field of ["native_gate","reference","supervision_seconds","source_gate_timeout_seconds","archive","original_stage_inputs","producer_inputs","original69_ABI"])
 need(eq(contract[field],normal.contract[field]),"whole original shared framework unchanged "+field);
need(contract.native_gate.publication_commit==="7dc9d95d44b0cbf24b24db2b1d40d42a2e878459"
 &&contract.native_gate.complete_base_pin_count===215&&contract.native_gate.complete_repository_pin_count===29&&contract.native_gate.complete_local_pin_count===11
 &&contract.native_gate.units===62&&contract.native_gate.cold_builds===2&&contract.native_gate.compiler_linker_children===126
 &&contract.native_gate.compiler_or_linker_reexecution_by_profile===false,"same two existing images, original complete source/native populations and no rebuild");
need(contract.candidate_native===null&&contract.actual_native_run===null&&contract.actual_reference_run===null
 &&contract.qualification==="HOLD"&&contract.runtime_qualified===false&&contract.full_pytorch_rewrite_complete===false,"actual future identities unset, no qualification transferred");
function top(raw,name){
 const re=new RegExp("^(?:def|class) "+name+"(?:\\(|:)","gm"),m=[...raw.matchAll(re)];
 need(m.length===1,"unique complete original definition "+name);
 const at=m[0].index,tail=raw.slice(at+m[0][0].length),next=/^(?:def |class |if __name__)/m.exec(tail);
 return raw.slice(at,next?at+m[0][0].length+next.index:raw.length);
}
let protectedCount=0,transactions=0;
for(const row of provenance.protected_original_definitions)for(const name of row.names){
 need(top(provenance.complete_original_sources[row.original_file],name)===top(files[row.file],name),"entire original protected definition "+row.file+":"+name);protectedCount++;
}
for(const row of provenance.unchanged_entire_original_files)need(files[row.file]===provenance.complete_original_sources[row.original_file],"entire unchanged original file "+row.file);
for(const row of provenance.whole_source_derivations){
 let current=row.complete_original;need(eq(identity(current),row.ledger.original),"whole ledger original "+row.file);
 for(const step of row.ledger.steps){
  const positions=[];let at=0;while((at=current.indexOf(step.before,at))>=0){positions.push(at);at+=step.before.length;}
  need(step.before&&step.after&&step.before!==step.after&&eq(positions,step.positions)&&positions.length===step.count
   &&eq(identity(current),step.before_identity),"exact whole original edit positions "+row.file+":"+step.label);
  const before=current;current=current.split(step.before).join(step.after);
  need(eq(identity(current),step.after_identity)&&current.split(step.after).length-1===step.count
   &&current.split(step.after).join(step.before)===before,"whole forward/global inverse "+row.file+":"+step.label);
  let inverse=current;for(let i=positions.length-1;i>=0;i--){const p=positions[i]+i*(step.after.length-step.before.length);
   need(inverse.slice(p,p+step.after.length)===step.after,"complete inverse coordinate "+row.file+":"+step.label);
   inverse=inverse.slice(0,p)+step.before+inverse.slice(p+step.after.length);
  }
  need(inverse===before,"whole coordinate inverse "+row.file+":"+step.label);transactions++;
 }
 need(current===files[row.file]&&eq(identity(current),row.ledger.current),"whole final derived receiver "+row.file);
 let reverse=current;for(const step of [...row.ledger.steps].reverse())reverse=reverse.split(step.after).join(step.before);
 need(reverse===row.complete_original,"all-stage original restoration "+row.file);
}
need(transactions===121&&provenance.whole_source_derivations.length===11,"all121 complete production source edits across11 changed modules");
const fixture=core.fixture,item=fixture.cases[0],plan=item.plan,events=plan.complete_noninitial_event_templates,histories=core.publicEvents.complete122_public_source_histories;
need(fixture.cases.length===1&&plan.index===0&&eq(item.recipe,inputs.sourceInput.complete_case)&&eq(item.reference,inputs.sourceInput.complete_reference),"complete original source122 case and independent reference");
need(eq(item.recipe,inputs.native22Fixtures.cases[20].recipe)&&eq(item.reference,inputs.native22Fixtures.cases[20].reference),"complete original current22case20 mathematical inputs unchanged");
need(eq(ev(inputs.sourceInput.complete_reverse_reference)(item.recipe),item.reference),"original pure F32 finite reference reexecuted exactly; no HIA/native/Torch");
need(eq(fixture.source,contract.source)&&eq(core.publicEvents.source,contract.source)&&contract.source_functions===3434,"exact current3434 whole source throughout");
need(eq(core.origin.complete_report_index,inputs.sourceIndex)&&eq(core.origin.whole_original_report,inputs.sourceIndex.whole)
 &&eq(core.origin.input_locator,subject.original_source_input)&&core.origin.source_status==="PASS_COMPLETE_FINITE_CURRENT3434_ACTIVE_BINDING_PUBLIC_SOURCE_MODEL","entire original received source ancestry and status");
need(core.origin.actual_complete_counts.public_commands===122&&core.origin.actual_complete_counts.entry_trials===123
 &&core.origin.actual_complete_counts.complete_states===58&&core.origin.actual_complete_counts.tensor_observations===29
 &&core.origin.actual_complete_counts.source_refusals===16,"source122 complete census, not native frame count");
const binding=JSON.parse(files["source-binding.json"]),releaseRows=[...inputs.release.complete_shared_release_functions,...inputs.release.complete_additional_functions];
const expectedBodies={...binding.complete_added_functions,ranknmmad3128_query_lookup:binding.complete_current_gateway};
for(const name of ["u1524_rankn_leaf_command","ranknmmad3128_drop_tensor","finish_command"]){
 const row=releaseRows.find(x=>x.name===name);need(row&&typeof row.body==="string","complete fixed original protocol body "+name);expectedBodies[name]=row.body;
}
need(core.sourceContract.functions===3434&&eq(core.sourceContract.source,contract.source)
 &&eq(Object.keys(expectedBodies),core.sourceContract.complete_function_order),"all14 exact original/new gateway protocol body census");
for(const [name,body]of Object.entries(expectedBodies)){
 const row=core.sourceContract.complete_functions[name];
 need(row.body===body&&eq(identity(body),{bytes:row.bytes,sha256:row.sha256})&&body.startsWith("fn "+name+"(")&&body.endsWith("end\n"),"entire current source contract body "+name);
}
for(const [path,raw]of Object.entries(inputs.support))need(eq(identity(raw),contract.original_stage_inputs[path]),"entire unchanged original transport or CAS "+path);
const protocol=inputs.support["tests/differentiable_view_native_review/protocol.py"];
need(protocol.includes("end = 32 + 64 * len(commands)")&&protocol.includes("while (end + len(data)) % word.alignment: data.append(0)")
 &&protocol.includes("assert count == 0 and len(raw) == 32")&&protocol.includes("assert at == len(raw)"),"original bounded request alignment and complete response EOF rules");
const bytes=s=>{need(typeof s==="string"&&s.length%2===0&&/^[0-9a-f]*$/.test(s),"canonical original hexadecimal bytes");return Uint8Array.from(s.match(/../g)||[],v=>parseInt(v,16));};
const hex=b=>Array.from(b,x=>x.toString(16).padStart(2,"0")).join("");
const put=(b,at,v)=>{v=BigInt(v);need(v>=0n&&v<(1n<<64n),"original unsigned64 word");for(let j=0;j<8;j++){b[at+j]=Number(v&255n);v>>=8n;}};
const get=(b,at)=>{need(at>=0&&at+8<=b.length,"complete original unsigned64 read");let v=0n;for(let j=7;j>=0;j--)v=v*256n+BigInt(b[at+j]);return v;};
const handles={},wireChecks=[];let refusals=0,sourceAttempts=0;
need(events.length===histories.length&&events.length===122,"all122 original wire events");
for(let i=0;i<122;i++){
 const event=events[i],h=histories[i],resolve=s=>{const m=/^\$\{([^}]+)\}$/.exec(s);need(!m||Object.hasOwn(handles,m[1]),"full dynamic source handle established before use "+i);return m?BigInt(handles[m[1]]):BigInt(s);};
 let words=[],payload=[];
 if(event.constructor_role){
  const role=event.constructor_role,row=item.recipe.inputs[role]??(role==="seed"?item.recipe.seed:item.recipe.wrong_seed);
  const gs=[row.dtype,row.shape.length,row.offset,row.storage_elements,...row.shape,...row.strides];
  const geometry=new Uint8Array(8*gs.length);gs.forEach((v,j)=>put(geometry,8*j,v));
  const physical=bytes(row.physical_hex);
  words=[147n,1n,1n,96n,BigInt(geometry.length),BigInt(96+geometry.length),BigInt(physical.length),0n];
  payload=[...geometry,...physical];need((96+geometry.length)%8===0,"original independently aligned physical constructor payload "+i);
 }else words=event.complete_words.map(resolve);
 need(words.length===8,"all eight complete command words "+i);
 const request=new Uint8Array(96+payload.length);request.set(Array.from("HTORCH03",x=>x.charCodeAt(0)));put(request,8,1);put(request,16,request.length);
 words.forEach((v,j)=>put(request,32+8*j,v));request.set(payload,96);
 let label=event.label;for(const [role,handle]of Object.entries(handles))label=label.split("${"+role+"}").join(handle);
 need(event.ordinal===i&&label===h.label&&words[0]===BigInt(event.opcode)&&event.expected_status===Number(h.status)
  &&request.length<=1048576&&hex(request)===h.request_hex&&eq(identity(request),h.request)
  &&eq(h.request_words,[words.map(String)]),"full exact original122 request/order/status "+i);
 const response=bytes(h.response_hex);need(equalMagic(response,"HTORSP03")&&get(response,8)===3n&&eq(identity(response),h.response),"whole original response identity/header "+i);
 const status=Number(get(response,24));need(status===event.expected_status,"exact original error code "+i);
 if(status){
  need(response.length===32&&get(response,16)===0n&&eq(h.before,h.after),"complete original refused response/Owner atomicity "+i);refusals++;
 }else{
  need(get(response,16)===1n&&response.length>=64&&get(response,32)===words[0]&&get(response,40)===0n
   &&64+Number(get(response,56))===response.length&&String(get(response,48))===h.value,"entire successful response and exact EOF "+i);
  if(event.bind_result){const token=String(get(response,48));need(!Object.hasOwn(handles,event.bind_result)&&!Object.values(handles).includes(token)
    &&BigInt(token)>0n&&(BigInt(token)>>24n&255n)===1n,"original distinct full public handle "+i);handles[event.bind_result]=token;}
  else need(get(response,48)===resolve(event.expected_value),"exact original expected reply value "+i);
 }
 if(event.source_owner_unchanged)need(eq(h.before,h.after),"whole readonly original source endpoints "+i);
 sourceAttempts+=h.attempts.length;
 wireChecks.push({ordinal:i,label:h.label,opcode:event.opcode,status,request:identity(request),response:identity(response)});
}
function equalMagic(raw,s){return raw.length>=8&&String.fromCharCode(...raw.slice(0,8))===s;}
need(eq(handles,core.publicEvents.complete_actual_role_handles)&&Object.keys(handles).length===14,"all14 dynamic role handles, no repeated public acquire");
need(refusals===16&&sourceAttempts===123,"all16 original refusals and123 internal source entries");
const negative=events.filter(x=>x.expected_status!==0);
need(negative.filter(x=>x.opcode===57&&x.expected_status===2).length===1
 &&negative.filter(x=>x.opcode===57&&x.expected_status===10).length===1
 &&negative.filter(x=>x.opcode===147&&x.expected_status===1).length===14
 &&negative.every(x=>x.opcode!==202),"all original16 error boundaries remain outside202-specific rejection scope");
const active=events.filter(x=>/^(?:first|second)-active-binding:/.test(x.label));
need(active.length===12&&active.every(x=>x.opcode===202&&x.expected_status===0&&["2","3"].includes(x.complete_words[2])),"six successful active-binding query/read pairs only");
for(const cycle of ["first","second"]){
 const selected=active.filter(x=>x.label.startsWith(cycle+"-")),backward=events.find(x=>x.label===(cycle==="first"?"backward-first-retained":"backward-second-freeing")),getter=events.find(x=>x.label===cycle+"-get-gradient:a");
 need(selected.length===6&&selected[0].ordinal===backward.ordinal+1&&selected[5].ordinal+1===getter.ordinal,"all active reads after57 and before91/92 "+cycle);
 for(const role of ["a","b","c"])for(const op of ["query","read"])need(selected.some(x=>x.label===cycle+"-active-binding:"+role+":"+op),"complete original active role "+cycle+":"+role+":"+op);
}
need(plan.public_frames===123&&plan.public_commands===122&&plan.refusals===16&&plan.owner_observations===155&&plan.tensors===29
 &&plan.complete_tensor_observation_labels.length===29,"native per-image population from original initializer plus preserved source commands");
need(contract.planned_population.public_frames===246&&contract.planned_population.public_commands===244
 &&contract.planned_population.actual_refusals_if_all_cases_pass===32&&contract.planned_population.whole_owner_reads===310
 &&contract.planned_population.complete_tensor_comparisons===58,"complete dual-image planned census");
const sourceSignals=[
 ["cases.py",'event = item["plan"]["complete_noninitial_event_templates"][len(phases)]'],
 ["cases.py",'request == planned_request and command[0] == words[0]'],
 ["cases.py",'need(current == before and not replies'],
 ["cases.py",'need(current["bytes"] == before["bytes"]'],
 ["cases.py",'binding[45] == "1" and int(binding[48]) > 0 and int(binding[49]) > 0'],
 ["cases.py",'source_growth_trials_sent_as_native_requests=False'],
 ["cases.py",'expected_Owner_bytes_injected=False'],
 ["cases.py",'result["202_specific_refusal_coverage"] = False'],
 ["cases.py",'result["same_object_multiple_public_acquire_coverage"] = False'],
 ["reference.py",'actual_semantic == 2 and actual_wire == 0'],
 ["native.py",'sum(row["frames"] for row in result["cases"]) == 246'],
 ["native.py",'sum(row["owner_observations"] for row in result["cases"]) == 310'],
 ["native.py",'sum(row["rollback_frames"] for row in result["cases"]) == 32'],
 ["qualify.py",'tensors == 58 and frames == 246 and refusals == 32 and len(states) == 155'],
 ["qualify.py",'G.need(left == right'],
 ["replay.py",'observed = cases.execute(replay, item)'],
 ["native.py",'trajectory = cases.execute(adapter, item)'],
 ["cold_binding.py",'normal_source = cases.validate_source(core, normal_contract)']
];
for(const [name,s]of sourceSignals)need(files[name].includes(s),"actual source interface/strict predicate "+name+":"+s);
for(const name of ["native.py","replay.py"])need(!files[name].includes('G.local("boundary.py")')&&!files[name].includes(".boundary ="),"unrelated variable-parent99 observer removed "+name);
for(const name of Object.keys(files).filter(n=>n.endsWith(".py"))){
 const raw=files[name],m=/^COMMON_SHA = "([0-9a-f]{64})"$/m.exec(raw);
 if(m)need(m[1]===identity(files["common.py"]).sha256,"whole exact common pin "+name);
 need(!raw.includes('resolve(" + name + ", handles)')&&!raw.includes('word.startswith(") and word.endswith(")'),"no historical literal-template defect "+name);
 need(/^[\x00-\x7f]*$/.test(raw)&&!raw.includes("\r")&&!raw.includes("\t")&&raw.endsWith("\n"),"complete ASCII Python source ending "+name);
}
need(files["stage.py"].includes('prefix = "'+subject.namespace+'/"')&&files["qualify.py"].includes('"'+subject.namespace+'/reference.py"'),"staging and pinned private reference namespace match");
for(const status of [contract.source_check_status,contract.actual_success_status,contract.bounded_qualification_status])
 need(Object.values(files).filter(s=>s.includes(status)).length>=2,"complete declared status interface "+status);
need(files["check.py"].includes('compile(raw, str(HERE / name), "exec", dont_inherit=True, optimize=0)')
 &&files["check.py"].includes("G.verify_actual(module, HERE / name, pin)")
 &&files["check.py"].includes("replay_profile_derivation(row")
 &&files["check.py"].includes("result = cases.source_wire_conformance(wire, evidence, item)")
 &&files["check.py"].includes("len(abi) == 69"),"future actual CPython source admission retains fullcode/wholeinverse/wire/ABI gates");
need(top(files["qualify.py"],"tensor_equal")===top(oldFiles["qualify.py"],"tensor_equal")
 &&files["qualify.py"].includes('TENSOR_FIELDS = ("dtype", "element_size", "shape", "strides", "numel", "storage_bytes",'),"whole original14-field comparator preserved");
need(contract.scope.specific202_rejection_covered===false&&contract.scope.same_object_multiple_public_acquire_covered===false,"precise open coverage boundaries");
return {schema:"heptatorch.legacy202-active122.complete-production-source-review.v1",status:"PASS_COMPLETE_SOURCE_GENERATION_AND_INTERFACE_REVIEW_ONLY",
 check_count:checks.length,complete_checks:checks,whole_source_transactions:transactions,protected_original_definitions:protectedCount,
 complete122_original_wire_checks:wireChecks,complete_expected_population:contract.planned_population,
 complete_original_pure_mathematical_reference:item.reference,
 complete_files:Object.fromEntries(Object.entries(files).map(([name,raw])=>[name,identity(raw)])),
 complete_source_report_identity:inputs.sourceIndex.whole,
 original_Source_model_reexecuted:false,source_model_owners_redecoded_here:false,
 CPython_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,compiler_executed:false,qualification:"HOLD"};
}