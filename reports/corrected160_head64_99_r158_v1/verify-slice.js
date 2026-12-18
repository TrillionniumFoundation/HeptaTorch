function verifyExistingArchiveSlice(plan,state,B){
 const need=(v,m)=>{if(!v)throw Error(m);};
 const unpack=r=>{need(r&&r.isError!==true,"successful operation metadata transport");if(r.structuredContent&&typeof r.structuredContent==="object")return r.structuredContent;need(Array.isArray(r.content)&&r.content.length===1&&r.content[0].type==="text","complete one metadata JSON text");return JSON.parse(r.content[0].text);};
 need(Number.isSafeInteger(state.part)&&state.part>=plan.first_part&&state.part<=plan.last_part,"exclusive assigned part");
 const offset=state.part*plan.chunk_bytes,args=state.request.operation.arguments;
 need(state.request.operation.tool==="binary_read"&&args.host===plan.host&&args.path===plan.path&&args.offset===offset&&args.limit===plan.chunk_bytes&&args.expected_version===plan.version,"only exact original fixed binary_read arguments");
 const admission=unpack(state.admission);
 need(admission.operation_id===state.operation_id&&admission.tool_name==="binary_read"&&admission.automatic_retry===false,"one admitted original binary read");
 const status=state.last_status;
 need(status.operation_id===state.operation_id&&status.tool_name==="binary_read"&&status.owned_future_active===false&&status.payload_available===true&&status.result_state==="stored_observed"&&["completed","failed"].includes(status.async_state),"completed original handler payload is available, not assumed successful");
 need(state.pages.length>0,"complete payload has pages");
 let cursor=0,total=null,hash=null,kind=null,parts=[];
 for(const row of state.pages){
  const q=unpack(row.result);
  need(q.operation_id===state.operation_id&&q.immutable_snapshot===true&&q.automatic_retry===false&&q.format==="serialized_original_native_sdk_payload_before_operation_metadata_and_transport_normalization","immutable original native SDK byte domain");
  need(q.offset===cursor&&row.offset===cursor&&Number.isSafeInteger(q.total_bytes)&&q.total_bytes>=0&&q.total_bytes<=1048576,"complete independent page range");
  if(total===null){total=q.total_bytes;hash=q.result_sha256;kind=q.payload_kind;}
  need(q.total_bytes===total&&q.result_sha256===hash&&q.payload_kind===kind,"same whole immutable payload across every page");
  const bytes=B.unb64(q.data_base64);
  need(bytes.length<=16384&&q.next_offset===cursor+bytes.length&&q.next_offset<=total&&q.eof===(q.next_offset===total),"exact page bytes and EOF");
  need(q.eof||bytes.length>0,"nonempty continuing page");
  cursor=q.next_offset;parts.push(bytes);
 }
 need(cursor===total&&unpack(state.pages[state.pages.length-1].result).eof===true,"entire original payload collected");
 const all=new Uint8Array(total);let at=0;for(const bytes of parts){all.set(bytes,at);at+=bytes.length;}
 need(B.sha256(all)===hash,"complete original SDK SHA256");
 const raw=B.ascii(all),sdk=JSON.parse(raw);
 need(B.pin(raw).bytes===total&&B.pin(raw).sha256===hash,"lossless original ASCII SDK bytes");
 const base={part:state.part,attempt:state.attempt,offset,operation_id:state.operation_id,
  request:state.request_pin,admission:state.admission_pin,statuses:state.statuses.map(s=>s.pin),
  pages:state.pages.map(s=>({offset:s.offset,pin:s.pin})),original_payload:{bytes:total,sha256:hash},
  payload_kind:kind,handler_state:status.async_state,complete_payload_SHA_and_EOF_verified:true,
  native_or_reference_or_observer_job_executed:false};
 if(sdk.isError===true||kind!=="native_result"){
  return {raw,sdk,record:{...base,status:"FAILED_COMPLETE_ORIGINAL_READ_PAYLOAD_PRESERVED",complete_original_error:sdk,archive_chunk_accepted:false}};
 }
 need(sdk.resultType==="complete"&&Array.isArray(sdk.content)&&sdk.content.length===1&&sdk.content[0].type==="text","complete single original native read result");
 const q=JSON.parse(sdk.content[0].text),bytes=B.unb64(q.data_base64),want=Math.min(plan.chunk_bytes,plan.size-offset);
 need(q.path===plan.path&&q.version===plan.version&&q.size===plan.size,"same frozen whole source file");
 need(q.offset===offset&&q.next_offset===offset+want&&bytes.length===want&&q.eof===(offset+want===plan.size),"exact original archive chunk range, length and EOF");
 need(B.sha256(bytes)===q.chunk_sha256,"independent complete archive chunk SHA256");
 return {raw,sdk,chunk:bytes,record:{...base,status:"PASS_COMPLETE_FIXED_ORIGINAL_ARCHIVE_SLICE",bytes:want,next_offset:q.next_offset,chunk_sha256:q.chunk_sha256,eof:q.eof,version:q.version,archive_chunk_accepted:true}};
}