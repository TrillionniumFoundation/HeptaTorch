async function reviewMain3908F64Reference829PendingSource(packet,U,git,readBlobRawString){
"use strict";
const checks=[],reads=[],cache=new Map();
function need(v,label){checks.push({label,passed:!!v});if(!v)throw Error("F64 reference829 pending SOURCE review: "+label);}
function id(p){return{bytes:p.bytes,sha256:p.sha256};}
function same(a,b){return a&&b&&a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;}
async function read(p,role){if(cache.has(p.blob_sha)){const v=cache.get(p.blob_sha);need(same(v.pin,p),"same fixed SOURCE identity cache "+role);return v.raw;}const raw=await readBlobRawString(p.blob_sha);need(typeof raw==="string"&&same({blob_sha:git(raw),...U.identity(raw)},p),"entire fixed SOURCE body "+role);cache.set(p.blob_sha,{pin:p,raw});reads.push({role,...p});return raw;}
need(packet.schema==="heptatorch.main3908.finite-F64.reference829.pending-SOURCE-input.v1"&&packet.actual_execution_allowed===false&&packet.original_payload_reads_allowed===false,"fixed SOURCE-only pending packet");
const loaderRaw=await read(packet.loader,"complete-new-loader"),inputRaw=await read(packet.pending_input,"complete-inactive-input");
need(packet.complete_loader_source_map.length===17&&new Set(packet.complete_loader_source_map.map(x=>x.pin.blob_sha)).size===17,"exact seventeen complete loader SOURCE inputs");
const allowed=new Map(packet.complete_loader_source_map.map(x=>[x.pin.blob_sha,x]));
const sourceCalls=[];
const io={authorization:null,readSource:async(p,label)=>{const row=allowed.get(p.blob_sha);need(!!row&&same(row.pin,p),"SOURCE capability admits only its fixed pin "+label);sourceCalls.push({label,pin:p});return read(p,"loader/"+label);}};
need(!("tools" in io)&&!("state" in io)&&!("claim" in io)&&!("publish" in io),"no actual durable IO/START/publication capability exists");
const load=new Function(loaderRaw+"\nreturn loadMain3908FiniteF64;")();
const result=await load(inputRaw,packet.pending_input,io);
const p=result.complete_result;
need(result.status==="PENDING_EXPLICIT_ACTUAL_AUTHORIZATION"&&p.status===result.status,"real829 metadata closes receipt absence but leaves actual authorization pending");
need(result.actual_execution_requested===false&&result.complete_IO===null&&result.actual_original_part_reads===0&&result.actual_complete_original_files_restored===0,"no actual reader or durable IO was instantiated");
need(p.actual_original_reads===0&&p.actual_case_comparisons===0&&p.actual_STARTs===0&&p.complete_prior_case_results.length===0,"no prior result, payload, numeric comparison or START");
need(p.required_reference_receipt.saved_whole_receipt.blob_sha===packet.reference_receipt.blob_sha&&p.required_reference_receipt.saved_whole_receipt.bytes===packet.reference_receipt.bytes&&p.required_reference_receipt.saved_whole_receipt.sha256===packet.reference_receipt.sha256&&p.required_reference_receipt.receipt_publication===packet.reference_receipt_publication,"pending output carries exact actual829 receipt and real publication");
need(p.required_reference_receipt.ordinal===829&&p.required_reference_receipt.original_body_read_here===false&&p.required_reference_receipt.actual_reference_semantics_checked===false&&p.missing_original_receipt_ordinals.length===0,"byte receipt availability never promotes actual reference mathematics");
need(p.complete_case_order.length===32&&p.complete_original_files===227&&p.complete_original_bytes===26353648&&p.expected_population.cases===32&&p.expected_population.cycles===256&&p.expected_population.snapshots===6336&&p.expected_population.fields===76032&&p.expected_population.frames===25488,"complete original finite population and source obligations preserved");
need(p.global_qualification==="HOLD"&&p.actual_native_source_and_image_bound===false&&result.global_qualification==="HOLD"&&result.actual_native_source_and_image_bound===false,"global/native/source-image admission stays unqualified");
need(result.original_log_ZIP_or_TAR_read===false&&result.native_or_Torch_reexecuted===false&&sourceCalls.length===17&&result.complete_source_read_roster.length===17,"only the bounded seventeen SOURCE reads; no archives, native or Torch");
for(let i=0;i<17;i++)need(result.complete_source_read_roster[i].label===sourceCalls[i].label&&same(result.complete_source_read_roster[i].pin,sourceCalls[i].pin)&&result.complete_source_read_roster[i].whole_body_verified===true,"complete loader source order/readback "+i);
cache.clear();
return{schema:"heptatorch.main3908.finite-F64.reference829.pending-SOURCE-review.v1",status:"PASS_REAL829_METADATA_BOUND_ACTUAL_AUTHORIZATION_STILL_PENDING",source_checks:checks.length,complete_checks:checks,complete_source_reads:reads,complete_loader_source_calls:sourceCalls,complete_loader_return:result,actual_original_payload_reads:0,actual_log_or_archive_reads:0,actual_claims:0,actual_STARTs:0,actual_native_or_Torch_calls:0,refs_written:false};
}
