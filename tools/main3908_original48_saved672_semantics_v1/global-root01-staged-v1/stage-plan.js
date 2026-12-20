function buildMain3908GlobalRecoveryStagePlan(plan,schedule,binding){
"use strict";
const checks=[];function need(v,m){checks.push({label:m,pass:!!v});if(!v)throw Error("global recovery stage plan: "+m);}
const C=JSON.parse(binding.complete_current_binding_sources["contract.json"].raw),O=JSON.parse(binding.complete_current_binding_sources["original16/contract.json"].raw);
const files=plan.complete_originals.map(x=>x.complete_original),map=new Map(files.map(x=>[x.path,x.ordinal])),seen=new Set(plan.complete_prior_finite32.complete_reused_case_original_file_ordinals),A="applications/step16x2",OP=A+"/original-adam16",rows=[];
need(files.length===1071&&schedule.complete_operations.length===847&&seen.size===224,"original complete source populations");
const prefix=schedule.complete_operations.slice(0,49);prefix.forEach(x=>seen.add(x.file_ordinal));let at=49;
function add(phase,profile,side,cursor,caseIndex,paths,extras=[]){
 const start=at,ops=[];
 for(const path of paths){const n=map.get(path),op=schedule.complete_operations[at];need(Number.isSafeInteger(n)&&!seen.has(n)&&op?.file_ordinal===n&&op.path===path,"exact unchanged read "+at);ops.push(op);seen.add(n);at++;}
 rows.push({index:rows.length,phase,profile,side,cursor,case_index:caseIndex,first_original_read:start,next_original_read:at,complete_original_operations:ops,explicit_bridge_rereads:extras.map(n=>({ordinal:n,path:files[n].path,identity:files[n].complete_identity})),maximum_cases:phase==="case"?1:0,requires_prior_timeout_reaccess:ops.some(x=>x.file_ordinal===819),original_case_payload_reads:phase==="case"?ops.length:0,global_qualification:"HOLD"});
}
const processPaths=path=>["runner.json","runner.stdout","runner.stderr"].map(x=>path+"/"+x),resourceLeaves=["resource-start.json","request.json","control/resource-report.json","control/complete-process-inverse.json","control/complete-process-derived.py","control/runner.json","control/terminal.json","control/runner.stdout","control/runner.stderr","sampler-repository/tests/current_runtime_process.py","sampler-repository/tools/ci/common2699_original_groups_v1/resource.py"];
add("bridge",null,null,null,null,[],[1001,935]);
const owners=["source","reference-restoration","image-admission","a/f32step16/native","a/f32step16/pure","a/f64step16/native","a/f64step16/pure","b/f32step16/native","b/f32step16/pure","b/f64step16/native","b/f64step16/pure"];
owners.forEach((label,i)=>add("owners",null,null,i,null,processPaths(A+"/processes/"+label)));
function cases(side,profile){for(let index=0;index<16;index++){const c=plan.complete_cases.find(x=>x.side===side&&x.profile===profile&&x.case_index===index);need(c,"exact original case");add("case",profile,side,null,index,profile==="f32step16"?[]:c.files.map(f=>files[f.ordinal].path));}}
for(const profile of ["f32step16","f64step16"]){
 const spec=C.profiles[profile],root=A+"/historical-reference/"+profile+(profile==="f32step16"?"/original":"/restored/original/reference-step-word"),math=spec.reference_originals.mathematics_relative_path;
 const paths=[root+"/"+math,...Object.keys(spec.reference_originals.complete_original_files).filter(n=>n!==math).map(n=>root+"/"+n)];
 paths.push(...(profile==="f32step16"?[A+"/historical-reference/f32step16/reassembly.json",A+"/historical-reference/f32step16/verification.json"]:[A+"/historical-reference/f64step16/restored/report.json"]));
 add("reference",profile,"a",null,null,paths);
 for(const side of ["a","b"]){const prefix=A+"/"+side+"/"+profile;add("native",profile,side,null,null,[prefix+"/observed/native/report.json",prefix+"/observed/report.json",...resourceLeaves.map(x=>prefix+"/observed/"+x)]);cases(side,profile);add("finish",profile,side,null,null,[prefix+"/qualification/report.json",prefix+"/result.json"]);}
}
add("restoration","original16","a",null,null,[A+"/historical-reference/report.json"]);
const math="actual-provenance/adam-default-step-report.json",root=OP+"/historical-reference";
add("original-reference","original16","a",null,null,[root+"/"+math,...Object.keys(O.reference_observed_files).filter(n=>n!==math).map(n=>root+"/"+n)]);
for(const side of ["a","b"]){const prefix=OP+"/"+side;add("original-native","original16",side,null,null,["initial-binding.json","observed/native/production-admission.json","source/native/production-binding.json","source/source-manifest.json","source/native/native-source-manifest.json","observed/native/report.json","observed/report.json",...resourceLeaves.map(x=>"observed/"+x)].map(x=>prefix+"/"+x));cases(side,"original16");add("original-finish","original16",side,null,null,[prefix+"/qualification/report.json",prefix+"/result.json"]);}
[["a","native"],["a","pure"],["b","native"],["b","pure"]].forEach(([side,mode],i)=>add("original-owners",null,null,i,null,processPaths(OP+"/processes/"+side+"/"+mode)));
add("masters",null,null,null,null,[OP+"/run.json",A+"/original-adam16-extension.json",A+"/original-adam16-archive/complete-archive.json"]);
for(const f of files)if(!seen.has(f.ordinal))add("tail",null,null,null,null,[f.path]);
add("final",null,null,null,null,[]);
need(at===847&&seen.size===1071,"all unchanged original schedule entries exactly once with prior224");
need(rows.filter(x=>x.phase==="case").length===96&&rows.filter(x=>x.phase==="case"&&x.complete_original_operations.length===7).length===64,"original96 cases,64 new seven-file comparisons,32 prior only");
need(rows.flatMap(x=>x.complete_original_operations).length===798,"exact new logical originals after49 checkpoint");
return{schema:"heptatorch.main3908.global1071.complete-segment-plan.v1",status:"SOURCE_ONLY_ALL_STAGES_PENDING",complete_old49_prefix:prefix,complete_stages:rows,stages:rows.length,remaining_logical_originals:798,explicit_bridge_rereads:2,old37_uncheckpointed_byte_evidence_preserved:true,old_scope_restarted:false,actual_original_reads:0,actual_STARTs:0,checks:checks.length,complete_checks:checks,global_qualification:"HOLD"};
}