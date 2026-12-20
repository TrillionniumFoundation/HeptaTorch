async function checkMain3908Window10ContinuationControls(S){
"use strict";
const U=new Function(S.identity)(),UTF8=new Function(S.utf8+";return createStrictUtf8();")(),parseJSON=new Function(S.json)(),G=new Function("return ("+S.git+");")()(UTF8),git=raw=>G.gitBlob(UTF8.encode(raw));
const Plan=new Function(S.plan_admission+";return createMain3908Fixed1071PlanAdmission;")()(U,parseJSON),eq=Plan.equal,codec=new Function(S.codec)();
const SavedFactory=new Function(S.saved_sources+";return createMain3908Window10SavedSources;")(),Verifier=new Function(S.saved_verifier+";return createMain3908Window10SavedStreamVerifier;")()(U.identity,codec);
const base64=new Function(S.original_window+";return createMain3908Fixed1071WindowReceiver;")()(U,UTF8,parseJSON,codec,{},Plan,{}).base64;
const reports=[],assertions=[];let actualToolCalls=0;
function need(v,m){if(!v)throw Error("NON_NATIVE W10 control: "+m);assertions.push(m);}
function p(raw){return{blob_sha:git(raw),...U.identity(raw),complete_remote_readback_verified:true};}
function ident(x){return{bytes:x.bytes,sha256:x.sha256};}
function clone(x){return JSON.parse(JSON.stringify(x));}
function fixture(){
 const bank=new Map(),parts=[],prior=[],rows=[],calls={reads:[],publications:[],decoder:[],inflate:0};
 const oldStart=p("NON_NATIVE_OLD_START\n"),plan=U.identity("NON_NATIVE_DATA_PLAN\n"),metadata=[];
 function saved(raw){const x=p(raw);bank.set(x.blob_sha,raw);return x;}
 function stream(member,role,rawBytes,ordinal){
  const compressed=new Uint8Array([120,156,ordinal&255,3,4,5]),encoded=base64(compressed),ri=U.identity(rawBytes),ci=U.identity(compressed);
  const chunk={status:"COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK",original_member:member,role,complete_identity:ri,compressed_identity:ci,encoding:"base64-zlib",chunk_index:0,chunk_count:1,text_offset:0,encoded,chunk_text_sha256:U.identity(encoded).sha256,complete_zlib_EOF_and_byte_roundtrip:true};
  rows.push({value:chunk,line:rows.length+1});
  return{rawBytes,chunk,proof:{member,role,complete_identity:ri,compressed_identity:ci,chunks:1,original_chunk_characters:16384,producer_chunk_text_hash_and_roundtrip_fields_present:true,complete_original_chunk_fields_verified:true,complete_base64_and_deflate_extent_verified:true,Adler32_verified:true,whole_compressed_and_raw_SHA256_verified:true}};
 }
 const packets=new Map();
 for(const [j,kind]of ["delivery","index"].entries()){
  const raw=JSON.stringify({NON_NATIVE_ONLY:true,kind})+"\n",member="recovery/window-0010/complete-"+kind+".json",role=j===0?"complete-main3908-streaming-delivery-proof":"complete-main3908-streaming-window-index";
  metadata.push({member,role,label:"window-10/complete-"+kind+".json",pin:saved(raw)});stream(member,role,UTF8.encode(raw),j);
 }
 for(let i=0;i<31;i++){
  const ordinal=992+i,rawBytes=new Uint8Array([i+1,0,255].slice(0,1+i%3)),member="NON_NATIVE/part-"+ordinal,role="NON_NATIVE_PART",f=stream(member,role,rawBytes,ordinal);
  const row={ordinal,file_ordinal:i===0?840:841,part_index:i===0?0:i-1,window:10,start:i===0?0:(i-1)*3,end_exclusive:i===0?rawBytes.length:(i-1)*3+rawBytes.length,member,role,raw_identity:U.identity(rawBytes),compressed_identity:f.proof.compressed_identity,chunk_count:1,encoded_characters:f.chunk.encoded.length};
  parts.push(row);packets.set(ordinal,f);
  if(i<27){
   const canonical=base64(rawBytes),rawPin=saved(canonical);
   const receipt={ordinal,file_ordinal:row.file_ordinal,part_index:row.part_index,window:10,start:row.start,end_exclusive:row.end_exclusive,member,role,raw_identity:row.raw_identity,complete_canonical_base64_identity:U.identity(canonical),complete_canonical_base64_blob:rawPin,complete_original_transport:f.proof};
   const record={schema:"heptatorch.main3908.fixed1071.complete-part-index.v1",original_run:50555634386,complete_data_plan:plan,complete_start:oldStart,complete_part:receipt,all_original_byte_hashes_and_roundtrip_verified:true,native_or_application_qualified:false};
   prior.push({ordinal,file_ordinal:row.file_ordinal,part_index:row.part_index,complete_index:saved(JSON.stringify(record)+"\n"),complete_observed_part_record:record});
  }
 }
 const firstMissing=p(base64(packets.get(1019).rawBytes));
 const model={parts,prior,metadata,original_start:oldStart,data_plan:plan,first_missing_canonical_pin:firstMissing};
 const IO={read:async(pin,label)=>{calls.reads.push({pin,label});if(!bank.has(pin.blob_sha))throw Error("NON_NATIVE missing fixture");return bank.get(pin.blob_sha);},publish:async(label,raw,expected)=>{calls.publications.push({label,expected,complete_raw:raw});need(eq(ident(expected),U.identity(raw))&&expected.blob_sha===git(raw),"fake publication exact whole value");bank.set(expected.blob_sha,raw);return{...expected,complete_remote_readback_verified:true,creation_status:"NON_NATIVE_FAKE_VERIFIED"};}};
 const transport={decodeChunks:(all,member,role,expected,format)=>{const row=parts.find(p=>p.member===member);calls.decoder.push(row?row.ordinal:null);need(row&&row.ordinal>=1019&&row.ordinal<=1022,"fake decoder only receives remaining four");const f=packets.get(row.ordinal);need(role===row.role&&eq(expected,row.raw_identity),"fake original decoder signature retained");return{bytes:f.rawBytes,chunks:all.filter(x=>x.value.original_member===member),proof:f.proof};}};
 const Ssaved=SavedFactory({U,UTF8,parseJSON,codec,verifySavedChunks:Verifier.verifySavedChunks,eq,git},model,IO);
 return{bank,model,rows,calls,packets,IO,transport,saved:Ssaved};
}
const fmt={chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304};
async function metadata(f){
 await f.saved.initialize();
 for(const m of f.model.metadata){const got=f.saved.metadata(f.rows,m.member,m.role,ident(m.pin),fmt);need(got.proof.zlib_inflate_called===false&&got.proof.original_prior_deflate_proof_not_reissued===true,"saved metadata explicitly has no new inflate proof");await f.saved.publish(UTF8.decode(got.bytes),m.label);}
}
async function one(f,i){
 const part=f.model.parts[i],got=await f.saved.part(part,f.rows,fmt,base64,f.transport),encoded=base64(got.bytes),pin=await f.saved.publish(encoded,"raw-parts/"+String(part.ordinal).padStart(4,"0")+".base64");
 const receipt={ordinal:part.ordinal,file_ordinal:part.file_ordinal,part_index:part.part_index,window:10,start:part.start,end_exclusive:part.end_exclusive,member:part.member,role:part.role,raw_identity:part.raw_identity,complete_canonical_base64_identity:U.identity(encoded),complete_canonical_base64_blob:pin,complete_original_transport:got.proof};
 const prior=f.saved.priorIndex(receipt);need(i<27?eq(prior.complete_index,f.model.prior[i].complete_index):prior===null,"old index preserved or new index needed "+part.ordinal);return receipt;
}
const good=fixture();await metadata(good);for(let i=0;i<31;i++)await one(good,i);
const audited=good.saved.complete();need(eq(good.calls.decoder,[1019,1020,1021,1022])&&good.calls.publications.length===4&&good.calls.reads.length===56,"27 previous parts and two metadata have56 reads and zero new decoder calls");
need(audited.prior_saved_part_count===27&&audited.saved_metadata_count===2&&audited.new_compressed_stream_calls===4,"complete independent bounded population");
reports.push({case:"NON_NATIVE_COMPLETE_SAVED27_AND_FAKE_NEW4",complete_audit:audited,counts:{reads:56,new_fake_decodes:4,new_fake_publications:4},actual_tools:0,actual_streams:0});
async function refuse(name,work){
 let got=null;try{await work();}catch(e){got=e;}
 need(got!==null,"refusal occurred "+name);
 reports.push({case:name,status:"EXPECTED_SOURCE_INTERFACE_REFUSAL",message:String(got&&got.message||got),actual_tools:0,actual_streams:0});
}
await refuse("wrong old START",async()=>{const f=fixture();f.model.original_start=p("NON_NATIVE_DIFFERENT_START");await metadata(f);await one(f,0);});
await refuse("wrong entire saved index",async()=>{const f=fixture();const key=f.model.prior[0].complete_index.blob_sha;f.bank.set(key,JSON.stringify({unrelated:true})+"\n");await metadata(f);await one(f,0);});
await refuse("wrong saved raw SHA",async()=>{const f=fixture();f.bank.set(f.model.prior[0].complete_observed_part_record.complete_part.complete_canonical_base64_blob.blob_sha,"AA==");await metadata(f);await one(f,0);});
await refuse("wrong interval offset",async()=>{const f=fixture(),r=f.model.prior[0];r.complete_observed_part_record.complete_part.start=1;const raw=JSON.stringify(r.complete_observed_part_record)+"\n";r.complete_index=p(raw);f.bank.set(r.complete_index.blob_sha,raw);await metadata(f);await one(f,0);});
await refuse("old27 cannot be skipped",async()=>{const f=fixture();await metadata(f);await f.saved.part(f.model.parts[27],f.rows,fmt,base64,f.transport);});
await refuse("wrong compressed chunk offset",async()=>{const f=fixture();f.rows[2].value.text_offset=1;await metadata(f);await one(f,0);});
await refuse("extra original chunk field",async()=>{const f=fixture();f.rows[2].value.extra=true;await metadata(f);await one(f,0);});
await refuse("wrong original compressed SHA",async()=>{const f=fixture();f.rows[2].value.compressed_identity={...f.rows[2].value.compressed_identity,sha256:"0".repeat(64)};await metadata(f);await one(f,0);});
await refuse("duplicate saved metadata decode",async()=>{const f=fixture();await metadata(f);const m=f.model.metadata[0];f.saved.metadata(f.rows,m.member,m.role,ident(m.pin),fmt);});
await refuse("wrong saved publication label",async()=>{const f=fixture();await metadata(f);const got=await f.saved.part(f.model.parts[0],f.rows,fmt,base64,f.transport);await f.saved.publish(base64(got.bytes),"raw-parts/0993.base64");});
await refuse("first missing canonical pin mismatch",async()=>{const f=fixture();f.model.first_missing_canonical_pin=p("NON_NATIVE_BAD_CANONICAL");await metadata(f);for(let i=0;i<=27;i++)await one(f,i);});
await refuse("fifth new decode prohibited",async()=>{await good.saved.part({...good.model.parts[30],ordinal:1023},good.rows,fmt,base64,good.transport);});
const ExecFactory=new Function(S.executor+";return createMain3908Window10BoundedExecutor;")();
function runnerFixture(mode){
 const f=fixture(),profilePin=p("NON_NATIVE_ONLY_PROFILE"),readonly=p("NON_NATIVE_READONLY_RECOVERY");
 const profile={fixed:{old_START:f.model.original_start,old_GO:p("NON_NATIVE_OLD_GO"),readonly_recovery:readonly}};
 const pw={window:10,complete_part_ordinals:f.model.parts.map(p=>p.ordinal),file_ordinals:[840,841]};
 const files=[];files[840]={complete_parts:[f.model.parts[0]],complete_identity:{bytes:354565,sha256:U.identity("NON_NATIVE").sha256}};
 const partMap=[];for(const row of f.model.parts)partMap[row.ordinal]=row;
 const context={model:f.model,complete_source_plan_window:pw,original_official_pins:Object.fromEntries(["run","jobs","artifacts","log"].map(k=>[k,p("NON_NATIVE_"+k)]))};
 const events={read:[],claim:[],capture:[],payload:0},bank=new Map(),local=new Map();let capturedClaim=false;
 const IO={
  read:async(pin,label)=>{events.read.push(label);need(bank.has(pin.blob_sha),"fake runner reads only two authorization metadata");return bank.get(pin.blob_sha);},
  publish:async()=>{events.payload++;throw Error("NON_NATIVE no publication allowed");},
  claim:async name=>{events.claim.push(name);if(mode==="old-claim"||capturedClaim)return{status:"NON_NATIVE_PREEXISTING_CLAIM"};capturedClaim=true;return null;},
  capture:(label,value)=>{local.set(label,value);events.capture.push(label);if(mode==="capture-undefined")throw undefined;},
  audit:()=>({NON_NATIVE_ONLY:true,read_labels:events.read.slice(),claims:events.claim.slice(),actual_tools:0}),
  capturedState:()=>({NON_NATIVE_ONLY:true,locally_captured_labels:[...local.keys()]})
 };
 const C={U,parseJSON,git,Plan:{equal:eq,data:()=>({plan:{complete_windows:Array.from({length:11},(_,i)=>i===10?pw:null),complete_parts:partMap,complete_files:files},pins:{plan:f.model.data_plan}})},token:{},context,profile,profile_pin:profilePin,
 makeSaved:()=>({initialize:async()=>{events.payload++;const e=Error("NON_NATIVE_STOP_BEFORE_ANY_LOG_OR_PART");e.stack="NON_NATIVE_DECLARED_STOP";throw e;},audit:()=>({NON_NATIVE_ONLY:true,original_zlib_calls:0})}),
 makeWindow:()=>{throw Error("NON_NATIVE Window must not be called");},complete_source_reads:[]};
 const e=ExecFactory(C,IO),input={schema:"heptatorch.main3908.window10.bounded-continuation-input.v1",complete_profile:profilePin,namespace:"main3908-fixed1071:window10-bounded-continuation-v1",complete_GO:null,execution_start:null};
 let go=e.goValue(input,"1".repeat(40));if(mode==="bad-GO")go.allowed_new_stream_ordinals=[1019,1020,1021];
 const goRaw=JSON.stringify(go)+"\n";input.complete_GO=p(goRaw);bank.set(input.complete_GO.blob_sha,goRaw);
 let start=e.startValue(input);if(mode==="bad-START")start.complete_input_identity=U.identity("NON_NATIVE_WRONG_INPUT");
 const startRaw=JSON.stringify(start)+"\n";input.execution_start=p(startRaw);bank.set(input.execution_start.blob_sha,startRaw);
 if(mode==="old-START")input.execution_start=profile.fixed.old_START;
 if(mode==="old-GO")input.complete_GO=profile.fixed.old_GO;
 return{e,input,events,local};
}
for(const mode of ["old-START","old-GO","bad-GO","bad-START","old-claim","capture-undefined","valid-authorization"]){
 const f=runnerFixture(mode),r=await f.e.run(f.input,{execute_actual_continuation:true});
 need(r.status==="STOP_NEW_CONTINUATION_NO_AUTOMATIC_RETRY"&&r.additional_failure_Git_IO_attempted===false,"new runner stops without retry or failure publication "+mode);
 need(f.events.payload===(mode==="valid-authorization"?1:0),"authorization guard precedes any payload admission "+mode);
 need(!f.events.read.includes("fixed-official/log")&&r.old_executor_called===false,"no old executor or actual log "+mode);
 if(mode==="capture-undefined")need(r.complete_secondary_capture_failures.some(x=>x.complete_secondary_error&&x.complete_secondary_error.thrown_type==="undefined")&&r.complete_snapshot.complete_local_captures["admitted-new-START"],"local full START capture survives external undefined throw");
 reports.push({case:"NON_NATIVE_RUNNER_"+mode,status:r.status,failure_stage:r.complete_original_failure.stage,complete_message:r.complete_original_failure.complete_primary_error.message,complete_IO_labels:f.events.read,complete_claims:f.events.claim,capture_labels:f.events.capture,secondary_capture_error_types:r.complete_secondary_capture_failures.map(x=>x.complete_secondary_error?x.complete_secondary_error.thrown_type:x.complete_capture_exception.thrown_type),actual_tools:0,actual_streams:0});
}
const pending=runnerFixture("valid-authorization"),held=await pending.e.run(pending.input,{execute_actual_continuation:false});
need(held.status==="HOLD_SEPARATE_ROOT_GO_AND_DURABLE_NEW_START_REQUIRED"&&pending.events.read.length===0&&pending.events.claim.length===0,"SOURCE pending has no GO/START/payload IO");
reports.push({case:"NON_NATIVE_PENDING",complete_result:held,actual_tools:0,actual_streams:0});
const BaseIO=new Function(S.durable_io+";return createMain3908CompleteGlobalGithubIO;")();
for(const kind of ["null","undefined"]){
 const raw="NON_NATIVE_COMPLETE_RAW_"+kind+"\n",expected=p(raw),state=new Map(),calls=[];
 const tools={
  mcp__codex_apps__github_fetch_blob:async request=>{calls.push({kind:"GET",request});if(calls.filter(x=>x.kind==="GET").length===1)return{isError:true,structuredContent:{error_code:"NOT_FOUND",error_data:{status:"404"}}};return{structuredContent:{content:raw}};},
  mcp__codex_apps__github_create_blob:async request=>{calls.push({kind:"CREATE",request});if(kind==="null")throw null;throw undefined;}
 };
 const io=BaseIO(U,git,tools,{get:k=>state.get(k),set:(k,v)=>state.set(k,v)},"NON_NATIVE_W10_CONTROL_"+kind);
 let error=null;try{await io.publish("fake-missing-part",raw,expected);}catch(e){error=e;}
 const a=io.audit();
 need(error&&a.quarantined===true&&a.unknown_creates.length===1&&calls.filter(x=>x.kind==="CREATE").length===1&&calls.filter(x=>x.kind==="GET").length===2,"unknown CREATE has one initial GET,one CREATE,one read-only probe then stop "+kind);
 need(a.unknown_creates[0].complete_exception.complete_thrown_value.type===kind&&a.complete_IO[a.complete_IO.length-1].status==="WHOLE_PUBLICATION_VERIFIED","entire typed original throw retained even when read-only probe finds bytes "+kind);
 reports.push({case:"NON_NATIVE_UNKNOWN_CREATE_"+kind,complete_fake_calls:calls,complete_audit:a,complete_failure_message:error.message,actual_tools:0,actual_streams:0});
}
return{schema:"heptatorch.main3908.window10.bounded-continuation-controls.v1",status:"PASS_FINITE_NON_NATIVE_SOURCE_CONTROLS_ONLY",checks:assertions.length,complete_checks:assertions,complete_cases:reports,actual_tool_calls:actualToolCalls,actual_log_or_part_reads:0,actual_stream_decodes:0,actual_START_created:false,original_Window_receiver_invoked:false,old_execution_status:"UNKNOWN"};
}
