async function replayExpNativeWindows(config,readRaw,U,G){
"use strict";const checks=[],reads=[],cache=new Map();
function need(x,s){if(!x)throw Error("Exp native/windows replay: "+s);checks.push({label:s,ok:true});}
function full(pin){
 need(cache.has(pin.blob_sha),"predeclared SOURCE only "+pin.path);
 const raw=cache.get(pin.blob_sha),got=U.identity(raw);
 need(got.bytes===pin.bytes&&got.sha256===pin.sha256,"whole bound SOURCE object "+pin.path);
 return raw;
}
function parts(pin){
 const manifest=JSON.parse(full(pin));need(manifest.schema==="heptatorch.complete-ordered-utf8-source-parts.v1"&&manifest.logical_aggregate_blob_created===false,"complete bounded SOURCE manifest "+pin.path);
 const texts=[];let offset=0;
 for(const row of manifest.parts){need(row.ordinal===texts.length&&row.offset===offset&&row.bytes<=manifest.maximum_part_bytes,"whole exact SOURCE part coordinates "+row.path);const raw=full(row);texts.push(raw);offset+=row.bytes;}
 const raw=texts.join(""),id=U.identity(raw);need(id.bytes===manifest.complete_identity.bytes&&id.sha256===manifest.complete_identity.sha256&&G(raw,U)===manifest.expected_git_blob_sha,"entire SOURCE reconstruction "+pin.path);return raw;
}
need(config.schema==="heptatorch.main3908.exp.native-window-final-source-replay-input.v1","fixed readonly SOURCE input");
need(config.actual_native===false&&config.actual_archive===false&&config.actual_Python===false&&config.actual_Torch===false,"SOURCE-only replay scope");
const sourceResults=await Promise.allSettled(config.complete_source_roster.map(pin=>readRaw(pin.blob_sha)));
for(let i=0;i<sourceResults.length;i++){
 const pin=config.complete_source_roster[i],out=sourceResults[i];
 need(out.status==="fulfilled","complete SOURCE fetch "+i+" "+pin.path);
 const raw=out.value,got=U.identity(raw);
 need(typeof raw==="string"&&got.bytes===pin.bytes&&got.sha256===pin.sha256&&G(raw,U)===pin.blob_sha,"whole pinned SOURCE readback "+pin.path);
 need(!cache.has(pin.blob_sha),"unique complete SOURCE fetch "+pin.path);
 cache.set(pin.blob_sha,raw);reads.push({ordinal:i,...pin,complete_readback:true});
}
const settled=await Promise.allSettled([full(config.window_program),parts(config.window_input_manifest),parts(config.window_result_manifest),full(config.workflow_program),full(config.workflow_input),parts(config.workflow_result_manifest)]);
for(let i=0;i<settled.length;i++)need(settled[i].status==="fulfilled","complete read group "+i);
const [wp,wi,we,yp,yi,ye]=settled.map(x=>x.value);
const window=new Function("return ("+wp+");")()(JSON.parse(wi),U,G);
const windowRaw=JSON.stringify(window,null,2)+"\n";
need(windowRaw===we,"entire window617 SOURCE result exactly equals original frozen full result");
const workflow=new Function("return ("+yp+");")()(JSON.parse(yi),U,G);
const workflowRaw=JSON.stringify(workflow,null,2)+"\n";
need(workflowRaw===ye,"entire workflow158 SOURCE result exactly equals original frozen full result");
need(window.check_count===617&&workflow.check_count===158,"exact775 source checks");
need(config.complete_production_roster.length===6,"six explicit new production sources");
for(const pin of config.complete_production_roster){
 const raw=full(pin),name=pin.path.split("/").pop();
 const expected=pin.path.endsWith(".yml")?workflow.workflow:window.files[name];
 need(raw===expected,"entire generated production candidate "+pin.path);
}
need(workflow.current_window_contract.sha256===U.identity(window.files["contract.json"]).sha256
 &&workflow.current_window_contract.bytes===U.identity(window.files["contract.json"]).bytes,"complete workflow/window contract join");
const entries=[];
for(const raw of [workflow.workflow]){
 let pos=0;while((pos=raw.indexOf("pins = {",pos))>=0){const start=raw.indexOf("{",pos);let i=start,depth=0,quote=false,escape=false;
 for(;i<raw.length;i++){const c=raw[i];if(quote){if(escape)escape=false;else if(c==="\\")escape=true;else if(c==='"')quote=false;}else if(c==='"')quote=true;else if(c==="{")depth++;else if(c==="}"&&--depth===0)break;}
 need(depth===0&&!quote,"complete workflow literal dictionary");
 entries.push(JSON.parse(raw.slice(start,i+1)));pos=i+1;
 }}
need(entries.length===4&&entries.map(x=>Object.keys(x).length).join(",")==="602,602,135,5","both full602 source maps,135 historical,5window dictionaries");
need(JSON.stringify(entries[0])===JSON.stringify(entries[1])&&JSON.stringify(entries[0])===JSON.stringify(workflow.complete_source_pin_map),"both full SOURCE maps equal exact full closure");
need(JSON.stringify(entries[2])===JSON.stringify(workflow.complete_historical_pin_map)&&JSON.stringify(entries[3])===JSON.stringify(workflow.complete_window_pin_map),"complete original historical and new transport maps equal");
need(workflow.actual_native_job_enabled===false&&window.current_runtime_image===null&&window.Python_executed===false,"no execution or native identity promotion");
return {schema:"heptatorch.main3908.exp.native-window-final-source-fresh.v1",status:"PASS_COMPLETE775_SOURCE_AND_SIX_PRODUCTION_FULL_BYTES_NATIVE_HOLD",
 checks,check_count:checks.length,window_source_checks:window.check_count,workflow_source_checks:workflow.check_count,
 complete_window_result:U.identity(windowRaw),complete_workflow_result:U.identity(workflowRaw),
 complete_production_roster:config.complete_production_roster,
 complete_read_roster:reads,complete_unique_source_objects:reads.length,complete_source_bytes:reads.reduce((n,r)=>n+r.bytes,0),
 native_job_enabled:false,actual_SOURCE_CPython_controls_executed:false,native_executed:false,Torch_executed:false,archive_decoded:false,
 current_runtime_image:null,callsite_coverage_complete:false,qualification:"HOLD_NEW_ACTUAL_SOURCE_AND_NATIVE17CALLSITE_QUALIFICATION"};
}