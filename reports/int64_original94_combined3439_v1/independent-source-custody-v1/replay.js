async function replayOriginal94CustodyPeer(packet, readBlobRawString) {
"use strict";
const seen=new Map(), reads=[];
function need(ok,label){if(!ok)throw Error(label);}
need(packet&&packet.schema==="heptatorch.original94.custody-peer.replay-packet.v1","exact replay packet schema");
const idCode=await readBlobRawString(packet.identity.blob_sha);
need(typeof idCode==="string","whole identity source");
const U=new Function(idCode)();
function pin(raw,wanted,label){const actual=U.identity(raw);need(actual.bytes===wanted.bytes&&actual.sha256===wanted.sha256,label+" whole bytes and SHA256");return actual;}
pin(idCode,packet.identity,"identity source");
seen.set(packet.identity.blob_sha,idCode);reads.push({blob_sha:packet.identity.blob_sha,...U.identity(idCode)});
async function one(loc,label){
 need(loc&&/^[0-9a-f]{40}$/.test(loc.blob_sha),"immutable blob locator "+label);
 let raw=seen.get(loc.blob_sha);
 if(raw===undefined){raw=await readBlobRawString(loc.blob_sha);need(typeof raw==="string","complete raw blob "+label);seen.set(loc.blob_sha,raw);reads.push({blob_sha:loc.blob_sha,...U.identity(raw)});}
 pin(raw,loc,label);return raw;
}
const strictCode=await one(packet.strict_json,"lossless JSON parser");
const parse=new Function(strictCode)();
function json(raw,label){const x=parse(raw);need(x.stats.complete_parse&&x.stats.duplicate_keys_rejected&&x.stats.all_unsafe_numeric_lexemes_preserved,"strict JSON "+label);return x.value;}
const inputManifest=json(await one(packet.input_manifest,"full input manifest"),"input manifest");
need(inputManifest.schema==="heptatorch.original94.independent-custody-inputs.v1","input manifest schema");
const receiptRaw=await one(inputManifest.receipt,"previously received whole117 receipt"),receipt=json(receiptRaw,"whole117 receipt");
need(receipt.files.length===117&&inputManifest.files.length===113&&inputManifest.sources.length===19&&inputManifest.historical.length===24,"fixed complete population");
const byPath=new Map(receipt.files.map(x=>[x.original_path,x]));
need(byPath.size===117,"unique receipt original paths");
const input={receipt:receiptRaw,files:{},sources:{},historical:{}};
for(const row of inputManifest.files){
 const original=byPath.get(row.path);need(!!original,"original member in complete receipt "+row.path);
 need(original.complete_original_identity.bytes===row.identity.bytes&&original.complete_original_identity.sha256===row.identity.sha256,"whole member pin "+row.path);
 need(original.parts.length===original.part_count,"complete part population "+row.path);
 let position=0;const parts=[];
 for(let n=0;n<original.parts.length;n++){
  const part=original.parts[n];need(part.index===n&&part.start===position&&Number.isSafeInteger(part.end)&&part.end>=part.start,"full contiguous part range "+row.path);
  need(part.storage_encoding==="strict-utf8","unmodified UTF8 storage "+row.path);
  const raw=await one({blob_sha:part.stored.blob,bytes:part.stored.bytes,sha256:part.stored.sha256},row.path+" part "+n);
  pin(raw,part.original_identity,"original part "+row.path+"/"+n);need(U.identity(raw).bytes===part.end-part.start,"exact byte range "+row.path);
  parts.push(raw);position=part.end;
 }
 const raw=parts.join("");need(position===row.identity.bytes,"entire original byte range "+row.path);pin(raw,row.identity,"entire original "+row.path);input.files[row.path]=raw;
}
for(const row of inputManifest.sources){need(!(row.path in input.sources),"unique original source path");input.sources[row.path]=await one(row,row.path);}
for(const row of inputManifest.historical){need(typeof row.historical_path==="string"&&!(row.historical_path in input.historical),"unique historical path");input.historical[row.historical_path]=await one(row,row.historical_path);}
const program=await one(packet.program,"complete independent peer");
const expected=await one(packet.expected_result,"complete original peer result");
const actual=new Function("return ("+program+");")()(input,U.identity,parse);
const actualRaw=JSON.stringify(actual,null,2)+"\n";
need(actualRaw===expected,"entire independent source/process/custody peer output not reproduced byte for byte");
need(actual.status==="PASS_COMPLETE_ORIGINAL_SOURCE_PROCESS_CUSTODY_AND_RECORDED_QUALIFICATION"&&actual.checks===50926,"finite complete reviewer success");
return {schema:"heptatorch.original94.custody-peer.full-replay.v1",status:"PASS_ENTIRE_PEER_OUTPUT_BYTE_IDENTICAL",input_manifest:packet.input_manifest,program:packet.program,result:packet.expected_result,checks:actual.checks,unique_complete_blobs:reads.length,complete_readback_identities:reads,whole_original_result_byte_equal:true,original_reports_changed:false,Python_executed:false,native_executed:false,Torch_executed:false,raw_archives_downloaded:false,large_TAR_proof_parsed:false,raw_Owner_replayed:false,complete_actual_result:actual};
}