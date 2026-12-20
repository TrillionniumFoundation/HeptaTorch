async function controlMain3908GlobalSegmentRecoverySources(src){
"use strict";
const U=new Function(src.identity)(),UTF8=new Function("return ("+src.utf8+");")()(),G=new Function(src.git_bytes+";return createReceiptGitBlobIdentity;")()(UTF8),git=raw=>G.gitBlob(UTF8.encode(raw)),instantiate=raw=>new Function("return ("+raw+");")(),P=instantiate(src.json_types)(U),parseJSON=new Function(src.lossless_json)(),C=instantiate(src.capture_codec)(U,parseJSON);
const stateFactory=instantiate(src.state),controllerFactory=instantiate(src.controller),checks=[],scenarios=[],diagnostics=[];
function need(v,label){checks.push({label,pass:!!v});if(!v)throw Error(label);}
const SP=stateFactory(U,P,UTF8,git),pin=raw=>({blob_sha:git(raw),...U.identity(raw)});
function note(name,data){scenarios.push({name,...data,NON_NATIVE:true,real_Git_calls:0,actual_original_payload_reads:0,actual_STARTs:0});}
const typed=P.parse('{"int":1,"float":1.0,"zero":-0.0,"integerZero":-0,"physical":[9007199254740993,9007199254740995,9007199254740997,9007199254740999,9007199254741001,9007199254741003,9007199254741005],"decimal":1e999,"unicode":"\\u4e2d\\ud83d\\ude80"}',"NON_NATIVE lexical control").value;
const state=P.parse('{"scalarFloat":1.0,"scalarZero":-0.0}',"NON_NATIVE top-level lexical control").value;state.numbers=typed;state.large="x".repeat(675080);const mem=new Map(),calls=[];
const io={async publish(label,raw,p){calls.push(["publish",label]);mem.set(p.blob_sha,raw);return{...p,complete_remote_readback_verified:true,existed_before:false,creation_status:"CREATED_AND_VERIFIED"};},async read(p,label){calls.push(["read",label]);if(!mem.has(p.blob_sha))throw Error("NON_NATIVE missing");return mem.get(p.blob_sha);}};
const meta={stage_index:0,fixture:"NON_NATIVE"},saved=await SP.save(state,meta,io),restored=await SP.restore(saved.complete_storage_pin,io,meta);
need(SP.stringify(state)===SP.stringify(restored.state),"complete typed portable state roundtrip");
need(P.typeOf(restored.state.scalarFloat,restored.state,"scalarFloat")==="float"&&P.typeOf(restored.state.scalarZero,restored.state,"scalarZero")==="float"&&Object.is(restored.state.scalarZero,-0),"top-level float and negative-zero state slots retain original lexical class");
need(P.typeOf(restored.state.numbers.float,restored.state.numbers,"float")==="float"&&P.typeOf(restored.state.numbers.int,restored.state.numbers,"int")==="int","integer and integer-valued float token class preserved");
need(Object.is(restored.state.numbers.zero,-0)&&P.typeOf(restored.state.numbers.zero,restored.state.numbers,"zero")==="float","float signed zero preserved");
need(Object.is(restored.state.numbers.integerZero,-0)&&P.typeOf(restored.state.numbers.integerZero,restored.state.numbers,"integerZero")==="int","integer signed-zero lexical class preserved");
need(restored.state.numbers.physical.every((x,i)=>x.exact_integer===String(9007199254740993n+BigInt(i)*2n)),"all seven exact physical unsafe integers");
need(restored.state.numbers.decimal.exact_number==="1e999","original out-of-binary64 decimal lexeme preserved");
need(saved.manifest.complete_fields.find(x=>x.name==="large").complete_parts.length===2,"675000 boundary uses two contiguous parts");
const before=calls.length,again=await SP.save(state,{stage_index:1,fixture:"NON_NATIVE"},io,restored.manifest);
need(calls.length-before===1&&again.manifest.complete_fields.every(x=>x.complete_parts.every(p=>p.borrowed_previous_state_part)),"whole-verified unchanged fields borrowed, only new complete index written");
note("typed-state-and-two-pieces",{checks:8,fields:saved.manifest.complete_fields.length,whole:SP.pin(SP.stringify(state))});
for(const mode of ["wrong-meta","missing-part","truncated-part","overlap","duplicate-field"]){
 const m=JSON.parse(JSON.stringify(saved.manifest));let map=new Map(mem),want=meta;
 if(mode==="wrong-meta")want={stage_index:9};
 if(mode==="missing-part")map.delete(m.complete_fields[0].complete_parts[0].pin.blob_sha);
 if(mode==="truncated-part"){const p=m.complete_fields[0].complete_parts[0].pin;map.set(p.blob_sha,map.get(p.blob_sha).slice(1));}
 if(mode==="overlap")m.complete_fields[0].complete_parts[0].start=1;
 if(mode==="duplicate-field")m.complete_fields.push(m.complete_fields[0]);
 const raw=SP.stringify(m),p=pin(raw);map.set(p.blob_sha,raw);let threw=false;
 try{await SP.restore(p,{read:async p=>{if(!map.has(p.blob_sha))throw Error("NON_NATIVE missing");return map.get(p.blob_sha);}},want);}catch(e){threw=true;diagnostics.push({kind:"NON_NATIVE state refusal",mode,message:e?.message,stack:e?.stack});}
 need(threw,"complete portable state refusal "+mode);note(mode,{refused:threw});
}
for(const primary of [null,undefined]){
 let attempts=0,caught=false,value;
 try{await SP.save({a:"before",b:"after"},meta,{publish:async()=>{attempts++;throw primary;}});}catch(e){caught=true;value=e;}
 need(caught&&Object.is(value,primary)&&attempts===1,"unknown state write preserves "+String(primary)+" and does not advance");
 note("state-write-"+String(primary),{refused:true,attempts,original_throw_type:primary===null?"null":"undefined"});
}
const actualStages=JSON.parse(src.stage_plan),frozenOld={blob_sha:"b3a89cf4f387ed62a43b8316d0042502e5967260",bytes:694320,sha256:"9202acf1ed2ccd1f1863b7950aee6afbe8e3290387a629901882e6c502da9bb1"};
function harness(mode,seed=null){
 const map=seed?new Map(seed):new Map(),states=new Map(),stats={gets:0,creates:0,fileReads:0,advance:0,source_state_writes:0},sourceProfile={schema:"heptatorch.main3908.global1071.segmented-recovery-source-profile.v1",execution_enabled:false,original_failure_publication:"4b90b7f6f4ad5497867945c72243896ef4fc1c76",original_failed_return:frozenOld},sourcePin=pin(SP.stringify(sourceProfile)),originals=actualStages.complete_old49_prefix;
 const entries=actualStages.complete_stages.slice(0,2).flatMap(x=>x.complete_original_operations.map(y=>({ordinal:y.file_ordinal,path:y.path})).concat(x.explicit_bridge_rereads.map(y=>({ordinal:y.ordinal,path:y.path})))).map(x=>({complete_original:{...x,complete_parts:[]},saved_whole_receipt:pin("NON_NATIVE whole "+x.ordinal),saved_part_indexes:[]}));
 const anchor={state:{schema:"NON_NATIVE_FAKE_ADAPTER_STATE",old_failed_return:frozenOld,phase:"bridge",readAt:49,readReceipts:originals.map(x=>({ordinal:x.file_ordinal})),bridge_receipts:[],cursor:0,profile:null,side:null,final_result_pin:null},plan:{NON_NATIVE_ONLY:true,complete_originals:entries,complete_cases:[],complete_prior_finite32:{complete_case_results:[]}}};
 const E={U,P,UTF8,git,createFiles(){return{async readOriginal(n){stats.fileReads++;return{bytes:UTF8.encode("NON_NATIVE:"+n),receipt:{ordinal:n}};},read_roster(){return[{NON_NATIVE:true,synthetic_reads:stats.fileReads}];}};}};
 const dependencies={createState:stateFactory,captureCodec:C,createCapture:instantiate(src.capture),createIO:instantiate(src.original_io),async advance(E,io,opened,auth,S){
  stats.advance++;if(mode==="unbound-data-pin"){await io.read(pin("NON_NATIVE no admission"),"whole-receipt/819");throw Error("unreachable");}if(mode==="wrong-original"){await opened.readOriginal(1001);throw Error("unreachable");}
  if(S.phase==="bridge"){for(const n of [1001,935])S.bridge_receipts.push((await opened.readBridgeOriginal(n)).receipt);S.phase="owners";S.cursor=0;}
  else{const row=actualStages.complete_stages[1];for(const op of row.complete_original_operations)S.readReceipts.push((await opened.readOriginal(op.file_ordinal)).receipt);S.readAt=52;S.cursor=1;}
  return{complete_state:S,complete_new_publications:[],NON_NATIVE_FAKE_ADAPTER:true};
 }};
 const tools={async mcp__codex_apps__github_fetch_blob(args){
  stats.gets++;if(mode==="null-get")throw null;if(mode==="undefined-get")throw undefined;
  if(map.has(args.blob_sha))return{structuredContent:{content:map.get(args.blob_sha)},isError:false};
  return{structuredContent:{error_code:"NOT_FOUND",error_data:{status:"404"}},isError:true};
 },async mcp__codex_apps__github_create_blob(args){stats.creates++;const sha=git(args.content);if(mode==="unknown-create")return{structuredContent:{error_code:"UNKNOWN"},isError:true};if(mode==="checkpoint-create"&&args.content==='"owners"\n')throw null;map.set(sha,args.content);return{structuredContent:{sha},isError:false};}};
 const state={get:k=>mode==="existing-guard"&&k.includes(":GUARD:")?{status:"OLD"}:states.get(k),set(k,v){stats.source_state_writes++;states.set(k,v);if(mode==="callback-failure"&&k.includes(":GUARD:"))throw null;}};
 const ctl=controllerFactory(E,sourceProfile,sourcePin,actualStages,anchor,dependencies,tools,state);
 const input={schema:"heptatorch.main3908.global1071.segment-input.v1",execution_id:"non-native-control-"+mode,source_profile:sourcePin,source_publication:"0".repeat(40),original_failure_publication:sourceProfile.original_failure_publication,stage_index:0,previous_terminal:null,permit_new_scope_read_of_old_timeout819:false,execute_actual_saved_original_bytes:true};
 function go(i=input){const value=ctl.expectedGO(i),raw=SP.stringify(value),p=pin(raw);map.set(p.blob_sha,raw);return p;}
 return{ctl,map,states,stats,input,go,sourcePin,sourceProfile};
}
const pendingHarness=harness("pending");const pending=pendingHarness.ctl.pending({...pendingHarness.input,source_publication:null,execute_actual_saved_original_bytes:false});
need(pending.status==="HOLD_EXPLICIT_NEW_ROOT_GO_AND_START"&&pendingHarness.stats.gets===0&&pendingHarness.stats.creates===0&&pendingHarness.stats.fileReads===0&&pendingHarness.stats.source_state_writes===0,"SOURCE pending has zero tools/state/START");
note("pending",{status:pending.status});
const normal=harness("normal"),first=await normal.ctl.execute(normal.input,normal.go());
need(first.status==="PASS_COMPLETE_SEMANTIC_SEGMENT_ONLY"&&normal.stats.advance===1&&normal.stats.fileReads===2,"NON_NATIVE adapter executes one bridge only");
need(first.complete_terminal_body.logical_complete_originals===49&&first.complete_terminal_body.logical_new_originals===0,"explicit reread2 does not inflate logical49");
need(first.complete_terminal_body.complete_actual_input.complete_remote_readback_verified===true&&normal.map.get(first.complete_terminal_body.complete_actual_input.blob_sha)===SP.stringify(normal.input),"entire input stored and read back before original adapter stage");
let duplicate=false;try{await normal.ctl.execute(normal.input,normal.go());}catch{duplicate=true;}need(duplicate&&normal.stats.advance===1,"same controller refuses duplicate invocation");note("one-stage",{...normal.stats,logical_originals:49});
const second=harness("second",normal.map);second.input.stage_index=1;second.input.previous_terminal=first.complete_terminal;
const next=await second.ctl.execute(second.input,second.go());
need(next.complete_terminal_body.logical_complete_originals===52&&second.stats.fileReads===3&&second.stats.advance===1,"fresh controller restores complete typed state then only next three declared originals");
need(next.complete_terminal_body.complete_previous_terminal.blob_sha===first.complete_terminal.blob_sha,"entire preceding terminal bound");note("resume-next-stage",{...second.stats,logical_originals:52});
for(const mode of ["wrong-go","existing-guard","unknown-create","null-get","undefined-get","callback-failure","wrong-original","unbound-data-pin","checkpoint-create","wrong-parent","skip-stage","old-timeout-no-new-permit"]){
 const h=harness(mode,mode==="wrong-parent"||mode==="skip-stage"?normal.map:null);let go;
 if(mode==="wrong-parent"||mode==="skip-stage"){
  h.input.stage_index=mode==="skip-stage"?2:1;
  let t=JSON.parse(SP.stringify(first.complete_terminal_body));if(mode==="wrong-parent")t.stage_index=9;
  const raw=SP.stringify(t),p=pin(raw);h.map.set(p.blob_sha,raw);h.input.previous_terminal=p;
 }
 if(mode==="old-timeout-no-new-permit"){h.input.stage_index=actualStages.complete_stages.find(x=>x.requires_prior_timeout_reaccess).index;h.input.previous_terminal=first.complete_terminal;}
 go=h.go();
 if(mode==="wrong-go"){const raw=SP.stringify({status:"WRONG_NON_NATIVE"});go=pin(raw);h.map.set(go.blob_sha,raw);}
 let caught=false,thrown;try{await h.ctl.execute(h.input,go);}catch(e){caught=true;thrown=e;}
 const snap=h.ctl.snapshot();diagnostics.push({kind:"NON_NATIVE controller refusal",mode,snapshot:snap,thrown_type:thrown===null?"null":typeof thrown,message:thrown?.message??null,stack:thrown?.stack??null});
 need(caught,"exact bounded controller refusal "+mode);
 if(!["wrong-original","checkpoint-create"].includes(mode))need(h.stats.fileReads===0,"no original adapter read before refused "+mode);
 if(mode==="unknown-create")need(h.stats.creates===1&&h.stats.advance===0,"UNKNOWN CREATE stops after original one read-only probe, no retry");
 if(mode==="wrong-original")need(h.stats.fileReads===0,"completed prefix original forbidden by actual opened wrapper");
 if(mode==="checkpoint-create")need(h.stats.fileReads===2&&h.stats.advance===1&&snap.phase==="DURABLE_COMPLETE_PORTABLE_STATE"&&snap.last_complete_terminal===null&&snap.complete_uncommitted_state?.phase==="owners","failed checkpoint never creates a completed stage");
 if(mode==="null-get"||mode==="undefined-get")need(snap.complete_capture.complete_events.some(x=>x.kind==="original-tool-throw"),"raw primitive original tool throw remains in capture");
 if(mode==="callback-failure")need(snap.complete_local_state.length>0&&snap.complete_capture.complete_events.some(x=>x.kind==="external-state-callback-failure"),"complete local state preserved before callback rejection");
 note(mode,{refused:1,...h.stats,phase:snap.phase,last_complete_terminal:snap.last_complete_terminal===null?null:"present"});
}
return {projection:{schema:"heptatorch.main3908.global1071.segment-NON_NATIVE-controls.v1",status:"PASS_LIMITED_SYNTHETIC_SOURCE_INTERFACES_ONLY",checks:checks.length,complete_checks:checks,complete_scenarios:scenarios,scenarios:scenarios.length,actual_Global_review_executions:0,actual_original_payload_reads:0,actual_STARTs:0,real_Git_calls:0,refs_written:0,global_qualification:"HOLD"},diagnostics};
}