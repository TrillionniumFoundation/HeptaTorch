function activate3908DptrNativeCascade(input,U){
"use strict";
const id=x=>U.identity(x),clone=x=>JSON.parse(JSON.stringify(x));
function sorted(x){if(Array.isArray(x))return x.map(sorted);if(x&&typeof x==="object")return Object.fromEntries(Object.keys(x).sort().map(k=>[k,sorted(x[k])]));return x;}
const same=(a,b)=>JSON.stringify(sorted(a))===JSON.stringify(sorted(b)),dump=x=>JSON.stringify(x,null,2)+"\n",sdump=x=>dump(sorted(x));
const checks=[],need=(ok,why)=>{if(!ok)throw Error("dptr activation: "+why);checks.push(why);};
const ns={native:"tools/current_runtime/main3908_dptr_inline_native_v1",app:"tests/main3908_dptr_inline_public48_v1",archive:"tools/current_runtime/main3908_dptr_inline_application_gate_v1",source:"tools/current_runtime/main3908_dptr_inline_source_v1",preflight:"tools/current_runtime/main3908_dptr_inline_preflight_v1",workflow:".github/workflows/hia-main3908-dptr-inline-native.yml"};
const source={bytes:13712857,sha256:"75f59c2b1e25f6a59802d71a00292200017e5e38eeea010337cf74fae5740a38"};
need(input&&input.schema==="heptatorch.main3908.dptr-inline.complete-activation-input.v1","exact parameter envelope");
need(input.disabled_publication==="7e6894c87b2e94e424825e5ce46345cd2222ba45","fixed published disabled source");
need(typeof input.complete_actual_qualification_template==="string"&&input.complete_actual_qualification_template.length>0,"complete actual qualification template required");
need(/^[0-9a-f]{40}$/.test(input.actual_receipt_publication||"")&&!/^0{40}$/.test(input.actual_receipt_publication)
 &&input.actual_receipt_publication!==input.disabled_publication
 &&input.actual_receipt_publication!=="4dc5adb46558401ec5e4897fb404423ec44a1e4e","actual independent receipt publication supplied by Root");
need(same(id(input.complete_actual_qualification_template),input.actual_qualification_template_identity),"whole actual template identity");
need(same(id(input.complete_production_roster),{bytes:22174,sha256:"43a7b3a6d4b91589d5ecb99d63ab17adc5a74ed8059f92a55846c0faea03311d"}),"exact original80 complete roster");
const beforeRows=JSON.parse(input.complete_production_roster),B=input.complete_before_files;
need(beforeRows.length===80&&Object.keys(B).length===80&&new Set(beforeRows.map(r=>r.path)).size===80,"all80 complete original beforeimages");
for(const r of beforeRows)need(r.whole_readback===true&&typeof B[r.path]==="string"&&same(id(B[r.path]),{bytes:r.bytes,sha256:r.sha256}),"whole original source "+r.path);
const q=JSON.parse(input.complete_actual_qualification_template),template=clone(q);
need(q.schema==="heptatorch.main3908.dptr-inline.fixed-complete-actual-source-preflight-qualification.v1"
 &&q.status==="PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_DPTR_INLINE_SOURCE_REPORTS_ONLY","actual qualification schema/status");
need(q.publication===null,"qualification template awaits only the actual Root evidence publication");
need(q.source_publication==="4dc5adb46558401ec5e4897fb404423ec44a1e4e"&&q.head_sha===q.source_publication
 &&q.run_id===50555347731&&q.job_id===155993416928&&q.attempt===1
 &&Number.isSafeInteger(q.workflow_id)&&q.workflow_id>0
 &&q.workflow_path===".github/workflows/hia-main3908-dptr-inline-source-preflight.yml","exact actual source run/job/head/workflow");
need(same(q.source,source)&&q.actual_CPython_source_report_qualification===true&&q.complete_reports_independently_received===true
 &&q.old_image_qualification_transferred===false&&q.current_native_image===null,"source-only actual prerequisite without image transfer");
for(const k of ["actual_ELF_relocation_rows_received","actual_archive_ZIP_received","actual_performance_compared","actual_stack_checked"])
 need(!Object.hasOwn(q,k)||q[k]===false,"no predeclared native/archive/performance result "+k);
const roles=["official/run","official/jobs","official/artifacts","official/whole_log","review/transport","review/semantic","review/report_roster"];
need(Array.isArray(q.complete_evidence)&&q.complete_evidence.length===7&&same(q.complete_evidence.map(r=>r.role).sort(),[...roles].sort()),"all seven complete evidence roles");
const expectedPaths=["input-custody-before.json","prepared/source/composition.json","prepared/source/source-admission.json","prepared/source/source-admission.json.parts/index.json","prepared/partition/manifest.json","prepared/partition/partition.json","prepared/independent-check-only/build.json","prepared/independent-check-only/manifest.json","prepared/report.json","prepared/report.json.parts/index.json","input-custody-after.json","result.json","workflow-context.json","prepared/parent-preparation/report.json","prepared/parent-preparation/source/composition.json","prepared/parent-preparation/source/source-admission.json","prepared/parent-preparation/source/source-admission.json.parts/index.json"];
function safePath(p){return typeof p==="string"&&p.startsWith("reports/")&&!p.includes("\\")&&p.split("/").every(x=>x&&x!=="."&&x!=="..");}
function identityPin(p){return p&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256);}
const evidencePins={};
function addPin(p,w){need(safePath(p)&&identityPin(w),"canonical complete actual evidence pin "+p);const pin={bytes:w.bytes,sha256:w.sha256};if(Object.hasOwn(evidencePins,p))need(same(evidencePins[p],pin),"same repeated actual storage identity "+p);else evidencePins[p]=pin;}
for(const e of q.complete_evidence)addPin(e.path,e);
need(Array.isArray(q.complete_original_reports)&&q.complete_original_reports.length===17
 &&same(q.complete_original_reports.map(r=>r.path).sort(),[...expectedPaths].sort()),"all17 exact original report paths");
