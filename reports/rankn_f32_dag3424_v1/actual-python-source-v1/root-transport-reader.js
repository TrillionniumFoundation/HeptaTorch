function readComplete3424ActualSourceLog(input){
"use strict";
const {identity}=new Function(input.identityCode)(),z=new Function(input.zlibCode)(),need=(v,m)=>{if(!v)throw Error("complete3424source log: "+m);},same=(a,b,m)=>need(JSON.stringify(a)===JSON.stringify(b),m);
same(identity(input.logRaw),{bytes:581720,sha256:"d94658d50482f318524df7759826f5102f98a1d0e80e0c7bbd531c20ca737da4"},"full immutable actual job log");
same(identity(input.zlibCode),{bytes:5115,sha256:"4bed8fdda28f8d8074e85250f163c7965f56c335330a6997bfa66169793827fe"},"original bounded full zlib decoder");
const records=[];
for(const [i,line]of input.logRaw.split("\n").entries()){
 const raw=line.replace(/^\d{4}-\d\d-\d\dT[0-9:.]+Z /,"");
 if(raw.startsWith("{"))records.push({line:i+1,value:JSON.parse(raw)});
}
const one=status=>{const a=records.filter(x=>x.value.status===status);need(a.length===1,"one "+status);return a[0].value;};
const terminal=one("COMPLETE_CURRENT3424_SOURCE_PROOF_EXPORT"),marker=one("PASS_ACTUAL_PYTHON3424_COMPOSITION_AND62_UNIT_SOURCE_PARTITION"),upload=one("CURRENT3424_SOURCE_ARTIFACT_IDENTITY");
need(terminal.native_executed===false&&terminal.Torch_executed===false&&terminal.public_qualification==="HOLD","source-only exact terminal");
same(marker.source,{bytes:11231517,sha256:"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"},"actual a0eb source");
need(marker.native_executed===false&&marker.units===62&&marker.original65_refused===true,"actual source partition marker");
const chunks=records.filter(x=>x.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK").map(x=>x.value);
need(records.length===52&&chunks.length===49&&terminal.streams.length===20,"exact complete log record census");
const files=[],seen=new Set;let chars=0,used=0;
for(const s of terminal.streams){
 need(typeof s.path==="string"&&!s.path.startsWith("/")&&!s.path.split("/").some(x=>!x||x==="."||x==="..")&&!seen.has(s.path),"unique relative whole original member");
 seen.add(s.path);const rows=chunks.filter(x=>x.original_member==="current3424-source/"+s.path);need(rows.length===s.chunks,"every expected chunk");
 let encoded="",offset=0;
 for(const [ordinal,r]of rows.entries()){
  need(r.chunk_index===ordinal&&r.chunk_count===rows.length&&r.text_offset===offset,"all ordered coordinates");
  need(r.encoding==="base64-zlib"&&r.role==="current3424-complete-source-proof"&&r.complete_zlib_EOF_and_byte_roundtrip===true,"fixed encoding and exact transport role");
  same(r.complete_identity,s.identity,"per-chunk whole file identity");same(r.compressed_identity,s.compressed_identity,"per-chunk complete compressed identity");
  need(typeof r.encoded==="string"&&r.encoded.length>0&&r.encoded.length<=16384,"original bounded chunk");
  need(identity(r.encoded).sha256===r.chunk_text_sha256,"complete encoded chunk hash");
  encoded+=r.encoded;offset+=r.encoded.length;used++;
 }
 need(offset===s.encoded_characters,"whole encoded text EOF");
 const compressed=z.decodeBase64(encoded);same(identity(compressed),s.compressed_identity,"entire compressed byte stream");
 const bytes=z.inflateZlib(compressed,s.identity.bytes);same(identity(bytes),s.identity,"entire original byte stream");
 const content=z.ascii(bytes);same(identity(content),s.identity,"lossless ASCII conversion");
 files.push({path:s.path,content,identity:s.identity,compressed:s.compressed_identity,chunks:rows.length,whole_zlib_EOF_and_checksum_checked:true});chars+=offset;
}
need(used===49&&chars===terminal.complete_encoded_characters&&chars===517916,"no omitted or extra chunks");
need(input.jobs.total_count===1&&input.jobs.jobs.length===1,"one actual source job");const job=input.jobs.jobs[0];
need(job.id===155245926983&&job.run_id===50327432791&&job.head_sha==="c5bc57e7899fb8042b5326f9e1acfa76d446209e"&&job.status==="completed"&&job.conclusion==="success","exact successful original job");
need(job.steps.every(x=>x.status==="completed"&&x.conclusion==="success"),"all actual source workflow steps succeeded");
need(input.artifacts.total_count===1&&input.artifacts.artifacts.length===1,"complete artifact metadata population");const artifact=input.artifacts.artifacts[0];
need(artifact.id===17249685747&&artifact.expired===false&&artifact.size_in_bytes===15505886&&artifact.digest==="sha256:884cc6bd4f340276aa561dd6652e0eaf13a1abb773fdc8db38caf7ae17fd7422","actual immutable artifact identity");
need(artifact.workflow_run.id===job.run_id&&artifact.workflow_run.head_sha===job.head_sha,"artifact belongs to exact job head/run");
need(upload.SOURCE_ARTIFACT_ID===String(artifact.id)&&"sha256:"+upload.SOURCE_ARTIFACT_DIGEST===artifact.digest&&upload.SOURCE_ARTIFACT_URL==="https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50327432791/artifacts/17249685747","complete original upload line and official metadata join");
return {schema:"heptatorch3424.actual-source-log.complete-transport-review.v1",status:"PASS_COMPLETE_TWENTY_ORIGINAL_SOURCE_PROOF_STREAMS",job:{id:job.id,run:job.run_id,head:job.head_sha,status:job.status,conclusion:job.conclusion},log:identity(input.logRaw),source:marker.source,artifact,artifact_ZIP_downloaded:false,complete_original_files:files,complete_encoded_chunks:49,complete_encoded_characters:chars,all_original_file_bytes_recovered:true,new_Python_executed_by_reader:false,native_executed:false,Torch_executed:false,full_PyTorch_rewrite_complete:false};
}