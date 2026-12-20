async function readAbsIntegrationLineage(manifest, readBlobRawString, U, UTF8, G) {
 const need=(ok,label)=>{if(!ok)throw Error("abs lineage storage: "+label);};
 need(manifest.schema==="heptatorch.abs.whole-source-bounded-storage.v1"&&manifest.production_path==="tools/public_tensor_autograd_main3908_frontend_v1/source-derivations.json","exact storage schema and production path");
 need(manifest.whole.blob_sha==="d7dee42f7e81656e196ebc657a405ac58eeeaf05"&&manifest.whole.bytes===7387327&&manifest.whole.sha256==="4761a7163e1ac45bae412cedb820cf4fdef2044afd40ee36da92c987f910d19c","original whole production identity");
 need(manifest.max_piece_bytes===900000&&manifest.parts.length===9&&manifest.original_production_bytes_modified===false&&manifest.original_large_blob_single_response_readback_completed===false,"bounded storage scope");
 const chunks=[],reads=[];let byteOffset=0,characterOffset=0;
 for(let ordinal=0;ordinal<manifest.parts.length;ordinal++){
  const part=manifest.parts[ordinal];
  need(part.ordinal===ordinal&&part.byte_offset===byteOffset&&part.character_offset===characterOffset&&part.character_end===part.character_offset+part.characters,"complete contiguous original ranges");
  need(part.bytes>0&&part.bytes<=900000&&/^[0-9a-f]{40}$/.test(part.blob_sha)&&/^[0-9a-f]{64}$/.test(part.sha256),"exact bounded fragment identity");
  const raw=await readBlobRawString(part.blob_sha);
  need(typeof raw==="string"&&raw.length===part.characters,"whole text fragment read");
  const bytes=UTF8.encode(raw),pin=U.identity(bytes);
  need(UTF8.decode(bytes)===raw&&pin.bytes===part.bytes&&pin.sha256===part.sha256&&G.gitBlob(bytes)===part.blob_sha,"complete UTF8/Git/SHA fragment readback");
  chunks.push(raw);byteOffset+=bytes.length;characterOffset+=raw.length;reads.push({...part});
 }
 const raw=chunks.join(""),bytes=UTF8.encode(raw),identity=U.identity(bytes);
 need(byteOffset===manifest.whole.bytes&&characterOffset===manifest.whole_characters&&raw.length===characterOffset,"entire source length and ranges");
 need(identity.bytes===manifest.whole.bytes&&identity.sha256===manifest.whole.sha256&&G.gitBlob(bytes)===manifest.whole.blob_sha,"whole reconstructed production identity");
 return {raw,receipt:{schema:"heptatorch.abs.whole-source-storage-readback.v1",status:"PASS_COMPLETE_BOUNDED_SOURCE_PIECES_ONLY",whole:manifest.whole,complete_parts:reads,whole_characters:characterOffset,whole_bytes:byteOffset,
  direct_large_blob_single_response_readback:false,all_complete_piece_bytes_independently_read:true,production_source_modified:false,CPython_executed:false,native_executed:false}};
}