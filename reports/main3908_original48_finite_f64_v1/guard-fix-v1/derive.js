function deriveMain3908FiniteF64Guard(I,U,git){
"use strict";
const checks=[],edits=[],outputs=[];
function need(v,label){checks.push({label,passed:!!v});if(!v)throw Error("F64 guard SOURCE derivation: "+label);}
function identity(raw){return{blob_sha:git(raw),...U.identity(raw)};}
function read(role){const x=I[role];need(x&&typeof x.raw==="string","whole beforeimage "+role);const got=identity(x.raw);need(got.blob_sha===x.pin.blob_sha&&got.bytes===x.pin.bytes&&got.sha256===x.pin.sha256,"exact beforeimage identity "+role);return x.raw;}
function replace(role,path,before,oldFragment,newFragment){
 const at=before.indexOf(oldFragment);need(at>=0&&before.indexOf(oldFragment,at+oldFragment.length)<0,"one exact edit "+role);
 const after=before.slice(0,at)+newFragment+before.slice(at+oldFragment.length),reversed=after.slice(0,at)+oldFragment+after.slice(at+newFragment.length);
 need(reversed===before,"whole inverse "+role);
 edits.push({role,path,character_offset:at,byte_offset:U.identity(before.slice(0,at)).bytes,before_fragment:oldFragment,after_fragment:newFragment,complete_before:identity(before),complete_after:identity(after),complete_before_raw:before,complete_after_raw:after,forward_exact:true,reverse_exact:true});
 outputs.push({role,path,...identity(after),raw:after});return after;
}
const namespace="tools/main3908_original48_saved672_semantics_v1/f64-finite-v1";
const ioBefore=read("durable_io"),profileBefore=read("profile"),loaderBefore=read("loader"),pendingBefore=read("pending"),oldRoster=JSON.parse(read("production_roster"));
need(I.namespace===namespace&&I.IO_guard_only===true&&I.actual_payload_reads_allowed===false&&I.actual_START_allowed===false,"explicit guard-only F64 SOURCE scope");
need(oldRoster.namespace===namespace&&oldRoster.file_count===10&&oldRoster.complete_files.length===10,"whole current ten-file production roster");
need(ioBefore.includes('function createMain3908FiniteGithubIO(')&&ioBefore.includes('async function claim(name){'),"complete original durable factory and claim retained");
const ioAfter=replace("durable_io",namespace+"/durable-io.js",ioBefore,'name.startsWith("main3908-finite-F32:")','name.startsWith("main3908-finite-F64:")');
need(ioBefore.length===ioAfter.length&&ioBefore.split('main3908-finite-F32:').length===2&&ioAfter.split('main3908-finite-F64:').length===2,"same-length exact one guard literal");
const profile=JSON.parse(profileBefore),beforeIO=profile.complete_sources.durable_io;
need(beforeIO.blob_sha===I.durable_io.pin.blob_sha&&beforeIO.bytes===I.durable_io.pin.bytes&&beforeIO.sha256===I.durable_io.pin.sha256&&beforeIO.path==="tools/main3908_original48_saved672_semantics_v1/incremental-v1/durable-io.js","exact inherited F32 IO source pin");
const afterIO={path:namespace+"/durable-io.js",...identity(ioAfter)};
const formatted=x=>JSON.stringify(x,null,2).replace(/\n/g,"\n    ");
const profileAfter=replace("profile",namespace+"/source-profile.json",profileBefore,formatted(beforeIO),formatted(afterIO));
const nextProfile=JSON.parse(profileAfter);for(const name of Object.keys(profile.complete_sources)){if(name!=="durable_io")need(JSON.stringify(profile.complete_sources[name])===JSON.stringify(nextProfile.complete_sources[name]),"unchanged complete runtime module "+name);}
const expectedProfile=JSON.parse(profileBefore);expectedProfile.complete_sources.durable_io=afterIO;need(JSON.stringify(nextProfile)===JSON.stringify(expectedProfile),"only complete durable IO source pin changed");
need(nextProfile.execution_enabled===false&&nextProfile.actual_START===null&&nextProfile.reference_receipt_ready===false&&nextProfile.required_reference_receipt.saved_whole_receipt===null&&nextProfile.required_reference_receipt.receipt_publication===null&&nextProfile.global_qualification==="HOLD","guard fix does not implicitly activate actual reference or execution");
const beforeProfilePin={path:namespace+"/source-profile.json",...I.profile.pin},afterProfilePin={path:namespace+"/source-profile.json",...identity(profileAfter)};
const loaderAfter=replace("loader",namespace+"/load.js",loaderBefore,JSON.stringify(beforeProfilePin),JSON.stringify(afterProfilePin));
need(loaderAfter.includes('actualIO=factory(raw.durable_io,"createMain3908FiniteGithubIO")'),"same explicit actual factory call consumes newly pinned F64 source");
const beforePending=JSON.parse(pendingBefore),newPending=JSON.parse(pendingBefore);newPending.source_profile={bytes:afterProfilePin.bytes,sha256:afterProfilePin.sha256};
const oldPendingPin=JSON.stringify(beforePending.source_profile,null,2).replace(/\n/g,"\n  "),newPendingPin=JSON.stringify(newPending.source_profile,null,2).replace(/\n/g,"\n  ");
const pendingAfter=replace("pending",namespace+"/pending-input.json",pendingBefore,oldPendingPin,newPendingPin);
need(JSON.stringify(JSON.parse(pendingAfter))===JSON.stringify(newPending)&&newPending.execute_actual_saved_original_bytes===false&&newPending.execution_id===null&&newPending.execution_start===null&&newPending.prior_execution===null&&newPending.complete_prior_case_results.length===0,"complete inactive input unchanged except exact profile identity");
need(JSON.stringify(profile.finite_plan)===JSON.stringify(nextProfile.finite_plan)&&profile.finite_plan.blob_sha===I.plan.pin.blob_sha&&profile.finite_plan.bytes===I.plan.pin.bytes&&profile.finite_plan.sha256===I.plan.pin.sha256,"plan contains no IO dependency and retains its exact whole pin");
const existingByPath=new Map(oldRoster.complete_files.map(r=>[r.path,r]));
for(const row of outputs){const old=existingByPath.get(row.path);if(row.role==="durable_io")need(!old,"new F64-owned IO path does not replace F32 source");else need(!!old&&old.blob_sha===I[row.role].pin.blob_sha&&old.bytes===I[row.role].pin.bytes&&old.sha256===I[row.role].pin.sha256,"exact current beforeimage for changed path "+row.path);}
const afterByPath=new Map(outputs.map(r=>[r.path,{path:r.path,blob_sha:r.blob_sha,bytes:r.bytes,sha256:r.sha256}]));
const completeFinalFiles=oldRoster.complete_files.map(r=>afterByPath.get(r.path)||r);completeFinalFiles.push(afterByPath.get(namespace+"/durable-io.js"));
need(completeFinalFiles.length===11&&new Set(completeFinalFiles.map(r=>r.path)).size===11,"ten previous paths plus one new F64 IO path");
return{schema:"heptatorch.main3908.finite-F64.guard-fix.complete-derivation.v1",status:"PASS_SOURCE_F64_GUARD_ONLY_NO_ACTUAL_ACTIVATION",complete_outputs:outputs,complete_edits:edits,complete_final_production:completeFinalFiles,changed_production_paths:outputs.map(r=>r.path),unchanged_existing_production_paths:oldRoster.complete_files.filter(r=>!afterByPath.has(r.path)).map(r=>r.path),complete_original_F32_IO:I.durable_io.pin,complete_preserved_finite_plan:I.plan.pin,complete_independent_finding_ready:I.complete_independent_finding_ready,complete_independent_finding_result:I.complete_independent_finding_result,complete_actual_reference829_receipt:I.complete_actual_reference829_receipt,reference_receipt_metadata_already_verified:true,receipt_not_inserted_into_plan_by_this_guard_fix:true,source_checks:checks.length,complete_checks:checks,original_numeric_bodies_changed:0,original_F32_production_changed:0,actual_payload_reads:0,actual_STARTs:0,actual_IO_calls:0,actual_numeric_comparisons:0,native_or_Torch_calls:0,refs_written:false};
}