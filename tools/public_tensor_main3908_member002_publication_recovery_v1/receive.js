function createTensor3908Member002ReadonlyCompletion(deps,fixed,environment,sourceManifest,sourcePublication){
"use strict";
const{U,UTF8,Git,J,C,S,Capture,IO,Boundary,Extractor,Model,crc32}=deps,model=Model(deps,fixed),{profile,plan,wrapperProfile}=fixed;
const need=(v,m)=>{if(!v)throw Error("Tensor188 member002 completion invocation: "+m);},eq=S.eq,pin=S.pin,id=raw=>({blob_sha:Git.gitBlob(UTF8.encode(raw)),...U.identity(raw)});
const allowed=new Set([profile.original_read_START,profile.original_publication_START,profile.original_intent,profile.existing_container,profile.existing_index,profile.parent.checkpoint,profile.parent.member_index,profile.parent.post_ref_proof,wrapperProfile.root_GO].map(p=>p.blob_sha)),newBodies=new Map(),guardPrefix="Tensor188Member002ReadonlyCompletion:"+profile.recovery_scope;
const local={schema:"heptatorch.public.tensor3908.member002-completion-local.v1",stage:"SOURCE_PREPARED",issued:false,complete_primary_return:{present:false,value:undefined},complete_primary_throw:{present:false,value:undefined},complete_attempted_forbidden_actions:[],complete_durable_rows:[],complete_saved_original_bodies:[],secondary:[],old_B_outcome:"UNKNOWN",original_g16_244_outcome:"UNKNOWN"};
let called=false,done=null,confirmed=false,lastExtractor=null;
const rawTools=Object.create(null);
rawTools.mcp__codex_apps__github_fetch_blob=async a=>{need(a?.repository_full_name==="TrillionniumFoundation/HeptaTorch"&&allowed.has(a.blob_sha),"GET limited to exact old metadata/body and declared new output identities");return environment.tools.mcp__codex_apps__github_fetch_blob(a);};
rawTools.mcp__codex_apps__github_create_blob=async a=>{
 need(a?.repository_full_name==="TrillionniumFoundation/HeptaTorch"&&a.encoding==="utf-8"&&typeof a.content==="string","new immutable scoped metadata only");
 const p=id(a.content);model.forbidOldCreate(p);need(newBodies.get(p.blob_sha)===a.content,"only previously captured complete new scoped report/checkpoint");
 return environment.tools.mcp__codex_apps__github_create_blob(a);
};
for(const k of ["mcp__codex_apps__github_fetch","mcp__codex_apps__github_create_tree","mcp__codex_apps__github_create_commit","mcp__codex_apps__github_update_ref"])rawTools[k]=async a=>{local.complete_attempted_forbidden_actions.push({tool:k,arguments:a});throw Error("completion receiver cannot access refs, official APIs or any original log");};
const rawState={get:k=>{need(k.startsWith(guardPrefix),"only new recovery state keys");return environment.state.get(k);},set:(k,v)=>{need(k.startsWith(guardPrefix),"only new recovery state keys");return environment.state.set(k,v);}};
const boundary=Boundary(deps,{tools:rawTools,state:rawState},guardPrefix);
const io=IO(U,raw=>Git.gitBlob(UTF8.encode(raw)),boundary.tools,{get:k=>k==="identityCode"?deps.identityRaw:boundary.state.get(k),set:(k,v)=>boundary.state.set(k,v)},guardPrefix+":IO");
async function read(p,label){const raw=await io.read(pin(p),label);need(eq(id(raw),pin(p)),"complete positive immutable read");local.complete_saved_original_bodies.push({label,pin:pin(p)});return raw;}
async function save(path,raw){
 const p=id(raw);model.forbidOldCreate(p);newBodies.set(p.blob_sha,raw);allowed.add(p.blob_sha);
 const receipt=await io.publish(path,raw,p);need(receipt.complete_remote_readback_verified===true&&eq(pin(receipt),p),"complete new metadata remote readback");
 const row={path,...p};local.complete_durable_rows.push(row);return row;
}
async function run(actual){
 if(called){const e=Error("member002 recovery is single-use; original or new invocation cannot restart");local.secondary.push({stage:"repeat refused",complete_original_throw:e});throw e;}
 called=true;local.issued=true;local.complete_actual_input=actual;
 try{
  need(actual&&Object.keys(actual).sort().join(",")==="GO,GO_publication,START,START_publication,authorization","exact new actual fields");
  for(const k of ["GO","START"]){pin(actual[k]);allowed.add(actual[k].blob_sha);}
  local.stage="ADMIT_NEW_GO_START";
  const goRaw=await read(actual.GO,"new-readonly-recovery-GO"),startRaw=await read(actual.START,"new-readonly-recovery-START"),admitted=model.admit(actual,goRaw,startRaw,sourceManifest,sourcePublication);
  local.complete_new_admission=admitted;
  need(boundary.state.get(guardPrefix+":GUARD")===undefined,"new recovery guard has never been used");
  boundary.state.set(guardPrefix+":GUARD",{status:"ISSUED_ONCE",GO:pin(actual.GO),START:pin(actual.START),old_B_outcome:"UNKNOWN"});

  local.stage="READ_PUBLISHED_OLD_A_AND_COMPLETE_PARENT";
  await read(wrapperProfile.root_GO,"unchanged-original-population-GO");
  const oldRead=S.parse(await read(profile.original_read_START,"unchanged-A-read-START"),profile.original_read_START,"old Read START"),oldPub=S.parse(await read(profile.original_publication_START,"interrupted-B-publication-START"),profile.original_publication_START,"old publication START");
  need(eq(oldRead,fixed.readStart)&&eq(oldPub,fixed.publicationStart),"whole original STARTs remain unmodified");
  const parentRaw={};for(const k of ["checkpoint","member_index","post_ref_proof"])parentRaw[k]=await read(profile.parent[k],"complete-original-member1-parent/"+k);
  const parent=model.bindings.bindParent(2,profile.parent,parentRaw);
  const intentRaw=await read(profile.original_intent,"complete-published-original-A-intent"),intent=S.inspectIntent(intentRaw,profile.original_intent,model.original_provenance,model.member);
  need(eq(intent,fixed.intent),"complete fixed A intent, receipt and original12-read journal exact");
  local.stage="VERIFY_SAVED_BYTES_WITHOUT_ZIP";
  const bodyRaw=await read(profile.existing_container,"existing-old-B-container-readonly"),part=S.inspectPart(bodyRaw,profile.existing_container,model.original_provenance,model.member,model.member.storage_parts[0]);
  need(part.start===0&&part.end===model.member.expected_identity.bytes&&part.bytes.length===12943,"original complete single-part interval and EOF");
  const whole=U.identity(part.bytes),crc=crc32(part.bytes);
  need(eq(whole,model.member.expected_identity)&&crc===model.member.complete_producer_ZIP_metadata.crc32,"actual saved bytes, whole SHA and CRC; no DEFLATE");
  const verified={...part,bytes:undefined,complete_container_remote_readback:true};delete verified.bytes;
  const indexRaw=await read(profile.existing_index,"existing-old-B-index-readonly"),index=S.inspectIndex(indexRaw,profile.existing_index,model.member,model.original_provenance);
  const expectedIndex=S.makeIndex(model.original_provenance,profile.original_intent,intent,model.member,profile.original_publication_START,[verified],whole,crc);
  need(indexRaw===expectedIndex.raw&&eq(expectedIndex.pin,profile.existing_index),"all original index fields, representation and byte proof exact");
  const base=S.makeCheckpoint(indexRaw,profile.existing_index,{...profile.existing_index,complete_remote_readback_verified:true},{...parent.complete_parent,checkpoint_identity:profile.parent.checkpoint},plan);
  need(eq(base.pin,profile.forbidden_old_checkpoint),"exact uncreated old checkpoint beforeimage; not an old completion assertion");
  const audit=io.audit();need(!audit.quarantined&&audit.unknown_creates.length===0&&audit.complete_state_failures.length===0&&audit.complete_IO.every(x=>x.operation==="GET_GIT_BLOB"&&x.status==="WHOLE_VERIFIED"),"complete recovery verification is read-only with no hidden failure");
  const report={schema:"heptatorch.public.tensor3908.member002-stored-byte-completion-report.v1",status:"PASS_NEW_STORED_BYTE_VERIFICATION_ONLY_OLD_B_UNKNOWN",scope_id:profile.recovery_scope,member_ordinal:2,new_GO:admitted.GO,new_START:admitted.START,source_manifest:pin(sourceManifest),source_publication:sourcePublication,complete_original_plan:profile.original_plan,complete_old_A_intent:profile.original_intent,complete_old_A_publication:profile.old_A_intent_publication,complete_old_B_publication_START:profile.original_publication_START,complete_old_B_START_publication:profile.old_B_publication_START_publication,existing_complete_container:profile.existing_container,existing_complete_index:profile.existing_index,whole_original_bytes:whole,whole_original_crc32:crc,complete_original_interval:model.member.storage_parts[0],complete_new_readonly_IO:audit,complete_original_parent:profile.parent,old_B_outcome:"UNKNOWN",original_B_return_reconstructed:false,original_B_tool_history_reconstructed:false,original_g16_244_outcome:"UNKNOWN",old_guard_reused:false,old_wanted_body_CREATE:false,original_ZIP_reads:0,member_DEFLATE_calls:0,public_tensor_qualified:false};
  local.complete_verification_report=report;local.stage="SAVE_NEW_VERIFICATION_AND_DIFFERENT_CHECKPOINT";
  const directory="reports/public_tensor3908_saved188_independent_batches_actual_v1/member-002",reportRaw=S.render(report),reportRow=await save(directory+"/recovery-"+profile.recovery_scope+"/verification.json",reportRaw);
  const cp=model.newCheckpoint(base,pin(reportRow),admitted),cpRow=await save(directory+"/checkpoint.json",cp.raw);
  const result={schema:"heptatorch.public.tensor3908.member002-completion-result.v1",status:"PASS_NEW_READONLY_BYTE_COMPLETION_ROOT_PUBLICATION_PENDING",scope_id:profile.recovery_scope,complete_verification:{raw:reportRaw,pin:pin(reportRow)},complete_checkpoint:cp,complete_index:{raw:indexRaw,pin:profile.existing_index},complete_publication_rows:[reportRow,cpRow,{path:directory+"/complete-index.json",...profile.existing_index},{path:directory+"/member-containers/container-000.json",...profile.existing_container}],Root_must_capture_all_primary_tool_and_state_values_before_ref_publication:true,Root_must_publish_exact_checkpoint_index_and_complete_post_ref_proof_before_member3:true,old_B_outcome:"UNKNOWN",original_B_return_reconstructed:false,original_g16_244_outcome:"UNKNOWN",old_guard_reused:false,old_wanted_body_CREATE:false,original_ZIP_reads:0,member_DEFLATE_calls:0,automatic_retry:false,public_tensor_qualified:false};
  done=result;local.complete_primary_return={present:true,value:result};local.stage="RETURNED_NEW_COMPLETION_PENDING_ROOT_COMMIT";return result;
 }catch(e){local.failed_stage=local.stage;local.stage="STOPPED_NO_RETRY";local.complete_primary_throw={present:true,value:e};throw e;}
}

function confirmCommittedCheckpoint(spec,raws){
 need(done!==null&&!confirmed,"one confirmation after successful new byte completion");
 const bound=model.confirm(spec,raws,done.complete_checkpoint.raw,done.complete_index.raw);confirmed=true;
 local.complete_new_published_parent=bound;local.stage="NEW_RECOVERY_CHECKPOINT_AND_POST_REF_CONFIRMED";
 return{status:"PASS_MEMBER3_PARENT_FROM_NEW_COMPLETION_OLD_B_UNKNOWN",next_member:3,complete_parent:spec,old_B_outcome:"UNKNOWN",original_g16_244_outcome:"UNKNOWN",public_tensor_qualified:false};
}
function snapshot(){return{complete_driver_local:local,complete_boundary_local:boundary.snapshot(),retained_original_member:null,complete_IO:io.audit()};}
function captureData(){
 lastExtractor=Extractor(deps);return lastExtractor.render({return_present:local.complete_primary_return.present,throw_present:local.complete_primary_throw.present,complete_original_return:local.complete_primary_return.value,complete_original_throw:local.complete_primary_throw.value},snapshot());
}
return Object.freeze({expectedGO:()=>model.GO(sourceManifest,sourcePublication),expectedSTART:model.START,run,confirmCommittedCheckpoint,captureData,getLastInvocationCapture:snapshot,getLastDataExtraction:()=>lastExtractor?.getLastExtraction()??null,status:()=>({stage:local.stage,called,confirmed,old_B_outcome:"UNKNOWN"})});
}
