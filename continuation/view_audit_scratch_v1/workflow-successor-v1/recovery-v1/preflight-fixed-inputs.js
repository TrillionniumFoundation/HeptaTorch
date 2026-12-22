function preflightViewAuditWorkflow(B,U) {
"use strict";
const checks=[],need=(ok,label)=>{if(!ok)throw Error(label);checks.push(label)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),same=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a?.[k]===b?.[k]);
const old=JSON.parse(B.oldInput),map=JSON.parse(B.downstream),s0=JSON.parse(B.beforeSource),s1=JSON.parse(B.newSource);
const FIXED=JSON.parse(B.generator.match(/const FIXED = ([\s\S]+?);\n  const checks/)[1]);
need(eq(old.paths,FIXED.paths),"three canonical workflow paths");
for(const r of ["Source","Native","SourceMap"])need(same(old.inputs["new"+r],FIXED.inputs["before"+r]),"actual R7 current "+r+" anchor");
need(map.source_files_count===387&&map.source_files.length===387&&map.archive_requested_roots===397,"original SOURCE387/archive397 census");
need(new Set(map.source_files.map(x=>x.path)).size===387,"unique original SOURCE paths");
need(JSON.stringify(map,null,2)+"\n"===B.downstream,"whole original downstream serialization");
const proof=map.parameter_response_complete_proof_successor;
need(proof.complete_proof_sources.length===15,"proof15 already present");
need(eq(proof.additional_SOURCE_only_file_controls,{typed126:18,original_population_reader:7,Sub12:18,Sub18:18,MSE20:18}),"original79 SOURCE-only file controls already present");
const units=new Map(s0.complete_units.map(x=>[x.name,x]));
const changed=s1.complete_units.filter(x=>!same(x,units.get(x.name)));
need(changed.length===1&&changed[0].name==="main_callforward_3908_v1_53","only immediate unit53 changes");
need(same(s1.complete_units.find(x=>x.name==="main_callforward_3908_v1_54"),units.get("main_callforward_3908_v1_54")),"R7 Parameter unit54 preserved");
for(const k of ["all_calls","core_functions","external_calls","global_exports","native_definitions","objects"])need(s1.complete_counts[k]===s0.complete_counts[k],"whole SOURCE graph census unchanged "+k);
need(s1.complete_counts.changed_units===13&&s1.complete_counts.whole_unchanged_units===51,"actual cumulative13/51 census");
need(eq(s1.qualification_only_counts,s0.qualification_only_counts),"whole probe graph census unchanged");
function parts(raw){const chunks=raw.split(/(?=^      - name: )/m);return{header:chunks.shift(),steps:chunks.map(s=>({name:s.match(/^      - name: (.+)$/m)?.[1],raw:s,run:(s.match(/^        run: \|\n([\s\S]*)/m)?.[1]||"").split("\n").map(x=>x.startsWith("          ")?x.slice(10):x).join("\n").replace(/\n+$/,"\n")}))};}
const inventory={};
for(const[role,count]of[["combined",64],["source",10]]) {
 const P=parts(B[role]);
 need(P.steps.length===count,role+" exact original steps "+count);
 need(P.steps.every(x=>x.run.length<=21000),role+" every run<=21000 characters");
 inventory[role]=P.steps.map((s,i)=>({ordinal:i+1,name:s.name,run_characters:s.run.length,whole_step:U.identity(s.raw)}));
}
need(inventory.combined[22].run_characters===20886,"original dtype20886 characters");
need(Math.max(...inventory.combined.map(s=>s.run_characters))===20886,"dtype remains longest original run");
for(const role of ["E","T","Sub12","Sub18","MSE20"]){
 const p=old.roles[role],pair=JSON.stringify({bytes:p.bytes,sha256:p.sha256});
 for(const wf of ["combined","source"])need(B[wf].split(pair).length===2,"one complete existing observation identity "+wf+"."+role);
}
return{schema:"heptatorch.view-audit-scratch-r8.workflow-recovery-preflight.v1",status:"FIXED_R7_AND_SUPPLIED_R8_SOURCE_PREFLIGHT_ONLY",checks,check_count:checks.length,complete_original_step_inventory:inventory,source_census_before:s0.complete_counts,source_census_after:s1.complete_counts,probe_census:s1.qualification_only_counts,real_R8_snapshot_supplied:false,actual_native_inputs_supplied:false,actual_final_declarations_supplied:false,outputs_generated:false,actual_CPython:false,actual_compiler:false,actual_native:false,actual_Torch:false,refs_written:false};
}