let rawBytes=0,partCount=0;
for(const r of q.complete_original_reports){
 need(identityPin(r.identity)&&r.identity.bytes>0&&Array.isArray(r.complete_parts)&&r.complete_parts.length>0,"whole original report "+r.path);
 let offset=0;for(const [ordinal,p]of r.complete_parts.entries()){
  need(p.index===ordinal&&Number.isSafeInteger(p.start)&&p.start===offset&&Number.isSafeInteger(p.end)
   &&p.end>p.start&&p.end-p.start<=900000&&identityPin(p.identity)&&p.identity.bytes===p.end-p.start
   &&p.storage&&same(p.identity,{bytes:p.storage.bytes,sha256:p.storage.sha256})
   &&/^[0-9a-f]{40}$/.test(p.storage.blob_sha),"every contiguous original storage part "+r.path+"/"+ordinal);
  addPin(p.storage.path,p.storage);offset=p.end;partCount++;
 }need(offset===r.identity.bytes,"complete original report storage extent "+r.path);rawBytes+=offset;
}
need(partCount===31&&q.original_counts&&q.original_counts.storage_parts===partCount&&q.original_counts.raw_bytes===rawBytes,"all31 actual storage parts and original byte total");
need(same(evidencePins,input.evidence_repository_inputs),"exact complete7-plus31 evidence pin union without omitted or extra inputs");
need(q.original_missing_reports?.length===1&&q.original_missing_reports[0]==="prepared/failure.json"
 &&q.original_export_EOF?.all_exported_bytes_unchanged===true&&q.original_export_EOF?.files===17,"original export EOF and failure absence");
need(typeof q.exact_transport_status==="string"&&q.exact_transport_status.startsWith("PASS_")
 &&typeof q.exact_semantic_status==="string"&&q.exact_semantic_status.startsWith("PASS_"),"complete actual byte and semantic status fields");
for(const [field,role]of [["complete_original_job_log","official/whole_log"],["complete_transport_receipt","review/transport"],["complete_semantic_receipt","review/semantic"]]){
 const e=q.complete_evidence.find(r=>r.role===role);need(same(q[field],{bytes:e.bytes,sha256:e.sha256})&&e.bytes>0,"whole evidence identity "+field);
}
need(Array.isArray(q.original_required_job_steps)&&q.original_required_job_steps.length>0
 &&new Set(q.original_required_job_steps.map(r=>r.number)).size===q.original_required_job_steps.length
 &&q.original_required_job_steps.every(r=>Number.isSafeInteger(r.number)&&r.number>0&&typeof r.name==="string"&&r.name.length>0),"complete exact original job step list");
