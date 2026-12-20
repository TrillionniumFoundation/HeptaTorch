function deriveMain3908Window10ContinuationSources(input,identity){
"use strict";
function need(v,m){if(!v)throw Error("W10 continuation source derivation: "+m);}
function edit(raw,before,after,label){const p=raw.indexOf(before);need(p>=0&&raw.indexOf(before,p+1)<0,"one exact "+label);const out=raw.slice(0,p)+after+raw.slice(p+before.length);need(out.slice(0,p)+before+out.slice(p+after.length)===raw,"whole reverse "+label);return{out,row:{label,character_offset:p,before,after,before_identity:identity(raw),after_identity:identity(out)}};}
function fn(raw,name){const p=raw.indexOf("function "+name+"(");need(p>=0,"complete helper "+name);let q=raw.indexOf("\n  function ",p+5);if(q<0)q=raw.length;return raw.slice(p,q).trimEnd();}
const oldWindow=input.complete_original_window,oldStrict=input.complete_original_strict12;
need(identity(oldWindow).bytes===17021&&identity(oldWindow).sha256==="822c7b23a1b6c0620dd59bd05b8aa362415f484780f8ef0f06128d2594a2712a","complete original window");
need(identity(oldStrict).bytes===54859&&identity(oldStrict).sha256==="338aaaa42d552d2c99731463aec55b98e652c1c3d1f959a0dac9d6a4b427bb76","complete original strict12");
let window=oldWindow;const windowEdits=[];
for(const [before,after,label] of [
 ["function createMain3908Fixed1071WindowReceiver(U,UTF8,parseJSON,codec,transport,Plan,streamSHA){","function createMain3908Window10ContinuationReceiver(U,UTF8,parseJSON,codec,transport,Plan,streamSHA,Saved){","separate factory with explicit saved-byte source"],
 ['const pd=transport.decodeChunks(all,proofName,"complete-main3908-streaming-delivery-proof",end.complete_delivery_proof,fmt);','const pd=Saved.metadata(all,proofName,"complete-main3908-streaming-delivery-proof",end.complete_delivery_proof,fmt);',"saved complete delivery proof, no inflate"],
 ['const id=transport.decodeChunks(all,indexName,"complete-main3908-streaming-window-index",cw.complete_index,fmt);','const id=Saved.metadata(all,indexName,"complete-main3908-streaming-window-index",cw.complete_index,fmt);',"saved complete index, no inflate"],
 ["const got=transport.decodeChunks(all,p.member,p.role,p.raw_identity,fmt);","const got=await Saved.part(p,all,fmt,base64,transport);","27 saved raw parts or exactly four original decoder calls"]
]){const r=edit(window,before,after,label);window=r.out;windowEdits.push(r.row);}
let inverse=window;for(const e of windowEdits.slice().reverse()){need(inverse.slice(e.character_offset,e.character_offset+e.after.length)===e.after,"inverse window exact after");inverse=inverse.slice(0,e.character_offset)+e.before+inverse.slice(e.character_offset+e.after.length);}
need(inverse===oldWindow,"complete original window restored");
const oldDecode=fn(oldStrict,"decodeChunks"),helpers=["need","integer","fact","same"].map(n=>fn(oldStrict,n));
let verifier=oldDecode;const verifierEdits=[];
for(const [before,after,label] of [
 ["function decodeChunks(rows, member, role, expected, format) {","function verifySavedChunks(rows, member, role, expected, format, savedBytes) {","explicit saved-byte verification function"],
 ['const bytes = codec.inflateZlib(compressed, expected.bytes);','need(savedBytes instanceof Uint8Array, "whole verified saved arbitrary bytes");\n    const bytes = savedBytes;',"saved bytes instead of a new zlib inflate"],
 ['complete_base64_and_deflate_extent_verified: true, Adler32_verified: true,\n      whole_compressed_and_raw_SHA256_verified: true','complete_base64_extent_verified: true, saved_raw_SHA256_verified: true,\n      zlib_inflate_called: false, original_prior_deflate_proof_not_reissued: true,\n      whole_compressed_and_raw_SHA256_verified: true',"honest encoded/saved-byte verification scope"]
]){const r=edit(verifier,before,after,label);verifier=r.out;verifierEdits.push(r.row);}
inverse=verifier;for(const e of verifierEdits.slice().reverse())inverse=inverse.slice(0,e.character_offset)+e.before+inverse.slice(e.character_offset+e.after.length);
need(inverse===oldDecode,"whole original decode body restored");
const savedSource='function createMain3908Window10SavedStreamVerifier(identity,codec){\n"use strict";\nconst MiB=1024*1024;\n'+helpers.join("\n")+"\n"+verifier+"\nreturn Object.freeze({verifySavedChunks});\n}\n";
return{schema:"heptatorch.main3908.window10.continuation-source-derivation.v1",status:"PASS_EXACT_SOURCE_DERIVATION_ONLY",
 complete_original_window:oldWindow,complete_window:window,window_edits:windowEdits,
 complete_original_strict12:oldStrict,complete_original_decode_body:oldDecode,complete_original_helpers:helpers,
 complete_saved_verifier:savedSource,saved_verifier_edits:verifierEdits,
 complete_window_identity:identity(window),complete_saved_verifier_identity:identity(savedSource),
 whole_window_reverse:true,whole_saved_verifier_body_reverse:true,
 all_original_Window_predicates_preserved:true,unchanged_finalizer_body:true,
 original_codec_or_streams_executed:false,actual_START_created:false,refs_written:false};
}
