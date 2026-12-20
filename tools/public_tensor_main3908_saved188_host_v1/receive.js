function createTensor3908Saved188LocalCapture(){
"use strict";
let stateKey=null,stateRaw=null,firstFailureRaw=null,finalFailureRaw=null,terminalRaw=null,returnRaw=null,hasPrimary=false,primaryValue;
const secondary=[];
function describe(value){
 const type=value===null?"null":typeof value,r={value_type:type,name:"ThrownValue",message:type==="undefined"?"undefined":type==="null"?"null":"<unavailable>",stack:null};
 try{if(value!==null&&value!==undefined&&typeof value.name==="string")r.name=value.name;else if(type==="object"||type==="function")r.name="Error";}catch(e){r.name_inspection_failed=true;}
 try{r.message=String(value!==null&&value!==undefined&&value.message!==undefined?value.message:value);}catch(e){r.message_inspection_failed=true;}
 try{if(value!==null&&value!==undefined&&typeof value.stack==="string")r.stack=value.stack;}catch(e){r.stack_inspection_failed=true;}
 return r;
}
function state(key,value){const raw=JSON.stringify(value,null,2)+"\n";stateKey=key;stateRaw=raw;return JSON.parse(raw);}
function primary(value){if(!hasPrimary){hasPrimary=true;primaryValue=value;}}
function recordSecondary(stage,value){secondary.push({stage,value,description:describe(value)});}
function descriptions(){return secondary.map((r,index)=>({index,stage:r.stage,complete_error:{...r.description}}));}
function serializable(){return{schema:"heptatorch.public.tensor3908.saved188-local-capture.v1",status:"LOCAL_CAPTURE_NOT_A_DURABLE_RECEIPT",complete_last_state_key:stateKey,complete_last_state_raw:stateRaw,complete_terminal_raw:terminalRaw,complete_primary_return_raw:returnRaw,original_primary_present:hasPrimary,complete_original_primary_error:hasPrimary?describe(primaryValue):null,complete_first_failure_raw:firstFailureRaw,complete_final_failure_raw:finalFailureRaw,complete_secondary_errors:descriptions()};}
function snapshot(){return{...serializable(),original_primary_value:primaryValue,complete_secondary_values:secondary.map((r,index)=>({index,stage:r.stage,value:r.value}))};}
return Object.freeze({describe,state,primary,secondary:recordSecondary,descriptions,serializable,snapshot,firstFailure(raw){if(firstFailureRaw===null)firstFailureRaw=raw;},finalFailure(raw){finalFailureRaw=raw;},terminal(raw){terminalRaw=raw;},returned(value){returnRaw=JSON.stringify(value,null,2)+"\n";}});
}
function createTensor3908Saved188Receiver(deps,load,store){
"use strict";
const {B,token,U,UTF8,codec,zipReader,streamingSHA256,IO,hostSourcePins}=deps,d=B.data(token),p=d.profile,plan=d.plan,eq=B.equal;let used=false;
function need(v,s){if(!v)throw Error("Tensor3908 saved188 execution: "+s);}
function pin(x){return B.pin(x);}
function b64(bytes){const a="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";let out="",block="";for(let n=0;n<bytes.length;n+=3){const x=bytes[n],y=n+1<bytes.length?bytes[n+1]:0,z=n+2<bytes.length?bytes[n+2]:0;block+=a[x>>>2]+a[((x&3)<<4)|(y>>>4)]+(n+1<bytes.length?a[((y&15)<<2)|(z>>>6)]:"=")+(n+2<bytes.length?a[z&63]:"=");if(block.length>=32768){out+=block;block="";}}return out+block;}
const localCapture=createTensor3908Saved188LocalCapture();
function error(e){return localCapture.describe(e);}
function saveState(key,value){return store(key,localCapture.state(key,value));}
function failureIOSnapshot(stage){try{return IO.snapshot();}catch(secondary){localCapture.secondary(stage,secondary);return{status:"IO_SNAPSHOT_FAILED",complete_error:error(secondary)};}}
function publicationIdentity(x,raw,label){need(x&&x.whole_readback===true&&eq(B.identity(x),U.identity(raw))&&x.blob_sha===IO.gitBlobSha(raw),"whole durable publication and readback "+label);return pin(x);}
async function read(x,label){const raw=await IO.read(x);B.exact(raw,x,label);return raw;}
function pending(){return{...B.pending(token),complete_host_source_pins:hostSourcePins,required_mode:"receive-fixed188-original-members-once",Root_GO:null,Root_START:null,actual_ZIP_parts_read:0,actual_members_decoded:0};}
async function execute(request){
 if(!request||request.mode==="pending")return pending();
 need(request.mode==="receive-fixed188-original-members-once"&&!used,"one explicit fixed188 byte reception per instance");used=true;
 need(IO&&typeof IO.read==="function"&&typeof IO.publish==="function"&&typeof IO.snapshot==="function"&&typeof load==="function"&&typeof store==="function","explicit complete durable interface");
 need(typeof request.execution_id==="string"&&/^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$/.test(request.execution_id)&&request.root_go&&request.start&&/^[0-9a-f]{40}$/.test(request.root_go_publication),"durable Root GO and START required before payload access");
 const key="T3908SAVED188:ONCE:"+p.fixed_original_ZIP.sha256;
 need(load(key)===undefined,"this fixed original ZIP member reception has never started");
 const base={schema:"heptatorch.public.tensor3908.saved188-original-byte-execution.v1",execution_id:request.execution_id,fixed_profile:B.profilePin,complete_plan:d.planPin,complete_host_source_pins:hostSourcePins,Root_GO:pin(request.root_go),Root_GO_publication:request.root_go_publication,START:pin(request.start),fixed_saved_publications:p.fixed_publications,complete_saved_join:p.required_inputs["saved/join_result"],original_ZIP:plan.whole_ZIP};
 let started=false,completed=[],savedParts=[],sourcePlanPublication=null,structurePublication=null,verifiedInputParts=[],current=null;
 try{
  const go=B.parse(await read(request.root_go,"Root GO"),"Root GO"),start=B.parse(await read(request.start,"durable START"),"durable START");
  const expectedGo={schema:"heptatorch.public.tensor3908.saved188-byte-root-go.v1",status:"ROOT_GO_SAVED_ZIP_MEMBER_BYTES_ONLY",execution_id:request.execution_id,fixed_profile:B.profilePin,complete_plan:d.planPin,complete_host_source_pins:hostSourcePins,fixed_saved_publications:p.fixed_publications,complete_saved_join:p.required_inputs["saved/join_result"],original_ZIP:plan.whole_ZIP,single_call_only:true,decode_nested_archives:false,execute_archived_code:false,public_tensor_qualified:false};
  const expectedStart={schema:"heptatorch.public.tensor3908.saved188-byte-start.v1",status:"START",execution_id:request.execution_id,root_go:pin(request.root_go),root_go_publication:request.root_go_publication,fixed_profile:B.profilePin,complete_plan:d.planPin,complete_host_source_pins:hostSourcePins,mode:"receive-fixed188-original-members-once",single_call_only:true};
  need(eq(go,expectedGo)&&eq(start,expectedStart),"complete exact Root GO and START bind the complete source and saved-byte scope");
  saveState(key,{...base,status:"STARTED",completed_members:[],verified_ZIP_parts:[],current_member:null});started=true;
  const sourceRaw=d.planRaw;
  sourcePlanPublication=publicationIdentity(await IO.publish(sourceRaw,"tensor3908/saved188/complete-source-plan.json"),sourceRaw,"complete source plan");
  need(eq(sourcePlanPublication,d.planPin),"durable complete source plan identical to preflight");
  const zip=new Uint8Array(plan.whole_ZIP.bytes),wholeHash=streamingSHA256.create();let offset=0;
  for(let i=0;i<8;i++){
   const q=plan.complete_saved_ZIP_parts[i],text=await read(q.canonical_base64,"saved ZIP part"+i);
   need(text.length===q.canonical_base64.bytes&&text.length===4*Math.ceil(q.raw_identity.bytes/3)&&text.length<=p.bounds.maximum_base64_text_bytes,"entire bounded canonical base64 saved ZIP part "+i);
   const bytes=codec.decodeBase64(text);
   need(bytes instanceof Uint8Array&&eq(U.identity(bytes),q.raw_identity)&&b64(bytes)===text&&q.index===i&&q.start===offset&&bytes.length===q.end-q.start,"complete original saved ZIP raw interval "+i);
   zip.set(bytes,offset);wholeHash.update(bytes);offset=q.end;
   verifiedInputParts.push({index:i,start:q.start,end:q.end,raw_identity:{...q.raw_identity},canonical_base64:pin(q.canonical_base64),whole_receipt:pin(q.whole_receipt)});
   saveState(key,{...base,status:"STARTED",complete_source_plan:sourcePlanPublication,verified_ZIP_parts:verifiedInputParts.slice(),completed_members:[],current_member:null});
  }
  need(offset===plan.whole_ZIP.bytes&&eq(wholeHash.finish(),plan.whole_ZIP),"all eight original byte parts and exact whole ZIP SHA/EOF");
  const structure=zipReader.inspect(zip,plan.ZIP_profile);B.structure(token,structure);
  const structureRaw=JSON.stringify(structure,null,2)+"\n";
  need(U.identity(structureRaw).bytes<=p.bounds.maximum_metadata_text_bytes,"whole original structure publication bound");
  structurePublication=publicationIdentity(await IO.publish(structureRaw,"tensor3908/saved188/complete-ZIP-structure.json"),structureRaw,"complete original structure");
  let wholeBytes=0,base64Bytes=0,partCount=0,selectedFiles=0,selectedBytes=0,inventoryFiles=0,opaqueFiles=0,metadataFiles=0,emptyFiles=0;
  for(let ordinal=0;ordinal<plan.complete_original_members.length;ordinal++){
   const expected=plan.complete_original_members[ordinal],decoded=zipReader.member(zip,structure,ordinal),bytes=decoded.bytes;
   const originalReceipt=B.member(token,ordinal,decoded.receipt,bytes);
   const before=Object.freeze({bytes:bytes.length,sha256:U.digest(bytes)});
   need(eq(before,expected.expected_identity)&&eq(before,originalReceipt.expanded),"independent immutable full-byte snapshot before publication");
   current={ordinal,name:expected.name,complete_identity:before,parts:[]};
   saveState(key,{...base,status:"STARTED",complete_source_plan:sourcePlanPublication,complete_ZIP_structure:structurePublication,verified_ZIP_parts:verifiedInputParts.slice(),completed_members:completed.slice(),current_member:current});
   for(const interval of expected.storage_parts){
    const part=bytes.subarray(interval.start,interval.end),rawIdentity=U.identity(part);
    need(interval.index===current.parts.length&&interval.start===interval.index*675000&&interval.end===Math.min(interval.start+675000,before.bytes)&&part.length===interval.end-interval.start&&part.length<=p.bounds.raw_storage_part_bytes,"exact bounded original member interval");
    if(interval.raw_identity!==null)need(eq(rawIdentity,interval.raw_identity),"original whole inventory raw-part identity");
    const encoded=b64(part);
    need(encoded.length===interval.canonical_base64_bytes&&encoded.length<=p.bounds.maximum_base64_text_bytes&&eq(U.identity(codec.decodeBase64(encoded)),rawIdentity),"canonical base64 preserves every byte including empty/binary files");
    const textIdentity=U.identity(encoded),label="tensor3908/saved188/members/"+String(ordinal).padStart(3,"0")+"/part-"+String(interval.index).padStart(3,"0")+".b64";
    const published=publicationIdentity(await IO.publish(encoded,label),encoded,"original member part");
    need(eq(B.identity(published),textIdentity),"stored whole encoded bytes retain full original identity");
    const receipt=B.freeze({index:interval.index,start:interval.start,end:interval.end,raw_identity:rawIdentity,canonical_base64:published,complete_text_readback:true,canonical_roundtrip_verified:true,original_inventory_raw_identity:interval.raw_identity});
    current.parts.push(receipt);savedParts.push({member_ordinal:ordinal,member_name:expected.name,...receipt});partCount++;base64Bytes+=encoded.length;
    saveState(key,{...base,status:"STARTED",complete_source_plan:sourcePlanPublication,complete_ZIP_structure:structurePublication,verified_ZIP_parts:verifiedInputParts.slice(),completed_members:completed.slice(),current_member:{...current,parts:current.parts.slice()}});
   }
   need(current.parts.length===expected.storage_parts.length&&current.parts.reduce((n,x)=>n+x.raw_identity.bytes,0)===before.bytes&&eq(U.identity(bytes),before),"complete whole member unchanged across all awaited publications");
   const memberResult={schema:"heptatorch.public.tensor3908.saved188-original-member.v1",status:"PASS_COMPLETE_ORIGINAL_MEMBER_BYTES_ONLY",fixed_profile:B.profilePin,complete_plan:d.planPin,complete_saved_join:p.required_inputs["saved/join_result"],whole_ZIP:plan.whole_ZIP,ordinal,name:expected.name,name_hex:expected.name_hex,role:expected.role,complete_identity:before,complete_original_ZIP_receipt:originalReceipt,complete_producer_ZIP_metadata:expected.complete_producer_ZIP_metadata,complete_original_inventory_row:expected.complete_original_inventory_row,complete_selected_original_row:expected.complete_selected_original_row,complete_parts:current.parts,part_count:current.parts.length,original_physical_records_are_historical:true,all_raw_bytes_and_EOF_preserved:true,all_stored_text_fully_read_back:true,whole_member_not_forced_to_UTF8:true,nested_archive_decoded:false,archived_code_executed:false,actual_native_or_Torch_executed:false,original_failure_reclassified:false,public_tensor_qualified:false};
   const memberRaw=JSON.stringify(memberResult,null,2)+"\n";
   need(U.identity(memberRaw).bytes<=p.bounds.maximum_member_index_bytes,"complete member index remains bounded");
   const memberPin=publicationIdentity(await IO.publish(memberRaw,"tensor3908/saved188/members/"+String(ordinal).padStart(3,"0")+"/complete-member.json"),memberRaw,"complete member index");
   completed.push(B.freeze({ordinal,name:expected.name,role:expected.role,complete_identity:before,complete_member_receipt:memberPin,part_count:current.parts.length,original_inventory_ordinal:expected.complete_original_inventory_row?.ordinal??null,selected_original_path:expected.complete_selected_original_row?.original_path??null}));
   wholeBytes+=before.bytes;if(before.bytes===0)emptyFiles++;
   if(expected.complete_original_inventory_row)inventoryFiles++;
   if(expected.role==="selected-original"){selectedFiles++;selectedBytes+=before.bytes;}else if(expected.role==="opaque-control-file")opaqueFiles++;else metadataFiles++;
   current=null;
   saveState(key,{...base,status:"STARTED",complete_source_plan:sourcePlanPublication,complete_ZIP_structure:structurePublication,verified_ZIP_parts:verifiedInputParts.slice(),completed_members:completed.slice(),current_member:null,complete_member_bytes:wholeBytes});
  }
  need(completed.length===188&&wholeBytes===51917423&&partCount===242&&base64Bytes===69223472&&emptyFiles===25&&inventoryFiles===175&&selectedFiles===158&&selectedBytes===33880354&&metadataFiles===18&&opaqueFiles===12,"all complete original populations and bounded storage census");
  need(completed.every((r,i)=>r.ordinal===i&&r.name===plan.complete_original_members[i].name&&eq(r.complete_identity,plan.complete_original_members[i].expected_identity)),"no original name or byte identity omitted or duplicated");
  const terminal={...base,status:"PASS_ALL188_ORIGINAL_MEMBER_BYTES_ONLY",complete_source_plan:sourcePlanPublication,complete_ZIP_structure:structurePublication,complete_verified_ZIP_parts:verifiedInputParts,complete_members:completed,complete_published_parts:savedParts,member_count:188,complete_expanded_bytes:wholeBytes,complete_storage_part_references:partCount,complete_base64_text_bytes:base64Bytes,empty_member_count:emptyFiles,original_inventory_files_bound:inventoryFiles,complete_selected_files:selectedFiles,complete_selected_bytes:selectedBytes,receipt_metadata_files:metadataFiles,opaque_control_files:opaqueFiles,original_global_failure:plan.original_global_failure,all_original_member_bytes_durably_received:true,all_175_original_inventory_intervals_bound:true,original_failure_reclassified:false,original_failed_export_reclassified:false,original_limits_changed:false,nested_archives_decoded:false,archived_code_executed:false,native_or_Torch_executed:false,public_tensor_qualified:false,qualification:"HOLD_NUMERICAL_AND_PROCESS_GATES_SEPARATE",complete_IO_before_terminal:IO.snapshot()};
  const raw=JSON.stringify(terminal,null,2)+"\n";
  need(U.identity(raw).bytes<=p.bounds.maximum_metadata_text_bytes,"complete success terminal within16MiB text cap");
  localCapture.terminal(raw);
  saveState(key,{...terminal,status:"TERMINAL_CAPTURED_BEFORE_PUBLICATION",complete_terminal_raw:raw});
  const result=publicationIdentity(await IO.publish(raw,"tensor3908/saved188/complete-original-member-reception.json"),raw,"complete success terminal");
  const outer={schema:"heptatorch.public.tensor3908.saved188-original-byte-return.v1",status:terminal.status,execution_id:request.execution_id,complete_terminal:result,complete_final_IO:IO.snapshot(),member_count:188,complete_expanded_bytes:wholeBytes,complete_storage_part_references:partCount,complete_selected_files:158,complete_selected_bytes:33880354,original_failure_reclassified:false,public_tensor_qualified:false};
  localCapture.returned(outer);
  saveState(key,{...outer,status:"PASS",complete_terminal_raw:null});return outer;
 }catch(e){
  localCapture.primary(e);
  try{
   const failure={...base,status:"FAIL_OR_UNKNOWN_STOP_NO_RETRY",durable_START_entered:started,complete_original_error:error(e),complete_source_plan:sourcePlanPublication,complete_ZIP_structure:structurePublication,complete_verified_ZIP_parts:verifiedInputParts,complete_members_before_failure:completed,complete_published_parts_before_failure:savedParts,complete_current_member:current,complete_IO_before_failure_publication:failureIOSnapshot("initial_failure_IO_snapshot"),complete_terminal_raw:localCapture.serializable().complete_terminal_raw,complete_primary_return_raw:localCapture.serializable().complete_primary_return_raw,original_failure_reclassified:false,public_tensor_qualified:false,actual_native_or_Torch_executed:false,automatic_retry_permitted:false};
   const raw=JSON.stringify(failure,null,2)+"\n";localCapture.firstFailure(raw);
   let stateCaptured=true,saved=null,publicationErrorPresent=false,publicationError;
   try{saveState(key,{...failure,complete_failure_raw:raw});}
   catch(secondary){localCapture.secondary("initial_failure_state_callback",secondary);stateCaptured=false;}
   if(stateCaptured){
    try{saved=publicationIdentity(await IO.publish(raw,"tensor3908/saved188/complete-failure-or-unknown.json"),raw,"complete failure");}
    catch(secondary){publicationErrorPresent=true;publicationError=secondary;localCapture.secondary("failure_publication",secondary);}
   }
   const finalFailure={...failure,complete_failure:saved,complete_failure_raw:raw,failure_publication_attempted:stateCaptured,failure_publication_skipped_after_state_error:!stateCaptured,complete_failure_publication_error:publicationErrorPresent?error(publicationError):null,complete_secondary_capture_errors:localCapture.descriptions(),complete_final_IO:failureIOSnapshot("final_failure_IO_snapshot")};
   finalFailure.complete_secondary_capture_errors=localCapture.descriptions();
   localCapture.finalFailure(JSON.stringify(finalFailure,null,2)+"\n");
   if(stateCaptured){
    try{saveState(key,finalFailure);}
    catch(secondary){localCapture.secondary("final_failure_state_callback",secondary);finalFailure.complete_secondary_capture_errors=localCapture.descriptions();localCapture.finalFailure(JSON.stringify(finalFailure,null,2)+"\n");}
   }
  }catch(secondary){localCapture.secondary("failure_capture_handler",secondary);}
  if(e!==null&&(typeof e==="object"||typeof e==="function")){
   try{Object.defineProperty(e,"complete_saved188_capture",{value:localCapture.snapshot(),configurable:true});}
   catch(secondary){localCapture.secondary("primary_error_capture_attachment",secondary);}
  }
  throw e;
 }
}
return Object.freeze({pending,execute,encodeCanonicalBase64:b64,snapshot:localCapture.snapshot});
}