need(q.complete_official_context?.GITHUB_RUN_ID==="50555347731"&&q.complete_official_context?.GITHUB_RUN_ATTEMPT==="1"
 &&q.complete_official_context?.GITHUB_SHA===q.source_publication
 &&Array.isArray(q.complete_artifact_metadata)&&q.complete_artifact_metadata.length>0,"complete original context and artifact metadata");
q.publication=input.actual_receipt_publication;
const files={...B},derivations=[];
function textEdit(path,edits){
 let raw=files[path];const original=raw,rows=[];
 for(const [before,after,reason]of edits){need(typeof before==="string"&&before&&before!==after&&raw.split(before).length===2,"unique text edit "+path+" "+reason);
  const at=raw.indexOf(before),prior=id(raw);raw=raw.slice(0,at)+after+raw.slice(at+before.length);
  rows.push({at,before,after,reason,before_source:prior,after_source:id(raw)});
 }
 let global=raw,coord=raw;
 for(const e of [...rows].reverse()){need(global.split(e.after).length===2&&coord.slice(e.at,e.at+e.after.length)===e.after,"both exact inverse contexts "+path);global=global.replace(e.after,e.before);coord=coord.slice(0,e.at)+e.before+coord.slice(e.at+e.after.length);}
 need(global===original&&coord===original,"complete text double inverse "+path);
 files[path]=raw;derivations.push({path,kind:"exact_text",complete_before:original,complete_after:raw,before:id(original),after:id(raw),edits:rows,global_inverse:true,coordinate_inverse:true});
 return rows;
}
function jsonEdit(path,value,sortKeys){
 const original=files[path],old=JSON.parse(original),after=sortKeys?sdump(value):dump(value);
 need((sortKeys?sdump(old):dump(old))===original,"original complete JSON serialization "+path);
 need(after!==original,"nonempty exact JSON change "+path);
 const keys=[...new Set([...Object.keys(old),...Object.keys(value)])].sort(),changes=keys.filter(k=>Object.hasOwn(old,k)!==Object.hasOwn(value,k)||!same(old[k]??null,value[k]??null))
 .map(key=>({key,before_present:Object.hasOwn(old,key),after_present:Object.hasOwn(value,key),complete_before:old[key]??null,complete_after:value[key]??null}));
 const undo=clone(value);for(const e of [...changes].reverse()){if(e.before_present)undo[e.key]=e.complete_before;else delete undo[e.key];}
 need((sortKeys?sdump(undo):dump(undo))===original,"entire JSON field inverse "+path);
 files[path]=after;derivations.push({path,kind:"exact_complete_JSON_fields",complete_before:original,complete_after:after,before:id(original),after:id(after),changes,complete_field_inverse:true,
  complete_whole_text_inverse:{before:original,after},global_inverse:true,coordinate_inverse:true});
 return after;
}
const nativePath=ns.native+"/contract.json",appPath=ns.app+"/contract.json",subPath=ns.app+"/original16/contract.json",archivePath=ns.archive+"/contract.json";
const oldN=JSON.parse(B[nativePath]),N=clone(oldN),oldA=JSON.parse(B[appPath]),A=clone(oldA),oldS=JSON.parse(B[subPath]),S=clone(oldS),oldW=JSON.parse(B[archivePath]),W=clone(oldW);
need(oldN.native_execution_enabled===false&&oldA.execution_enabled===false&&oldS.execution_enabled===false
 &&oldN.source_publication_commit===null&&oldN.source_preparation_publication_commit===null
 &&oldN.source_preflight_actual_receipt.actual_CPython_source_report_qualification===false,"complete disabled starting state");
