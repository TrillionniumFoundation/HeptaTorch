async function reviewWide840OriginalStoredSemantics(E,readBlobRaw,capture,authorization){
"use strict";
const {U,UTF8,P,T,S,Git,fixed,opened,createProjector,createContextCore,createImageReview,createApplicationReview,createCaseReview}=E;
const C=fixed.app_contract,startChecks=T.checks();
T.need(authorization==="ROOT_REVIEWED_WIDE840_SEMANTIC_ONLY_V1","explicit single semantic-read authorization");
T.need(typeof readBlobRaw==="function"&&typeof capture==="function","fixed original input reader and synchronous capture");
const K=createContextCore(U,P,T,fixed),I=createImageReview(U,P,T,K,fixed),A=createApplicationReview(U,P,T,K,fixed),Case=createCaseReview(U,UTF8,P,T,fixed);
const byPath=new Map(fixed.files.map(f=>[f.path,f])),seen=new Set(),readReceipts=[],reportRows=[],errors=[],profileSummaries=[],referenceMeta={},phaseTerminals={},profileResults={},resourceReports={},caseOutcomes=[];
const state={stage:"STARTED",files:0,original_bytes:0,cases:0,captured_bytes:0,reports:0,maximum_one_case_original_bytes:0,maximum_one_report_bytes:0};
const MAX_CAPTURE=67108864,FINAL_RESERVE=2097152,MAX_REPORT=2097152;
function failure(e){return{name:String(e&&e.name||"Error"),message:String(e&&e.message||e),complete_stack:typeof e?.stack==="string"?e.stack:null,detail:e&&e.detail!==undefined?e.detail:null};}
function safe(v){if(v===undefined)return {missing_JSON_value:true};if(Array.isArray(v))return v.map(safe);if(v&&typeof v==="object"&&!(v instanceof Uint8Array)){const r={};for(const[k,x]of Object.entries(v))r[k]=safe(x);return r;}return v;}
function emit(name,value,final=false){
 T.need(typeof name==="string"&&/^[a-zA-Z0-9_./-]+\.json$/.test(name)&&!name.split("/").some(x=>x===".."||x===""),"fixed new semantic report path");
 const raw=P.canonical(safe(value))+"\n",identity=U.identity(raw),limit=final?MAX_CAPTURE:MAX_CAPTURE-FINAL_RESERVE;
 T.need(identity.bytes<=MAX_REPORT&&state.captured_bytes+identity.bytes<=limit,"complete derived report and total capture byte bounds",{name,identity,pending:state.captured_bytes,limit});
 const row={ordinal:reportRows.length,path:name,identity,expected_git_blob_sha:Git.gitBlob(U.utf8(raw))};
 const r=capture({kind:"complete-semantic-report",...row,raw});
 T.need(r===undefined,"capture must synchronously save complete raw text before any output IO");
 reportRows.push(row);state.captured_bytes+=identity.bytes;state.reports++;state.maximum_one_report_bytes=Math.max(state.maximum_one_report_bytes,identity.bytes);return row;
}
async function checkpoint(){T.need(typeof E.outputCheckpoint==="function","fixed complete-report output checkpoint");await E.outputCheckpoint({last_report_ordinal:reportRows.length-1,complete_cases:state.cases,complete_original_files:state.files});}
function stage(name,fn){state.stage=name;try{return fn();}catch(e){errors.push({stage:name,...failure(e)});return null;}}
function row(path){const r=byPath.get(path);T.need(r&&r.ordinal>=0&&r.ordinal<840,"exact original stored840 member",{path});return r;}
function begin(path){const f=row(path);T.need(!seen.has(f.ordinal),"each original selected file semantically read at most once",{path,ordinal:f.ordinal});seen.add(f.ordinal);return f;}
function record(f,receipt){T.need(receipt.ordinal===f.ordinal&&receipt.path===f.path&&P.valueEqual(receipt.identity,{bytes:f.bytes,sha256:f.sha256})&&receipt.complete_original_bytes_restored===true&&receipt.whole_SHA256_and_EOF_verified===true&&receipt.original_case_semantics_recomputed===false,"whole unchanged original stored-reader receipt");readReceipts.push(receipt);state.files++;state.original_bytes+=f.bytes;}
async function binary(path){const f=begin(path),out=await opened.readFile(f.ordinal,readBlobRaw);T.need(out&&out.bytes instanceof Uint8Array,"whole original binary member");record(f,out.receipt);T.need(P.valueEqual(U.identity(out.bytes),out.receipt.identity),"whole returned original bytes after range receipt");return out;}
async function json(path){const b=await binary(path),raw=UTF8.decode(b.bytes);return {value:P.parse(raw,path).value,identity:b.receipt.identity,receipt:b.receipt};}
async function project(path,select,onToken,countArray){
 const f=begin(path),j=createProjector(U,UTF8,{maximum_document_bytes:f.bytes,label:path,select,countArray},onToken);
 const receipt=await opened.readFile(f.ordinal,readBlobRaw,(bytes,range)=>{j.feed(bytes,range);});
 const proof=j.finish();record(f,receipt);return {receipt,projection:proof};
}
async function rowsDocument(path){
 const metadata=Object.create(null),rows=[],rowTokens=[];
 const proof=await project(path,p=>(p.length===1&&p[0]!=="rows")||(p.length===2&&p[0]==="rows"),token=>{
  if(token.path[0]==="rows"){const i=token.path[1];T.need(Number.isSafeInteger(i)&&i===rows.length,"all original JSON rows in exact order");rows.push(token.raw);rowTokens.push({index:i,identity:token.identity,start_character:token.start_character,end_character_exclusive:token.end_character_exclusive});}
  else{const key=token.path[0];T.need(!Object.prototype.hasOwnProperty.call(metadata,key),"unique full original metadata key");metadata[key]=P.parse(token.raw,path+"/"+key).value;}
 },p=>p.length===1&&p[0]==="rows");
 T.need(proof.projection.complete_array_counts[JSON.stringify(["rows"])]===rows.length,"complete original rows array count");
 return{metadata,rows,rowTokens,proof};
}
function sequence(){const sha=S.SHA.create();let count=0;return{add(v){sha.update(U.utf8(P.canonical(v)+"\n"));count++;},finish(){return{count,ordered_canonical_value_stream:sha.finish(),scope:"Every complete original row in original order; lossless typed value comparison uses a separate integer-token check."};}};}
function integerFields(v,fields,label){for(const k of fields)T.need(P.typeOf(v[k],v,k)==="int"&&typeof v[k]==="number"&&Number.isSafeInteger(v[k]),"original Python integer field "+label+"/"+k);}
const snapshotKeys=["path","dtype","numel","fields","status","different_fields"];
const replayKeys=["frames","snapshots","literal_factories","group_inventories","state_inventories","state_publications","gradient_queries","dtype_queries","dtype_updates","held_gradient_identities","held_state_identities","complete_opcode_census","all_commands_consumed","every_snapshot_bound_to_actual_handle","complete_literal_requests_exact","all_native_observer_assertions_replayed"];
function replayProjection(v,index){const x={index};for(const k of replayKeys){T.need(Object.prototype.hasOwnProperty.call(v,k),"complete original SavedReader replay field "+k);x[k]=v[k];}return x;}
const boundary={original_files:840,context_files:56,case_files:784,cases:112,original_whole_bytes:112578843,maximum_one_case_original_bytes:651912,maximum_original_JSON_bytes:16731102,maximum_derived_report_bytes:MAX_REPORT,maximum_total_captured_UTF8_bytes:MAX_CAPTURE,final_result_reserved_bytes:FINAL_RESERVE,original_encoded_part_cache_bytes:675000,original_inflated_range_bytes:900000,reference_and_one_native_aggregate_rows_retained_at_a_time:true,all840_raw_bodies_cached:false,actual_JS_heap_overhead_measured:false,remote_output_IO_inside_original_range_callback:false,complete_case_result_persisted_between_cases:true,unknown_output_IO_switches_to_capture_only:true,native_executed:false,Torch_executed:false,ZIP_downloaded:false};
let master=null,outer=null,historical=null,imageSummary=null,images=null,imageProjection=null;
try{
 state.stage="READ_COMPLETE_MASTER_AND_OUTER";
 master=(await json(K.A+"/report.json")).value;outer=(await json(K.A+"/outer-context.json")).value;
 T.need(Array.isArray(master.phases),"complete original master phase sequence");
 const admission=master.phases.filter(x=>x.label==="image-admission");T.need(admission.length===1,"one exact original image-admission command");
 const argv=admission[0].argv;
 function option(name){const positions=[];argv.forEach((x,i)=>{if(x===name)positions.push(i);});T.need(positions.length===1&&positions[0]+1<argv.length,"exact single original option "+name);return argv[positions[0]+1];}
 K.setRoots({producer_root:option("--producer-root"),gate_root:option("--gate-root"),baseline_root:option("--base"),upstream_root:option("--upstream")});
 const source=(await json(K.A+"/source-admission/report.json")).value;
 const sourceReview=stage("SOURCE_CONTEXT",()=>A.sourceAdmission(source));if(sourceReview)emit("contexts/source.json",sourceReview);
 historical=(await json(K.A+"/historical-reference/report.json")).value;
 state.stage="IMAGE_CONTEXT_PROJECTION";const imageErrors=[];
 imageProjection=await project(K.A+"/image-admission/report.json",I.select,token=>{try{I.accept(token);}catch(e){imageErrors.push({path:token.path,complete_token_identity:token.identity,...failure(e)});}});
 imageSummary=stage("IMAGE_CONTEXT_COMPLETE",()=>I.finish());
 if(imageErrors.length)errors.push(...imageErrors.map(e=>({stage:"IMAGE_CONTEXT_TOKEN",...e})));
 emit("contexts/image.json",{complete_projection:imageProjection,complete_review:imageSummary,complete_errors:imageErrors,status:imageSummary&&imageErrors.length===0?"PASS_RECEIVED_IMAGE_CONTEXT_ONLY":"FAIL_RECEIVED_IMAGE_CONTEXT"});
 images=imageSummary?.images||master.images;
 stage("FIXED_NATIVE_IMAGES",()=>{T.keys(images,["a","b"],"two whole originally recorded current images");for(const side of ["a","b"]){K.same(images[side].identity,fixed.native_image,"fixed actual current3870 native identity");K.same(images[side].identity,K.original("cold/"+side+"/native/heptatorch"),"whole original archive image identity");}return true;});
 const labels=["source","reference-restoration","image-admission","a/public48/native","a/public48/pure","a/wide8/native","a/wide8/pure","b/public48/native","b/public48/pure","b/wide8/native","b/wide8/pure"];
 for(const label of labels){
  state.stage="READ_COMPLETE_PHASE/"+label;
  phaseTerminals[label]=(await json(K.A+"/processes/"+label+"/runner.json")).value;
  for(const leaf of ["runner.stdout","runner.stderr"]){const f=await binary(K.A+"/processes/"+label+"/"+leaf);T.need(P.valueEqual(U.identity(f.bytes),f.receipt.identity),"whole original eleven-phase output stream");}
 }
 for(const side of ["a","b"])for(const profile of ["public48","wide8"]){
  const key=side+"/"+profile,folder=K.A+"/"+key;
  profileResults[key]=(await json(folder+"/result.json")).value;
  resourceReports[key]=(await json(folder+"/observed/report.json")).value;
  const resultReview=stage("PROFILE_RESULT_CONTEXT/"+key,()=>A.result(side,profile,profileResults[key]));
  const resourceReview=stage("RESOURCE_CONTEXT/"+key,()=>A.resource(side,profile,resourceReports[key],images));
  emit("contexts/"+side+"-"+profile+"-wrapper.json",{result:resultReview,resource:resourceReview,original_result:K.local(folder+"/result.json"),original_resource:K.local(folder+"/observed/report.json"),whole_resource_sampler_body_independently_received:false});
 }
 for(const profile of ["public48","wide8"]){
  state.stage="READ_COMPLETE_REFERENCE/"+profile;
  let reference=await rowsDocument(K.A+"/historical-reference/complete-originals/"+C.profiles[profile].reference_path);
  referenceMeta[profile]=stage("REFERENCE_CONTEXT/"+profile,()=>A.referenceMeta(profile,reference.metadata,reference.rows.length));
  emit("contexts/"+profile+"-reference.json",{complete_projection:reference.proof,complete_original_metadata:reference.metadata,review:referenceMeta[profile]});
  T.need(reference.rows.length===C.profiles[profile].case_count,"all original reference cases retained");
  for(const side of ["a","b"]){
   const key=side+"/"+profile,folder=K.A+"/"+key;state.stage="READ_COMPLETE_NATIVE_AGGREGATE/"+key;
   let native=await rowsDocument(folder+"/observed/native/report.json");
   const nativeReview=stage("NATIVE_PROFILE_CONTEXT/"+key,()=>A.nativeMeta(side,profile,native.metadata,native.rows.length,images));
   emit("contexts/"+side+"-"+profile+"-native.json",{complete_projection:native.proof,review:nativeReview});
   T.need(native.rows.length===C.profiles[profile].case_count&&native.rows.length===reference.rows.length,"all whole original native and reference rows");
   const snapshotSequence=sequence(),replaySequence=sequence(),independent={cases:0,cycles:0,frames:0,snapshots:0,fields:0,words:{},difference_count:0,failed_cases:[],complete_case_reports:[],original_snapshot_checks:null,original_complete_replays:null};
   for(let index=0;index<native.rows.length;index++){
    state.stage="COMPLETE_CASE/"+key+"/"+String(index).padStart(2,"0");
    const fixture=fixed.plans[profile].cases[index],casePath=folder+"/observed/native/"+String(index).padStart(2,"0")+"/",files={};let caseBytes=0;
    for(const leaf of Case.leaves){files[leaf]=await binary(casePath+leaf);caseBytes+=files[leaf].bytes.length;}
    T.need(caseBytes<=boundary.maximum_one_case_original_bytes,"exact fixed original seven-file maximum",{side,profile,index,caseBytes});state.maximum_one_case_original_bytes=Math.max(state.maximum_one_case_original_bytes,caseBytes);
    const nrow=P.parse(native.rows[index],"complete original native row/"+key+"/"+index).value,rrow=P.parse(reference.rows[index],"complete original reference row/"+profile+"/"+index).value;
    const lexicalErrors=[];try{I.originalJSON(native.rows[index],2,files["report.json"].receipt.identity);}catch(e){lexicalErrors.push(failure(e));}
    const reviewed=Case.reviewCase({side,profile,index,files,fixture,nativeRow:nrow,referenceRow:rrow,nativeImage:images[side].identity,nativeAggregateIdentity:K.local(folder+"/observed/native/report.json"),referenceRowToken:reference.rowTokens[index],nativeRowToken:native.rowTokens[index]});
    reviewed.complete_original_aggregate_row_raw_binding={only_exact_nested_indentation_removed:true,case_report_identity:files["report.json"].receipt.identity,complete_errors:lexicalErrors};
    if(lexicalErrors.length){reviewed.status="FAIL_COMPLETE_ORIGINAL_CASE_SEMANTIC_REVIEW";reviewed.complete_errors.push(...lexicalErrors.map(e=>({stage:"COMPLETE_ORIGINAL_ROW_RAW_BINDING",...e})));}
    const r=reviewed.wire_and_public_lifecycle,c=reviewed.exact_public_comparison;
    if(r)replaySequence.add(replayProjection(r,index));
    if(c){
     for(const snapshot of c.complete_snapshot_checks)snapshotSequence.add(Object.fromEntries(snapshotKeys.map(k=>[k,snapshot[k]])));
     for(const[k,n]of Object.entries(c.words))independent.words[k]=(independent.words[k]||0)+n;
     independent.snapshots+=c.snapshots;independent.fields+=c.fields;independent.difference_count+=c.difference_count;
    }
    independent.cases++;independent.cycles+=fixture.cycles.length;independent.frames+=r?r.frames:0;
    if(reviewed.status!=="PASS_COMPLETE_ORIGINAL_CASE_PUBLIC12_WIRE_AND_LIFECYCLE_ONLY")independent.failed_cases.push({index,name:fixture.name,status:reviewed.status,complete_error_count:reviewed.complete_errors.length,exact_field_difference_count:c?c.difference_count:null});
    const report=emit("cases/"+side+"/"+profile+"/"+String(index).padStart(2,"0")+".json",reviewed);
    independent.complete_case_reports.push(report);caseOutcomes.push({side,profile,index,name:fixture.name,status:reviewed.status,report,checks:reviewed.checks});state.cases++;await checkpoint();
   }
   independent.original_snapshot_checks=snapshotSequence.finish();independent.original_complete_replays=replaySequence.finish();
   state.stage="COMPLETE_ORIGINAL_QUALIFICATION/"+key;
   const qmeta=Object.create(null),actualSnapshots=sequence(),actualReplays=sequence(),arrayCounts={snapshot_checks:0,complete_replays:0};
   const qproof=await project(folder+"/qualification/report.json",p=>(p.length===1&&!["snapshot_checks","complete_replays"].includes(p[0]))||(p.length===2&&["snapshot_checks","complete_replays"].includes(p[0])),token=>{
    const v=P.parse(token.raw,"whole original qualification/"+key+"/"+token.path.join("/")).value;
    if(token.path.length===1){T.need(!Object.prototype.hasOwnProperty.call(qmeta,token.path[0]),"unique full original qualification metadata");qmeta[token.path[0]]=v;return;}
    const name=token.path[0];T.need(token.path[1]===arrayCounts[name],"complete original qualification rows in original order");arrayCounts[name]++;
    if(name==="snapshot_checks"){T.keys(v,snapshotKeys,"all original snapshot comparison keys");integerFields(v,["dtype","numel","fields"],"snapshot");actualSnapshots.add(v);}
    else {T.keys(v,["index"].concat(replayKeys),"all original complete SavedReader replay keys");integerFields(v,["index"].concat(replayKeys.filter(k=>!k.startsWith("all_")&&!k.startsWith("every_")&&!k.startsWith("complete_"))),"replay");for(const n of Object.values(v.complete_opcode_census))T.need(typeof n==="number"&&Number.isSafeInteger(n)&&n>=0,"complete original replay opcode integer");actualReplays.add(v);}
   },p=>p.length===1&&["snapshot_checks","complete_replays"].includes(p[0]));
   for(const name of Object.keys(arrayCounts))T.need(qproof.projection.complete_array_counts[JSON.stringify([name])]===arrayCounts[name],"whole original qualification array extent");
   const observedArrays={snapshot_checks:actualSnapshots.finish(),complete_replays:actualReplays.finish()};
   const join=stage("INDEPENDENT_PROFILE_AND_ORIGINAL_QUALIFICATION/"+key,()=>A.qualificationMeta(side,profile,qmeta,independent,observedArrays));
   const summary={schema:"heptatorch.main3870.original840.complete-profile-semantic-review.v1",side,profile,status:join?"PASS_COMPLETE_ORIGINAL_PROFILE_PUBLIC12_AND_SAVED_WIRE_ONLY":"FAIL_COMPLETE_ORIGINAL_PROFILE_SEMANTIC_REVIEW",independent,complete_original_qualification_projection:qproof,complete_original_qualification_metadata:qmeta,complete_original_ordered_sequences:observedArrays,complete_qualification_join:join,native_executed_here:false,Torch_executed_here:false,original_comparator_controls_reexecuted_here:false,original14_qualified:false};
   const report=emit("profiles/"+side+"-"+profile+".json",summary);
   profileSummaries.push({side,profile,status:summary.status,report,cases:independent.cases,cycles:independent.cycles,frames:independent.frames,snapshots:independent.snapshots,fields:independent.fields,words:independent.words,difference_count:independent.difference_count,failed_cases:independent.failed_cases});
   await checkpoint();native=null;
  }
  reference=null;
 }
 const historicalReview=stage("COMPLETE_REFERENCE_RESTORATION_CONTEXT",()=>A.referenceRestoration(historical,referenceMeta));
 if(historicalReview)emit("contexts/reference-restoration.json",historicalReview);
 const masterReview=stage("COMPLETE_MASTER_CONTEXT",()=>A.master(master,imageSummary||{images,context:outer.context},outer,profileResults,phaseTerminals));
 if(masterReview)emit("contexts/master.json",masterReview);
 state.stage="COMPLETE_ALL840_CENSUS";
 T.need(state.files===840&&seen.size===840&&state.original_bytes===112578843&&state.cases===112,"all840 whole originals and112 complete cases consumed",{state});
 T.need(readReceipts.slice().sort((a,b)=>a.ordinal-b.ordinal).every((r,i)=>r.ordinal===i),"all exact original ordinals once, none omitted");
 const totals={cases:0,cycles:0,frames:0,snapshots:0,fields:0,words:{},difference_count:0,failed_cases:0};
 for(const r of profileSummaries){for(const k of ["cases","cycles","frames","snapshots","fields","difference_count"])totals[k]+=r[k];totals.failed_cases+=r.failed_cases.length;for(const[k,v]of Object.entries(r.words))totals.words[k]=(totals.words[k]||0)+v;}
 stage("EXPECTED_COMPLETE_CURRENT_POPULATION",()=>{for(const[k,v]of Object.entries({cases:112,cycles:896,frames:87576,snapshots:21728,fields:260736}))T.need(totals[k]===v,"complete independent original population "+k,{actual:totals[k],expected:v});return true;});
 const pass=errors.length===0&&profileSummaries.length===4&&profileSummaries.every(x=>x.status==="PASS_COMPLETE_ORIGINAL_PROFILE_PUBLIC12_AND_SAVED_WIRE_ONLY")&&caseOutcomes.every(x=>x.status==="PASS_COMPLETE_ORIGINAL_CASE_PUBLIC12_WIRE_AND_LIFECYCLE_ONLY")&&totals.failed_cases===0&&totals.difference_count===0;
 state.stage=pass?"COMPLETE_PASS":"COMPLETE_SEMANTIC_FAIL";
 const result={schema:"heptatorch.main3870.original840.complete-stored-semantic-admission.v1",status:pass?"PASS_COMPLETE_RECEIVED112_CASE_PUBLIC12_NUMERIC_WIRE_AND_CONTEXT_ONLY":"FAIL_COMPLETE_RECEIVED112_CASE_SEMANTIC_REVIEW",original_run:fixed.original_run,original_source:C.source,Owner_source:C.Owner_source,complete_actual_images:images,original_transport_publication:fixed.transport_publication,original_receiver_result:fixed.transport_result,original_fixed840_roster:U.identity(P.canonical(fixed.files)),complete_original_report_reads:readReceipts,complete_profiles:profileSummaries,complete_case_outcomes:caseOutcomes,complete_derived_reports:reportRows.slice(),complete_errors:errors,complete_recomputed_population:totals,checks:T.checks()-startChecks,original_comparison_contract:C.comparison,original_public12_fields:C.public_fields,complete_archived14_fields:C.archived_reference_fields,source_review:fixed.source_derivation_identity,execution_boundary:boundary,actual_capture_before_final:{...state},all_selected_original_raw_bytes_individually_verified:true,only_saved_original_files_read:true,original_ZIP_TAR_downloaded_or_redecoded:false,new_native_executions:0,new_Torch_executions:0,original_qualifier_executions:0,private_Owner_memory_bytes_received:false,actual_ELF_binary_bytes_or_relocations_recomputed:false,original_resource_sampler_body_received:false,original_native_qualification_replaced:false,original14_qualified:false,option_fixture426_executed_on_current_image:false,old_Adam16_failures_replaced:false,four_historical_platform_ULP_differences:C.historical_four_ULP_differences,original_window2_finalization_failure_preserved:true,prior_receiver_failures_preserved:true,source_and_transport_PASS_not_substituted_for_numeric_checks:true};
 const final=emit("complete-semantic-result.json",result,true);
 return {status:result.status,complete_result:final,complete_captured_reports:reportRows.slice(),capture_state:{...state},all_original_byte_reads_completed:true};
}catch(e){
 const originalError=failure(e);state.stage="STOPPED_COMPLETE_ERROR";
 const result={schema:"heptatorch.main3870.original840.complete-stored-semantic-admission.v1",status:"FAIL_OR_INCOMPLETE_STORED_SEMANTIC_READ",complete_error:originalError,complete_prior_semantic_errors:errors,complete_read_receipts:readReceipts,complete_case_outcomes:caseOutcomes,complete_profiles:profileSummaries,complete_captured_reports:reportRows.slice(),state:{...state},execution_boundary:boundary,original_run:fixed.original_run,original_source:C.source,original_transport_result:fixed.transport_result,new_native_executions:0,new_Torch_executions:0,all_original_failures_preserved:true,automatic_retry_or_restart:false};
 const final=emit("complete-semantic-failure.json",result,true);
 return{status:result.status,complete_result:final,complete_captured_reports:reportRows.slice(),capture_state:{...state},all_original_byte_reads_completed:false};
}
}
