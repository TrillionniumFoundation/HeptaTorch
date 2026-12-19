function decodeAdam16RegistryEvidence(input,identity){
"use strict";
let checks=0;const need=(v,m)=>{checks++;if(!v)throw Error("Adam16 registry evidence: "+m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
for(const [key,pin]of Object.entries(input.pins))need(typeof input[key]==="string"&&eq(identity(input[key]),pin),"whole fixed input "+key);
const codec=new Function(input.codecRaw)(),utf8=new Function(input.utf8Raw+"\nreturn createStrictUtf8;")()(),parse=new Function(input.jsonRaw+"\nreturn parseLargeLosslessJson;")(),sha=new Function(input.shaRaw+"\nreturn createStreamingSHA256;")()();
const receiver=new Function(input.receiverRaw+"\nreturn createShort32FailureReceiver;")()(identity,codec,parse,sha);
const rows=[],records=[];
for(const [ordinal,line]of input.logRaw.split("\n").entries()){
 const m=/^(?:\uFEFF)?(\d{4}-\d\d-\d\dT[^ ]+) (.*)$/.exec(line);if(!m||!m[2].startsWith("{"))continue;
 let parsed;try{parsed=parse(m[2]).value;}catch{continue;}
 if(parsed.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK")rows.push({value:parsed,line:ordinal,timestamp:m[1]});
 else if(parsed.status)records.push({value:parsed,line:ordinal,timestamp:m[1]});
}
const format={chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304};
const idxMember="main3777-streamed-linker-complete-export-plan.json",idxRole="main3777-streamed-linker-complete-report-index",wanted={bytes:109420,sha256:"b347c0ac19c296ccd547d35457adc2979e129a1a9a82c7a66517b8d2a6a5569a"};
const decoded=receiver.decodeChunks(rows,idxMember,idxRole,wanted,format),indexRaw=utf8.decode(decoded.bytes),parsedIndex=parse(indexRaw),index=parsedIndex.value;
need(index.schema==="heptatorch.main3777.streamed-linker.complete-report-export-plan.v1"&&index.qualification==="TRANSPORT_ONLY"&&index.no_native_execution_in_export===true&&index.no_qualification_promoted===true,"exact original export schema/scope");
need(index.raw_part_bytes===900000&&index.original_raw_stream_cap===1048576&&index.original_global_encoded_character_cap===4194304&&index.original_chunk_characters===16384,"all original transport caps");
need(index.complete_files.length===91&&index.complete_part_streams===102&&index.whole_selected_bytes===15981742&&eq(index.missing_intended_reports,[]),"entire actual export population");
let total=0;const names=new Set(),streamMembers=new Set([idxMember]),parts=[];
for(const file of index.complete_files){
 need(typeof file.path==="string"&&!file.path.startsWith("/")&&!file.path.split("/").some(x=>x===".."||x==="."||!x)&&!names.has(file.path),"distinct relative whole original file");
 names.add(file.path);total+=file.complete_identity.bytes;need(file.complete_identity.bytes<=16777216&&file.complete_parts.length>0,"original file cap and full ranges");
 let offset=0;
 for(const [ordinal,p]of file.complete_parts.entries()){
  need(p.part_index===ordinal&&p.start===offset&&p.end_exclusive-p.start===p.complete_identity.bytes&&p.complete_identity.bytes<=900000,"whole range ordinal/extent");
  need(p.member==="reports/"+file.path+".part-"+String(ordinal).padStart(4,"0")+".utf8"&&p.role==="main3777-streamed-linker-complete-report-part"&&!streamMembers.has(p.member),"exact distinct original stream name");
  need(p.complete_identity.bytes>0||file.complete_identity.bytes===0&&file.complete_parts.length===1,"unique empty original range");
  offset=p.end_exclusive;streamMembers.add(p.member);parts.push(p);
 }
 need(offset===file.complete_identity.bytes,"whole file EOF");
}
need(total===index.whole_selected_bytes&&total<=67108864&&parts.length===102,"whole selected census and original aggregate cap");
need(rows.length===249&&rows.every(r=>streamMembers.has(r.value.original_member))&&new Set(rows.map(r=>r.value.original_member)).size===103,"all original chunk/stream members exactly present");
const encoded=rows.reduce((n,r)=>n+r.value.encoded.length,0);need(encoded===2768872&&encoded<=4194304,"entire original encoded bound");
const summaries=records.filter(r=>r.value.status==="PASS_COMPLETE_MAIN3777_STREAMED_LINKER_REPORT_EXPORT");
need(summaries.length===1&&summaries[0].value.complete_files===91&&summaries[0].value.streams===103&&summaries[0].value.encoded_characters===encoded&&eq(summaries[0].value.plan,wanted)&&summaries[0].value.whole_selected_bytes===total,"one whole complete terminal export declaration");
const selected=["run.json","cold/result.json","cold/a/native/build.json","cold/b/native/build.json","custody/result.json",
...["source","linker-source","toolchain","streamed-a","streamed-b","linker-bind","cold","custody"].flatMap(n=>["json","stdout","stderr"].map(ext=>"processes/"+n+"/runner."+ext))];
const files=[],proofs=[decoded.proof];
for(const path of selected){
 const file=index.complete_files.find(x=>x.path===path);need(!!file,"exact selected full report "+path);
 const texts=[];let bytes=0;
 for(const p of file.complete_parts){
  const result=receiver.decodeChunks(rows,p.member,p.role,p.complete_identity,format);
  need(eq(result.proof.compressed_identity,p.compressed_identity)&&rows.filter(r=>r.value.original_member===p.member).reduce((s,r)=>s+r.value.encoded.length,0)===p.encoded_characters,"complete selected compressed manifest binding");
  const raw=utf8.decode(result.bytes);need(eq(identity(raw),p.complete_identity),"strict complete selected UTF8");texts.push(raw);bytes+=result.bytes.length;proofs.push(result.proof);
 }
 const raw=texts.join("");need(bytes===file.complete_identity.bytes&&eq(identity(raw),file.complete_identity),"entire selected report identity "+path);
 files.push({path,raw,identity:file.complete_identity,original_physical:file.complete_original_physical,parts:file.complete_parts,parse:path.endsWith(".json")?parse(raw).stats:null});
}
const registry=parse(files.find(x=>x.path==="run.json").raw).value;
need(registry.context.GITHUB_RUN_ID==="50483267126"&&registry.context.GITHUB_RUN_ATTEMPT==="1"&&registry.context.GITHUB_SHA==="65591efeca2b6152b5ea84494e270d3608a8f39a","full actual registry official tuple");
need(registry.status==="PASS_COMPLETE_MAIN3777_ADAM_ORDER_QUALIFIED_STREAMED_LINKER_DOUBLE_COLD_BUILD_ONLY"&&eq(registry.failed_phases,[])&&registry.earlier_failure_conclusions_changed===false,"complete producer status retained");
need(eq(registry.phases.map(x=>x.phase),["source","linker-source","toolchain","streamed-a","streamed-b","linker-bind","cold","custody"])&&registry.phases.every(x=>x.status==="PASS"),"all seven normal plus later custody actually complete");
return{schema:"heptatorch.adam16.registry-failure-selected-evidence.v1",status:"PASS_COMPLETE_SELECTED_ORIGINAL_REPORT_TRANSPORT_ONLY",checks,indexRaw,files,complete_decoded_stream_proofs:proofs,complete_declared_file_census:index.complete_files.map(f=>({path:f.path,identity:f.complete_identity,parts:f.complete_parts.length})),all_91_report_bodies_received:false,received_files:files.length,received_bytes:files.reduce((n,f)=>n+f.identity.bytes,0),encoded_characters_declared:encoded,whole_official_log:identity(input.logRaw),registry_context:registry.context,registry_status:registry.status,registry_phases:registry.phases.map(x=>({phase:x.phase,status:x.status,report_path:x.report_path,producer_status:x.producer_status})),original_application_failure_preserved:true,application_cases_executed:null,archive_ZIP_received:false,new_native_or_Torch_executed:false};
}