need(same(q.Owner_source,N.Owner_source)&&same(q.RNG_source,N.RNG_source),"unchanged21-import Owner and RNG");
textEdit(ns.native+"/source-qualification.json",[[files[ns.native+"/source-qualification.json"],dump(q),"entire original disabled qualification to exact actual template"]]);
const nativeActivationBefore="This source package is disabled. Activation requires the complete actual new dptr source-preflight receipt, every original report and its bound producing metadata; official success alone is insufficient. `source-qualification.json` is an explicit HOLD until that evidence exists.";
const nativeActivationAfter="This source package is enabled for fresh native construction only after the complete actual source-preflight receipt from run50555347731 and all17 original reports were bound to evidence publication `"+q.publication+"`. `source-qualification.json` records this source-only prerequisite. No native image, numerical result, stack result or performance result is predeclared.";
textEdit(ns.native+"/README.md",[[nativeActivationBefore,nativeActivationAfter,"actual complete source prerequisite; native results remain pending"]]);
N.source_publication_commit=q.source_publication;N.source_preparation_publication_commit=q.source_publication;
N.source_preflight_actual_receipt=clone(q);N.native_execution_enabled=true;
N.qualification="ACTUAL_SOURCE_BOUND_NATIVE_ELF_STACK_AND_ORIGINAL48X2_PENDING";
for(const [path,pin]of Object.entries(evidencePins)){need(!Object.hasOwn(N.repository_inputs,path),"new receipt path does not shadow existing input "+path);N.repository_inputs[path]=clone(pin);}
for(const name of Object.keys(N.local_inputs))N.local_inputs[name]=id(files[ns.native+"/"+name]);
jsonEdit(nativePath,N,true);
S.source_publication=q.source_publication;S.source_preflight_publication=q.publication;S.native_contract=id(files[nativePath]);
S.execution_enabled=true;S.actual_source_preflight=clone(q);
S.native_producer_files=Object.fromEntries(Object.entries(N.local_inputs).map(([name,pin])=>[ns.native+"/"+name,pin]));
S.native_producer_files[nativePath]=id(files[nativePath]);
for(const name of Object.keys(S.files))need(same(S.files[name],id(files[ns.app+"/original16/"+name])),"unchanged complete23 subordinate source "+name);
jsonEdit(subPath,S,false);
const appActivationBefore="This package is disabled until the complete actual new source-preflight reports are received and bound.";
const appActivationAfter="This package is enabled for the two new images constructed in the current job after the complete actual source-preflight reports from run50555347731 are bound to evidence publication `"+q.publication+"`.";
textEdit(ns.app+"/README.md",[[appActivationBefore,appActivationAfter,"actual source receipt bound; numerical predicates unchanged"]]);
A.execution_enabled=true;A.source_preflight_actual_receipt=clone(q);
A.native_producer.contract=id(files[nativePath]);A.native_producer.source_publication=q.source_publication;A.source_contract=id(files[nativePath]);
A.original_adam16_replay.contract=id(files[subPath]);
A.application_execution_boundary.current_workflow_application_step_installed=true;
const ledgerPath=ns.app+"/inline-source-derivation.json",L=JSON.parse(B[ledgerPath]);
for(const name of ["README.md","original16/contract.json"]){
 const rows=L.complete_derived_sources.filter(r=>r.name===name);need(rows.length===1,"one whole original application derivation "+name);
 const row=rows[0],before=B[ns.app+"/"+name],after=files[ns.app+"/"+name];
 need(row.complete_after===before&&same(row.after_identity,id(before)),"entire previous application derivation endpoint "+name);
 row.edits.push({before,after,positions:[0],occurrences:1,whole_before:id(before),whole_after:id(after),label:"actual complete source receipt activation only"});
 row.complete_after=after;row.after_identity=id(after);
}
L.complete_candidate_contract_fields=Object.fromEntries(Object.entries(A).filter(([k])=>!["local_inputs","source_derivation"].includes(k)));
jsonEdit(ledgerPath,L,false);
A.source_derivation=id(files[ledgerPath]);
for(const name of Object.keys(A.local_inputs))A.local_inputs[name]=id(files[ns.app+"/"+name]);
jsonEdit(appPath,A,false);
const driverPath=ns.archive+"/archive_windows.py",derPath=ns.archive+"/archive-derivation.json";
const oldContractLiteral='dict(bytes='+id(B[nativePath]).bytes+',\n             sha256="'+id(B[nativePath]).sha256+'")';
const newContractLiteral='dict(bytes='+id(files[nativePath]).bytes+',\n             sha256="'+id(files[nativePath]).sha256+'")';
const addedDriverEdits=textEdit(driverPath,[[oldContractLiteral,newContractLiteral,"entire activated native contract; original exporter and caps unchanged"]]);
const D=JSON.parse(B[derPath]);
need(D.complete_after===B[driverPath]&&same(D.current,id(B[driverPath])),"complete original archive derivation endpoint");
D.edits.push(...addedDriverEdits);D.complete_after=files[driverPath];D.current=id(files[driverPath]);
jsonEdit(derPath,D,false);
W.native_contract=id(files[nativePath]);W.application_contract.identity=id(files[appPath]);
for(const path of Object.keys(W.complete_repository_inputs))if(Object.hasOwn(files,path))W.complete_repository_inputs[path]=id(files[path]);
for(const name of Object.keys(W.local_inputs))W.local_inputs[name]=id(files[ns.archive+"/"+name]);
jsonEdit(archivePath,W,false);
const workflowBefore=B[ns.workflow],marker="    steps:\n",split=workflowBefore.indexOf(marker);
need(split>=0&&workflowBefore.indexOf(marker,split+marker.length)<0,"one complete original workflow");
const oldHeader=workflowBefore.slice(0,split+marker.length),oldSteps=workflowBefore.slice(split+marker.length).split("      -\n").slice(1).map(s=>"      -\n"+s),steps=[...oldSteps];
need(oldSteps.length===18,"original18 workflow steps");
function once(s,b,a,why){need(b!==a&&s.split(b).length===2,"one workflow edit "+why);return s.replace(b,a);}
function mapAt(s,ordinal){let at=-1,from=0;for(let i=0;i<=ordinal;i++){at=s.indexOf("          pins = {",from);need(at>=0,"whole workflow pin map "+ordinal);from=at+1;}const start=at+"          pins = ".length;let end=start,depth=0,quote=false,escape=false;
 for(;end<s.length;end++){const ch=s[end];if(quote){if(escape)escape=false;else if(ch==="\\")escape=true;else if(ch==='"')quote=false;}else if(ch==='"')quote=true;else if(ch==="{")depth++;else if(ch==="}"&&--depth===0){end++;break;}}
 const raw=s.slice(start,end),value=JSON.parse(raw.split("\n").map((line,i)=>i?line.slice(10):line).join("\n"));return {start,end,raw,value};
}
const literal=x=>JSON.stringify(x,null,2).split("\n").map((s,i)=>i?"          "+s:s).join("\n");
let header=once(oldHeader,'    if: "false"','    if: "true"',"only job enable condition");
const oldNativeMap=mapAt(steps[4],0);
need(Object.keys(oldNativeMap.value).length===359,"entire original359 native source inputs");
const nativePins=clone(JSON.parse(files[nativePath]).repository_inputs);
for(const row of beforeRows.filter(r=>r.path.startsWith(ns.native+"/")))nativePins[row.path]=id(files[row.path]);
const beforeNativePins=clone(oldN.repository_inputs);
for(const row of beforeRows.filter(r=>r.path.startsWith(ns.native+"/")))beforeNativePins[row.path]=id(B[row.path]);
need(same(oldNativeMap.value,beforeNativePins),"all original workflow native pins match actual80 source");
steps[4]=steps[4].slice(0,oldNativeMap.start)+literal(nativePins)+steps[4].slice(oldNativeMap.end);
steps[4]=once(steps[4],"assert len(pins)==359","assert len(pins)=="+Object.keys(nativePins).length,"complete current evidence-plus-native population");
const historical=mapAt(steps[5],0),oldWindow=mapAt(steps[5],1);
need(Object.keys(historical.value).length===135&&Object.keys(oldWindow.value).length===5,"fixed historical135 and archive5 maps");
const windowPins=Object.fromEntries(beforeRows.filter(r=>r.path.startsWith(ns.archive+"/")).map(r=>[r.path,id(files[r.path])]));
need(same(oldWindow.value,Object.fromEntries(beforeRows.filter(r=>r.path.startsWith(ns.archive+"/")).map(r=>[r.path,id(B[r.path])]))),"all original archive workflow pins");
steps[5]=steps[5].slice(0,oldWindow.start)+literal(windowPins)+steps[5].slice(oldWindow.end);
steps[5]=once(steps[5],"--contract-sha256 "+id(B[archivePath]).sha256,"--contract-sha256 "+id(files[archivePath]).sha256,"archive source checker full contract");
steps[12]=once(steps[12],"--contract-sha256 "+id(B[appPath]).sha256,"--contract-sha256 "+id(files[appPath]).sha256,"complete original48 application contract");
steps[14]=once(steps[14],"--contract-sha256 "+id(B[nativePath]).sha256,"--contract-sha256 "+id(files[nativePath]).sha256,"archive current native contract");
steps[14]=once(steps[14],"--transport-contract-sha256 "+id(B[archivePath]).sha256,"--transport-contract-sha256 "+id(files[archivePath]).sha256,"archive full window contract");
const allEvidencePaths=Object.keys(evidencePins),pieces=allEvidencePaths.map(p=>p.split("/"));let prefix=[...pieces[0]];
for(const p of pieces)while(prefix.length&&!prefix.every((x,i)=>p[i]===x))prefix.pop();
need(prefix.length>=2&&prefix[0]==="reports","exact evidence checkout remains within fixed reports directory");
const evidenceRoot=prefix.join("/"),existingCheckout=steps[0].split("\n").filter(l=>/^            [^ ]/.test(l)).map(l=>l.trim());
const missing=allEvidencePaths.filter(p=>!existingCheckout.some(root=>p===root||p.startsWith(root+"/")));
if(missing.length){need(missing.every(p=>p.startsWith(evidenceRoot+"/")||p===evidenceRoot),"one exact added receipt checkout prefix");steps[0]+=(steps[0].endsWith("\n")?"":"\n")+"            "+evidenceRoot+"\n";}
need(mapAt(steps[5],0).raw===historical.raw,"all135 original reference pins byte-preserved");
const workflowAfter=header+steps.join("");
const workflowSteps=steps.map((s,i)=>s===oldSteps[i]?null:{ordinal:i+1,complete_before:oldSteps[i],complete_after:s,before:id(oldSteps[i]),after:id(s)}).filter(Boolean);
let inverse=workflowAfter;for(const row of [...workflowSteps].reverse())inverse=once(inverse,row.complete_after,row.complete_before,"complete step inverse "+row.ordinal);
inverse=once(inverse,header,oldHeader,"complete header inverse");need(inverse===workflowBefore,"complete original18-step workflow inverse");
files[ns.workflow]=workflowAfter;
derivations.push({path:ns.workflow,kind:"complete18_step_workflow",complete_before:workflowBefore,complete_after:workflowAfter,before:id(workflowBefore),after:id(workflowAfter),header:{complete_before:oldHeader,complete_after:header},complete_step_changes:workflowSteps,complete_original_step_count:18,complete_current_step_count:18,complete_whole_inverse:true});
const allowed=new Set([ns.native+"/source-qualification.json",ns.native+"/README.md",nativePath,subPath,ns.app+"/README.md",ledgerPath,appPath,driverPath,derPath,archivePath,ns.workflow]);
const changed=beforeRows.filter(r=>files[r.path]!==B[r.path]);
need(changed.length===11&&same(changed.map(r=>r.path).sort(),[...allowed].sort())&&derivations.length===11,"only11 activation and dependent metadata/pin files");
for(const r of beforeRows)if(!allowed.has(r.path))need(files[r.path]===B[r.path],"unchanged entire production source "+r.path);
const currentRows=beforeRows.map(r=>({path:r.path,...id(files[r.path]),changed:allowed.has(r.path),original_blob:r.blob}));
return {schema:"heptatorch.main3908.dptr-inline.complete-activation-cascade.v1",status:"SOURCE_READY_FOR_ROOT_PUBLICATION_ACTUAL_NATIVE_NOT_EXECUTED",
 disabled_publication:input.disabled_publication,actual_receipt_publication:q.publication,source_publication:q.source_publication,
 source,complete_original_production_roster_identity:id(input.complete_production_roster),complete_original80:beforeRows,
 complete_actual_qualification_template:input.complete_actual_qualification_template,
 complete_actual_qualification_template_identity:id(input.complete_actual_qualification_template),
 complete_qualification_publication_only_edit:{before:null,after:q.publication,all_other_fields_unchanged:same({...q,publication:null},template)},
 complete_evidence_repository_inputs:evidencePins,
 complete_current80:currentRows,complete_changed_files:Object.fromEntries(changed.map(r=>[r.path,files[r.path]])),
 complete_derivations:derivations,complete_native_workflow_pins:nativePins,complete_archive_workflow_pins:windowPins,
 complete_historical_workflow_pins:historical.value,complete_unchanged_steps:steps.map((s,i)=>s===oldSteps[i]?i+1:null).filter(x=>x!==null),
 source_qualification_bound:true,workflow_enabled:true,checks,check_count:checks.length,
 complete80_beforeimages_required:true,old_disabled_package_preserved:true,
 native_code_changed:false,application_math_changed:false,Owner_changed:false,limits_changed:false,
 native_image:null,native_executed:false,Torch_executed:false,archive_executed:false,performance_measured:false,
 native_qualification:"HOLD_ACTUAL_NATIVE_ELF_STACK_AND_BEHAVIOR_REQUIRED",numeric_qualification:"HOLD",
 refs_modified:false};
}
