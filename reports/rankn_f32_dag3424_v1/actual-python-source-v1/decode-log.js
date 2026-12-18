function decodeActual3424SourceProof(log,zlibCode,identity){
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),need=(v,m)=>{if(!v)throw Error("complete3424 source export: "+m)};
 need(eq(identity(log),{bytes:581856,sha256:"8e91a38d80ac049176b22eae49dbaf23f0708dd4cb8fe57bfdf156c5b6999770"}),"entire final official job log");
 const rows=log.split("\n").flatMap(line=>{const i=line.indexOf("{");if(i<0)return[];try{return[JSON.parse(line.slice(i))]}catch{return[]}});
 const summaries=rows.filter(x=>x.status==="COMPLETE_CURRENT3424_SOURCE_PROOF_EXPORT");need(summaries.length===1,"one full export roster");const s=summaries[0];
 need(s.native_executed===false&&s.Torch_executed===false&&s.public_qualification==="HOLD"&&s.streams.length===20&&s.complete_encoded_characters===517656,"exact20 source-only streams");
 const {decodeBase64,inflateZlib,ascii}=new Function(zlibCode)(),chunks=rows.filter(x=>x.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK"),D={},roster=[];
 need(chunks.length===49&&new Set(s.streams.map(x=>x.path)).size===20,"complete exact chunk and member sets");
 let totalText=0,totalChunks=0;
 for(const m of s.streams){
  need(/^(result.json|literal-composition.json|original-source-gates.json|complete-input-identities.json|original65\/manifest.json|packed62\/(manifest|partition).json|independent-source-check\/build.json|process-(compose|original65|packed62|independent-source-check)\/(process.json|stdout.bin|stderr.bin))$/.test(m.path),"allowed exact report path");
  const parts=chunks.filter(x=>x.original_member==="current3424-source/"+m.path);need(parts.length===m.chunks,"all declared chunks "+m.path);
  let text="",offset=0;
  for(let i=0;i<parts.length;i++){const p=parts[i];need(p.chunk_index===i&&p.chunk_count===parts.length&&p.text_offset===offset&&p.role==="current3424-complete-source-proof"&&p.encoding==="base64-zlib"&&p.complete_zlib_EOF_and_byte_roundtrip===true,"whole ordered original chunk "+m.path+"/"+i);
   need(eq(p.complete_identity,m.identity)&&eq(p.compressed_identity,m.compressed_identity)&&identity(p.encoded).sha256===p.chunk_text_sha256,"every chunk text and full identities "+m.path+"/"+i);text+=p.encoded;offset+=p.encoded.length;
  }
  need(offset===m.encoded_characters,"entire base64 text extent "+m.path);
  const compressed=decodeBase64(text);need(eq(identity(compressed),m.compressed_identity),"entire compressed bytes "+m.path);
  const raw=inflateZlib(compressed,m.identity.bytes);need(eq(identity(raw),m.identity),"entire decompressed member "+m.path);const decoded=ascii(raw);need(eq(identity(decoded),m.identity),"lossless whole ASCII member "+m.path);
  D[m.path]=decoded;roster.push({...m,complete_zlib_EOF_verified:true,complete_byte_identity_verified:true});totalText+=offset;totalChunks+=parts.length;
 }
 need(totalChunks===chunks.length&&totalText===s.complete_encoded_characters&&Object.keys(D).length===20,"no missing extra or ignored source proof bytes");
 return {decoded:D,review:{schema:"heptatorch.current3424.actual-source.complete-export-decoding.v1",status:"PASS_ALL20_COMPLETE_ORIGINAL_SOURCE_PROOFS_DECODED",official_job_log:identity(log),chunks:totalChunks,encoded_characters:totalText,complete_original_members:roster,all_complete_decoded_bytes:roster.reduce((n,r)=>n+r.identity.bytes,0),native_executed:false,Torch_executed:false,whole_artifact_ZIP_received:false}};
}