function createAdam16StoredReceiptReader(U,UTF8,codec,parseJSON){
"use strict";
const need=(v,m)=>{if(!v)throw Error("stored Adam16 actual receipt: "+m);};
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),identity=raw=>U.identity(raw);
async function blob(pin,readBlobRaw){
 need(pin&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[0-9a-f]{64}$/.test(pin.sha256),"exact immutable whole-text locator");
 const raw=await readBlobRaw(pin.blob_sha);need(typeof raw==="string"&&same(identity(raw),{bytes:pin.bytes,sha256:pin.sha256}),"whole immutable text bytes "+pin.blob_sha);return raw;
}
async function text(record,readBlobRaw){
 const parts=record.complete_parts||record.complete_result_parts,whole=record.whole||record.whole_result;
 need(Array.isArray(parts)&&parts.length>0&&whole&&Number.isSafeInteger(whole.bytes),"complete ordered UTF8 representation");
 let at=0;const chunks=[];
 for(let i=0;i<parts.length;i++){const p=parts[i];need(p.ordinal===i&&p.offset===at&&p.end===at+p.bytes&&p.bytes<=900000,"ordered complete original ranges");const raw=await blob(p,readBlobRaw);chunks.push(raw);at=p.end;}
 const raw=chunks.join("");need(at===whole.bytes&&same(identity(raw),whole),"complete UTF8 reassembly without truncation");return raw;
}
async function binary(record,readBlobRaw){
 need(record.encoding==="canonical-base64"&&record.whole_binary_readback_verified===true,"original raw-binary representation distinct from text");
 const raw=await text(record.complete_encoded_representation,readBlobRaw),bytes=codec.decodeBase64(raw);
 need(same(identity(bytes),record.original_binary),"whole decoded original binary");return bytes;
}
function json(raw){return parseJSON(raw).value;}
async function complete(ready,readBlobRaw){
 need(ready.schema==="heptatorch.adam16.actual50498695624.complete-resumed-actual-ready.v1","fixed actual ready schema");
 const indexRaw=await blob(ready.complete_execution_index,readBlobRaw),index=json(indexRaw);
 need(index.status==="PASS_COMPLETE_ORIGINAL_ARTIFACT_CUSTODY_ONLY"&&index.complete_case_count===32&&index.original_four_cases_reused_after_complete_readback===4&&index.remaining_cases_written===28,"complete final resumed receipt scope");
 const resultRaw=await text(index,readBlobRaw),result=json(resultRaw);
 need(result.status===index.status&&result.complete_case_population.length===32&&result.complete_case_receipts.length===32&&result.original_application_qualification==="HOLD","whole result scope and original failures");
 need(same(result.whole_original_ZIP,index.whole_original_ZIP)&&same(result.complete_host_result,index.complete_original_host_result)&&same(result.complete_receipt_roster,index.complete_receipt_roster),"complete result links");
 return {indexRaw,index,resultRaw,result};
}
async function oneCase(result,side,ordinal,readBlobRaw){
 need((side==="a"||side==="b")&&Number.isSafeInteger(ordinal)&&ordinal>=0&&ordinal<16,"exact original case coordinates");
 const rows=result.complete_case_receipts.filter(r=>r.side===side&&r.ordinal===ordinal);need(rows.length===1,"unique actual case receipt");
 const receipt=rows[0],custodyRaw=await text(receipt.complete_case_custody,readBlobRaw),custody=json(custodyRaw),interpretationRaw=await text(receipt.complete_interpretation,readBlobRaw);
 need(custody.side===side&&custody.ordinal===ordinal&&same(custody.complete_original_file_identities,receipt.complete_original_file_identities)&&same(custody.complete_interpretation,receipt.complete_interpretation),"complete actual original case cross-links");
 return {receipt,custodyRaw,custody,interpretationRaw,interpretation:json(interpretationRaw)};
}
return Object.freeze({blob,text,binary,complete,oneCase,archive_decompression_performed:false,original_case_or_program_executed:false});
}
