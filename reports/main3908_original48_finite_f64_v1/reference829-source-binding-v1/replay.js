async function replayMain3908F64Reference829Source(packet,readBlobRawString){
"use strict";
const cache=new Map(),rows=[];let checked=0;
function need(v,m){checked++;if(!v)throw Error("F64 reference829 complete SOURCE replay: "+m);}
need(packet.schema==="heptatorch.main3908.finite-F64.reference829.SOURCE-replay-input.v1"&&packet.actual_original_payload_reads_allowed===false&&packet.actual_execution_allowed===false,"fixed SOURCE-only replay packet");
const identityRaw=await readBlobRawString(packet.identity.blob_sha),U=new Function(identityRaw)();
const utf8Raw=await readBlobRawString(packet.utf8.blob_sha),UTF8=new Function(utf8Raw+"\nreturn createStrictUtf8;")()();
const gitRaw=await readBlobRawString(packet.git_identity.blob_sha),G=new Function("return ("+gitRaw+");")()(UTF8);
const git=raw=>G.gitBlob(UTF8.encode(raw));
function same(a,b){return a&&b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;}
function verify(raw,p,role){need(typeof raw==="string"&&same({blob_sha:git(raw),...U.identity(raw)},p),"entire Git/SHA/bytes "+role);}
for(const[role,p,raw]of[["identity",packet.identity,identityRaw],["utf8",packet.utf8,utf8Raw],["git_identity",packet.git_identity,gitRaw]]){verify(raw,p,role);cache.set(p.blob_sha,{pin:p,raw});rows.push({role,...p});}
async function read(p,role){
 need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=2097152&&/^[0-9a-f]{64}$/.test(p.sha256),"bounded complete SOURCE/metadata pin "+role);
 if(cache.has(p.blob_sha)){const v=cache.get(p.blob_sha);need(same(v.pin,p),"exact complete pin reuse "+role);return v.raw;}
 const raw=await readBlobRawString(p.blob_sha);verify(raw,p,role);cache.set(p.blob_sha,{pin:p,raw});rows.push({role,...p});return raw;
}
const parseJSON=new Function(await read(packet.lossless,"lossless"))();
const generatorRaw=await read(packet.generator,"complete-generator"),inputRaw=await read(packet.fixed_input,"complete-fixed-input"),I=parseJSON(inputRaw).value;
for(const row of I.complete_inputs)I[row.role]={pin:row.pin,raw:await read(row.pin,"complete-fixed/"+row.role)};
const generate=new Function(generatorRaw+"\nreturn bindMain3908FiniteF64Reference829Source;")();
const generated=generate(I,U,parseJSON,git),proofRaw=JSON.stringify(generated.proof,null,2)+"\n";
const expectedProofRaw=await read(packet.expected_complete_proof,"complete-expected-derivation");
need(proofRaw===expectedProofRaw,"entire generator proof byte equality");
need(generated.files.length===4&&packet.complete_afterimages.length===4,"four complete production successors");
for(let i=0;i<4;i++){
 const f=generated.files[i],p=packet.complete_afterimages[i];
 need(f.role===p.role&&f.path===p.path&&same(f,p),"exact generated production identity "+f.role);
 need(f.raw===await read(p,"complete-after/"+f.role),"entire generated afterimage byte equality "+f.role);
}
const reviewRaw=await read(packet.pending_review,"complete-pending-review"),pendingPacketRaw=await read(packet.pending_packet,"complete-pending-review-input"),pendingPacket=parseJSON(pendingPacketRaw).value;
const pendingSources=[pendingPacket.loader,pendingPacket.pending_input,...pendingPacket.complete_loader_source_map.map(x=>x.pin)],allowed=new Map(pendingSources.map(p=>[p.blob_sha,p]));
const review=new Function(reviewRaw+"\nreturn reviewMain3908F64Reference829PendingSource;")();
const pendingResult=await review(pendingPacket,U,git,async sha=>{const p=allowed.get(sha);need(!!p,"pending callback cannot follow an arbitrary receipt/payload locator");return read(p,"pending-SOURCE/"+sha);});
const pendingRaw=JSON.stringify(pendingResult,null,2)+"\n",expectedPendingRaw=await read(packet.expected_complete_pending_review,"complete-expected-pending-review");
need(pendingRaw===expectedPendingRaw,"entire real loader pending result byte equality");
need(generated.proof.actual_original_payload_reads===0&&generated.proof.actual_STARTs===0&&pendingResult.actual_original_payload_reads===0&&pendingResult.actual_claims===0&&pendingResult.actual_STARTs===0,"no actual original payload/claim/START");
const result={
 schema:"heptatorch.main3908.finite-F64.reference829.complete-SOURCE-replay.v1",
 status:"PASS_COMPLETE_SOURCE_REPLAY_REAL829_BOUND_ACTUAL_AUTHORIZATION_PENDING",
 derivation_checks:generated.proof.source_checks,
 original_receipt_predicate_checks:generated.proof.original_receipt_predicate_checks,
 complete_forward_and_reverse_edits:generated.proof.complete_forward_and_reverse_edits.length,
 pending_SOURCE_checks:pendingResult.source_checks,
 complete_derivation_identity:U.identity(proofRaw),
 complete_pending_review_identity:U.identity(pendingRaw),
 complete_read_roster:rows,
 unique_complete_reads:rows.length,
 complete_read_bytes:rows.reduce((n,r)=>n+r.bytes,0),
 complete_original_reference_receipt:generated.proof.complete_actual_reference829_receipt,
 complete_actual_receipt_publication:generated.proof.complete_reference_publication,
 actual_original_payload_reads:0,
 actual_log_or_archive_reads:0,
 old_full_preparation_reruns:0,
 actual_IO_claims:0,
 actual_STARTs:0,
 actual_comparisons:0,
 actual_native_or_Torch_calls:0,
 global_qualification:"HOLD",
 refs_written:false,
 replay_checks:checked
};
cache.clear();return result;
}
