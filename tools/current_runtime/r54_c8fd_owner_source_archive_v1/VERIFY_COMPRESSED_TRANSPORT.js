async function verifyOwnerCompressedTransport(index,plan,parts,readBlob,B,N,D,E) {
 const need=(x,m)=>{if(!x)throw Error(m);},eq=(a,b)=>E(a)===E(b),item=plan.artifacts[index];
 need(index===0||index===1,"fixed owner source index");
 need(parts.length===Math.ceil(item.artifact.bytes/plan.part_bytes),"all original parts");
 const whole=new Uint8Array(item.artifact.bytes),report=[];let at=0,calls=0;
 const checkInfo=raw=>{need(raw&&raw.isError===false,"original file_info success");const v=N(raw);need(v.path===item.artifact.path&&v.size===item.artifact.bytes&&v.sha256===item.artifact.sha256&&v.version===item.expected_version,"complete whole version-pinned identity");};
 checkInfo(item.whole_file_info);
 for(let i=0;i<parts.length;i++){
  const row=parts[i],raw=await readBlob(row.envelope.sha);
  need(eq(B.pin(raw),{bytes:row.envelope.bytes,sha256:row.envelope.sha256})&&B.gitsha(raw)===row.envelope.sha,"entire immutable envelope");
  const q=JSON.parse(raw);
  need(q.schema==="r54.c8fd.source-v5.exact-owner-source-payload-readback-part.v1"&&q.part_index===i&&q.part_count===parts.length&&q.offset===at&&row.offset===at&&q.bytes===row.bytes&&q.sha256===row.sha256,"whole ordered part");
  need(eq(q.artifact,item.artifact)&&eq(q.declared_decoded,item.declared_decoded)&&q.expected_version===item.expected_version,"fixed source and declared decoded reference");
  need(q.bytes===Math.min(plan.part_bytes,item.artifact.bytes-at),"whole exact part extent");
  need(eq(q.whole_file_info,i===0?item.whole_file_info:null),"original before file_info");
  const start=at;
  for(const saved of q.raw_complete_read_calls){
   need(saved.response.isError===false&&eq(saved.request,{host:"ai395",path:item.artifact.path,offset:at,limit:plan.chunk_bytes,expected_version:item.expected_version})&&saved.offset===at,"complete original binary request");
   const x=N(saved.response),bytes=D(x.data_base64);
   need(x.path===item.artifact.path&&x.size===item.artifact.bytes&&x.version===item.expected_version&&x.offset===at,"whole fixed binary response");
   need(bytes.length===Math.min(plan.chunk_bytes,item.artifact.bytes-at)&&x.next_offset===at+bytes.length&&B.sha256(bytes)===x.chunk_sha256,"whole original chunk");
   need(x.eof===(x.next_offset===item.artifact.bytes),"exact original EOF");
   whole.set(bytes,at);at=x.next_offset;calls++;
  }
  need(at===start+q.bytes&&B.sha256(whole.subarray(start,at))===q.sha256,"complete part bytes");
  if(i===parts.length-1)checkInfo(q.whole_file_info_after);else need(q.whole_file_info_after===null,"only terminal after identity");
  report.push({part_index:i,offset:start,bytes:q.bytes,sha256:q.sha256,envelope:row.envelope,original_read_calls:q.raw_complete_read_calls.length});
 }
 need(at===whole.length&&calls===Math.ceil(whole.length/plan.chunk_bytes)&&B.sha256(whole)===item.artifact.sha256,"entire original compressed byte stream");
 return {schema:"r54.c8fd.source-v5.owner-source-compressed-transport-complete-actual.v1",status:"PASS_WHOLE_ORIGINAL_COMPRESSED_BYTES_AND_ALL_READ_RECEIPTS",artifact:item.artifact,expected_version:item.expected_version,part_count:parts.length,original_read_calls:calls,parts:report,complete_sha256_recomputed:true,before_after_file_identity_equal:true,exact_EOF:true,declared_decoded:item.declared_decoded,decoded_verified_here:false,models_or_compilation_executed:false,new_H_process_started:false,maximum_single_compressed_buffer_bytes:whole.length};
}