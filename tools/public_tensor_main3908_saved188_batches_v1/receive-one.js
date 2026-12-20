function createTensor3908IndependentSaved188Batch(deps,environment){
"use strict";
const {B,token,U,UTF8,codec,zipReader,Storage:S,C,Capture,IOFactory,sourceManifest,newSourcePublication,memberOrdinal}=deps,d=B.data(token),plan=d.plan,originalProfile=d.profile;
function need(v,s){if(!v)throw Error("Tensor3908 independent saved188: "+s);}
const eq=S.eq,pin=S.pin;
need(plan.whole_ZIP.bytes===4757234&&plan.whole_ZIP.sha256==="4ccce90ed48f5520421e80c3e20c99c03337863e3950ee0b83f2c7151f3d2fe7"&&plan.complete_original_members.length===188&&plan.census.total_bytes===51917423,"one unchanged complete saved ZIP and188-member plan");
need(plan.ZIP_profile.limits.maximum_member_bytes===16777216&&plan.ZIP_profile.limits.maximum_total_expanded_bytes===67108864&&plan.ZIP_profile.limits.maximum_entries===188,"unchanged original member/population bounds");
pin(sourceManifest);need(Number.isSafeInteger(memberOrdinal)&&memberOrdinal>=0&&memberOrdinal<188,"one explicit prepared member ordinal");let readUsed=false,publishUsed=false,readCapture=null,publishCapture=null;
function pending(){return{schema:"heptatorch.public.tensor3908.independent-saved188-batch-source-pending.v1",status:"HOLD_NEW_ROOT_GO_AND_BATCH_START_REQUIRED",complete_original_plan:d.planPin,complete_original_profile:B.profilePin,source_manifest:sourceManifest,source_publication:newSourcePublication,original_execution:{cell:"g16:244",execution_id:"tensor3908-saved188-root-once-01",status:"UNKNOWN",old_guard_reused:false,old_GO_reused:false,old_START_reused:false},batch_size:1,batch_member_ordinal:memberOrdinal,member_count:188,expected_total_expanded_bytes:51917423,storage_bounds:S.bounds,actual_ZIP_reads:0,actual_member_decodes:0,actual_GO:null,actual_START:null,actual_payload_publication:false,public_tensor_qualified:false};}
function expectedGO(scopeId){need(typeof scopeId==="string"&&/^[A-Za-z0-9][A-Za-z0-9._-]{0,95}$/.test(scopeId)&&/^[0-9a-f]{40}$/.test(newSourcePublication),"explicit new scope and actual new source publication");return{schema:"heptatorch.public.tensor3908.independent-saved188-root-go.v1",status:"ROOT_GO_NEW_INDEPENDENT_SINGLE_MEMBER_BATCHES",scope_id:scopeId,new_source_publication:newSourcePublication,source_manifest:sourceManifest,complete_original_profile:B.profilePin,complete_original_plan:d.planPin,original_saved_publications:originalProfile.fixed_publications,original_saved_ZIP:plan.whole_ZIP,original_execution:{execution_id:"tensor3908-saved188-root-once-01",cell:"g16:244",status:"UNKNOWN",GO:{blob_sha:"c709d0dffb372a22ba652c872351d84f1536a9cd",bytes:8244,sha256:"4bd2f87090c38d6b0987cca953b80cf40e3c4e801899f4aa47386af5033764e3"},START:{blob_sha:"f08393a825a495ce276544060e19c25d00df2e0b",bytes:7921,sha256:"1d1fb5efeb0a43b261860df42441221178f5161c9def7b60768b01dfca391e7b"}},first_member_ordinal:0,last_member_ordinal:187,maximum_members_per_batch:1,storage_bounds:S.bounds,requires_Root_published_intent_before_container_CREATE:true,requires_Root_published_checkpoint_before_next_batch:true,old_loader_or_guard_restart:false,old_raw_blob_or_old_member_receipt_CREATE:false,new_independent_saved_ZIP_read:true,nested_archives_decoded:false,archived_code_executed:false,native_or_Torch_executed:false,public_tensor_qualified:false};}
function requestBase(r,requireReadStart=true){
 need(r&&typeof r.scope_id==="string"&&typeof r.batch_id==="string"&&/^[A-Za-z0-9][A-Za-z0-9._-]{0,95}$/.test(r.batch_id)&&Number.isSafeInteger(r.member_ordinal)&&r.member_ordinal===memberOrdinal,"one exact member and new identifiers");pin(r.root_GO);need(/^[0-9a-f]{40}$/.test(r.root_GO_publication),"durably published new GO");if(requireReadStart){pin(r.read_START);need(/^[0-9a-f]{40}$/.test(r.read_START_publication),"durably published new read START");}if(r.member_ordinal===0)need(r.prior_checkpoint===null&&r.prior_publication===null,"start a new independent population at zero");else{pin(r.prior_checkpoint);need(/^[0-9a-f]{40}$/.test(r.prior_publication),"prior real Root publication");}
 need(r.root_GO.blob_sha!=="c709d0dffb372a22ba652c872351d84f1536a9cd"&&(!requireReadStart||r.read_START.blob_sha!=="f08393a825a495ce276544060e19c25d00df2e0b"),"old one-attempt authorization never reused");
}
function expectedReadSTART(r){requestBase(r,false);return{schema:"heptatorch.public.tensor3908.independent-saved188-read-start.v1",status:"START_NEW_INDEPENDENT_ONE_MEMBER_READ",scope_id:r.scope_id,batch_id:r.batch_id,member_ordinal:r.member_ordinal,root_GO:r.root_GO,root_GO_publication:r.root_GO_publication,source_manifest:sourceManifest,new_source_publication:newSourcePublication,complete_original_plan:d.planPin,complete_original_member:plan.complete_original_members[r.member_ordinal],prior_checkpoint:r.prior_checkpoint,prior_publication:r.prior_publication,only_one_member_decode:true,member_container_CREATES_permitted:false,old_execution_status:"UNKNOWN",old_guard_reused:false};}
function expectedPublicationSTART(r){requestBase(r);pin(r.intent);need(/^[0-9a-f]{40}$/.test(r.intent_publication),"Root published complete prepared intent before any body CREATE");return{schema:"heptatorch.public.tensor3908.independent-saved188-publication-start.v1",status:"START_NEW_INDEPENDENT_CAPTURED_MEMBER_PUBLICATION",scope_id:r.scope_id,batch_id:r.batch_id,member_ordinal:r.member_ordinal,root_GO:r.root_GO,read_START:r.read_START,read_START_publication:r.read_START_publication,source_manifest:sourceManifest,complete_original_plan:d.planPin,complete_durable_intent:r.intent,intent_publication:r.intent_publication,only_new_provenance_containers:true,original_ZIP_read_permitted:false,member_decode_permitted:false,old_execution_status:"UNKNOWN",one_publication_attempt:true};}
function provenance(r){requestBase(r);return{schema:"heptatorch.public.tensor3908.independent-saved188-provenance.v1",scope_id:r.scope_id,batch_id:r.batch_id,member_ordinal:r.member_ordinal,root_GO:pin(r.root_GO),batch_START:pin(r.read_START),source_manifest:sourceManifest,complete_original_plan:d.planPin,new_source_publication:newSourcePublication,original_execution_id:"tensor3908-saved188-root-once-01",original_execution_status:"UNKNOWN",original_scope_reclassified:false,original_ZIP:plan.whole_ZIP,independent_saved_ZIP_read:true,old_guard_reused:false,nested_archives_decoded:false,archived_code_executed:false,prior_checkpoint:r.prior_checkpoint,prior_publication:r.prior_publication};}
function makeEnvironment(capture,request,phase){
 need(environment&&environment.tools&&environment.state&&typeof environment.state.get==="function"&&typeof environment.state.set==="function","Root-owned immutable Git tools and synchronous state");
 const tools={};for(const[name,kind]of [["mcp__codex_apps__github_fetch_blob","GET"],["mcp__codex_apps__github_create_blob","CREATE"]]){
  need(typeof environment.tools[name]==="function","only explicit immutable Git tool "+kind);
  tools[name]=args=>capture.tool(kind,args,a=>environment.tools[name](a));
 }
 const state={
  get(key){capture.required("state.get.arguments",{key});let value;try{value=environment.state.get(key);}catch(e){capture.record("state.get.throw",{original_thrown_value:e});throw e;}capture.required("state.get.return",value);return value;},
  set(key,value){capture.required("state.set.arguments",{key,value});let returned;try{returned=environment.state.set(key,C.unpack(C.pack(value)));}catch(e){capture.record("state.set.throw",{original_thrown_value:e});throw e;}capture.required("state.set.return",returned);need(returned===undefined,"synchronous Root state.set");}
 };
 const namespace="tensor3908-independent188:"+request.scope_id+":"+String(request.member_ordinal).padStart(3,"0")+":"+phase;
 return IOFactory(U,raw=>deps.git(raw),deps.parseJSON,C,tools,state,namespace);
}
async function admitRequest(r,io,phase){
 requestBase(r);need(/^[0-9a-f]{40}$/.test(newSourcePublication),"actual new source publication required");
 const goRaw=await io.read(r.root_GO,"new-Root-GO"),go=S.parse(goRaw,r.root_GO,"new GO");need(eq(go,expectedGO(r.scope_id)),"entire new independent Root GO");
 const startRaw=await io.read(r.read_START,"new-read-START"),start=S.parse(startRaw,r.read_START,"new read START");need(eq(start,expectedReadSTART(r)),"entire new per-member read START");
 let parent=null;
 if(r.member_ordinal>0){
  const cpRaw=await io.read(r.prior_checkpoint,"prior-Root-published-checkpoint"),cp=S.parse(cpRaw,r.prior_checkpoint,"prior checkpoint");
  need(cp.schema===S.schemas.CHECKPOINT&&cp.status==="PASS_NEW_INDEPENDENT_BATCH_ROOT_CHECKPOINT"&&cp.scope_id===r.scope_id&&cp.member_ordinal===r.member_ordinal-1&&eq(cp.root_GO,r.root_GO)&&eq(cp.source_manifest,sourceManifest)&&eq(cp.complete_original_plan,d.planPin)&&cp.cumulative_members===r.member_ordinal&&cp.cumulative_expanded_bytes===plan.complete_original_members.slice(0,r.member_ordinal).reduce((n,m)=>n+m.expected_identity.bytes,0)&&cp.all_new_batch_outputs_durably_published===true&&cp.original_execution_status==="UNKNOWN"&&cp.old_guard_reused===false&&cp.public_tensor_qualified===false,"immediately preceding fully published independent member checkpoint");
  const indexRaw=await io.read(cp.complete_member_index,"prior-complete-member-index"),pm=plan.complete_original_members[r.member_ordinal-1],index=S.inspectIndex(indexRaw,cp.complete_member_index,pm);
  need(index.schema===S.schemas.INDEX&&index.status==="PASS_NEW_INDEPENDENT_MEMBER_BYTES_ONLY"&&eq(index.complete_original_member,pm)&&eq(index.complete_readback_identity,pm.expected_identity)&&index.complete_readback_crc32===pm.complete_producer_ZIP_metadata.crc32&&eq(index.independent_provenance.root_GO,r.root_GO)&&index.independent_provenance.scope_id===r.scope_id&&index.independent_provenance.member_ordinal===r.member_ordinal-1&&index.all_new_container_texts_read_back===true&&index.all_original_member_bytes_and_EOF_verified===true&&index.original_execution_status==="UNKNOWN"&&eq(index.independent_provenance.source_manifest,sourceManifest)&&eq(index.independent_provenance.complete_original_plan,d.planPin)&&eq(index.independent_provenance.batch_START,cp.batch_START)&&eq(index.publication_START,cp.publication_START)&&eq(index.complete_durable_intent,cp.complete_durable_intent)&&eq(index.independent_provenance.prior_checkpoint,cp.prior_checkpoint)&&index.independent_provenance.prior_publication===cp.prior_publication,"complete original prior index body, not merely a progress count");
  parent={...cp,checkpoint_identity:pin(r.prior_checkpoint)};
 }
 const old=await io.claim("tensor3908-independent188:"+r.scope_id+":"+String(r.member_ordinal).padStart(3,"0")+":"+phase);need(old===null,"new specific stage never previously claimed in this runtime; durable Root one-attempt policy also required");
 return{provenance:provenance(r),parent};
}
async function runRead(request,onCaptured){
 need(!readUsed,"one read/preparation attempt per new loader instance");readUsed=true;
 readCapture=Capture(C,U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096});
 return readCapture.run(async()=>{
  need(request?.mode==="prepare-one-new-independent-member","explicit new read mode");requestBase(request);
  const io=makeEnvironment(readCapture,request,"read"),admitted=await admitRequest(request,io,"read"),p=admitted.provenance,m=plan.complete_original_members[request.member_ordinal];
  readCapture.compactState("phase",{schema:"independent-batch-progress",scope_id:p.scope_id,batch_id:p.batch_id,member_ordinal:m.ordinal,phase:"READ_FIXED_SAVED_ZIP",part_index:null,status:"STARTED"});
  const zip=new Uint8Array(plan.whole_ZIP.bytes);let offset=0;
  for(let i=0;i<8;i++){
   const part=plan.complete_saved_ZIP_parts[i],raw=await io.read(part.canonical_base64,"original-saved-ZIP-part-"+i);
   need(raw.length===part.canonical_base64.bytes&&raw.length<=900000&&raw.length===4*Math.ceil(part.raw_identity.bytes/3)&&part.index===i&&part.start===offset,"complete unchanged original input extent");
   const bytes=codec.decodeBase64(raw);need(eq(U.identity(bytes),part.raw_identity)&&C.encodeBase64(bytes)===raw&&bytes.length===part.end-part.start,"complete original canonical input and raw identity");zip.set(bytes,offset);offset=part.end;
   readCapture.compactState("phase",{schema:"independent-batch-progress",scope_id:p.scope_id,batch_id:p.batch_id,member_ordinal:m.ordinal,phase:"READ_FIXED_SAVED_ZIP",part_index:i,status:"WHOLE_ORIGINAL_PART_VERIFIED"});
  }
  need(offset===plan.whole_ZIP.bytes&&eq(U.identity(zip),plan.whole_ZIP),"same complete original saved ZIP and EOF");
  const structure=zipReader.inspect(zip,plan.ZIP_profile);B.structure(token,structure);
  const decoded=zipReader.member(zip,structure,m.ordinal),receipt=B.member(token,m.ordinal,decoded.receipt,decoded.bytes);
  need(eq(U.identity(decoded.bytes),m.expected_identity)&&decoded.bytes.length<=16777216,"one complete original member within unchanged bound");
  const containers=m.storage_parts.map(interval=>S.makePart(p,m,interval,decoded.bytes.subarray(interval.start,interval.end)));
  const journal=io.audit();need(journal.complete_IO.every(r=>r.operation==="GET_GIT_BLOB")&&journal.unknown_creates.length===0&&journal.complete_state_failures.length===0,"read stage has no container CREATE or unreported IO failure");
  const intent=S.makeIntent(p,m,receipt,containers,journal);
  return{schema:"heptatorch.public.tensor3908.independent-saved188-prepared-batch.v1",status:"PREPARED_ONE_MEMBER_ROOT_MUST_CAPTURE_AND_PUBLISH_INTENT",independent_provenance:p,complete_intent:{raw:intent.raw,pin:intent.pin},complete_new_container_bodies:containers.map((r,index)=>({index,pin:r.pin,raw:r.raw})),complete_read_IO:journal,original_ZIP_complete_reads:1,original_member_decodes:1,new_container_CREATES:0,old_execution_status:"UNKNOWN",old_loader_restarted:false,all_member_reception_complete:false,public_tensor_qualified:false};
 },onCaptured);
}
async function runPublish(request,readPreparedContainer,onCaptured){
 need(!publishUsed,"one publication attempt per new loader instance");publishUsed=true;
 publishCapture=Capture(C,U,{maximum_events:4096,maximum_unique_string_bytes:268435456,large_string_threshold:4096});
 return publishCapture.run(async()=>{
  need(request?.mode==="publish-one-new-independent-captured-member"&&typeof readPreparedContainer==="function","explicit captured-only publication mode");requestBase(request);pin(request.intent);pin(request.publication_START);need(/^[0-9a-f]{40}$/.test(request.intent_publication)&&/^[0-9a-f]{40}$/.test(request.publication_START_publication),"Root-published intent and independent publication START");
  const io=makeEnvironment(publishCapture,request,"publish"),admitted=await admitRequest(request,io,"publish"),p=admitted.provenance,m=plan.complete_original_members[request.member_ordinal];
  const pubRaw=await io.read(request.publication_START,"publication-START"),pub=S.parse(pubRaw,request.publication_START,"publication START");need(eq(pub,expectedPublicationSTART(request)),"entire new publication START, no ZIP-read authorization");
  const intentRaw=await io.read(request.intent,"Root-published-complete-intent"),intent=S.inspectIntent(intentRaw,request.intent,p,m);
  const whole=new Uint8Array(m.expected_identity.bytes),verified=[];let offset=0;
  for(const row of intent.complete_part_containers){
   publishCapture.compactState("phase",{schema:"independent-batch-progress",scope_id:p.scope_id,batch_id:p.batch_id,member_ordinal:m.ordinal,phase:"PUBLISH_NEW_CONTAINER",part_index:row.index,status:"PREPARED_CAPTURE_REQUIRED"});
   let raw;try{raw=await readPreparedContainer(row.container);}catch(e){publishCapture.record("prepared-container-callback.throw",{original_thrown_value:e});throw e;}
   publishCapture.required("prepared-container-callback.return",{pin:row.container,complete_raw:raw});
   S.inspectPart(raw,row.container,p,m,m.storage_parts[row.index]);
   const published=await io.publish("member-"+m.ordinal+"-part-"+row.index,raw,row.container);
   need(published.complete_remote_readback_verified===true&&eq(pin(published),row.container),"new container publication is completely read back");
   const back=await io.read(row.container,"member-container-confirmed-"+row.index),parsed=S.inspectPart(back,row.container,p,m,m.storage_parts[row.index]);
   need(parsed.start===offset,"contiguous reassembly of only this member");whole.set(parsed.bytes,offset);offset=parsed.end;
   verified.push({...parsed,bytes:undefined,complete_container_remote_readback:true});
   delete verified[verified.length-1].bytes;
  }
  need(offset===whole.length&&eq(U.identity(whole),m.expected_identity)&&codec.crc32(whole)===m.complete_producer_ZIP_metadata.crc32,"all original raw bytes, whole member SHA/CRC and EOF after storage");
  const index=S.makeIndex(p,request.intent,intent,m,request.publication_START,verified,U.identity(whole),codec.crc32(whole));
  const indexPublished=await io.publish("member-"+m.ordinal+"-complete-index",index.raw,index.pin);
  need(indexPublished.complete_remote_readback_verified===true&&eq(pin(indexPublished),index.pin),"whole new member index publication");
  const checkpoint=S.makeCheckpoint(index.raw,index.pin,indexPublished,admitted.parent,plan);
  const journal=io.audit();need(journal.unknown_creates.length===0&&journal.complete_state_failures.length===0,"no hidden publication failure or unknown");
  return{schema:"heptatorch.public.tensor3908.independent-saved188-published-batch.v1",status:"PASS_ONE_NEW_INDEPENDENT_MEMBER_ROOT_CHECKPOINT_PENDING",independent_provenance:p,complete_member_index:index.pin,complete_index_raw:index.raw,complete_expected_Root_checkpoint:{raw:checkpoint.raw,pin:checkpoint.pin},complete_publication_IO:journal,Root_must_capture_publish_readback_and_ref_checkpoint_before_next_member:true,original_ZIP_reads_in_this_phase:0,member_decodes_in_this_phase:0,old_execution_status:"UNKNOWN",old_guard_reused:false,public_tensor_qualified:false};
 },onCaptured);
}
return Object.freeze({pending,expectedGO,expectedReadSTART,expectedPublicationSTART,runRead,runPublish,readCapture:()=>readCapture?.snapshot()??null,publicationCapture:()=>publishCapture?.snapshot()??null,originalReadThrow:()=>readCapture?.originalThrown()??{present:false},originalPublicationThrow:()=>publishCapture?.originalThrown()??{present:false},originalReadReturn:()=>readCapture?.originalReturned()??{present:false},originalPublicationReturn:()=>publishCapture?.originalReturned()??{present:false},readCapturedOriginalValue:index=>readCapture?.originalValue(index)??{present:false},publicationCapturedOriginalValue:index=>publishCapture?.originalValue(index)??{present:false}});
}
