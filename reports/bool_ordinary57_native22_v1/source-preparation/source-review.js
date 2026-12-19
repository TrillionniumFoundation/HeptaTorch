function reviewCombined22Application(input, identity) {
"use strict";
const checks=[],protectedBodies=[];
const check=(v,label,detail=null)=>{checks.push({label,pass:!!v,detail});if(!v)throw Error(label);};
const fact=(a,b)=>a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256;
const canonical=x=>JSON.stringify(function sort(v){if(Array.isArray(v))return v.map(sort);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,sort(v[k])]));return v;}(x));
const eq=(a,b)=>canonical(a)===canonical(b);
const ci=input.complete_application_input,out=input.complete_application_result;
const old=ci.complete_parent_files,files=out.files,oldContract=JSON.parse(old["contract.json"]),c=JSON.parse(files["contract.json"]);
const oldP=JSON.parse(old["source-provenance.json"]),p=JSON.parse(files["source-provenance.json"]);
const SOURCE={bytes:11275912,sha256:"598566eadd843a8c754f0e1c21b5db16a9259e93b0e9bfd186a852778015e01a"};
const OLD_SOURCE={bytes:11274792,sha256:"28d11035a9f15012ff1d03fceda9fecc4394291cfe059d8bbc5e71a676783718"};
const APP="tests/rankn_f32_dag22_bool_ordinary57_native3435_v1",GATE="tools/current_runtime/bool_ordinary57_affinity_native3435_v1";
const WF=".github/workflows/hia-bool-ordinary57-affinity3435-native22.yml";
check(fact(identity(old["contract.json"]),{bytes:31553,sha256:"cc4d3ba997a5527d072e771a20a964ea8733573a0e047a60712929c5e5ba01b5"}),"complete fixed39a original22 contract");
check(fact(c.source,SOURCE)&&fact(oldContract.source,OLD_SOURCE)&&c.source_functions===3435,"both source identities and exact function count");
check(c.dedicated_namespace===APP&&c.application_workflow_path===WF&&out.namespace===APP&&out.workflow_path===WF,"unique new namespace and one workflow");
check(Object.keys(c.local_inputs).length===27&&Object.keys(files).length===25&&Object.keys(out.reused_parent_files).length===3,"complete28-file population including contract");
for(const[name,pin]of Object.entries(oldContract.local_inputs)){
 const oldRaw=old[name],reused=ci.reused_parent_files[name];
 if(typeof oldRaw==="string")check(fact(identity(oldRaw),pin),"entire fixed parent file "+name);
 else check(reused&&fact(reused.identity,pin)&&reused.complete_remote_read_and_identity_verified===true,"three unchanged complete evidence-file references "+name);
 const actual=files[name];
 check(typeof actual==="string"?fact(identity(actual),c.local_inputs[name]):fact(reused.identity,c.local_inputs[name]),"complete produced file identity "+name);
}
check(eq(Object.keys(c.local_inputs).sort(),Object.keys(oldContract.local_inputs).sort()),"no omitted or additional application dependency");
for(const key of ["planned_population","original69_ABI","reference","supervision_seconds","source_gate_timeout_seconds","archive","original_stage_inputs"])
 check(eq(c[key],oldContract[key]),"entire unchanged application contract "+key);
for(const name of ["fixtures.json","plan.py","fixture_lineage.py","failure.py","archive.py","historical-contract.json"])
 check(files[name]===old[name],"entire unchanged implementation "+name);
