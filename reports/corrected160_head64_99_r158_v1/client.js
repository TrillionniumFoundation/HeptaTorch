async function advanceExistingArchiveRead(action,part){
 const ns="r158_corrected160_midhead_",B=eval("("+load("r157_byte_tools_source")+")")();
 const need=(v,m)=>{if(!v)throw Error(m);};
 const unpack=r=>{if(r.isError===true)throw Error(JSON.stringify(r));return r.structuredContent||JSON.parse(r.content.find(c=>c.type==="text").text);};
 const freeze=async(label,raw)=>{
  const p=await tools.mcp__codex_apps__github_create_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",encoding:"utf-8",content:raw});
  store(ns+"freeze_post:"+label,p);
  const blob=p.structuredContent?.sha;need(blob,"complete blob create "+label);
  const g=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:blob});
  store(ns+"freeze_get:"+label,g);need(g.structuredContent?.content===raw,"complete original bytes GET "+label);
  return {blob,...B.pin(raw)};
 };
 const plan=load(ns+"plan"),records=load(ns+"records")||[];
 need(plan.first_part===64&&plan.last_part===99&&plan.parts===36&&plan.chunk_bytes===65536,"exact existing assigned36 slices");
 let state=load(ns+"active");
 if(action==="start"){
  need(!state,"no second concurrent original read");
  need(Number.isSafeInteger(part)&&part>=64&&part<=99&&!records.some(r=>r.part===part&&r.archive_chunk_accepted),"only missing assigned original slice");
  const attempt=1+Math.max(0,...records.filter(r=>r.part===part).map(r=>r.attempt));
  const request={idempotency_key:"heptatorch-audit-corrected160-existing-head-r158-p"+String(part).padStart(3,"0")+"-a"+String(attempt).padStart(2,"0"),
   operation:{tool:"binary_read",arguments:{host:plan.host,path:plan.path,offset:part*plan.chunk_bytes,limit:plan.chunk_bytes,expected_version:plan.version}}};
  state={part,attempt,request,request_raw:JSON.stringify(request,null,2)+"\n",phase:"request_to_freeze",pages:[],statuses:[],page_errors:[]};
  store(ns+"active",state);
 }else need(action==="advance"&&state,"one known original operation to advance");
 const label="p"+String(state.part).padStart(3,"0")+"-a"+state.attempt;
 const save=()=>store(ns+"active",state);
 if(state.phase==="request_to_freeze"){
  state.request_pin=await freeze(label+"-request",state.request_raw);state.phase="ready_to_start";save();
 }
 if(["ready_to_start","start_in_flight"].includes(state.phase)){
  // Reconciliation of a missing admission always reuses this exact typed request and key.
  state.phase="start_in_flight";save();
  const r=await tools.mcp__codex_apps__h_operation_start(state.request);
  state.admission=r;state.admission_raw=JSON.stringify(r,null,2)+"\n";state.phase="admission_to_freeze";save();
 }
 if(state.phase==="admission_to_freeze"){
  state.admission_pin=await freeze(label+"-admission",state.admission_raw);
  const q=unpack(state.admission);need(q.operation_id&&q.tool_name==="binary_read"&&q.automatic_retry===false,"one exact native read admission");
  state.operation=q;state.operation_id=q.operation_id;state.phase="operation_admitted";save();
  return {part:state.part,attempt:state.attempt,phase:state.phase,operation_id:state.operation_id,admission:state.admission_pin};
 }
 if(state.phase==="operation_admitted"){
  const r=await tools.mcp__codex_apps__h_operation_status({operation_id:state.operation_id});
  state.pending_status={result:r,raw:JSON.stringify(r,null,2)+"\n"};state.phase="status_to_freeze";save();
 }
 if(state.phase==="status_to_freeze"){
  const row=state.pending_status;
  row.pin=await freeze(label+"-status-"+state.statuses.length,row.raw);
  state.statuses.push(row);delete state.pending_status;
  let q;try{q=unpack(row.result);}catch(e){state.phase="operation_admitted";save();return {part:state.part,phase:"STATUS_TRANSPORT_FAILED_PRESERVED",error:String(e),status:row.pin};}
  need(q.operation_id===state.operation_id&&q.tool_name==="binary_read","status original operation identity");
  state.last_status=q;state.phase="operation_admitted";save();
  if(!(q.owned_future_active===false&&q.payload_available===true&&q.result_state==="stored_observed"&&["completed","failed"].includes(q.async_state))){
   return {part:state.part,attempt:state.attempt,phase:"ORIGINAL_OPERATION_NOT_YET_FULLY_RETRIEVABLE",status:q,status_pin:row.pin};
  }
  state.phase="collect_payload";save();
 }
 if(state.phase==="collect_payload"||state.phase==="page_to_freeze"){
  for(let iteration=0;iteration<8;iteration++){
   if(state.phase==="collect_payload"){
    if(state.pages.length&&unpack(state.pages[state.pages.length-1].result).eof===true){state.phase="verify_complete_payload";save();break;}
    const offset=state.pages.length?unpack(state.pages[state.pages.length-1].result).next_offset:0;
    const r=await tools.mcp__codex_apps__h_operation_result({operation_id:state.operation_id,offset,limit:16384});
    state.pending_page={offset,result:r,raw:JSON.stringify(r,null,2)+"\n"};state.phase="page_to_freeze";save();
   }
   const row=state.pending_page;
   row.pin=await freeze(label+"-page-"+row.offset+"-metadata-"+state.page_errors.length,row.raw);
   let q;try{q=unpack(row.result);}catch(e){
    state.page_errors.push({...row,error:String(e)});delete state.pending_page;state.phase="collect_payload";save();
    return {part:state.part,phase:"IMMUTABLE_PAYLOAD_PAGE_ERROR_PRESERVED",offset:row.offset,page:row.pin,error:String(e)};
   }
   need(q.operation_id===state.operation_id&&q.offset===row.offset&&q.immutable_snapshot===true,"same original immutable page");
   const bytes=B.unb64(q.data_base64);
   need(bytes.length<=16384&&q.next_offset===q.offset+bytes.length&&q.next_offset<=q.total_bytes&&q.eof===(q.next_offset===q.total_bytes),"exact original payload page range");
   state.pages.push(row);delete state.pending_page;state.phase=q.eof?"verify_complete_payload":"collect_payload";save();
   if(q.eof)break;
  }
 }
 if(state.phase==="collect_payload")return {part:state.part,phase:state.phase,pages:state.pages.length};
 if(state.phase==="verify_complete_payload"){
  const verify=eval("("+load(ns+"verifier_source")+")");
  const o=verify(plan,state,B);
  state.verified_record=o.record;state.original_response_raw=o.raw;
  if(o.chunk)store(ns+"chunk:"+state.part,o.chunk);
  state.phase="original_response_to_freeze";save();
 }
 if(state.phase==="original_response_to_freeze"){
  state.original_response_pin=await freeze(label+"-original-sdk",state.original_response_raw);
  state.record={...state.verified_record,original_response:state.original_response_pin,
   verifier:load(ns+"verifier_pin"),orchestrator:load(ns+"client_pin"),plan:load(ns+"plan_pin"),
   preserved_page_transport_errors:state.page_errors.map(r=>({offset:r.offset,response:r.pin,error:r.error}))};
  state.record_raw=JSON.stringify(state.record,null,2)+"\n";state.phase="record_to_freeze";save();
 }
 if(state.phase==="record_to_freeze"){
  state.record_pin=await freeze(label+"-complete-record",state.record_raw);
  const result={...state.record,record_pin:state.record_pin};
  need(!records.some(r=>r.part===state.part&&r.attempt===state.attempt),"no duplicated completed read attempt");
  records.push(result);store(ns+"records",records);
  state.complete_record=result;state.phase="complete_payload_archived";store(ns+"state:"+state.part+":"+state.attempt,state);store(ns+"active",null);
  return {part:result.part,attempt:result.attempt,status:result.status,chunk_sha256:result.chunk_sha256,
   original_response:result.original_response,record:result.record_pin,
   completed_parts:records.filter(r=>r.archive_chunk_accepted).map(r=>r.part).sort((a,b)=>a-b),
   failed_attempts:records.filter(r=>!r.archive_chunk_accepted).length};
 }
 throw Error("unrecognized retained phase "+state.phase);
}