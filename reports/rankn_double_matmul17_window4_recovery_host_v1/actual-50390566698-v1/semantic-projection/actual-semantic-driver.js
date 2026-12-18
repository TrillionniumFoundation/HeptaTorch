async function auditRecoveredOriginalNative17Projected(io, identity, inputRaw, receiptRaw, receiptIdentity) {
"use strict";
const need=(v,m)=>{if(!v)throw Error("old17 complete original inner-audit loader: "+m);};
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),pin=(raw,want,label)=>need(eq(identity(raw),want),"entire fixed "+label);
pin(inputRaw,{bytes:2815649,sha256:"671481c9eaa64e102250c2c4b30e6c4bb4da420fefee7bfe406b4a95041f2560"},"source input");
pin(receiptRaw,receiptIdentity,"completed transport receipt");
const input=JSON.parse(inputRaw),s=input.complete_sources;
const originalReviewer=s["tools/rankn_double_matmul17_window4_recovery_host_v1/original-semantic-review.js"];
const projectionEdit={"input":{"bytes":20943,"sha256":"bf1e07df5a42a8832626e5e00dea5b232634fb8c7c1b20f60e98920e630ab063"},"output":{"bytes":20947,"sha256":"41f44bff24b682661f86eaf1ff329b7f42236f778d626ece3e9c3febeef2c35d"},"count":1,"before":"const a=trajectory.observations[j].tensor,b=right[j].tensor,","after":"const a=trajectory.observations[j].comparison,b=right[j].tensor,","positions":[{"before_byte_offset":13754,"after_byte_offset":13754}],"whole_forward_global_and_coordinate_inverses":true,"other_entire_reviewer_bytes_unchanged":true};
pin(originalReviewer,projectionEdit.input,"complete received original report reviewer");
need(originalReviewer.split(projectionEdit.before).length===2,"one exact native observation projection");
const reviewer=originalReviewer.replace(projectionEdit.before,projectionEdit.after),projectionAt=originalReviewer.indexOf(projectionEdit.before);
pin(reviewer,projectionEdit.output,"complete one-field corrected report reviewer");
need(reviewer.split(projectionEdit.after).length===2&&reviewer.replace(projectionEdit.after,projectionEdit.before)===originalReviewer&&reviewer.slice(0,projectionAt)+projectionEdit.before+reviewer.slice(projectionAt+projectionEdit.after.length)===originalReviewer,"entire original reader recovered by global and coordinate inverse");
const jsonCode=s["tools/complete_original_job_logs_host_v1/strict-json.js"],utf8Code=s["tools/complete_original_job_logs_host_v1/utf8.js"];
const dependencies=JSON.parse(s["tools/whole_payload_host_v2/dependencies.json"]);
pin(dependencies.codec.source,dependencies.codec.identity,"original complete codec");
const parseStrict=new Function(jsonCode)(),utf8=new Function("return ("+utf8Code+");")()();
const codec=new Function(dependencies.codec.source)();
const review=new Function("return ("+reviewer+");")()(identity,parseStrict,utf8);
const receipt=parseStrict(receiptRaw).value,index=parseStrict(receipt.complete_original_index).value;
need(receipt.status==="PASS_ALL_COMPLETE_ORIGINAL_FAILURE_FILES_TRANSPORT_ONLY"&&receipt.complete_part_count===317&&receipt.complete_original_file_count===235,"whole235/317 transport has already completed");
const files=new Map(index.complete_original_files.map(x=>[x.original_path,x])),readbacks=[];
need(files.size===235,"one whole fixed file table");
let loadedParts=0;
async function loadWhole(name,want) {
 const f=files.get(name);need(f&&eq(f.identity,want.identity)&&f.first_part===want.first_part&&f.part_count===want.part_count,"entire requested original file role "+name);
 need(want.complete_parts.length===f.part_count,"all original file ranges");
 const raw=new Uint8Array(f.identity.bytes),parts=[];let end=0;
 for(let local=0;local<want.complete_parts.length;local++){
  const row=want.complete_parts[local],number=f.first_part+local,original=index.complete_parts[number];
  need(row.index===number&&row.file_index===f.index&&row.part_index===local&&row.offset===end&&eq(row.original_file,f.identity)&&eq(row.original_part,original.identity),"full durable original part range "+number);
  need(row.complete_remote_blob_readback_equal===true&&row.all_original_part_bytes_recovered_from_readback===true,"previous complete per-part receiver result");
  const location=row.complete_durable_envelope;
  need(location.repository==="TrillionniumFoundation/HeptaTorch"&&location.encoding==="utf-8"&&/^[0-9a-f]{40}$/.test(location.blob),"exact durable original envelope locator");
  const text=await io.read_blob(location.blob);pin(text,location.identity,"entire persisted envelope "+number);
  const doc=parseStrict(text).value;
  need(doc.schema==="heptatorch.native17.actual-failure-reports.original-byte-part.v1"&&doc.encoding==="base64","exact original durable encoding");
  need(doc.fixed_original_run===receipt.fixed_original_run&&doc.fixed_original_job===receipt.fixed_original_job&&doc.fixed_original_head===receipt.fixed_original_head&&doc.fixed_original_artifact===receipt.fixed_original_artifact&&eq(doc.fixed_original_ZIP,receipt.fixed_original_ZIP),"same immutable original failed execution");
  need(eq(doc.complete_index,receipt.complete_preparation.complete_index)&&eq(doc.complete_original_part,original),"entire original prepared index and part");
  need(doc.original_file.path===name&&doc.original_file.group===f.original_group&&eq(doc.original_file.identity,f.identity),"whole original file label/identity");
  const b=codec.decodeBase64(doc.original_bytes_base64);pin(b,original.identity,"all original byte payload "+number);
  need(end+b.length<=raw.length,"exact complete original range bound");raw.set(b,end);end+=b.length;
  parts.push({index:number,blob:location.blob,storage_identity:location.identity,original_identity:original.identity,entire_original_bytes_received:true});loadedParts++;
 }
 need(end===raw.length,"whole original file EOF "+name);pin(raw,f.identity,"entire original file "+name);
 readbacks.push({name,index:f.index,identity:f.identity,complete_part_readbacks:parts,complete_file_EOF:true,complete_file_SHA256_equal:true});
 await io.checkpoint({phase:"original-inner-report-audit",complete_files_read:readbacks.length,complete_parts_read:loadedParts,last_original_file:name});
 return raw;
}
let result;
try{
 result=await review(s["tools/rankn_double_matmul17_proof_parts_v2/source-contract.json"],receipt,loadWhole);
 need(result.original_application_reexecuted===false&&result.native_executed_by_reader===false&&result.Torch_executed_by_reader===false&&result.original_qualifier_executed===false&&result.original_failure_reclassified===false&&result.public_qualification==="HOLD","original failure and non-execution boundary");
 const saved=await io.freeze_text("complete-original-inner-audit.json",JSON.stringify(result,null,2)+"\n");
 const readback={schema:"heptatorch.native17.original-inner-audit.complete-file-readback.v1",status:"PASS_ALL_INTERPRETED_ORIGINAL_FILES_REASSEMBLED_FROM_DURABLE_PARTS",fixed_complete_receipt:receiptIdentity,complete_source_input:identity(inputRaw),complete_received_original_reviewer:identity(originalReviewer),complete_effective_reviewer:identity(reviewer),complete_projection_edit:projectionEdit,complete_codec:dependencies.codec.identity,complete_strict_json:identity(jsonCode),complete_utf8:identity(utf8Code),complete_readbacks:readbacks,files_read:readbacks.length,parts_read:loadedParts,full_transport_reinvoked:false,original_native_or_Torch_or_qualifier_reexecuted:false,source_or_expected_values_substituted:false,original_failure_reclassified:false,public_qualification:"HOLD"};
 const savedReadback=await io.freeze_text("complete-original-inner-audit-readback.json",JSON.stringify(readback,null,2)+"\n");
 return{result,result_saved:saved,readback,readback_saved:savedReadback};
}catch(error){
 const failure={schema:"heptatorch.native17.original-inner-audit.first-failure.v1",status:"FAIL_ORIGINAL_INNER_REPORT_AUDIT",failure:{type:error.name,message:error.message,stack:String(error.stack??"")},complete_source_input:identity(inputRaw),complete_received_original_reviewer:identity(originalReviewer),complete_effective_reviewer:identity(reviewer),complete_projection_edit:projectionEdit,complete_transport_receipt:receiptIdentity,complete_successful_file_readbacks:readbacks,complete_received_parts:loadedParts,completed_transport_invalidated:false,original_native_or_Torch_or_qualifier_reexecuted:false,original_failure_reclassified:false,public_qualification:"HOLD"};
 const saved=await io.freeze_text("first-original-inner-audit-failure.json",JSON.stringify(failure,null,2)+"\n");
 return{failure,failure_saved:saved};
}
}