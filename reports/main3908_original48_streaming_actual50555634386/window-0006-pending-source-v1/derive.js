function deriveFixed1071Window6SourcePreparation(input,U,gitBlobSha){
"use strict";
const checks=[],need=(v,s)=>{if(!v)throw Error("fixed1071 W6 source derivation: "+s);checks.push(s);};
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b),text=x=>JSON.stringify(x,null,2)+"\n";
const pin=raw=>({blob_sha:gitBlobSha(raw),...U.identity(raw)});
const bind=(raw,p,label)=>{need(typeof raw==="string"&&equal(pin(raw),p),"complete "+label);return raw;};
need(input.schema==="heptatorch.main3908.fixed1071.window6-source-derivation-input.v1","fixed derivation schema");
const parent=bind(input.complete_parent_program_raw,input.complete_parent_program,"W5 pending program");
const parentInputRaw=bind(input.complete_parent_input_raw,input.complete_parent_input,"W5 pending input");
const parentInput=JSON.parse(parentInputRaw),parentHostRaw=parentInput.complete_host_input_raw,parentHost=JSON.parse(parentHostRaw);
need(equal(pin(parentHostRaw),parentInput.complete_host_input),"original W5 complete host input");
need(parentHost.window_input.window===5&&!Object.hasOwn(parentHost.window_input,"execution_start"),"original W5 pending input is not an actual START");
need(parentInput.schema==="heptatorch.main3908.fixed1071.window5-pending-preparation-input.v1"&&text(parentInput)===parentInputRaw,"parent input exact serialization");
need(text(parentHost)===parentHostRaw,"parent host exact serialization");
need(input.previous_actual_publication==="33b2da31c4a9cf633de90f5de27640a1c040bc4f","actual W5 publication");
const previousReady=JSON.parse(bind(input.complete_previous_ready_raw,input.complete_previous_ready,"published W5 actual Ready"));
const previousTerminal=JSON.parse(bind(input.complete_previous_terminal_raw,input.complete_previous_terminal,"complete W5 actual terminal"));
need(previousReady.window===5&&previousReady.unique_actual_calls===1&&previousTerminal.window===5,"previous actual window and one original invocation");
need(previousTerminal.status==="PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY"&&previousTerminal.original_part_count===25&&previousTerminal.finished_whole_file_count===1,"original W5 terminal scope");
need(previousTerminal.full_application_qualified===false&&previousTerminal.numerical_semantics_checked===false&&previousTerminal.native_or_Torch_executed===false,"previous limited qualification preserved");
const bare=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
need(equal(bare(previousReady.complete_terminal),input.complete_previous_terminal),"Ready binds original terminal");
const range=(start,count)=>Array.from({length:count},(_,i)=>start+i);
need(Array.isArray(input.complete_incoming_indexes)&&equal(input.complete_incoming_indexes.map(x=>x.ordinal),range(882,11)),"eleven exact incoming metadata indexes");
const incoming={};
for(const row of input.complete_incoming_indexes){
 const r=JSON.parse(bind(row.complete_raw,row.pin,"incoming "+row.ordinal));
 need(r.schema==="heptatorch.main3908.fixed1071.complete-part-index.v1"&&r.original_run===50555634386&&r.complete_part.ordinal===row.ordinal&&r.complete_part.window===5&&r.complete_part.file_ordinal===818,"original incoming metadata domain "+row.ordinal);
 need(equal(bare(previousReady.complete_saved_parts882_through892_for_W6.find(p=>p.ordinal===row.ordinal)?.complete_index||{}),row.pin),"published Ready incoming "+row.ordinal);
 need(equal(bare(previousTerminal.complete_part_indexes.find(p=>p.ordinal===row.ordinal)?.complete_index||{}),row.pin),"original terminal incoming "+row.ordinal);
 need(r.all_original_byte_hashes_and_roundtrip_verified===true&&r.native_or_application_qualified===false,"incoming receipt limits "+row.ordinal);
 incoming[String(row.ordinal)]=row.pin;
}
const edits=[];
let source=parent;
function replace(oldText,newText,label){
 const at=source.indexOf(oldText);
 need(at>=0&&source.indexOf(oldText,at+oldText.length)===-1,"unique source edit "+label);
 const before=source;source=before.slice(0,at)+newText+before.slice(at+oldText.length);
 need(source.slice(at,at+newText.length)===newText,"source edit applied "+label);
 need(source.slice(0,at)+oldText+source.slice(at+newText.length)===before,"coordinate inverse "+label);
 edits.push({label,character_offset:at,before:oldText,after:newText,complete_before_identity:U.identity(before),complete_after_identity:U.identity(source)});
}
replace("prepareFixed1071Window5Pending","prepareFixed1071Window6Pending","entry");
replace('"fixed1071 window5 pending preparation: "','"fixed1071 window6 pending preparation: "',"error scope");
replace('"heptatorch.main3908.fixed1071.window5-pending-preparation-input.v1"','"heptatorch.main3908.fixed1071.window6-pending-preparation-input.v1"',"input schema");
replace("hostInput.window_input.window===5","hostInput.window_input.window===6","host window");
replace('"window5 and no actual execution START"','"window6 and no actual execution START"',"host assertion label");
replace('need(!Object.values(hostInput.window_input.complete_official_pins).some(p=>bySha.has(p.blob_sha)),"official logs and originals excluded from pending loader reads");','need(JSON.stringify(Object.keys(hostInput.window_input.complete_official_pins).sort())===JSON.stringify(["artifacts","jobs","log","run"])&&Object.values(hostInput.window_input.complete_official_pins).every(p=>p===null),"all four W6 official inputs explicitly pending; no inherited log or fabricated identity");',"explicit missing W6 official identities");
replace("result.complete_result.window===5","result.complete_result.window===6","returned window");
replace('"window5 has no actual START"','"window6 has no actual START"',"returned assertion label");
replace("plan.complete_windows[5]","plan.complete_windows[6]","plan window");
replace("Math.max(...f.complete_parts.map(p=>p.window))===5","Math.max(...f.complete_parts.map(p=>p.window))===6","finishing boundary");
replace("Math.max(...f.complete_parts.map(p=>p.window))>5","Math.max(...f.complete_parts.map(p=>p.window))>6","deferred boundary");
replace("f.complete_parts.filter(p=>p.window<5)","f.complete_parts.filter(p=>p.window<6)","prior boundary");
replace('"heptatorch.main3908.fixed1071.window5-complete-source-plan-projection.v1"','"heptatorch.main3908.fixed1071.window6-complete-source-plan-projection.v1"',"projection schema");
replace("collection.complete_windows[5]","collection.complete_windows[6]","collection window");
replace("completed whole file in window5.","completed whole file in window6.","deferred note");
replace('"heptatorch.main3908.fixed1071.window5-pending-preparation-replay.v1"','"heptatorch.main3908.fixed1071.window6-pending-preparation-replay.v1"',"result schema");
replace('"PASS_SOURCE_METADATA_PREPARATION_ACTUAL_WINDOW5_HOLD"','"PASS_SOURCE_METADATA_PREPARATION_ACTUAL_WINDOW6_HOLD"',"result source-only status");
let reverse=source;
for(const e of edits.slice().reverse()){
 need(reverse.slice(e.character_offset,e.character_offset+e.after.length)===e.after,"reverse coordinate "+e.label);
 reverse=reverse.slice(0,e.character_offset)+e.before+reverse.slice(e.character_offset+e.after.length);
}
need(reverse===parent,"complete W5 pending program restored");
const host=JSON.parse(parentHostRaw);host.window_input.window=6;
host.window_input.complete_official_pins={run:null,jobs:null,artifacts:null,log:null};
const hostRaw=text(host),hostEdits=[{path:["window_input","window"],before:5,after:6},...["run","jobs","artifacts","log"].map(name=>({path:["window_input","complete_official_pins",name],before:parentHost.window_input.complete_official_pins[name],after:null}))];
const restoredHost=JSON.parse(hostRaw);
for(const e of hostEdits.slice().reverse()){let x=restoredHost;for(const key of e.path.slice(0,-1))x=x[key];need(equal(x[e.path.at(-1)],e.after),"host reverse current "+e.path.join("."));x[e.path.at(-1)]=e.before;}
need(text(restoredHost)===parentHostRaw,"entire W5 host restored including four original official pins");
const prepared=JSON.parse(parentInputRaw);prepared.schema="heptatorch.main3908.fixed1071.window6-pending-preparation-input.v1";prepared.complete_host_input=pin(hostRaw);prepared.complete_host_input_raw=hostRaw;
const preparedRaw=text(prepared),inputEdits=["schema","complete_host_input","complete_host_input_raw"].map(name=>({path:[name],before:parentInput[name],after:prepared[name]}));
const restoredInput=JSON.parse(preparedRaw);
for(const e of inputEdits.slice().reverse()){need(equal(restoredInput[e.path[0]],e.after),"input inverse current "+e.path[0]);restoredInput[e.path[0]]=e.before;}
need(text(restoredInput)===parentInputRaw,"entire W5 preparation input restored");
need(equal(prepared.complete_allowed_source_and_metadata_inputs,parentInput.complete_allowed_source_and_metadata_inputs)&&equal(prepared.complete_loader,parentInput.complete_loader),"all23 original immutable input pins and loader unchanged");
const future=JSON.parse(hostRaw);future.window_input.prior_part_receipt_pins=incoming;
need(!Object.hasOwn(future.window_input,"execution_start")&&Object.values(future.window_input.complete_official_pins).every(x=>x===null),"future template remains missing official records and START");
const boundary={
 schema:"heptatorch.main3908.fixed1071.window6-source-boundary.v1",
 status:"HOLD_W6_OFFICIAL_ORIGINALS_ROOT_GO_AND_ACTUAL_EXECUTION",
 previous_actual_publication:input.previous_actual_publication,
 complete_previous_ready:input.complete_previous_ready,complete_previous_terminal:input.complete_previous_terminal,
 complete_incoming_index_pins:input.complete_incoming_indexes.map(({ordinal,pin})=>({ordinal,complete_index:pin})),
 original_run:50555634386,original_attempt:1,original_head:"a7453c6b8938297a9565c2a8e888c967635c18e2",original_job:155998393410,
 original_job_metadata_received:false,complete_official_pins:{run:null,jobs:null,artifacts:null,log:null},
 expected_new_parts:range(893,36),expected_finishing_files:range(818,9),expected_incoming_parts:range(882,11),
 expected_deferred_file:827,expected_saved_outgoing_parts:range(910,19),deferred_file_all_parts:range(910,26),
 expected_data_chunk_count:207,expected_data_encoded_characters:3049620,
 expected_prepared_data_log:{bytes:3191023,sha256:"a31fa4dbed79e98447e801e209b8641fd923a6a7671a2dffaa48ba120c22f121"},
 deferred_whole_identity:{bytes:16940568,sha256:"6e011429ef9327eec0cd7860d8e113675f0656eef76b237e2f80055da82ae41b"},
 original_16MiB_global_rejection_preserved:true,whole_file_aggregate_allocated:false,all_originals_aggregate_allocated:false,
 official_log_first_read_owned_by:"Root",actual_START_created:false,original_payload_reads:0,original_stream_decodes:0,
 original_archive_downloads:0,native_or_Torch_executed:false,refs_written:false,
 actual_window_qualified:false,full_application_qualified:false,
 unchanged_production_source_count:12,
 future_input_is_template_only:true
};
return {
 schema:"heptatorch.main3908.fixed1071.window6-complete-source-derivation.v1",
 status:"PASS_SOURCE_DERIVATION_ONLY_ACTUAL_HOLD",
 complete_parent_program:input.complete_parent_program,complete_parent_program_raw:parent,
 complete_program_identity:pin(source),complete_program:source,complete_source_edits:edits,
 complete_parent_host_input_identity:parentInput.complete_host_input,complete_parent_host_input_raw:parentHostRaw,
 complete_host_input_identity:pin(hostRaw),complete_host_input_raw:hostRaw,complete_host_edits:hostEdits,
 complete_parent_input_identity:input.complete_parent_input,complete_parent_input_raw:parentInputRaw,
 complete_preparation_input_identity:pin(preparedRaw),complete_preparation_input_raw:preparedRaw,complete_input_edits:inputEdits,
 complete_future_template_identity:pin(text(future)),complete_future_template_raw:text(future),
 complete_boundary_identity:pin(text(boundary)),complete_boundary_raw:text(boundary),
 complete_before_after_inverses_verified:true,complete_checks:checks
};
}
