async function replayMain3908Window11Source(input,readBlobRaw){
"use strict";
const rows=[],cache=new Map(),checks=[];
function need(v,m){if(!v)throw Error("W11 complete SOURCE replay: "+m);checks.push(m);}
need(input.schema==="heptatorch.main3908.fixed1071.window11.source-replay-input.v1"&&input.actual_or_payload_reads_authorized===false,"explicit SOURCE replay only");
const allowed=new Map(input.allowed_reads.map(p=>[p.blob_sha,p]));
need(allowed.size===input.allowed_reads.length,"unique full source/metadata whitelist");
let U,T,G;function same(raw,p){const a=U.identity(raw);need(a.bytes===p.bytes&&a.sha256===p.sha256&&G.gitBlob(T.encode(raw))===p.blob_sha,"whole allowed blob "+p.blob_sha);}
async function read(p){
 const e=allowed.get(p.blob_sha);need(e&&e.bytes===p.bytes&&e.sha256===p.sha256,"every read is in SOURCE/metadata whitelist");
 if(cache.has(p.blob_sha))return cache.get(p.blob_sha);
 const raw=await readBlobRaw(p);need(typeof raw==="string","complete source string");cache.set(p.blob_sha,raw);rows.push({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256,roles:e.roles});if(U&&T&&G)same(raw,p);return raw;
}
const ir=await read(input.utilities.identity),tr=await read(input.utilities.utf8),gr=await read(input.utilities.git);
U=new Function(ir)();T=new Function(tr+";return createStrictUtf8();")();G=new Function("return ("+gr+");")()(T);for(const r of rows)same(cache.get(r.blob_sha),r);
const parse=new Function(await read(input.utilities.json))();
function data(raw){const p=parse(raw);need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected&&p.stats.all_unsafe_numeric_lexemes_preserved,"complete lossless parse");return p.value;}
const fixed=data(await read(input.inputs.fixed)),prepare=new Function("return ("+await read(input.programs.prepare)+");")();
const initial=await prepare(fixed,read),initialRaw=JSON.stringify(initial,null,2)+"\n";
need(initialRaw===await read(input.expected.initial_preparation),"whole initial SOURCE result byte-for-byte");
need(JSON.stringify(initial.complete_source_plan,null,2)+"\n"===await read(input.expected.initial_plan)&&initial.complete_future_template_raw===await read(input.expected.initial_template)&&JSON.stringify(initial.complete_template_derivation,null,2)+"\n"===await read(input.expected.initial_derivation),"all initial artifacts exact, including null/HOLD history");
const binding=data(await read(input.inputs.binding)),bind=new Function("return ("+await read(input.programs.bind)+");")();
const final=await bind(binding,read),finalRaw=JSON.stringify(final,null,2)+"\n";
need(finalRaw===await read(input.expected.binding_result)&&final.complete_future_template_raw===await read(input.expected.loader_input),"complete real-parent SOURCE result and final loader input byte-for-byte");
const controls=[];let calls=0;
const noRead=()=>{calls++;throw Error("NON_NATIVE forbidden read");};
const pending=await bind({...binding,previous_binding:null},noRead);
need(pending.status==="HOLD_REAL_PUBLISHED_W10_CONTINUATION_REQUIRED"&&pending.metadata_reads===0&&calls===0,"missing actual parent holds before all reads");
controls.push({name:"NON_NATIVE null parent",status:"PASS",actual_reads:0,complete_return:pending});
for(const [name,value,message]of [
 ["NON_NATIVE non-source flag",{...binding,source_only:false},"exact SOURCE input"],
 ["NON_NATIVE unpublished parent",{...binding,previous_binding:{...binding.previous_binding,complete_publication:null}},"exact already published W10 binding"]]){
 let caught=null;try{await bind(value,noRead);}catch(e){caught={name:e.name,message:e.message};}need(caught&&caught.message.includes(message)&&calls===0,"explicit SOURCE refusal "+name);controls.push({name,status:"PASS_EXPECTED_REFUSAL",complete_exception:caught,actual_reads:0});
}
let corruptedReads=0,caught=null;
try{await bind(binding,async p=>{const raw=await read(p);if(p.blob_sha===binding.previous_binding.complete_terminal.blob_sha){corruptedReads++;return raw+" ";}return raw;});}catch(e){caught={name:e.name,message:e.message};}
need(corruptedReads===1&&caught&&caught.message.includes("whole metadata identity W10-new-terminal"),"NON_NATIVE changed whole terminal rejected before interpretation");
controls.push({name:"NON_NATIVE one extra byte in saved terminal copy",status:"PASS_EXPECTED_REFUSAL",complete_exception:caught,changed_complete_value_source:binding.previous_binding.complete_terminal,mutation:{append:" "},real_metadata_changed:false,extra_remote_reads:0});
need(rows.length===allowed.size,"every declared source/metadata dependency fully read");
return{schema:"heptatorch.main3908.fixed1071.window11.source-replay-receipt.v1",status:"PASS_COMPLETE_SOURCE_AND_REAL_PARENT_METADATA_REPLAY_ONLY",initial_SOURCE_checks:initial.source_checks,parent_SOURCE_metadata_checks:final.source_and_metadata_checks,complete_initial_result:U.identity(initialRaw),complete_final_result:U.identity(finalRaw),complete_final_loader_input:U.identity(final.complete_future_template_raw),complete_NON_NATIVE_controls:controls,whole_blob_reads:rows.length,whole_blob_bytes:rows.reduce((n,r)=>n+r.bytes,0),complete_read_ledger:rows,replay_checks:checks.length,complete_replay_checks:checks,old_execution_status:"UNKNOWN",actual_W11_state:"HOLD_NO_LOG_GO_OR_START",original_log_API_calls:0,original_log_blob_reads:0,canonical_part_body_reads:0,codec_calls:0,actual_START_created:false,native_or_Torch_executed:false,refs_written:false};
}
