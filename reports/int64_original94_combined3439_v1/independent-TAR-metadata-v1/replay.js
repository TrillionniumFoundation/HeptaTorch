async function replayOriginal94CompleteTARMetadata(packet, readBlobRawString) {
"use strict";
function need(ok,label){if(!ok)throw Error(label);}
need(packet.schema==="heptatorch.original94.complete-TAR-metadata-peer.replay.v1","exact TAR metadata replay schema");
const idRaw=await readBlobRawString(packet.identity.blob_sha),U=new Function(idRaw)();
const reads=[];
function pin(raw,wanted,label){const actual=U.identity(raw);need(actual.bytes===wanted.bytes&&actual.sha256===wanted.sha256,label+" full identity");return actual;}
pin(idRaw,packet.identity,"identity source");reads.push({blob_sha:packet.identity.blob_sha,...U.identity(idRaw)});
async function one(loc,label){need(loc&&/^[0-9a-f]{40}$/.test(loc.blob_sha),"immutable complete locator "+label);const raw=await readBlobRawString(loc.blob_sha);need(typeof raw==="string","whole UTF8 source "+label);const observed=pin(raw,loc,label);reads.push({blob_sha:loc.blob_sha,...observed});return raw;}
const strictRaw=await one(packet.strict_json,"strict JSON"),parse=new Function(strictRaw)();
function json(raw,label){const p=parse(raw);need(p.stats.complete_parse&&p.stats.duplicate_keys_rejected&&p.stats.all_unsafe_numeric_lexemes_preserved,"strict lossless "+label);return p.value;}
const manifest=json(await one(packet.input_manifest,"complete TAR peer input manifest"),"input manifest");
const receiptRaw=await one(manifest.receipt,"complete117 receipt"),receipt=json(receiptRaw,"complete117 receipt");
const byPath=new Map(receipt.files.map(r=>[r.original_path,r]));need(byPath.size===117,"complete117 original membership");
const input={receipt:receiptRaw,sources:{}};
for(const [key,path] of Object.entries(manifest.files)){
 const file=byPath.get(path);need(!!file&&file.part_count===file.parts.length,"full original parts "+path);
 let cursor=0;const pieces=[];
 for(let i=0;i<file.parts.length;i++){
  const p=file.parts[i];need(p.index===i&&p.start===cursor&&p.storage_encoding==="strict-utf8","original part order "+path);
  const raw=await one({blob_sha:p.stored.blob,bytes:p.stored.bytes,sha256:p.stored.sha256},path+"/"+i);
  const actual=pin(raw,p.original_identity,path+" original part "+i);need(actual.bytes===p.end-p.start,"exact original part range "+path);cursor=p.end;pieces.push(raw);
 }
 input[key]=pieces.join("");pieces.length=0;need(cursor===file.complete_original_identity.bytes,"whole original byte range "+path);pin(input[key],file.complete_original_identity,"whole original file "+path);
}
for(const row of manifest.sources)input.sources[row.name]=await one(row,"complete source "+row.name);
const program=await one(manifest.reviewer,"complete original TAR metadata peer program");
const actual=new Function("return ("+program+");")()(input,U,parse);
const actualRaw=JSON.stringify(actual)+"\n";
const expected=await one(packet.expected_result,"complete original TAR metadata peer result");
need(actualRaw===expected,"entire original TAR metadata peer result not reproduced byte for byte");
return {schema:"heptatorch.original94.complete-TAR-metadata-peer.replay-result.v1",status:"PASS_ENTIRE7817_METADATA_OUTPUT_BYTE_IDENTICAL",input_manifest:packet.input_manifest,program:manifest.reviewer,expected_result:packet.expected_result,checks:actual.checks,complete_readback_identities:reads,whole_original_result_byte_equal:true,new_Python_native_Torch_executions:false,raw_archive_or_Owner_received:false,complete_result:actual};
}