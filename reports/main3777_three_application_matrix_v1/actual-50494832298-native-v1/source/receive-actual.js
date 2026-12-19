async function receiveCurrent3777MatrixNativeEvidence(packet,readBlob,createBlob,onEvent){
"use strict";
if(packet.schema!=="heptatorch.current3777.matrix.actual-native.execution-input.v1"||typeof readBlob!=="function"||typeof createBlob!=="function")throw Error("exact fixed matrix-native input and whole immutable blob callbacks required");
const repository=packet.repository_full_name,inputs=new Map(),cache=new Map(),outputs=[],events=[];
const state={stage:"identity",transport:"NOT_ATTEMPTED",semantic:"NOT_ATTEMPTED",received_reports:0,received_raw_bytes:0,persisted_reports:0,original_native_or_application_reexecuted:false};
const started=Date.now();
function need(ok,label){if(!ok)throw Error(label);}
function canon(x){if(x===null||typeof x!=="object")return JSON.stringify(x);if(Array.isArray(x))return "["+x.map(canon).join(",")+"]";return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}";}
function event(kind,details){const row={ordinal:events.length,kind,...details};events.push(row);if(onEvent)onEvent(row);}
const ip=packet.dependencies.identity,identityRaw=await readBlob(ip.blob_sha,ip.repository_full_name||repository);
need(typeof identityRaw==="string","whole identity source returned");
const U=new Function(identityRaw)(),id=U.identity;
function equalPin(raw,p,label){need(canon(id(raw))===canon({bytes:p.bytes,sha256:p.sha256}),"complete bytes/SHA256 "+label);}
equalPin(identityRaw,ip,"identity implementation");
async function get(p){
 need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256),"complete immutable input locator");
 const repo=p.repository_full_name||repository,key=repo+"/"+p.blob_sha;
 if(!cache.has(key))cache.set(key,Promise.resolve(readBlob(p.blob_sha,repo)));
 const raw=await cache.get(key);need(typeof raw==="string","whole UTF8 immutable input "+key);equalPin(raw,p,key);
 const row={repository_full_name:repo,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};
 if(inputs.has(key))need(canon(inputs.get(key))===canon(row),"consistent duplicate immutable input "+key);
 inputs.set(key,row);return raw;
}
cache.set((ip.repository_full_name||repository)+"/"+ip.blob_sha,Promise.resolve(identityRaw));
await get(ip);
async function readMap(mapping){
 const rows=Object.entries(mapping),out={};
 for(let i=0;i<rows.length;i+=4){
  const results=await Promise.allSettled(rows.slice(i,i+4).map(async([key,p])=>[key,await get(p)]));
  const errors=[];for(let j=0;j<results.length;j++){const r=results[j];if(r.status==="fulfilled")out[r.value[0]]=r.value[1];else errors.push(rows[i+j][0]+": "+String(r.reason||"unknown read failure"));}need(errors.length===0,"whole fixed inputs: "+errors.join("; "));
 }
 return out;
}
async function write(path,raw,kind){
 need(typeof raw==="string"&&path.length>0&&!path.startsWith("/")&&!path.includes("\\")&&path.split("/").every(x=>x&&x!=="."&&x!==".."),"complete output and relative destination");
 const wanted=id(raw),made=await createBlob(path,raw,wanted);
 need(made&&/^[0-9a-f]{40}$/.test(made.blob_sha),"immutable created output locator "+path);
 if(made.bytes!==undefined||made.sha256!==undefined)need(canon({bytes:made.bytes,sha256:made.sha256})===canon(wanted),"created output complete identity "+path);
 const readback=await readBlob(made.blob_sha,repository);
 need(readback===raw,"whole newly frozen output readback "+path);equalPin(readback,wanted,path);
 const row={path,blob_sha:made.blob_sha,...wanted,mode:"100644",encoding:"utf-8",kind,complete_remote_readback:true};
 need(!outputs.some(x=>x.path===path),"unique persisted output "+path);outputs.push(row);
 event("output_frozen",{path,blob_sha:row.blob_sha,bytes:row.bytes,sha256:row.sha256,kind});
 return row;
}
function readbackRows(){return [...inputs.entries()].sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0).map(x=>x[1]);}
let got=null,semantic=null,transportPin=null,planPin=null,semanticPin=null;
try{
 state.stage="fixed-inputs";
 need(repository==="TrillionniumFoundation/HeptaTorch"&&packet.actual.run_id===50494832298&&packet.actual.job_id===155805203695&&packet.actual.attempt===1&&packet.actual.head_sha==="0f6e99e3e84aac4d6c0eb3dfcb1734cfe68cc237","one exact current matrix run and job");
 const dep=await readMap(packet.dependencies),official=await readMap(packet.official),fixed=await readMap(packet.fixed),sources={};
 const sourceMap={};for(const p of packet.current_source_files){need(!Object.hasOwn(sourceMap,p.path),"unique current source path");sourceMap[p.path]=p;}
 Object.assign(sources,await readMap(sourceMap));need(packet.current_source_files.length===15,"exact current controller+workflow source population");
 const parse=new Function(dep.strict_json)(),codecPackage=JSON.parse(dep.codec_package);
 equalPin(codecPackage.codec.source,{bytes:5115,sha256:"4bed8fdda28f8d8074e85250f163c7965f56c335330a6997bfa66169793827fe"},"original complete reviewed codec");
 const codec=new Function(codecPackage.codec.source)(),streaming=new Function("return ("+dep.streaming_sha256+");")()(),utf8=new Function("return ("+dep.utf8+");")()();
 const transport=new Function("return ("+dep.transport+");")()(id,codec,parse,streaming);
 const receive=new Function("return ("+dep.receive+");")(),review=new Function("return ("+dep.review+");")();
 event("all_fixed_inputs_received",{unique_complete_inputs:inputs.size,bytes:readbackRows().reduce((n,p)=>n+p.bytes,0)});
 await write("checkpoints/00-fixed-inputs.json",JSON.stringify({schema:"heptatorch.current3777.matrix.actual-native.input-checkpoint.v1",actual:packet.actual,complete_input_readbacks:readbackRows(),source_inputs_only:true},null,2)+"\n","checkpoint");
 state.stage="transport";state.transport="RUNNING";
 got=receive(official,id,transport,parse,utf8);
 state.transport="PASS";state.received_reports=Object.keys(got.files).length;state.received_raw_bytes=got.receipt.complete_raw_bytes;
 need(state.received_reports===81&&state.received_raw_bytes===8877767&&got.receipt.complete_streams===87&&got.receipt.complete_binary_chunks===176,"entire current actual report population");
 event("actual_transport_completed",{status:got.receipt.status,reports:81,streams:87,chunks:176,raw_bytes:state.received_raw_bytes,checks:got.receipt.checks});
 transportPin=await write("transport/complete-transport-receipt.json",JSON.stringify(got.receipt,null,2)+"\n","transport");
 planPin=await write("transport/complete-original-export-plan.json",got.planRaw,"original-index");
 state.stage="report-persistence";
 const names=Object.keys(got.files).sort();
 for(let i=0;i<names.length;i++){
  const name=names[i];await write("complete-original/"+name,got.files[name],"original-report");state.persisted_reports++;
  if(state.persisted_reports%16===0||state.persisted_reports===81){
   await write("checkpoints/reports-"+String(state.persisted_reports).padStart(3,"0")+".json",JSON.stringify({schema:"heptatorch.current3777.matrix.actual-native.report-checkpoint.v1",actual:packet.actual,state:{...state},complete_frozen_outputs:outputs.slice(),transport:transportPin,original_export_plan:planPin},null,2)+"\n","checkpoint");
   event("report_checkpoint",{persisted_reports:state.persisted_reports,of:81});
  }
 }
 state.stage="semantic";state.semantic="RUNNING";event("actual_semantic_started",{reports:81,source_files:15,fixed_sources:Object.keys(fixed).length});
 semantic=review({files:got.files,sources,fixed,current_source_roster:packet.current_source_files},id,parse);
 state.semantic="PASS";
 need(semantic.run_id===packet.actual.run_id&&semantic.job_id===packet.actual.job_id&&semantic.head_sha===packet.actual.head_sha,"semantic binds this actual execution");
 need(semantic.complete_reports.length===81&&semantic.sections.cold.runtime_native_children===128&&semantic.sections.fresh_linker.fresh_native_children===8&&semantic.sections.cold.paired_products===130,"all actual current native populations");
 semanticPin=await write("semantic/complete-semantic-receipt.json",JSON.stringify(semantic,null,2)+"\n","semantic");
 event("actual_semantic_completed",{status:semantic.status,checks:semantic.checks,native:semantic.native,qualification:semantic.qualification});
 state.stage="complete";
 const custody={schema:"heptatorch.current3777.matrix.actual-native.host-custody.v1",actual:packet.actual,complete_input_readbacks:readbackRows(),unique_complete_inputs:inputs.size,complete_input_bytes:readbackRows().reduce((n,p)=>n+p.bytes,0),complete_frozen_outputs:outputs.slice(),every_output_whole_remote_readback:true,events:events.slice(),state:{...state},native_executed_here:false,Python_executed_here:false,Torch_executed_here:false,HIA_VM_executed_here:false};
 const custodyPin=await write("host/complete-input-output-custody.json",JSON.stringify(custody,null,2)+"\n","host-custody");
 const result={schema:"heptatorch.current3777.matrix.actual-native.complete-reception.v1",status:"PASS_COMPLETE_CURRENT_MATRIX_NATIVE_REPORT_RECEPTION",actual:packet.actual,state:{...state},elapsed_ms:Date.now()-started,transport:transportPin,original_export_plan:planPin,semantic:semanticPin,custody:custodyPin,complete_original_reports:outputs.filter(x=>x.kind==="original-report"),complete_frozen_outputs:outputs.slice(),transport_checks:got.receipt.checks,semantic_checks:semantic.checks,source:semantic.source,Owner:semantic.Owner,native:semantic.native,complete_report_count:81,complete_stream_count:87,complete_chunk_count:176,complete_original_raw_bytes:8877767,runtime_native_children:128,separate_fresh_linker_children:8,paired_products:130,original_limits_unchanged:true,application_complete_archives_received:false,application_qualification_performed:false,whole_artifact_received:false,raw_ELF_objects_received:false,actual_ELF_relocation_rows_received:false,source_call_prediction_is_not_an_ELF_count:true,original_failures_reclassified:false,native_executed_here:false,Python_executed_here:false,Torch_executed_here:false,HIA_VM_executed_here:false,qualification:"CURRENT3777_NATIVE_BUILD_ONLY"};
 const resultPin=await write("host/complete-reception-result.json",JSON.stringify(result,null,2)+"\n","host-result");
 return {result,resultPin,complete_frozen_outputs:outputs,events};
}catch(error){
 const stage=state.stage;if(state.transport==="RUNNING")state.transport="FAIL";if(state.semantic==="RUNNING")state.semantic="FAIL";
 const failure={schema:"heptatorch.current3777.matrix.actual-native.complete-reception-failure.v1",status:"FAIL_ACTUAL_NATIVE_REPORT_RECEPTION",actual:packet.actual,failed_stage:stage,state:{...state},elapsed_ms:Date.now()-started,error:{name:error&&error.name||"Error",message:String(error&&error.message||error),stack:error&&error.stack||null},complete_input_readbacks:readbackRows(),complete_frozen_outputs:outputs.slice(),events:events.slice(),transport_receipt:transportPin,original_export_plan:planPin,semantic_receipt:semanticPin,transport_result_not_reclassified:state.transport,semantic_result_not_reclassified:state.semantic,application_qualification_performed:false,native_executed_here:false,Python_executed_here:false,Torch_executed_here:false,HIA_VM_executed_here:false,qualification:"HOLD"};
 const failurePin=await write("host/first-actual-reception-failure.json",JSON.stringify(failure,null,2)+"\n","actual-failure");
 return {failure,failurePin,complete_frozen_outputs:outputs,events};
}
}