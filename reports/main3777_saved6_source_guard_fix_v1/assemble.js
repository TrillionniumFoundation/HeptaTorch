function assembleMain3777Saved6SourceGuardFix(input,U){
"use strict";
const checks=[],need=(v,l)=>{checks.push({check:l,passed:!!v});if(!v)throw Error("main3777 Saved6 source guard: "+l);},id=s=>U.identity(s);
function canonical(v){if(v===null||typeof v!=="object")return JSON.stringify(v);if(Array.isArray(v))return"["+v.map(canonical).join(",")+"]";return"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";}
const same=(a,b)=>canonical(a)===canonical(b),clone=v=>JSON.parse(JSON.stringify(v)),pretty=v=>JSON.stringify(v,null,2)+"\n";
need(same(id(input.complete_fixed_inputs_raw),{bytes:11155,sha256:"b4e86756979d765dddc96488b119788df95e90eb7209468779af96a9a020b972"}),"entire fixed actual-head input map");
const F=JSON.parse(input.complete_fixed_inputs_raw),C=input.complete_current_files,O=input.complete_original_files,official=input.complete_official;
need(F.schema==="heptatorch.main3777.saved6-stale-source-guard.fixed-inputs.v1"&&F.actual_head==="aa017bbcc4f50a214055da59a7fd0f4043ecb6c2","exact failed matrix head");
for(const [table,pins]of [[C,F.whole_current_files],[O,F.whole_original_files],[official,F.whole_official]]){
 need(same(Object.keys(table).sort(),Object.keys(pins).sort()),"entire fixed input group census");
 for(const [name,p]of Object.entries(pins))need(typeof table[name]==="string"&&same(id(table[name]),{bytes:p.bytes,sha256:p.sha256}),"whole input "+name+" "+p.blob);
}
need(same(id(input.complete_workflow),{bytes:F.whole_workflow.bytes,sha256:F.whole_workflow.sha256}),"whole actual failed workflow");
const run=JSON.parse(official.run),jobs=JSON.parse(official.jobs),artifacts=JSON.parse(official.artifacts);
need(run.id===F.actual_run_id&&run.head_sha===F.actual_head&&run.run_attempt===1&&run.status==="completed"&&run.conclusion==="failure","actual original run failure unchanged");
const job=jobs.jobs.find(x=>x.id===F.actual_job_id);
need(job&&job.run_id===F.actual_run_id&&job.status==="completed"&&job.conclusion==="failure","actual exact failed job");
const failed=job.steps.filter(x=>x.conclusion==="failure");
need(failed.length===1&&failed[0].name==="Run all saved6_22 original native and fixed Torch trajectories on the same current3777 pair","only actual Saved6 application workflow step failed");
const failureText="AssertionError: actual exact Bool+ordinary57 3435 native source binding",logAt=official.log.indexOf(failureText);
need(logAt>=0&&official.log.indexOf(failureText,logAt+1)<0,"entire original log contains the exact sole comparator exception");
const contract=JSON.parse(C["contract.json"]),oldContract=JSON.parse(O["contract.json"]),provenance=JSON.parse(C["source-provenance.json"]),binding=JSON.parse(C["source-binding.json"]);
need(pretty(contract)===C["contract.json"]&&pretty(provenance)===C["source-provenance.json"],"original whole JSON serialization reproduced before edits");
need(contract.profile_name==="saved6_22"&&contract.namespace===F.current_application_namespace&&same(contract.source,F.current_source)&&same(contract.fixture_origin_source,F.historical_fixture_source),"exact current execution and historical fixture source stay distinct");
need(same(contract.required_runtime_identity,{bytes:13737984,sha256:"8492f4f85a287332f01fa81be95cf321a75894a6e1b0df86413668edde80e0cd"})&&same(contract.required_Owner,{bytes:26483,sha256:"09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19"}),"same actual required current3777 image and complete Owner");
need(provenance.complete_original_contract===O["contract.json"]&&same(oldContract.source,F.historical_fixture_source),"whole immutable original Saved6 contract remains exact");
need(C["torch_case.py"]===O["torch_case.py"],"actual faulty current adapter was the entire unchanged original adapter");
for(const [name,raw]of Object.entries(C))if(name!=="contract.json")need(same(id(raw),contract.local_inputs[name]),"actual whole current local pin "+name);
need(same(provenance.source,contract.source)&&same(binding.source,contract.source)&&same(binding.Owner,contract.required_Owner),"complete provenance and source bridge target current execution");
need(same(contract.current_source_binding.source,contract.source)&&same(contract.current_source_binding.Owner,contract.required_Owner)&&same(contract.current_source_binding.module,id(C["source_binding.py"]))&&same(contract.current_source_binding.input,id(C["source-binding.json"])),"whole current source bridge identity remains pinned");
need(same(contract.current_execution.exact_source,contract.source)&&same(contract.shared_cold_execution.actual_combined_source,contract.source),"all operative contract current-source fields agree");
function occurrences(raw,text){const out=[];let at=0;while((at=raw.indexOf(text,at))>=0){out.push(at);at+=text.length;}return out;}
function edit(raw,before,after,label){
 need(before&&after&&before!==after&&id(raw).bytes===raw.length,"nonempty exact ASCII edit "+label);
 const positions=occurrences(raw,before);need(positions.length===1,"one complete original edit context "+label);
 const current=raw.slice(0,positions[0])+after+raw.slice(positions[0]+before.length),targets=occurrences(current,after);
 need(targets.length===1,"one complete new edit context "+label);
 need(current.replace(after,before)===raw,"complete global inverse "+label);
 const reverse=current.slice(0,targets[0])+before+current.slice(targets[0]+after.length);
 need(reverse===raw,"complete coordinate inverse "+label);
 return{raw:current,edit:{before,after,count:1,source_offsets:positions,target_offsets:targets,original:id(raw),current:id(current)},label};
}
function wholeDelta(before,after,label){
 need(before!==after&&id(before).bytes===before.length&&id(after).bytes===after.length,"whole ASCII text changed "+label);
 let start=0;while(start<before.length&&start<after.length&&before[start]===after[start])start++;
 let tail=0;while(tail<before.length-start&&tail<after.length-start&&before[before.length-1-tail]===after[after.length-1-tail])tail++;
 if(start>0)start--;
 const endBefore=before.length-tail,endAfter=after.length-tail;
 const made=edit(before,before.slice(start,endBefore),after.slice(start,endAfter),label);
 need(made.raw===after,"entire intended new text "+label);return made.edit;
}
const beforeGuard='    need(actual_native["source"] == {"bytes": 11342766, "sha256": "79ff500283b3ef68021f6a0b2839f809e7c875a5efcae0fd4f4cc8cc286f6932"},\n         "actual exact Bool+ordinary57 3435 native source binding")';
const afterGuard='    need(actual_native["source"] == {"bytes": 12194906, "sha256": "038670f5dc55eb0e623c5c1b34f85ad7cb396b740d2927ddd9bce5388c828d42"},\n         "actual exact main3777 native source binding")';
const adapter=edit(C["torch_case.py"],beforeGuard,afterGuard,"complete actual source tuple and precise current label");
function definitions(raw){const ms=[...raw.matchAll(/^(?:async )?def ([A-Za-z_][A-Za-z0-9_]*)\(/gm)],out={};for(let i=0;i<ms.length;i++){need(!Object.hasOwn(out,ms[i][1]),"unique fixed adapter definition");out[ms[i][1]]=raw.slice(ms[i].index,i+1<ms.length?ms[i+1].index:raw.length);}return out;}
const oldDefs=definitions(O["torch_case.py"]),newDefs=definitions(adapter.raw);
need(same(Object.keys(oldDefs),["need","trajectory","compare_trajectory"])&&same(Object.keys(oldDefs),Object.keys(newDefs)),"all original adapter definitions");
need(oldDefs.need===newDefs.need&&oldDefs.trajectory===newDefs.trajectory,"whole original need and actual Torch trajectory retained");
need(newDefs.compare_trajectory.replace(afterGuard,beforeGuard)===oldDefs.compare_trajectory,"complete comparator restored exactly by the one source guard inverse");
const originalTail='    left, right = actual_native["observations"], actual_reference["observations"]';
const tailAt=oldDefs.compare_trajectory.indexOf(originalTail),newTailAt=newDefs.compare_trajectory.indexOf(originalTail);
need(tailAt>=0&&newTailAt>=0&&oldDefs.compare_trajectory.slice(tailAt)===newDefs.compare_trajectory.slice(newTailAt),"entire original tensor / exception / prefix / atomicity comparison tail byte-identical");
need(oldDefs.compare_trajectory.includes('original_tensor_equal(native_row["comparison"], reference_row["tensor"])')&&oldDefs.compare_trajectory.includes('original_tensor_equal(native_value, reference_value)')&&oldDefs.compare_trajectory.includes('"all27 original unselected Torch negatives retain the original null-binding assertion"'),"all original complete fourteen-field and twenty-nine-negative predicates remain");
const p=clone(provenance),parent=p.complete_unchanged_files["torch_case.py"];
need(parent&&parent.path===F.original_application_namespace+"/torch_case.py"&&same(parent.identity,id(O["torch_case.py"]))&&same(parent,p.complete_definition_parents["torch_case.py"]),"whole exact original adapter derivation parent");
need(!Object.hasOwn(p.complete_file_derivations,"torch_case.py")&&same(p.complete_unchanged_definitions["torch_case.py"],["need","trajectory","compare_trajectory"]),"preserve and explicitly correct old unchanged claims");
delete p.complete_unchanged_files["torch_case.py"];
p.complete_file_derivations["torch_case.py"]={parent,edits:[adapter.edit]};
p.complete_unchanged_definitions["torch_case.py"]=["need","trajectory"];
const newProvenance=pretty(p),provEdit=wholeDelta(C["source-provenance.json"],newProvenance,"exact complete source provenance update");
const reverseP=clone(p);delete reverseP.complete_file_derivations["torch_case.py"];reverseP.complete_unchanged_files["torch_case.py"]=parent;reverseP.complete_unchanged_definitions["torch_case.py"]=["need","trajectory","compare_trajectory"];
need(same(reverseP,provenance),"only the three exact provenance paths changed");
need(p.complete_original_contract===provenance.complete_original_contract&&same(p.complete_definition_parents,provenance.complete_definition_parents)&&same(p.complete_authored_files,provenance.complete_authored_files)&&same(p.complete_loadable_modules,provenance.complete_loadable_modules),"whole historical contract, definition parents, authored source and actual load census unchanged");
const c=clone(contract);c.local_inputs["torch_case.py"]=id(adapter.raw);c.local_inputs["source-provenance.json"]=id(newProvenance);c.source_provenance=id(newProvenance);
const newContract=pretty(c),contractEdit=wholeDelta(C["contract.json"],newContract,"only adapter and provenance contract pins");
const reverseC=clone(c);reverseC.local_inputs["torch_case.py"]=contract.local_inputs["torch_case.py"];reverseC.local_inputs["source-provenance.json"]=contract.local_inputs["source-provenance.json"];reverseC.source_provenance=contract.source_provenance;
need(same(reverseC,contract),"no other contract field changed");
for(const field of ["source","source_functions","baseline_commit","required_Owner","required_runtime_identity","reference","supervision_seconds","source_gate_timeout_seconds","archive","planned_population","scope","original_stage_inputs","producer_inputs","historical_inputs","historical_application","current_execution","shared_cold_execution","current_source_binding","current3777_actual_gate_qualification","historical_scope_metadata"])need(same(c[field],contract[field]),"entire original contract boundary retained "+field);
for(const name of Object.keys(c.local_inputs))if(!["torch_case.py","source-provenance.json"].includes(name))need(same(c.local_inputs[name],contract.local_inputs[name]),"all other local immutable pins unchanged "+name);
const categories=["complete_file_derivations","complete_unchanged_files","complete_authored_files"],all=categories.flatMap(k=>Object.keys(p[k]));
need(new Set(all).size===all.length&&same([...all].sort(),Object.keys(c.local_inputs).filter(x=>x!=="source-provenance.json").sort()),"complete source origin coverage without overlap or omission");
need(Object.keys(p.complete_file_derivations).length===12&&Object.keys(p.complete_unchanged_files).length===8&&Object.keys(p.complete_authored_files).length===5,"current exact twelve/eight/five source-origin populations");
function jsonObjectAt(raw,start){need(raw[start]==="{","exact literal JSON dictionary begins");let depth=0,inString=false,escaped=false;for(let at=start;at<raw.length;at++){const ch=raw[at];if(inString){if(escaped)escaped=false;else if(ch==="\\")escaped=true;else if(ch==='"')inString=false;continue;}if(ch==='"'){inString=true;continue;}if(ch==="{")depth++;else if(ch==="}"&&--depth===0){const text=raw.slice(start,at+1);return{start,end:at+1,raw:text,value:JSON.parse(text)};}}throw Error("incomplete fixed JSON dictionary");}
const wf0=input.complete_workflow,marker="          pins = ",where=occurrences(wf0,marker);
need(where.length===1,"one complete original workflow pins literal");
const wfPins=jsonObjectAt(wf0,where[0]+marker.length);
need(Object.keys(wfPins.value).length===467,"all original467 whole workflow source pins");
const newFiles={"torch_case.py":adapter.raw,"source-provenance.json":newProvenance,"contract.json":newContract},wfEdits=[];let workflow=wf0;
for(const [name,value]of Object.entries(newFiles)){
 const path=F.current_application_namespace+"/"+name,oldPin=wfPins.value[path],newPin=id(value);
 need(same(oldPin,id(C[name])),"actual workflow whole old pin "+name);
 const key=JSON.stringify(path)+": ",positions=occurrences(workflow,key);need(positions.length===1,"unique scoped current workflow source path "+name);
 const entry=jsonObjectAt(workflow,positions[0]+key.length);need(same(entry.value,oldPin),"exact complete original workflow row");
 const before=workflow.slice(positions[0],entry.end),after=before.replace('"bytes": '+oldPin.bytes,'"bytes": '+newPin.bytes).replace('"sha256": "'+oldPin.sha256+'"','"sha256": "'+newPin.sha256+'"');
 const change=edit(workflow,before,after,"workflow current namespace pin "+name);workflow=change.raw;wfEdits.push(change.edit);
}
const wfNow=jsonObjectAt(workflow,workflow.indexOf(marker)+marker.length).value;
need(same(Object.keys(wfPins.value),Object.keys(wfNow)),"entire original workflow source inventory names and order unchanged");
for(const [path,pin]of Object.entries(wfPins.value)){const name=path.startsWith(F.current_application_namespace+"/")?path.slice(F.current_application_namespace.length+1):null;need(same(wfNow[path],name&&Object.hasOwn(newFiles,name)?id(newFiles[name]):pin),"every full workflow pin "+path);}
const stepsBefore=wf0.split("\n      -\n"),stepsAfter=workflow.split("\n      -\n");
need(stepsBefore.length===40&&stepsAfter.length===40,"all39 original workflow step boundaries unchanged");
const changedSteps=[];for(let i=0;i<stepsBefore.length;i++)if(stepsBefore[i]!==stepsAfter[i])changedSteps.push(i);
need(changedSteps.length===1&&stepsBefore[changedSteps[0]].includes('name: "Admit every main3777 body, all63 modules, exact21-import Owner and complete source checks"'),"only exact source-pin step changes; other38 steps and workflow header byte-identical");
let reverseWF=workflow;for(const row of [...wfEdits].reverse()){need(occurrences(reverseWF,row.after).length===1,"whole workflow inverse coordinate scope");reverseWF=reverseWF.replace(row.after,row.before);}need(reverseWF===wf0,"complete final workflow inverse");
const currentSourceNames=Object.keys(C).filter(x=>x.endsWith(".py")).sort();
need(currentSourceNames.length===19,"all nineteen complete current Python sources scanned");
const beforeSourceCensus=[],afterSourceCensus=[],allHexCensus=[];
function capture(raw,name,needle,kind,target){for(const at of occurrences(raw,needle)){const lineStart=raw.lastIndexOf("\n",at)+1,next=raw.indexOf("\n",at);target.push({file:name,kind,offset_utf8:at,line:raw.slice(0,at).split("\n").length,whole_line:raw.slice(lineStart,next<0?raw.length:next),source_whole_identity:id(raw)});}}
for(const name of currentSourceNames){
 const before=C[name],after=name==="torch_case.py"?adapter.raw:before;
 need(id(before).bytes===before.length&&id(after).bytes===after.length,"complete fixed Python source ASCII byte coordinates "+name);
 for(const [kind,hash]of [["historical3445",F.historical_fixture_source.sha256],["current3777",F.current_source.sha256]]){capture(before,name,hash,kind,beforeSourceCensus);capture(after,name,hash,kind,afterSourceCensus);}
 for(const m of before.matchAll(/(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])/g))allHexCensus.push({file:name,offset_utf8:m.index,sha256:m[0]});
}
const oldBefore=beforeSourceCensus.filter(x=>x.kind==="historical3445"),oldAfter=afterSourceCensus.filter(x=>x.kind==="historical3445");
need(same(oldBefore.map(x=>x.file).sort(),["prefix-policy.py","source_binding.py","torch_case.py"])&&same(oldAfter.map(x=>x.file).sort(),["prefix-policy.py","source_binding.py"]),"entire old-source literal population: only actual comparator pin corrected");
need(occurrences(C["prefix-policy.py"],"SOURCE").length===1&&C["check.py"].includes('fixture["native_target"] == policy.SOURCE == value["fixture_origin_source"]'),"unchanged policy SOURCE is an explicit historical fixture origin");
need(C["source_binding.py"].includes('need(identity(raw) == SOURCE and identity(binding_raw) == INPUT')&&C["source_binding.py"].includes('old.SOURCE == ORIGINAL_SAVED6')&&C["source_binding.py"].includes('need(identity(old_source) == ORIGINAL_SAVED6, "entire exact old3445 source reconstructed")'),"unchanged old Saved6 identity constrains exact reconstructed historical source, not current input");
need(same(contract.fixture_origin_source,F.historical_fixture_source)&&same(contract.historical_scope_metadata.current_execution.exact_source,F.historical_fixture_source)&&same(binding.source,F.current_source),"historical metadata remains old while current bridge remains exact main3777");
const guardOccurrences=currentSourceNames.flatMap(name=>occurrences(C[name],'actual_native["source"]').map(at=>({file:name,at})));
need(guardOccurrences.length===1&&guardOccurrences[0].file==="torch_case.py","all current direct native trajectory source comparisons accounted for");
need(same(id(C["prefix-policy.py"]),oldContract.local_inputs["prefix-policy.py"])&&same(c.local_inputs["fixtures.json"],oldContract.local_inputs["fixtures.json"]),"entire original two-prefix policy and complete22 fixture identities retained");
need(c.planned_population.recipes===22&&c.planned_population.native_processes===44&&c.planned_population.semantic_reference_exceptions===29&&c.planned_population.complete_tensor_comparisons===906,"all original planned application populations retained, not claimed actual PASS");
return{schema:"heptatorch.main3777.saved6-current-source-guard-correction.v1",status:"PASS_SOURCE_ONLY_EXACT_GUARD_AND_LINEAGE_CORRECTION",check_count:checks.length,checks,complete_files:{[F.current_application_namespace+"/torch_case.py"]:adapter.raw,[F.current_application_namespace+"/source-provenance.json"]:newProvenance,[F.current_application_namespace+"/contract.json"]:newContract,[F.whole_workflow.path]:workflow},complete_edit_ledgers:{adapter:[adapter.edit],source_provenance:[provEdit],contract:[contractEdit],workflow:wfEdits},complete_current_and_original_definition_evidence:{original:oldDefs,current:newDefs,unchanged_definitions:["need","trajectory"],compare_trajectory_changed_only_by_complete_source_guard:true,whole_original_comparison_tail:id(oldDefs.compare_trajectory.slice(tailAt))},complete_old_and_current_source_census:{before:beforeSourceCensus,after:afterSourceCensus,all_original_64hex_literals_in_complete_nineteen_Python_sources:allHexCensus,historical_policy_source_preserved:true,historical_inverse_source_preserved:true},actual_failure_evidence:{run:run.id,head:run.head_sha,job:job.id,failed_step:failed[0],official_input_pins:F.whole_official,complete_traceback_context:official.log.slice(Math.max(0,logAt-1700),logAt+1800),original_error_preserved:true,full_original_application_reports_received_here:false,postfix_application_qualification:"PENDING"},unchanged_scope:{HIA_source:F.current_source,Owner:c.required_Owner,known_actual_current_image:c.required_runtime_identity,fixtures:c.local_inputs["fixtures.json"],prefix_policy:c.local_inputs["prefix-policy.py"],plan:c.local_inputs["plan.py"],reference:c.reference,supervision_seconds:c.supervision_seconds,planned_population:c.planned_population,complete_other_contract_fields_preserved:true,complete_other_current_local_pins_preserved:true,all_other38_workflow_steps_byte_identical:true,all_original_reference_numeric_error_and_Owner_predicates_preserved:true},Python_executed:false,VM_executed:false,native_executed:false,Torch_executed:false,archived_code_executed:false,refs_written:false,qualification:"HOLD_PENDING_FRESH_ACTUAL_MATRIX_ACCEPTANCE"};
}
return assembleMain3777Saved6SourceGuardFix;