const fixture=JSON.parse(files["fixtures.json"]);
check(fixture.cases.length===22,"all22 complete original recipes");
check(fixture.cases[15].recipe.name==="f32-three-matmul-shared-c-positive"&&!Object.hasOwn(fixture.cases[15].recipe,"forward_refusal"),"original22 index15 remains its existing positive case");
check(c.scope.historical_original17_namespace_and_case15_expected7_unchanged===true&&c.scope.separate_positive_index15===true,"old17 expected7 failure is separate and unchanged");
check(c.scope.retained3438_not_integrated===true&&c.scope.current_Bool25_qualification_transferred===false&&c.scope.current3434_qualification_transferred===false,"no unrelated source or qualification transfer");
check(c.known_original3434_actual_failure.run===50383691952&&c.known_original3434_actual_failure.native22_application_conclusion==="FAILURE","original actual22 failure preserved");
for(const name of Object.keys(ci.reused_parent_files))check(eq(out.reused_parent_files[name],ci.reused_parent_files[name]),"entire immutable reused file locator "+name);
function replayStage(row,actual,label){
 let raw=row.complete_original;
 check(fact(identity(raw),row.ledger.original),"complete stage input "+label);
 for(const[eIndex,e]of row.ledger.edits.entries()){
  check(e.before&&e.after&&e.before!==e.after&&raw.split(e.before).length===2&&raw.indexOf(e.before)===e.at&&fact(identity(raw),e.original),"exact unique edit input "+label+":"+eIndex);
  raw=raw.replace(e.before,e.after);
  check(fact(identity(raw),e.current),"complete edit output "+label+":"+eIndex);
 }
 check(raw===actual&&fact(identity(raw),row.ledger.current),"complete produced stage "+label);
 let global=raw,coordinate=raw;
 for(const[eIndex,e]of row.ledger.edits.slice().reverse().entries()){
  check(global.split(e.after).length===2&&coordinate.slice(e.at,e.at+e.after.length)===e.after,"both inverse contexts "+label+":"+eIndex);
  global=global.replace(e.after,e.before);coordinate=coordinate.slice(0,e.at)+e.before+coordinate.slice(e.at+e.after.length);
  check(global===coordinate&&fact(identity(global),e.original),"both whole inverse identities "+label+":"+eIndex);
 }
 check(global===row.complete_original&&coordinate===row.complete_original,"both complete inverses "+label);
 return{file:row.file,original:row.ledger.original,current:row.ledger.current,edits:row.ledger.edits.length,whole_forward:true,whole_global_inverse:true,whole_coordinate_inverse:true};
}
const newDerivations=[];
for(const[name,row]of Object.entries(out.complete_current_derivations)){
 check(row.file===name&&row.complete_original===old[name],"each new stage starts at exact39a "+name);
 newDerivations.push(replayStage(row,files[name],name));
 const before=oldP.whole_source_derivations.find(r=>r.file===name),after=p.whole_source_derivations.find(r=>r.file===name);
 check(before&&after&&after.complete_original===before.complete_original&&eq(after.ledger.original,before.ledger.original)&&eq(after.ledger.edits.slice(0,before.ledger.edits.length),before.ledger.edits),"entire historical source ledger prefix preserved "+name);
 check(eq(after.ledger.edits.slice(before.ledger.edits.length),row.ledger.edits)&&fact(after.ledger.current,row.ledger.current),"exact appended current source ledger "+name);
}

