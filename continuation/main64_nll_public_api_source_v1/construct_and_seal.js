"use strict";
return async function constructAndSealNllPublicApiSource(IO,H,onProgress) {
 const INPUT={"path":"continuation/main64_nll_public_api_source_v1/construction-input.json","blob_sha":"fab61f2b8d949c40ff24c248dfeb03f477489cc6","bytes":111450,"sha256":"7bcf05464af37598648f88b63968cd9079cf6bb54f22639d1f9e253ae1c1033d"},DRIVER={"path":"continuation/main64_nll_public_api_source_v1/run_construct_source.js","blob_sha":"57f18b487cdc5e9e82d870282a34c2d32718268f","bytes":1544,"sha256":"f4b14bf3468be70d2db904b4f39a2d0e848258cb95b78195cd25e98c5511717e"},GENERATOR={"path":"continuation/main64_nll_public_api_source_v1/construct_source.js","blob_sha":"cfb372097aeb81d10738339c9f2e7c79777be59d","bytes":40050,"sha256":"25d7fc5f5f4e0843222cddbcd3096a6543d8aeffb3d78c0814780f8f233674d8"};
 const PREFIX="continuation/main64_nll_public_api_source_v1/";
 const payload=[],unitRecords=[];let prepared=null,finalIndex=null;
 const same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
 function need(ok,label){if(!ok)throw Error("NLL SOURCE sealing: "+label);}
 async function whole(pin){const raw=await IO.read(pin);need(typeof raw==="string"&&same(H.identity(raw),pin),"complete source "+pin.path);return raw;}
 async function put(path,raw){const pin=await IO.put(path,raw);need(same(H.identity(raw),pin),"complete immutable output "+path);payload.push(pin);return pin;}
 async function logical(path,raw){
  const identity=H.identity(raw);
  if(identity.bytes<=1048576)return {logical_path:path,identity,whole:await put(path,raw)};
  const parts=[];let start=0,offset=0;
  while(start<raw.length){
   let end=Math.min(start+400000,raw.length);
   if(end<raw.length){const c=raw.charCodeAt(end-1);if(c>=0xd800&&c<=0xdbff)end--;}
   let piece=raw.slice(start,end),size=H.utf8(piece).length;
   while(size>400000){
    end=start+Math.max(1,Math.floor((end-start)*400000/size));
    if(end<raw.length){const c=raw.charCodeAt(end-1);if(c>=0xd800&&c<=0xdbff)end--;}
    need(end>start,"UTF8 part progress");piece=raw.slice(start,end);size=H.utf8(piece).length;
   }
   const ordinal=parts.length,pin=await put(path+".parts/part-"+String(ordinal).padStart(3,"0")+".txt",piece);
   need(pin.bytes===size,"complete UTF8 part byte count");
   parts.push({ordinal,byte_offset:offset,pin});start=end;offset+=pin.bytes;
  }
  need(offset===identity.bytes,"complete logical output bytes");
  const manifest={schema:"heptatorch.complete-utf8-parts.v1",logical_path:path,original:identity,part_bytes:400000,parts};
  const parts_manifest=await put(path+".parts.json",JSON.stringify(manifest,null,2)+"\n");
  return {logical_path:path,identity,parts_manifest,parts};
 }
 const inputRaw=await whole(INPUT),I=JSON.parse(inputRaw),driverRaw=await whole(DRIVER);
 need(I.namespace===PREFIX,"fixed new source namespace");
 const run=Function(driverRaw+";return runNllPublicApiSourceConstruction;")();
 const hooks={
  prepared:async state=>{
   const runtime=await logical(PREFIX+"after/runtime.hepta",state.after_runtime);
   const manifest=await logical(PREFIX+"after/manifest.json",state.after_manifest_raw);
   const client_inputs=await logical(PREFIX+"after/CLIENT_INPUTS.json",state.after_client_inputs_raw);
   const units={},clients={};
   for(const [path,body]of Object.entries(state.after_units))units[path]=await logical(PREFIX+"after/units/"+path.split("/").pop(),body);
   for(const [path,body]of Object.entries(state.after_client_raw))clients[path]=await logical(PREFIX+"after/client/"+path,body);
   const value={
    schema:"heptatorch.nll-public-api-source-prepare.partial.v1",status:"PARTIAL_COMPLETE_TARGET_FILES_ONLY",
    driver:DRIVER,input:INPUT,generator:GENERATOR,component:I.component.ready,parent:I.parent.ready,
    units_completed:0,full64_graph_pending:true,original52_domain_pending:true,checks:state.checks,
    runtime,manifest,client_inputs,units,clients,
    source82_before:state.before_source82,source82_after:state.after_source82,
    client14_before:state.client14_before,client14_after:state.client14_after,
    actual_CPython_or_native_executed:false,qualification_transferred:false
   };
   const pin=await put(PREFIX+"construction-prepare.json",JSON.stringify(value,null,2)+"\n");
   prepared={pin,runtime,manifest,client_inputs,units,clients};
   if(onProgress)await onProgress({stage:"prepare",pin,checks:state.checks,units_completed:0,partial:true});
  },
  unit:async(row,checks)=>{
   const path=PREFIX+"unit-checkpoints/unit-"+String(row.index).padStart(2,"0")+"-"+row.name+".json";
   const record=await logical(path,JSON.stringify(row,null,2)+"\n");
   unitRecords.push({index:row.index,name:row.name,record});
   if(onProgress)await onProgress({stage:"unit",index:row.index,name:row.name,checks,units_completed:unitRecords.length,record,partial:true});
  },
  finished:async result=>{
   need(prepared!==null&&unitRecords.length===64,"all ordered unit checkpoints");
   need(same(H.identity(result.artifacts.runtime),prepared.runtime.identity)&&same(H.identity(result.artifacts.manifest),prepared.manifest.identity)&&same(H.identity(result.artifacts.client_inputs),prepared.client_inputs.identity),"final target files unchanged after all-unit checks");
   const graph_before=await logical(PREFIX+"complete-call-graph-before.json",result.artifacts.graph_before);
   const graph_after=await logical(PREFIX+"complete-call-graph-after.json",result.artifacts.graph_after);
   const complete_unit_records=await logical(PREFIX+"complete-unit-records.json",result.artifacts.complete_unit_records);
   const finding=await logical(PREFIX+"construction-findings.json",JSON.stringify(result.finding,null,2)+"\n");
   finalIndex={
    schema:"heptatorch.nll-public-api-source-construction-output-index.v1",status:"COMPLETE_NEW_HOSTED_SOURCE_CONSTRUCTION_ONLY",
    driver:DRIVER,input:INPUT,generator:GENERATOR,prepared:prepared.pin,
    units_completed:64,checks:result.finding.checks,counts:result.finding.after_counts,
    before_counts:result.finding.before_counts,deltas:result.finding.source_deltas,
    after_runtime:prepared.runtime,after_manifest:prepared.manifest,after_client_inputs:prepared.client_inputs,
    after_units:prepared.units,after_clients:prepared.clients,
    source82_after:result.finding.source82_after,client14_after:result.finding.client14_after,
    graph_summaries:result.finding.graph_summaries,original52_domain_counts:result.finding.original_object_domain_after.counts,
    graph_before,graph_after,complete_unit_records,finding,unit_checkpoints:unitRecords,
    actual_reads:result.finding.actual_reads,
    qualification:{actual_CPython:false,actual_SOURCE_process:false,actual_compile:false,actual_native:false,original252_transferred:false,transferred:false},
    payload:payload.slice()
   };
   const pin=await put(PREFIX+"construction-output-index.json",JSON.stringify(finalIndex,null,2)+"\n");
   finalIndex.output_index=pin;
   if(onProgress)await onProgress({stage:"finish",output_index:pin,counts:finalIndex.counts,checks:finalIndex.checks,units_completed:64,partial:false});
  }
 };
 const result=await run(IO,H,hooks);
 need(finalIndex&&result.finding.after_counts.functions===finalIndex.counts.functions,"new driver completed");
 return finalIndex;
}
