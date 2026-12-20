async function reviewTensor3908IndependentBatchControls(completeSources,onFailure){
"use strict";
const checks=[],cases=[];let actualTools=0,actualPayloadReads=0,actualDecoders=0;
function need(v,s){if(!v)throw Error("NON_NATIVE Tensor188 control: "+s);checks.push({label:s,pass:true});}
function FixtureError(message){const value=new Error(message);Object.setPrototypeOf(value,FixtureError.prototype);value.name="Error";Object.defineProperty(value,"stack",{value:"NON_NATIVE_SYNTHETIC_ERROR_STACK\n"+message,writable:true,enumerable:false,configurable:true});return value;}
FixtureError.prototype=Object.create(Error.prototype,{constructor:{value:FixtureError,writable:true,configurable:true}});
function compile(raw,name){return new Function("Error",raw+";return "+name+";")(FixtureError);}
try{
const U=new Function(completeSources.identity)(),UTF8=new Function(completeSources.utf8+";return createStrictUtf8();")(),J=new Function(completeSources.lossless_json)(),G=new Function(completeSources.git_identity+";return createReceiptGitBlobIdentity;")()(UTF8),git=raw=>G.gitBlob(UTF8.encode(raw));
const pin=raw=>({blob_sha:git(raw),...U.identity(raw)}),C=compile(completeSources.capture_codec,"createDptrMetadataCaptureCodec")(U,J),Capture=compile(completeSources.capture,"createTensor3908IndependentBatchCapture"),S=compile(completeSources.storage,"createTensor3908IndependentMemberStorage")(U,UTF8,git,J,C),IO=compile(completeSources.durable_io,"createTensor3908IndependentBatchGithubIO"),Core=compile(completeSources.receive_one,"createTensor3908IndependentSaved188Batch");
const codec=new Function(completeSources.raw_codec+";return createReceiptZipCodec();")(),eq=S.eq;
const fixedPlanPin={blob_sha:"6f2ac9d3ffe667aba67c4eaf0a1c56048174d2bd",bytes:745409,sha256:"fbe4117fffd45b6f066ee1c1c4839a9f4db421f4fbfbaf481698e12c1b329a9d"};
const syntheticPublication=git("NON_NATIVE_NO_SUCH_PUBLICATION_FIXTURE"),syntheticManifest=pin("NON_NATIVE_SOURCE_MANIFEST_FIXTURE");
const clone=v=>C.unpack(C.pack(v));
const cap=()=>Capture(C,U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096});
function errorRecord(e){return{type:e===null?"null":typeof e,name:e?.name??null,message:e?.message??null,stack:e?.stack??null};}
async function rejects(label,fn){let caught=false,value;try{await fn();}catch(e){caught=true;value=e;}need(caught,label+" rejects");const wanted={"wrong raw hash":"whole decoded binary identity","wrong interval offset":"all original fields and exact entire container representation","noncanonical Base64":"complete base64 EOF and zero unused pad bits","old guard provenance":"new provenance, schema and untouched canonical text","old START identity":"new provenance, schema and untouched canonical text","receipt CRC":"every original member receipt field","receipt EOF":"whole original compressed identity/DEFLATE/CRC/EOF boundary","receipt bytes flag":"whole original compressed identity/DEFLATE/CRC/EOF boundary","receipt missing method":"every original member receipt field","intent premature completion":"entire prepared intent and original scope","intent absent complete input read":"complete read-only successful per-member IO journal","intent wrong GO read":"complete read journal begins with authorized GO/START","member16MiB maximum":"exact bounded member metadata","rawpart675000 maximum":"original interval, size and EOF unchanged","cumulative state arrays forbidden":"compact state cannot embed cumulative member, part or IO arrays","async final capture callback":"external capture callback must be synchronous","unportable return retains local raw fallback":"only complete plain values and explicit binary/scalar mappings","old IO namespace":"explicit synchronous durable-capture namespace","old claim prefix":"one explicit new independent batch guard; no old guard reuse","old bare member receipt cannot be created":"only new provenance containers/index/intent/checkpoint within1MiB; never old raw or member receipt","one publication attempt per retained batch":"one publication attempt per new loader instance","next member requires published complete checkpoint":"whole requested blob body unavailable","old GO before tool dispatch":"old one-attempt authorization never reused","old START before tool dispatch":"old one-attempt authorization never reused","wrong member before tool dispatch":"one exact member and new identifiers","old scope resume before tool dispatch":"start a new independent population at zero","no source publication actual read":"actual new source publication required"};need(value instanceof FixtureError&&typeof wanted[label]==="string"&&value.message.endsWith(wanted[label]),label+" exact original refusal predicate");cases.push({name:label,mode:"NON_NATIVE_REFUSAL",complete_error:errorRecord(value)});return value;}
function provenance(name="storage"){
 return{schema:"heptatorch.public.tensor3908.independent-saved188-provenance.v1",scope_id:"NON_NATIVE_"+name,batch_id:"NON_NATIVE_member0",member_ordinal:0,root_GO:pin("NON_NATIVE_GO_"+name),batch_START:pin("NON_NATIVE_START_"+name),source_manifest:syntheticManifest,complete_original_plan:fixedPlanPin,new_source_publication:syntheticPublication,original_execution_id:"tensor3908-saved188-root-once-01",original_execution_status:"UNKNOWN",original_scope_reclassified:false,original_ZIP:{bytes:4757234,sha256:"4ccce90ed48f5520421e80c3e20c99c03337863e3950ee0b83f2c7151f3d2fe7"},independent_saved_ZIP_read:true,old_guard_reused:false,nested_archives_decoded:false,archived_code_executed:false,prior_checkpoint:null,prior_publication:null};
}
function member(bytes,name="NON_NATIVE_fixture.bin",ordinal=0){
 const parts=Array.from({length:Math.max(1,Math.ceil(bytes.length/675000))},(_,index)=>{const start=index*675000,end=Math.min(start+675000,bytes.length);return{index,start,end,raw_identity:U.identity(bytes.subarray(start,end)),canonical_base64_bytes:4*Math.ceil((end-start)/3)};});
 return{ordinal,name,name_hex:Array.from(UTF8.encode(name),b=>b.toString(16).padStart(2,"0")).join(""),expected_identity:U.identity(bytes),complete_producer_ZIP_metadata:{compressed:3,crc32:codec.crc32(bytes)},complete_original_inventory_row:null,complete_selected_original_row:null,storage_parts:parts,role:"opaque-control-file"};
}
function receipt(m){return{ordinal:m.ordinal,name:m.name,name_hex:m.name_hex,directory:false,method:8,flags:8,compressed:U.identity(new Uint8Array([3,1,4])),expanded:m.expected_identity,crc32:m.complete_producer_ZIP_metadata.crc32,whole_raw_DEFLATE_consumed_bits:24,whole_raw_DEFLATE_consumed_bytes:3,complete_original_bytes_preserved:true,archived_code_executed:false};}
function readJournal(p){
 return{complete_IO:Array.from({length:p.member_ordinal===0?10:12},(_,i)=>{const expected=i===0?p.root_GO:i===1?p.batch_START:pin("NON_NATIVE_SAVED_INPUT_"+i);return{ordinal:i,operation:"GET_GIT_BLOB",label:i===0?"new-Root-GO":i===1?"new-read-START":"NON_NATIVE_INPUT_"+i,blob_sha:expected.blob_sha,status:"WHOLE_VERIFIED",expected};}),unknown_creates:[],complete_state_failures:[],quarantined:false,full_failure_tool_responses_preserved:true,new_independent_batch_namespace:true,cumulative_IO_arrays_written_to_state:false,no_ref_operations:true};
}
function fixture(bytes,name="storage"){
 const p=provenance(name),m=member(bytes),parts=m.storage_parts.map(q=>S.makePart(p,m,q,bytes.subarray(q.start,q.end))),intent=S.makeIntent(p,m,receipt(m),parts,readJournal(p));
 return{p,m,parts,intent,bytes};
}
const small=[];
for(let n=0;n<4;n++){
 const bytes=Uint8Array.from({length:n},(_,i)=>i===0?0:i===1?255:128),f=fixture(bytes,"binary"+n),back=S.inspectPart(f.parts[0].raw,f.parts[0].pin,f.p,f.m,f.m.storage_parts[0]);
 need(eq(U.identity(back.bytes),U.identity(bytes))&&Array.from(back.bytes).every((v,i)=>v===bytes[i]),"known binary"+n+" complete bytes preserved");
 need(f.parts[0].pin.bytes<=1048576&&f.parts[0].value.canonical_base64===C.encodeBase64(bytes)&&f.parts[0].pin.blob_sha!==git(C.encodeBase64(bytes)),"binary"+n+" independent container never old canonical body");
 need(eq(S.inspectIntent(f.intent.raw,f.intent.pin,f.p,f.m),f.intent.value),"binary"+n+" full intent roundtrip");
 small.push(f);cases.push({name:"known_binary_"+n,mode:"NON_NATIVE_KNOWN_BYTES",complete_fixture_bytes:Array.from(bytes),complete_new_container:f.parts[0],complete_intent:f.intent});
}
const patterned=Uint8Array.from({length:675001},(_,i)=>i%251),split=fixture(patterned,"split");
need(split.parts.length===2&&split.parts[0].value.complete_raw_identity.bytes===675000&&split.parts[1].value.complete_raw_identity.bytes===1&&split.parts[0].value.canonical_base64.length===900000,"675001 known bytes form exact675000 plus1");
const joined=new Uint8Array(patterned.length);let offset=0;const verified=[];
for(let i=0;i<split.parts.length;i++){const b=S.inspectPart(split.parts[i].raw,split.parts[i].pin,split.p,split.m,split.m.storage_parts[i]);joined.set(b.bytes,b.start);offset=b.end;const v={...b,complete_container_remote_readback:true};delete v.bytes;verified.push(v);}
need(offset===patterned.length&&eq(U.identity(joined),U.identity(patterned))&&codec.crc32(joined)===split.m.complete_producer_ZIP_metadata.crc32,"contiguous whole known member SHA CRC EOF");
const index=S.makeIndex(split.p,split.intent.pin,split.intent.value,split.m,pin("NON_NATIVE_PUBLICATION_START"),verified,U.identity(joined),codec.crc32(joined));
need(eq(S.inspectIndex(index.raw,index.pin,split.m,split.p),index.value),"complete new index every field roundtrip");
const checkpoint=S.makeCheckpoint(index.raw,index.pin,{...index.pin,complete_remote_readback_verified:true},null,{complete_original_members:[split.m]});
need(checkpoint.value.cumulative_members===1&&checkpoint.value.cumulative_expanded_bytes===675001&&checkpoint.value.original_execution_status==="UNKNOWN","new checkpoint is independent original remains unknown");
cases.push({name:"675001_pattern_i_mod251",mode:"NON_NATIVE_KNOWN_BYTE_GENERATOR",fixture_length:675001,generator:"byte[i]=i%251",complete_input_identity:U.identity(patterned),complete_container_pins:split.parts.map(x=>x.pin),complete_index:index,complete_checkpoint:checkpoint});
for(const[title,mutate]of [
 ["wrong raw hash",v=>{v.complete_raw_identity.sha256="0".repeat(64);}],
 ["wrong interval offset",v=>{v.complete_original_interval.start=1;}],
 ["noncanonical Base64",v=>{v.canonical_base64="AB==";}],
 ["old guard provenance",v=>{v.independent_provenance.old_guard_reused=true;}],
 ["old START identity",v=>{v.independent_provenance.batch_START.blob_sha="f08393a825a495ce276544060e19c25d00df2e0b";}]
]){
 const v=clone(small[1].parts[0].value);mutate(v);const raw=S.render(v);await rejects(title,()=>S.inspectPart(raw,pin(raw),small[1].p,small[1].m,small[1].m.storage_parts[0]));
}
for(const[title,mutate]of [
 ["receipt CRC",v=>{v.complete_newly_observed_ZIP_receipt.crc32++;}],
 ["receipt EOF",v=>{v.complete_newly_observed_ZIP_receipt.whole_raw_DEFLATE_consumed_bits=16;}],
 ["receipt bytes flag",v=>{v.complete_newly_observed_ZIP_receipt.complete_original_bytes_preserved=false;}],
 ["receipt missing method",v=>{delete v.complete_newly_observed_ZIP_receipt.method;}],
 ["intent premature completion",v=>{v.all_member_receipts_complete=true;}],
 ["intent absent complete input read",v=>{v.complete_read_journal.complete_IO.pop();}],
 ["intent wrong GO read",v=>{v.complete_read_journal.complete_IO[0].expected=pin("NON_NATIVE_DIFFERENT_GO");}]
]){
 const v=clone(small[2].intent.value);mutate(v);const raw=S.render(v);await rejects(title,()=>S.inspectIntent(raw,pin(raw),small[2].p,small[2].m));
}
await rejects("member16MiB maximum",()=>{const m=clone(small[0].m);m.expected_identity.bytes=16777217;return S.makePart(small[0].p,m,m.storage_parts[0],new Uint8Array(0));});
await rejects("rawpart675000 maximum",()=>{const m=clone(split.m);m.storage_parts[0].end=675001;return S.makePart(split.p,m,m.storage_parts[0],patterned);});
for(const original of [null,undefined]){
 const c=cap(),secondary=new FixtureError("NON_NATIVE_SECONDARY_CAPTURE");let thrown,present=false;
 try{await c.run(async()=>{await c.tool("NON_NATIVE",{},async()=>{throw original;});},()=>{throw secondary;});}catch(e){present=true;thrown=e;}
 const snap=c.snapshot();need(present&&Object.is(thrown,original)&&c.originalThrown().present&&Object.is(c.originalThrown().value,original),"exact primitive primary survives secondary "+String(original));
 need(snap.complete_secondary_errors.length===1&&snap.complete_events.some(r=>r.kind==="tool.NON_NATIVE.throw")&&snap.complete_events.some(r=>r.kind==="operation.original_throw"),"full primary and secondary separate "+String(original));
 const event=snap.complete_events.find(r=>r.kind==="tool.NON_NATIVE.throw");need(Object.is(c.unpackRecord(event.ordinal).original_thrown_value,original),"primitive type reversible "+String(original));cases.push({name:"primary_"+String(original)+"_secondary",mode:"NON_NATIVE_CAPTURE",complete_capture:snap});
}
const c=cap(),root={raw:new Uint8Array([0,255,127]),big:18446744073709551615n,negative_zero:-0,finite_fraction:0.5,Infinity:Infinity,NaN:NaN,unsafe_Number_bits:9007199254740992,exact_original_integer_token:"1797685553986579978"};root.cycle=root;
c.required("known-values",root);const restored=c.unpackRecord(0);need(restored.cycle===restored&&restored.big===root.big&&Object.is(restored.negative_zero,-0)&&Object.is(restored.NaN,NaN)&&restored.exact_original_integer_token===root.exact_original_integer_token&&restored.raw.join(",")==="0,255,127","full bytes bigints scalar bits exact lexemes and cycles");
const cp=c.snapshot();cp.complete_events[0].kind="external-mutation";need(c.snapshot().complete_events[0].kind==="known-values","external snapshot cannot mutate internal capture");
await rejects("cumulative state arrays forbidden",()=>c.compactState("x",{completed:[1,2,3]}));
const asyncCapture=cap();await rejects("async final capture callback",()=>asyncCapture.run(async()=>({NON_NATIVE_return:1}),()=>Promise.resolve("NON_NATIVE")));
need(asyncCapture.originalReturned().present&&asyncCapture.snapshot().terminal.status==="EXTERNAL_CAPTURE_THROW_AFTER_ORIGINAL_RETURN","async callback refusal preserves original return");
const unportable=cap(),functionValue=function NON_NATIVE_original_function(){return 1;};
await rejects("unportable return retains local raw fallback",()=>unportable.run(async()=>functionValue));
need(unportable.originalReturned().present&&unportable.originalReturned().value===functionValue&&unportable.snapshot().original_fallback_ordinals.length===1&&unportable.originalValue(unportable.snapshot().original_fallback_ordinals[0]).value===functionValue,"failed portable encoding preserves exact original return locally");
const long="NON_NATIVE_STRING_".repeat(1024),sizes=[];
for(const count of [16,32]){const x=cap();for(let i=0;i<count;i++)x.required("append-only",{ordinal:i,complete_response:long});const s=x.snapshot();need(s.complete_string_vault.length===1&&s.complete_events.length===count,"linear append-only capture count"+count);sizes.push(JSON.stringify(s).length);}
need(sizes[1]<sizes[0]*2+1024,"capture memory grows linearly without cumulative snapshots");
cases.push({name:"linear_unique_string_capture",mode:"NON_NATIVE_MEMORY",events:[16,32],complete_snapshot_bytes:sizes,distinct_large_strings:1});

async function ioScenario(name,options={}){
 const record=cap(),history=[],stateRows=[],memory=new Map(),stateMemory=new Map(),f=small[3],body=f.parts[0];
 if(options.preexisting)memory.set(body.pin.blob_sha,body.raw);
 const notFound=()=>({isError:true,structuredContent:{error_code:"NOT_FOUND",error_data:{status:404}},content:[{type:"text",text:"NON_NATIVE_EXPLICIT404"}]});
 const rawTools={
  async mcp__codex_apps__github_fetch_blob(args){
   history.push({ordinal:history.length,kind:"GET",complete_request:clone(args)});
   if(Object.hasOwn(options,"throwRead"))throw options.throwRead;
   if(options.wrongBody)return{structuredContent:{content:"NON_NATIVE_WRONG_BODY"}};
   return memory.has(args.blob_sha)?{structuredContent:{content:memory.get(args.blob_sha)},content:[{type:"text",text:memory.get(args.blob_sha)}]}:notFound();
  },
  async mcp__codex_apps__github_create_blob(args){
   history.push({ordinal:history.length,kind:"CREATE",complete_request:clone(args)});
   const expected=pin(args.content);
   if(options.createSideEffect)memory.set(expected.blob_sha,args.content);
   if(Object.hasOwn(options,"throwCreate"))throw options.throwCreate;
   if(options.unknownResponse)return{isError:true,structuredContent:{error_code:"NON_NATIVE_UNKNOWN"},content:[{type:"text",text:"NON_NATIVE_COMPLETE_UNKNOWN_RESPONSE"}]};
   memory.set(expected.blob_sha,args.content);return{structuredContent:{sha:expected.blob_sha},content:[{type:"text",text:"NON_NATIVE_CREATED"}]};
  }
 };
 const tools=Object.fromEntries(Object.entries(rawTools).map(([key,fn])=>[key,args=>record.tool(key,args,fn)]));
 const state={
  get(key){record.required("state.get.arguments",{key});const value=stateMemory.get(key);record.required("state.get.return",value);return value;},
  set(key,value){
   record.required("state.set.arguments",{key,value});stateRows.push({key,array:Array.isArray(value),phase:value?.phase??null,status:value?.status??null});
   if((Object.hasOwn(options,"failStatePhase")&&options.failStatePhase===value?.phase)||options.failAllState){record.record("state.set.throw",{original_thrown_value:options.stateThrow});throw options.stateThrow;}
   stateMemory.set(key,clone(value));record.required("state.set.return",undefined);
  }
 };
 const io=IO(U,git,J,C,tools,state,"tensor3908-independent188:NON_NATIVE_"+name);
 let returned,thrown,hasThrow=false;try{returned=await record.run(()=>options.readOnly?io.read(body.pin,"NON_NATIVE_READ"):io.publish("NON_NATIVE_PART",body.raw,body.pin));}catch(e){hasThrow=true;thrown=e;}
 const snapshot=record.snapshot(),audit=io.audit();
 need(stateRows.filter(x=>/:IO:\d+$/.test(x.key)).every(x=>x.array===false),"each IO state is one row "+name);
 need(history.filter(x=>x.kind==="CREATE").length<=1,"never repeats a CREATE "+name);
 cases.push({name,mode:"NON_NATIVE_FAKE_GIT_IO",complete_tool_calls:history,complete_original_return:returned??null,original_return_present:returned!==undefined,original_throw_present:hasThrow,complete_error:hasThrow?errorRecord(thrown):null,complete_local_capture:snapshot,complete_IO_audit:audit,complete_state_update_shapes:stateRows});
 return{history,audit,snapshot,returned,thrown,hasThrow,record};
}
const created=await ioScenario("fresh_new_container");
need(!created.hasThrow&&created.returned.creation_status==="CREATED_AND_VERIFIED"&&created.history.map(x=>x.kind).join(",")==="GET,CREATE,GET","full known successful new container create/readback");
const reused=await ioScenario("reuse_verified_new_container",{preexisting:true});
need(!reused.hasThrow&&reused.history.length===1&&reused.returned.creation_status==="PREEXISTING_VERIFIED","only complete new-scope bytes can be reused");
for(const value of [null,undefined]){
 const name=String(value),a=await ioScenario("GET_"+name,{readOnly:true,throwRead:value});
 need(a.hasThrow&&a.history.length===1&&a.audit.complete_IO[0].complete_exception.complete_thrown_value.type===name,"GET original "+name+" preserved");
 need(a.snapshot.complete_events.some(r=>r.kind.endsWith(".throw")&&Object.is(a.record.unpackRecord(r.ordinal).original_thrown_value,value)),"GET captured original exact "+name);
 const b=await ioScenario("CREATE_"+name,{throwCreate:value});
 need(b.hasThrow&&b.history.map(x=>x.kind).join(",")==="GET,CREATE,GET"&&b.audit.quarantined&&b.audit.unknown_creates.length===1,"unknown CREATE "+name+" one read-only probe then stop");
 need(b.audit.unknown_creates[0].complete_exception.complete_thrown_value.type===name,"unknown CREATE original "+name+" typed");
 const d=await ioScenario("CREATE_"+name+"_state_secondary",{throwCreate:value,failStatePhase:"UNKNOWN_CREATE_OUTCOME",stateThrow:new FixtureError("NON_NATIVE_STATE_SECONDARY_"+name)});
 need(d.hasThrow&&d.history.map(x=>x.kind).join(",")==="GET,CREATE"&&d.audit.unknown_creates.length===1&&d.audit.complete_state_failures.length===1,"secondary durable state failure stops before optional probe "+name);
 need(d.snapshot.complete_events.some(r=>r.kind.endsWith(".throw")&&Object.is(d.record.unpackRecord(r.ordinal).original_thrown_value,value)),"secondary state cannot erase original tool throw "+name);
}
const recovered=await ioScenario("unknown_CREATE_found_during_readonly_probe",{unknownResponse:true,createSideEffect:true});
need(recovered.hasThrow&&recovered.history.map(x=>x.kind).join(",")==="GET,CREATE,GET"&&recovered.audit.quarantined&&recovered.audit.complete_IO.find(r=>r.operation==="CREATE_GIT_BLOB").readonly_recovery.whole_found===true,"unknown found whole object remains failed and quarantined");
const corrupt=await ioScenario("bad_complete_hash",{readOnly:true,wrongBody:true});need(corrupt.hasThrow&&corrupt.history.length===1,"bad whole response hash stops before publication");
for(const value of [null,undefined]){
 const stopped=await ioScenario("state_"+String(value)+"_before_any_tool",{failAllState:true,stateThrow:value});
 need(stopped.hasThrow&&stopped.history.length===0&&stopped.audit.complete_state_failures.length===1,"complete state primary retained before any IO "+String(value));
 need(stopped.audit.complete_state_failures[0].complete_original_exception.complete_thrown_value.type===String(value),"state "+String(value)+" typed original");
}
let guardCalls=0;
const forbiddenTools={mcp__codex_apps__github_fetch_blob:async()=>{guardCalls++;throw new FixtureError("NON_NATIVE_FORBIDDEN_TOOL");},mcp__codex_apps__github_create_blob:async()=>{guardCalls++;throw new FixtureError("NON_NATIVE_FORBIDDEN_TOOL");}};
const guardState=new Map(),guardIO=IO(U,git,J,C,forbiddenTools,{get:k=>guardState.get(k),set:(k,v)=>{guardState.set(k,v);}},"tensor3908-independent188:NON_NATIVE_GUARD");
await rejects("old IO namespace",()=>IO(U,git,J,C,forbiddenTools,{get(){},set(){}},"T3908TW:OLD"));
await rejects("old claim prefix",()=>guardIO.claim("tensor3908-saved188-root-once-01"));
need(await guardIO.claim("tensor3908-independent188:NON_NATIVE_GUARD_READ")===null,"first independent guard");
need((await guardIO.claim("tensor3908-independent188:NON_NATIVE_GUARD_READ")).status==="CLAIMED_ONCE_IN_THIS_RUNTIME","second guard remains blocked");
const oldRaw=JSON.stringify({schema:"heptatorch.public.tensor3908.saved188-member.v1"});
await rejects("old bare member receipt cannot be created",()=>guardIO.publish("old",oldRaw,pin(oldRaw)));
need(guardCalls===0,"old namespace/claim/schema refusals have zero tool dispatch");

const modelMembers=Array.from({length:188},(_,i)=>member(new Uint8Array(i===0?[3,2,1]:[]),"NON_NATIVE_model_"+i+".bin",i));
const modelPlan={whole_ZIP:{bytes:4757234,sha256:"4ccce90ed48f5520421e80c3e20c99c03337863e3950ee0b83f2c7151f3d2fe7"},complete_original_members:modelMembers,census:{total_bytes:51917423},ZIP_profile:{limits:{maximum_member_bytes:16777216,maximum_total_expanded_bytes:67108864,maximum_entries:188}},complete_saved_ZIP_parts:Array.from({length:8},(_,i)=>({canonical_base64:pin("NON_NATIVE_NO_ZIP_INPUT_"+i)}))};
const modelB={profilePin:pin("NON_NATIVE_ORIGINAL_PROFILE"),data:()=>({plan:modelPlan,profile:{fixed_publications:{NON_NATIVE_MODEL:true}},planPin:fixedPlanPin})};
let forbiddenDecoderCalls=0;
const modelDeps={B:modelB,token:null,U,UTF8,codec:{crc32:codec.crc32,decodeBase64(){forbiddenDecoderCalls++;throw new FixtureError("NON_NATIVE_NO_ZIP_DECODE");}},zipReader:{inspect(){forbiddenDecoderCalls++;throw new FixtureError("NON_NATIVE_NO_ZIP_INSPECTION");},member(){forbiddenDecoderCalls++;throw new FixtureError("NON_NATIVE_NO_MEMBER_DECODE");}},Storage:S,C,Capture,IOFactory:IO,sourceManifest:syntheticManifest,newSourcePublication:syntheticPublication,git,parseJSON:J,memberOrdinal:0};
const modelBodies=new Map(),modelState=new Map(),modelCalls=[],modelStateWrites=[];
const modelEnvironment={
 tools:{
  async mcp__codex_apps__github_fetch_blob(args){modelCalls.push({kind:"GET",complete_request:clone(args)});return modelBodies.has(args.blob_sha)?{structuredContent:{content:modelBodies.get(args.blob_sha)}}:{isError:true,structuredContent:{error_code:"NOT_FOUND",error_data:{status:404}},content:[{type:"text",text:"NON_NATIVE_MODEL_EXPLICIT404"}]};},
  async mcp__codex_apps__github_create_blob(args){modelCalls.push({kind:"CREATE",complete_request:clone(args)});const p=pin(args.content);modelBodies.set(p.blob_sha,args.content);return{structuredContent:{sha:p.blob_sha}};}
 },
 state:{get:k=>modelState.get(k),set(k,v){modelStateWrites.push({key:k,array:Array.isArray(v)});modelState.set(k,clone(v));}}
};
const model=Core(modelDeps,modelEnvironment),scope="NON_NATIVE_PUBLISH_MODEL";
const goRaw=S.render(model.expectedGO(scope)),goPin=pin(goRaw);modelBodies.set(goPin.blob_sha,goRaw);
const request={scope_id:scope,batch_id:"NON_NATIVE_model_batch0",member_ordinal:0,root_GO:goPin,root_GO_publication:syntheticPublication,prior_checkpoint:null,prior_publication:null};
const readStartRaw=S.render(model.expectedReadSTART(request)),readStartPin=pin(readStartRaw);request.read_START=readStartPin;request.read_START_publication=syntheticPublication;modelBodies.set(readStartPin.blob_sha,readStartRaw);
need(!Object.hasOwn(J(readStartRaw).value,"read_START")&&!Object.hasOwn(J(readStartRaw).value,"read_START_publication"),"pure read START template avoids self-pin/publication cycle");
const mp={...provenance("PUBLISH_MODEL"),scope_id:scope,batch_id:request.batch_id,root_GO:goPin,batch_START:readStartPin},mm=modelMembers[0],mb=new Uint8Array([3,2,1]),mparts=mm.storage_parts.map(q=>S.makePart(mp,mm,q,mb.subarray(q.start,q.end))),mi=S.makeIntent(mp,mm,receipt(mm),mparts,readJournal(mp));
request.intent=mi.pin;request.intent_publication=syntheticPublication;modelBodies.set(mi.pin.blob_sha,mi.raw);
const pubStartRaw=S.render(model.expectedPublicationSTART(request));request.publication_START=pin(pubStartRaw);request.publication_START_publication=syntheticPublication;modelBodies.set(request.publication_START.blob_sha,pubStartRaw);request.mode="publish-one-new-independent-captured-member";
let externalCapture=null;
const modelReturn=await model.runPublish(request,async p=>{const part=mparts.find(v=>eq(v.pin,p));if(!part)throw new FixtureError("NON_NATIVE_UNEXPECTED_CONTAINER");return part.raw;},snapshot=>{externalCapture=snapshot;});
need(modelReturn.status==="PASS_ONE_NEW_INDEPENDENT_MEMBER_ROOT_CHECKPOINT_PENDING"&&modelReturn.original_ZIP_reads_in_this_phase===0&&modelReturn.member_decodes_in_this_phase===0&&forbiddenDecoderCalls===0,"captured-only publication has no ZIP or codec");
need(modelCalls.filter(x=>x.kind==="CREATE").length===2&&modelStateWrites.filter(x=>/:IO:\d+$/.test(x.key)).every(x=>!x.array),"one new part plus index and individual IO state");
need(externalCapture?.terminal.has_original_return===true&&model.publicationCapture().original_return_present&&modelReturn.Root_must_capture_publish_readback_and_ref_checkpoint_before_next_member===true,"complete returned/capture/checkpoint held before any next batch");
need(modelCalls.filter(x=>x.kind==="CREATE").every(x=>{const schema=J(x.complete_request.content).value.schema;return schema===S.schemas.PART||schema===S.schemas.INDEX;})&&!modelBodies.has(git(C.encodeBase64(mb))),"fake CREATE scope excludes old canonical body and old receipts");
const beforeRepeat=modelCalls.length;await rejects("one publication attempt per retained batch",()=>model.runPublish(request,async()=>mparts[0].raw));need(modelCalls.length===beforeRepeat,"repeat stopped before any IO");
cases.push({name:"two_phase_publication_and_checkpoint",mode:"NON_NATIVE_BINDING_MODEL_NOT_ACTUAL_PLAN_ADMISSION",binding_factory_is_explicit_synthetic_stub:true,real_payload_or_codec_used:false,complete_synthetic_request:request,complete_return:modelReturn,complete_capture:externalCapture,complete_tool_calls:modelCalls.slice()});
const model1=Core({...modelDeps,memberOrdinal:1},modelEnvironment),next={...request,mode:"prepare-one-new-independent-member",batch_id:"NON_NATIVE_model_batch1",member_ordinal:1,prior_checkpoint:modelReturn.complete_expected_Root_checkpoint.pin,prior_publication:syntheticPublication};delete next.intent;delete next.intent_publication;delete next.publication_START;delete next.publication_START_publication;
const nextStart=S.render(model1.expectedReadSTART(next));next.read_START=pin(nextStart);modelBodies.set(next.read_START.blob_sha,nextStart);
const beforeNext=modelCalls.length;await rejects("next member requires published complete checkpoint",()=>model1.runRead(next));
need(modelCalls.slice(beforeNext).map(x=>x.kind).join(",")==="GET,GET,GET"&&forbiddenDecoderCalls===0,"missing new checkpoint blocks before any saved ZIP body");
cases.push({name:"unpublished_checkpoint_refusal",mode:"NON_NATIVE_BINDING_MODEL_NOT_ACTUAL_PLAN_ADMISSION",complete_capture:model1.readCapture(),complete_new_tool_calls:modelCalls.slice(beforeNext)});
for(const[title,alter]of [
 ["old GO",r=>{r.root_GO={...r.root_GO,blob_sha:"c709d0dffb372a22ba652c872351d84f1536a9cd"};}],
 ["old START",r=>{r.read_START={...r.read_START,blob_sha:"f08393a825a495ce276544060e19c25d00df2e0b"};}],
 ["wrong member",r=>{r.member_ordinal=1;}],
 ["old scope resume",r=>{r.prior_checkpoint=pin("NON_NATIVE_OLD_RESUME");}]
]){
 const x=Core(modelDeps,modelEnvironment),r={...request,mode:"prepare-one-new-independent-member"};alter(r);const n=modelCalls.length;await rejects(title+" before tool dispatch",()=>x.runRead(r));need(modelCalls.length===n&&forbiddenDecoderCalls===0,title+" rejected without payload or state work");
}
const pendingCore=Core({...modelDeps,newSourcePublication:null},modelEnvironment);need(pendingCore.pending().source_publication===null&&pendingCore.pending().actual_START===null,"unpublished source stays HOLD");
const n=modelCalls.length;await rejects("no source publication actual read",()=>pendingCore.runRead({...request,mode:"prepare-one-new-independent-member"}));need(modelCalls.length===n&&forbiddenDecoderCalls===0,"source publication HOLD precedes any tool");
need(actualTools===0&&actualPayloadReads===0&&actualDecoders===0&&forbiddenDecoderCalls===0,"all controls are NON_NATIVE only");
return{schema:"heptatorch.public.tensor3908.independent-saved188-non-native-controls.v1",status:"PASS_EXPLICIT_NON_NATIVE_BOUNDARY_CONTROLS_ONLY",complete_checks:checks,check_count:checks.length,complete_cases:cases,case_count:cases.length,actual_tool_calls:0,actual_original_payload_reads:0,actual_original_ZIP_or_member_decodes:0,actual_GO_or_START:0,actual_native_or_Torch_executed:false,ref_writes:0,synthetic_bindings_used_only_in_named_controls:true,original_execution_status:"UNKNOWN",public_tensor_qualified:false};
}catch(primary){
 const captured={schema:"heptatorch.public.tensor3908.independent-batch-control-interruption.v1",status:"NON_NATIVE_CONTROL_FAILURE_NOT_ACTUAL",complete_partial_checks:checks,complete_partial_cases:cases,complete_primary:{type:primary===null?"null":typeof primary,name:primary?.name??null,message:primary?.message??null,stack:primary?.stack??null},actual_tools:0,actual_payload_reads:0,actual_GO_or_START:0,ref_writes:0};
 if(typeof onFailure==="function")onFailure(captured);throw primary;
}
}
