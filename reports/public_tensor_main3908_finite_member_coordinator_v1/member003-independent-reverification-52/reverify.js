async function reverifyTensorMember3Saved52(input,D){
"use strict";
const {U,T,G,J,S,rawCodec}=D,checks=[];
function need(ok,label){if(!ok)throw Error("Tensor member3 independent reverification: "+label);checks.push(label);}
function whole(raw,p,label){need(typeof raw==="string"&&G(raw)===p.blob_sha&&S.eq(U.identity(raw),{bytes:p.bytes,sha256:p.sha256}),label+" entire Git/bytes/SHA");const j=J(raw);need(j.stats.complete_parse&&j.stats.duplicate_keys_rejected&&j.stats.all_unsafe_numeric_lexemes_preserved,label+" entire lossless JSON");return j.value;}
need(input.schema==="heptatorch.tensor3908.member003.saved-reverification-input.v1"&&input.scope==="tensor3908-member003-independent-reverification-52","fixed new readonly verification scope");
need(input.failed_scope==="tensor3908-segment-003-006-v1"&&input.failed_scope_status==="FAILED_THIS_NEW_SCOPE"&&input.restart_failed_scope===false,"preserve real failed execution");
need(input.checkpoint_commit==="9501db249b7d6e19997976a8b9c8419ca9e80794"&&input.checkpoint_tree==="bdd760803a3e59b5a9771a41bb8e5f9406cfe320"&&input.proof_commit==="b73389f69953c07c9472d8e896a120c935f36a71","fixed original publications");
const cp=whole(D.saved.checkpoint.raw,input.checkpoint,"checkpoint"),ix=whole(D.saved.index.raw,input.index,"index"),proof=whole(D.saved.post_proof.raw,input.post_proof,"post proof"),plan=whole(D.planRaw,input.plan,"original plan");
need(plan.complete_original_members.length===188,"complete unchanged original188 plan");
const m=plan.complete_original_members[3];
need(S.eq(m,ix.complete_original_member)&&m.ordinal===3&&m.expected_identity.bytes===13764&&m.expected_identity.sha256==="aa31a36066124825cc63668e1d2d780fd5aebdc5a5e206400b81f777f69d75d7","complete original member3 equality");
S.inspectIndex(D.saved.index.raw,input.index,m,ix.independent_provenance);
need(cp.member_ordinal===3&&cp.cumulative_members===4&&cp.cumulative_expanded_bytes===48660&&S.eq(cp.complete_member_index,input.index),"checkpoint/index cumulative join");
need(cp.status==="PASS_NEW_INDEPENDENT_BATCH_ROOT_CHECKPOINT"&&cp.original_execution_status==="UNKNOWN"&&cp.public_tensor_qualified===false&&cp.old_guard_reused===false,"original g16 UNKNOWN and byte-only checkpoint unchanged");
need(cp.prior_checkpoint.blob_sha==="a640c23363b3b6fb4e44fa459d2087c51faf0f8a"&&cp.prior_publication==="09139fdee07397ab172b07bc658c2d4bd6b0301a","exact original member2 parent");
need(proof.commit===input.checkpoint_commit&&proof.tree===input.checkpoint_tree&&proof.status==="PASS_FROM_COMPLETE_ORIGINAL_ROOT_PUBLICATION_RESULT","saved original postproof commit/tree");
need(S.eq(proof.checkpoint,{path:input.directory+"/checkpoint.json",...input.checkpoint})&&S.eq(proof.complete_index,{path:input.directory+"/complete-index.json",...input.index}),"complete postproof target paths and identities");
need(m.storage_parts.length===1&&ix.complete_verified_container_readbacks.length===1,"exact one original part");
const interval=m.storage_parts[0],expected=ix.complete_verified_container_readbacks[0],path=input.directory+"/member-containers/container-000.json";
need(interval.index===0&&interval.start===0&&interval.end===13764&&expected.complete_container.blob_sha==="015c55bed0e4b725c8a7b11ab407df272613664e","exact original interval and pinned container");
need(expected.complete_container.bytes===21443&&expected.complete_container.bytes<=S.bounds.container_bytes&&m.expected_identity.bytes<=S.bounds.member_bytes,"original unchanged bounds");
need(proof.all_original_published_files.some(x=>S.eq(x,{path,...expected.complete_container})),"original complete publication roster binds container");
const container=await D.readPublishedFile(path,input.checkpoint_commit,expected.complete_container);
need(G(container)===expected.complete_container.blob_sha&&S.eq(U.identity(container),{bytes:expected.complete_container.bytes,sha256:expected.complete_container.sha256}),"new full payload read byte extent/SHA/Git");
const part=S.inspectPart(container,expected.complete_container,ix.independent_provenance,m,interval);
need(S.eq(part.complete_raw_identity,expected.complete_raw_identity)&&S.eq(part.canonical_base64_identity,expected.canonical_base64_identity),"unchanged storage inspector canonical reconstruction");
const bytes=part.bytes,sha=U.digest(bytes),crc=rawCodec.crc32(bytes);
need(bytes.length===13764&&sha===m.expected_identity.sha256&&crc===2821016253&&crc===m.complete_producer_ZIP_metadata.crc32,"new complete original byte SHA/CRC");
need(part.start===0&&part.end===bytes.length&&part.index===0&&bytes.length===interval.end,"full original member EOF");
const cumulative=plan.complete_original_members.slice(0,4).reduce((s,x)=>s+x.expected_identity.bytes,0);
need(cumulative===48660&&cumulative<=S.bounds.total_expanded_bytes,"original first4 byte total");
const parent={checkpoint:input.checkpoint,checkpoint_path:input.directory+"/checkpoint.json",publication:input.checkpoint_commit,tree:input.checkpoint_tree,member_index:input.index,member_index_path:input.directory+"/complete-index.json",post_ref_proof:input.post_proof,proof_publication:input.proof_commit};
const request={schema:"heptatorch.public.tensor3908.finite-ordered-request.v1",coordinator_scope:"tensor3908-segment-004-004-v1",ordered_members:[4],starting_parent:parent,old_execution_status:"UNKNOWN",automatic_retry:false,automatic_resume:false};
const next=await D.bindNextParent(request,{checkpoint:D.saved.checkpoint.raw,member_index:D.saved.index.raw,post_ref_proof:D.saved.post_proof.raw});
need(next.status==="SOURCE_TEMPLATE_REQUIRES_ROOT_PUBLISHED_GO_AND_START"&&next.actual_started===false&&next.complete_starting_parent.next_member===4,"original unchanged next-parent binder");
return{schema:"heptatorch.tensor3908.member003.saved-reverification-result.v1",status:"PASS_NEW_READONLY_SAVED_MEMBER3_BYTE_REVERIFICATION",scope:input.scope,complete_input:input,checks,check_count:checks.length,complete_original_member:m,container:{path,commit:input.checkpoint_commit,...expected.complete_container},complete_verified_byte_identity:{bytes:bytes.length,sha256:sha,crc32:crc},independently_verified_saved_members:4,cumulative_original_bytes:cumulative,complete_next_parent:parent,complete_source_only_next_template:next,failed_scope:input.failed_scope,failed_scope_status:"FAILED_THIS_NEW_SCOPE",old_g16_status:"UNKNOWN",original_driver_capture_recovered:false,original_driver_return_reconstructed:false,coordinator_completed_member_count:0,new_driver_invocations:0,new_ZIP_reads:0,new_ZIP_inflations:0,new_native_or_Torch_runs:0,member4_started:false,actual_GO_or_START_published:false,public_tensor_qualified:false,next_execution_requires_capture_v2:true};
}
