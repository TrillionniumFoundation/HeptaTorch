function reviewNative3908Original85Continuation(packet) {
"use strict";
const U=new Function(packet.complete_utilities.identity.raw)(),UTF8=new Function(packet.complete_utilities.utf8.raw+"\nreturn createStrictUtf8;")()(),Git=new Function("return ("+packet.complete_utilities.git_identity.raw+");")()(UTF8);
const checks=[];function need(v,name,actual){if(!v){const e=Error("original85 continuation source: "+name);e.detail=actual;throw e;}checks.push({name,passed:true});}
function whole(raw,pin,name){const i=U.identity(raw);need(i.bytes===pin.bytes&&i.sha256===pin.sha256&&Git.gitBlob(U.utf8(raw))===pin.blob_sha,"whole immutable "+name);return i;}
for(const[name,x]of Object.entries(packet.complete_utilities).sort(([a],[b])=>a<b?-1:a>b?1:0))whole(x.raw,x.pin,"original utility "+name);
for(const[name,x]of Object.entries(packet.complete_sources).sort(([a],[b])=>a<b?-1:a>b?1:0))whole(x.raw,x.pin,name);
const S=Object.fromEntries(Object.entries(packet.complete_sources).map(([k,v])=>[k,v.raw])),J=new Function(S["exact-json.js"]+"\nreturn createNative3908HostJSON;")()(),parseJSON=new Function(S["strict-json.js"])();
function same(a,b,n){need(J.equal(a,b),n);}
const profile=parseJSON(S["fixed-inputs.json"]).value,original=parseJSON(S["original-fixed-inputs.json"]).value,oldReady=parseJSON(S["original-ready.json"]).value;
same(profile.original_fixed_inputs,packet.complete_sources["original-fixed-inputs.json"].pin,"complete unchanged fixed original profile");
same(profile.original_ready,packet.complete_sources["original-ready.json"].pin,"complete unchanged original Ready");
same(profile.original_executor,packet.complete_sources["original-execute.js"].pin,"complete original executor read as source only");
same(oldReady.fixed_inputs,profile.original_fixed_inputs,"original Ready full input pin");
same(oldReady.actual_executor,profile.original_executor,"original Ready full executor pin");
same(original.host_sources["receive-original85.js"],packet.complete_sources["original-receive.js"].pin,"original receiver retained byte for byte");
same(profile.continuation_sources["prior-captures.js"],packet.complete_sources["prior-captures.js"].pin,"complete prior reader pin");
same(profile.continuation_sources["receive-continuation.js"],packet.complete_sources["receive-continuation.js"].pin,"complete continuation receiver pin");
need(profile.output_prefix!==profile.original_output_prefix&&profile.original_output_prefix===oldReady.output_prefix,"new output leaves original immutable namespace unchanged");
same(profile.exact_counts,{prior_captured_files:75,prior_original_reports:43,prior_streams:131,prior_chunks:542,prior_raw_bytes:51745495,remaining_new_streams:79,remaining_new_chunks:145,remaining_new_raw_bytes:14190477,complete_original_reports:85,complete_original_report_bytes:33665062},"entire exact old/new population");
for(const v of Object.values(profile.scope))need(v===false,"no current actual execution or scope transfer");
const ledgers=[];
for(const role of ["receiver","executor"]){
 const d=packet.complete_derivations[role],old=S[role==="receiver"?"original-receive.js":"original-execute.js"],expected=S[role==="receiver"?"receive-continuation.js":"execute-continuation.js"];
 same(d.before,old,"complete "+role+" beforeimage");same(d.after,expected,"complete "+role+" afterimage");
 let forward=old;
 for(const e of d.edits){same(U.identity(forward),e.complete_input,role+" edit complete input "+e.label);need(forward.indexOf(e.before)===e.character_offset&&forward.indexOf(e.before,e.character_offset+1)<0,role+" unique complete forward anchor");forward=forward.slice(0,e.character_offset)+e.after+forward.slice(e.character_offset+e.before.length);same(U.identity(forward),e.complete_output,role+" complete output");}
 same(forward,expected,"complete "+role+" exact forward output");
 let reverse=expected,position=expected;
 for(const e of d.edits.slice().reverse()){const at=reverse.indexOf(e.after);need(at>=0&&reverse.indexOf(e.after,at+1)<0,role+" unique global inverse anchor");reverse=reverse.slice(0,at)+e.before+reverse.slice(at+e.after.length);need(position.slice(e.character_offset,e.character_offset+e.after.length)===e.after,role+" exact coordinate inverse");position=position.slice(0,e.character_offset)+e.before+position.slice(e.character_offset+e.after.length);}
 same(reverse,old,"complete "+role+" global inverse");same(position,old,"complete "+role+" coordinate inverse");
 ledgers.push({role,edits:d.edits.length,complete_original:U.identity(old),complete_current:U.identity(expected),global_and_coordinate_inverse:true});
}
const P=new Function(S["prior-captures.js"]+"\nreturn createNative3908PriorCaptureReader;")()(U,UTF8,J,parseJSON),raws={};
for(const[name,pin]of Object.entries(profile.prior_sources)){same(pin,packet.complete_sources["prior/"+name+".json"].pin,"whole original prior evidence pin "+name);raws[name]=S["prior/"+name+".json"];}
const prior=P.prepare(profile,raws);need(prior.byPath.size===75&&prior.used.size===0&&prior.readbacks.length===0,"source-only admission no raw prior body reads");
same(Object.keys(packet.complete_prior_indexes).sort(),[...prior.byPath.keys()].sort(),"all seventy-five actual original index bodies");
const census=[0,1].map(w=>parseJSON(S["original-log-census-"+w+".json"]).value);for(let w=0;w<2;w++)same(packet.complete_sources["original-log-census-"+w+".json"].pin,original.logs[w].source_log_census,"fixed complete original log census "+w);
let streams=0,chunks=0,bytes=0;const members=new Set();
for(const[path,row]of prior.byPath){
 const item=packet.complete_prior_indexes[path];whole(item.raw,item.pin,"complete captured index "+path);same(item.pin,row.index,"complete actual prior index location "+path);
 const index=parseJSON(item.raw).value;same(index.path,path,"complete prior logical path");same(index.complete_identity,row.complete_identity,"complete prior whole identity");same(index.parts,row.parts,"all complete prior persisted ranges");
 need(index.complete_UTF8_reconstruction&&index.whole_file_captured_before_remote_IO&&index.all_parts_complete_remote_readback&&index.maximum_part_bytes===675000,"original full capture and bounded storage contract");
 const m=index.metadata,proofs=m.complete_transport_proofs??(m.transport_proof?[m.transport_proof]:[]);
 for(const proof of proofs){
  const matches=census[m.window].complete_streams.filter(x=>x.member===proof.member);need(matches.length===1&&!members.has(m.window+":"+proof.member),"one previously decoded strict stream");members.add(m.window+":"+proof.member);const a=matches[0];
  same(proof,{member:a.member,role:a.role,complete_identity:a.complete_identity,compressed_identity:a.compressed_identity,chunks:a.chunks,original_chunk_characters:16384,producer_chunk_text_hash_and_roundtrip_fields_present:true,complete_original_chunk_fields_verified:true,complete_base64_and_deflate_extent_verified:true,Adler32_verified:true,whole_compressed_and_raw_SHA256_verified:true},"complete actual prior strict proof matches original log census");
  streams++;chunks+=a.chunks;bytes+=a.complete_identity.bytes;
 }
}
same({streams,chunks,bytes},{streams:131,chunks:542,bytes:51745495},"exact verified previously decoded population");
const receive=S["receive-continuation.js"],execute=S["execute-continuation.js"];
need(new Function(receive+"\nreturn receiveNative3908Original85Continuation;")().length===12,"complete twelve-argument continuation definition");
need(new Function(execute+"\nreturn executeNative3908Original85Continuation;")().length===2,"complete two-argument executor definition");
need((receive.match(/decoder\.decodeChunks\(/g)||[]).length===1,"only one actual remaining-stream decoder site");
need(!execute.includes("return receiveNative3908Original85;")&&execute.includes("return receiveNative3908Original85Continuation;"),"never instantiate or call original receiver again");
need(receive.includes("if(prior.byPath.has(target))")&&receive.includes("await io.readPrior(target)")&&receive.includes("restoreProof(parsed,proof,part.member")&&receive.includes("else{\n   let bytes=new Uint8Array"),"separate complete old raw readback and new decoding branches");
need(receive.includes("newlyDecodedStreams===79&&newlyDecodedChunks===145&&newlyDecodedRaw===14190477")&&receive.includes("restoredFiles===75&&restoredStreams===131&&restoredChunks===542&&restoredRaw===51745495"),"both complete source-fixed stream populations enforced");
need(receive.includes("files.length===133&&inventories.length===3&&decodedStreams===210&&decodedChunks===687&&decodedRaw===65935972")&&receive.includes("original.length===85"),"all original final whole population predicates retained");
need(receive.includes('maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304')&&receive.includes("chunkCharacters:16384,chunkMetadata:true"),"unchanged complete strict transport limits");
need(execute.includes('if(context.authorization!=="ROOT_REVIEWED_ORIGINAL3908_85_REPORT_CONTINUATION_V1")')&&execute.includes('native3908-original85-continuation:'),"explicit independent root authorization and guard");
need(execute.indexOf('const startPin=await freeze(')<execute.indexOf("state.receiver_calls=1")&&execute.indexOf("state.receiver_calls=1")<execute.indexOf("const actual=await receive("),"durable full START before the unique actual continuation");
need(execute.includes('context.store(prefix+"COMPLETE_RESULT_RAW",raw)')&&execute.indexOf('context.load(prefix+"COMPLETE_RESULT_RAW")===actual.raw')<execute.indexOf('const result=await persistFile("complete-host-result.json",actual.raw'),"complete return synchronously captured before remote result IO");
need(execute.includes("readonly expected SHA, no repeat create")&&execute.includes("UNKNOWN_CREATE_OUTCOME")&&execute.includes('context.mode==="persist-captured-only"'),"unknown IO preservation and captured-only mode retained");
need(receive.includes('numeric_semantics_qualification:"HOLD"')&&receive.includes("original_native_failure_reclassified:false")&&receive.includes("host_original_ZIP_received:false"),"old native failure and actual archive/numeric scope preserved");
return{schema:"heptatorch.main3908.original85-host.continuation-source-review.v1",status:"PASS_FIXED_PRIOR75_AND_REMAINING79_CONTINUATION_SOURCE_ONLY",checks:checks.length,complete_checks:checks,complete_derivations:ledgers,complete_prior_admission:prior.proof,complete_original_index_count:75,complete_original_index_bytes:Object.values(packet.complete_prior_indexes).reduce((n,x)=>n+x.pin.bytes,0),verified_previous_strict_streams:streams,verified_previous_strict_chunks:chunks,verified_previous_raw_bytes:bytes,new_streams_allowed_only_after_explicit_actual_GO:79,actual_prior_raw_files_read:0,actual_streams_decoded:0,actual_START_created:false,actual_receiver_invocations:0,original_receiver_invocations:0,native_Torch_or_archive_reexecution:false,original_failure_preserved:true};
}
