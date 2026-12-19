async function resumeMain3870Original840ColdSession(packet,readInputRaw,io,session,mode,authorization,U){
 "use strict";
 const NS="reports/main3870_actual48_8_archive_receipt_v1/actual-50504367476-host-v1/";
 const OLD="wide3870-original840-v1:"+NS,PRIOR="wide3870-original840-predecode-resume-v1:"+NS,COLD="wide3870-original840-cold-resume-v1:"+NS;
 const DEADLINE=45000;
 function need(ok,label){if(!ok)throw Error("fixed840 explicit cold-session recovery: "+label);}
 function canon(x){if(x===null||typeof x!=="object")return JSON.stringify(x);if(Array.isArray(x))return "["+x.map(canon).join(",")+"]";return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}";}
 function frozenCopy(x){if(x===null||typeof x!=="object")return x;if(Array.isArray(x))return Object.freeze(x.map(frozenCopy));const out={};for(const key of Object.keys(x))out[key]=frozenCopy(x[key]);return Object.freeze(out);}
 function whole(raw,pin,label){need(typeof raw==="string","complete raw string "+label);const got=U.identity(raw);need(got.bytes===pin.bytes&&got.sha256===pin.sha256,"complete bytes/SHA "+label);}
 function source(row,sha,bytes,digest,label){need(row.pin.blob_sha===sha&&row.pin.bytes===bytes&&row.pin.sha256===digest,"fixed source identity "+label);whole(row.raw,row.pin,label);return row.raw;}
 async function bounded(operation,label){let timer;return await Promise.race([Promise.resolve().then(operation),new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error("45-second immutable IO deadline; outcome may be unknown: "+label)),DEADLINE);})]).finally(()=>clearTimeout(timer));}
 need(packet.schema==="heptatorch.main3870.original840.cold-session-source-inputs.v1","fixed cold-session packet");
 need(authorization==="ROOT_REVIEWED_FIXED840_COLD_SESSION_RESUME_V1","separate explicit root cold-session GO");
 need(mode==="decode-and-persist"||mode==="persist-captured-only","single decode or captured storage continuation only");
 need(typeof readInputRaw==="function"&&io&&typeof io.readBlobRaw==="function"&&typeof io.createBlobUTF8==="function"&&session&&typeof session.load==="function"&&typeof session.store==="function","exact whole input and remote IO/session interfaces");
 need(packet.old_session_prefix===OLD&&packet.prior_resume_prefix===PRIOR&&packet.cold_session_prefix===COLD,"three distinct fixed session namespaces");
 const wrapperRaw=source(packet.original_wrapper,"dd3273d6b1c6c4671daab89f8b79d747a9ee18ab",7303,"9afb747054b629428585b59569f151830e6d45646d1eb659359de6173acc1807","unchanged predecode wrapper");
 const originalInputRaw=source(packet.original_input,"cca2d7953d13b4c5ac03852b564948376d6fdb52",17664,"27d5ce34a2ed113b59f497ff90b3ea8ebf33c0676bcb045c41b9bb6a0d20bd21","unchanged predecode input");
 const resetRaw=source(packet.runtime_replaced,"6fc603127156755f3c752e73ed61a39bd2a7a61f",4203,"2abc1c401798d3bb164c7c90a4f4c4afd3cfddb5621b35032306fc9299022d1c","runtime replacement before prior resume GO");
 const utf8Raw=source(packet.UTF8,"0818d7a67e16fccc0c25aef21639e698082bfe11",2921,"8830a593b9653d7ff48192fcb965198ee317c3e116be7ba8a8d09e62b28416eb","original strict UTF8");
 const gitRaw=source(packet.Git,"b571c825e9933f2685f82dd4f7dc8ef97f3e4c90",1648,"2e38f1044a2fb2a2a88cef9695183afdfb75672fe69df4396ffbc19372de3914","original Git identity");
 const input=JSON.parse(originalInputRaw),reset=JSON.parse(resetRaw),failed=JSON.parse(input.complete_predecode_failure.raw);
 need(reset.schema==="heptatorch.main3870.original840.runtime-replaced-before-resume-GO.v1"&&reset.original_predecode_wrapper_actual_GO_received===false&&reset.original_predecode_wrapper_actual_invoked===false&&reset.OLD_live_guard_reconstructed===false,"separate durable record of lost live session and no prior resume GO");
 need(reset.original_failure.blob_sha==="22ff1e47c945d289bb019488dd79f4cadaf3f4a1"&&canon(reset.original_failure)===canon(input.complete_predecode_failure.pin),"complete original failure pin preserved");
 whole(input.complete_predecode_failure.raw,input.complete_predecode_failure.pin,"whole original predecode failure");
 need(failed.decoder_calls===0&&failed.callback_count===0&&failed.complete_capture_state.receiver_calls===0&&failed.complete_capture_state.phase==="READING_FIXED_INPUTS"&&failed.complete_capture_state.events.length===0&&failed.complete_capture_state.complete_result_event===null,"durable predecessor never entered decoder or callback");
 need(failed.complete_IO_rows.length===8&&failed.complete_IO_rows.every(x=>x.operation==="READ"),"durable predecessor performed no actual output create");
 need(input.old_session_prefix===OLD&&input.fresh_session_prefix===PRIOR&&input.actual_resume_executed===false&&input.complete_verified_input_pins.length===13,"unchanged predecessor input and complete thirteen originals");
 const oldReadKeys=["START","capture-state","complete-start-raw","FINAL"],priorReadKeys=["SINGLE_EXPLICIT_RESUME","START","capture-state","FINAL","complete-resume-terminal"];
 for(const tail of oldReadKeys)need(session.load(OLD+tail)===undefined,"no reconstructed live OLD slot "+tail);
 for(const tail of priorReadKeys)need(session.load(PRIOR+tail)===undefined,"prior unstarted resume namespace stays absent "+tail);
 const guard=COLD+"SINGLE_EXPLICIT_COLD_SESSION";
 if(mode==="decode-and-persist"){
  for(const tail of ["SINGLE_EXPLICIT_COLD_SESSION","SINGLE_EXPLICIT_RESUME","START","capture-state","COLD_START","cold-START-storage","FINAL"])need(session.load(COLD+tail)===undefined,"fresh cold-session guard "+tail);
  session.store(guard,{schema:"heptatorch.main3870.original840.cold-session-guard.v1",mode,predecessor_failure:input.complete_predecode_failure.pin,runtime_replaced:packet.runtime_replaced.pin,snapshot_view_only:true,OLD_writes_forbidden:true,receiver_calls_before:0,created_UTC:new Date().toISOString()});
 }else{
  const state=session.load(COLD+"capture-state"),stored=session.load(COLD+"cold-START-storage");
  need(session.load(guard)&&state&&state.receiver_calls===1&&state.phase==="CAPTURED_COMPLETE_RESULT"&&state.complete_result_event!==null&&stored&&stored.state==="COMPLETE_REMOTE_READBACK","only continue an already captured complete result with durable cold START");
 }
 let stage="VERIFYING_THIRTEEN_ORIGINAL_INPUTS";
 try{
  const cache=new Map(),inputReads=[];
  for(const pin of input.complete_verified_input_pins){need(!cache.has(pin.blob_sha),"one fixed original input SHA");const raw=await bounded(()=>readInputRaw(pin.blob_sha),"whole original input "+pin.blob_sha);whole(raw,pin,pin.role);cache.set(pin.blob_sha,raw);inputReads.push({role:pin.role,blob_sha:pin.blob_sha,...U.identity(raw)});}
  need(cache.size===13,"all four sources and nine complete logs verified before original wrapper");
  session.store(COLD+"complete-pre-wrapper-input-reads",inputReads);
  const UTF8=new Function(utf8Raw+"\nreturn createStrictUtf8;")()(),Git=new Function("return ("+gitRaw+");")()(UTF8);
  if(mode==="decode-and-persist"){
   stage="DURABLY_FREEZING_COLD_START";
   const start={schema:"heptatorch.main3870.original840.explicit-cold-session-START.v1",cold_session_prefix:COLD,original_output_namespace:NS.slice(0,-1),mode,created_UTC:new Date().toISOString(),runtime_replaced:packet.runtime_replaced.pin,original_failure:input.complete_predecode_failure.pin,original_wrapper:packet.original_wrapper.pin,original_wrapper_input:packet.original_input.pin,complete_verified_input_reads:inputReads,complete_frozen_predecessor_START:failed.complete_original_START,complete_frozen_predecessor_capture_state:failed.complete_capture_state,predecessor_state_is_frozen_snapshot_not_live_guard:true,OLD_session_writes_forbidden:true,prior_unstarted_resume_preserved:true,actual_decoder_calls_before_this_start:0,actual_callbacks_before_this_start:0,new_decoder_calls_expected:1,original_receiving_run_conclusion:"failure",original_window2_failure_preserved:true};
   const raw=JSON.stringify(start,null,2)+"\n",pin={blob_sha:Git.gitBlob(U.utf8(raw)),...U.identity(raw)},path="reports/main3870_actual48_8_archive_receipt_v1/actual-50504367476-cold-resume-v1/START.json";
   session.store(COLD+"COLD_START",start);
   session.store(COLD+"cold-START-storage",{state:"CREATE_PENDING_UNKNOWN_UNTIL_RESPONSE",path,expected:pin,complete_raw:raw});
   const made=await bounded(()=>io.createBlobUTF8(raw),"cold START create "+pin.blob_sha);
   need(made===pin.blob_sha,"cold START exact expected Git SHA");
   session.store(COLD+"cold-START-storage",{state:"CREATE_CONFIRMED_READBACK_PENDING",path,expected:pin,complete_raw:raw});
   const back=await bounded(()=>io.readBlobRaw(pin.blob_sha),"cold START remote full readback "+pin.blob_sha);
   need(back===raw,"cold START durably stored and remotely read back in full before original wrapper");
   session.store(COLD+"cold-START-storage",{state:"COMPLETE_REMOTE_READBACK",path,expected:pin,complete_raw:raw});
  }
  const snapshotSTART=frozenCopy(failed.complete_original_START),snapshotState=frozenCopy(failed.complete_capture_state);
  function coldKey(key){need(typeof key==="string"&&key.startsWith(PRIOR),"only original resume keys are mapped to cold namespace");return COLD+key.slice(PRIOR.length);}
  const view={
   load:key=>{
    if(key===OLD+"START")return snapshotSTART;
    if(key===OLD+"capture-state")return snapshotState;
    if(key===OLD+"complete-start-raw"||key===OLD+"FINAL")return undefined;
    need(!(typeof key==="string"&&key.startsWith(OLD)),"no other OLD snapshot key");
    return session.load(coldKey(key));
   },
   store:(key,value)=>{need(!(typeof key==="string"&&key.startsWith(OLD)),"OLD snapshot is strictly read-only");return session.store(coldKey(key),value);},
   progress:value=>{if(typeof session.progress==="function")session.progress(value);}
  };
  const wrapper=new Function(wrapperRaw+"\nreturn resumeMain3870Original840Predecode;")();
  const stored=session.load(COLD+"cold-START-storage");
  need(stored&&stored.state==="COMPLETE_REMOTE_READBACK","durable cold START gate immediately precedes original wrapper");
  stage="ORIGINAL_UNCHANGED_WRAPPER";
  const result=await wrapper(input,async sha=>{need(cache.has(sha),"original wrapper reads only thirteen verified originals");return cache.get(sha);},io,view,mode,"ROOT_REVIEWED_FIXED840_PREDECODE_RESUME_V1",U);
  for(const tail of oldReadKeys)need(session.load(OLD+tail)===undefined,"OLD live namespace remains absent after wrapper "+tail);
  for(const tail of priorReadKeys)need(session.load(PRIOR+tail)===undefined,"prior resume namespace remains absent after wrapper "+tail);
  session.store(COLD+"complete-cold-terminal",{schema:"heptatorch.main3870.original840.complete-cold-session-terminal.v1",result,cold_START:stored.expected,predecessor_snapshot_only:true,OLD_writes:0,unchanged_wrapper:packet.original_wrapper.pin,unchanged_original_entry:input.original_actual_entry,unchanged_executor:input.original_executor,actual_receiver_calls:session.load(COLD+"capture-state")?.receiver_calls,all_output_readbacks_remote:true});
  return result;
 }catch(error){
  const state=session.load(COLD+"capture-state");
  session.store(COLD+"complete-cold-interruption",{schema:"heptatorch.main3870.original840.cold-session-interruption.v1",stage,mode,complete_error:String(error),complete_stack:error&&error.stack||null,original_failure:input.complete_predecode_failure.pin,runtime_replaced:packet.runtime_replaced.pin,cold_START_storage:session.load(COLD+"cold-START-storage")||null,receiver_calls:state?state.receiver_calls:0,complete_result_captured:!!(state&&state.complete_result_event!==null),OLD_guard_reconstructed:false,automatic_retry:false,resume_instruction:state&&state.complete_result_event!==null?"Explicit persist-captured-only; never decode again.":"Stop for root review; an unknown write may only be probed by its captured expected Git SHA."});
  throw error;
 }
}
