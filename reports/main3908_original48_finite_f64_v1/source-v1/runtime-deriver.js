function deriveMain3908FiniteF64Runtime(I,U,git){
"use strict";
const checks=[],need=(v,m)=>{checks.push(m);if(!v)throw Error("F64 finite runtime derivation: "+m);},id=p=>({bytes:p.bytes,sha256:p.sha256}),pin=raw=>({blob_sha:git(raw),...U.identity(raw)}),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),readRows=[];
function doc(n){const d=I.complete_inputs[n];need(d&&typeof d.raw==="string"&&same(pin(d.raw),{blob_sha:d.pin.blob_sha,...id(d.pin)}),"complete immutable source "+n);readRows.push({name:n,pin:d.pin});return d.raw;}
need(I.schema==="heptatorch.main3908.finite-F64.runtime-derivation-input.v1","fixed runtime derivation input");
const baseProfileRaw=doc("basis_profile"),baseProfile=JSON.parse(baseProfileRaw),planRaw=doc("finite_plan"),plan=JSON.parse(planRaw),C=JSON.parse(doc("application_contract")),fixtureRaw=doc("fixture"),fixture=JSON.parse(fixtureRaw),before={};
for(const n of["finite_context","saved_files","original_controls","executor","loader"])before[n]=doc("basis_"+n);
need(baseProfile.schema==="heptatorch.main3908.original48.finite-F32-source-profile.v1"&&baseProfile.execution_enabled===false,"complete F32 profile preserved");
need(plan.schema==="heptatorch.main3908.original48.finite-F64-source-plan.v1"&&plan.profile==="f64step16"&&plan.execution_enabled===false&&plan.global_qualification==="HOLD"&&plan.actual_native_source_and_image_bound===false,"exact independently prepared disabled F64 plan");
need(same(plan.expected_population,{cases:32,cycles:256,snapshots:6336,fields:76032,frames:25488})&&plan.complete_original_bytes===26353648&&plan.complete_originals.length===227,"entire F64 fixed population");
need(same(plan.fixture,id(I.complete_inputs.fixture.pin))&&same(C.profiles.f64step16.cases,plan.fixture)&&fixture.parameter_dtype===4,"original F64 fixture and parameter dtype");
need(plan.reference_receipt_ready===false&&same(plan.missing_original_receipt_ordinals,[829])&&plan.required_reference_receipt.saved_whole_receipt===null&&plan.required_reference_receipt.receipt_publication===null,"current missing reference remains null/HOLD");
const output={},records=[],NS="tools/main3908_original48_saved672_semantics_v1/f64-finite-v1";
function build(role,steps){const original=before[role];let raw=original;const edits=[];
function edit(label,a,b,expected=1){let at=0,pos=[];while((at=raw.indexOf(a,at))>=0){pos.push(at);at+=a.length;}need(pos.length===expected&&a.length>0&&a!==b,"exact "+role+" edit "+label);const old=raw;raw=raw.split(a).join(b);edits.push({label,before:a,after:b,occurrences:expected,positions_in_complete_before:pos,complete_before_identity:U.identity(old),complete_after_identity:U.identity(raw)});}
function all(label,a,b){let n=0,at=0;while((at=raw.indexOf(a,at))>=0){n++;at+=a.length;}need(n>0,"nonzero exact "+role+" replacement "+label);edit(label,a,b,n);}
steps(edit,all);
let reversed=raw;for(let i=edits.length-1;i>=0;i--){const e=edits[i];let n=0,at=0;while((at=reversed.indexOf(e.after,at))>=0){n++;at+=e.after.length;}need(n===e.occurrences,"inverse occurrence "+role+"/"+e.label);reversed=reversed.split(e.after).join(e.before);need(same(U.identity(reversed),e.complete_before_identity),"entire intermediate inverse "+role+"/"+e.label);}
need(reversed===original,"entire original F32 "+role+" restored");new Function("return ("+raw+");")();output[role]={raw,pin:pin(raw)};records.push({role,before:pin(original),after:pin(raw),complete_before:original,complete_after:raw,complete_edits:edits,whole_forward_inverse_exact:true});
}
build("finite_context",(edit,all)=>{
 all("independent F64 scope","F32","F64");all("fixed F64 profile","f32step16","f64step16");
 edit("reference829","original(file,815)","original(file,829)");
 edit("native744/806",'side==="a"?713:775','side==="a"?744:806');
 all("full F64 frame census","12728","12744");
 edit("independent initial step dtype",'const spec=C.profiles.f64step16,','need(C.profiles.f64step16.parameter_dtype===4&&C.profiles.f64step16.initial_step_dtype===4&&F.parameter_dtype===4,"fixed original F64 parameter and initial step dtype");\nconst spec=C.profiles.f64step16,');
 edit("full original reference scope retained",'reference:null,native:{},','reference:null,native:{},complete_original_F64_reference_scope:C.profiles.f64step16.reference_originals,');
});
build("saved_files",(edit,all)=>{
 edit("independent saved-original factory","createMain3908FiniteSavedOriginalFiles(","createMain3908FiniteF64SavedOriginalFiles(");
 edit("F64 scope",'c.profile==="f32step16"','c.profile==="f64step16"');
 edit("F64 label","one fixed F32case","one fixed F64case");
 edit("fixed exact new maximum whole original","r.complete_identity.bytes<=2422580","r.complete_identity.bytes<=2431594");
 edit("missing reference cannot open original reader",'need(io&&typeof io.read==="function","explicit bounded immutable read interface");','need(plan.profile==="f64step16"&&plan.reference_receipt_ready===true&&plan.missing_original_receipt_ordinals.length===0&&plan.complete_originals.every(r=>r.saved_whole_receipt!==null),"complete F64 reference829 receipt required before reader construction");\nneed(io&&typeof io.read==="function","explicit bounded immutable read interface");');
});
build("original_controls",(edit,all)=>{
 edit("independent F64 controls entry","reviewMain3908FiniteOriginalFiveControls(","reviewMain3908FiniteF64OriginalFiveControls(");
 edit("same five refusal predicates under exact F64 profile",'T.profile==="f32step16"','T.profile==="f64step16"');
});
build("executor",(edit,all)=>{
 all("independent F64 execution and result namespace","F32","F64");all("fixed F64 case profile","f32step16","f64step16");
 edit("exact F64 selected byte total","complete_original_bytes:26302666","complete_original_bytes:26353648");
 edit("pending missing original","status:\"PENDING_EXPLICIT_ACTUAL_AUTHORIZATION\"","status:plan.reference_receipt_ready?\"PENDING_EXPLICIT_ACTUAL_AUTHORIZATION\":\"HOLD_MISSING_COMPLETE_REFERENCE829_RECEIPT\"");
 edit("complete pending reference null",'expected_population:plan.expected_population,','expected_population:plan.expected_population,required_reference_receipt:plan.required_reference_receipt,missing_original_receipt_ordinals:plan.missing_original_receipt_ordinals,');
 edit("reference before authority or claim",'need(authorization&&authorization.status===','need(plan.reference_receipt_ready===true&&plan.missing_original_receipt_ordinals.length===0&&plan.required_reference_receipt.saved_whole_receipt!==null&&plan.required_reference_receipt.receipt_publication!==null,"complete reference829 receipt and actual publication required before START");\nneed(authorization&&authorization.status===');
 edit("reference original label","whole-original-reference815","whole-original-reference829");
 edit("reference original read","files.readOriginal(815)","files.readOriginal(829)");
 edit("aggregate original read",'selected.side==="a"?713:775','selected.side==="a"?744:806');
});
const profile=JSON.parse(baseProfileRaw);
profile.schema="heptatorch.main3908.original48.finite-F64-source-profile.v1";
profile.complete_sources.finite_context={path:NS+"/finite-context.js",...output.finite_context.pin};
profile.complete_sources.saved_files={path:NS+"/saved-finite-files.js",...output.saved_files.pin};
profile.complete_sources.original_controls={path:NS+"/original-five-controls.js",...output.original_controls.pin};
profile.complete_sources.executor={path:NS+"/execute-finite.js",...output.executor.pin};
profile.finite_plan={path:NS+"/complete-finite-plan.json",...I.complete_inputs.finite_plan.pin};
profile.original_fixture=I.complete_inputs.fixture.pin;
profile.complete_original_bytes=plan.complete_original_bytes;
profile.case_ordinals=plan.complete_cases.map(c=>c.ordinal);
profile.expected_population=plan.expected_population;
profile.limits.whole_input_bytes=2431594;
profile.reference_receipt_ready=false;
profile.required_reference_receipt=plan.required_reference_receipt;
profile.missing_original_receipt_ordinals=[829];
profile.complete_F64_reference_scope=C.profiles.f64step16;
profile.complete_current_F64_sources=I.complete_original_F64_source_pins;
profile.basis_F32={source_publication:I.basis_F32_source_publication,source_profile:I.complete_inputs.basis_profile.pin,actual_publication:I.basis_F32_actual_publication,previous_F32_cases_not_reexecuted_or_inherited:true,global_or_F64_qualification_transferred:false};
profile.pending_boundary="Complete original829/W8 whole-byte receipt, its true published metadata, fresh fixed plan/profile/loader identities and explicit Root GO are required before any F64 START. This candidate is not an active execution.";
need(I.basis_F32_source_publication==="3716903de6d56a5225d3cde4e6df3c8c60434ba4"&&I.basis_F32_actual_publication==="4e29b06124089c41fbbc49b3ee1f54babaa1abc5","exact published F32 basis with no qualification transfer");
const profileRaw=JSON.stringify(profile,null,2)+"\n",profilePin={path:NS+"/source-profile.json",...pin(profileRaw)};output.profile={raw:profileRaw,pin:pin(profileRaw)};
const oldProfilePin={path:"tools/main3908_original48_saved672_semantics_v1/incremental-v1/source-profile.json",...I.complete_inputs.basis_profile.pin};
build("loader",(edit,all)=>{
 all("independent F64 loader namespace","F32","F64");all("fixed F64 trace factory and fixture","f32step16","f64step16");
 edit("one complete source-profile pin",JSON.stringify(oldProfilePin),JSON.stringify(profilePin));
 edit("new saved-original factory name",'"createMain3908FiniteSavedOriginalFiles"','"createMain3908FiniteF64SavedOriginalFiles"');
 edit("new five-control factory name",'"reviewMain3908FiniteOriginalFiveControls"','"reviewMain3908FiniteF64OriginalFiveControls"');
});
const pending={schema:"heptatorch.main3908.original48.finite-F64-execution-input.v1",source_profile:id(profilePin),execute_actual_saved_original_bytes:false,execution_id:null,execution_start:null,prior_execution:null,complete_prior_case_results:[]},pendingRaw=JSON.stringify(pending,null,2)+"\n";output.pending={raw:pendingRaw,pin:pin(pendingRaw)};
const add=[];
for(const k of Object.keys(profile))if(!Object.prototype.hasOwnProperty.call(baseProfile,k))add.push(k);
const inverseProfile=JSON.parse(profileRaw);
inverseProfile.schema=baseProfile.schema;
for(const k of["finite_context","saved_files","original_controls","executor"])inverseProfile.complete_sources[k]=baseProfile.complete_sources[k];
for(const k of["finite_plan","original_fixture","complete_original_bytes","case_ordinals","expected_population"])inverseProfile[k]=baseProfile[k];
inverseProfile.limits.whole_input_bytes=baseProfile.limits.whole_input_bytes;
for(const k of add)delete inverseProfile[k];
need(JSON.stringify(inverseProfile,null,2)+"\n"===baseProfileRaw,"complete original F32 profile reversed exactly");
need(Object.keys(profile.complete_sources).length===13&&["identity","git","utf8","lossless","codec","json_types","public_trace","finite_case","durable_io"].every(k=>same(profile.complete_sources[k],baseProfile.complete_sources[k])),"all nine shared complete modules unchanged");
return{schema:"heptatorch.main3908.finite-F64.runtime-source-derivation.v1",status:"PASS_SOURCE_ONLY_COMPLETE_REFERENCE829_PENDING",complete_read_roster:readRows,complete_output_files:output,complete_source_transformations:records,complete_profile_before:baseProfileRaw,complete_profile_after:profileRaw,profile_inverse:{added_top_level_keys:add,replaced_top_level_keys:["schema","finite_plan","original_fixture","complete_original_bytes","case_ordinals","expected_population"],replaced_source_keys:["finite_context","saved_files","original_controls","executor"],replaced_limits_key:"whole_input_bytes",complete_before:pin(baseProfileRaw),complete_after:pin(profileRaw),whole_forward_inverse_exact:true},original_F32_unchanged:true,complete_expected_population:plan.expected_population,complete_checks:checks,checks:checks.length,actual_payload_reads:0,actual_STARTs:0,actual_cases_compared:0,actual_native_source_and_image_bound:false,global_qualification:"HOLD",native_or_Torch_executed:false};
}
