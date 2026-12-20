function createTensor3908IndependentBatchCollection(deps){
"use strict";
const {B,token,S,U,sourceManifest,newSourcePublication,templateFactory}=deps,d=B.data(token),plan=d.plan,eq=S.eq;
function need(v,s){if(!v)throw Error("Tensor3908 independent collection: "+s);}
const forbidden=new Set(plan.complete_saved_ZIP_parts.map(r=>r.canonical_base64.blob_sha));
async function review(input,readMetadata){
 need(input&&input.schema==="heptatorch.public.tensor3908.independent-saved188-collection-input.v1"&&input.mode==="REVIEW_PUBLISHED_METADATA_ONLY"&&typeof readMetadata==="function"&&/^[0-9a-f]{40}$/.test(newSourcePublication),"explicit published metadata-only collection");
 need(input.complete_batches.length===188&&/^[0-9a-f]{40}$/.test(input.root_GO_publication),"all188 Root-published checkpoints required");
 const reads=[],checks=[];function check(v,s){need(v,s);checks.push({label:s,pass:true});}
 async function get(p,role){
  S.pin(p);need(p.bytes<=1048576&&!forbidden.has(p.blob_sha),"bounded metadata identity; savedZIP bodies forbidden");
  const raw=await readMetadata({...p});need(typeof raw==="string","complete metadata body "+role);
  const value=S.parse(raw,p,role);reads.push({role,...S.pin(p)});return{raw,value};
 }
 const go=await get(input.root_GO,"independent Root GO"),first=templateFactory(0);
 check(eq(go.value,first.expectedGO(input.scope_id)),"whole new GO and source publication");
 let previous=null,previousRow=null,total=0,parts=0,empty=0,selected=0,selectedBytes=0,metadata=0,opaque=0;
 const results=[];
 for(let i=0;i<188;i++){
  const row=input.complete_batches[i],m=plan.complete_original_members[i];
  check(row.member_ordinal===i&&/^[0-9a-f]{40}$/.test(row.checkpoint_publication)&&/^[0-9a-f]{40}$/.test(row.read_START_publication)&&/^[0-9a-f]{40}$/.test(row.publication_START_publication)&&/^[0-9a-f]{40}$/.test(row.intent_publication),"five explicit real metadata publications "+i);
  const cp=await get(row.checkpoint,"Root checkpoint "+i),c=cp.value;
  check(c.member_ordinal===i&&c.scope_id===input.scope_id&&eq(c.root_GO,input.root_GO)&&eq(c.source_manifest,sourceManifest)&&eq(c.complete_original_plan,d.planPin),"fixed new checkpoint member/source/plan "+i);
  const ix=await get(c.complete_member_index,"complete member index "+i),index=S.inspectIndex(ix.raw,c.complete_member_index,m),p=index.independent_provenance;
  const expectedPrior=i===0?null:S.pin(previousRow.checkpoint),expectedPriorPublication=i===0?null:previousRow.checkpoint_publication;
  check(eq(p.prior_checkpoint,expectedPrior)&&p.prior_publication===expectedPriorPublication&&p.scope_id===input.scope_id&&eq(p.root_GO,input.root_GO)&&eq(p.source_manifest,sourceManifest)&&eq(p.complete_original_plan,d.planPin)&&p.new_source_publication===newSourcePublication,"entire independent member ancestry "+i);
  const request={scope_id:input.scope_id,batch_id:p.batch_id,member_ordinal:i,root_GO:input.root_GO,root_GO_publication:input.root_GO_publication,read_START:p.batch_START,read_START_publication:row.read_START_publication,prior_checkpoint:expectedPrior,prior_publication:expectedPriorPublication,intent:index.complete_durable_intent,intent_publication:row.intent_publication};
  const template=templateFactory(i),start=await get(p.batch_START,"read START "+i),pub=await get(index.publication_START,"publication START "+i);
  check(eq(start.value,template.expectedReadSTART(request))&&eq(pub.value,template.expectedPublicationSTART(request)),"both complete new START bodies "+i);
  const ir=await get(index.complete_durable_intent,"complete prepared intent "+i),intent=S.inspectIntent(ir.raw,index.complete_durable_intent,p,m);
  check(eq(intent.complete_newly_observed_ZIP_receipt,index.complete_newly_observed_ZIP_receipt),"same complete newly measured ZIP receipt "+i);
  const expectedReadPins=[input.root_GO,p.batch_START,...(i===0?[]:[expectedPrior,previous.complete_member_index]),...plan.complete_saved_ZIP_parts.map(q=>q.canonical_base64)];
  const expectedReadLabels=["new-Root-GO","new-read-START",...(i===0?[]:["prior-Root-published-checkpoint","prior-complete-member-index"]),...plan.complete_saved_ZIP_parts.map((q,k)=>"original-saved-ZIP-part-"+k)];
  check(intent.complete_read_journal.complete_IO.length===expectedReadPins.length&&intent.complete_read_journal.complete_IO.every((q,k)=>q.label===expectedReadLabels[k]&&q.blob_sha===expectedReadPins[k].blob_sha&&eq(q.expected,S.pin(expectedReadPins[k]))),"all only expected complete savedZIP input reads recorded "+i);
  check(intent.complete_part_containers.every((q,k)=>{const v=index.complete_verified_container_readbacks[k];return eq(q.container,v.complete_container)&&eq(q.raw_identity,v.complete_raw_identity)&&eq(q.canonical_base64_identity,v.canonical_base64_identity);}),"all captured-new part identities join full readbacks "+i);
  const rebuilt=S.makeCheckpoint(ix.raw,c.complete_member_index,{...S.pin(c.complete_member_index),complete_remote_readback_verified:true},previous?{...previous,checkpoint_identity:S.pin(previousRow.checkpoint)}:null,plan);
  check(rebuilt.raw===cp.raw&&eq(rebuilt.pin,S.pin(row.checkpoint)),"exact complete Root checkpoint reconstruction "+i);
  total+=m.expected_identity.bytes;parts+=m.storage_parts.length;if(m.expected_identity.bytes===0)empty++;
  if(m.role==="selected-original"){selected++;selectedBytes+=m.expected_identity.bytes;}else if(m.role==="receipt-metadata")metadata++;else{check(m.role==="opaque-control-file","only fixed third role "+i);opaque++;}
  results.push({member_ordinal:i,name:m.name,original_identity:m.expected_identity,checkpoint:S.pin(row.checkpoint),checkpoint_publication:row.checkpoint_publication,complete_member_index:S.pin(c.complete_member_index),part_count:m.storage_parts.length,all_original_byte_receipt_fields_verified:true,original_execution_status:"UNKNOWN"});
  previous=c;previousRow=row;
 }
 check(total===51917423&&parts===242&&empty===25&&selected===158&&selectedBytes===33880354&&metadata===18&&opaque===12,"complete unchanged188/242/25 census and roles");
 check(total<=67108864&&plan.complete_original_members.every(m=>m.expected_identity.bytes<=16777216),"unchanged64MiB total and16MiB member limits");
 return{schema:"heptatorch.public.tensor3908.independent-saved188-collection-review.v1",status:"PASS_COMPLETE_NEW_INDEPENDENT_MEMBER_RECEIPT_CHAIN_METADATA_ONLY",source_manifest:sourceManifest,new_source_publication:newSourcePublication,root_GO:input.root_GO,root_GO_publication:input.root_GO_publication,complete_original_plan:d.planPin,complete_new_member_receipts:results,complete_metadata_reads:reads,complete_checks:checks,check_count:checks.length,census:{member_count:188,total_bytes:total,storage_part_references:parts,empty_members:empty,selected_files:selected,selected_bytes:selectedBytes,receipt_metadata:metadata,opaque_control_files:opaque},original_global_failure:plan.original_global_failure,original_execution:{cell:"g16:244",execution_id:"tensor3908-saved188-root-once-01",status:"UNKNOWN"},original_payload_reads_by_this_reviewer:0,ZIP_or_member_decodes_by_this_reviewer:0,original_failure_reclassified:false,nested_archives_decoded:false,native_or_Torch_executed:false,public_tensor_qualified:false};
}
return Object.freeze({review});
}
