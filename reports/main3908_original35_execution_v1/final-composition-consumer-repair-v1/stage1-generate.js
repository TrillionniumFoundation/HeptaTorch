function generateOriginal35FourSourcePinLayer(input,U,G,T){
"use strict";
const rows=[],files={};
function need(v,s){if(!v)throw Error("Original35 four-source pin layer: "+s);}
function id(raw){return{blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)};}
function render(v){return JSON.stringify(v,null,2)+"\n";}
function start(path){const value=input.before[path];need(value&&typeof value.raw==="string"&&JSON.stringify(id(value.raw))===JSON.stringify(value.pin),"whole fixed before "+path);return {path,before:value.pin,complete_before:value.raw,complete_after:value.raw,complete_edits:[]};}
function edit(row,label,old,next){const raw=row.complete_after,at=raw.indexOf(old);need(old&&old!==next&&at>=0&&raw.indexOf(old,at+old.length)<0,"unique exact edit "+label);const changed=raw.slice(0,at)+next+raw.slice(at+old.length);const entry={label,before:old,after:next,byte_offset:T.encode(raw.slice(0,at)).length,character_offset:at,complete_input:U.identity(raw),complete_output:U.identity(changed)};need(changed.slice(0,at)+old+changed.slice(at+next.length)===raw,"inverse "+label);row.complete_edits.push(entry);row.complete_after=changed;}
function jsonEdit(row,label,path,value){const previous=JSON.parse(row.complete_after);need(render(previous)===row.complete_after,"exact original JSON rendering "+row.path);let parent=previous;for(const key of path.slice(0,-1))parent=parent[key];parent[path[path.length-1]]=value;const next=render(previous),old=row.complete_after;let a=0;while(a<old.length&&a<next.length&&old[a]===next[a])a++;let b=old.length,c=next.length;while(b>a&&c>a&&old[b-1]===next[c-1]){b--;c--;}const before=old.slice(a,b),after=next.slice(a,c);need(before!==after,"real JSON edit "+label);if(before&&old.indexOf(before)===a&&old.lastIndexOf(before)===a)edit(row,label,before,after);else{let left=a,rightOld=b,rightNew=c;while(left>0&&(!old.slice(left,rightOld)||old.indexOf(old.slice(left,rightOld))!==left||old.lastIndexOf(old.slice(left,rightOld))!==left))left--;edit(row,label,old.slice(left,rightOld),next.slice(left,rightNew));}need(row.complete_after===next,"whole structured JSON edit "+label);}
function finish(row){row.after=id(row.complete_after);let current=row.complete_after;for(const e of row.complete_edits.slice().reverse()){need(JSON.stringify(U.identity(current))===JSON.stringify(e.complete_output)&&current.slice(e.character_offset,e.character_offset+e.after.length)===e.after,"whole inverse input");current=current.slice(0,e.character_offset)+e.before+current.slice(e.character_offset+e.after.length);need(JSON.stringify(U.identity(current))===JSON.stringify(e.complete_input),"whole inverse output");}need(current===row.complete_before,"entire original recovered");row.whole_forward=true;row.whole_reverse=true;row.whole_second_forward=true;rows.push(row);files[row.path]={raw:row.complete_after,pin:row.after};return row;}
const GEN="tools/current_runtime/main3908_generator131_v1/",Q="tools/current_runtime/main3908_original35_qualification_v1/",EX="tools/current_runtime/main3908_original35_execution_v1/",HELP="tests/main3908_original35_candidate_v1/coordinator_generator.py";
const common=start(GEN+"common.py");edit(common,"exact final four-source producer contract",input.common_edit.before,input.common_edit.after);finish(common);
const oldSha=common.before.sha256,newSha=common.after.sha256;
const bootstrapNames=["preparation.py","preparation_readback.py","bridge.py","source.py","run.py","check_source.py"];
for(const name of bootstrapNames){const row=start(GEN+name);edit(row,"complete common bootstrap SHA only",oldSha,newSha);finish(row);}
const privateRun=start(Q+"generator-run.py");edit(privateRun,"private run retains the same new complete common bootstrap",oldSha,newSha);finish(privateRun);
const privateLedger=start(Q+"generator-run-edits.json"),oldLedger=JSON.parse(privateLedger.complete_before);
let current=files[GEN+"run.py"].raw;
const sourceEdits=[];
for(const old of oldLedger.complete_edits){const at=current.indexOf(old.before);need(at>=0&&current.indexOf(old.before,at+old.before.length)<0,"original private-run edit is still unique");const changed=current.slice(0,at)+old.after+current.slice(at+old.before.length);sourceEdits.push({...old,original_character_offsets:[at],complete_input:U.identity(current),complete_output:U.identity(changed)});current=changed;}
need(current===files[Q+"generator-run.py"].raw&&sourceEdits.length===4,"original four private-run transformations remain exact");
jsonEdit(privateLedger,"current original controller identity",["original"],U.identity(files[GEN+"run.py"].raw));
jsonEdit(privateLedger,"current private-run controller identity",["current"],U.identity(files[Q+"generator-run.py"].raw));
jsonEdit(privateLedger,"same four edit bodies with exact new whole intermediate identities",["complete_edits"],sourceEdits);
jsonEdit(privateLedger,"explicitly record changed original19 bootstrap lineage",["published_original19_modified"],true);
jsonEdit(privateLedger,"preserve exact prior four-edit ledger identity",["parent_private_run_derivation"],privateLedger.before);
jsonEdit(privateLedger,"limit all common changes to this reviewed source-consumer derivation",["original19_change_scope"],{common_before:common.before,common_after:common.after,only_common_consumer_and_bootstrap_pin_changes:true,native_or_Torch_or_numeric_executed:false});
finish(privateLedger);
const helper=start(HELP);
const oldCommon='COMMON = {"bytes": 14643,\n          "sha256": "'+oldSha+'"}';
const newCommon='COMMON = {"bytes": '+common.after.bytes+',\n          "sha256": "'+newSha+'"}';
edit(helper,"complete current common identity",oldCommon,newCommon);
const oldRun=input.before[GEN+"run.py"].pin,newRun=files[GEN+"run.py"].pin;
edit(helper,"complete current isolated controller identity",'RUN = {"bytes": '+oldRun.bytes+',\n       "sha256": "'+oldRun.sha256+'"}','RUN = {"bytes": '+newRun.bytes+',\n       "sha256": "'+newRun.sha256+'"}');
const oldPrivate=input.before[Q+"generator-run.py"].pin,newPrivate=files[Q+"generator-run.py"].pin;
edit(helper,"complete current private controller identity",'PRIVATE_RUN = {"bytes":'+oldPrivate.bytes+',"sha256":"'+oldPrivate.sha256+'"}','PRIVATE_RUN = {"bytes":'+newPrivate.bytes+',"sha256":"'+newPrivate.sha256+'"}');
const oldL=privateLedger.before,newL=privateLedger.after;
edit(helper,"complete four-edit lineage identity",'PRIVATE_RUN_LEDGER = {"bytes":'+oldL.bytes+',"sha256":"'+oldL.sha256+'"}','PRIVATE_RUN_LEDGER = {"bytes":'+newL.bytes+',"sha256":"'+newL.sha256+'"}');
finish(helper);
const generator=start(GEN+"contract.json");
for(const name of ["common.py",...bootstrapNames])jsonEdit(generator,"full package pin "+name,["package_inputs",name],files[GEN+name].pin);
finish(generator);
const receipt=start(EX+"source_receipts.py");
edit(receipt,"entire current reviewed Generator source consumer",'GENERATOR_COMMON = {"bytes":'+common.before.bytes+',"sha256":"'+oldSha+'"}','GENERATOR_COMMON = {"bytes":'+common.after.bytes+',"sha256":"'+newSha+'"}');
edit(receipt,"describe the explicitly derived consumer without claiming unchanged original bytes",'"""Use the unchanged original11-report consumer and the full source-semantic outcome."""','"""Use the exact four-source original11-report consumer and full source-semantic outcome."""');
edit(receipt,"whole explicit source-consumer pin diagnostic",'"entire unchanged original Generator actual-source consumer"','"entire reviewed Generator actual-source consumer"');
finish(receipt);
const activePaths=rows.map(row=>row.path).filter(path=>path!==EX+"source_receipts.py");
need(activePaths.length===11&&rows.length===12,"exact affected active402 and execution source population");
return{schema:"heptatorch.original35.four-source-consumer-pin-layer.v1",status:"SOURCE_ONLY_NOT_EXECUTED",complete_derivations:rows,changed_active402_paths:activePaths,complete_after_pins:Object.fromEntries(rows.map(row=>[row.path,row.after])),unchanged_original_private_run_edit_bodies:true,original_numeric_phase_bodies_changed:false,original_source_reports_changed:false,native_or_Torch_executed:false,refs_written:false};
}