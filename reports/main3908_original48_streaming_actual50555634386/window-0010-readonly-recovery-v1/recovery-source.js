async function recoverMain3908Window10ExistingObjects(packet,bank,readOnly,U,git){
"use strict";
const rows=[],sourceReads=[],decoded=[],parts=[],wholeFiles=[];
let candidateWindow=null,windowPin=null,stage="SOURCE_BINDING";
const counts={official_log_reads:0,transport_records_calls:0,compressed_stream_decodes:0,Git_creates:0,old_executor_invocations:0,new_STARTs:0,native_or_Torch_executions:0};
function need(v,m){if(!v)throw Error("W10 read-only host recovery: "+m);}
function same(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256;}
function cached(pin,label){const raw=bank[pin.blob_sha];need(typeof raw==="string"&&same(U.identity(raw),pin)&&git(raw)===pin.blob_sha,"complete cached "+label);sourceReads.push({label,complete_source:pin});return raw;}
function errorRecord(e){return e===null?{type:"null",value:null}:e===undefined?{type:"undefined"}:typeof e!=="object"?{type:typeof e,value:typeof e==="bigint"?e.toString():e}:{type:"object",name:String(e.name||"Error"),message:String(e.message||e),complete_stack:typeof e.stack==="string"?e.stack:null,complete_tool_response:Object.hasOwn(e,"complete_tool_response")?e.complete_tool_response:null,complete_detail:Object.hasOwn(e,"detail")?e.detail:null};}
async function probeExpected(raw,label){
 const pin={blob_sha:git(raw),...U.identity(raw),complete_remote_readback_verified:true};
 const row={ordinal:rows.length,label,expected_original_object:pin,status:"READ_DISPATCHED",no_create_authorized:true};
 rows.push(row);readOnly.capture("before-probe-"+row.ordinal,{row,complete_expected_raw_identity:U.identity(raw)});
 const saved=await readOnly.read(pin,"readonly-W10-recovery/"+label);
 need(saved===raw,"whole observed object equals exact deterministic original candidate "+label);
 row.status="FOUND_WHOLE_EXISTING_ORIGINAL_OBJECT";row.current_readback_verified=true;
 readOnly.capture("after-probe-"+row.ordinal,{row});return pin;
}
const outputBase=()=>({
 schema:"heptatorch.main3908.window10.readonly-host-recovery.v1",
 complete_packet_identity:U.identity(JSON.stringify(packet)+"\n"),
 original_execution_status:"UNRESOLVED_UNLESS_A_SEPARATE_ORIGINAL_TERMINAL_IS_OBSERVED",
 original_execution_cell:"g9:260",pre_replacement_last_confirmed_part_count:27,
 original_execution_guard_unchanged:true,original_execution_was_not_restarted:true,
 separate_readonly_recovery_redecodes_frozen_log_streams:true,
 original_job_log_API_called:false,original_ZIP_or_TAR_redecoded:false,
 native_or_application_qualified:false,full_acceptance_unchanged:true,
 complete_source_reads:sourceReads,complete_readonly_object_probes:rows,
 complete_readonly_decode_order:decoded,complete_recovered_part_indexes:parts,
 complete_recovered_whole_files:wholeFiles,complete_observed_window_result:windowPin,
 counts:{...counts,recovered_part_indexes:parts.length,recovered_whole_files:wholeFiles.length,observed_original_objects:rows.filter(r=>r.status==="FOUND_WHOLE_EXISTING_ORIGINAL_OBJECT").length},
 complete_readonly_IO:readOnly.audit()
});
try{
 need(packet.schema==="heptatorch.main3908.window10.readonly-host-recovery-input.v1"&&packet.readonly_recovery_authorized===true&&packet.old_actual_reexecution_authorized===false&&packet.new_START_authorized===false&&packet.Git_mutation_authorized===false,"explicit read-only recovery authority");
 const go=JSON.parse(cached(packet.complete_original_GO,"original GO"));
 const input=JSON.parse(cached(packet.complete_original_input,"original actual input"));
 const start=JSON.parse(cached(packet.complete_original_START,"original durable START"));
 const planView=JSON.parse(cached(packet.complete_source_plan,"complete W10 source plan"));
 const p=input.window_input;
 need(p.window===10&&go.complete_actual_input.blob_sha===packet.complete_original_input.blob_sha&&go.complete_actual_START.blob_sha===packet.complete_original_START.blob_sha,"unchanged original GO/input/START");
 need(planView.window===10&&planView.complete_new_parts.length===31&&planView.complete_new_parts[0].ordinal===992&&planView.complete_new_parts[30].ordinal===1022,"unchanged 31 part source plan");
 const profileRaw=cached(input.complete_profile,"complete profile"),profile=JSON.parse(profileRaw);
 const names=["identity","utf8","codec","strict12","json","streamsha","plan_admission","original_publisher","bounded_publication","window","executor","collection_join"];
 need(JSON.stringify(Object.keys(profile.complete_sources).sort())===JSON.stringify(names.slice().sort()),"all twelve unchanged source identities");
 const raw={};for(const name of names)raw[name]=cached(profile.complete_sources[name],name);
 cached(go.complete_original_loader,"original loader retained but not invoked");

 const UTF8=new Function(raw.utf8+";return createStrictUtf8();")();
 const parseJSON=new Function(raw.json)(),codec=new Function(raw.codec)();
 const streamSHA=new Function(raw.streamsha+";return createStreamingSHA256();")();
 const Plan=new Function(raw.plan_admission+";return createMain3908Fixed1071PlanAdmission;")()(U,parseJSON);
 const metaMap=JSON.parse(cached(profile.complete_plan_input_map,"complete plan input map"));
 const metadata={complete_raw:{},complete_identities:{}};
 for(const [name,pin]of Object.entries(metaMap.complete_originals)){metadata.complete_raw[name]=cached(pin,"plan/"+name);metadata.complete_identities[name]={bytes:pin.bytes,sha256:pin.sha256};}
 const token=Plan.admit(metadata),d=Plan.data(token);metadata.complete_raw=null;
 const bare={window:p.window,complete_official_pins:p.complete_official_pins,prior_part_receipt_pins:p.prior_part_receipt_pins||{},complete_host_profile:p.complete_host_profile};
 need(start.schema==="heptatorch.main3908.fixed1071.actual-window-START.v1"&&start.status==="START"&&start.window===10&&start.actual_run===50555634386&&Plan.equal(start.complete_input_identity,U.identity(JSON.stringify(bare)+"\n"))&&Plan.equal(start.complete_host_profile,input.complete_profile)&&start.one_original_decoding_attempt_only===true,"original single-attempt START remains historical");
 need(Object.keys(p.prior_part_receipt_pins).length===0&&Plan.equal(d.plan.complete_windows[10].complete_part_ordinals,planView.complete_new_parts.map(x=>x.ordinal)),"exact original W10 plan with no prior carry");
 const coreTransport=new Function(raw.strict12+";return createShort32FailureReceiver;")()(U.identity,codec,parseJSON,streamSHA);
 const transport={records(log){counts.transport_records_calls++;return coreTransport.records(log);},decodeChunks(...args){counts.compressed_stream_decodes++;decoded.push({ordinal:decoded.length,member:args[1],role:args[2],complete_expected_raw_identity:args[3]});return coreTransport.decodeChunks(...args);}};
 const Window=new Function(raw.window+";return createMain3908Fixed1071WindowReceiver;")()(U,UTF8,parseJSON,codec,transport,Plan,streamSHA);
 stage="READ_FROZEN_OFFICIAL_ORIGINALS";
 const actual={window:10,complete_originals:{},complete_identities:{}};
 const official=await Promise.allSettled(Object.entries(p.complete_official_pins).map(async([name,pin])=>{if(name==="log")counts.official_log_reads++;return{name,pin,raw:await readOnly.read(pin,"frozen-original/"+name)};}));
 for(const r of official){if(r.status!=="fulfilled")throw r.reason;const x=r.value;actual.complete_originals[x.name]=x.raw;actual.complete_identities[x.name]={bytes:x.pin.bytes,sha256:x.pin.sha256};}
 stage="PROBE_EXISTING_ORIGINAL_WINDOW_OBJECTS";
 const window=await Window.receiveWindow(token,actual,{
  publish:probeExpected,
  async capturePart(receipt){
   const record={schema:"heptatorch.main3908.fixed1071.complete-part-index.v1",original_run:50555634386,complete_data_plan:d.pins.plan,complete_start:p.execution_start,complete_part:receipt,all_original_byte_hashes_and_roundtrip_verified:true,native_or_application_qualified:false};
   const pin=await probeExpected(JSON.stringify(record)+"\n","window-10/part-index-"+String(receipt.ordinal).padStart(4,"0")+".json");
   parts.push({ordinal:receipt.ordinal,file_ordinal:receipt.file_ordinal,part_index:receipt.part_index,complete_index:pin,complete_observed_part_record:record});
   readOnly.capture("recovered-part-"+receipt.ordinal,{ordinal:receipt.ordinal,complete_index:pin,current_full_readback_verified:true});
  },
  captureFinal(value){candidateWindow=value;readOnly.capture("original-window-candidate",{complete_raw:JSON.stringify(value)+"\n",candidate_not_original_terminal:true});}
 });
 actual.complete_originals=null;need(candidateWindow===window,"complete unchanged receiver result captured");
 windowPin=await probeExpected(JSON.stringify(window)+"\n","window-10/complete-original-window.json");
 stage="PROBE_EXISTING_WHOLE_FILE_840";
 const finished=d.plan.complete_windows[10].file_ordinals.filter(o=>Math.max(...d.plan.complete_files[o].complete_parts.map(x=>x.window))===10);
 need(Plan.equal(finished,[840]),"exact only finished file840");
 const byOrdinal=new Map(window.complete_parts.map(x=>[x.ordinal,x]));
 for(const ordinal of finished){
  const f=d.plan.complete_files[ordinal],receipts=f.complete_parts.map(x=>byOrdinal.get(x.ordinal));
  const whole=await Window.finalizeFile(token,ordinal,receipts,{read:pin=>readOnly.read(pin,"saved-only-whole-file/"+ordinal),publish:probeExpected});
  wholeFiles.push({ordinal,path:whole.path,kind:whole.kind,complete_original_identity:whole.complete_original_identity,complete_receipt:whole.complete_receipt_blob});
 }
 return{...outputBase(),status:"PASS_RECOVERED_EXISTING_WINDOW_AND_FINISHED_FILE_OBJECTS_TERMINAL_UNRESOLVED",original_terminal_observed:false,old_execution_completion_not_claimed:true};
}catch(error){
 return{...outputBase(),status:"STOP_READONLY_RECOVERY_AT_FIRST_UNAVAILABLE_OR_INVALID_OBJECT",stage,complete_original_error:errorRecord(error),original_terminal_observed:false,old_execution_completion_not_claimed:true};
}
}
