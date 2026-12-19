async function replayOriginal16Current3884RelayReady(ready,readBlobRawString,U){
"use strict";
const checkRows=[],reads=new Map(),raws=new Map(),promises=new Map();
const need=(v,m)=>{if(!v)throw Error("original16 relay ready replay: "+m);checkRows.push({label:m,pass:true});};
const norm=v=>Array.isArray(v)?v.map(norm):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,norm(v[k])])):v;
const same=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b));
need(ready.schema==="heptatorch.main3884.original-adam16.actual50519250634.ready.v1"&&ready.qualification==="SOURCE_ONLY"
 &&ready.actual_archive_received===false&&ready.new_numeric_comparison_executed===false&&ready.production_files===36
 &&ready.actual_receiving_tuple===null,"complete source-only ready and unknown future receiving tuple");
async function get(pin,label){
 need(pin&&/^[0-9a-f]{40}$/.test(pin.blob)&&Number.isSafeInteger(pin.bytes)&&/^[0-9a-f]{64}$/.test(pin.sha256),"complete immutable pin "+label);
 if(!promises.has(pin.blob))promises.set(pin.blob,Promise.resolve().then(()=>readBlobRawString(pin.blob)));
 const raw=await promises.get(pin.blob);
 need(typeof raw==="string"&&same(U.identity(raw),{bytes:pin.bytes,sha256:pin.sha256}),"whole input "+label);
 if(reads.has(pin.blob))need(same(reads.get(pin.blob).identity,{bytes:pin.bytes,sha256:pin.sha256}),"same complete unique source identity "+label);
 else reads.set(pin.blob,{blob:pin.blob,identity:{bytes:pin.bytes,sha256:pin.sha256}});
 raws.set(pin.blob,raw);return raw;
}
const inputRaw=await get(ready.review_input,"complete source derivation and fixed originals");
const input=JSON.parse(inputRaw),readersRaw=await get(ready.reader_result,"complete Python result and every edit"),publicationRaw=await get(ready.publication_result,"complete36 publication sources and contract/workflow inverses"),reviewer=await get(ready.reviewer,"whole source reviewer"),expected=await get(ready.review_result,"whole source review result");
const readers=JSON.parse(readersRaw),publication=JSON.parse(publicationRaw);
const result=new Function("return ("+reviewer+");")()(input,readers,publication,U);
const actual=JSON.stringify(result,null,2)+"\n";
need(actual===expected&&result.checks===283&&result.complete_refusals.length===5,"entire283 source checks and five refusals reproduce byte for byte");
need(await get(ready.reader_input,"complete reader constructor input")===JSON.stringify(input.complete_reader_input,null,2)+"\n","reader input standalone closure");
need(await get(ready.compose_readers,"complete reader constructor")===input.complete_reader_generator,"whole reader constructor source");
need(await get(ready.publication_input,"complete publication constructor input")===JSON.stringify(input.complete_publication_input,null,2)+"\n","publication input standalone closure");
need(await get(ready.assemble_publication,"complete publication constructor")===input.complete_publication_generator,"whole publication constructor source");
const sourceRows=JSON.parse(await get(ready.production_roster,"entire36 production publication roster"));
need(Array.isArray(sourceRows)&&sourceRows.length===36&&new Set(sourceRows.map(v=>v.path)).size===36&&same(sourceRows.map(v=>v.path).sort(),Object.keys(publication.complete_files).sort()),"one exact complete source roster");
const producerFiles={};
for(const row of sourceRows){
 const raw=await get(row,"whole production "+row.path);
 need(raw===publication.complete_files[row.path]&&same(U.identity(raw),publication.complete_identities[row.path]),"entire regenerated production source "+row.path);
 producerFiles[row.path]=raw;
}
const ns=input.complete_publication_input.scope.namespace+"/";
const hostPacket=JSON.parse(await get(ready.host_source_input,"whole subsequent actual host input"));
need(same(hostPacket.complete_files,Object.fromEntries(sourceRows.map(r=>[r.path,{blob:r.blob,bytes:r.bytes,sha256:r.sha256}]))),"complete source-only host packet matches every published source");
const prepared=await new Function("return ("+producerFiles[ns+"prepare-host.js"]+");")()(hostPacket,async blob=>{
 need(raws.has(blob),"prepared host reads only already fully verified source "+blob);return raws.get(blob);
});
need(prepared.complete_source_readbacks.length===36&&prepared.actual_archive_received===false&&prepared.archived_code_executed===false&&prepared.Python_executed===false&&prepared.native_executed===false&&prepared.Torch_executed===false,"complete prepared host source construction, without receiving bytes");
const c=JSON.parse(producerFiles[ns+"source-contract.json"]);
prepared.api.originalMetadata(JSON.parse(producerFiles[ns+"original-run.json"]),JSON.parse(producerFiles[ns+"original-jobs.json"]),JSON.parse(producerFiles[ns+"original-artifacts.json"]),c.complete_fixed_artifact);
need(true,"prepared host retains the exact original official metadata interface");
const provenance=JSON.parse(await get(ready.provenance,"whole original source provenance"));
need(provenance.complete_inputs.length===12&&provenance.actual_archive_received===false,"every original parent input explicitly retained");
for(const row of provenance.complete_inputs){
 const raw=await get(row,"whole original "+row.role);
 if(row.target)need(raw===producerFiles[ns+row.target],"whole current source body copied from exact original "+row.target);
 else if(row.role==="current-native-interfaces"){
  const original=JSON.parse(raw);
  need(original["run.py"]===producerFiles[ns+"original_native_controller.py"]&&original["common.py"]===producerFiles[ns+"original_native_common.py"]&&original["archive.py"]===producerFiles[ns+"original_native_archive.py"],"whole current native controller/common/archive interfaces");
  need(original["cold.py"].includes('functions=3884, units_per_cold=63, independently_produced_objects=126,')&&original["cold.py"].includes('complete_compared_files=compared, physical_build_files=snapshots,'),"complete original current cold output field interface");
 }else if(row.role==="complete-old-host-and-all23-producer-sources"){
  const original=JSON.parse(raw),base="tools/main3777_adam16_actual50498695624_zip_relay_v1/";
  need(original.current_gzip_tar===input.complete_js_tar_parent&&original.current_wire===input.complete_original_wire,"whole inherited original hosted TAR and seven-file wire readers");
  for(const[name,key]of [["codec.js","zip_codec"],["utf8.js","utf8"],["json.js","json"],["stream-sha.js","stream_sha"],["chunk-receiver.js","chunk_receiver"]])
   need(original.host_codecs[key].raw===input.complete_unchanged_host_sources[name],"entire original hosted dependency source "+name);
  for(const[name,key]of [["old-receive","receive.py"],["old-archive-reader","archive_reader.py"],["original_download_codec.py","original_download_codec.py"],["original_zip_receiver.py","original_zip_receiver.py"]])
   need(original.complete_production_files[base+key]===input.complete_reader_input.sources[name].raw,"whole original Python source derivation parent "+key);
  need(original.complete_production_files[base+"original_native.py"]===input.complete_original_native
   &&original.complete_production_files[base+"original-cases.json"]===producerFiles[ns+"original-cases.json"]
   &&original.complete_production_files[base+"original_public_wire.py"]===producerFiles[ns+"original_public_wire.py"]
   &&original.complete_production_files[base+"original_run_native.py"]===producerFiles[ns+"original_run_native.py"],"entire unchanged original observer parent, fixture, public wire and resource wrapper");
 }else if(row.role==="whole-original-successful-job-log"){
  const excerpt=JSON.parse(producerFiles[ns+"original-archive-stdout.json"]),lines=raw.split("\n");
  need(same(excerpt.complete_original_log,{blob:row.blob,bytes:row.bytes,sha256:row.sha256})&&excerpt.complete_original_records.length===5,"whole original log pin and five complete selected original records");
  for(const entry of excerpt.complete_original_records){
   need(lines[entry.line-1].includes(entry.raw)&&raw.split(entry.raw).length===2&&same(JSON.parse(entry.raw),entry.value),"each exact actual whole log record at original line "+entry.line);
   if(entry.utf16_offset!==undefined)need(raw.slice(entry.utf16_offset,entry.utf16_offset+entry.raw.length)===entry.raw,"exact stored original log character offset "+entry.line);
  }
  need(same(excerpt.complete_original_records[0].value.actual_native,c.actual_native)&&same(excerpt.complete_original_records[1].value.archive,c.inner_gzip)&&same(excerpt.complete_original_records[3].value.archive,c.outer_gzip)&&excerpt.complete_original_records[4].value.artifact_id===c.artifact_id,"actual original log independently binds new image, inner/outer archive and finalized artifact");
 }else throw Error("unknown provenance role "+row.role);
}
for(const [name,pin]of Object.entries(ready.preserved_source_failures||{})){
 const failure=JSON.parse(await get(pin,"whole preserved source preparation failure "+name));need(failure.production_changed===false&&(failure.archive_received===false||failure.actual_archive_received===false),"original source author/reader failure remains explicit "+name);
}
return {schema:"heptatorch.main3884.original-adam16.actual50519250634.fresh-source-replay.v1",
 status:"PASS_COMPLETE_FRESH_SOURCE_PUBLICATION_REPLAY_ONLY",source_checks:283,source_refusals:5,
 replay_checks:checkRows.length,complete_replay_checks:checkRows,complete_source_review:U.identity(actual),
 complete_production_files:sourceRows,complete_unique_readbacks:[...reads.values()].sort((a,b)=>a.blob.localeCompare(b.blob)),
 complete_host_source_prepared:true,actual_archive_received:false,actual_receiving_tuple:null,
 Python_executed:false,native_executed:false,Torch_executed:false,archived_code_executed:false,
 old_failed_c55d_application_reclassified:false,new_numeric_comparison_executed:false,refs_written:false,qualification:"SOURCE_ONLY"};
}
