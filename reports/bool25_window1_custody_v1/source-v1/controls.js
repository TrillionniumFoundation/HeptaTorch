function reviewBoolWindow1ReceiverControls(U,J,UTF8,source,inputs,collectionRaws){
"use strict";
const create=new Function(source)(),r=create(U,J,UTF8,inputs),checks=[],need=(ok,label)=>{checks.push({check:label,passed:!!ok});if(!ok)throw Error("Bool window1 receiver controls: "+label);},negative=[];
const bytes=x=>Array.from(x);
for(const [encoded,plain]of[["",[]],["Zg==",[102]],["Zm8=",[102,111]],["Zm9v",[102,111,111]],["Zm9vYg==",[102,111,111,98]],["Zm9vYmE=",[102,111,111,98,97]],["Zm9vYmFy",[102,111,111,98,97,114]],["AA==",[0]],["/w==",[255]],["//8=",[255,255]],["////",[255,255,255]],["AAEC",[0,1,2]],["gICA",[128,128,128]]])need(JSON.stringify(bytes(r.decodeBase64(encoded)))===JSON.stringify(plain),"independent complete base64 byte vector "+encoded);
const boundary=r.decodeBase64("QUFB".repeat(225000));need(boundary.length===675000&&boundary.every(x=>x===65),"exact entire675000-byte boundary payload");
function reject(label,fn){let error=null;try{fn();}catch(e){error=String(e.message||e);}need(error!==null&&error.startsWith("Bool window1 receipt:"),"meaningful refusal "+label);negative.push({label,error});}
for(const value of["Zg","Zh==","Zm9=","Z=g=","=m9v","Zm=v","Zm9v\n","Zm9v ","====","Zg===","Zg==Zg==","Zm9v\u00a0","QUFB".repeat(225001)])reject("noncanonical or oversized base64 "+U.identity(value).sha256,()=>r.decodeBase64(value));
const parsed=Object.fromEntries(Object.entries(collectionRaws).map(([k,v])=>[k,J(v).value]));
for(const kind of["log","metadata"]){const p=r.auditCollection(kind,parsed[kind]);need(p.complete_files.length===(kind==="log"?9:32)&&p.payloads.length===(kind==="log"?47:76),"whole actual index population "+kind);}
const cases=[
 ["wrong original window job",c=>c.original_job=155725644000],
 ["wrong original source head",c=>c.original_head="0".repeat(40)],
 ["missing original metadata file",c=>c.complete_files.splice(3,1)],
 ["duplicate original file name",c=>c.complete_files[1].name=c.complete_files[0].name],
 ["path traversal",c=>c.complete_files[0].name="original-metadata/../report.json"],
 ["reordered original files",c=>[c.complete_files[0],c.complete_files[1]]=[c.complete_files[1],c.complete_files[0]]],
 ["missing large original manifest tail",c=>c.complete_files[2].parts.pop()],
 ["overlapping original part range",c=>c.complete_files[2].parts[1].byte_start-=1],
 ["gapped original part range",c=>c.complete_files[2].parts[1].byte_start+=1],
 ["short original final file byte count",c=>c.complete_files[2].identity.bytes-=1],
 ["changed physical file size",c=>c.complete_files[0].physical.st_size+=1],
 ["physical unsafe integer rounded",c=>c.complete_files[0].physical.st_ctime_ns=Number(c.complete_files[0].physical.st_ctime_ns.exact_integer)],
 ["symlink physical mode",c=>c.complete_files[0].physical.st_mode=41471],
 ["changed part stream ordinal",c=>c.complete_files[2].parts[0].ordinal+=1],
 ["changed encoded byte count",c=>c.complete_files[0].parts[0].payload.bytes+=4],
 ["wrong encoded payload name",c=>c.complete_files[0].parts[0].payload.name="payloads/part-00100.b64"],
 ["bad immutable blob locator",c=>c.complete_files[0].parts[0].payload.blob="incomplete"],
 ["short declared collection byte total",c=>c.complete_raw_bytes-=1],
 ["missing transport partition",c=>c.complete_partitions.pop()],
 ["overlapping partition",c=>c.complete_partitions[1].first_payload-=1],
 ["wrong partition end",c=>c.complete_partitions[1].end_payload-=1],
 ["unbound large partition index",c=>c.complete_partitions[0].identity.bytes=900001],
 ["wrong metadata source artifact",c=>c.actual_details.receipt_artifact=17303509514],
 ["substituted original window index",c=>c.actual_details.receipt_window=0],
 ["missing own metadata identity",c=>c.actual_details.complete_metadata.pop()],
 ["changed relay context head",c=>c.actual_details.complete_context.GITHUB_SHA="0".repeat(40)],
 ["reclassify original failed export",c=>c.original_global_export_failure_reclassified=true],
 ["claim original native application rerun",c=>c.native_executed=true],
 ["claim all original body bytes",c=>c.actual_details.original187_body_bytes_exported=true],
 ["collapse partitions to old one-stream budget",c=>c.partitions_combined_are_not_claimed_to_fit_one32MiB=false]
];
for(const [label,edit]of cases){const c=JSON.parse(JSON.stringify(parsed.metadata));edit(c);reject(label,()=>r.auditCollection("metadata",c));}
const c=JSON.parse(JSON.stringify(parsed.log));c.actual_details.window1_ZIP_downloaded_by_this_stage=true;reject("claim ZIP acquisition from log-only mode",()=>r.auditCollection("log",c));
need(J('{"stamp":1797688288839433001}').value.stamp.exact_integer==="1797688288839433001","whole original unsafe integer lexeme retained");
return {schema:"heptatorch.bool25-window1-host-receiver.controls.v1",status:"PASS_FIXED_SOURCE_INDEX_AND_BYTE_DECODER_CONTROLS",complete_reviewer_identity:U.identity(source),complete_input_identities:Object.fromEntries(Object.entries(inputs).map(([k,v])=>[k,U.identity(v)])),complete_collection_identities:Object.fromEntries(Object.entries(collectionRaws).map(([k,v])=>[k,U.identity(v)])),check_count:checks.length,checks,meaningful_refusal_count:negative.length,complete_refusals:negative,maximum_payload_bytes_decoded:675000,actual_original_payloads_read:false,full_original_ZIP_received:false,native_or_Python_executed:false,qualification:"SOURCE_AND_DECODER_CONTROLS_ONLY"};
}
return reviewBoolWindow1ReceiverControls;
