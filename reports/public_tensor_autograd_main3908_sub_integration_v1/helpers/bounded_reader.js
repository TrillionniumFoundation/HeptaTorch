async function readSubIntegrationText(manifest,expected,readBlobRawString,U,UTF8,G){
"use strict";
const need=(v,m)=>{if(!v)throw Error("Sub source storage: "+m)};
need(manifest.schema==="heptatorch.sub.whole-source-bounded-storage.v1"&&manifest.label===expected.label,"fixed source storage label");
need(JSON.stringify(manifest.whole)===JSON.stringify(expected.whole)&&manifest.parts.length===expected.parts,"exact complete source identity and piece population");
need(manifest.max_piece_bytes===900000&&manifest.parts.length>=1&&manifest.parts.length<=32&&manifest.whole.bytes<=33554432&&manifest.all_parts_complete_create_and_readback===true&&manifest.source_bytes_modified===false,"source-only bounded text storage");
let byteOffset=0,charOffset=0;const chunks=[],reads=[];
for(let ordinal=0;ordinal<manifest.parts.length;ordinal++){
 const p=manifest.parts[ordinal];
 need(p.ordinal===ordinal&&p.byte_offset===byteOffset&&p.character_offset===charOffset&&p.character_end===charOffset+p.characters,"contiguous original text coordinates");
 need(Number.isSafeInteger(p.bytes)&&p.bytes>0&&p.bytes<=900000&&Number.isSafeInteger(p.characters)&&p.characters>0&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256),"complete bounded fragment pin");
 const raw=await readBlobRawString(p.blob_sha);need(typeof raw==="string"&&raw.length===p.characters,"whole fragment raw body");const bytes=UTF8.encode(raw),id=U.identity(bytes);
 need(UTF8.decode(bytes)===raw&&id.bytes===p.bytes&&id.sha256===p.sha256&&G.gitBlob(bytes)===p.blob_sha,"full UTF8/SHA/Git fragment identity");
 chunks.push(raw);reads.push({...p});byteOffset+=bytes.length;charOffset+=raw.length;
}
const raw=chunks.join(""),bytes=UTF8.encode(raw),id=U.identity(bytes);
need(byteOffset===manifest.whole.bytes&&charOffset===manifest.whole_characters&&raw.length===charOffset&&id.bytes===manifest.whole.bytes&&id.sha256===manifest.whole.sha256&&G.gitBlob(bytes)===manifest.whole.blob_sha,"whole reconstructed source bytes");
return {raw,receipt:{schema:"heptatorch.sub.whole-source-storage-readback.v1",status:"PASS_COMPLETE_SOURCE_BYTES_FROM_BOUNDED_PARTS_ONLY",label:manifest.label,whole:manifest.whole,complete_parts:reads,whole_characters:charOffset,whole_bytes:byteOffset,direct_large_blob_read:false,source_modified:false,CPython_executed:false,native_executed:false}};
}