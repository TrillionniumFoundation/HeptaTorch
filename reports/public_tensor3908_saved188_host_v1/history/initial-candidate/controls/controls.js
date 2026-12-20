async function testTensor3908Saved188SourceBoundaries(input,U,UTF8,gitBlobSha){
"use strict";
const checks=[],diagnostics=[],need=(v,s)=>{if(!v)throw Error("saved188 SOURCE control: "+s);checks.push({label:s,pass:true});};
const P=new Function(input.raws.lossless_json)(),Prior=new Function(input.raws.prior_bindings+";return createTensor3908TwoWindowBindings;")()(U,P,gitBlobSha);
const Bind=new Function(input.bindings+";return createTensor3908Saved188Bindings;")()(U,UTF8,P,gitBlobSha,Prior);
const token=Bind.prepare(input.profile,input.raws),data=Bind.data(token),Receive=new Function(input.receive+";return createTensor3908Saved188Receiver;")(),codec=new Function(input.raws.raw_codec+";return createReceiptZipCodec();")();
const cases=[],state=new Map();let payloadReads=0,zipCalls=0,realTools=0;
function recordError(label,e){const r={name:e?.name||"Error",message:String(e?.message??e)};diagnostics.push({label,source_only:true,complete_original_error:{...r,stack:typeof e?.stack==="string"?e.stack:null}});return r;}
async function refuse(label,fn,text){let observed=null;try{await fn();}catch(e){observed=recordError(label,e);}need(observed!==null&&observed.message.includes(text),label);cases.push({label,source_only:true,outcome:"REFUSED",observed});}
function create(extra){
 const noIO={read:async()=>{payloadReads++;throw Error("SOURCE control has no actual Git reader");},publish:async()=>{realTools++;throw Error("SOURCE control has no real publisher");},snapshot:()=>[]};
 return Receive({B:Bind,token,U,UTF8,codec,zipReader:{inspect(){zipCalls++;throw Error("SOURCE does not inspect ZIP bytes");},member(){zipCalls++;throw Error("SOURCE does not inflate members");}},streamingSHA256:null,IO:noIO,hostSourcePins:input.hostSourcePins,...extra},k=>state.get(k),(k,v)=>state.set(k,v));
}
const first=create();
const pending=await first.execute({mode:"pending"});
need(pending.status==="HOLD_ROOT_DURABLE_START_REQUIRED_NO_MEMBERS_DECODED"&&pending.Root_GO===null&&pending.Root_START===null&&pending.actual_members_decoded===0&&pending.census.member_count===188,"real fixed metadata admission remains pending");
need(state.size===0&&payloadReads===0&&zipCalls===0&&realTools===0,"pending creates no state and reads no payload");
cases.push({label:"complete real fixed metadata pending",source_only:true,outcome:"PENDING_ONLY",complete_pending_identity:U.identity(JSON.stringify(pending,null,2)+"\n")});
await refuse("mode cannot imply resume",()=>create().execute({mode:"resume"}),"one explicit fixed188 byte reception per instance");
const noGo=create();
await refuse("actual mode without Root GO is rejected",()=>noGo.execute({mode:"receive-fixed188-original-members-once",execution_id:"source-control"}),"durable Root GO and START required");
await refuse("same instance is not reopened after rejected actual intent",()=>noGo.execute({mode:"receive-fixed188-original-members-once",execution_id:"source-control"}),"one explicit fixed188 byte reception per instance");
const key="T3908SAVED188:ONCE:"+data.plan.whole_ZIP.sha256,oldState={status:"SOURCE_CONTROL_PREEXISTING_UNKNOWN",actual_execution:false};
state.set(key,oldState);
await refuse("preexisting durable state blocks a new instance",()=>create().execute({mode:"receive-fixed188-original-members-once",execution_id:"source-control",root_go:Bind.profilePin,start:Bind.profilePin,root_go_publication:data.profile.fixed_publications.two_windows}),"has never started");
need(state.get(key)===oldState&&payloadReads===0&&zipCalls===0&&realTools===0,"guard refusal leaves prior state and all original data untouched");state.delete(key);
const events=[],capturedPublications=[],fakeRaw='{"schema":"SOURCE_ONLY_BOUNDARY_CONTROL","status":"HOLD"}\n';
const mockIO={
 async read(p){events.push({operation:"mock_source_read",pin:p});return fakeRaw;},
 async publish(raw,label){capturedPublications.push({label,complete_raw:raw});events.push({operation:"mock_failure_publication",label});throw Error("SOURCE_ONLY_SYNTHETIC_UNKNOWN_FAILURE_PUBLICATION");},
 snapshot(){return JSON.parse(JSON.stringify(events));},
 gitBlobSha
};
const fakePin={blob_sha:gitBlobSha(fakeRaw),...U.identity(fakeRaw)};
await refuse("non-GO source control cannot reach bytes and preserves secondary publication error",()=>create({IO:mockIO}).execute({mode:"receive-fixed188-original-members-once",execution_id:"source-control-refusal",root_go:fakePin,start:fakePin,root_go_publication:data.profile.fixed_publications.two_windows}),"complete exact Root GO and START");
const failure=state.get(key);
need(failure.status==="FAIL_OR_UNKNOWN_STOP_NO_RETRY"&&failure.durable_START_entered===false&&failure.complete_members_before_failure.length===0&&failure.complete_published_parts_before_failure.length===0&&failure.complete_current_member===null&&failure.automatic_retry_permitted===false,"full rejected-before-START failure scope");
need(failure.complete_original_error.message.includes("complete exact Root GO and START")&&failure.complete_failure_publication_error.message.includes("SOURCE_ONLY_SYNTHETIC_UNKNOWN_FAILURE_PUBLICATION")&&typeof failure.complete_failure_raw==="string","first failure and secondary unknown kept separately");
need(capturedPublications.length===1&&capturedPublications[0].complete_raw===failure.complete_failure_raw&&events.filter(e=>e.operation==="mock_source_read").length===2&&zipCalls===0&&payloadReads===0&&realTools===0,"complete failure captured before mock publication, no member or Git call");
diagnostics.push({label:"complete source-only rejected authorization capture",source_only:true,complete_failure:failure,complete_mock_publications:capturedPublications});
state.clear();
await refuse("directory admission requires full actual reader structure",()=>Bind.structure(token,{}),"actual original ZIP complete bounded structure");
await refuse("member admission rejects unrelated arbitrary bytes",()=>Bind.member(token,0,{},new Uint8Array([0,255,128])),"full original expanded bytes and expected SHA");
const tampered={...input.raws,"saved/directory":input.raws["saved/directory"]+" "};
await refuse("one-byte source metadata change is rejected",()=>Bind.prepare(input.profile,tampered),"whole pinned raw saved/directory");
need(Object.isFrozen(data.plan)&&Object.isFrozen(data.plan.complete_original_members)&&Object.isFrozen(data.plan.complete_original_members[0].expected_identity)&&Object.isFrozen(data.plan.complete_saved_ZIP_parts[0]),"complete plan and original identities frozen before any callback");
const vectors=[[],[0],[255],[0,255],[0,255,128],[0,255,128,10],[0xc0,0x80,0xff,0,10,13],Array.from({length:257},(_,i)=>(i*73+19)&255)];
const base64=[];
for(let i=0;i<vectors.length;i++){
 const bytes=new Uint8Array(vectors[i]),encoded=create().encodeCanonicalBase64(bytes),decoded=codec.decodeBase64(encoded);
 need(encoded.length===4*Math.ceil(bytes.length/3)&&decoded.length===bytes.length&&decoded.every((v,j)=>v===bytes[j]),"exact arbitrary-byte canonical base64 control "+i);
 base64.push({index:i,complete_input_bytes:vectors[i],complete_base64:encoded,raw_identity:U.identity(bytes),encoded_identity:U.identity(encoded)});
}
need(base64[0].complete_base64===""&&base64[1].complete_base64==="AA=="&&base64[2].complete_base64==="/w=="&&base64[3].complete_base64==="AP8=","exact empty and padding identities");
need(payloadReads===0&&zipCalls===0&&realTools===0,"all finite source controls used zero original payload/ZIP/native operations");
return{result:{schema:"heptatorch.public.tensor3908.saved188-finite-source-controls.v1",status:"PASS_SOURCE_BOUNDARIES_ONLY",complete_controls:cases,complete_base64_controls:base64,complete_checks:checks,check_count:checks.length,source_pending_plan:data.planPin,actual_original_payload_reads:0,actual_ZIP_inspections:0,actual_member_inflations:0,actual_Git_tool_calls:0,actual_START_created:false,native_or_Torch_executed:false,public_tensor_qualified:false,synthetic_failures_are_not_actual_receipts:true,complete_diagnostics_stored_separately:true},complete_diagnostics:diagnostics};
}
