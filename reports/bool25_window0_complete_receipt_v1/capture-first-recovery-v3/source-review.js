async function reviewBool0CaptureFirstRecoverySources(input,U){
"use strict";
const checks=[],need=(ok,label)=>{checks.push({label,passed:!!ok});if(!ok)throw Error("Bool0 bounded capture-first review: "+label);};
const same=(a,b)=>a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256;
for(const [name,row]of Object.entries(input.sources))need(same(U.identity(row.raw),row),"complete fixed source "+name);
const s=Object.fromEntries(Object.entries(input.sources).map(([name,row])=>[name,row.raw])),d=JSON.parse(s.derivation),recovery=JSON.parse(s.recovery),packet=JSON.parse(s.packet),prior=JSON.parse(recovery.complete_checkpoint_raw),failure=JSON.parse(recovery.complete_prior_interruption_raw);
need(d.complete_before_source===s.old_harness&&d.complete_after_source===s.harness&&d.complete_edits.length===12,"full old/new harness and12 exact edits");
let value=s.old_harness;
for(const e of d.complete_edits){
 need(same(U.identity(value),e.before_complete_identity)&&value.indexOf(e.before)===e.offset&&value.lastIndexOf(e.before)===e.offset,"whole source unique forward "+e.label);
 value=value.slice(0,e.offset)+e.after+value.slice(e.offset+e.before.length);
 need(same(U.identity(value),e.after_complete_identity),"whole source forward identity "+e.label);
}
need(value===s.harness,"complete forward harness equality");
for(const e of [...d.complete_edits].reverse()){
 need(value.slice(e.offset,e.offset+e.after.length)===e.after,"full positional inverse "+e.label);
 value=value.slice(0,e.offset)+e.before+value.slice(e.offset+e.after.length);
 need(same(U.identity(value),e.before_complete_identity),"full inverse identity "+e.label);
}
need(value===s.old_harness,"whole original harness restored");
need(same(U.identity(s.entry),{bytes:8447,sha256:"06624a608d6a28af932e8494533b58f2f12593db8bf7dbc5e1e2cf00d45714dc"}),"whole immutable original entry");
need(same(U.identity(s.packet),{bytes:3496,sha256:"4e2ec4989b932002afcacf9154a494c49386d3be5f9559f6393b46c1d591f86a"}),"whole immutable original execution packet");
need(packet.profile_id==="bool0"&&packet.actual.relay_admission.relay_run===50480264494&&packet.actual.relay_admission.relay_attempt===1&&packet.actual.relay_admission.relay_head==="79a492243a4492e0a7526854e34a1eff68b0db7b","fixed original attempt1 relay admission");
need(prior.original_member_count===125&&prior.whole_members.length===125&&prior.whole_members.every((x,i)=>x.ordinal===i)&&prior.complete_original_bytes===44200196,"entire original125 callback census");
need(prior.complete_input_reads.length===76&&new Set(prior.complete_input_reads.map(x=>x.blob)).size===73&&prior.complete_input_reads.reduce((n,x)=>n+x.bytes,0)===42606827,"full original76 input rows/73 unique/bytes");
need(failure.status==="HOLD_COMPLETE_HOST_RESULT_STORAGE_UNKNOWN"&&failure.complete209_member_qualification===false&&failure.automatic_retries===0,"original V2 failure remains unknown, not pass/fail of209 admission");
need(failure.complete_prior_failure.complete_error.includes("complete-host-result.json after 45000ms; no retry"),"actual final storage error preserved verbatim");
need(s.driver.startsWith(s.bounded+"\n"),"complete original boundedIO implementation embedded unchanged");
const helperAt=s.harness.indexOf("async function persistBoolWindow0ActualCapture("),main=s.harness.slice(0,helperAt),helper=s.harness.slice(helperAt),entryAt=main.indexOf("const result=await entry("),capturedAt=main.indexOf('capture("complete-entry-result",result);'),persistAt=main.indexOf("return await persistBoolWindow0ActualCapture");
need(entryAt>0&&capturedAt>entryAt&&persistAt>capturedAt,"actual entry result capture immediately precedes postdecode persistence");
need(main.slice(entryAt,capturedAt).includes("capture(\"members/")&&!main.slice(entryAt,capturedAt).includes("api.freeze(")&&!main.slice(entryAt,capturedAt).includes("api.read("),"complete member callbacks contain no remote Git IO");
need(main.indexOf("capture(\"complete-callback-metadata\"")>capturedAt&&main.indexOf("capture(\"complete-decoded-capture\"")<persistAt,"all complete result and callback metadata captured first");
need(main.includes("cache.clear();")&&main.indexOf("cache.clear();")<persistAt,"whole raw input cache released before persistence");
need(main.indexOf("for(const expected of prior.complete_input_reads)")<entryAt&&main.includes('cache.set(expected.blob,raw)')&&main.includes('need(cache.has(blob)')&&main.includes('const raw=cache.get(blob)'),"whole fixed preload followed by cache-only original entry reads");
need(main.includes("bytes.length<=131072")&&main.includes("<=8*1024*1024"),"original small UTF8 convenience-copy bounds unchanged");
need(helper.includes("identity.bytes<=675000")&&helper.includes("offset+675000")&&helper.includes("(bytes[end]&0xc0)===0x80"),"strict675000-byte UTF8 parts and codepoint boundary");
need(helper.indexOf('capture("complete-decoded-capture",captured)')<helper.indexOf("await api.freeze"),"entire captured result retained before helper writes");
need(s.driver.indexOf('capture("write-intent/"+path')<s.driver.indexOf("io.create(raw)"),"raw bytes and expected Git SHA captured before mutation");
need(s.driver.indexOf('capture("created-before-readback/"+path')<s.driver.indexOf('io.read(blob)'),"created SHA captured before complete readback");
need(s.driver.includes('blob===expectedGit')&&s.driver.includes('observed===raw')&&s.driver.includes("whole_readback:true"),"full created and whole-readback identities required");
need(s.driver.includes("automatic_create_retry:false")&&s.driver.includes("read_only_expected_SHA_probe_allowed:true")&&s.driver.includes("automatic_unknown_IO_retries:0"),"unknown IO never blindly recreated or retried");
const UTF8=new Function(s.utf8+"\nreturn createStrictUtf8;")()(),Git=new Function("return ("+s.git+");")()(UTF8);
const module=new Function(s.harness+"\nreturn {receiveBoolWindow0Actual,persistBoolWindow0ActualCapture};")();
const base="reports/bool25_window0_complete_receipt_v1/actual-50480264494-root-reception-v3",controlStatus="CONTROL_ONLY_NOT_AN_ACTUAL_ENTRY_RESULT";
function controlCapture(payload){return{schema:"heptatorch.bool25.window0.complete-decoded-capture.v1",base,state:{completed:false,entry_returned:true,storage_complete:false,original_member_count:0,complete_original_bytes:0,small_original_UTF8_bytes:0},result:{status:controlStatus,payload},entry_identity:{bytes:8447,sha256:"06624a608d6a28af932e8494533b58f2f12593db8bf7dbc5e1e2cf00d45714dc"},complete_member_callbacks:[],complete_progress_events:[],complete_small_originals:[],small_bodies:[],complete_input_reads:[],complete_preloaded_inputs:[]};}
let failureWrites=0;const failedMemory=new Map(),failureFixture=controlCapture("capture-before-synthetic-storage-failure");let caught=null;
try{await module.persistBoolWindow0ActualCapture({identity:U,capture:(key,value)=>{failedMemory.set(key,value);},freeze:async()=>{failureWrites++;need(failedMemory.has(base+"/memory/complete-decoded-capture")&&failedMemory.has(base+"/memory/complete-document/complete-host-result.json"),"mock failure: full result captured before first write");throw Error("CONTROL_ONLY_SYNTHETIC_STORAGE_FAILURE");}},failureFixture,s.utf8);}catch(e){caught=String(e);}
need(caught&&caught.includes("CONTROL_ONLY_SYNTHETIC_STORAGE_FAILURE")&&failureWrites===1,"one synthetic storage failure, zero automatic retries");
need(failedMemory.get(base+"/memory/complete-decoded-capture").result.payload===failureFixture.result.payload&&failedMemory.get(base+"/memory/storage-failure").complete_entry_result_already_captured===true,"synthetic failure preserves entire original control payload");
const memory=new Map(),written=new Map(),fixture=controlCapture("a".repeat(674928)+"é🙂𠮷"+"z".repeat(80));let writes=0;
const result=await module.persistBoolWindow0ActualCapture({identity:U,capture:(key,value)=>{memory.set(key,value);},freeze:async(path,raw)=>{writes++;need(U.identity(raw).bytes<=675000,"synthetic complete piece within675000 bytes");need(memory.has(base+"/memory/complete-decoded-capture"),"synthetic complete result captured before storage");written.set(path,raw);return{path,blob:Git.gitBlob(UTF8.encode(raw)),...U.identity(raw),whole_readback:true};}},fixture,s.utf8);
need(result.status==="FAIL_ORIGINAL_HOST_RESULT_PRESERVED"&&result.original_entry_result_status===controlStatus,"synthetic nonPASS entry status never upgraded");
const document=result.complete_result;need(document.storage==="ordered-parts"&&document.parts.length===2,"one meaningful UTF8 boundary fixture produces two full parts");
const assembled=document.parts.map(x=>written.get(x.row.path)).join(""),expected=JSON.stringify(fixture.result,null,2)+"\n";
need(assembled===expected&&same(U.identity(assembled),document.whole),"entire multipart UTF8 round trip and wholeSHA");
need(document.parts[0].offset===0&&document.parts[1].offset===document.parts[0].bytes&&document.parts.every(x=>x.bytes<=675000),"complete ordered nonoverlapping byte ranges");
need(document.parts[0].bytes===674999,"synthetic cut backs up one byte rather than splitting the two-byte codepoint");
need(result.state.storage_complete===true&&memory.has(base+"/memory/FINAL"),"synthetic finished storage checkpoint only after all writes");
return{schema:"heptatorch.bool25.window0.capture-first-source-review.v1",status:"PASS_SOURCE_AND_BOUNDED_STORAGE_CONTROLS_ONLY",check_count:checks.length,complete_checks:checks,complete_input_identities:Object.fromEntries(Object.entries(input.sources).map(([k,v])=>[k,{bytes:v.bytes,sha256:v.sha256}])),complete_source_edits:12,full_original_entry_and_packet_unchanged:true,original76_inputs:76,original_unique_inputs:73,original_input_bytes:42606827,source_control_synthetic_storage_failures:1,source_control_synthetic_failure_write_calls:failureWrites,source_control_UTF8_parts:document.parts.length,source_control_UTF8_whole:document.whole,source_control_in_memory_writes:writes,actual_entry_executions:0,actual_ZIP_or_archive_decodes:0,external_Git_IO_in_controls:0,native_or_CI_execution:false,original_V2_outcome_reclassified:false};
}
