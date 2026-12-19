async function extractSaved6RunnerDiagnosticOriginals(input,readRaw,persist,U){
"use strict";
const need=(v,l)=>{if(!v)throw Error(l);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
need(same(U.identity(input.complete_actual_window2_host_raw),{bytes:3670454,sha256:"bbb2237b8088df24ee23eeb1c5f845f1da39dd8950f0470c8939240fe72c8ed4"}),"entire previously admitted window2 host result");
need(same(U.identity(input.complete_actual_partition_raw),{bytes:42770,sha256:"8fad9cbe690830c1f597f8c844bca6cf0da4467a32635637cc5b17191ac66968"}),"entire original partition");
const H=JSON.parse(input.complete_actual_window2_host_raw),P=JSON.parse(input.complete_actual_partition_raw);
need(H.status==="PASS_COMPLETE_FIXED_ZIP_AND_ORIGINAL_BODY_BYTES_ONLY"&&H.profile_id==="window2"&&H.complete_original_member_files===789,"fixed complete actual prior admission only");
need(same(P,H.complete_original_partition_indexes[0]),"exact original partition object bound by actual prior receipt");
const helperPins={codec:{bytes:9401,sha256:"a6af879dfd7b1c5ffd27bbc6c3c421d28980f0ebbefb47363adb60f3f38b82b9"},utf8:{bytes:2921,sha256:"8830a593b9653d7ff48192fcb965198ee317c3e116be7ba8a8d09e62b28416eb"},git_identity:{bytes:1648,sha256:"2e38f1044a2fb2a2a88cef9695183afdfb75672fe69df4396ffbc19372de3914"}};
for(const [k,p]of Object.entries(helperPins))need(same(U.identity(input.complete_helpers[k]),p),"whole unchanged diagnostic byte helper "+k);
const factory=raw=>new Function("return ("+raw+");")(),UTF8=new Function(input.complete_helpers.utf8+"\nreturn createStrictUtf8;")()(),codec=factory(input.complete_helpers.codec)(),Git=factory(input.complete_helpers.git_identity)(UTF8);
const targets=[
 {path:"application/native/report.json",identity:{bytes:2375697,sha256:"f9b7516ead9d10692fcdaf89dfae11194681d7af9e2149c6a0e0d568aa8b5bee"},part:8,ordinal:709},
 {path:"source-admission/report.json",identity:{bytes:4063229,sha256:"95d1213c5fe840579bf6848b24ddc7d9f15776d4b2eb36d4dabf4cd43b937567"},part:50,ordinal:783},
 {path:"staged-repository/stage-custody.json",identity:{bytes:46749,sha256:"08dd9accf72ec7a04a54c5650c5ba3cc89872ee57a4f68770a38781848cc441b"},part:50,ordinal:785}
],results=[],contents={};
for(const target of targets){
 const e=H.complete_ZIP_member_receipt.complete_structure.entries[target.ordinal],prior=H.complete_ZIP_member_receipt.complete_member_receipts[target.ordinal],part=P.complete_receipt.complete_parts[target.part];
 need(e.ordinal===target.ordinal&&e.name==="selected/"+target.path&&e.method===8&&e.flags===8&&!e.directory&&e.uncompressed_bytes===target.identity.bytes&&same(prior.expanded,target.identity),"exact original complete diagnostic member");
 need(part.index===target.part&&part.start<=e.data.offset&&part.end>=e.data.offset+e.data.bytes&&part.raw_identity.bytes===part.end-part.start,"one original full binary part contains the whole compressed member");
 const text=await readRaw(part.blob_sha),textBytes=UTF8.encode(text);
 need(same(U.identity(text),part.base64_identity)&&Git.gitBlob(textBytes)===part.blob_sha&&text.length===textBytes.length&&textBytes.length===900000,"whole original base64 Git payload");
 const decoded=codec.decodeBase64(text);need(decoded.length===part.raw_identity.bytes&&U.digest(decoded)===part.raw_identity.sha256,"complete original binary part SHA256");
 const compressed=decoded.slice(e.data.offset-part.start,e.data.offset-part.start+e.data.bytes);
 need(compressed.length===e.data.bytes&&U.digest(compressed)===e.data.identity.sha256,"entire original compressed member equals prior complete archive admission");
 const inflated=codec.inflateRawDeflate(compressed,e.uncompressed_bytes),bytes=inflated.bytes;
 need(inflated.consumed_bytes===compressed.length&&inflated.consumed_bits===prior.whole_raw_DEFLATE_consumed_bits&&codec.crc32(bytes)===e.crc32,"complete original raw DEFLATE extent and CRC32");
 need(bytes.length===target.identity.bytes&&U.digest(bytes)===target.identity.sha256,"whole original diagnostic report bytes");
 const raw=UTF8.decode(bytes);need(same(U.identity(raw),target.identity),"complete original diagnostic UTF8 report");
 const saved=await persist("diagnostic-original/"+target.path.replaceAll("/","__"),raw,target.identity);
 contents[target.path]=raw;
 results.push({original_path:target.path,original_ZIP_member:e.name,whole_original_identity:target.identity,whole_original_binary_part:part,complete_original_member_structure:e,complete_prior_member_receipt:prior,complete_compressed_member_SHA256_verified:true,complete_original_raw_DEFLATE_and_CRC32_verified:true,complete_original_report_identity_verified:true,durable_original_report:saved});
}
return{schema:"heptatorch.saved622.runner-code-diagnostic.three-complete-originals.v1",status:"PASS_THREE_EXACT_ORIGINAL_REPORT_BYTES_ONLY",complete_prior_window2_host:U.identity(input.complete_actual_window2_host_raw),complete_original_partition:U.identity(input.complete_actual_partition_raw),complete_extractions:results,contents,whole_original_archives_not_redecoded:true,no_whole_archive_or_semantic_PASS_inferred_from_ranges:true,semantic_checker_rerun:false,archived_code_executed:false,Python_executed:false,native_executed:false,Torch_executed:false};
}
return extractSaved6RunnerDiagnosticOriginals;
