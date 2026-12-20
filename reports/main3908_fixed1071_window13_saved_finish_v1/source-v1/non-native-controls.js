async function checkMain3908Window13SavedFinishNonNative(S){
"use strict";
const U=new Function(S.identity)(),UTF8=new Function(S.utf8+";return createStrictUtf8();")(),parseJSON=new Function(S.json)(),G=new Function(S.git+";return createReceiptGitBlobIdentity;")()(UTF8),git=s=>G.gitBlob(UTF8.encode(s));
const eq=(a,b)=>{if(a===b)return true;if(a===null||b===null||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const x=Object.keys(a).sort(),y=Object.keys(b).sort();return x.length===y.length&&x.every((k,i)=>k===y[i]&&eq(a[k],b[k]));};
const Capture=new Function(S.capture+";return createDptrMetadataCaptureCodec;")()(U,parseJSON),Context=new Function(S.context+";return createMain3908Window13SavedFinishContext;")()(U,parseJSON,eq,git,Capture);
const codec=new Function(S.codec)(),streamSHA=new Function(S.streamsha+";return createStreamingSHA256();")(),checks=[],cases=[];
function need(v,m){if(!v)throw Error("NON_NATIVE W13 source control: "+m);checks.push(m);}
function pin(raw){return{blob_sha:git(raw),...U.identity(raw)};}
function base64(bytes){const a="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";let s="";for(let i=0;i<bytes.length;i+=3){const x=bytes[i],b=i+1<bytes.length,c=i+2<bytes.length,y=b?bytes[i+1]:0,z=c?bytes[i+2]:0;s+=a[x>>>2]+a[((x&3)<<4)|(y>>>4)]+(b?a[((y&15)<<2)|(z>>>6)]:"=")+(c?a[z&63]:"=");}return s;}
async function fileCase(name,groups,mutation,expectError){
 const bytes=new Uint8Array(groups.reduce((n,r)=>n+r.length,0));let at=0;for(const g of groups){bytes.set(g,at);at+=g.length;}
 const f={ordinal:0,kind:"EXPLICIT_NON_NATIVE_FIXTURE",path:"NON_NATIVE/"+name,complete_identity:U.identity(bytes),original_mode:0,original_physical:{st_ino:{exact_integer:"9007199254740993"}},case_priority:false,complete_parts:[]},saved=new Map(),rows=[];at=0;
 for(let i=0;i<groups.length;i++){const b=groups[i],raw=base64(b),p=pin(raw),part={ordinal:i,file_ordinal:0,part_index:i,window:0,start:at,end_exclusive:at+b.length,raw_identity:U.identity(b)};at+=b.length;f.complete_parts.push({...part});rows.push({...part,complete_canonical_base64_identity:U.identity(raw),complete_canonical_base64_blob:p});saved.set(p.blob_sha,raw);}
 const data={plan:{complete_files:[f]}},Plan={data:()=>data,equal:eq},reads=[],writes=[],noTransport={records(){throw Error("NON_NATIVE original log forbidden");},decodeChunks(){throw Error("NON_NATIVE stream inflation forbidden");}};
 const Window=new Function(S.window+";return createMain3908Fixed1071WindowReceiver;")()(U,UTF8,parseJSON,{decodeBase64:codec.decodeBase64},noTransport,Plan,streamSHA);
 if(mutation)mutation({rows,saved,f});let returned=null,thrown=null;
 try{returned=await Window.finalizeFile({NON_NATIVE:true},0,rows,{read:async p=>{reads.push(p);return saved.get(p.blob_sha);},publish:async(value,label)=>{writes.push({label,complete_raw:value});return{...pin(value),complete_remote_readback_verified:true,NON_NATIVE_MEMORY_ONLY:true};}});}catch(e){thrown={name:e.name,message:e.message};}
 if(expectError)need(thrown&&writes.length===0,"reject "+name+" before publication");
 else{need(returned&&thrown===null&&writes.length===1,"accept original finalizer "+name);const recorded=parseJSON(writes[0].complete_raw).value;Context.whole(recorded,f,rows);need(recorded.whole_file_SHA_and_EOF_verified===true&&recorded.arbitrary_bytes_not_assumed_UTF8===true,"original byte-only predicates "+name);need(eq(recorded.original_physical.st_ino,{exact_integer:"9007199254740993"}),"unsafe integer metadata intact "+name);}
 cases.push({name,explicit_NON_NATIVE:true,complete_return:returned,complete_error:thrown,read_count:reads.length,publication_count:writes.length,complete_memory_publications:writes,real_Git_calls:0});
}
await fileCase("empty",[new Uint8Array(0)],null,false);
await fileCase("binary-no-UTF8",[new Uint8Array([0,255,128,1])],null,false);
await fileCase("two-intervals",[new Uint8Array([1,2]),new Uint8Array([3,0,255])],null,false);
await fileCase("missing-interval",[new Uint8Array([1]),new Uint8Array([2])],x=>x.rows.pop(),true);
await fileCase("wrong-offset",[new Uint8Array([1]),new Uint8Array([2])],x=>x.rows[1].start=0,true);
await fileCase("wrong-part-hash",[new Uint8Array([1])],x=>x.rows[0].raw_identity=U.identity(new Uint8Array([2])),true);
await fileCase("wrong-whole-hash",[new Uint8Array([1])],x=>x.f.complete_identity=U.identity(new Uint8Array([2])),true);
await fileCase("truncated-canonical",[new Uint8Array([1,2])],x=>x.saved.set(x.rows[0].complete_canonical_base64_blob.blob_sha,"AQ=="),true);
const fixture=cases.find(x=>x.name==="binary-no-UTF8").complete_memory_publications[0].complete_raw,base=parseJSON(fixture).value,oldPin=pin(fixture);
const provenance={schema:"heptatorch.main3908.window13.saved-finish-provenance.v1",original_execution_status:"FAIL_ORIGINAL_WINDOW_RECEPTION_STOPPED",original_unknown_CREATE_retried:false,explicit_NON_NATIVE:true,complete_new_START:{NON_NATIVE_NO_ACTUAL_START:true}};
const decorated=Context.decorate(fixture,base,provenance,oldPin);
need(decorated.startsWith(fixture.slice(0,-2))&&git(decorated)!==oldPin.blob_sha,"new provenance cannot recreate old unknown Git object");
const back=parseJSON(decorated).value;delete back.complete_independent_continuation;need(eq(back,base),"every original field and unsafe integer retained after append");
let refused=false;try{Context.decorate(fixture,base,{...provenance,original_unknown_CREATE_retried:true},oldPin);}catch(e){refused=true;}need(refused,"refuse provenance claiming old CREATE retry");
cases.push({name:"append-only-new-provenance",explicit_NON_NATIVE:true,complete_before:fixture,complete_after:decorated,old_logical_identity:oldPin,new_logical_identity:pin(decorated),actual_START_created:false,real_Git_calls:0});
async function phaseCase(name,behavior){
 const sourcePin=pin("EXPLICIT_NON_NATIVE_PROFILE"),oldGO=pin("EXPLICIT_NON_NATIVE_OLD_GO"),oldStart=pin("EXPLICIT_NON_NATIVE_OLD_START"),evidence=pin("EXPLICIT_NON_NATIVE_EVIDENCE");
 const profile={fixed:{old_GO:oldGO,old_start:oldStart,original_failure:evidence,original_capture:evidence,window_result:evidence,probe404:evidence,original_return:evidence,plan:evidence},forbidden_original_unknown_receipt:oldPin,original_failure_publication:"1111111111111111111111111111111111111111",original_sources:{window:pin(S.window),collection_join:pin(S.collection_join)}};
 const context={remaining_file_ordinals:Array.from({length:21},(_,i)=>913+i),required_raw_part_ordinals:Array.from({length:24},(_,i)=>1120+i),original_execution_status:"FAIL_ORIGINAL_WINDOW_RECEPTION_STOPPED"};
 const input={schema:"heptatorch.main3908.window13.saved-finish-input.v1",complete_profile:sourcePin,namespace:"main3908-fixed1071:window13-saved-finish-v1",complete_GO:null,execution_start:null},memory=new Map(),calls=[],captures=[];let admits=0,claims=0;
 const IO={read:async(p,label)=>{calls.push({kind:"read",label,p});if(behavior==="throw-null")throw null;if(behavior==="throw-undefined")throw undefined;return memory.get(p.blob_sha);},publish:async()=>{calls.push({kind:"forbidden-publish"});throw Error("NON_NATIVE publication must not be reached");},claim:async()=>{claims++;return behavior==="existing-guard"?{prior:"NON_NATIVE"}:null;},capture:(label,value)=>{captures.push({label,complete_value:Capture.pack(value)});if(behavior==="capture-null")throw null;},audit:()=>({explicit_NON_NATIVE:true,complete_IO:calls.slice()}),capturedState:()=>({explicit_NON_NATIVE:true,captures})};
 const executor=new Function(S.executor+";return createMain3908Window13SavedFinishExecutor;")()({U,parseJSON,git,Capture,context,profile,profile_pin:sourcePin,Context,equal:eq,Plan:{admit(){admits++;throw Error("EXPLICIT_NON_NATIVE_STOP_AT_PLAN_ADMISSION");},data(){throw Error("NO_ACTUAL_PLAN");}},makeWindow(){throw Error("NO_ACTUAL_WINDOW");},complete_source_reads:[]},IO);
 const pending=executor.requirements(input);need(pending.actual_payload_reads===0&&pending.actual_START_created===false,"pure requirements "+name);
 const pendingReturn=await executor.run(input,{});need(eq(pendingReturn,pending)&&calls.length===0&&claims===0,"SOURCE branch creates no state "+name);
 let go=executor.goValue(input,"2222222222222222222222222222222222222222");if(behavior==="wrong-GO")go.new_continuation_invocations=2;
 let raw=JSON.stringify(go)+"\n";input.complete_GO=pin(raw);memory.set(input.complete_GO.blob_sha,raw);
 let start=executor.startValue(input);if(behavior==="wrong-START")start.complete_old_START=evidence;
 raw=JSON.stringify(start)+"\n";input.execution_start=pin(raw);memory.set(input.execution_start.blob_sha,raw);
 if(behavior==="old-START")input.execution_start=oldStart;
 const result=await executor.run(input,{execute_actual_saved_finish:true,authorization:"ROOT_REVIEWED_FIXED1071_WINDOW13_SAVED_FINISH_V1"}),snap=executor.snapshot();
 need(result.status==="STOP_NEW_SAVED_FINISH_NO_AUTOMATIC_RETRY"&&result.additional_failure_Git_IO_attempted===false,"honest new failure "+name);
 need(calls.every(x=>x.kind==="read")&&calls.length<=2&&admits===0,"no actual Plan/payload/publication after early failure "+name);
 need(snap.old_guard_or_START_modified===false&&snap.old_window_executor_called===false&&snap.compressed_stream_decodes===0&&snap.original_log_reads===0,"old execution remains untouched "+name);
 if(behavior==="throw-null")need(result.complete_original_error.type==="null","exact primary null retained");
 if(behavior==="throw-undefined")need(result.complete_original_error.type==="undefined","exact primary undefined retained");
 if(behavior==="capture-null")need(result.complete_original_error.type==="null"&&snap.complete_capture_failures.length>=1&&Object.hasOwn(snap.complete_local_capture_envelopes,"admitted-new-START"),"capture failure retains local value and primary null");
 let secondRefused=false;try{await executor.run(input,{execute_actual_saved_finish:true,authorization:"ROOT_REVIEWED_FIXED1071_WINDOW13_SAVED_FINISH_V1"});}catch(e){secondRefused=true;}need(secondRefused,"same executor never retried "+name);
 cases.push({name,explicit_NON_NATIVE:true,complete_return:result,complete_snapshot:snap,fake_read_calls:calls.length,fake_claim_calls:claims,Plan_admit_calls:admits,real_Git_calls:0,actual_START_created:false});
}
for(const name of ["wrong-GO","wrong-START","old-START","existing-guard","throw-null","throw-undefined","capture-null"])await phaseCase(name,name);
return{schema:"heptatorch.main3908.window13.saved-finish-NON_NATIVE-controls.v1",status:"PASS_EXPLICIT_NON_NATIVE_SOURCE_CONTROLS_ONLY",checks:checks.length,complete_checks:checks,complete_cases:cases,case_count:cases.length,original_actual_payloads_read:0,original_compressed_stream_decodes:0,actual_GO_or_START_created:false,real_Git_calls:0,native_or_Torch_executed:false};
}
