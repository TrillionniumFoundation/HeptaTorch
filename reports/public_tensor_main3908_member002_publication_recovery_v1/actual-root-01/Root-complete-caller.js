async function executeMember002Recovery42(D){
"use strict";
const {U,T,G,J,C,CF,tools,state,readSource,freeze,makeIO,publish,prepareSource,storageSource,postProofSource,fixedInput,sourcePublication}=D;
const prefix="reports/public_tensor_main3908_member002_publication_recovery_v1/actual-root-01";
const ns="Member2Actual42";
const need=(v,m)=>{if(!v)throw Error("Root member002 recovery: "+m);};
const full=s=>({blob_sha:G(s),...U.identity(s)});
const capture=value=>{const c=CF(C,U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096});c.required("complete-original-Root-value",value);const raw=C.render(C.pack(c.snapshot()));return{raw,pin:full(raw)};};
const io=makeIO(U,G,tools,state,ns+":Freeze");
const local={stage:"PREPARE_NEW_SOURCE",publications:[],primary:{return_present:false,throw_present:false,complete_original_return:undefined,complete_original_throw:undefined}};
let receiver=null,originalSnapshot=null;
async function save(raw,path){const s=await freeze(raw,path,io,U,G,T);return s;}
async function commit(files,label,message){
 const input={parent:state.get("dev_head"),parent_tree:state.get("dev_tree"),branch:state.get("branch"),capture_namespace:ns+":Publish:"+label,files,require_all_paths_new:true,message};
 state.set(ns+":"+label+":PublicationInput",input);
 const r=await publish(input,tools,state,U,G);state.set(ns+":"+label+":PublicationResult",r);
 local.publications.push({label,commit:r.commit,tree:r.tree,parent:r.parent,files:files.length});
 if(D.progress)D.progress({stage:label,status:r.status,commit:r.commit,files:files.length});
 return r;
}
need(state.get(ns+":Entered")===undefined,"one new Root invocation; never restart a prior entered scope");
state.set(ns+":Entered",{source_publication:sourcePublication,caller:D.callerPin,old_B_outcome:"UNKNOWN",automatic_retry:false});
try{
 const input={...fixedInput,source_publication:sourcePublication};
 const prepare=new Function(prepareSource+";return prepareTensor3908Member002ReadonlyCompletion;")();
 const prepared=await prepare(input,readSource);
 const sourceRaw=JSON.stringify(prepared.source,null,2)+"\n";
 state.set(ns+":PreparedSource",{raw:sourceRaw,pin:full(sourceRaw)});
 const go=prepared.expectedGO();need(go?.raw&&go?.pin,"exact new GO available after real SOURCE publication");
 const goFiles=(await save(go.raw,prefix+"/GO.json")).files;
 goFiles.push(...(await save(sourceRaw,prefix+"/complete-prepared-source.json")).files);
 const goPub=await commit(goFiles,"GO","Authorize one new member002 completion from existing saved bytes");
 const start=prepared.expectedSTART(go.value,go.pin,goPub.commit);
 const startFiles=(await save(start.raw,prefix+"/START.json")).files;
 const startPub=await commit(startFiles,"START","Start the distinct member002 saved-byte completion scope once");
 const actual={GO:go.pin,GO_publication:goPub.commit,START:start.pin,START_publication:startPub.commit,authorization:"ROOT_REVIEWED_TENSOR3908_MEMBER002_READONLY_COMPLETION_V1"};
 state.set(ns+":ActualInput",actual);
 receiver=prepared.open({tools,state});
 local.stage="CALL_NEW_RECOVERY_EXACTLY_ONCE";
 if(D.progress)D.progress({stage:local.stage,GO_publication:goPub.commit,START_publication:startPub.commit,original_A_B_restarted:false});
 try{local.primary.complete_original_return=await receiver.run(actual);local.primary.return_present=true;}
 catch(e){local.primary.complete_original_throw=e;local.primary.throw_present=true;}
 originalSnapshot=receiver.getLastInvocationCapture();
 local.stage="PRESERVE_COMPLETE_ORIGINAL_PRIMARY_AND_SNAPSHOT";
 const primary=capture(local.primary);state.set(ns+":CompletePrimary",primary);
 const extracted=receiver.captureData();
 need(extracted?.complete_capture_raw&&extracted.complete_capture_identity,"complete original data extraction");
 need(JSON.stringify(full(extracted.complete_capture_raw))===JSON.stringify(extracted.complete_capture_identity),"entire extracted capture bytes match");
 state.set(ns+":CompleteInvocationCapture",{raw:extracted.complete_capture_raw,pin:extracted.complete_capture_identity});
 const capturedFiles=[];
 capturedFiles.push(...(await save(primary.raw,prefix+"/complete-primary.capture.json")).files);
 capturedFiles.push(...(await save(extracted.complete_capture_raw,prefix+"/complete-invocation-before-ref.capture.json")).files);
 if(local.primary.throw_present){
  local.stage="STOP_NEW_RECOVERY_FAILED_NO_RETRY";
  const pub=await commit(capturedFiles,"FailedInvocation","Preserve the complete failed member002 recovery without retry");
  return{status:"FAILED_NEW_MEMBER002_RECOVERY_OLD_B_UNKNOWN",original_B_outcome:"UNKNOWN",failure_capture:primary.pin,publication:pub.commit,next_parent:null};
 }
 const result=local.primary.complete_original_return;
 need(result.status==="PASS_NEW_READONLY_BYTE_COMPLETION_ROOT_PUBLICATION_PENDING"&&result.old_B_outcome==="UNKNOWN","new complete byte verification succeeded");
 need(result.complete_checkpoint.pin.blob_sha!=="34121631b58249e62f04dcdb6f902f3081c11b3b","never create or publish the old wanted checkpoint");
 const rows=result.complete_publication_rows.map(x=>({path:x.path,blob_sha:x.blob_sha,bytes:x.bytes,sha256:x.sha256}));
 local.stage="PUBLISH_EXACT_NEW_CHECKPOINT_AND_EXISTING_INDEX";
 const checkpointPub=await commit([...rows,...capturedFiles],"Checkpoint","Publish the newly verified member002 checkpoint with original unknown outcome preserved");
 const checkpoint=rows.find(x=>x.path.endsWith("/checkpoint.json")),index=rows.find(x=>x.path.endsWith("/complete-index.json"));
 need(checkpoint&&index,"exact canonical checkpoint and index paths");
 const S=new Function(storageSource+";return createTensor3908IndependentMemberStorage;")()(U,T,G,J,C);
 const helper=new Function(postProofSource+";return createTensor188PostPublicationProof;")()(S,J);
 const proof=S.output(helper.derive(checkpointPub,checkpoint,index));
 state.set(ns+":PostProof",proof);
 const publisherCapture=C.render(C.pack(checkpointPub));
 const proofFiles=(await save(publisherCapture,prefix+"/complete-original-checkpoint-publication.capture.json")).files;
 const proofPath=checkpoint.path.replace(/checkpoint.json$/,"root-post-publication-proof.json");
 proofFiles.push(...(await save(proof.raw,proofPath)).files);
 const proofPub=await commit(proofFiles,"PostProof","Preserve complete original member002 checkpoint publication and post-ref proof");
 const parent={checkpoint:result.complete_checkpoint.pin,checkpoint_path:checkpoint.path,publication:checkpointPub.commit,tree:checkpointPub.tree,member_index:result.complete_index.pin,member_index_path:index.path,post_ref_proof:proof.pin,proof_publication:proofPub.commit};
 local.stage="CONFIRM_ORIGINAL_PARENT3_BINDING";
 const confirmation=receiver.confirmCommittedCheckpoint(parent,{checkpoint:result.complete_checkpoint.raw,member_index:result.complete_index.raw,post_ref_proof:proof.raw});
 need(confirmation.status==="PASS_MEMBER3_PARENT_FROM_NEW_COMPLETION_OLD_B_UNKNOWN"&&confirmation.next_member===3,"unchanged parent3 gate confirms complete new provenance");
 const confirmationCapture=capture({return_present:true,throw_present:false,complete_original_return:confirmation,complete_original_throw:undefined});
 const terminalCapture=receiver.captureData();
 state.set(ns+":CompleteConfirmation",confirmationCapture);
 state.set(ns+":FinalInvocationCapture",{raw:terminalCapture.complete_capture_raw,pin:terminalCapture.complete_capture_identity});
 state.set(ns+":ConfirmedParent3",parent);
 const terminal={schema:"heptatorch.Root.member002-new-completion-terminal.v1",status:"PASS_MEMBER002_NEW_COMPLETION_AND_ORIGINAL_PARENT3_BINDING",source_publication:sourcePublication,GO:go.pin,GO_publication:goPub.commit,START:start.pin,START_publication:startPub.commit,complete_verification:result.complete_verification.pin,complete_new_checkpoint:result.complete_checkpoint.pin,complete_original_index:result.complete_index.pin,complete_primary_capture:primary.pin,complete_pre_ref_invocation_capture:extracted.complete_capture_identity,complete_confirmation_capture:confirmationCapture.pin,complete_final_invocation_capture:terminalCapture.complete_capture_identity,confirmed_parent3:parent,completed_members:3,total_members:188,complete_original_expanded_bytes:34896,old_B_outcome:"UNKNOWN",original_g16_244_outcome:"UNKNOWN",original_A_or_B_restarted:false,original_ZIP_reads:0,member_DEFLATE_calls:0,public_tensor_qualified:false,formal_operator_acceptance_advanced:false};
 const terminalRaw=JSON.stringify(terminal,null,2)+"\n",finalFiles=[];
 finalFiles.push(...(await save(confirmationCapture.raw,prefix+"/complete-original-parent3-confirmation.capture.json")).files);
 finalFiles.push(...(await save(terminalCapture.complete_capture_raw,prefix+"/complete-invocation-after-parent3-confirmation.capture.json")).files);
 finalFiles.push(...(await save(terminalRaw,prefix+"/complete-recovery-terminal.json")).files);
 const terminalPub=await commit(finalFiles,"Terminal","Record member002 new completion and confirmed next-member checkpoint");
 local.stage="COMPLETE_NEW_RECOVERY_PARENT3_AVAILABLE";
 const out={...terminal,terminal_publication:terminalPub.commit,terminal:full(terminalRaw)};
 state.set(ns+":Result",out);
 return out;
}catch(e){
 local.complete_original_Root_throw={present:true,value:e};
 const c=capture({stage:local.stage,complete_original_Root_throw:local.complete_original_Root_throw,complete_original_primary:local.primary,complete_publications:local.publications});
 state.set(ns+":CompleteRootFailure",c);
 if(D.progress)D.progress({status:"ROOT_RECOVERY_STOPPED_COMPLETE_FAILURE_CAPTURED",stage:local.stage,capture:c.pin,automatic_retry:false});
 throw e;
}finally{
 state.set(ns+":Freeze:IO",io.audit());
 state.set(ns+":LastStage",local.stage);
}
}