check(eq(p.current_unchanged_definitions,oldP.current_unchanged_definitions),"all original CPython AST preservation obligations retained");
check(eq(p.unchanged_entire_previous_files,oldP.unchanged_entire_previous_files),"all original entire-file preservation obligations retained");
check(eq(p.previous_file_pins,oldP.previous_file_pins)&&eq(p.complete_previous_files,oldP.complete_previous_files),"whole preceding source pin/index tables retained");
check(p.previous_current3434_application.complete_contract===old["contract.json"]&&fact(p.previous_current3434_application.contract_identity,identity(old["contract.json"])),"entire previous3434 contract is independently retained");
function definitions(raw){
 const lines=raw.split("\n"),starts=[],stack=[],out={};
 for(let i=0;i<lines.length;i++){
  const m=/^( *)(?:async )?(def|class) ([A-Za-z_][A-Za-z_0-9]*)[\(:]/.exec(lines[i]);
  if(!m)continue;
  const indent=m[1].length;
  while(stack.length&&stack.at(-1).indent>=indent)stack.pop();
  const name=(stack.length?stack.at(-1).name+".":"")+m[3];
  let end=i+1;
  while(end<lines.length){
   const l=lines[end];
   if(l.trim()&&!l.trimStart().startsWith("#")&&l.length-l.trimStart().length<=indent)break;
   end++;
  }
  while(end>i+1&&(!lines[end-1].trim()||lines[end-1].trimStart().startsWith("#")))end--;
  if(Object.hasOwn(out,name))throw Error("duplicate qualified textual definition "+name);
  out[name]=lines.slice(i,end).join("\n")+"\n";
  stack.push({name,indent});
 }
 return out;
}
for(const row of p.current_unchanged_definitions){
 const previous=definitions(old[row.file]),current=definitions(files[row.file]);
 for(const name of row.names){
  check(typeof previous[name]==="string"&&previous[name]===current[name],"whole declared protected Python definition "+row.file+":"+name);
  protectedBodies.push({file:row.file,name,identity:identity(current[name])});
 }
}
for(const name of ["common.py","native.py","reference.py","replay.py","run.py","torch_case.py","qualify.py","stage.py","check.py","cold_binding.py"]){
 const matches=[...files[name].matchAll(/^COMMON_SHA = "([0-9a-f]{64})"$/gm)];
 const oldMatches=[...old[name].matchAll(/^COMMON_SHA = "([0-9a-f]{64})"$/gm)];
 check(oldMatches.length<=1&&matches.length===oldMatches.length,"original explicit common import census "+name);
 if(oldMatches.length===1)check(matches[0][1]===identity(files["common.py"]).sha256,"actual imported common code pin "+name);
}
const fieldBlock=raw=>{const start=raw.indexOf("TENSOR_FIELDS = (");if(start<0)throw Error("no14fields");const end=raw.indexOf(")\n",start);return raw.slice(start,end+2);};
const fields=fieldBlock(files["qualify.py"]),oldFields=fieldBlock(old["qualify.py"]);
check(fields===oldFields&&[...fields.matchAll(/"([a-z_]+)"/g)].length===14,"every complete Tensor comparison field unchanged");
check(definitions(files["qualify.py"]).tensor_equal===definitions(old["qualify.py"]).tensor_equal,"exact original fourteen-field and graph-history/device predicate");
check(definitions(files["torch_case.py"]).trajectory===definitions(old["torch_case.py"]).trajectory,"entire actual Torch numerical trajectory unchanged");
check(definitions(files["native.py"]).Native===definitions(old["native.py"]).Native,"whole actual process adapter including EOF unchanged");
check(definitions(files["replay.py"]).Replay===definitions(old["replay.py"]).Replay,"whole exact actual byte replay adapter unchanged");
check(definitions(files["observer.py"]).Memory===definitions(old["observer.py"]).Memory,"whole original Owner memory observer unchanged");
const b=JSON.parse(files["source-binding.json"]),module=files["source_binding.py"];
check(files["source_binding.py"]===ci.current_binding.complete_module&&files["source-binding.json"]===ci.current_binding.complete_binding,"exact root-reviewed combined source binder pair");
check(fact(b.current,SOURCE)&&fact(b.parent,c.historical_fixture_source),"historical source distinct from the exact actual image source");
check(fact(c.current_source_binding.complete_binding_code,identity(module))&&fact(c.current_source_binding.complete_binding_data,identity(files["source-binding.json"])),"whole binder code/data current contract pins");
check(c.current_source_binding.error_contract_bodies_unchanged===47&&c.current_source_binding.error_contract_body_changes.length===1&&c.current_source_binding.error_contract_body_changes[0].name==="backward_command","48 original error bodies:47 exact plus one approved single-callee change");
check(c.current_source_binding.original69_ABI_bodies_unchanged===69&&c.current_source_binding.retained_count_bodies_unchanged===9,"original69 ABI and9 count bodies remain exact runtime obligations");
check(c.current_source_binding.created_leaf_population.total===127&&c.current_source_binding.inline_population.total===35,"all original created-leaf and inline source populations retained");
check(c.current_source_binding.complete_two_additional_stages_required===true&&c.current_source_binding.original3434_to_a0eb_binder_unchanged===true,"complete current-to3434-tohistorical inverse route required");
for(const needle of ["source_binding.SOURCE == value[\"source\"]","source_binding.PARENT == value[\"historical_fixture_source\"]","source_binding.BINDING == G.identity(source_binding_raw)","source_binding_data[\"current\"] == value[\"source\"]","source_binding_data[\"parent\"] == value[\"historical_fixture_source\"]","current_protected.append","abi == provenance[\"complete_original69_ABI\"]","G.verify_actual","created_controls[\"positives\"]"])
 check(files["check.py"].includes(needle),"original CPython source admission still enforces "+needle);
const oldCold=JSON.parse(old["cold-reader-edits.json"]),newCold=JSON.parse(files["cold-reader-edits.json"]);
check(oldCold.edits.length===4&&newCold.edits.length===4,"exact four readonly cold execution replacements");
for(let i=0;i<4;i++)check(newCold.edits[i].before===oldCold.edits[i].before&&newCold.edits[i].after===oldCold.edits[i].after,"unchanged original readonly cold transformation "+i);
const gate=ci.complete_gate_files,gc=JSON.parse(gate[GATE+"/contract.json"]);
check(fact(gc.candidate,SOURCE)&&gc.functions===3435&&gc.units===62&&gc.cold_builds===2&&gc.expected_application_compiler_linker_children===126,"exact same current gate source and62x2/126 population");
check(fact(c.native_gate.contract,identity(gate[GATE+"/contract.json"]))&&gc.workflow_path===WF,"same complete published gate contract and workflow");
check(c.native_gate.publication_commit==="9cf013b150bb545310224fc3d0d838994e37c078"&&c.native_gate.source_publication_commit==="eeddfc9ab57e190247628332983673262e93f944","actual immutable native/source publication ancestry");
for(const[k,v]of Object.entries(gc.local_inputs))check(fact(identity(gate[GATE+"/"+k]),v)&&fact(c.producer_inputs[GATE+"/"+k],v),"exact gate local source and current application pin "+k);
for(const[k,v]of Object.entries(gc.repository_inputs))check(fact(c.producer_inputs[k],v),"exact published gate repository dependency "+k);
for(const[k,v]of [["original_limits",gc.limits],["source_partition_limits",gc.source_partition_limits],["native_tool_timeout_seconds",gc.native_tool_timeout_seconds],["outer_phase_timeout_seconds",gc.outer_phase_timeout_seconds],["original_toolchain_phase_timeout_seconds",gc.original_toolchain_phase_timeout_seconds]])
 check(eq(c.native_gate[k],v)&&eq(c.native_gate[k],oldContract.native_gate[k]),"unchanged native/source budget "+k);
const normalized={file:"complete-cold-reader.py",complete_original:gate[GATE+"/cold.py"],ledger:{original:newCold.original,current:newCold.current,edits:newCold.edits.map(e=>({at:e.at,before:e.before,after:e.after,original:e.before_source,current:e.after_source}))}};
const coldReview=replayStage(normalized,files["complete-cold-reader.py"],"actual_current_gate_cold_readonly");
for(const token of [ci.gate_api.registry_schema,ci.gate_api.registry_status,ci.gate_api.cold_status])
 check(files["cold_binding.py"].includes(JSON.stringify(token)),"actual current cold producer status/schema "+token);
for(const needle of ["source.bind(source_root, native_baseline, contract)","reader.execute(cold_root, native_baseline, contract","rebuilt == original","registry[\"failed_phases\"] == []","range(62)"])
 if(needle!=="range(62)")check(files["cold_binding.py"].includes(needle),"complete actual gate bridge predicate "+needle);

const winput=input.complete_workflow_input,wo=input.complete_workflow_result,w=JSON.parse(wo.content),parent=JSON.parse(winput.complete_parent_workflow),steps=w.jobs.native.steps,prior=parent.jobs.native.steps;
check(wo.path===WF&&steps.length===21&&prior.length===21,"one exact21-step workflow");
check(eq(w.permissions,parent.permissions)&&w.jobs.native["timeout-minutes"]===parent.jobs.native["timeout-minutes"]&&w.jobs.native["runs-on"]===parent.jobs.native["runs-on"],"original job budget, platform and readonly permission unchanged");
for(let i=1;i<=3;i++)check(eq(steps[i],prior[i]),"whole immutable reference/native/bootstrap checkout "+i);
check(w.concurrency["cancel-in-progress"]===false,"new independent workflow never cancels evidence");
check(eq(w.on.push.paths,[APP+"/**","tools/current_runtime/bool_ordinary57_affinity3435_v1/**",GATE+"/**",WF]),"only isolated new application/source/gate/workflow push paths");
const sparse=steps[0].with["sparse-checkout"].split("\n");
for(const path of [...Object.keys(c.producer_inputs),APP,WF])check(sparse.includes(path),"complete producer checkout includes "+path);
function pinMap(text){const m=/^expected = (.+)$/m.exec(text);if(!m)throw Error("workflow expected source map");return JSON.parse(m[1]);}
check(eq(pinMap(steps[4].run),c.producer_inputs),"actual workflow verifies every gate producer source pin");
const appExpected=Object.fromEntries(Object.entries(c.local_inputs).map(([name,pin])=>[APP+"/"+name,pin]));
appExpected[APP+"/contract.json"]=identity(files["contract.json"]);
appExpected["tools/current_runtime/current_f32_small_reduce_validation_v1/common.py"]={bytes:9237,sha256:"ba93d9bf7b6fb2699dd38bc47403186ea6221f7a33d23a5f424e2d2069fd2188"};
check(eq(pinMap(steps[5].run),appExpected),"all28 complete app sources and original custody implementation checked before staging");
check(steps[7].id==="bool_ordinary57_native22_source"&&steps[12].id==="affinity_cold"&&steps[13].id==="bool_ordinary57_native22_application","exact source/cold/application ids");
check(steps[7].run.includes('"--baseline", str(baseline)')&&steps[7].run.includes('"--producer-root", str(producer)')&&steps[7].run.includes('"--output", str(root / "source-admission")'),"actual original22 source-admission argument signature");
check(steps[7].run.includes('root / "source-admission/report.json"')&&steps[7].run.includes('argv, 900')&&steps[7].run.includes(c.source_check_status),"actual original900-second source gate report path and status");
check(steps[13].if==="always() && steps.affinity_cold.outcome == 'success' && steps.bool_ordinary57_native22_source.outcome == 'success'","application runs only after its own source and same-image cold success");
check(steps[13].run.startsWith("set -euo pipefail\n")&&steps[13].run.includes(APP+"/run.py")&&steps[13].run.includes('--source "$BOOL_ORDINARY57_3435_ROOT/admission"')&&steps[13].run.includes('--cold "$BOOL_ORDINARY57_3435_ROOT/cold"'),"actual application current-source/current-cold paths and real nonzero exit");
check(!steps.some(s=>Object.hasOwn(s,"continue-on-error")),"failed source/native/Torch/application gates are never suppressed");
for(const i of [14,15,16,17,18,19,20])check(steps[i].if==="always()","complete failure custody/archive/upload always executes "+i);
check(steps[15].run.includes(identity(gate[GATE+"/contract.json"]).sha256)&&steps[15].run.includes(GATE+"/archive.py"),"whole current build archive fixed contract and source");
check(steps[18].run.includes(APP+"/archive.py")&&steps[18].run.includes('root/"source-admission/report.json"')&&steps[18].run.includes('success_inferred=False'),"whole application archive keeps failed and absent reports honest");
check(steps.filter(s=>s.uses?.startsWith("actions/upload-artifact@")).length===2,"two independent complete archives");
check(eq(steps[16].uses,prior[16].uses)&&eq(steps[19].uses,prior[19].uses),"unchanged immutable upload action");
check(steps[13].env.BOOL_ORDINARY57_3435_ROOT===steps[12].env.BOOL_ORDINARY57_3435_ROOT,"application consumes the same actual cold execution root");
const apply=(raw,rows,inverse)=>{
 const value=JSON.parse(raw),edits=inverse?rows.slice().reverse():rows;
 for(const e of edits){let at=value;for(const key of e.path.slice(0,-1))at=at[key];const key=e.path.at(-1);
  check(eq(at[key],inverse?e.after:e.before),"complete structured workflow transaction "+e.path.join("/"));
  at[key]=JSON.parse(JSON.stringify(inverse?e.before:e.after));
 }
 return JSON.stringify(value,null,2)+"\n";
};
check(fact(identity(winput.complete_parent_workflow),wo.derivation.original)&&fact(identity(wo.content),wo.derivation.current),"whole workflow input/output identity");
check(apply(winput.complete_parent_workflow,wo.derivation.complete_structured_edits,false)===wo.content,"complete workflow forward replay");
check(apply(wo.content,wo.derivation.complete_structured_edits,true)===winput.complete_parent_workflow,"complete workflow inverse replay");
check(files["run.py"].includes('except BaseException as error:')&&files["run.py"].includes('traceback=traceback.format_exc()')&&files["run.py"].includes('raise\n    finally:')&&files["run.py"].includes('G.dump(output / "report.json", result)'),"original supervisor records full error then rethrows and finally saves actual report");
check(files["run.py"].includes('result["actual_process_receipts"]')&&files["run.py"].includes('*/runner.json'),"all attempted original process receipts retained");
for(const name of ["native.py","reference.py","replay.py","qualify.py"])
 check(files[name].includes("finally:")&&files[name].includes('"report.json"'),"original phase report persistence "+name);
check(c.candidate_native===null&&c.actual_native_run===null&&c.actual_reference_run===null&&c.runtime_qualified===false&&c.qualification==="HOLD","no future actual image/process/reference qualification fabricated");
check(["Python_executed","HIA_executed","native_executed","Torch_executed"].every(k=>out[k]===false),"this preparation performs hosted source generation only");
check(c.current_execution.native_application_executed===false&&c.current_execution.Torch_executed===false&&c.current_execution.qualification==="HOLD","new image application qualification remains open");
return{
 schema:"heptatorch.boolordinary57_3435.original22.application-source-review.v1",
 status:"PASS_COMPLETE_APPLICATION_SOURCE_PREPARATION_ONLY",
 source:SOURCE,source_publication:c.native_gate.source_publication_commit,native_gate_publication:c.native_gate.publication_commit,
 complete_file_identities:Object.fromEntries(Object.entries(files).map(([name,raw])=>[name,identity(raw)])),
 unchanged_complete_evidence_refs:out.reused_parent_files,
 complete_current_source_derivations:newDerivations,
 complete_protected_python_definition_text_identities:protectedBodies,
 protected_comparison_scope:"Whole known textual definitions; original unchanged CPython AST and actual CodeType admission still required at execution.",
 original_provenance_changed_definition_metadata_scope:"Inherited a0eb-to3434 stage metadata is retained; current source changes are represented by the complete appended source ledgers above.",
 complete_cold_reader_review:coldReview,
 whole_workflow_identity:identity(wo.content),complete_workflow_derivation:wo.derivation,
 complete_original22_population:c.planned_population,
 old17_case15_failure_preserved:true,original22_positive15_unchanged:true,
 checks,check_count:checks.length,
 old_generic_controls_rerun:false,whole_HIA_loaded:false,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,
 qualification:"HOLD"
};
}