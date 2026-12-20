async function replay3908DptrNativeGateSource(ready,fetchRaw,onEvent){
"use strict";
const U=new Function(ready.complete_identity_source)(),id=x=>U.identity(x),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),dump=x=>JSON.stringify(x,null,2)+"\n";
const received=new Map(),checks=[],stage_receipts=[];
function need(v,m){if(!v)throw Error("dptr native full source replay: "+m);checks.push(m);}
async function get(pin,role){
 need(pin&&/^[0-9a-f]{40}$/.test(pin.blob)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[0-9a-f]{64}$/.test(pin.sha256),"complete immutable locator "+role);
 const raw=await fetchRaw(pin.blob);need(typeof raw==="string"&&same(id(raw),{bytes:pin.bytes,sha256:pin.sha256}),"whole raw bytes "+role);
 const row={blob:pin.blob,bytes:pin.bytes,sha256:pin.sha256};if(received.has(pin.blob))need(same(received.get(pin.blob),row),"same complete repeated object "+role);else received.set(pin.blob,row);
 if(onEvent)await onEvent({kind:"whole_input",role,identity:row,unique_received:received.size});
 return raw;
}
const manifestRaw=await get(ready.input,"final-input-manifest"),M=JSON.parse(manifestRaw);
need(M.schema==="heptatorch.main3908.dptr-inline.native-source-review-input-locators.v1","exact input schema");
need(M.identity.complete_source===ready.complete_identity_source&&same(id(ready.complete_identity_source),M.identity.identity),"whole identity implementation");
const stages={};
for(const key of ["core","contract","app","archive","workflow"]){
 const p=M.stages[key],inputRaw=await get(p.input,key+"/input"),input=JSON.parse(inputRaw),program=await get(p.generator,key+"/generator"),expectedRaw=await get(p.result,key+"/complete-result");
 const generated=new Function("return ("+program+");")()(input,U);
 need(dump(generated)===expectedRaw,"entire generated result byte-equal "+key);
 stage_receipts.push({stage:key,input:id(inputRaw),program:id(program),complete_result:id(expectedRaw),complete_original_beforeimages_retained:true,whole_result_equal:true});
 stages[key]={input,result:generated};
 if(onEvent)await onEvent({kind:"stage_complete",stage:key,complete_result:id(expectedRaw)});
}
need(JSON.stringify(stages.contract.input.complete_core_files)===JSON.stringify(stages.core.result.complete_files),"core->native exact files");
stages.contract.input.complete_core_files=stages.core.result.complete_files;
need(stages.app.input.complete_native_contract===stages.contract.result.complete_files["contract.json"],"native->app exact contract");
need(stages.archive.input.complete_native_contract===stages.contract.result.complete_files["contract.json"]&&JSON.stringify(stages.archive.input.complete_application_files)===JSON.stringify(stages.app.result.complete_files),"native/app->archive exact files");
stages.archive.input.complete_application_files=stages.app.result.complete_files;
need(JSON.stringify(stages.workflow.input.native_files)===JSON.stringify(stages.contract.result.complete_files)&&JSON.stringify(stages.workflow.input.app_files)===JSON.stringify(stages.app.result.complete_files)&&JSON.stringify(stages.workflow.input.archive_files)===JSON.stringify(stages.archive.result.complete_files),"workflow exact three complete source sets");
stages.workflow.input.native_files=stages.contract.result.complete_files;stages.workflow.input.app_files=stages.app.result.complete_files;stages.workflow.input.archive_files=stages.archive.result.complete_files;
const source={};for(const[name,p]of Object.entries(M.source))source[name]=await get(p,"source-provider/"+name);
const productionRaw=await get(M.production_roster,"corrected-production-roster"),production=JSON.parse(productionRaw);
const rosterCorrectionRaw=await get(M.roster_correction,"complete-roster-path-correction"),rosterCorrection=JSON.parse(rosterCorrectionRaw);
const oldRosterDocument=JSON.parse(await get(M.old_roster,"original-wrong-path-roster"));
need(oldRosterDocument.schema==="heptatorch.main3908.dptr-inline.disabled-native-original48-production-roster.v1"&&oldRosterDocument.complete_file_count===80,"exact original publication roster envelope");
const oldRoster=oldRosterDocument.complete_files;
need(JSON.stringify(rosterCorrection.complete_before)===JSON.stringify(oldRoster)&&JSON.stringify(rosterCorrection.complete_after)===JSON.stringify(production),"entire first wrong-path roster and exact corrected roster retained");
const origins=[...Object.entries(stages.contract.result.complete_files).map(([n,raw])=>({path:M.namespaces.native+"/"+n,raw})),...Object.entries(stages.app.result.complete_files).map(([n,raw])=>({path:M.namespaces.app+"/"+n,raw})),...Object.entries(stages.archive.result.complete_files).map(([n,raw])=>({path:M.namespaces.archive+"/"+n,raw})),{path:M.namespaces.workflow,raw:stages.workflow.result.complete_after}];
need(production.length===80&&origins.length===80,"all80 entire production files");
for(let i=0;i<production.length;i++){
 const row=production[i];need(row.path===origins[i].path,"exact independently named output path "+i);
 need(await get(row,"production/"+row.path)===origins[i].raw,"entire current source body "+i);
}
const reviewerRaw=await get(M.reviewer,"finite-interface-reviewer");
const readerCorrection=JSON.parse(await get(M.complete_interface_reviewer_correction,"complete-interface-reviewer-correction"));
need(readerCorrection.complete_after+"\n"===reviewerRaw&&readerCorrection.production_changes===0,"only reader correction and exact final reviewer");
let inverse=readerCorrection.complete_after;for(const e of [...readerCorrection.edits].reverse()){need(inverse.slice(e.at,e.at+e.after.length)===e.after,"reader correction exact reverse context");inverse=inverse.slice(0,e.at)+e.before+inverse.slice(e.at+e.after.length);}
need(inverse===readerCorrection.complete_before,"entire original reviewer recovered");
const originalFailure=JSON.parse(await get(M.first_interface_failure,"first-interface-reviewer-failure"));
need(originalFailure.status==="FAIL_REVIEWER_ATTEMPT"&&originalFailure.production_changed===false,"source reviewer failure remains explicit");
const archiveFailureRaw=await get(M.old_archive_reader_failure,"first-archive-source-reviewer-failure");
const initialManifestRaw=await get(M.initial_input_manifest,"initial-interface-input-manifest");
need(JSON.parse(initialManifestRaw).production_roster.blob===M.production_roster.blob,"initial source input already used corrected publication paths");
const I={stages,namespaces:M.namespaces,source,production_roster:production,roster_correction:rosterCorrection};
const result=new Function("return ("+reviewerRaw+");")()(I,U),expected=await get(M.expected_interface_result,"complete-interface-result");
need(dump(result)===expected&&result.check_count===2108,"complete2108 interface result byte-equal");
need(result.actual_Python_executed===false&&result.actual_native_executed===false&&result.native_qualification==="HOLD","source-only result boundary");
return {schema:"heptatorch.main3908.dptr-inline.native-original48.full-source-replay.v1",status:"PASS_COMPLETE_FIVE_DERIVATIONS_AND80_SOURCE_FILES_ONLY",
 complete_input:id(manifestRaw),source:result.source,complete_stage_receipts:stage_receipts,complete_production_files:production,
 complete_production_bytes:production.reduce((s,r)=>s+r.bytes,0),complete_interface_result:result,
 complete_interface_result_identity:id(expected),complete_roster_path_correction:id(rosterCorrectionRaw),
 complete_first_archive_reviewer_failure:id(archiveFailureRaw),complete_initial_interface_input:id(initialManifestRaw),
 original_roster_preserved:true,original_reviewer_failures_preserved:true,
 complete_received_unique_inputs:[...received.values()].sort((a,b)=>a.blob.localeCompare(b.blob)),
 replay_checks:checks,check_count:checks.length,Python_executed:false,HIA_executed:false,native_executed:false,Torch_executed:false,archive_executed:false,
 source_preflight_actual_receipt_required:true,workflow_enabled:false,native_qualification:"HOLD",numeric_qualification:"HOLD",performance:"NOT_MEASURED"};
}
