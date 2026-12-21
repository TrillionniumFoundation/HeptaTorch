function createTensor188FiniteProtocol(deps,profile,plan){
"use strict";
const{S,J,Bindings,U,UTF8,Git,Graph}=deps,bind=Bindings({S,J},profile.original_wrapper_profile,plan),eq=S.eq;
const need=(v,m)=>{if(!v)throw Error("Tensor188 finite protocol: "+m);},sha=x=>typeof x==="string"&&/^[0-9a-f]{40}$/.test(x),identity=raw=>({blob_sha:Git.gitBlob(UTF8.encode(raw)),...U.identity(raw)});
const schemas={request:"heptatorch.public.tensor3908.finite-ordered-request.v2",GO:"heptatorch.public.tensor3908.finite-ordered-Root-GO.v2",START:"heptatorch.public.tensor3908.finite-ordered-Root-START.v2"};
function list(members){
 need(Array.isArray(members)&&members.length>=1&&members.length<=184,"one explicit finite nonempty member list");
 for(let i=0;i<members.length;i++)need(Number.isSafeInteger(members[i])&&members[i]>=4&&members[i]<=187&&(i===0||members[i]===members[i-1]+1),"exact ordered contiguous members; no duplicate, gap or expansion");
 return members.slice();
}
function request(value){
 need(value&&value.schema===schemas.request,"finite request schema");
 need(eq(Object.keys(value).sort(),["schema","coordinator_scope","ordered_members","starting_parent","old_execution_status","automatic_retry","automatic_resume"].sort()),"exact explicit finite request fields");
 need(typeof value.coordinator_scope==="string"&&/^[A-Za-z0-9][A-Za-z0-9._-]{0,47}$/.test(value.coordinator_scope)&&value.coordinator_scope.endsWith("-capture-v2"),"bounded separate coordinator scope");
 need(value.old_execution_status==="UNKNOWN"&&value.automatic_retry===false&&value.automatic_resume===false,"old UNKNOWN and no automatic retry/resume");
 return{...value,ordered_members:list(value.ordered_members)};
}
function parent(member,spec,raw){
 const b=bind.bindParent(member,spec,raw);
 need(b.complete_parent.cumulative_members===member&&b.complete_parent.member_ordinal+1===member,"original checkpoint next ordinal is its verified cumulative_members");
 return{member_ordinal:member,next_member:b.complete_parent.cumulative_members,complete_original_parent_binding:b};
}
function GO(value,raw,publications,sourceManifest){
 const r=request(value);
 if(r.starting_parent===null||!publications||publications.single_member===null||publications.coordinator===null)return{status:"HOLD_REAL_PARENT_AND_BOTH_SOURCE_PUBLICATIONS",request:r,complete_GO:null,actual_started:false};
 need(sha(publications.single_member)&&sha(publications.coordinator),"two actual complete source publication commits");
 const p=parent(r.ordered_members[0],r.starting_parent,raw);
 const v={schema:schemas.GO,status:"ROOT_AUTHORIZED_EXPLICIT_FINITE_MEMBER_SEQUENCE",authorization:"ROOT_REVIEWED_TENSOR188_FINITE_CAPTURE_V2",coordinator_scope:r.coordinator_scope,ordered_members:r.ordered_members,starting_next_member:p.next_member,starting_parent:r.starting_parent,coordinator_source_publication:publications.coordinator,single_member_source_publication:publications.single_member,coordinator_source_manifest:S.pin(sourceManifest),single_member_source_manifest:S.pin(profile.single_member_manifest),original_scope_id:profile.original_wrapper_profile.scope_id,original_independent_GO:S.pin(profile.original_wrapper_profile.root_GO),original_plan:S.pin(profile.original_wrapper_profile.complete_original_plan),branch:"hia/continuation-20261215",capture_format:"BOUNDED_GRAPH_V2",previous_failed_segment_publication:profile.previous_failed_segment_publication,previous_failed_segment_status:"FAIL_RETAINED_NOT_RESTARTED",per_member_driver_single_use:true,automatic_retry:false,automatic_resume:false,old_execution_status:"UNKNOWN",public_tensor_qualified:false};
 return{status:"SOURCE_TEMPLATE_REQUIRES_ROOT_PUBLISHED_GO_AND_START",request:r,complete_GO:S.output(v),complete_starting_parent:p,actual_started:false};
}
function START(value,goPin,goPublication){
 need(value&&value.schema===schemas.GO&&sha(goPublication),"entire new GO and actual GO publication");
 return S.output({schema:schemas.START,status:"ROOT_ISSUED_ONE_FINITE_ORDERED_INVOCATION",authorization:value.authorization,coordinator_scope:value.coordinator_scope,ordered_members:value.ordered_members.slice(),starting_next_member:value.starting_next_member,starting_parent:value.starting_parent,complete_GO:S.pin(goPin),GO_publication:goPublication,coordinator_source_publication:value.coordinator_source_publication,single_member_source_publication:value.single_member_source_publication,coordinator_source_manifest:value.coordinator_source_manifest,original_plan:value.original_plan,original_independent_GO:value.original_independent_GO,capture_format:value.capture_format,previous_failed_segment_publication:value.previous_failed_segment_publication,previous_failed_segment_status:value.previous_failed_segment_status,automatic_retry:false,automatic_resume:false,old_execution_status:"UNKNOWN"});
}
function admit(actual,goRaw,startRaw,template){
 need(actual&&sha(actual.GO_publication)&&sha(actual.START_publication)&&sha(actual.expected_head)&&sha(actual.expected_tree),"Root real publications and current expected ref");
 need(actual.authorization==="ROOT_REVIEWED_TENSOR188_FINITE_CAPTURE_V2","separate finite coordinator authorization; old single-member GO is insufficient");
 need(template.complete_GO!==null&&template.status==="SOURCE_TEMPLATE_REQUIRES_ROOT_PUBLISHED_GO_AND_START","complete parent and source binding");
 const go=S.parse(goRaw,S.pin(actual.GO),"complete finite GO");
 need(eq(go,template.complete_GO.value)&&eq(S.pin(actual.GO),template.complete_GO.pin),"exact Root ordered list, complete starting checkpoint and source publications");
 const expected=START(go,actual.GO,actual.GO_publication);
 const start=S.parse(startRaw,S.pin(actual.START),"complete finite START");
 need(eq(start,expected.value)&&eq(S.pin(actual.START),expected.pin),"all new START fields equal explicit new finite scope");
 return{GO:go,START:start,complete_GO:S.pin(actual.GO),complete_START:S.pin(actual.START),Root_GO_publication:actual.GO_publication,Root_START_publication:actual.START_publication,ordered_members:go.ordered_members.slice()};
}
function result(value,member,expectedParent){
 need(value&&value.schema==="heptatorch.public.tensor3908.single-member-driver-result.v2"&&value.status==="PASS_ONE_MANUALLY_SELECTED_MEMBER_CHECKPOINT_AND_PROOF_COMMITTED"&&value.member_ordinal===member,"complete original successful single-member result");
 need(value.old_execution_status==="UNKNOWN"&&value.automatic_retry===false&&value.automatic_member_loop===false&&value.next_member_started===false&&value.public_tensor_qualified===false,"original single-member scope unchanged");
 need(value.confirmation?.status==="PASS_THIS_MEMBER_CHECKPOINT_COMMITTED"&&value.confirmation.member_ordinal===member&&value.release?.status==="RELEASED_LOCAL_MEMBER_AFTER_COMMITTED_CHECKPOINT"&&value.release.member_ordinal===member,"original checkpoint confirmation and member release complete");
 need(eq(value.confirmation.complete_checkpoint,value.complete_next_parent?.checkpoint)&&value.confirmation.publication===value.complete_next_parent?.publication&&value.confirmation.next_member===(member<187?member+1:null),"whole actual confirmation binds exactly this child checkpoint/publication and next ordinal");
 need(sha(value.final_branch_head)&&sha(value.final_branch_tree)&&value.complete_next_parent&&sha(value.complete_next_parent.publication)&&sha(value.complete_next_parent.proof_publication),"real final branch and complete next parent");
 need(value.Root_must_preserve_returned_final_capture===true&&value.final_capture_remote_persistence_claimed===false&&value.final_capture_includes_tail_after_last_commit===true,"returned capture frontier is preserved before advancing");
 need(value.complete_final_capture&&typeof value.complete_final_capture.raw==="string"&&eq(identity(value.complete_final_capture.raw),S.pin(value.complete_final_capture.pin)),"complete returned tail capture body and entire identity");
 Graph.verifyRoot(value.complete_final_capture.raw,value.complete_final_capture.pin);need(value.complete_final_capture.complete_original_typed_capture===null&&value.complete_final_capture.complete_capture_representation?.schema==="heptatorch.public.tensor3908.bounded-capture.v2"&&value.complete_committed_driver_graph?.all_complete_objects_remote_readback===true,"whole graph representation and complete first journal storage; no old giant identity");
 need(Array.isArray(value.complete_publication_summaries)&&eq(value.complete_publication_summaries.map(x=>x.stage),["read-start","phase-a-capture-and-intent","publication-start","checkpoint-and-index","post-publication-proof"]),"all five original commit barriers in exact order");
 need(value.complete_phase_A_capture?.complete_original_capture&&value.complete_phase_B_capture?.complete_original_capture&&value.complete_committed_driver_journal,"both complete phase captures and driver journal referenced");
 need(expectedParent&&expectedParent.checkpoint,"complete accepted preceding parent retained");
 return value.complete_next_parent;
}
return Object.freeze({schemas,request,parent,GO,START,admit,result,list});
}
