async function reviewTensor3908RootTwoPhaseSource(input,readSource){
"use strict";
const U=new Function("\nconst K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];\nfunction utf8(s){if(typeof s!==\"string\")return s;if(!/[^\\x00-\\x7f]/.test(s)){const out=new Uint8Array(s.length);for(let i=0;i<s.length;i++)out[i]=s.charCodeAt(i);return out;}let n=0;for(const c of s){const v=c.codePointAt(0);n+=v<128?1:v<2048?2:v<65536?3:4;}const out=new Uint8Array(n);let p=0;for(const c of s){let v=c.codePointAt(0);if(v>=0xd800&&v<=0xdfff)v=0xfffd;if(v<128)out[p++]=v;else if(v<2048){out[p++]=0xc0|(v>>6);out[p++]=0x80|(v&63);}else if(v<65536){out[p++]=0xe0|(v>>12);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}else{out[p++]=0xf0|(v>>18);out[p++]=0x80|((v>>12)&63);out[p++]=0x80|((v>>6)&63);out[p++]=0x80|(v&63);}}return out;}\nfunction digest(input){const a=utf8(input),n=a.length,full=Math.ceil((n+9)/64)*64,data=new Uint8Array(full);data.set(a);data[n]=128;const bits=n*8,hi=Math.floor(bits/4294967296),lo=bits>>>0;for(let i=0;i<4;i++){data[full-8+i]=(hi>>>(24-8*i))&255;data[full-4+i]=(lo>>>(24-8*i))&255;}const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],W=new Uint32Array(64),R=(v,k)=>(v>>>k)|(v<<(32-k));for(let o=0;o<full;o+=64){for(let i=0;i<16;i++){const p=o+i*4;W[i]=(data[p]<<24)|(data[p+1]<<16)|(data[p+2]<<8)|data[p+3];}for(let i=16;i<64;i++){const x=W[i-15],y=W[i-2];W[i]=(W[i-16]+(R(x,7)^R(x,18)^(x>>>3))+W[i-7]+(R(y,17)^R(y,19)^(y>>>10)))>>>0;}let[a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const t1=(h+(R(e,6)^R(e,11)^R(e,25))+((e&f)^(~e&g))+K[i]+W[i])>>>0,t2=((R(a,2)^R(a,13)^R(a,22))+((a&b)^(a&c)^(b&c)))>>>0;h=g;g=f;f=e;e=(d+t1)>>>0;d=c;c=b;b=a;a=(t1+t2)>>>0;}for(const[i,v]of[a,b,c,d,e,f,g,h].entries())H[i]=(H[i]+v)>>>0;}return H.map(x=>x.toString(16).padStart(8,\"0\")).join(\"\");}\nfunction identity(s){const b=utf8(s);return{bytes:b.length,sha256:digest(b)};}return{identity,digest,utf8};")(),rows=[],seen=new Map(),checks=[],cases=[],captures=[];
function need(v,label){checks.push({label,passed:!!v});if(!v){const e=Error("Tensor188 SOURCE control: "+label);e.complete_partial_checks=checks;e.complete_partial_cases=cases;e.complete_partial_captures=captures;throw e;}}
async function get(p){need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha),"complete source pin");let raw=seen.get(p.blob_sha);if(raw===undefined){raw=await readSource(p);seen.set(p.blob_sha,raw);}need(typeof raw==="string","entire SOURCE text");const i=U.identity(raw);need(i.bytes===p.bytes&&i.sha256===p.sha256,"entire SOURCE bytes/SHA "+p.blob_sha);rows.push(p);return raw;}
need(input.scope==="SOURCE_AND_EXPLICIT_NON_NATIVE_ONLY"&&input.actual_payload_reads===0&&input.actual_GO_or_START_created===false,"explicit SOURCE-only control scope");
const originals=input.complete_original_sources,programs=input.complete_wrapper_programs,raw={};
for(const[role,p]of Object.entries({...originals,...programs}))raw[role]=await get(p);
const UTF8=new Function(raw.utf8+";return createStrictUtf8();")(),Git=new Function(raw.git_identity+";return createReceiptGitBlobIdentity;")()(UTF8),J=new Function(raw.lossless_json)();
for(const p of rows)need(Git.gitBlob(UTF8.encode(seen.get(p.blob_sha)))===p.blob_sha,"full Git source identity "+p.blob_sha);
const id=s=>({blob_sha:Git.gitBlob(UTF8.encode(s)),...U.identity(s)}),parse=s=>J(s).value,profile=parse(raw.profile),plan=parse(raw.original_plan),C=new Function(raw.capture_codec+";return createDptrMetadataCaptureCodec;")()(U,J);
const S=new Function(raw.original_storage+";return createTensor3908IndependentMemberStorage;")()(U,UTF8,s=>Git.gitBlob(UTF8.encode(s)),J,C),Capture=new Function(raw.Root_capture+";return createFixed1071RootErrorAwareCapture;")(),Phase=new Function(raw.phase+";return createTensor3908RootPhaseCapture;")(),Bindings=new Function(raw.bindings+";return createTensor3908RootPhaseBindings;")();
const parentRaw={checkpoint:await get(input.member0.checkpoint),member_index:await get(input.member0.member_index),post_ref_proof:await get(input.member0.post_ref_proof)},goRaw=await get(input.root_GO);
const bound=Bindings({S,J},profile,plan),parent=bound.bindParent(1,profile.first_parent,parentRaw);
need(parent.parent_gate==="PASS_COMPLETE_PUBLISHED_PREVIOUS_CHECKPOINT"&&parent.complete_parent.cumulative_members===1,"real member0 full checkpoint/index/post-ref gate");
function refuse(label,fn){let returned=false,error;try{fn();returned=true;}catch(e){error=e;}need(!returned,label+" refused");cases.push({name:label,NON_NATIVE:true,refused:true});return error;}
refuse("skip member1 using member0 checkpoint",()=>bound.bindParent(2,profile.first_parent,parentRaw));
refuse("missing post-publication commit",()=>bound.bindParent(1,{...profile.first_parent,publication:null},parentRaw));
for(const[name,mutate]of [["old UNKNOWN changed",x=>x.original_execution_status="PASS"],["checkpoint not durable",x=>x.all_new_batch_outputs_durably_published=false],["wrong cumulative bytes",x=>x.cumulative_expanded_bytes++]]){
 const cp=parse(parentRaw.checkpoint);mutate(cp);const changed=S.render(cp);refuse(name,()=>bound.bindParent(1,{...profile.first_parent,checkpoint:id(changed)},{...parentRaw,checkpoint:changed}));
}
{
 const proof=parse(parentRaw.post_ref_proof),entry=proof.complete_original_selected_official_tool_events[2].event,body=parse(entry.complete_response.structuredContent.content);body.object.sha="f".repeat(40);const changedBody=JSON.stringify(body);entry.complete_response.structuredContent.content=changedBody;entry.complete_response.structuredContent.structuredContent.content=changedBody;
 const changed=S.render(proof);refuse("wrong complete post-ref target",()=>bound.bindParent(1,{...profile.first_parent,post_ref_proof:id(changed)},{...parentRaw,post_ref_proof:changed}));
}
let fixtureOrdinal=0;
function fixture(options={}){
 const index=fixtureOrdinal++,map=new Map(),toolCalls=[],original=new Map(),binding={scope_id:"NON_NATIVE_ROOT_PHASE_"+index,member_ordinal:1,wrapper_source_publication:"a".repeat(40),authorization:"ROOT_REVIEWED_TENSOR188_TWO_PHASE_WRAPPER_V1"};
 const tools={mcp__codex_apps__github_fetch_blob:async a=>{toolCalls.push({kind:"GET",args:a});if(options.tool) return await options.tool(a);return{isError:false,structuredContent:{content:"NON_NATIVE"}};},mcp__codex_apps__github_create_blob:async a=>{toolCalls.push({kind:"CREATE",args:a});if(options.create)return await options.create(a);return{isError:false,structuredContent:{sha:"b".repeat(40)}};}};
 const state={get:k=>options.stateGet?options.stateGet(k,map):map.get(k),set:(k,v)=>{if(options.stateSet)return options.stateSet(k,v,map);map.set(k,v);}};
 const engine=Phase({U,Git,C:options.C??C,Capture}, {tools,state},binding);
 const batch={async runRead(req,cb){try{const v=await options.operation(engine.environment,req);original.set("return",{present:true,value:v});cb({schema:"NON_NATIVE_ORIGINAL_CAPTURE",original_fallback_ordinals:[]});return v;}catch(e){original.set("throw",{present:true,value:e});cb({schema:"NON_NATIVE_ORIGINAL_CAPTURE",original_fallback_ordinals:[]});throw e;}},
 async runPublish(req,reader,cb){return this.runRead(req,cb);},readCapture:()=>({schema:"NON_NATIVE_ORIGINAL_CAPTURE",original_fallback_ordinals:[]}),publicationCapture:()=>({schema:"NON_NATIVE_ORIGINAL_CAPTURE",original_fallback_ordinals:[]}),
 originalReadReturn:()=>original.get("return")??{present:false},originalPublicationReturn:()=>original.get("return")??{present:false},originalReadThrow:()=>original.get("throw")??{present:false},originalPublicationThrow:()=>original.get("throw")??{present:false},readCapturedOriginalValue:()=>({present:false}),publicationCapturedOriginalValue:()=>({present:false})};
 engine.attach(batch);return{engine,toolCalls,map,binding};
}
async function invokeCase(name,f){
 let returned=false,thrown=false,result,error;try{result=await f.engine.invoke("A",{NON_NATIVE:true});returned=true;}catch(e){thrown=true;error=e;}
 const local=f.engine.getLastInvocationCapture("A");need(local!==null,name+" complete local primary capture");
 if(local.complete_portable_snapshot)captures.push({name,complete_snapshot:local.complete_portable_snapshot});
 const row={name,NON_NATIVE:true,returned,thrown,operation_called:local.operation_called,primary_return_present:local.complete_primary_return.present,primary_throw_present:local.complete_primary_throw.present,capture_refused:local.complete_capture_throw.present,renderer_throw:local.complete_renderer_throw.present,events:local.events.length,tool_calls:f.toolCalls.length,old_execution_status:"UNKNOWN"};cases.push(row);return{local,result,error,row};
}

