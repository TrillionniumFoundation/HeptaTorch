async function replayFixedActionsQueueEvidence(packet, readBlobRawString) {
 const cache=new Map(),reads=[];let U,T,G;
 async function get(pin,role){
  if(cache.has(pin.blob_sha))return cache.get(pin.blob_sha);
  const raw=await readBlobRawString(pin.blob_sha);if(typeof raw!=="string")throw Error("complete raw string required "+role);
  if(U){const x=U.identity(raw);if(x.bytes!==pin.bytes||x.sha256!==pin.sha256||G.gitBlob(T.encode(raw))!==pin.blob_sha)throw Error("whole source/evidence identity "+role);}
  cache.set(pin.blob_sha,raw);reads.push({role,...pin});return raw;
 }
 const identityRaw=await get(packet.identity,"identity"),utf8Raw=await get(packet.utf8,"UTF8"),gitRaw=await get(packet.git_identity,"Git identity");
 U=new Function(identityRaw)();T=new Function(utf8Raw+"\nreturn createStrictUtf8;")()();G=new Function("return ("+gitRaw+");")()(T);
 for(const [pin,raw]of [[packet.identity,identityRaw],[packet.utf8,utf8Raw],[packet.git_identity,gitRaw]]){const id=U.identity(raw);if(id.bytes!==pin.bytes||id.sha256!==pin.sha256||G.gitBlob(T.encode(raw))!==pin.blob_sha)throw Error("bootstrap source identity");}
 const input=JSON.parse(await get(packet.input,"fixed input")),source=await get(packet.reviewer,"review source"),expected=await get(packet.expected_result,"complete expected result");
 const originals={};
 for(const row of input.complete_evidence){
  let raw="",bytes=0,chars=0;
  for(let i=0;i<row.parts.length;i++){
   const p=row.parts[i];if(p.index!==i||p.byte_offset!==bytes||p.character_offset!==chars)throw Error("contiguous complete evidence parts "+row.key);
   const part=await get(p,row.key+"/part/"+i);
   bytes+=U.identity(part).bytes;chars+=part.length;
   if(p.character_end!==chars)throw Error("character end "+row.key);
   raw+=part;
  }
  const id=U.identity(raw);if(id.bytes!==row.whole.bytes||id.sha256!==row.whole.sha256||(row.whole.blob_sha&&G.gitBlob(T.encode(raw))!==row.whole.blob_sha))throw Error("original complete whole response "+row.key);
  originals[row.key]=raw;
 }
 const result=new Function("return ("+source+");")()(input,originals,U);
 const raw=JSON.stringify(result,null,2)+"\n";
 if(raw!==expected)throw Error("complete deterministic metadata result differs");
 return {schema:"heptatorch.actions.fixed-queue-diagnosis.fresh-replay.v1",status:"PASS_COMPLETE_FIXED_METADATA_ONLY",checks:result.checks,evidence_objects:input.complete_evidence.length,fixed_runs:input.fixed_runs.length,unique_Git_reads:reads.length,read_bytes:reads.reduce((n,r)=>n+r.bytes,0),complete_result:U.identity(raw),complete_readback:reads,original_job_log_API_calls:0,ZIP_or_payload_reads:0,Actions_mutations:0,refs_writes:0,whole_queue_root_cause_proven:false};
}
