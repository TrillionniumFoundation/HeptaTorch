function reviewFixed1071Root02NextMetadata(U,T,G,raws){
"use strict";const checks=[];function need(v,s){if(!v)throw Error("fixed1071 Root02 static request: "+s);checks.push(s);}
const same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
function exact(raw,text,label){const at=raw.indexOf(text);need(at>=0&&raw.indexOf(text,at+text.length)===-1,label);return{character_offset:at,complete_text:text};}
const o=JSON.parse(raws.observation),p=JSON.parse(raws.profile),t=JSON.parse(raws.W0),g=JSON.parse(raws.rootGO),s=o.fixed1071_root02.last_observed_complete_summary;
need(o.schema==="heptatorch.Root.continuation.g22-runtime-loss-observation.v1","entire original loss observation");
need(o.fixed1071_root02.scope==="fixed1071-preserved-collection-root-02"&&o.fixed1071_root02.START_publication==="264302ba1cefc06d03efcbb7e5542c4534b42917","exact scope and START publication");
need(o.fixed1071_root02.full_original_capture_written_to_remote===false&&o.fixed1071_root02.full_original_capture_and_original_error_response_lost===true&&o.fixed1071_root02.metadata_error_cause==="UNKNOWN_FROM_RETAINED_FULL_EVIDENCE","missing capture and unknown cause retained");
need(s.status==="FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED"&&!s.returned_present&&s.thrown_present,"original invocation stopped");
need(s.metadata_tool_calls===1512&&s.tool_throws===0&&s.tool_error_returns===1&&s.secondary_observations===0&&s.part_index_checks===1333&&s.whole_file_checks===65&&s.actual_Join_calls===1,"entire retained census");
need(s.source_publication==="2c5d49c28c0bcc4c9dec1bcd26bbb8fb0a801617"&&s.automatic_retry===false&&s.prior_root01_outcome==="UNKNOWN","source and prior UNKNOWN unchanged");
need(g.execution_id===o.fixed1071_root02.scope&&g.source_publication===s.source_publication&&g.authorization==="ROOT_REVIEWED_FIXED1071_PRESERVED_COLLECTION_BYTES_ONLY_V1","complete original GO binding");
need(same(g.complete_profile,{blob_sha:G.gitBlob(T.encode(raws.profile)),...U.identity(raws.profile)}),"whole profile binding");
need(g.complete_Root_invoker.blob_sha===G.gitBlob(T.encode(raws.rootInvoker))&&g.complete_Root_error_capture.blob_sha===G.gitBlob(T.encode(raws.rootCapture)),"actual invoker and capture source binding");
need(p.original_sources.collection_join.blob_sha===G.gitBlob(T.encode(raws.originalJoin))&&p.programs.join.blob_sha===G.gitBlob(T.encode(raws.join)),"original Join and wrapper whole-source binding");
need(same(p.complete_terminal_pins[0],{blob_sha:G.gitBlob(T.encode(raws.W0)),...U.identity(raws.W0)}),"entire fixed W0 terminal");
need(t.schema==="heptatorch.main3908.fixed1071.actual-window-terminal.v1"&&t.status==="PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY"&&t.window===0,"byte-only W0 terminal");
need(t.complete_finished_files.length===254&&t.complete_finished_files.every((r,i)=>r.ordinal===i)&&new Set(t.complete_finished_files.map(r=>r.complete_receipt.blob_sha)).size===254,"all254 exact consecutive unique W0 rows");
const x={
event:exact(raws.rootInvoker,'const event={ordinal:events.length,role,pin,complete_request:request,returned:false,thrown:false};events.push(event);',"event before dispatch"),
get:exact(raws.rootInvoker,'response=await blobTools.mcp__codex_apps__github_fetch_blob(request);event.returned=true;event.complete_original_return=response;',"one full tool return"),
stop:exact(raws.rootInvoker,'if(response?.isError||typeof response?.structuredContent?.content!=="string")throw Error("Complete immutable saved metadata body unavailable: "+role);',"isError stops before raw return"),
raw:exact(raws.rootInvoker,'return response.structuredContent.content;',"exact original extraction"),
propagate:exact(raws.join,'try{raw=await readWholeMetadata(q,role);}catch(e){hasOriginalThrow=true;originalThrow=e;event.status="CALLBACK_THROW";throw e;}',"same callback failure propagated without retry"),
identity:exact(raws.join,'need(id.bytes===q.bytes&&id.sha256===q.sha256&&Git.gitBlob(UTF8.encode(raw))===q.blob_sha,"whole metadata byte/SHA/Git identity "+role);',"whole bytes SHA Git checked"),
read:exact(raws.join,'const raw=await get(q,"unchanged-original-Join/"+q.blob_sha);',"original Join callback read"),
count:exact(raws.join,'fileChecks++;',"unique file counter"),
invoke:exact(raws.join,'const result=await original.join(token,profile.complete_terminal_pins);',"one unchanged Join site"),
loop:exact(raws.originalJoin,'for(let ordinal=0;ordinal<1086;ordinal++){',"ascending complete-file loop"),
receipt:exact(raws.originalJoin,'const r=parseJSON(await publication.read(binding.complete_receipt)).value;',"one awaited receipt per ordinal"),
failure:exact(raws.join,'terminal={status:"FAIL_OR_UNKNOWN_READONLY_COLLECTION_STOPPED",completed_part_index_checks:partChecks,completed_whole_file_checks:fileChecks,original_Join_calls:joinCalls,automatic_retry:false};throw e;',"failure retains original counters and throw")
};
need(x.event.character_offset<x.get.character_offset&&x.get.character_offset<x.stop.character_offset&&x.stop.character_offset<x.raw.character_offset,"tool isError precedes callback stop");
need(x.read.character_offset<x.count.character_offset&&x.count.character_offset<x.invoke.character_offset,"counter occurs after successful get in callback");
need(x.loop.character_offset<x.receipt.character_offset,"sequential awaited loop");
need(raws.join.includes('if(cache.has(q.blob_sha)){event.status="REUSED_ENTIRE_PREVERIFIED_METADATA";return cache.get(q.blob_sha);}')&&raws.join.includes('async function get(p,role,keep=false)')&&raws.join.includes('if(keep)cache.set(q.blob_sha,raw);'),"cache cannot reorder the sequential file loop");
need(raws.join.includes('for(const f of terminal.complete_finished_files){need(!bindingBySHA.has(f.complete_receipt.blob_sha),"unique whole-file receipt identity");bindingBySHA.set(f.complete_receipt.blob_sha,f);}'),"all whole receipt identities unique before Join");
need(raws.join.includes('if(binding.ordinal>=913&&binding.ordinal<=933)')&&65<913,"W13 transform not in this prefix");
const ordinal=s.whole_file_checks,row=t.complete_finished_files[ordinal],pin=row.complete_receipt;
need(ordinal===65&&row.path==="applications/step16x2/a/f32step16/observed/native/09/requests.frames.bin"&&row.kind==="original","exact next file");
need(pin.blob_sha==="0d044999e7f51c22956458eb6a19ec57311d45eb"&&pin.bytes===2381&&pin.sha256==="70b284fdbbc153374febcb266dba46762845496e1c5834cbbe89306a6d4afec0","exact metadata pin from complete saved terminal");
need(row.complete_original_identity.bytes===107576&&row.complete_original_identity.sha256==="7e99c021a7fbe2b0b77117509f5e1e18f6b6c19e6606de11fbaeebcde7044820","payload identity separately bound, never read");
need(pin.blob_sha!=="c9524ed3a622ea546ef6f0f1388fa8bdac17e171","not forbidden W13 object");
return{schema:"heptatorch.main3908.fixed1071.Root02-static-next-metadata.v1",status:"PASS_STATIC_SOURCE_REQUEST_LOCATION_ONLY",checks:checks.length,complete_checks:checks,complete_original_summary:s,complete_source_excerpts:x,complete_saved_W0_prefix_rows:t.complete_finished_files.slice(0,66),inference:{kind:"complete-source control-flow deduction from retained census",completed_ordinals:{first:0,last:64,count:65},next_ordinal:65,zero_based_tool_dispatch_ordinal:1511,complete_next_file_binding:row,complete_next_metadata_request:{repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:pin.blob_sha},complete_next_metadata_pin:{blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256},role:"unchanged-original-Join/"+pin.blob_sha,reason:"The only isError stops before raw return and fileChecks increment. Join is already entered and awaits unique whole receipts in ascending order."},actual_failed_tool_response_recovered:false,actual_error_cause:"UNKNOWN_FROM_RETAINED_FULL_EVIDENCE",old_Root01_status:"UNKNOWN",old_Root02_status:s.status,old_capture_remote:false,old_capture_reconstructed:false,target_receipt_GETs:0,payload_or_log_reads:0,Plan_Join_Window_invocations:0,actual_decoders:0,refs_written:false,new_actual_authorized:false,whole_project_status:"HOLD"};
}
