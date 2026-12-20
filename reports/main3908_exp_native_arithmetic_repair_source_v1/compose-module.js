function composeMain3908ExpNativeModule(input,U,G){
"use strict";
const checks=[],same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function need(ok,label){if(!ok)throw Error(label);checks.push({label,pass:true});}
function id(raw,p){return typeof raw==="string"&&same(U.identity(raw),{bytes:p.bytes,sha256:p.sha256})&&G(raw,U)===p.blob_sha;}
const plan=JSON.parse(input.complete_original_plan),draft=JSON.parse(input.complete_source_draft),old=input.complete_original_module;
need(id(input.complete_original_plan,input.original_plan_pin)&&id(input.complete_source_draft,input.source_draft_pin)&&id(old,input.original_module_pin),"three complete fixed originals");
need(input.original_module_pin.name==="main_callforward_3908_v1_19"&&draft.parent_publication==="ee957d172ada79260f503fca8b7ae1f97c4cdc72","real original module and frontend ancestor");
const unit=plan.unit_roster.find(u=>u.name===input.original_module_pin.name);
need(unit&&unit.source.bytes===input.original_module_pin.bytes&&unit.source.sha256===input.original_module_pin.sha256,"complete plan original module identity");
const definitions=new Map();
for(const m of old.matchAll(/^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]* entry\([^\n]*\)\n/gm)){
 const end=old.indexOf("\nend\n",m.index)+5;need(end>=m.index+5,"complete original defined body "+m[1]);const body=old.slice(m.index,end);need(!definitions.has(m[1]),"unique original definition "+m[1]);definitions.set(m[1],body);
}
need(same([...definitions.keys()],unit.complete_defined_function_order)&&definitions.size===65,"entire original65 definition order");
need(definitions.get("expf")===draft.complete_expf_before,"full original expf is exact module body");
const edit=draft.complete_expf_edit;need(edit.before===draft.complete_expf_before.slice(edit.offset)&&edit.after===draft.complete_expf_after.slice(edit.offset),"whole candidate expf replacement exact");
need(draft.complete_expf_before.slice(0,edit.offset)===draft.complete_expf_after.slice(0,edit.offset),"all original guard prefix bytes preserved");
need(draft.complete_expf_before.split("\n")[0]===draft.complete_expf_after.split("\n")[0],"unchanged expf ABI/effects/entry");
need(draft.complete_expf_after===draft.complete_expf_before.slice(0,edit.offset)+edit.after,"whole expf candidate constructed");
let after=old;const edits=[];
function replace(a,b,label){const at=after.indexOf(a);need(at>=0&&after.indexOf(a,at+a.length)===-1,"single edit "+label);edits.push({label,offset:at,before:a,after:b});after=after.slice(0,at)+b+after.slice(at+a.length);}
replace(draft.complete_expf_before,draft.complete_expf_after,"complete expf body");
const importMatches=[...old.matchAll(/^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]* external\(\)\n/gm)],oldImportNames=importMatches.map(m=>m[1]),decls=new Map(importMatches.map(m=>[m[1],m[0]]));
need(same(oldImportNames,[...oldImportNames].sort())&&same(oldImportNames,Object.keys(unit.imports).sort()),"complete original100 external declarations");
const oldBlock=importMatches.map(m=>m[0]).join("");need(old.includes(oldBlock),"contiguous original import declarations");
const calls=s=>[...s.matchAll(/^  [^\n]+ = call\([^\n]*\) \{"function":"([^"]+)"\}$/gm)].map(m=>m[1]);
const definedNames=new Set(definitions.keys()),oldCalls=calls(old),newCalls=calls(after);
const oldExternal=oldCalls.filter(n=>!definedNames.has(n)),newExternal=newCalls.filter(n=>!definedNames.has(n));
need(same([...new Set(oldExternal)].sort(),oldImportNames),"original import set is exact call set");
const newImportNames=[...new Set(newExternal)].sort(),newDecls=[];
for(const name of newImportNames){
 if(decls.has(name)){newDecls.push(decls.get(name));continue;}
 need(name==="trans64_2448_exp","only one new original exported callee");
 const helper=draft.complete_original_helpers.find(f=>f.name===name);need(helper&&helper.module.name==="main_callforward_3908_v1_35","complete original F64 helper module");
 const line=helper.body.split("\n")[0];need(line==='fn trans64_2448_exp(x:u64) -> (u64) effects(read,write,trap) entry(start)',"entire native F64 helper ABI");
 newDecls.push(line.replace("entry(start)","external()")+"\n");
}
replace(oldBlock,newDecls.join(""),"exact complete external call declaration set");
const newDefinitions=new Map();
for(const m of after.matchAll(/^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]* entry\([^\n]*\)\n/gm)){const end=after.indexOf("\nend\n",m.index)+5;need(end>=m.index+5&&!newDefinitions.has(m[1]),"complete new defined body "+m[1]);newDefinitions.set(m[1],after.slice(m.index,end));}
need(same([...newDefinitions.keys()],[...definitions.keys()]),"whole65 original definition order unchanged");
for(const [name,body] of definitions)need(newDefinitions.get(name)===(name==="expf"?draft.complete_expf_after:body),"complete exact one-body change "+name);
const exportsLine=s=>s.split("\n")[1];need(exportsLine(old)===exportsLine(after),"all65 export names and order unchanged");
function census(s){const d=[...s.matchAll(/^fn .+ entry\(.+\)\n/gm)];return{functions:d.length,blocks:(s.match(/^block /gm)||[]).length,instructions:(s.match(/^  [^ ]+ = /gm)||[]).length,all_call_sites:calls(s).length,external_call_sites:calls(s).filter(n=>!definedNames.has(n)).length,source:U.identity(s)};}
const beforeMetrics=census(old),afterMetrics=census(after),oldMetric=plan.complete_unit_call_metrics.find(x=>x.name===unit.name);
need(beforeMetrics.functions===unit.functions&&beforeMetrics.blocks===unit.blocks&&beforeMetrics.instructions===unit.instructions&&beforeMetrics.all_call_sites===oldMetric.all_call_sites&&beforeMetrics.external_call_sites===oldMetric.predicted_external_call_sites,"complete original unit cost metrics");
const hard=plan.unchanged_original_builder_limits,packing=plan.unchanged_original_packing_limits;
need(afterMetrics.functions<=hard.functions&&afterMetrics.functions<=packing.functions&&afterMetrics.blocks<=hard.blocks&&afterMetrics.blocks<=packing.blocks&&afterMetrics.instructions<=hard.instructions&&afterMetrics.instructions<=packing.instructions&&afterMetrics.source.bytes<=hard.source_bytes,"all original source/module budgets unchanged");
need(afterMetrics.functions===65&&afterMetrics.blocks===710&&afterMetrics.instructions===3064&&afterMetrics.all_call_sites===938&&afterMetrics.external_call_sites===887,"exact resulting module population");
const predicted={core_functions:plan.complete_function_count,native_defined_functions:plan.total_native_defined_functions,objects:plan.units_planned,all_call_sites:plan.total_call_sites+afterMetrics.all_call_sites-beforeMetrics.all_call_sites,external_call_sites:plan.predicted_external_call_sites+afterMetrics.external_call_sites-beforeMetrics.external_call_sites,strict_cap:plan.complete_grouping.complete_config.source_call_prediction_cap};
need(predicted.core_functions===3908&&predicted.native_defined_functions===3936&&predicted.objects===64&&predicted.all_call_sites===43561&&predicted.external_call_sites===32710&&predicted.strict_cap===32768&&predicted.external_call_sites<predicted.strict_cap,"fixed source prediction stays strictly below original32768");
let rev=after;for(const e of edits.slice().reverse()){need(rev.slice(e.offset,e.offset+e.after.length)===e.after,"exact complete module edit inverse "+e.label);rev=rev.slice(0,e.offset)+e.before+rev.slice(e.offset+e.after.length);}need(rev===old,"entire original module restored");
return{schema:"heptatorch.main3908.exp-native-module-source-composition.v1",status:"PASS_ONE_MODULE_SOURCE_PATCH_ACTUAL_BUILD_AND_REGRESSIONS_HOLD",complete_checks:checks,complete_module_before:old,complete_module_after:after,complete_edits:edits,before_identity:{blob_sha:G(old,U),...U.identity(old)},after_identity:{blob_sha:G(after,U),...U.identity(after)},complete_before_metrics:beforeMetrics,complete_after_metrics:afterMetrics,complete_original_imports:oldImportNames,complete_candidate_imports:newImportNames,removed_unused_original_imports:oldImportNames.filter(n=>!newImportNames.includes(n)),added_existing_function_imports:newImportNames.filter(n=>!oldImportNames.includes(n)),complete_source_prediction:predicted,original_hard_limits:hard,original_packing_limits:packing,only_changed_defined_function:"expf",unchanged_original_definitions:64,unchanged_other_original_units:63,whole_original_program_rebuilt:false,original_native_image_reused_as_candidate:false,actual_native_or_Torch_or_compiler_or_linker_executed:false,ELF_relocations_received:false,machine_stack_qualified:false,global_exp_callers_regression_qualified:false,full_frontend_qualified:false};
}