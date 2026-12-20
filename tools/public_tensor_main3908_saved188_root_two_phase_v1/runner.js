function createTensor3908RootTwoPhaseRunner(deps,profile,plan,prepared){
"use strict";
const {Bindings,Phase,S,Factor}=deps,bind=Bindings({S,J:deps.J},profile,plan),opened=new Set(),sessions=new Map();
const need=(v,s)=>{if(!v)throw Error("Tensor188 Root runner: "+s);};
function open(member,parentSpec,parentRaw,goRaw,environment,authorization){
 need(Number.isSafeInteger(member)&&member>=1&&member<=187&&!opened.has(member),"one retained Root member object per prepared source session");
 const parent=bind.bindParent(member,parentSpec,parentRaw);
 need((authorization===null&&deps.wrapperPublication===null)||(authorization&&authorization.wrapper_source_publication===deps.wrapperPublication),"wrapper publication exactly bound by complete source preparation");
 let engine=Phase(deps,environment,{scope_id:profile.scope_id,member_ordinal:member,wrapper_source_publication:authorization?.wrapper_source_publication??null,authorization:authorization?.authorization??null,
  runtime_publication:profile.runtime_publication,runtime_manifest:profile.runtime_manifest,root_capture:profile.root_capture,root_capture_publication:profile.root_capture_publication,capture_storage:profile.capture_storage,capture_storage_publication:profile.capture_storage_publication,complete_parent_checkpoint:parent.prior_checkpoint,complete_parent_post_ref_proof:S.pin(parentSpec.post_ref_proof),old_g16_244_status:"UNKNOWN"});
 let batch=prepared.openBatch(member,engine.environment);engine.attach(batch);opened.add(member);
 const batchId="tensor3908-independent188-member-"+String(member).padStart(3,"0"),template=bind.readTemplate(batch,member,parent,batchId,goRaw);
 let readRequest=null,pubTemplate=null,pubRequest=null,phaseA=null,phaseB=null,finished=false,released=false;
 const storageEvents=[];let storageBlocked=false;
 function live(){need(!released&&!storageBlocked,"retained member capture and no unresolved evidence storage failure");}
 function bindRead(raw,pin,publication){live();need(readRequest===null,"one exact read START binding");readRequest=bind.bindReadSTART(batch,template,raw,pin,publication);return readRequest;}
 async function runRead(){live();need(readRequest!==null,"Root-published complete read START required");phaseA=await engine.invoke("A",readRequest);return phaseA;}
 function bindPublishedIntent(raw,pin,publication){
  live();need(readRequest!==null&&pubTemplate===null,"read START and one published intent");
  const state=engine.status();need(!state.phase_A_issued||phaseA!==null,"failed or incomplete original Phase A cannot be resumed by fabricating an intent");
  pubTemplate=bind.bindIntent(batch,readRequest,raw,pin,publication,phaseA);return pubTemplate;
 }
 function bindPublication(raw,pin,publication){live();need(pubTemplate&&pubRequest===null,"published intent and one publication START");pubRequest=bind.bindPublicationSTART(batch,pubTemplate,raw,pin,publication);return pubRequest;}
 async function runPublish(readPreparedContainer){live();need(pubRequest&&typeof readPreparedContainer==="function","Root-published exact publication START and captured-only container reader");phaseB=await engine.invoke("B",pubRequest,readPreparedContainer);return phaseB;}
 function prospectiveCheckpoint(){
  live();need(phaseB?.status==="PASS_ONE_NEW_INDEPENDENT_MEMBER_ROOT_CHECKPOINT_PENDING","complete original B return");
  const row=phaseB.complete_expected_Root_checkpoint,cp=S.parse(row.raw,row.pin,"prospective original checkpoint");
  need(cp.member_ordinal===member&&cp.scope_id===profile.scope_id&&cp.original_execution_status==="UNKNOWN"&&cp.old_guard_reused===false&&S.eq(cp.complete_member_index,phaseB.complete_member_index),"complete original B checkpoint and member index");
  return{complete_checkpoint:row,complete_index:{raw:phaseB.complete_index_raw,pin:phaseB.complete_member_index},status:"ROOT_MUST_PUBLISH_READBACK_AND_COMMIT_CHECKPOINT",member_ordinal:member,next_member_authorized:false};
 }
 function confirmCommittedCheckpoint(spec,raws){
  live();need(phaseB&&S.eq(spec.checkpoint,phaseB.complete_expected_Root_checkpoint.pin)&&raws.checkpoint===phaseB.complete_expected_Root_checkpoint.raw&&S.eq(spec.member_index,phaseB.complete_member_index)&&raws.member_index===phaseB.complete_index_raw,"actual checkpoint/index equal this complete original B return");
  const joined=bind.bindParent(member+1,spec,raws);need(joined.complete_parent.member_ordinal===member,"next member or final boundary uses actual complete publication");
  finished=true;return{status:"PASS_THIS_MEMBER_CHECKPOINT_COMMITTED",member_ordinal:member,complete_checkpoint:spec.checkpoint,publication:spec.publication,next_member:member<187?member+1:null,old_execution_status:"UNKNOWN",public_tensor_qualified:false};
 }

 function factorCapture(phase,storageScope,alreadyReadTexts){
  const local=engine.getLastInvocationCapture(phase);
  need(local&&typeof local.complete_capture_raw==="string"&&local.complete_capture_identity,"complete original typed capture rendered before factoring");
  let texts=alreadyReadTexts;
  if(texts===undefined)texts=engine.borrowedTexts(phase,plan.complete_saved_ZIP_parts.map(x=>x.canonical_base64));
  const result=Factor.factor({storage_scope_id:storageScope,capture_label:"member-"+String(member).padStart(4,"0")+"/phase-"+phase,original_capture_raw:local.complete_capture_raw,complete_original_capture:local.complete_capture_identity},texts);
  return Object.freeze({source:{outer_Root_capture:profile.root_capture,outer_capture_publication:profile.root_capture_publication,unchanged_inner_capture:profile.unchanged_inner_capture,exact_text_storage:profile.capture_storage,text_storage_publication:profile.capture_storage_publication},manifestRaw:result.manifestRaw,manifestPin:result.manifestPin,manifest:result.manifest,newContainer:result.newContainer,verification:result.verification,original_capture_identity:local.complete_capture_identity,actual_storage_performed:false});
 }
 async function captureEvidenceIO(kind,args,operation){
  need(!released&&!storageBlocked&&(kind==="GET"||kind==="CREATE")&&typeof operation==="function","one explicit immutable evidence IO, no retry after failure");
  need(storageEvents.length<4096&&engine.status().phase_in_progress===null,"bounded evidence IO after complete primary capture");
  const event={ordinal:storageEvents.length,kind,complete_original_arguments:args,called:false,return_present:false,throw_present:false,complete_original_return:undefined,complete_original_throw:undefined,classification:null};
  storageEvents.push(event);event.called=true;
  try{const value=await operation(args);event.return_present=true;event.complete_original_return=value;
   const error=Object.getOwnPropertyDescriptor(value&&typeof value==="object"?value:{},"isError");
   if(error&&!Object.hasOwn(error,"value")){storageBlocked=true;event.classification="REFUSED_ACCESSOR_NO_READ";throw Error("evidence tool status accessor refused after original return capture");}
   if(error?.value===true){storageBlocked=true;event.classification=kind==="CREATE"?"UNKNOWN_CREATE_STOP_NO_RETRY":"READ_ERROR_STOP";return value;}
   event.classification="ORIGINAL_RETURN_CAPTURED";return value;
  }catch(e){if(!event.return_present){event.throw_present=true;event.complete_original_throw=e;}else event.secondary_after_return=e;storageBlocked=true;if(event.classification===null)event.classification=kind==="CREATE"?"UNKNOWN_CREATE_THROW_STOP_NO_RETRY":"READ_THROW_STOP";throw e;}
 }
 let evidenceCapture=null;
 function renderEvidenceCapture(){
  need(evidenceCapture===null,"one bounded evidence capture render attempt");const local={complete_original_events:storageEvents,complete_primary_A:engine.getLastInvocationCapture("A")?.complete_primary_return??null,complete_primary_B:engine.getLastInvocationCapture("B")?.complete_primary_return??null,portable:null,raw:null,pin:null,throw_present:false,complete_original_throw:undefined,capture_instance:null};evidenceCapture=local;
  try{const cap=deps.Capture(deps.C,deps.U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096});local.capture_instance=cap;const row=cap.record("Root.complete.Tensor188.evidence-IO",{complete_original_events:storageEvents,complete_phase_A_capture:engine.getLastInvocationCapture("A")?.complete_capture_identity??null,complete_phase_B_capture:engine.getLastInvocationCapture("B")?.complete_capture_identity??null,old_execution_status:"UNKNOWN",automatic_retry:false});local.portable=cap.snapshot();need(!row.capture_failed,"evidence capture refused; exact local originals remain");local.raw=deps.C.render(deps.C.pack(local.portable));local.pin={blob_sha:deps.Git.gitBlob(deps.U.utf8(local.raw)),...deps.U.identity(local.raw)};return{raw:local.raw,pin:local.pin};}
  catch(e){local.throw_present=true;local.complete_original_throw=e;storageBlocked=true;throw e;}
 }
 function releaseCommitted(){
  need(finished&&!storageBlocked&&!released,"only after complete real checkpoint publication and successful evidence capture");
  const summary={status:"RELEASED_LOCAL_MEMBER_AFTER_COMMITTED_CHECKPOINT",member_ordinal:member,old_execution_status:"UNKNOWN"};
  released=true;engine=null;batch=null;phaseA=null;phaseB=null;evidenceCapture=null;storageEvents.length=0;sessions.delete(member);return summary;
 }
 const api=Object.freeze({source_pending:batch.pending(),read_template:template,bindRead,runRead,bindPublishedIntent,bindPublication,runPublish,prospectiveCheckpoint,confirmCommittedCheckpoint,factorCapture,captureEvidenceIO,renderEvidenceCapture,
  getLastInvocationCapture:phase=>engine?.getLastInvocationCapture(phase)??null,
  getCompleteCapturedPacket:phase=>{need(engine!==null,"retained complete capture");return engine.getPortablePacket(phase);},
  getEvidenceCapture:()=>({complete_original_events:storageEvents,complete_capture:evidenceCapture,blocked:storageBlocked}),
  retained_original_receiver:()=>batch,releaseCommitted,
  status:()=>({member_ordinal:member,complete_parent_checkpoint:parent.prior_checkpoint,phase_state:engine?.status()??null,checkpoint_committed:finished,released,storage_blocked:storageBlocked,old_execution_status:"UNKNOWN",next_ordinal_requires_new_complete_publication_proof:true})});
 sessions.set(member,api);return api;
}
return Object.freeze({open,status:()=>({opened_members:[...opened],old_execution_status:"UNKNOWN",actual_members_not_automatically_run:true}),get:member=>sessions.get(member)??null});
}