for(const[name,value]of [["null",null],["undefined",undefined],["false",false],["zero",0],["string","NON_NATIVE"]]){
 const r=await invokeCase("primary return "+name,fixture({operation:async()=>value}));need(r.row.returned&&Object.is(r.result,value)&&r.local.complete_primary_return.present&&Object.is(r.local.complete_primary_return.value,value),"complete exact returned "+name);
 const f=fixture({operation:async()=>{throw value;}}),t=await invokeCase("primary throw "+name,f);need(t.row.thrown&&Object.is(t.error,value)&&t.local.complete_primary_throw.present&&Object.is(t.local.complete_primary_throw.value,value),"complete exact thrown "+name);
}
{
 const bin=new Uint8Array([0,1,2,255]),shared={binary:bin},value={negative_zero:-0,nan:NaN,float:0.125,big:9007199254740993n,binary:bin,left:shared,right:shared};
 const f=fixture({operation:async()=>value}),r=await invokeCase("typed values and shared references",f),restored=f.engine.getPortablePacket("A").complete_original_primary_return.value;
 need(Object.is(restored.negative_zero,-0)&&Number.isNaN(restored.nan)&&restored.float===0.125&&restored.big===9007199254740993n,"all typed numeric values preserved");
 need(restored.left===restored.right&&restored.binary===restored.left.binary&&restored.binary[3]===255,"binary identity and shared references restored");
}
{
 const cause=new Error("NON_NATIVE cause"),e=new TypeError("NON_NATIVE primary",{cause});Object.defineProperty(e,"extra",{value:17,enumerable:false});
 const r=await invokeCase("real TypeError with cause and nonenumerable data",fixture({operation:async()=>{throw e;}}));
 need(r.row.thrown&&r.error===e&&r.local.complete_primary_throw.value===e&&!r.row.capture_refused,"exact real Error survives typed capture");
 const reads=r.local.complete_portable_snapshot.complete_Root_intrinsic_stack_reads;need(reads.length===2&&reads.every(x=>x.attempted===true),"each distinct intrinsic Error stack read exactly once");
}
{
 let count=0;const e=new Error("NON_NATIVE custom");Object.defineProperty(e,"stack",{get(){count++;return"must not read";},configurable:true});
 const r=await invokeCase("custom Error stack rejected before getter",fixture({operation:async()=>{throw e;}}));
 need(count===0&&r.row.capture_refused&&r.local.complete_primary_throw.value===e,"custom stack getter zero and primary retained");
}
{
 let count=0;const value={};Object.defineProperty(value,"secret",{get(){count++;return 1;},enumerable:true});
 const r=await invokeCase("custom object getter rejected",fixture({operation:async()=>value}));
 need(count===0&&r.row.capture_refused&&r.local.complete_primary_return.value===value,"plain custom getter zero and original return retained");
}
{
 const value=new Date(0),r=await invokeCase("Date explicitly rejected",fixture({operation:async()=>value}));
 need(r.row.capture_refused&&r.local.complete_primary_return.value===value,"Date never accepted as plain JSON");
}
{
 let count=0;const value=new Uint8Array([7]);Object.defineProperty(value,"slice",{get(){count++;return Uint8Array.prototype.slice;},configurable:true});
 const r=await invokeCase("custom binary slice getter refused",fixture({operation:async()=>value}));
 need(count===0&&r.row.capture_refused&&r.local.complete_primary_return.value===value,"binary accessor refused before unchanged capture slice");
}
for(const[name,value]of [["null",null],["undefined",undefined],["real Error",new Error("NON_NATIVE GET")]]){
 const f=fixture({operation:async env=>env.tools.mcp__codex_apps__github_fetch_blob({blob_sha:"c".repeat(40)}),tool:async()=>{throw value;}}),r=await invokeCase("legacy tool boundary "+name,f),event=r.local.events.find(x=>x.kind==="tool.GET");
 need(event.thrown&&Object.is(event.complete_original_throw,value),"exact original "+name+" retained before old layer");
 if(name==="real Error")need(event.delivery_changed&&event.complete_legacy_delivery.not_the_original_value===true&&event.complete_legacy_delivery.event_ordinal===event.ordinal,"real Error maps to separate data-only legacy delivery");
 else need(event.delivery_changed===false&&Object.is(event.complete_legacy_delivery,value),"null/undefined stays exact through already null-safe original IO");
 need(f.toolCalls.length===1&&r.row.thrown,"one fake GET and no retry for "+name);
}
{
 let count=0;const e=new Error("NON_NATIVE tool accessor");Object.defineProperty(e,"stack",{get(){count++;return"no";},configurable:true});
 const r=await invokeCase("tool custom getter zero",fixture({operation:async env=>env.tools.mcp__codex_apps__github_fetch_blob({blob_sha:"c".repeat(40)}),tool:async()=>{throw e;}}));
 need(count===0&&r.row.capture_refused&&r.local.events.find(x=>x.kind==="tool.GET").complete_original_throw===e,"legacy guard plus Root typed refusal never invokes custom getter");
}
{
 const original={isError:true,complete_original_failure:{message:"NON_NATIVE full failure",details:["all","bytes"]}},r=await invokeCase("complete tool error response preserved",fixture({operation:async env=>env.tools.mcp__codex_apps__github_fetch_blob({blob_sha:"c".repeat(40)}),tool:async()=>original}));
 const event=r.local.events.find(x=>x.kind==="tool.GET");need(event.returned&&event.complete_original_return===original&&event.delivery_changed===false&&r.result===original,"complete isError response is not summarized or called a thrown value");
}
{
 const primary={complete:"NON_NATIVE primary remains"},failure=new Error("NON_NATIVE state failure"),f=fixture({operation:async()=>primary,stateSet:(k,v,map)=>{if(k.endsWith(":outcome"))throw failure;map.set(k,v);}}),r=await invokeCase("state failure after original return",f);
 need(r.row.thrown&&r.local.complete_primary_return.value===primary&&r.local.events.some(x=>x.kind==="state.set"&&x.complete_original_throw===failure),"state secondary does not overwrite primary");
 const calls=f.toolCalls.length;let duplicate=false;try{await f.engine.invoke("B",{});}catch{duplicate=true;}need(duplicate&&f.toolCalls.length===calls,"no next phase after state failure");
}
{
 const primary={complete:"NON_NATIVE return before renderer"},failure=new Error("NON_NATIVE renderer"),f=fixture({operation:async()=>primary,C:{...C,render(){throw failure;}}}),r=await invokeCase("renderer failure after complete primary and snapshot",f);
 need(r.error===failure&&r.local.complete_primary_return.value===primary&&r.local.complete_portable_snapshot!==null&&r.local.complete_renderer_throw.value===failure,"renderer failure preserves complete primary and portable snapshot");
}
{
 let calls=0;const f=fixture({operation:async()=>{calls++;return 1;}});await invokeCase("same-scope first invocation",f);let rejected=false;try{await f.engine.invoke("A",{});}catch{rejected=true;}need(rejected&&calls===1,"same retained scope invokes original only once");
 const blocked=fixture({operation:async()=>{calls++;return 2;},stateGet:()=>({status:"OLD_ISSUED"})}),r=await invokeCase("existing persistent phase claim refused",blocked);need(!r.row.operation_called&&calls===1,"persistent issued scope stops before original");
}

