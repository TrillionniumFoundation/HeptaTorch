async function replayMain3908GlobalSegmentRecovery(input,readBlobRaw,capture,phase){
"use strict";
if(typeof readBlobRaw!=="function"||typeof capture!=="function"||!["review","controls","prepare"].includes(phase))throw Error("fixed SOURCE replay requires full-pin reader, complete capture and one phase");
const cache=new Map(),reads=[],checks=[];let U,T,G;
function need(v,label){checks.push({label,pass:v===true});if(v!==true)throw Error("global recovery SOURCE replay: "+label);}
function instantiate(raw){return new Function("return ("+raw+");")();}
async function initial(p,label){const raw=await readBlobRaw(p,label);if(typeof raw!=="string")throw Error("full bootstrap source absent");return raw;}
const bootstrapRaw={identity:await initial(input.bootstrap.identity,"bootstrap/identity"),utf8:await initial(input.bootstrap.utf8,"bootstrap/utf8"),git:await initial(input.bootstrap.git_bytes,"bootstrap/git-bytes")};
U=new Function(bootstrapRaw.identity)();T=instantiate(bootstrapRaw.utf8)();G=new Function(bootstrapRaw.git+";return createReceiptGitBlobIdentity;")()(T);
const identity=raw=>({blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)}),verify=(raw,p,label)=>{const i=identity(raw);need(i.blob_sha===p.blob_sha&&i.bytes===p.bytes&&i.sha256===p.sha256,"complete fixed raw "+label);return raw;};
for(const[name,raw]of Object.entries(bootstrapRaw)){const p=input.bootstrap[name==="git"?"git_bytes":name];verify(raw,p,"bootstrap/"+name);cache.set(p.blob_sha,raw);reads.push({label:"bootstrap/"+name,pin:p,reused_within_this_phase:false});}
async function read(p,label){
 need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=16777216&&/^[0-9a-f]{64}$/.test(p.sha256),"full bounded SOURCE pin "+label);
 need(!["1fad490edb97c22e8ef2a64b1567a27fa24910b1","e7829f349ff1aa1c4ed24377e9afcbc27620d285","8f32be46bbfcb6ad42a15363959bf8fd1193297b"].includes(p.blob_sha),"old unknown objects not requested by SOURCE replay");
 const reused=cache.has(p.blob_sha),slot=reads.length;reads.push({label,pin:p,reused_within_this_phase:reused,status:"PENDING"});const raw=verify(reused?cache.get(p.blob_sha):await readBlobRaw(p,label),p,label);cache.set(p.blob_sha,raw);reads[slot]={label,pin:p,reused_within_this_phase:reused};return raw;
}
function captured(label,value){const returned=capture(label,value);need(!(returned&&typeof returned.then==="function"),"capture completed synchronously before comparison "+label);}
function compare(raw,expected,label){captured(label,{complete_observed_raw:raw,complete_observed_identity:identity(raw),complete_expected:expected});need(identity(raw).blob_sha===expected.blob_sha&&U.identity(raw).bytes===expected.bytes&&U.identity(raw).sha256===expected.sha256,"whole observed result equals frozen expected "+label);}
let complete;
if(phase==="review"){
 const raw={},pins=input.review.complete_pins;
 for(const[key,p]of Object.entries(pins)){
  if(key!=="complete_root_capture"){raw[key]=await read(p,"review/"+key);continue;}
  const m=JSON.parse(await read(input.review.complete_root_capture_storage,"whole original failure capture manifest"));let at=0;const pieces=[];
  need(m.part_count===5&&m.complete_parts.length===5&&m.aggregate_GET_or_CREATE_performed===false,"original five-piece failure capture retained");
  for(const part of m.complete_parts){need(part.ordinal===pieces.length&&part.byte_offset===at&&part.character_offset===at&&part.byte_end===at+part.bytes&&part.bytes<=800000,"complete original capture contiguous part");const text=await read(part,"original capture part/"+part.ordinal);need(text.length===part.bytes,"original capture ASCII storage");pieces.push(text);at=part.byte_end;}
  raw[key]=verify(pieces.join(""),p,"whole original failure capture reconstructed");need(at===p.bytes,"entire original capture EOF, no aggregate GET");
 }
 const program=await read(input.review.program,"complete SOURCE reviewer");complete=instantiate(program)({complete_pins:pins,complete_raw:raw},U,s=>G.gitBlob(T.encode(s)));compare(JSON.stringify(complete,null,2)+"\n",input.review.expected,"complete-source-review");
}else if(phase==="controls"){
 const raw={};for(const[name,p]of Object.entries(input.controls.complete_sources))raw[name]=await read(p,"control/"+name);
 const program=await read(input.controls.program,"complete NON_NATIVE control program"),observed=await instantiate(program)(raw);
 const C=instantiate(raw.capture_codec)(U,new Function(raw.lossless_json)()),capturedRaw=C.render(C.pack(observed));
 captured("complete-NON_NATIVE-original-return",{complete_raw:capturedRaw,complete_identity:identity(capturedRaw),stack_bytes_are_from_this_call_only:true});
 complete=observed.projection;compare(JSON.stringify(complete,null,2)+"\n",input.controls.expected,"complete-NON_NATIVE-projection");
}else{
 const loader=await read(input.prepare.loader,"complete production SOURCE loader"),pending=JSON.parse(await read(input.prepare.pending_input,"pending stage input"));let toolCalls=0,stateCalls=0;
 const forbidden=()=>{toolCalls++;throw Error("SOURCE replay forbids actual Git/START/data capability");};
 const result=await instantiate(loader)(input.prepare.profile,pending,read,{mcp__codex_apps__github_fetch_blob:forbidden,mcp__codex_apps__github_create_blob:forbidden},{get(){stateCalls++;return undefined;},set(){stateCalls++;throw Error("SOURCE replay forbids state mutation");}});
 complete={complete_SOURCE:result.SOURCE,complete_pending:result.pending(pending),actual_tool_calls:toolCalls,actual_state_calls:stateCalls};
 compare(JSON.stringify(complete,null,2)+"\n",input.prepare.expected,"complete-production-source-preparation");
}
const result={schema:"heptatorch.main3908.global1071.segment-source-phased-replay.v1",status:"PASS_EXACT_SOURCE_PHASE_ONLY",phase,complete_result:complete,checks:checks.length,complete_checks:checks,complete_read_roster:reads,actual_original_reads:0,actual_execution_calls:0,actual_STARTs:0,refs_written:0,global_qualification:"HOLD"};
const final=JSON.stringify(result,null,2)+"\n",saved=capture("complete-source-phase-result/"+phase,{complete_raw:final,identity:identity(final)});if(saved&&typeof saved.then==="function")throw Error("final complete source capture must be synchronous");return result;
}