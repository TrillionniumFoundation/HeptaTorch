function reviewWide3870Activation(input, generated, generate, U) {
"use strict";
const labels=[],need=(v,m)=>{if(!v)throw Error("activation interface review: "+m);labels.push(m);};
const norm=x=>x&&typeof x==="object"?(Array.isArray(x)?x.map(norm):Object.fromEntries(Object.keys(x).sort().map(k=>[k,norm(x[k])]))):x;
const same=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b)),id=s=>U.identity(s);
const oldN=JSON.parse(input.complete_inactive_native_contract),oldA=JSON.parse(input.complete_inactive_application_contract);
const npath=oldN.namespace+"/contract.json",apath=oldA.namespace+"/contract.json",wpath=oldN.workflow_path;
need(same(Object.keys(generated.files).sort(),[npath,apath,wpath].sort()),"exact three production changes");
const N=JSON.parse(generated.files[npath]),A=JSON.parse(generated.files[apath]),W=generated.files[wpath];
const nkeys=["native_execution_enabled","source_preflight_actual_receipt","qualification","wide_application_entry_pending","repository_inputs"];
const akeys=["execution_enabled","source_preflight_actual_receipt","native_producer","source_contract","scope"];
for(const [label,old,next,allowed]of [["native",oldN,N,nkeys],["application",oldA,A,akeys]]){
 need(same(Object.keys(old),Object.keys(next)),label+" keeps all complete original top-level fields");
 const changed=Object.keys(old).filter(k=>!same(old[k],next[k]));
 need(same(changed.slice().sort(),allowed.slice().sort()),label+" only exact authorized activation fields change");
 for(const key of Object.keys(old).filter(k=>!allowed.includes(k)))need(same(old[key],next[key]),label+" complete original field preserved "+key);
}
need(N.native_execution_enabled===true&&A.execution_enabled===true&&same(A.source_preflight_actual_receipt,N.source_preflight_actual_receipt),"same complete actual source qualification permits both attempts");
need(same(A.native_producer.contract,id(generated.files[npath]))&&same(A.source_contract,id(generated.files[npath])),"all exact new native contract consumers");
need(N.source_preflight_actual_receipt.publication==="37d620c173dff179bd467d4aa9590534f589e384"&&N.source_preflight_actual_receipt.run_id===50479339413&&N.source_preflight_actual_receipt.job_id===155757776477&&N.source_preflight_actual_receipt.attempt===1,"exact fixed real source run and job");
need(N.source_preflight_actual_receipt.status==="PASS_COMPLETE_ACTUAL_MAIN3870_SOURCE_REPORTS_ONLY"&&N.source_preflight_actual_receipt.current_native_image===null,"source result never becomes native image qualification");
need(N.units===63&&N.expected_application_compiler_linker_children===128&&N.current_fresh_linker_native_children===8,"two fresh tool builds and two fresh63-object runtime builds remain separate");
need(N.Owner_imports===21&&N.Owner_source.bytes===26483&&N.Owner_source.sha256==="09274f88c68676e369501fbd3883a1799bea857786e6a962dfb8dfb4b177cc19","separate original21-import Owner remains exact");
need(N.limits.link_bytes===33554432&&N.limits.image_bytes===16777216&&N.source_partition_limits.link_bytes===8388608,"source check-only and original native limits stay separately bound");
need(N.limits.objects===64&&N.source_packing_limits.functions===65&&N.source_packing_limits.instructions===3600&&N.source_packing_limits.blocks===1000&&N.original_global_source_prediction.external_calls===39504&&N.original_global_source_prediction.accepted===false,"all object and packing boundaries and original false strict global predicate");
const added=Object.keys(N.repository_inputs).filter(p=>!(p in oldN.repository_inputs));
need(added.length===22&&same(added.slice().sort(),Object.keys(input.fixed_actual_records).sort()),"only all22 exact original source evidence files added");
for(const p of Object.keys(oldN.repository_inputs))need(same(N.repository_inputs[p],oldN.repository_inputs[p]),"all prior repository source remains exact "+p);
for(const p of added)need(same(N.repository_inputs[p],{bytes:input.fixed_actual_records[p].bytes,sha256:input.fixed_actual_records[p].sha256}),"complete fixed new receipt pin "+p);
const ps=W.indexOf("          pins = "),pe=W.indexOf("\n          for name, pin in pins.items():",ps);
need(ps>=0&&pe>ps,"complete existing workflow pin block");
const pins=JSON.parse(W.slice(ps,pe).split("\n").map((line,i)=>i===0?line.slice("          pins = ".length):line.slice(10)).join("\n"));
need(Object.keys(pins).length===223&&same(pins,generated.complete_current_workflow_pins),"all223 exact source pin fields");
need(same(pins[npath],id(generated.files[npath]))&&same(pins[apath],id(generated.files[apath])),"both complete changed contract pins match actual files");
for(const p of added)need(same(pins[p],N.repository_inputs[p]),"every new exact receipt in both native custody and workflow "+p);
need(W.includes("            reports/main3870_wide_adam_source_v1/actual-50479339413\n"),"existing checkout includes all exact original receipt files");
need(W.split("--contract-sha256 "+id(generated.files[npath]).sha256).length===2&&W.split("--contract-sha256 "+id(generated.files[apath]).sha256).length===2,"both actual command-line hashes updated exactly once");
need(W.split('assert hashlib.sha256(raw).hexdigest() == "'+id(generated.files[apath]).sha256+'"').length===2,"existing reference-admission inline contract hash updated exactly once");
need(W.split("      -\n").length===19&&!/^    if: false$/m.test(W)&&!/^    env:\r?$/m.test(W),"same18 enabled steps and correct step env structure");
const oldSteps=input.complete_inactive_workflow.split("      -\n"),steps=W.split("      -\n"),changed=[0,4,5,12,14];
for(let i=0;i<18;i++)if(!changed.includes(i))need(oldSteps[i+1]===steps[i+1],"whole original unchanged workflow step "+i);
need(generated.complete_edits.length===17&&generated.complete_both_inverses.length===3&&generated.complete_both_inverses.every(r=>r.global_inverse&&r.coordinate_inverse),"all17 source edits preserve both entire originals");
for(const key of ["profiles","comparison","public_fields","archived_reference_fields","expected_populations","historical_reference","historical_four_ULP_differences","option_domain_426","original_resource_limits"])need(same(A[key],oldA[key]),"complete unchanged original application semantics "+key);
const refusals=[];
for(const [name,change,predicate]of [
["missing_actual_source_qualification",x=>({...x,actual_source_qualification:null}),"MISSING_COMPLETE_ACTUAL_SOURCE_QUALIFICATION"],
["missing_original_source_admission",x=>({...x,actual_source_qualification:{...x.actual_source_qualification,reports:Object.fromEntries(Object.entries(x.actual_source_qualification.reports).filter(([k])=>k!=="prepared/source/source-admission.json"))}}),"all13 original reports"],
["source_publication_is_not_receipt_publication",x=>({...x,actual_source_qualification:{...x.actual_source_qualification,publication_commit:x.fixed_source_run.head_sha}}),"exact published complete source receipt"]]){
 let error=null;try{generate(change(input),U);}catch(e){error=String(e);}
 need(error!==null&&error.includes(predicate),"precise bounded missing/identity refusal "+name);
 refusals.push({name,predicate,actual_error:error,production_output_emitted:false});
}
return {schema:"heptatorch.wide3870.activation-finite-interface-review.v1",status:"PASS_EXACT_SOURCE_RECEIPT_AND_THREE_FILE_ACTIVATION_INTERFACES_ONLY",checks:labels.length,complete_checks:labels,
generated_checks:generated.checks,generated_full_identity:id(JSON.stringify(generated,null,2)+"\n"),
production_roster:Object.entries(generated.files).map(([path,raw])=>({path,...id(raw)})),complete_refusals:refusals,
runtime_source_and_controller_code_modified:false,original_case_objects_or_thresholds_modified:false,
actual_source_reports_received:13,actual_new_native_image:null,actual_new_ELF_or_stack:null,application_executed:false,workflow_dispatched:false,ref_written:false};
}
