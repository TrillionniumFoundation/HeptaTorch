function createTensor3908RootPhaseBindings(deps,profile,plan){
"use strict";
const {S,J}=deps,eq=S.eq,parents=new WeakSet();
function seal(v){if(v&&typeof v==="object"&&!Object.isFrozen(v)){for(const x of Object.values(v))seal(x);Object.freeze(v);}return v;}
const need=(v,s)=>{if(!v)throw Error("Tensor188 Root bindings: "+s);};
const commit=x=>typeof x==="string"&&/^[0-9a-f]{40}$/.test(x),prefix="reports/public_tensor3908_saved188_independent_batches_actual_v1";
function parsed(raw,p,label){return S.parse(raw,S.pin(p),label);}
function directory(n){return prefix+"/member-"+String(n).padStart(3,"0");}
function official(row,kind){
 need(row&&row.kind===kind&&row.event,"complete original official role");
 const e=row.event;need(e.tool==="mcp__codex_apps__github_fetch"&&e.return_present===true&&e.throw_present===false&&Number.isSafeInteger(e.ordinal),"original successful read-only tool observation");
 need(e.complete_response&&e.complete_response.isError===false,"original official response has no tool error");
 const s=e.complete_response.structuredContent;
 need(s&&typeof s.content==="string"&&s.structuredContent&&s.structuredContent.content===s.content,"both complete original official JSON representations equal");
 const r=J(s.content);need(r.stats.complete_parse&&r.stats.duplicate_keys_rejected&&r.stats.all_unsafe_numeric_lexemes_preserved,"complete lossless official JSON");
 need(typeof e.complete_request?.url==="string","complete original read request");
 return{value:r.value,url:e.complete_request.url,ordinal:e.ordinal};
}
function bindParent(member,spec,raws){
 need(Number.isSafeInteger(member)&&member>=1&&member<=188,"remaining single member boundary or completed188 boundary");
 need(spec&&commit(spec.publication)&&commit(spec.proof_publication)&&raws,"real published prior checkpoint and post-publication proof");
 need(eq(Object.keys(spec).sort(),["checkpoint","checkpoint_path","publication","tree","member_index","member_index_path","post_ref_proof","proof_publication"].sort()),"complete exact parent specification");
 const cp=parsed(raws.checkpoint,spec.checkpoint,"complete parent checkpoint"),index=S.inspectIndex(raws.member_index,spec.member_index,plan.complete_original_members[member-1]),proof=parsed(raws.post_ref_proof,spec.post_ref_proof,"complete Root post-publication proof");
 const cpPath=directory(member-1)+"/checkpoint.json",indexPath=directory(member-1)+"/complete-index.json";
 need(spec.checkpoint_path===cpPath&&spec.member_index_path===indexPath,"exact preceding member paths");
 need(cp.schema===S.schemas.CHECKPOINT&&cp.status==="PASS_NEW_INDEPENDENT_BATCH_ROOT_CHECKPOINT"&&cp.member_ordinal===member-1&&cp.cumulative_members===member,"no skipped or incomplete preceding member");
 need(cp.scope_id===profile.scope_id&&eq(cp.root_GO,profile.root_GO)&&eq(cp.source_manifest,profile.runtime_manifest)&&eq(cp.complete_original_plan,profile.complete_original_plan),"parent binds exact scope, GO, source and original plan");
 need(cp.cumulative_expanded_bytes===plan.complete_original_members.slice(0,member).reduce((n,m)=>n+m.expected_identity.bytes,0),"complete original cumulative byte count");
 need(cp.all_new_batch_outputs_durably_published===true&&cp.original_execution_status==="UNKNOWN"&&cp.old_guard_reused===false&&cp.public_tensor_qualified===false,"checkpoint preserves old UNKNOWN and byte-only scope");
 need(eq(cp.complete_member_index,S.pin(spec.member_index)),"entire preceding index identity");
 const pm=plan.complete_original_members[member-1],ip=index.independent_provenance;
 need(index.status==="PASS_NEW_INDEPENDENT_MEMBER_BYTES_ONLY"&&eq(index.complete_original_member,pm)&&eq(index.complete_readback_identity,pm.expected_identity)&&index.complete_readback_crc32===pm.complete_producer_ZIP_metadata.crc32,"complete original prior member identity and CRC");
 need(ip.scope_id===cp.scope_id&&ip.member_ordinal===cp.member_ordinal&&eq(ip.root_GO,cp.root_GO)&&eq(ip.source_manifest,cp.source_manifest)&&eq(ip.complete_original_plan,cp.complete_original_plan)&&eq(ip.batch_START,cp.batch_START)&&eq(index.publication_START,cp.publication_START)&&eq(index.complete_durable_intent,cp.complete_durable_intent)&&eq(ip.prior_checkpoint,cp.prior_checkpoint)&&ip.prior_publication===cp.prior_publication,"all original checkpoint/index provenance joins");
 need(index.all_new_container_texts_read_back===true&&index.all_original_member_bytes_and_EOF_verified===true&&index.original_execution_status==="UNKNOWN","entire original index verified");
 need(proof.schema==="heptatorch.public.tensor3908.member-post-publication-path-receipt.v1"&&proof.status==="PASS_FROM_COMPLETE_ORIGINAL_ROOT_PUBLICATION_RESULT","Root complete original post-publication proof schema/status");
 need(proof.commit===spec.publication&&proof.tree===spec.tree&&commit(proof.tree)&&commit(proof.parent)&&commit(proof.parent_tree)&&proof.branch==="hia/continuation-20261215","actual checkpoint commit/tree/parent/branch");
 need(proof.original_publisher_status==="PASS_PUBLISHED_AND_COMPLETE_TREE_VERIFIED"&&proof.complete_original_tree_delta_status==="PASS_EXACT_REQUESTED_TREE_DELTA"&&proof.original_root_head_advanced_after_full_ref_readback===true&&proof.original_all_unrelated_tree_branches_preserved===true,"Root verified complete tree delta and post-ref");
 need(proof.derived_after_publication===true&&proof.new_actual_member_invocations===0&&proof.original_tool_calls_repeated===0&&proof.original_g16_244_outcome==="UNKNOWN","proof was derived from original stored metadata only");
 need(eq(proof.checkpoint,{path:cpPath,...S.pin(spec.checkpoint)})&&eq(proof.complete_index,{path:indexPath,...S.pin(spec.member_index)}),"proof complete target identities");
 need(Array.isArray(proof.all_original_published_files)&&new Set(proof.all_original_published_files.map(x=>x.path)).size===proof.all_original_published_files.length,"all original published paths unique");
 for(const target of [proof.checkpoint,proof.complete_index])need(proof.all_original_published_files.some(x=>eq(x,target)),"target included in original full publication roster");

 const rows=proof.complete_original_selected_official_tool_events;
 need(Array.isArray(rows)&&rows.length===3,"exact three complete original publication reads");
 const tree=official(rows[0],"complete-official-member-directory-response"),co=official(rows[1],"complete-official-commit-response"),ref=official(rows[2],"complete-official-post-ref-response");
 need(tree.ordinal<co.ordinal&&co.ordinal<ref.ordinal,"original directory, commit, post-ref observation order");
 const base="https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/";
 need(commit(tree.value.sha)&&tree.url===base+"trees/"+tree.value.sha&&tree.value.truncated===false&&Array.isArray(tree.value.tree),"entire exact member directory");
 need(new Set(tree.value.tree.map(x=>x.path)).size===tree.value.tree.length,"unique complete directory entries");
 for(const [path,pin]of [["checkpoint.json",spec.checkpoint],["complete-index.json",spec.member_index]]){
  const r=tree.value.tree.find(x=>x.path===path);need(r&&r.mode==="100644"&&r.type==="blob"&&r.sha===pin.blob_sha&&r.size===pin.bytes,"original directory target byte length and Git identity");
 }
 need(co.url===base+"commits/"+spec.publication&&co.value.sha===spec.publication&&co.value.tree.sha===proof.tree&&co.value.parents.length===1&&co.value.parents[0].sha===proof.parent,"complete original commit binds tree and parent");
 need(ref.url===base+"ref/heads/"+proof.branch&&ref.value.ref==="refs/heads/"+proof.branch&&ref.value.object.type==="commit"&&ref.value.object.sha===spec.publication,"successful complete original post-ref confirms checkpoint commit");
 if(member===1)need(eq(spec,profile.first_parent),"first member binds exactly the real published member0 checkpoint and proof");
 const bound=seal({member_ordinal:member,prior_checkpoint:S.pin(spec.checkpoint),prior_publication:spec.publication,complete_parent:cp,complete_prior_index:index,complete_post_ref_proof:proof,complete_parent_spec:spec,original_execution_status:"UNKNOWN",parent_gate:"PASS_COMPLETE_PUBLISHED_PREVIOUS_CHECKPOINT"});parents.add(bound);return bound;
}
function requestBase(member,parent,batchId){
 need(parent&&parents.has(parent)&&parent.parent_gate==="PASS_COMPLETE_PUBLISHED_PREVIOUS_CHECKPOINT"&&parent.member_ordinal===member,"accepted complete preceding checkpoint");
 need(typeof batchId==="string"&&/^[A-Za-z0-9][A-Za-z0-9._-]{0,95}$/.test(batchId),"explicit per-member batch ID");
 return{scope_id:profile.scope_id,batch_id:batchId,member_ordinal:member,root_GO:profile.root_GO,root_GO_publication:profile.root_GO_publication,prior_checkpoint:parent.prior_checkpoint,prior_publication:parent.prior_publication};
}
function readTemplate(batch,member,parent,batchId,goRaw){
 const base=requestBase(member,parent,batchId),go=parsed(goRaw,profile.root_GO,"entire original independent Root GO");
 need(eq(go,batch.expectedGO(profile.scope_id)),"unchanged original GO complete body");
 const value=batch.expectedReadSTART(base),out=S.output(value);
 return{schema:"heptatorch.public.tensor3908.Root-read-source-template.v1",status:"SOURCE_TEMPLATE_ROOT_MUST_PUBLISH_START",member_ordinal:member,complete_read_START:out,request:{...base,mode:"prepare-one-new-independent-member",read_START:out.pin,read_START_publication:null},intent:null,publication_START:null,next_checkpoint:null,actual_phase_A:false,actual_phase_B:false};
}
function bindReadSTART(batch,template,raw,pin,publication){
 need(commit(publication)&&eq(S.pin(pin),template.complete_read_START.pin),"actual published exact read START");
 const value=parsed(raw,pin,"Root-published read START");need(eq(value,template.complete_read_START.value),"all read START fields equal SOURCE template");
 const request={...template.request,read_START:S.pin(pin),read_START_publication:publication};
 need(eq(value,batch.expectedReadSTART(request)),"unchanged receiver complete read START contract");
 return request;
}
function bindIntent(batch,request,raw,pin,publication,preparedValue){
 need(commit(publication),"actual intent publication");const m=plan.complete_original_members[request.member_ordinal];
 const intent=parsed(raw,pin,"complete Root-published prepared intent"),p=intent.independent_provenance;
 S.inspectIntent(raw,pin,p,m);
 need(p.scope_id===request.scope_id&&p.batch_id===request.batch_id&&p.member_ordinal===request.member_ordinal&&eq(p.root_GO,request.root_GO)&&eq(p.batch_START,request.read_START)&&eq(p.prior_checkpoint,request.prior_checkpoint)&&p.prior_publication===request.prior_publication&&eq(p.source_manifest,profile.runtime_manifest)&&eq(p.complete_original_plan,profile.complete_original_plan)&&p.new_source_publication===profile.runtime_publication,"entire real intent binds this read START and parent");
 if(preparedValue!==null){
  need(preparedValue.status==="PREPARED_ONE_MEMBER_ROOT_MUST_CAPTURE_AND_PUBLISH_INTENT"&&preparedValue.complete_intent.raw===raw&&eq(preparedValue.complete_intent.pin,S.pin(pin))&&preparedValue.original_ZIP_complete_reads===1&&preparedValue.original_member_decodes===1&&preparedValue.old_execution_status==="UNKNOWN","intent exactly equals captured original Phase A return");
 }
 const base={...request,mode:"publish-one-new-independent-captured-member",intent:S.pin(pin),intent_publication:publication};
 return{schema:"heptatorch.public.tensor3908.Root-publication-source-template.v1",status:"SOURCE_TEMPLATE_ROOT_MUST_PUBLISH_PUBLICATION_START",complete_intent:intent,complete_publication_START:S.output(batch.expectedPublicationSTART(base)),request:{...base,publication_START:null,publication_START_publication:null},actual_phase_B:false};
}
function bindPublicationSTART(batch,template,raw,pin,publication){
 need(commit(publication)&&eq(S.pin(pin),template.complete_publication_START.pin),"actual published exact publication START");
 const value=parsed(raw,pin,"Root-published publication START");need(eq(value,template.complete_publication_START.value),"all publication START fields equal original expected body");
 const request={...template.request,publication_START:S.pin(pin),publication_START_publication:publication};
 need(eq(value,batch.expectedPublicationSTART(request)),"unchanged receiver complete publication START contract");return request;
}
return Object.freeze({bindParent,readTemplate,bindReadSTART,bindIntent,bindPublicationSTART,directory});
}
