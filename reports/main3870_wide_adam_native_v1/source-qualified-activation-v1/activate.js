function activateWide3870SourceQualifiedGate(input, U) {
"use strict";
const checks=[], id=s=>U.identity(s), clone=x=>JSON.parse(JSON.stringify(x));
const normalize=x=>x&&typeof x==="object"?(Array.isArray(x)?x.map(normalize):Object.fromEntries(Object.keys(x).sort().map(k=>[k,normalize(x[k])]))):x;
const equal=(a,b)=>JSON.stringify(normalize(a))===JSON.stringify(normalize(b));
const need=(value,label)=>{if(!value)throw Error("wide3870 activation: "+label);checks.push(label);};
const pin=x=>({bytes:x.bytes,sha256:x.sha256});
const originals={
native_contract:input.complete_inactive_native_contract,
application_contract:input.complete_inactive_application_contract,
workflow:input.complete_inactive_workflow,
source_preflight_manifest:input.complete_source_preflight_manifest,
source_preflight_workflow:input.complete_original_source_preflight_workflow
};
for(const [k,raw] of Object.entries(originals))need(equal(id(raw),input.fixed_originals[k]),"complete fixed inactive input "+k);
need(input.inactive_publication==="125928259566bc255cb5e5dbfc2e3eef5fdd69b4","published inactive application and controller");
const N=JSON.parse(originals.native_contract), A=JSON.parse(originals.application_contract);
const M=JSON.parse(originals.source_preflight_manifest), SW=JSON.parse(originals.source_preflight_workflow);
const Q=input.actual_source_qualification;
need(Q&&Q.schema==="heptatorch.wide3870.fixed-actual-source-preflight-input.v1","MISSING_COMPLETE_ACTUAL_SOURCE_QUALIFICATION");
need(Q.publication_commit==="37d620c173dff179bd467d4aa9590534f589e384","exact published complete source receipt");
need(N.native_execution_enabled===false&&N.source_preflight_actual_receipt===null&&A.execution_enabled===false&&A.source_preflight_actual_receipt===null,"both immutable inactive gates");
need(equal(N.candidate,A.source)&&equal(N.candidate,input.fixed_source_run.source)&&equal(N.Owner_source,A.Owner_source),"same exact3870 source and separate Owner");
need(N.units===63&&N.functions===3870&&N.cold_builds===2&&N.expected_application_compiler_linker_children===128,"same complete runtime build population");
need(N.current_fresh_linker_native_children===8&&N.current_fresh_linker_builds===2,"fresh linker children remain separately counted");
const B="reports/main3870_wide_adam_source_v1/actual-50479339413/";
const evidence={}, originalsReceived=[];
function read(row,role){
 need(row&&typeof row.raw==="string"&&row.origin&&row.origin.publication===Q.publication_commit,"whole original receipt available "+role);
 const expected=input.fixed_actual_records[row.origin.path];
 need(expected&&expected.blob===row.origin.blob&&equal(id(row.raw),pin(expected))&&equal(row.identity,pin(expected)),"complete original bytes and origin "+role);
 need(!evidence[row.origin.path],"unique complete original evidence "+role);
 evidence[row.origin.path]=pin(expected);
 originalsReceived.push({role,path:row.origin.path,blob:row.origin.blob,...pin(expected)});
 return row.raw;
}
const officialRaw=Object.fromEntries(Object.entries(Q.official).map(([k,r])=>[k,read(r,"official/"+k)]));
need(equal(Object.keys(officialRaw).sort(),["artifacts","jobs","run","whole_log"]),"all original official inputs and entire log");
const run=JSON.parse(officialRaw.run),jobs=JSON.parse(officialRaw.jobs),arts=JSON.parse(officialRaw.artifacts);
const F=input.fixed_source_run;
need(F.run_id===50479339413&&F.attempt===1&&F.head_sha==="9dcf7638f34aed44f97ab37365f894eec74dbba0","fixed actual producing tuple");
need(run.id===F.run_id&&run.run_attempt===F.attempt&&run.head_sha===F.head_sha&&run.path===F.workflow_path&&run.workflow_id===460283661,"actual complete official run identity");
need(run.status==="completed"&&run.conclusion==="success"&&run.head_branch===M.branch&&run.repository.full_name==="TrillionniumFoundation/HeptaTorch","completed original source workflow only");
need(jobs.total_count===1&&jobs.jobs.length===1,"exact original source job population");
const job=jobs.jobs[0];
need(job.id===155757776477&&job.run_id===run.id&&job.run_attempt===1&&job.head_sha===run.head_sha&&job.name===F.job_key&&job.status==="completed"&&job.conclusion==="success","exact actual completed source job");
for(const step of SW.jobs.source_preflight.steps){
 const found=job.steps.filter(x=>x.name===step.name);
 need(found.length===1&&found[0].status==="completed"&&found[0].conclusion==="success","actual required source step "+step.name);
}
need(arts.total_count===1&&arts.artifacts.length===1,"complete official artifact listing");
const artifact=arts.artifacts[0];
need(artifact.id===17308037260&&artifact.size_in_bytes===13785344&&artifact.digest==="sha256:07c3ead22355bb2f264fdcba2744c6c08f3ee3d65a42ba37797351915cc09469"&&artifact.expired===false&&artifact.workflow_run.id===run.id&&artifact.workflow_run.head_sha===run.head_sha,"exact artifact metadata without asserting ZIP bytes received");
const names=["input-custody-before.json","prepared/source/composition.json","prepared/source/source-admission.json","prepared/source/source-admission.json.parts/index.json","prepared/partition/manifest.json","prepared/partition/partition.json","prepared/independent-check-only/build.json","prepared/independent-check-only/manifest.json","prepared/report.json","prepared/report.json.parts/index.json","input-custody-after.json","result.json","workflow-context.json"];
need(equal(Object.keys(Q.reports).sort(),names.slice().sort()),"all13 original reports without a fabricated failure report");
const reportRaw={},R={};
for(const name of names){need(Q.reports[name].origin.path===B+"original-reports/"+name,"exact original report path "+name);reportRaw[name]=read(Q.reports[name],"report/"+name);R[name]=JSON.parse(reportRaw[name]);}
const reviewRaw=Object.fromEntries(Object.entries(Q.reviews).map(([k,r])=>[k,read(r,"review/"+k)]));
need(equal(Object.keys(reviewRaw).sort(),["actual_inputs","official","root","semantic","transport"]),"complete frozen source custody and semantic evidence");
const O=JSON.parse(reviewRaw.official),T=JSON.parse(reviewRaw.transport),S=JSON.parse(reviewRaw.semantic),Root=JSON.parse(reviewRaw.root);
need(equal(id(reviewRaw.root),{bytes:6895,sha256:"be04e94dfa0e5eb267bf3925c2e6ec94dfcc54f934357a3d0a8e0c7a49a4fee4"}),"published root full source admission anchor");
need(O.status==="PASS_FIXED_TERMINAL_OFFICIAL_METADATA_BINDING"&&O.checks===49&&T.status==="PASS_COMPLETE_ORIGINAL_SOURCE_REPORT_TRANSPORT"&&T.checks===1188&&S.status==="PASS_COMPLETE_ACTUAL_MAIN3870_SOURCE_REPORTS_ONLY"&&S.checks===20459,"original complete official transport and semantic passes");
need(Root.original_workflow_source_gate===S.status&&Root.actual_run===run.id&&Root.actual_job===job.id&&Root.attempt===1&&Root.conclusion==="success","root independent whole receipt agrees with official producing tuple");
need(equal(Root.source,N.candidate)&&equal(S.source,N.candidate)&&equal(Root.Owner_source,N.Owner_source)&&equal(S.Owner_source,N.Owner_source)&&equal(Root.RNG_source,N.RNG_source)&&equal(S.RNG_source,N.RNG_source),"actual complete source Owner and RNG identities");
need(equal(T.whole_log,id(officialRaw.whole_log)),"transport binds the entire original official log");
need(equal(T.counts,{files:13,parts:16,chunks:55,report_bytes:3467415,encoded_characters:716376}),"exact actual transport census");
need(equal(T.complete_export.missing,["prepared/failure.json"])&&T.complete_export.result_exists===true,"original success-control missing list preserved");
need(T.complete_export_EOF.status==="COMPLETE_MAIN3870_SOURCE_PREFLIGHT_EXPORT_EOF"&&T.complete_export_EOF.files===13&&T.complete_export_EOF.all_exported_bytes_unchanged===true,"complete original export EOF");
need(T.complete_files.length===13&&S.complete_original_report_identities.length===13&&Root.original_reports.length===13,"all three complete report inventories");
for(const name of names){
 const t=T.complete_files.filter(r=>r.path===name),s=S.complete_original_report_identities.filter(r=>r.path===name),r=Root.original_reports.filter(r=>r.path===B+"original-reports/"+name);
 need(t.length===1&&s.length===1&&r.length===1&&equal(t[0].identity,id(reportRaw[name]))&&equal(s[0].identity,id(reportRaw[name]))&&equal(pin(r[0]),id(reportRaw[name]))&&t[0].complete_original_bytes_received===true,"three whole receipt identities "+name);
}
need(S.actual_CPython_source_reports_received===true&&S.actual_complete_source_preflight_pass===true,"actual source report qualification received");
for(const key of ["whole_runtime_source_and_unit_files_independently_received_by_this_reader","actual_ELF_rows_received","archive_ZIP_bytes_received","native_executed","Torch_executed","old_image_qualification_transferred"])need(S[key]===false,"actual source receipt keeps unreceived boundary "+key);
need(Object.keys(evidence).length===22&&equal(Object.keys(evidence).sort(),Object.keys(input.fixed_actual_records).sort()),"all22 locked complete original receipt inputs");

const before=R["input-custody-before.json"],after=R["input-custody-after.json"],result=R["result.json"],context=R["workflow-context.json"];
const source=R["prepared/source/source-admission.json"],composition=R["prepared/source/composition.json"],prepared=R["prepared/report.json"],partition=R["prepared/partition/partition.json"],build=R["prepared/independent-check-only/build.json"],manifest=R["prepared/partition/manifest.json"];
const expectedContext={GITHUB_JOB:F.job_key,GITHUB_REF:"refs/heads/"+M.branch,GITHUB_REPOSITORY:"TrillionniumFoundation/HeptaTorch",GITHUB_RUN_ATTEMPT:"1",GITHUB_RUN_ID:String(run.id),GITHUB_SHA:run.head_sha,GITHUB_WORKFLOW_REF:"TrillionniumFoundation/HeptaTorch/"+F.workflow_path+"@refs/heads/"+M.branch};
for(const [name,r] of Object.entries({before,after,result,context}))need(equal(r.official_context,expectedContext),"whole original seven-field workflow context "+name);
need(before.phase==="before"&&after.phase==="after"&&before.actual_native_execution===false&&after.actual_native_execution===false&&after.all_inputs_unchanged===true,"exact before/after input custody");
need(equal(before.manifest,id(originals.source_preflight_manifest))&&equal(after.manifest,before.manifest)&&equal(before.complete_inputs,after.complete_inputs)&&equal(Object.keys(before.complete_inputs).sort(),Object.keys(M.inputs).sort())&&Object.keys(M.inputs).length===107,"complete107 unchanged original physical input rows");
for(const [path,expected] of Object.entries(M.inputs)){
 const row=before.complete_inputs[path];
 need(equal(row.identity,expected)&&Object.keys(row.physical).length===7&&["st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns"].every(k=>typeof row.physical[k]==="string")&&row.physical.st_size===String(expected.bytes),"complete actual physical source input "+path);
 need(equal(N.repository_inputs[path],expected),"current source contract preserves actual input "+path);
}
need(result.schema==="heptatorch.main3870.python-source-preflight.result.v1"&&result.status==="PASS_COMPLETE_MAIN3870_PYTHON_SOURCE_PREFLIGHT_ONLY"&&result.source_publication===run.head_sha&&equal(result.source,N.candidate)&&equal(result.Owner_source,N.Owner_source)&&result.functions===3870&&result.complete_fixed_inputs===107,"whole actual source verifier result");
need(result.actual_six_stage_composition_executed===true&&result.original_check_only_builder_executed===true&&result.all_inputs_unchanged===true&&result.old_global_prediction_accepted===false,"actual composition and original check-only completed without oldglobal promotion");
for(const key of ["HIA_VM_executed","native_executed","Torch_executed","runtime_qualified"])need(result[key]===false,"actual source verifier keeps unexecuted "+key);
need(result.qualification==="HOLD"&&context.native_executed===false&&context.result_exists===true,"actual native qualification remains pending");
need(Object.keys(result.complete_reports).length===7,"complete seven direct result report bindings");
for(const [name,expected] of Object.entries(result.complete_reports))need(reportRaw[name]!==undefined&&equal(id(reportRaw[name]),expected),"complete nested actual report "+name);
need(prepared.status==="PASS_WIDE_ADAM3870_CPYTHON_SOURCE_AND63_CHECK_ONLY"&&source.status==="PASS_COMPLETE_3870_WIDE_ADAM_CPYTHON_SOURCE_ONLY"&&equal(source.source,N.candidate)&&equal(prepared.source,N.candidate)&&equal(composition.source,N.candidate),"all complete source-stage outputs bind the same new source");
need(source.parent_functions===3777&&source.functions===3870&&source.unchanged_parent_functions===3757&&source.changed_parent_functions.length===20&&source.added_functions.length===93,"original20 changed and93 additional definitions retain3757 bodies");
need(source.complete_parent_inverse===true&&source.all_original_ABIs_preserved===true&&source.original_Python_checkers_executed===true&&source.complete_source_inputs_unchanged===true&&source.all_original_case_objects_unchanged===true&&source.original_Adam16_gate_unchanged===true,"original complete source boundaries and16-case gate remain preserved");
need(source.complete_original_source_and_SSA_checks.length===3898&&source.complete_scoped_calls.length===3898&&source.complete_scoped_calls.reduce((n,r)=>n+r.calls,0)===43366,"actual complete3898 source and call rows");
need(equal(source.complete_support,{owners:N.Owner_source,rng03:N.RNG_source,Owner_imports:21}),"current21-import Owner and separate RNG");
need(equal(source.original_native_limits,N.source_partition_limits)&&equal(source.original_packing_limits,N.source_packing_limits),"all original native and packing limits");
need(equal(source.complete_stage_inverses,composition.stages)&&composition.stages.length===6&&composition.stages.every(r=>r.global_inverse===true&&r.coordinate_inverse===true),"all six complete forward and two inverse stages");
need(equal(source.source_inputs,prepared.complete_package_inputs)&&Object.keys(source.source_inputs).length===102&&prepared.complete_all63_source_bytes_read_back===true,"all102 complete package inputs and63 readbacks");
need(equal(source.previous_four_platform_math_differences_preserved,A.historical_four_ULP_differences)&&source.previous_numerical_qualification_transferred===false&&source.native_image===null,"four historical platform differences and untransferred numerical qualification");
need(equal(prepared.complete_original_partition_report,partition)&&equal(prepared.complete_original_build_report,build)&&equal(prepared.source_report,id(reportRaw["prepared/source/source-admission.json"]))&&equal(prepared.partition_report,id(reportRaw["prepared/partition/partition.json"]))&&equal(prepared.independent_build_report,id(reportRaw["prepared/independent-check-only/build.json"])),"prepared report retains complete original child reports");
need(prepared.original_global_prediction_accepted===false&&prepared.source_external_call_prediction===39504&&prepared.actual_object_sizes_or_stack_checked===false&&prepared.native_image===null&&prepared.qualification==="HOLD"&&prepared.original_Adam16_or_other_case_objects_changed===false,"source preparation cannot confer native or case qualification");
for(const key of ["compiler_executed","linker_executed","HIA_VM_executed","native_executed","Torch_executed"])need(prepared[key]===false,"prepared stage keeps unexecuted "+key);
for(const [name,r] of Object.entries({partition,build})){
 need(r.status==="SOURCE_CHECKED_NATIVE_NOT_RUN"&&r.source_sha256===N.candidate.sha256&&r.functions===3870&&r.blocks===42163&&r.instructions===177871&&r.complete_core_bodies_matched===3870&&r.global_exports===3881&&r.units_planned===63,"complete original check-only counts "+name);
 need(r.manifest_sha256===id(reportRaw["prepared/partition/manifest.json"]).sha256,"exact original complete manifest "+name);
}
need(partition.complete_source_call_sites===43366&&partition.predicted_external_source_call_sites===39504&&partition.original_global_prediction_accepted===false&&partition.compiler_executed===false&&partition.runtime_executed===false&&partition.streamed_linker_native_qualification==="HOLD"&&partition.actual_ELF_relocation_rows_received===false&&partition.all_frozen_unit_identities_and_ABIs_reparsed===true,"oldglobal remainsfalse while63 source modules are checked");
need(build.processes.length===0&&build.units.length===0&&build.all_inputs_unchanged===true&&build.objects_reused===false&&build.result_executable_executed===false&&build.historical_runtime_executed===false&&build.torch_executed===false&&build.runtime_qualified===false&&equal(build.limits,N.source_partition_limits),"original buildercheck-only has no compiler or executable children");
need(reportRaw["prepared/partition/manifest.json"]===reportRaw["prepared/independent-check-only/manifest.json"]&&equal(id(reportRaw["prepared/partition/manifest.json"]),N.repository_inputs[N.source_namespace+"/manifest.json"]),"two original manifest files equal the complete frozen source manifest");
need(result.units.length===63&&manifest.units.length===63&&equal(S.complete_units,result.units),"all63 actual three-way source identities");
for(let i=0;i<63;i++){
 const row=result.units[i],m=manifest.units[i],p=N.source_namespace+"/units/"+row.name+".hepta";
 need(row.complete_three_way_equal===true&&m.name===row.name&&m.path==="units/"+row.name+".hepta"&&m.sha256===row.source.sha256&&equal(row.source,N.repository_inputs[p]),"actual original three-way source unit "+row.name);
}
need(prepared.partition_invocation.same_process===true&&prepared.partition_invocation.sys_argv_restored===true&&prepared.original_build_check_only.same_process===true&&prepared.original_build_check_only.native_children===0,"actual original same-process CLI and restored argv");
for(const [wholeName,indexName] of [["prepared/source/source-admission.json","prepared/source/source-admission.json.parts/index.json"],["prepared/report.json","prepared/report.json.parts/index.json"]]){
 const ix=R[indexName],raw=reportRaw[wholeName],bytes=U.utf8(raw);let offset=0;
 need(equal(ix.whole,id(raw))&&ix.maximum_part_bytes===900000&&ix.whole_reconstruction_exact===true&&ix.all_part_payloads_read_back===true&&ix.complete_original_report_retained===true,"complete original report sidecar index "+wholeName);
 for(let j=0;j<ix.parts.length;j++){const r=ix.parts[j];need(r.ordinal===j&&r.offset===offset&&r.bytes>0&&r.bytes<=900000&&offset+r.bytes<=bytes.length&&U.digest(bytes.slice(offset,offset+r.bytes))===r.sha256,"full received report reproduces original sidecar range "+wholeName+" "+j);offset+=r.bytes;}
 need(offset===bytes.length,"complete original sidecar byte coverage "+wholeName);
}
need(equal(S.source_prediction,{all_calls:43366,external_calls:39504,old_strict_threshold:32768,old_global_prediction_accepted:false})&&equal(Root.original_strict_source_call_prediction,S.source_prediction),"strict oldglobal predicate retained atfalse");
const qualification={
schema:"heptatorch.wide3870.fixed-actual-source-preflight-qualification.v1",
publication:Q.publication_commit,run_id:run.id,job_id:job.id,workflow_id:run.workflow_id,head_sha:run.head_sha,attempt:run.run_attempt,workflow_path:run.path,
status:S.status,source:clone(N.candidate),Owner_source:clone(N.Owner_source),RNG_source:clone(N.RNG_source),
complete_original_reports:names.map(name=>({path:Q.reports[name].origin.path,original_report_path:name,...id(reportRaw[name])})),
complete_evidence:clone(originalsReceived),original_counts:{official:49,transport:1188,semantic:20459,files:13,parts:16,chunks:55,bytes:3467415,functions:3870,scoped_functions:3898,units:63,inputs:107,source_calls:43366,external_source_calls:39504},
original_missing_reports:clone(T.complete_export.missing),complete_original_export_EOF:clone(T.complete_export_EOF),
artifact_metadata:clone(artifact),original_global_source_prediction:clone(S.source_prediction),
complete_original_scope:clone(Root.qualification_scope),
actual_CPython_source_report_qualification:true,whole_runtime_sources_received_by_this_activation:false,actual_ZIP_bytes_received:false,actual_ELF_received:false,
current_native_image:null,current_native_stack:null,compiler_executed:false,linker_executed:false,native_executed:false,application_executed:false,Torch_executed:false,
old_image_qualification_transferred:false,qualification:"SOURCE_PREFLIGHT_ADMITTED_INDEPENDENT_NATIVE_AND_APPLICATION_PENDING"};

const changes=[],states={native:originals.native_contract,application:originals.application_contract,workflow:originals.workflow};
function replace(kind,before,after,label){
 need(typeof before==="string"&&before.length>0&&before!==after,"nonempty exact edit "+label);
 const old=states[kind],count=old.split(before).length-1;need(count===1,"unique exact edit "+label);
 const at=old.indexOf(before),next=old.slice(0,at)+after+old.slice(at+before.length);
 changes.push({kind,label,at,before,after,before_source:id(old),after_source:id(next)});
 states[kind]=next;
}
function field(kind,object,key,value,label){
 const fragment=v=>"\n"+JSON.stringify({[key]:v},null,2).slice(2,-2);
 replace(kind,fragment(object[key]),fragment(value),label);object[key]=clone(value);
 need(states[kind]===JSON.stringify(object,null,2)+"\n","whole serialized field replacement "+label);
}
const nextN=clone(N),nextA=clone(A);
field("native",nextN,"native_execution_enabled",true,"enable only the new3870 native attempt after complete actual source receipt");
field("native",nextN,"source_preflight_actual_receipt",qualification,"bind all22 complete original source receipt inputs");
field("native",nextN,"qualification","SOURCE_PREFLIGHT_ADMITTED_INDEPENDENT_NATIVE_AND_APPLICATION_PENDING","source qualification is distinct from pending native and application");
field("native",nextN,"wide_application_entry_pending",false,"the complete48-and8 entry is now wired");
const repoInputs=clone(nextN.repository_inputs);
for(const [path,expected] of Object.entries(evidence)){need(!(path in repoInputs),"new exact published source evidence path "+path);repoInputs[path]=clone(expected);}
field("native",nextN,"repository_inputs",repoInputs,"pin every complete original source receipt without replacing prior inputs");
const nativePin=id(states.native);
field("application",nextA,"execution_enabled",true,"allow only the complete original48-and8 application after admitted new cold images");
field("application",nextA,"source_preflight_actual_receipt",qualification,"same exact actual source receipt in both contracts");
const producer=clone(nextA.native_producer);producer.contract=nativePin;
field("application",nextA,"native_producer",producer,"bind exact newly activated native contract while preserving historical draft origin");
field("application",nextA,"source_contract",nativePin,"same complete source/native contract identity");
field("application",nextA,"scope","SOURCE_PREFLIGHT_ADMITTED_COMPLETE48_AND8_PENDING_ON_BOTH_NEW3870_COLD_IMAGES","describe the enabled attempt without promoting an actual runtime result");
const applicationPin=id(states.application);
replace("workflow",'name: "HIA main3870 double-cold and original wide48-wide8 (inactive draft)"','name: "HIA main3870 double-cold and original wide48-wide8"',"remove only the obsolete draft title");
replace("workflow","jobs:\n  native:\n    if: false\n    runs-on: ","jobs:\n  native:\n    runs-on: ","enable the original single job after actual source admission");
const firstMarker="          sparse-checkout: |\n",sa=states.workflow.indexOf(firstMarker),sb=states.workflow.indexOf("      -\n",sa);
need(sa>=0&&sb>sa,"complete first current-workspace checkout");
const oldSparse=states.workflow.slice(sa,sb);
replace("workflow",oldSparse,oldSparse+"            "+B.slice(0,-1)+"\n","include immutable complete actual source evidence in existing checkout");
const ps=states.workflow.indexOf("          pins = "),pe=states.workflow.indexOf("\n          for name, pin in pins.items():",ps);
need(ps>=0&&pe>ps,"complete original current source pin dictionary");
const originalPins=clone(input.complete_fixed_workflow_pins),pins=clone(originalPins);
const encodePins=map=>JSON.stringify(Object.fromEntries(Object.keys(map).sort().map(k=>[k,map[k]])),null,2).split("\n").map((line,i)=>(i===0?"          pins = ":"          ")+line).join("\n");
need(states.workflow.slice(ps,pe)===encodePins(originalPins)&&Object.keys(pins).length===201,"all201 original complete current source pins are exact");
need(equal(pins[N.namespace+"/contract.json"],input.fixed_originals.native_contract)&&equal(pins[A.namespace+"/contract.json"],input.fixed_originals.application_contract),"both original contract pins in original workflow");
pins[N.namespace+"/contract.json"]=nativePin;pins[A.namespace+"/contract.json"]=applicationPin;
for(const [path,expected] of Object.entries(evidence)){need(!(path in pins),"append exact source evidence pin "+path);pins[path]=clone(expected);}
replace("workflow",states.workflow.slice(ps,pe),encodePins(pins),"complete223 source pins with only two prior contract identities changed");
replace("workflow","--contract-sha256 "+input.fixed_originals.native_contract.sha256,"--contract-sha256 "+nativePin.sha256,"exact native archive contract CLI");
replace("workflow",'assert hashlib.sha256(raw).hexdigest() == "'+input.fixed_originals.application_contract.sha256+'"','assert hashlib.sha256(raw).hexdigest() == "'+applicationPin.sha256+'"',"exact historical reference admission contract assertion");
replace("workflow","--contract-sha256 "+input.fixed_originals.application_contract.sha256,"--contract-sha256 "+applicationPin.sha256,"exact complete application controller contract CLI");
const inverses=[];
for(const kind of ["native","application","workflow"]){
 let g=states[kind],p=states[kind];
 for(const row of changes.filter(r=>r.kind===kind).reverse()){
  need(equal(id(g),row.after_source)&&equal(id(p),row.after_source),"inverse intermediate complete source "+row.label);
  need(g.split(row.after).length-1===1&&p.slice(row.at,row.at+row.after.length)===row.after,"both inverse contexts "+row.label);
  g=g.replace(row.after,row.before);p=p.slice(0,row.at)+row.before+p.slice(row.at+row.after.length);
  need(equal(id(g),row.before_source)&&g===p,"both exact full-source inverse results "+row.label);
 }
 const before=kind==="native"?originals.native_contract:kind==="application"?originals.application_contract:originals.workflow;
 need(g===before&&p===before,"entire fixed original recovered "+kind);
 inverses.push({kind,original:id(before),current:id(states[kind]),global_inverse:true,coordinate_inverse:true});
}
const originalSteps=originals.workflow.split("      -\n"),newSteps=states.workflow.split("      -\n");
need(originalSteps.length===19&&newSteps.length===19,"same18 complete workflow steps");
const changedSteps=[0,4,5,12,14],unchangedSteps=[];
for(let i=0;i<18;i++)if(!changedSteps.includes(i)){need(originalSteps[i+1]===newSteps[i+1],"whole original workflow step unchanged "+i);unchangedSteps.push(i);}
need(!/^    env:\r?$/m.test(states.workflow)&&!/^    if: false\r?$/m.test(states.workflow),"no invalid job env or inactive job remains");
need(!states.workflow.includes(input.fixed_originals.native_contract.sha256)&&!states.workflow.includes(input.fixed_originals.application_contract.sha256),"no stale contract CLI or pin remains");
need(Object.keys(pins).length===223,"exact223 complete current-workspace input pins");
for(const [path,expected] of Object.entries(originalPins))if(![N.namespace+"/contract.json",A.namespace+"/contract.json"].includes(path))need(equal(pins[path],expected),"all other original workflow source pins unchanged "+path);
need(equal(nextN.local_inputs,N.local_inputs)&&equal(nextN.base_inputs,N.base_inputs)&&equal(nextN.qualified_streamed_linker,N.qualified_streamed_linker)&&equal(nextN.qualified_recorded_builder,N.qualified_recorded_builder),"all original controller toolchain and builder source identities unchanged");
need(equal(nextN.limits,N.limits)&&equal(nextN.source_packing_limits,N.source_packing_limits)&&equal(nextN.source_partition_limits,N.source_partition_limits)&&equal(nextN.original_global_source_prediction,N.original_global_source_prediction)&&nextN.original_global_source_prediction.accepted===false,"every native and source budget unchanged including failed strict oldglobal prediction");
for(const key of ["profiles","comparison","public_fields","archived_reference_fields","expected_populations","historical_reference","historical_four_ULP_differences","option_domain_426","local_inputs","original_resource_limits","native_original_limits","source_partition_limits","source_packing_limits","original_global_source_prediction"])need(equal(nextA[key],A[key]),"entire original application contract domain unchanged "+key);
for(const obj of [nextN,nextA]){
 for(const key of ["current_runtime_image","current_runtime_ELF","current_runtime_stack"])need(obj[key]===null,"actual new runtime evidence remainsnull "+key);
 for(const key of ["compiler_executed","linker_executed","application_executed","Torch_executed","runtime_qualified"])need(obj[key]===false,"new actual execution remainsfalse "+key);
}
need(nextA.original_reference_received===false&&nextA.current_native_qualification_transferred===false&&nextA.old_c55d_or8492_image_reused===false&&nextA.old_Adam16_result_inherited===false,"no reference restoration or old numerical/image qualification is fabricated");
const files={[N.namespace+"/contract.json"]:states.native,[A.namespace+"/contract.json"]:states.application,[N.workflow_path]:states.workflow};
return {schema:"heptatorch.wide3870.complete-source-qualified-activation.v1",status:"PASS_SOURCE_RECEIPT_BOUND_ACTIVATION_SOURCE_ONLY",checks:checks.length,complete_checks:checks,files,
complete_original_sources:originals,complete_edits:changes,complete_both_inverses:inverses,complete_actual_source_qualification:qualification,
complete_actual_receipt_inputs:originalsReceived,complete_current_workflow_pins:pins,unchanged_original_steps:unchangedSteps,changed_original_steps:changedSteps,workflow_steps:18,
native_execution_enabled:true,application_execution_enabled:true,current_runtime_image:null,current_runtime_ELF:null,current_runtime_stack:null,
compiler_executed:false,linker_executed:false,application_executed:false,Torch_executed:false,workflow_dispatched:false,ref_written:false,
prior_inactive_publication:input.inactive_publication,actual_source_publication:Q.publication_commit,
qualification:"ACTIVATION_READY_FOR_ROOT_REVIEW_AND_ONE_NEW_DOUBLE_COLD_PLUS_COMPLETE48_AND8_ATTEMPT"};
}
