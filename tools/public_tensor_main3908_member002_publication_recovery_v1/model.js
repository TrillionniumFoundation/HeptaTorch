function createTensor3908Member002CompletionModel(deps,fixed){
"use strict";
const{S,U,UTF8,Git,J,Bindings}=deps,{profile,plan,wrapperProfile,intent,readStart,publicationStart}=fixed;
const need=(v,m)=>{if(!v)throw Error("Tensor188 member002 readonly completion: "+m);},eq=S.eq,pin=S.pin,sha=v=>typeof v==="string"&&/^[0-9a-f]{40}$/.test(v),bindings=Bindings({S,J},wrapperProfile,plan);
need(profile.member_ordinal===2&&profile.old_B_outcome==="UNKNOWN"&&profile.original_g16_244_outcome==="UNKNOWN","fixed interrupted member002 and both original UNKNOWN outcomes");
const member=plan.complete_original_members[2];
need(plan.complete_original_members.length===188&&plan.census.total_bytes===51917423&&eq(member,intent.complete_original_member)&&member.expected_identity.bytes===12943&&member.storage_parts.length===1,"same complete plan and exactly one saved member002 interval");
need(plan.ZIP_profile.limits.maximum_member_bytes===16777216&&plan.ZIP_profile.limits.maximum_total_expanded_bytes===67108864&&S.bounds.raw_part_bytes===675000&&S.bounds.container_bytes===1048576,"all original byte and storage limits unchanged");
const old=intent.independent_provenance;
need(eq(old.batch_START,profile.original_read_START)&&eq(old.complete_original_plan,profile.original_plan)&&eq(old.source_manifest,profile.original_runtime_manifest)&&eq(intent.complete_part_containers[0].container,profile.existing_container),"all complete original A dependencies");
need(eq(readStart.complete_original_member,member)&&eq(readStart.prior_checkpoint,profile.parent.checkpoint)&&readStart.prior_publication===profile.parent.publication&&eq(publicationStart.read_START,profile.original_read_START)&&eq(publicationStart.complete_durable_intent,profile.original_intent)&&publicationStart.intent_publication===profile.old_A_intent_publication,"published A and interrupted B START complete joins");
function GO(sourceManifest,publication){
 if(publication===null)return{status:"HOLD_REAL_RECOVERY_SOURCE_PUBLICATION",complete_GO:null,actual_started:false};
 need(sha(publication),"real new source publication");pin(sourceManifest);
 return S.output({schema:"heptatorch.public.tensor3908.member002-completion-GO.v1",status:"ROOT_GO_NEW_STORED_BYTES_COMPLETION_ONLY",authorization:"ROOT_REVIEWED_TENSOR3908_MEMBER002_READONLY_COMPLETION_V1",scope_id:profile.recovery_scope,member_ordinal:2,source_manifest:pin(sourceManifest),source_publication:publication,old_driver_publication:profile.old_driver_publication,old_A_intent:profile.original_intent,old_A_intent_publication:profile.old_A_intent_publication,old_B_publication_START:profile.original_publication_START,old_B_publication_START_publication:profile.old_B_publication_START_publication,old_B_outcome:"UNKNOWN",original_g16_244_outcome:"UNKNOWN",complete_original_plan:profile.original_plan,complete_original_member:member,existing_container:profile.existing_container,existing_index:profile.existing_index,forbidden_old_checkpoint:profile.forbidden_old_checkpoint,parent:profile.parent,new_source_does_not_reenter_original_A_or_B:true,old_guard_reused:false,old_wanted_body_CREATE:false,original_ZIP_reads:0,member_DEFLATE_calls:0,automatic_retry:false,public_tensor_qualified:false});
}
function START(go,goPin,publication){
 need(go?.schema==="heptatorch.public.tensor3908.member002-completion-GO.v1"&&sha(publication),"new exact GO publication");
 return S.output({schema:"heptatorch.public.tensor3908.member002-completion-START.v1",status:"ROOT_START_ONE_NEW_STORED_BYTES_COMPLETION",scope_id:profile.recovery_scope,member_ordinal:2,complete_GO:pin(goPin),GO_publication:publication,source_manifest:go.source_manifest,source_publication:go.source_publication,old_A_intent:profile.original_intent,old_B_publication_START:profile.original_publication_START,old_B_outcome:"UNKNOWN",original_g16_244_outcome:"UNKNOWN",old_guard_reused:false,old_wanted_body_CREATE:false,original_ZIP_reads:0,member_DEFLATE_calls:0,automatic_retry:false});
}
function admit(actual,goRaw,startRaw,manifest,publication){
 need(actual&&actual.authorization==="ROOT_REVIEWED_TENSOR3908_MEMBER002_READONLY_COMPLETION_V1"&&sha(actual.GO_publication)&&sha(actual.START_publication),"one separate new completion authorization");
 const expected=GO(manifest,publication);need(expected.complete_GO!==null&&expected.pin,"real published source before actual");
 const go=S.parse(goRaw,pin(actual.GO),"complete new recovery GO");need(eq(go,expected.value)&&eq(pin(actual.GO),expected.pin),"every complete new GO field exact");
 const expectedStart=START(go,actual.GO,actual.GO_publication),start=S.parse(startRaw,pin(actual.START),"complete new recovery START");
 need(eq(start,expectedStart.value)&&eq(pin(actual.START),expectedStart.pin),"every complete new START field exact");
 return{go,start,GO:pin(actual.GO),START:pin(actual.START),GO_publication:actual.GO_publication,START_publication:actual.START_publication};
}
function forbidOldCreate(p){
 pin(p);need(![profile.existing_container,profile.existing_index,profile.forbidden_old_checkpoint,profile.original_intent,profile.original_read_START,profile.original_publication_START].some(x=>x.blob_sha===p.blob_sha),"no CREATE of any old original wanted body");return p;
}
function newCheckpoint(base,verificationPin,admitted){
 need(eq(base.pin,profile.forbidden_old_checkpoint),"exact original whole checkpoint beforeimage only, never created");
 const recovery={schema:"heptatorch.public.tensor3908.member002-checkpoint-recovery-provenance.v1",status:"PASS_NEW_STORED_BYTES_VERIFICATION_OLD_B_STILL_UNKNOWN",scope_id:profile.recovery_scope,new_GO:admitted.GO,new_START:admitted.START,new_GO_publication:admitted.GO_publication,new_START_publication:admitted.START_publication,new_source_manifest:admitted.go.source_manifest,new_source_publication:admitted.go.source_publication,complete_new_verification:pin(verificationPin),complete_old_A_intent:profile.original_intent,old_A_intent_publication:profile.old_A_intent_publication,complete_old_B_publication_START:profile.original_publication_START,old_B_publication_START_publication:profile.old_B_publication_START_publication,old_B_outcome:"UNKNOWN",original_B_return_reconstructed:false,original_B_tool_history_reconstructed:false,original_g16_244_outcome:"UNKNOWN",old_guard_reused:false,old_wanted_body_CREATE:false,original_ZIP_reads:0,member_DEFLATE_calls:0,existing_container:profile.existing_container,existing_index:profile.existing_index,uncreated_original_checkpoint_beforeimage:profile.forbidden_old_checkpoint};
 const out=S.output({...base.value,publication_recovery:recovery});
 need(out.pin.blob_sha!==base.pin.blob_sha&&eq(Object.keys(out.value).sort(),[...Object.keys(base.value),"publication_recovery"].sort()),"new complete provenance changes only explicit checkpoint extension");
 for(const key of Object.keys(base.value))need(eq(out.value[key],base.value[key]),"all original checkpoint fields unchanged "+key);
 forbidOldCreate(out.pin);return out;
}
function confirm(spec,raws,newCheckpointRaw,indexRaw){
 need(raws.checkpoint===newCheckpointRaw&&raws.member_index===indexRaw,"entire new checkpoint and original stored index exact before next member");
 const bound=bindings.bindParent(3,spec,raws),cp=bound.complete_parent;
 need(cp.publication_recovery?.schema==="heptatorch.public.tensor3908.member002-checkpoint-recovery-provenance.v1"&&cp.publication_recovery.old_B_outcome==="UNKNOWN"&&cp.publication_recovery.scope_id===profile.recovery_scope,"explicit recovery extension survives exact original parent admission");
 return bound;
}
return Object.freeze({GO,START,admit,forbidOldCreate,newCheckpoint,confirm,member,original_provenance:old,bindings});
}