{
 const IO=new Function(raw.original_IO+";return createTensor3908IndependentBatchGithubIO;")(),notFound={isError:true,content:[{type:"text",text:"404 Not Found NON_NATIVE"}],structuredContent:{error_code:"NOT_FOUND",error_data:{status:404}}},unknown={isError:true,content:[{type:"text",text:"NON_NATIVE CREATE transport outcome unknown"}]};
 let audit=null;
 const f=fixture({operation:async env=>{const io=IO(U,s=>Git.gitBlob(UTF8.encode(s)),J,C,env.tools,env.state,"tensor3908-independent188:NON_NATIVE_UNKNOWN");const text=JSON.stringify({schema:S.schemas.PART,NON_NATIVE:true,complete_text:"zero real member bytes"});try{return await io.publish("NON_NATIVE",text,id(text));}finally{audit=io.audit();}},tool:async()=>notFound,create:async()=>unknown});
 const r=await invokeCase("actual original IO unknown CREATE with fake tools",f);
 need(r.row.thrown&&audit?.quarantined===true&&audit.unknown_creates.length===1,"original IO unknown CREATE retained and quarantined");
 need(f.toolCalls.filter(x=>x.kind==="CREATE").length===1&&f.toolCalls.filter(x=>x.kind==="GET").length===2,"original IO exactly one CREATE and one post-unknown read-only probe");
 need(r.local.events.some(x=>x.kind==="tool.CREATE"&&x.complete_original_return===unknown),"entire original unknown tool return retained");
}
const sourceInput=parse(raw.source_input),fakePublication="a".repeat(40),SourcePrepare=new Function(raw.prepare+";return prepareTensor3908RootTwoPhaseWrapper;")(),payload=new Set(plan.complete_saved_ZIP_parts.map(x=>x.canonical_base64.blob_sha));
const prepared=await SourcePrepare({...sourceInput,wrapper_source_publication:fakePublication},async p=>{need(!payload.has(p.blob_sha),"SOURCE preparation excludes every actual payload");return await get(p);});
need(prepared.source.actual_payload_reads===0&&prepared.source.actual_member_decodes===0&&prepared.source.actual_tools_called===0,"real complete preparation remains SOURCE-only");
const fakeReads=[],fakeState=new Map(),fakeRaw=new Map([[profile.root_GO.blob_sha,goRaw],[profile.first_parent.checkpoint.blob_sha,parentRaw.checkpoint],[profile.first_parent.member_index.blob_sha,parentRaw.member_index]]);
const deliberate=new Error("NON_NATIVE STOP BEFORE FIRST ZIP BODY; no decoder invoked");
const environment={tools:{mcp__codex_apps__github_fetch_blob:async args=>{fakeReads.push(args);if(payload.has(args.blob_sha))throw deliberate;const text=fakeRaw.get(args.blob_sha);need(typeof text==="string","fake GET only prior published metadata or constructed START");return{isError:false,structuredContent:{content:text}};},mcp__codex_apps__github_create_blob:async()=>{throw Error("NON_NATIVE unexpected CREATE");}},state:{get:k=>fakeState.get(k),set:(k,v)=>{fakeState.set(k,v);}}};
const member=prepared.open(1,profile.first_parent,parentRaw,goRaw,environment,{wrapper_source_publication:fakePublication,authorization:"ROOT_REVIEWED_TENSOR188_TWO_PHASE_WRAPPER_V1"});
need(member.read_template.intent===null&&member.read_template.publication_START===null&&member.read_template.next_checkpoint===null,"future intent, publication START, checkpoint remain null before actual data");
need(member.read_template.complete_read_START.value.member_ordinal===1&&S.eq(member.read_template.request.prior_checkpoint,profile.first_parent.checkpoint),"exact member1 START derives from real committed member0");
refuse("second retained member1 batch object",()=>prepared.open(1,profile.first_parent,parentRaw,goRaw,environment,{wrapper_source_publication:fakePublication,authorization:"ROOT_REVIEWED_TENSOR188_TWO_PHASE_WRAPPER_V1"}));
const start=member.read_template.complete_read_START;
fakeRaw.set(start.pin.blob_sha,start.raw);
member.bindRead(start.raw,start.pin,"b".repeat(40));
let originalPhaseRefused=false;try{await member.runRead();}catch{originalPhaseRefused=true;}
const live=member.getLastInvocationCapture("A");
need(originalPhaseRefused&&fakeReads.length===5&&fakeReads.filter(x=>payload.has(x.blob_sha)).length===1,"real receiver admits GO/START/parent/index then first fake payload GET stops before bytes/codec");
need(live.events.find(x=>x.kind==="tool.GET"&&x.complete_original_arguments.blob_sha===plan.complete_saved_ZIP_parts[0].canonical_base64.blob_sha).complete_original_throw===deliberate,"real receiver wrapper retains exact first fake payload throw");
need(live.complete_inner_capture!==null&&live.complete_primary_throw.present&&live.complete_original_packet.complete_inner_snapshot_count===1&&live.complete_original_packet.cumulative_state_history_copies===0,"one full original inner final capture, no cumulative history snapshots");
captures.push({name:"actual original receiver stopped before payload bytes",complete_snapshot:live.complete_portable_snapshot});
refuse("no prospective checkpoint from failed A",()=>member.prospectiveCheckpoint());
let duplicate=false;try{await member.runRead();}catch{duplicate=true;}need(duplicate&&fakeReads.length===5,"real runRead never repeated after first failure");
refuse("factor cannot fetch missing eight payload strings",()=>member.factorCapture("A","NON_NATIVE-capturetext-v1"));
let evidenceCalls=0;const unknown={isError:true,complete_original_error:"NON_NATIVE storage unknown"},savedPrimary=live.complete_primary_throw.value;
const response=await member.captureEvidenceIO("CREATE",{NON_NATIVE:true},async()=>{evidenceCalls++;return unknown;});
need(response===unknown&&member.getEvidenceCapture().blocked&&member.getEvidenceCapture().complete_original_events[0].complete_original_return===unknown,"unknown evidence CREATE preserved before stop");
let retry=false;try{await member.captureEvidenceIO("CREATE",{},async()=>{evidenceCalls++;});}catch{retry=true;}
need(retry&&evidenceCalls===1&&member.getLastInvocationCapture("A").complete_primary_throw.value===savedPrimary,"no storage retry or primary overwrite");
const evidence=member.renderEvidenceCapture();need(typeof evidence.raw==="string"&&evidence.pin.bytes>0,"complete evidence failure can still be rendered once after stop");
const projection={schema:"heptatorch.public.tensor3908.Root-two-phase-source-controls-projection.v1",status:"PASS_SOURCE_AND_EXPLICIT_NON_NATIVE_ONLY",complete_checks:checks,complete_cases:cases,complete_member1_SOURCE_START:start,complete_original_preparation_counts:{read_rows:prepared.source.complete_original_SOURCE_preparation.complete_source_read_count,unique:prepared.source.complete_original_SOURCE_preparation.unique_source_reads,checks:prepared.source.complete_original_SOURCE_preparation.complete_original_SOURCE_checks.length},fake_metadata_reads:fakeReads.length,fake_payload_requests_without_bytes:1,actual_payload_reads:0,actual_member_decodes:0,actual_GO_or_START_created:false,actual_tools_called:0,ref_writes:0,old_g16_244_status:"UNKNOWN"};
const complete={schema:"heptatorch.public.tensor3908.Root-two-phase-source-controls.v1",status:projection.status,projection,complete_typed_NON_NATIVE_captures:captures,complete_evidence_failure_capture:evidence,complete_source_read_rows:rows,complete_original_SOURCE_preparation:prepared.source};
return{projection,complete,projection_raw:JSON.stringify(projection,null,2)+"\n",complete_raw:JSON.stringify(complete,null,2)+"\n"};
}
