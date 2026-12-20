function createMain3908Original48FiniteCaseReview(U,UTF8,P,T,fixed) {
"use strict";
const leaves=["frames.json","report.json","requests.frames.bin","responses.frames.bin","stderr.bin","stdout-after-eof.bin","transport.json"];
function need(v,m,d){T.need(v,m,d);}
function decode(file,label){const raw=UTF8.decode(file.bytes),p=P.parse(raw,label);return {raw,value:p.value,stats:p.stats};}
function exception(e){return {name:String(e.name||"Error"),message:String(e.message||e),complete_stack:typeof e.stack==="string"?e.stack:null,detail:e.detail===undefined?null:e.detail};}
function reviewCase(a){
 need(a&&["a","b"].includes(a.side)&&["f32step16","f64step16","original16"].includes(a.profile)&&Number.isSafeInteger(a.index),"fixed original case locator");
 const profile=fixed.profiles[a.profile];need(T.profile===a.profile&&T.protocol===profile.protocol,"current three-profile reader instance");need(a.index>=0&&a.index<profile.case_count,"case inside exact original profile");need(a.files&&T.eq(Object.keys(a.files).sort(),leaves.slice().sort()),"all seven whole original case files");
 const prefix=(a.profile==="original16"?"applications/step16x2/original-adam16/"+a.side+"/observed/native/":"applications/step16x2/"+a.side+"/"+a.profile+"/observed/native/")+String(a.index).padStart(2,"0")+"/";
 const originalInputs=leaves.map(name=>{const f=a.files[name];need(f&&f.bytes instanceof Uint8Array&&f.receipt&&f.receipt.path===prefix+name&&f.receipt.complete_original_bytes_restored===true&&f.receipt.whole_SHA256_and_EOF_verified===true,"exact saved original file path and receipt");need(T.eq(U.identity(f.bytes),f.receipt.identity),"whole original case body after reader return");return {name,ordinal:f.receipt.ordinal,path:f.receipt.path,identity:f.receipt.identity};});
 const before=T.checks(),report=decode(a.files["report.json"],prefix+"report.json"),transport=decode(a.files["transport.json"],prefix+"transport.json"),framesJSON=decode(a.files["frames.json"],prefix+"frames.json");
 const row=report.value,terminal=transport.value,ledger=framesJSON.value;
 const result={schema:"heptatorch.main3908.original48.finite-case-semantic-review.v1",side:a.side,profile:a.profile,index:a.index,name:a.fixture.name,status:"FAIL_OR_INCOMPLETE",complete_original_files:originalInputs,original_case_report_status:row.status,original_case_report_error:row.error,original_case_cleanup_errors:Object.prototype.hasOwnProperty.call(row,"cleanup_errors")?row.cleanup_errors:null,original_case_finish_error:Object.prototype.hasOwnProperty.call(row,"finish_error")?row.finish_error:null,complete_original_terminal:terminal,original_full_case_spec:a.fixture,original_source:fixed.source,Owner_source:fixed.Owner_source,native_image:a.nativeImage,complete_reference_profile:profile.reference,native_aggregate:a.nativeAggregateIdentity,complete_reference_row_token:a.referenceRowToken,complete_native_row_token:a.nativeRowToken,JSON_parse:{report:report.stats,transport:transport.stats,frames:framesJSON.stats},source_and_aggregate_binding:null,exit_and_streams:null,wire_and_public_lifecycle:null,exact_public_comparison:null,complete_errors:[],native_executed:false,Torch_executed:false,original_qualifier_reexecuted:false,Owner_memory_bytes_received:false,original14_qualified:false,global_qualification:"HOLD",complete_global_context_revalidated:false,scope:"Finite original seven-file public traffic, public identity lifecycle and exact public12 values. Archived source/image identities are cross-equal only. Complete source/tool/image/resource/environment qualification remains HOLD; private Owner memory is absent."};
 function attempt(stage,fn){try{result[stage]=fn();return true;}catch(e){result.complete_errors.push({stage,...exception(e)});return false;}}
 attempt("source_and_aggregate_binding",()=>{
  need(T.eq(row,a.nativeRow),"whole original report equals its complete aggregate row");need(T.eq(row.spec,a.fixture)&&T.eq(a.referenceRow.spec,a.fixture)&&row.name===a.fixture.name&&a.referenceRow.name===a.fixture.name,"all complete original case objects and labels");
  need(row.status==="PASS_PUBLIC_NATIVE_OBSERVATION"&&a.referenceRow.status==="PASS_COMPLETE_REFERENCE_OBSERVATION","original complete native/reference row statuses");
  need(row.only_public_protocol_used===true&&row.process_memory_accessed===false&&row.Torch_executed===false&&row.normal_public_releases_complete===true,"original observer public-only and release scope");
  need(T.eq(row.transport,terminal)&&row.actual_pid===terminal.pid&&row.frames===terminal.frames&&row.snapshots===a.fixture.expected_snapshot_count,"full original terminal and population cross-binding");
  return {status:"PASS_COMPLETE_ARCHIVED_ROW_AND_IDENTITY_ASSOCIATION_ONLY",complete_native_row_equal:true,complete_fixture_equal:true,complete_reference_fixture_equal:true,all_original_labels_equal:true,actual_pid:terminal.pid,archived_native_source_and_image_identity_cross_equal:true,actual_native_source_and_image_bound:false};
 });
 attempt("exit_and_streams",()=>{
  need(Number.isSafeInteger(terminal.pid)&&terminal.pid>0&&terminal.exit_code===0&&terminal.stdin_closed_normally===true&&terminal.stdout_EOF===true&&terminal.stderr_EOF===true,"complete original successful process and both EOFs");
  need(terminal.only_public_protocol_used===true&&terminal.process_memory_accessed===false&&T.eq(terminal.native,a.nativeImage),"original complete executed native identity");
  for(const [leaf,key]of [["requests.frames.bin","requests"],["responses.frames.bin","responses"],["stderr.bin","stderr"],["stdout-after-eof.bin","stdout_after_final_response"]])need(T.eq(U.identity(a.files[leaf].bytes),terminal[key]),"complete original process stream identity "+leaf);
  need(a.files["stderr.bin"].bytes.length===0&&a.files["stdout-after-eof.bin"].bytes.length===0,"both original clean terminal streams");need(Array.isArray(ledger)&&ledger.length===terminal.frames&&row.frames===terminal.frames,"every recorded public frame included");
  return {status:"PASS_COMPLETE_ORIGINAL_EXIT_AND_STREAMS",pid:terminal.pid,exit_code:0,stdin_closed_normally:true,stdout_EOF:true,stderr_EOF:true,frames:terminal.frames,native:terminal.native,all_four_stream_identities_equal:true,stderr_bytes:0,stdout_after_final_response_bytes:0};
 });
 attempt("wire_and_public_lifecycle",()=>{
  const frames=T.decodeSavedFrames(a.files["requests.frames.bin"].bytes,a.files["responses.frames.bin"].bytes,ledger,terminal.pid,profile.protocol),replay=new T.SavedReader(frames,row,a.fixture).run();
  need(replay.frames===terminal.frames&&replay.frames===row.frames&&replay.snapshots===a.fixture.expected_snapshot_count,"all original case replay populations");
  return {status:"PASS_COMPLETE_SAVED_PUBLIC_WIRE_AND_IDENTITY_LIFECYCLE",...replay};
 });
 attempt("exact_public_comparison",()=>{
  const compared=T.comparePublic(row,a.referenceRow,a.fixture.name);need(compared.snapshots===a.fixture.expected_snapshot_count&&compared.fields===12*a.fixture.expected_snapshot_count,"all declared exact twelve-field snapshots");
  return {status:compared.difference_count===0?"PASS_EXACT_ORIGINAL_PUBLIC12_FIELDS":"FAIL_EXACT_ORIGINAL_PUBLIC12_FIELDS",...compared,original_reference_is_view_and_storage_hex_preserved:true,zero_tolerance_unchanged:true};
 });
 const passed=result.complete_errors.length===0&&result.exact_public_comparison&&result.exact_public_comparison.difference_count===0;
 result.status=passed?"PASS_COMPLETE_ORIGINAL_CASE_PUBLIC12_WIRE_AND_LIFECYCLE_ONLY":"FAIL_COMPLETE_ORIGINAL_CASE_SEMANTIC_REVIEW";
 result.all_seven_original_files_rehashed_after_review=leaves.every(n=>T.eq(U.identity(a.files[n].bytes),a.files[n].receipt.identity));need(result.all_seven_original_files_rehashed_after_review,"original bodies not mutated by semantic reader");
 result.checks=T.checks()-before;return result;
}
return Object.freeze({reviewCase,leaves:leaves.slice()});
}
