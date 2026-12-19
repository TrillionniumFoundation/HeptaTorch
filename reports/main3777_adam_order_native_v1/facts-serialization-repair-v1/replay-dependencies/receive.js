function receiveAdam16SourceFailureReports(input,U,T,utf8,parseJSON) {
"use strict";
let checks=0;const need=(x,m)=>{checks++;if(!x)throw Error(m);},same=(a,b,m)=>need(JSON.stringify(a)===JSON.stringify(b),m);
same(U.identity(input.log),input.log_identity,"whole original job log");
const rows=T.records(input.log),ends=rows.filter(r=>r.value.status==="PASS_COMPLETE_MAIN3777_STREAMED_LINKER_REPORT_EXPORT");need(ends.length===1,"one complete original export conclusion");const end=ends[0].value;
const format={chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304};
const member="main3777-streamed-linker-complete-export-plan.json",role="main3777-streamed-linker-complete-report-index";
const decoded=T.decodeChunks(rows,member,role,end.plan,format),rawPlan=utf8.decode(decoded.bytes),plan=parseJSON(rawPlan).value;
need(plan.schema==="heptatorch.main3777.streamed-linker.complete-report-export-plan.v1","original complete export plan");
need(plan.raw_part_bytes===900000&&plan.original_raw_stream_cap===1048576&&plan.original_global_encoded_character_cap===4194304&&plan.original_chunk_characters===16384,"all original transport caps");
need(plan.no_native_execution_in_export===true&&plan.no_qualification_promoted===true&&plan.all_whole_file_bytes_retained===true,"unaltered transport scope");
const files=[],allMembers=[member];let total=0,encoded=4*Math.ceil(decoded.proof.compressed_identity.bytes/3),streamCount=1,previous="";
for(const row of plan.complete_files){
need(typeof row.path==="string"&&row.path>previous&&!row.path.startsWith("/")&&!row.path.split("/").some(x=>!x||x==="."||x==="..")&&!row.path.includes("\\"),"unique sorted safe original member");previous=row.path;need(row.complete_identity.bytes<=16777216,"original whole file cap");let at=0,raw="",proofs=[];
for(const [i,p]of row.complete_parts.entries()){
need(p.part_index===i&&p.start===at&&p.end_exclusive-p.start===p.complete_identity.bytes&&p.complete_identity.bytes<=900000,"full ordered UTF8 part interval");
need(p.member==="reports/"+row.path+".part-"+String(i).padStart(4,"0")+".utf8"&&p.role==="main3777-streamed-linker-complete-report-part","exact original member and role");
const d=T.decodeChunks(rows,p.member,p.role,p.complete_identity,format);same(d.proof.compressed_identity,p.compressed_identity,"whole compressed producer part");
need(4*Math.ceil(p.compressed_identity.bytes/3)===p.encoded_characters,"original complete encoded count");
raw+=utf8.decode(d.bytes);at=p.end_exclusive;encoded+=p.encoded_characters;streamCount++;allMembers.push(p.member);proofs.push(d.proof);
}
need(row.complete_parts.length>0&&at===row.complete_identity.bytes,"whole original file coverage");same(U.identity(raw),row.complete_identity,"whole reconstructed original file");
total+=row.complete_identity.bytes;need(total<=67108864&&encoded<=4194304,"original global selected/raw/encoded bounds");
files.push({path:row.path,raw,identity:row.complete_identity,physical:row.complete_original_physical,complete_part_proofs:proofs});
}
const chunks=rows.filter(r=>r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK");
same([...new Set(chunks.map(r=>r.value.original_member))],allMembers,"every original emitted stream exactly in export order");
need(streamCount===end.streams&&streamCount===plan.complete_part_streams+1&&files.length===end.complete_files&&total===end.whole_selected_bytes&&total===plan.whole_selected_bytes&&encoded===end.encoded_characters,"entire actual report and global transport census");
need(end.earlier_failures_unchanged===true&&end.qualification==="TRANSPORT_ONLY","failed producer not reclassified");
return {schema:"heptatorch.adam16.actual-source-failure-complete-transport.v1",status:"PASS_COMPLETE_TRANSPORT_OF_ACTUAL_FAILED_SOURCE_RUN",checks,complete_plan:plan,complete_plan_raw:rawPlan,complete_index_proof:decoded.proof,files,complete_export_result:end,complete_log_identity:input.log_identity,original_JSON_records:rows.length,chunk_records:chunks.length,whole_selected_bytes:total,encoded_characters:encoded,ZIP_received:false,native_executed_by_receiver:false,Torch_executed_by_receiver:false,application_qualification:"HOLD"};
}