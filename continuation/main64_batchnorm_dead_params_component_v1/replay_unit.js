return async function replayBatchNormDeadParameterUnit(IO,H) {
"use strict";
const DERIVATION={"path":"continuation/main64_batchnorm_dead_params_component_v1/complete-unit-derivation.json","blob_sha":"4bdeb354d3d5565b30551f977af42776061ae155","bytes":33452,"sha256":"26cf5969622f2e2651569b5e10d5a87b4f39fa0e6d2e1a7400115bfe3b7e3f42"};
const FINDING={"path":"continuation/main64_batchnorm_dead_params_component_v1/unit-composition-findings.json","blob_sha":"81a8484104ad494a67fd79f69b2bae5f6a8ef3ee","bytes":51786,"sha256":"0ce5782a0229b0c9b95dc1aff9c68a58b517afcce3891324be45e6b243b3e1e8"};
const need=(ok,label)=>{if(!ok)throw Error(label);};
const id=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const read=async pin=>{const raw=await IO.read(pin);need(typeof raw==="string"&&id(H.identity(raw),pin),"complete identity "+pin.path);return raw;};
const d=JSON.parse(await read(DERIVATION));
need(d.status==="COMPLETE_FIXED_SOURCE_COMPONENT_ONLY","component scope");
const s=d.complete_source_files;
const beforeUnit=await read(s.before_unit);
const afterUnit=await read(s.after_unit);
const beforeFunction=await read(s.before_function);
const afterFunction=await read(s.after_function);
const composerRaw=await read(d.composer);
const originals={};
for(const row of d.original_capsule.selected_complete_originals){
 const raw=await read(row.published);need(id(row.original,row.published),"complete alias identity");
 originals[row.relative_path]=raw;
}
const lock=JSON.parse(originals["LOCK.json"]);
for(const row of d.original_capsule.locked_selected_members){
 const v=lock.files[row.path];
 need(v&&v.git_blob===row.git_blob&&v.bytes===row.bytes&&v.sha256===row.sha256&&v.mode===row.mode,"original LOCK member "+row.path);
}
const transform=originals["proof/TRANSFORM.py"];
const begin=transform.indexOf("EDITS=(\n"),end=transform.indexOf("\n)\ndef transform");
need(begin>=0&&end>begin,"complete original EDITS block");
const originalEdits=transform.slice(begin+8,end).trim().split("\n").map(line=>{
 need(line.startsWith("(")&&line.endsWith("),"),"original Python literal tuple");
 const pair=JSON.parse("["+line.slice(1,-2)+"]");
 need(pair.length===2&&pair.every(x=>typeof x==="string"),"original tuple shape");
 return {before:pair[0],after:pair[1]};
});
const edits=d.complete_literal_edits.map((e,i)=>{need(e.ordinal===i+1,"literal ordinal");return {before:e.before,after:e.after};});
need(originalEdits.length===7&&same(edits,originalEdits),"all seven original literals");
const create=Function("return ("+composerRaw+"\n)")();
const composer=create(H);
need(same(composer.edits,edits)&&same(composer.fixed,s),"composer fixed interface");
need(beforeFunction===d.application.complete_function_replacement.before&&afterFunction===d.application.complete_function_replacement.after,"full function binding");
const proof=JSON.parse(originals["proof/BOTH_CONTEXTS_TYPED_PROOF.json"]);
const result=composer.apply(beforeUnit,beforeFunction,afterFunction,proof);
need(result.after_unit===afterUnit,"complete after unit");
const pd=JSON.parse(await read(d.parent_SOURCE4397.derivation));
const manifest=JSON.parse(await read(d.source_anchor.preserved_parent_manifest));
const path=d.source_anchor.logical_path;
need(id(pd.source82_after[path],s.before_unit)&&id(d.source_anchor.identity_in_parent_derivation,s.before_unit),"actual SOURCE4397 before unit");
need(id(d.source_anchor.historical_whole_carrier,s.before_unit),"historical carrier identity");
const u=manifest.units.filter(x=>x.name==="scan3920v1_19");
need(u.length===1&&u[0].sha256===s.before_unit.sha256,"manifest current unit");
need(manifest.runtime.functions===4397&&manifest.units.length===64,"unchanged parent declaration");
need(same(pd.original14_limits,d.retained.original14_limits),"fourteen original limits");
const plan=JSON.parse(await read(d.future_binding_plan));
need(plan.status==="NOT_APPLIED_TO_FULL_SOURCE"&&plan.necessary_future_source82_changes.length===3,"future-only complete binding scope");
need(plan.necessary_future_source82_changes[1].after===null&&plan.necessary_future_source82_changes[2].after===null,"no invented aggregate or manifest");
need(id(plan.current_component_only.after_unit,s.after_unit),"future actual unit component");
const main=JSON.parse(await read(d.main_provenance));
need(main.fixed_main_commit==="e0665e245d971ba0679c5ddbdf6fe70c8f0c3801"&&main.chosen_context==="cold_qualified_6333","fixed main context");
need(main.current_runtime.all_old_children_same===1654&&main.current_runtime.added.length===10&&main.current_runtime.changed.length===0&&main.current_runtime.removed.length===0,"recorded complete tree delta");
const expected=await read(FINDING);
need(JSON.stringify(result.finding,null,2)+"\n"===expected,"complete sealed one-unit finding");
return result.finding;
};
