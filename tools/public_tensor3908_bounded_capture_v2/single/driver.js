function createTensor188SingleMemberDriver(deps,prepared,profile,plan){
"use strict";
const {U,UTF8,Git,J,C,S,IO,Publisher,Boundary,Proof,Factor,Graph}=deps;
const need=(v,m)=>{if(!v)throw Error("Tensor188 single member driver: "+m);},sha=v=>typeof v==="string"&&/^[0-9a-f]{40}$/.test(v);
const base="reports/public_tensor3908_saved188_independent_batches_actual_v1",sessions=new Map(),opened=new Set();
const id=raw=>({blob_sha:Git.gitBlob(UTF8.encode(raw)),...U.identity(raw)});
const pin=p=>S.pin(p),render=v=>JSON.stringify(v,null,2)+"\n";
function open(input,parentRaw,goRaw,environment,authorization){
 need(input&&input.schema==="heptatorch.public.tensor3908.single-member-driver-input.v2"&&Number.isSafeInteger(input.member_ordinal)&&input.member_ordinal>=4&&input.member_ordinal<=187,"one explicit remaining ordinal4..187; old failed3 cannot restart");
 const n=input.member_ordinal;
 need(!opened.has(n)&&!sessions.has(n),"same prepared driver cannot reopen a member");
 need(input.old_execution_status==="UNKNOWN"&&input.automatic_retry===false&&input.automatic_member_loop===false,"old UNKNOWN retained; no retries or ordinal loop");
 need(typeof input.driver_scope==="string"&&/^[A-Za-z0-9][A-Za-z0-9._-]{0,95}$/.test(input.driver_scope),"explicit new Root driver capture scope");
 need(authorization===null||(authorization.authorization==="ROOT_REVIEWED_TENSOR188_SINGLE_MEMBER_CAPTURE_V2"&&sha(authorization.driver_publication)&&authorization.driver_publication===deps.driverPublication),"Root published and authorized this exact driver");
 const boundary=Boundary(deps,environment,input.driver_scope),member=prepared.open(n,input.complete_parent,parentRaw,goRaw,environment,{authorization:"ROOT_REVIEWED_TENSOR188_TWO_PHASE_WRAPPER_V1",wrapper_source_publication:profile.wrapper_publication});
 opened.add(n);
 const path=base+"/member-"+String(n).padStart(3,"0"),guard="Tensor188SingleMemberCaptureV2:"+profile.scope_id+":"+n,namespace="Tensor188SingleMemberIO:"+input.driver_scope;
 const ioState={get:k=>k==="identityCode"?deps.identityRaw:boundary.state.get(k),set:(k,v)=>boundary.state.set(k,v)};
 const io=IO(U,raw=>Git.gitBlob(UTF8.encode(raw)),boundary.tools,ioState,namespace),proofs=Proof(S,J);
 const verifiedTexts=new Map(),publishedRows=[],publications=[],checkpoints=[];
 const local={schema:"heptatorch.public.tensor3908.single-member-driver-local.v1",member_ordinal:n,input,authorization,stage:"SOURCE_PREPARED",issued:false,complete_primary_return:{present:false,value:undefined},complete_primary_throw:{present:false,value:undefined},complete_phase_A_return:{present:false,value:undefined},complete_phase_A_throw:{present:false,value:undefined},complete_phase_B_return:{present:false,value:undefined},complete_phase_B_throw:{present:false,value:undefined},complete_phase_A_local:null,complete_phase_B_local:null,secondary:[],complete_publications:publications,complete_durable_rows:publishedRows,complete_stage_checkpoints:checkpoints,old_execution_status:"UNKNOWN",automatic_retry:false,automatic_member_loop:false};
 let head=null,tree=null,phaseA=null,phaseB=null,borrowed=[],called=false,stopped=false;
 function row(p,raw){need(typeof raw==="string"&&S.eq(id(raw),pin(p)),"entire raw exact identity");return{raw,pin:pin(p)};}
 function remembered(raw,p){need(S.eq(id(raw),pin(p)),"only entire positively verified immutable text");verifiedTexts.set(raw,pin(p));Graph.rememberVerified(raw,pin(p),{complete_remote_readback_verified:true,driver_scope:input.driver_scope,source:"ORIGINAL_DRIVER_COMPLETE_POSITIVE_IO"});}
 async function put(file,raw,expected=id(raw),fresh=false){
  need(!stopped,"no IO after failure");
  const r=await member.captureEvidenceIO("CREATE",{path:file,expected:pin(expected)},()=>io.publish(file,raw,pin(expected)));
  need(r.complete_remote_readback_verified===true&&S.eq(pin(r),pin(expected)),"entire durable publication readback");
  if(fresh)need(r.existed_before===false,"preexisting START is refused; no phase can restart");
  remembered(raw,expected);const out={path:file,...pin(expected)};publishedRows.push(out);return out;
 }
 async function read(p,label,duringOriginalB=false){
  need(!duringOriginalB||(local.stage==="PHASE_B"&&member.status().phase_state.phase_in_progress==="B"),"captured-container IO belongs only to active original B");
  const raw=duringOriginalB?await io.read(pin(p),label):await member.captureEvidenceIO("GET",{label,pin:pin(p)},()=>io.read(pin(p),label));
  need(S.eq(id(raw),pin(p)),"entire evidence read");remembered(raw,p);return raw;
 }
 async function commit(label,rows){
  need(rows.length>0&&new Set(rows.map(x=>x.path)).size===rows.length,"unique exact durable paths before commit");
  local.stage="COMMIT_"+label;
  const request={capture_namespace:input.driver_scope+":pub:"+label,parent:head,parent_tree:tree,branch:profile.branch,message:"Tensor188 member "+n+" "+label,files:rows,require_all_paths_new:true};
  const proof=await boundary.operation("bounded-publisher."+label,request,()=>Publisher(request,boundary.tools,ioState,U,raw=>Git.gitBlob(UTF8.encode(raw))));
  need(proof.status==="PASS_PUBLISHED_AND_COMPLETE_TREE_VERIFIED"&&proof.parent===head&&proof.parent_tree===tree&&S.eq(proof.complete_roster,rows),"entire original bounded publication and exact requested roster");
  publications.push(proof);head=proof.commit;tree=proof.tree;checkpoints.push({stage:label,commit:head,tree,files:rows.length});return proof;
 }
 function endpoint(text,start,maxBytes){
  let end=start,bytes=0;while(end<text.length){const cp=text.codePointAt(end),width=cp>65535?2:1,size=cp<128?1:cp<2048?2:cp<65536?3:4;if(bytes+size>maxBytes)break;bytes+=size;end+=width;}need(end>start,"positive full UTF8 scalar interval");return end;
 }
 async function scopedText(label,raw,sourceIdentity=id(raw)){
  row(sourceIdentity,raw);const rows=[],parts=[];let at=0,offset=0;
  do{
   let end=raw.length===0?0:endpoint(raw,at,524288),value,partRaw;
   while(true){
    const fragment=raw.slice(at,end);value={schema:"heptatorch.public.tensor3908.single-member-scoped-text.v1",driver_scope:input.driver_scope,member_ordinal:n,label,complete_original_text:pin(sourceIdentity),part_index:parts.length,character_start:at,character_end_exclusive:end,byte_offset:offset,complete_fragment_identity:id(fragment),exact_complete_fragment:fragment,old_g16_244_status:"UNKNOWN",original_text_transformed:false};
    partRaw=render(value);if(U.identity(partRaw).bytes<=675000)break;need(end-at>1,"bounded scoped text");end=at+Math.floor((end-at)/2);if(end>at&&/[\uD800-\uDBFF]/.test(raw[end-1])&&/[\uDC00-\uDFFF]/.test(raw[end]))end--;
   }
   const r=await put(path+"/"+label+"/part-"+String(parts.length).padStart(4,"0")+".json",partRaw);rows.push(r);parts.push({index:parts.length,path:r.path,container:pin(r),character_start:at,character_end_exclusive:end,byte_offset:offset,fragment:pin(value.complete_fragment_identity)});offset+=value.complete_fragment_identity.bytes;at=end;
  }while(at<raw.length);
  need(offset===sourceIdentity.bytes,"all exact scoped source bytes through EOF");
  const manifest={schema:"heptatorch.public.tensor3908.single-member-scoped-text-parts.v1",driver_scope:input.driver_scope,member_ordinal:n,label,complete_original_text:pin(sourceIdentity),complete_character_count:raw.length,parts,old_execution_status:"UNKNOWN"};
  const manifestRaw=render(manifest),manifestRow=await put(path+"/"+label+"/parts.json",manifestRaw);rows.push(manifestRow);
  return{manifest,manifestRaw,manifestPin:pin(manifestRow),rows};
 }
 async function reconstructedSavedText(saved){
  const chunks=[];let at=0,bytes=0;
  for(const part of saved.manifest.parts){
   const raw=await read(part.container,"captured-text/"+saved.manifest.label+"/"+part.index,true),p=J(raw);
   need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected&&p.stats.all_unsafe_numeric_lexemes_preserved,"whole saved scoped JSON");const v=p.value;
   need(v.schema==="heptatorch.public.tensor3908.single-member-scoped-text.v1"&&v.driver_scope===input.driver_scope&&v.member_ordinal===n&&v.label===saved.manifest.label&&v.part_index===chunks.length&&v.character_start===at&&v.byte_offset===bytes&&S.eq(v.complete_original_text,saved.manifest.complete_original_text)&&S.eq(id(v.exact_complete_fragment),v.complete_fragment_identity),"complete independent scoped text, contiguous offsets and identity");
   need(v.character_end_exclusive===at+v.exact_complete_fragment.length&&S.eq(v.complete_fragment_identity,part.fragment)&&v.character_end_exclusive===part.character_end_exclusive,"entire captured fragment unchanged");chunks.push(v.exact_complete_fragment);at=v.character_end_exclusive;bytes+=v.complete_fragment_identity.bytes;
  }
  const raw=chunks.join("");need(at===saved.manifest.complete_character_count&&bytes===saved.manifest.complete_original_text.bytes&&S.eq(id(raw),saved.manifest.complete_original_text),"whole saved captured text exact EOF");return raw;
 }
 function borrowA(){
  const rows=member.getLastInvocationCapture("A").events,out=[];
  for(let i=0;i<plan.complete_saved_ZIP_parts.length;i++){
   const p=plan.complete_saved_ZIP_parts[i].canonical_base64,events=rows.filter(x=>x.kind==="tool.GET"&&x.called&&x.returned&&!x.thrown&&x.complete_original_arguments.blob_sha===p.blob_sha);
   need(events.length>0,"original successful Phase A already read every saved ZIP text");
   const texts=events.map(x=>x.complete_original_return.structuredContent.content);need(texts.every(t=>typeof t==="string"&&t===texts[0]&&S.eq(id(t),pin(p))),"only actual whole already-read source texts");
   out.push({ordinal:i,complete_pin:pin(p),complete_raw:texts[0]});remembered(texts[0],p);
  }return out;
 }
 async function savePhase(phase){
  const original=member.getLastInvocationCapture(phase);need(original&&typeof original.complete_capture_raw==="string"&&original.complete_capture_identity,"complete primary and typed phase capture before any later IO");
  const f=member.factorCapture(phase,input.driver_scope+"-capturetext-v1",borrowed),m=f.manifest(),rows=[],readbacks=new Map(borrowed.map(x=>[x.complete_pin.blob_sha,x.complete_raw]));
  for(const part of m.complete_new_literal_containers){const c=f.newContainer(part.ordinal);rows.push(await put(c.path,c.complete_raw,c.pin));readbacks.set(c.pin.blob_sha,c.complete_raw);}
  const manifestRow=await put(path+"/phase-"+phase.toLowerCase()+"/capture-text-manifest.json",f.manifestRaw,f.manifestPin);rows.push(manifestRow);
  const checked=await Factor.reconstruct(f.manifestRaw,f.manifestPin,async p=>{need(readbacks.has(p.blob_sha),"only this phase's entire verified new readback or its actual Phase A text");return readbacks.get(p.blob_sha);});
  need(checked.complete_original_capture_raw===original.complete_capture_raw&&S.eq(checked.complete_original_capture,original.complete_capture_identity),"all durable/new and original-read text reconstruct exact original capture");
  const verification={schema:"heptatorch.public.tensor3908.single-member-phase-storage.v1",phase,driver_scope:input.driver_scope,member_ordinal:n,complete_original_capture:original.complete_capture_identity,complete_manifest:f.manifestPin,complete_verified_text_reads:checked.complete_verified_text_reads,new_literal_paths:rows,borrowed_inputs_came_from_same_actual_A:true,all_new_literals_whole_read_back_by_durable_IO:true,old_execution_status:"UNKNOWN"};
  rows.push(await put(path+"/phase-"+phase.toLowerCase()+"/capture-storage-verification.json",render(verification)));
  return{rows,manifest:pin(manifestRow),complete_original_capture:original.complete_capture_identity};
 }
 function portableJournal(){
  const b=boundary.snapshot();
  const value={schema:"heptatorch.public.tensor3908.single-member-driver-journal.v1",driver_scope:input.driver_scope,member_ordinal:n,old_execution_status:"UNKNOWN",complete_tool_events:b.complete_tool_events.map(e=>({ordinal:e.ordinal,kind:e.kind,complete_original_arguments:e.complete_original_arguments,called:e.called,return_present:e.return_present,throw_present:e.throw_present,complete_original_return:e.complete_original_return,complete_original_throw:e.complete_original_throw,secondary:e.secondary})),complete_state_events:b.complete_state_events,complete_state_values:b.complete_state_values,state_values_are_original_object_references_not_repeated_history_snapshots:true,complete_publications:publications,complete_phase_capture_identities:{A:local.complete_phase_A_local?.complete_capture_identity??null,B:local.complete_phase_B_local?.complete_capture_identity??null},automatic_retry:false,automatic_member_loop:false};
  return boundary.render(value);
 }
 async function capturePut(file,raw,expected){
  need(!stopped,"no new capture storage IO after failure");
  const receipt=await io.publish(file,raw,pin(expected));need(receipt.complete_remote_readback_verified===true&&S.eq(pin(receipt),pin(expected)),"complete bounded capture object readback");remembered(raw,expected);const saved={path:file,...pin(expected)};publishedRows.push(saved);return saved;
 }
 async function captureRead(expected,label){need(!stopped,"no capture read after failure");const raw=await io.read(pin(expected),label);need(S.eq(id(raw),pin(expected)),"complete separate graph object read");remembered(raw,expected);return raw;}
 async function run(expectedRef){
  need(!called&&!stopped,"one explicit manual invocation, never resume or retry");called=true;local.issued=true;
  try{
   need(authorization&&authorization.authorization==="ROOT_REVIEWED_TENSOR188_SINGLE_MEMBER_CAPTURE_V2"&&authorization.driver_publication===deps.driverPublication&&sha(deps.driverPublication),"actual driver publication and exact Root authorization");
   need(expectedRef&&sha(expectedRef.head)&&sha(expectedRef.tree),"Root current expected head/tree");
   need(boundary.state.get(guard)===undefined,"existing member driver guard refuses restart");boundary.state.set(guard,{status:"ISSUED_ONCE",member_ordinal:n,driver_scope:input.driver_scope,driver_publication:deps.driverPublication,old_execution_status:"UNKNOWN"});
   head=expectedRef.head;tree=expectedRef.tree;
   local.stage="READ_START";
   const st=member.read_template.complete_read_START,stRow=await put(path+"/read-start.json",st.raw,st.pin,true);
   const readProof=await commit("read-start",[stRow]);const back=await read(st.pin,"Root-read-START-after-commit");member.bindRead(back,st.pin,readProof.commit);
   local.stage="PHASE_A";
   try{phaseA=await boundary.operation("original-phase-A",member.read_template.request,()=>member.runRead(),()=>member.getLastInvocationCapture("A"));local.complete_phase_A_return={present:true,value:phaseA};}
   catch(e){local.complete_phase_A_throw={present:true,value:e};throw e;}
   finally{local.complete_phase_A_local=member.getLastInvocationCapture("A");}
   need(phaseA.status==="PREPARED_ONE_MEMBER_ROOT_MUST_CAPTURE_AND_PUBLISH_INTENT","exact original A outcome");
   borrowed=borrowA();
   local.stage="DURABLE_PHASE_A";
   const aCapture=await savePhase("A"),intent=phaseA.complete_intent,rows=aCapture.rows.slice(),capturedContainers=new Map();
   rows.push(await put(path+"/phase-a/complete-intent.json",intent.raw,intent.pin));
   for(const c of phaseA.complete_new_container_bodies){const saved=await scopedText("phase-a/captured-container-"+String(c.index).padStart(3,"0"),c.raw,c.pin);rows.push(...saved.rows);capturedContainers.set(c.pin.blob_sha,saved);}
   const aProof=await commit("phase-a-capture-and-intent",rows);
   const intentBack=await read(intent.pin,"committed-entire-original-intent");const publicationTemplate=member.bindPublishedIntent(intentBack,intent.pin,aProof.commit);
   local.stage="PUBLICATION_START";
   const ps=publicationTemplate.complete_publication_START,psRow=await put(path+"/publication-start.json",ps.raw,ps.pin,true),psProof=await commit("publication-start",[psRow]);
   member.bindPublication(await read(ps.pin,"Root-publication-START-after-commit"),ps.pin,psProof.commit);
   local.stage="PHASE_B";
   try{phaseB=await boundary.operation("original-phase-B",publicationTemplate.request,()=>member.runPublish(async p=>{need(capturedContainers.has(p.blob_sha),"only captured A containers committed before B");const saved=capturedContainers.get(p.blob_sha);need(S.eq(saved.manifest.complete_original_text,pin(p)),"exact requested captured body");return reconstructedSavedText(saved);}),()=>member.getLastInvocationCapture("B"));local.complete_phase_B_return={present:true,value:phaseB};}
   catch(e){local.complete_phase_B_throw={present:true,value:e};throw e;}
   finally{local.complete_phase_B_local=member.getLastInvocationCapture("B");}
   need(phaseB.status==="PASS_ONE_NEW_INDEPENDENT_MEMBER_ROOT_CHECKPOINT_PENDING","exact original B outcome");
   local.stage="DURABLE_PHASE_B";
   const bCapture=await savePhase("B"),cp=member.prospectiveCheckpoint(),bRows=bCapture.rows.slice();
   const cpRow=await put(path+"/checkpoint.json",cp.complete_checkpoint.raw,cp.complete_checkpoint.pin),indexRow=await put(path+"/complete-index.json",cp.complete_index.raw,cp.complete_index.pin);bRows.push(cpRow,indexRow);
   for(const c of phaseA.complete_new_container_bodies){await read(c.pin,"actual-B-container-commit-binding/"+c.index);bRows.push({path:path+"/member-containers/container-"+String(c.index).padStart(3,"0")+".json",...pin(c.pin)});}
   const cpProof=await commit("checkpoint-and-index",bRows);
   local.stage="POST_PUBLICATION_PROOF";
   const post=proofs.derive(cpProof,cpRow,indexRow),postRaw=render(post),postRow=await put(path+"/root-post-publication-proof.json",postRaw);
   const journal=portableJournal(),journalGraph=await Graph.persist(journal,path+"/driver/complete-capture-through-checkpoint-v2",capturePut,captureRead),journalStorage=await scopedText("driver/complete-capture-through-checkpoint",journal.raw,journal.pin);journalStorage.rows.unshift(...journalGraph.rows);journalStorage.complete_bounded_capture=journalGraph;
   const postProof=await commit("post-publication-proof",[postRow,...journalStorage.rows]);
   journalStorage.complete_graph_publication=Graph.confirmPublication(journalGraph,postProof);
   const parent={checkpoint:pin(cpRow),checkpoint_path:cpRow.path,publication:cpProof.commit,tree:cpProof.tree,member_index:pin(indexRow),member_index_path:indexRow.path,post_ref_proof:pin(postRow),proof_publication:postProof.commit};
   const confirmed=member.confirmCommittedCheckpoint(parent,{checkpoint:cp.complete_checkpoint.raw,member_index:cp.complete_index.raw,post_ref_proof:await read(postRow,"committed-original-post-ref-proof")});
   need(confirmed.status==="PASS_THIS_MEMBER_CHECKPOINT_COMMITTED","full original checkpoint and post-ref consumer");
   local.stage="COMPLETE_CAPTURE_BEFORE_RELEASE";
   const finalCapture=portableJournal();
   const release=member.releaseCommitted();
   const result={schema:"heptatorch.public.tensor3908.single-member-driver-result.v2",status:"PASS_ONE_MANUALLY_SELECTED_MEMBER_CHECKPOINT_AND_PROOF_COMMITTED",member_ordinal:n,complete_next_parent:parent,final_branch_head:head,final_branch_tree:tree,complete_phase_A_capture:aCapture,complete_phase_B_capture:bCapture,complete_committed_driver_journal:journalStorage.manifestPin,complete_committed_driver_graph:journalGraph,complete_final_capture:{raw:finalCapture.raw,pin:finalCapture.pin,complete_original_typed_capture:null,complete_capture_representation:finalCapture.complete_capture_representation,logical_fields_and_EOF_complete:true},complete_publication_summaries:checkpoints,confirmation:confirmed,release,old_execution_status:"UNKNOWN",automatic_retry:false,automatic_member_loop:false,next_member_started:false,Root_must_preserve_returned_final_capture:true,final_capture_includes_tail_after_last_commit:true,final_capture_remote_persistence_claimed:false,public_tensor_qualified:false};
   local.complete_primary_return={present:true,value:result};local.stage="RETURNED_COMPLETE";
   local.complete_phase_A_return={present:true,complete_saved_capture:aCapture};local.complete_phase_B_return={present:true,complete_saved_capture:bCapture};local.complete_phase_A_local=null;local.complete_phase_B_local=null;phaseA=null;phaseB=null;borrowed=[];capturedContainers.clear();verifiedTexts.clear();
   return result;
  }catch(e){stopped=true;local.complete_primary_throw={present:true,value:e};local.failed_stage=local.stage;local.stage="STOPPED_NO_AUTOMATIC_RECOVERY";try{local.complete_failed_member_capture={A:member.getLastInvocationCapture("A"),B:member.getLastInvocationCapture("B"),evidence:member.getEvidenceCapture()};}catch(s){local.secondary.push({stage:"same retained member snapshot",complete_original_throw:s});}throw e;}
 }
 const api=Object.freeze({source_pending:{status:"SOURCE_ONLY_SINGLE_MEMBER_DRIVER",member_ordinal:n,read_template:member.read_template,intent:null,publication_START:null,checkpoint:null,actual_started:false,old_execution_status:"UNKNOWN"},run,getLastInvocationCapture:()=>({complete_driver_local:local,complete_boundary_local:boundary.snapshot(),retained_original_member:member,complete_IO:io.audit()}),status:()=>({member_ordinal:n,stage:local.stage,issued:local.issued,stopped,old_execution_status:"UNKNOWN",automatic_member_loop:false}),retainedMember:()=>member});
 sessions.set(n,api);return api;
}
return Object.freeze({open,get:n=>sessions.get(n)??null,status:()=>({opened_ordinals:[...opened],automatic_member_loop:false,automatic_retry:false,old_execution_status:"UNKNOWN"})});
}
