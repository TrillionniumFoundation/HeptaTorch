async function replayTensor3908TwoWindowHostSource(packet,readRaw){
"use strict";
const U=new Function(packet.complete_identity_source)();let G=null;
const cache=new Map(),requests=[],checks=[];
function need(v,s){checks.push({check:s,passed:!!v});if(!v)throw Error("Tensor3908 SOURCE replay: "+s);}
function id(p){return{bytes:p.bytes,sha256:p.sha256};}
async function get(pin,label){
 need(pin&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[0-9a-f]{64}$/.test(pin.sha256),"whole fixed input pin "+label);
 requests.push({ordinal:requests.length,label,pin});
 if(!cache.has(pin.blob_sha))cache.set(pin.blob_sha,(async()=>{const raw=await readRaw({...pin});need(typeof raw==="string","whole raw input "+label);const actual=U.identity(raw);need(actual.bytes===pin.bytes&&actual.sha256===pin.sha256,"entire immutable input "+label);if(G)need(G.gitBlobSha(raw)===pin.blob_sha,"whole Git object "+label);return raw;})());
 const raw=await cache.get(pin.blob_sha),actual=U.identity(raw);need(actual.bytes===pin.bytes&&actual.sha256===pin.sha256,"exact repeated input identity "+label);return raw;
}
const identityRaw=await get(packet.identity,"identity"),utf8Raw=await get(packet.utf8,"UTF8"),publisherRaw=await get(packet.publisher,"original Git identity source");
need(identityRaw===packet.complete_identity_source,"whole identity bootstrap source");
const UTF8=new Function(utf8Raw+";return createStrictUtf8();")();
G=new Function(publisherRaw+";return createMain3908MetadataPublisher;")()(U,UTF8,{},()=>undefined,()=>undefined);
for(const [sha,promise]of cache)need(G.gitBlobSha(await promise)===sha,"complete bootstrap Git identity");
const roster=JSON.parse(await get(packet.core_roster,"complete twenty-source roster"));
need(roster.schema==="heptatorch.public.tensor3908.two-window-source-publication-roster.v1"&&roster.files.length===20&&roster.production_files===10&&new Set(roster.files.map(r=>r.path)).size===20,"all twenty whole new source and evidence paths");
const whole={};for(const row of roster.files)whole[row.path]=await get(row,row.path);
const ns="tools/host_receivers/public_tensor3908_receipt_windows_v1",input=JSON.parse(whole[ns+"/evidence/complete-source-input.json"]);
const assemble=new Function(whole[ns+"/evidence/source-assembler.js"]+";return assembleTensor3908TwoWindowHostSource;")(),assembled=assemble(input,U,G.gitBlobSha);
need(JSON.stringify(assembled,null,2)+"\n"===whole[ns+"/evidence/complete-source-derivation.json"],"complete source assembly and all inverse fields byte equal");
for(const row of assembled.complete_output_files)need(whole[row.path]===row.complete_raw,"whole published production body "+row.path);
const reviewInput=JSON.parse(whole[ns+"/evidence/complete-review-input.json"]),reviewer=new Function(whole[ns+"/evidence/source-reviewer.js"]+";return reviewTensor3908TwoWindowHost;")();
for(const [name,pin]of Object.entries(reviewInput.complete_source_pins))need(await get(pin,"complete runtime "+name)===reviewInput.complete_sources[name],"full independent runtime source "+name);
for(const [name,pin]of Object.entries(reviewInput.complete_original_writer_pins))need(await get(pin,"complete original writer "+name)===reviewInput.complete_original_writer_sources[name],"full unchanged original writer "+name);
need(reviewInput.complete_loader===whole[ns+"/load.js"],"same actual loader in source and production");
const reviewed=await reviewer(reviewInput);
need(JSON.stringify(reviewed,null,2)+"\n"===whole[ns+"/evidence/complete-source-review.json"],"whole independent source review result byte equal");
need(JSON.stringify(reviewed.complete_pending_result,null,2)+"\n"===whole[ns+"/evidence/complete-source-pending.json"],"whole pending admission exact");
need(JSON.stringify(reviewed.complete_finite_controls,null,2)+"\n"===whole[ns+"/evidence/finite-controls-result.json"],"complete finite source controls exact");
const unique=[];for(const[blob,promise]of cache){const raw=await promise;unique.push({blob_sha:blob,...U.identity(raw)});}unique.sort((a,b)=>a.blob_sha.localeCompare(b.blob_sha));
return{schema:"heptatorch.public.tensor3908.two-window-full-source-replay.v1",status:"PASS_COMPLETE_SOURCE_ONLY",assembly_checks:assembled.checks,source_review_checks:reviewed.checks,finite_controls:reviewed.complete_finite_controls.checks,complete_source_review:reviewed,complete_source_assembly_identity:U.identity(JSON.stringify(assembled,null,2)+"\n"),complete_unique_read_roster:unique,complete_ordered_read_requests:requests,complete_checks:checks,checks:checks.length,production_files:10,original_producer_or_codec_changed:false,actual_original_logs_read:0,actual_original_streams_decoded:0,actual_STARTs_created:0,actual_ZIP_members_decoded:false,public_tensor_qualified:false};
}
