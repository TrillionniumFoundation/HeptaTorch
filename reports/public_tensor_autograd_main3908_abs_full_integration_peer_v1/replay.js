async function replayCompleteAbsIntegrationIndependentPeer(packet,readBlobRawString) {
"use strict";
if(packet.schema!=="heptatorch.public.abs-integration-independent-peer-replay-input.v1"||typeof readBlobRawString!=="function")throw Error("fixed SOURCE replay input and read-only raw reader");
const records=[],unique=new Map(),cache=new Map();
function fields(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
const bootstrap=[["identity",packet.identity_factory],["UTF8",packet.UTF8_factory],["Git",packet.Git_factory]];
const boot=await Promise.all(bootstrap.map(async([name,p])=>{const raw=await readBlobRawString(p.blob_sha);if(typeof raw!=="string")throw Error("missing complete bootstrap "+name);return [name,p,raw];}));
const U=new Function(boot[0][2])();
const UTF8=new Function(boot[1][2]+";return createStrictUtf8;")()();
const G=new Function("return ("+boot[2][2]+");")()(UTF8);
function identity(raw){return {blob_sha:G.gitBlob(UTF8.encode(raw)),...U.identity(raw)};}
function verify(raw,p,label){if(!same(identity(raw),fields(p)))throw Error("complete Git/UTF8 identity mismatch: "+label);}
for(const [name,p,raw]of boot){verify(raw,p,name);const f=fields(p);cache.set(f.blob_sha,Promise.resolve(raw));unique.set(f.blob_sha,f);records.push({label:"bootstrap/"+name,...f});}
async function get(p,label){
 const f=fields(p);if(f.blob_sha==="d7dee42f7e81656e196ebc657a405ac58eeeaf05")throw Error("direct large lineage read is forbidden");
 records.push({label,...f});
 if(cache.has(f.blob_sha)){if(!same(unique.get(f.blob_sha),f))throw Error("conflicting repeated complete source identity");return cache.get(f.blob_sha);}
 unique.set(f.blob_sha,f);
 const pending=(async()=>{const raw=await readBlobRawString(f.blob_sha);if(typeof raw!=="string")throw Error("missing whole source: "+label);verify(raw,f,label);return raw;})();
 cache.set(f.blob_sha,pending);return pending;
}
async function joined(manifest,label){
 if(!Array.isArray(manifest.parts)||manifest.max_piece_bytes!==900000)throw Error("exact bounded source storage profile");
 const text=await Promise.all(manifest.parts.map((p,i)=>get(p,label+"/part-"+i)));
 let byte=0,character=0;
 for(let i=0;i<text.length;i++){
  const p=manifest.parts[i],raw=text[i];
  if(p.ordinal!==i||p.byte_offset!==byte||p.character_offset!==character||p.bytes>900000||p.bytes<1||p.characters!==raw.length||p.character_end!==character+raw.length)throw Error("complete byte and character source coordinates");
  byte+=p.bytes;character+=raw.length;
 }
 const raw=text.join("");
 if(character!==manifest.whole_characters||byte!==manifest.whole.bytes||!same(U.identity(raw),{bytes:manifest.whole.bytes,sha256:manifest.whole.sha256}))throw Error("complete reconstructed source identity");
 if(manifest.whole.blob_sha&&G.gitBlob(UTF8.encode(raw))!==manifest.whole.blob_sha)throw Error("whole original large source Git identity");
 return {raw,receipt:{label,whole:{...manifest.whole},parts:manifest.parts.length,whole_characters:character,all_piece_bytes_and_hashes_checked:true,all_byte_and_character_offsets_checked:true,direct_whole_blob_read:false}};
}
const [inputMap,ready,roster,reviewer,expected]=await Promise.all([
 get(packet.author_input,"author/input"),get(packet.author_ready,"author/ready"),
 get(packet.author_roster,"author/roster"),get(packet.reviewer,"independent/reviewer"),get(packet.expected_result,"independent/expected-result")]);
const I=JSON.parse(inputMap),r=JSON.parse(ready);
const [metadataManifest,lineageManifest,componentReady,componentRoster,warningParentReady,baseline,phaseA]=await Promise.all([
 get(I.complete_metadata_derivations_storage,"metadata/storage-manifest"),
 get(I.lineage_storage_manifest,"lineage/storage-manifest"),
 get(I.complete_component_ready,"component/ready"),get(I.complete_component_roster,"component/roster"),
 get(I.complete_warning_parent_ready,"warning/parent-ready"),get(I.complete_baseline,"baseline/eight-cases"),
 get(I.complete_expected_phase_A_result,"derivation/complete-phase-A")]);

await Promise.all([get(I.phase_A_generator,"derivation/complete-code-generator"),get(I.phase_B_generator,"derivation/complete-metadata-generator"),get(packet.complete_history,"independent/full-reader-history")]);
const component=JSON.parse(componentReady);
const componentSource=await get(component.complete_selected_HIA_source,"component/full-original-selected-HIA");
const [metadata,lineage]=await Promise.all([joined(JSON.parse(metadataManifest),"metadata"),joined(JSON.parse(lineageManifest),"lineage")]);
if(metadata.receipt.parts!==8||lineage.receipt.parts!==9)throw Error("exact eight metadata and nine lineage storage pieces");
const beforeRows=Object.entries(I.complete_parent_sources).filter(([p])=>!p.endsWith("/source-derivations.json"));
const afterRows=Object.entries(I.complete_production_sources).filter(([p])=>!p.endsWith("/source-derivations.json"));
const beforePairs=await Promise.all(beforeRows.map(async([p,pin])=>[p,await get(pin,"before/"+p)]));
const afterPairs=await Promise.all(afterRows.map(async([p,pin])=>[p,await get(pin,"after/"+p)]));
const before=Object.fromEntries(beforePairs),after=Object.fromEntries(afterPairs);
after[r.complete_large_lineage_storage.production_path]=lineage.raw;
const data={inputMap,ready,roster,before,after,phaseA,metadata:metadata.raw,metadataManifest,baseline,componentReady,componentRoster,componentSource,warningParentReady};
const result=new Function("return ("+reviewer+");")()(data,U,UTF8,G);
const resultRaw=JSON.stringify(result)+"\n";
if(resultRaw!==expected)throw Error("independent complete source result differs from the entire expected original");
const orderedUnique=[...unique.values()].sort((a,b)=>a.blob_sha<b.blob_sha?-1:a.blob_sha>b.blob_sha?1:0);
return {
 schema:"heptatorch.public.abs-integration-independent-fresh-replay.v1",
 status:"PASS_COMPLETE_SOURCE_REPLAY_BYTE_EQUAL",
 complete_result:result,complete_result_identity:identity(resultRaw),
 complete_read_request_roster:records.map((row,ordinal)=>({ordinal,...row})),
 complete_unique_read_roster:orderedUnique,
 unique_whole_source_reads:orderedUnique.length,
 unique_whole_source_bytes:orderedUnique.reduce((n,r)=>n+r.bytes,0),
 complete_request_count:records.length,
 complete_reconstruction_receipts:[metadata.receipt,lineage.receipt],
 author_generators_whole_read_but_not_executed:true,
 complete_independent_result_byte_equal:true,
 complete_read_roster_order:"Requested order for read requests; full identity sort for unique reads, never completion order.",
 source_only:true,production_modified:false,CPython_executed:false,native_executed:false,
 Torch_executed:false,actual_job_logs_read:false,actual_payload_read:false,refs_written:false};
}