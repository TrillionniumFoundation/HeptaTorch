function readComplete3424NativeFailureLog(input){
"use strict";
const {identity}=new Function(input.identityCode)(),z=new Function(input.zlibCode)(),checks=[];
const need=(v,m)=>{if(!v)throw Error("native failure whole log: "+m);checks.push(m);};
const same=(a,b,m)=>need(JSON.stringify(a)===JSON.stringify(b),m);
same(identity(input.logRaw),{bytes:2120754,sha256:"fdeab9d415d04e71afcd891c76ebc11826b59e8ec27e303ba3027d73cab85cb3"},"complete exact failed native job log");
same(identity(input.zlibCode),{bytes:5115,sha256:"4bed8fdda28f8d8074e85250f163c7965f56c335330a6997bfa66169793827fe"},"unchanged whole zlib decoder");
const records=[];
for(const [i,line]of input.logRaw.split("\n").entries()){
 const raw=line.replace(/^\d{4}-\d\d-\d\dT[0-9:.]+Z /,"");
 if(raw.startsWith("{"))records.push({line:i+1,value:JSON.parse(raw)});
}
need(records.length===191,"complete 191 JSON record census");
const one=status=>{const a=records.filter(x=>x.value.status===status);need(a.length===1,"one "+status);return a[0].value;};
const source=one("PASS_ACTUAL_PYTHON3424_COMPOSITION_AND62_UNIT_SOURCE_PARTITION");
same(source.source,{bytes:11231517,sha256:"a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94"},"actual source identity");
need(source.units===62&&source.original65_refused===true&&source.native_executed===false,"source gate scope preserved");
const terminals=[
 {terminal:one("COMPLETE_CURRENT3424_SOURCE_PROOF_EXPORT"),prefix:"current3424-source/",role:"current3424-complete-source-proof",count:20,chunks:49,chars:518064},
 {terminal:one("COMPLETE_CURRENT3424_NATIVE_PROOF_EXPORT"),prefix:"current3424-native/",role:"current3424-complete-native-proof",count:49,chunks:126,chars:1378476}
];
need(terminals[0].terminal.native_executed===false&&terminals[0].terminal.Torch_executed===false&&terminals[0].terminal.public_qualification==="HOLD","source terminal scope");
need(terminals[1].terminal.application_executed===false&&terminals[1].terminal.Torch_executed===false&&terminals[1].terminal.qualification==="HOLD","failed native terminal scope");
const chunks=records.filter(x=>x.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK").map(x=>x.value);
need(chunks.length===175,"all175 encoded chunks");
const seen=new Set(),files=[];let used=0,totalChars=0;
for(const t of terminals){
 need(t.terminal.streams.length===t.count&&t.terminal.complete_encoded_characters===t.chars,"entire terminal census "+t.prefix);
 let tUsed=0,tChars=0;
 for(const s of t.terminal.streams){
  need(typeof s.path==="string"&&!s.path.startsWith("/")&&!s.path.split("/").some(x=>!x||x==="."||x===".."),"relative full original path "+s.path);
  const path=t.prefix+s.path;need(!seen.has(path),"unique stream "+path);seen.add(path);
  const rows=chunks.filter(r=>r.original_member===path);need(rows.length===s.chunks,"every expected chunk "+path);
  let encoded="",offset=0;
  for(const[ordinal,r]of rows.entries()){
   need(r.chunk_index===ordinal&&r.chunk_count===rows.length&&r.text_offset===offset,"exact ordered chunk "+path+":"+ordinal);
   need(r.encoding==="base64-zlib"&&r.role===t.role&&r.complete_zlib_EOF_and_byte_roundtrip===true,"fixed original transport "+path+":"+ordinal);
   same(r.complete_identity,s.identity,"original identity "+path+":"+ordinal);
   same(r.compressed_identity,s.compressed_identity,"compressed identity "+path+":"+ordinal);
   need(typeof r.encoded==="string"&&r.encoded.length>0&&r.encoded.length<=16384,"unchanged chunk bound "+path+":"+ordinal);
   need(identity(r.encoded).sha256===r.chunk_text_sha256,"entire encoded chunk hash "+path+":"+ordinal);
   encoded+=r.encoded;offset+=r.encoded.length;tUsed++;
  }
  need(offset===s.encoded_characters,"encoded EOF "+path);
  const compressed=z.decodeBase64(encoded);same(identity(compressed),s.compressed_identity,"whole compressed bytes "+path);
  const bytes=z.inflateZlib(compressed,s.identity.bytes);same(identity(bytes),s.identity,"whole original bytes "+path);
  const content=z.ascii(bytes);same(identity(content),s.identity,"lossless original ASCII "+path);
  files.push({path,content,identity:s.identity,compressed_identity:s.compressed_identity,chunks:rows.length,whole_zlib_EOF_and_checksum_checked:true});
  tChars+=offset;
 }
 need(tUsed===t.chunks&&tChars===t.chars,"complete terminal consumption "+t.prefix);
 used+=tUsed;totalChars+=tChars;
}
need(used===175&&files.length===69&&totalChars===1896540,"no omitted or extra stream/chunk/character");
need(input.jobs.total_count===1&&input.jobs.jobs.length===1,"whole job metadata census");
const job=input.jobs.jobs[0];
need(job.id===155250850243&&job.run_id===50328845936&&job.head_sha==="cbf60a2142ccf4df53cd70bb7b18c9e419b4ffa0"&&job.status==="completed"&&job.conclusion==="failure","original failed job retained");
need(job.steps.every(s=>s.status==="completed")&&job.steps.filter(s=>s.conclusion==="failure").length===1,"one original failed step");
need(job.steps.find(s=>s.number===10)?.conclusion==="failure"&&job.steps.filter(s=>s.number!==10).every(s=>s.conclusion==="success"),"only native compile/link step failed");
need(input.artifacts.total_count===1&&input.artifacts.artifacts.length===1,"complete artifact census");
const artifact=input.artifacts.artifacts[0],upload=one("CURRENT3424_NATIVE_ARTIFACT_IDENTITY");
need(artifact.id===17251502116&&artifact.expired===false&&artifact.size_in_bytes===84722306&&artifact.digest==="sha256:bcfb26d83595c4b4dc31286d0c6c4a6f4b920ba3eafcf3e031d53df1703c15bd","immutable original archive metadata");
need(artifact.workflow_run.id===job.run_id&&artifact.workflow_run.head_sha===job.head_sha,"artifact exact job/head");
need(upload.NATIVE_ARTIFACT_ID===String(artifact.id)&&"sha256:"+upload.NATIVE_ARTIFACT_DIGEST===artifact.digest&&upload.NATIVE_ARTIFACT_URL==="https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50328845936/artifacts/17251502116","whole original upload line matches official metadata");
return{schema:"heptatorch3424.actual-native-failure.complete-log-transport-review.v1",status:"PASS_COMPLETE_FAILED_RUN_EVIDENCE_TRANSPORT_ONLY",job:{id:job.id,run:job.run_id,head:job.head_sha,status:job.status,conclusion:job.conclusion},log:identity(input.logRaw),source:source.source,artifact,artifact_ZIP_downloaded:false,complete_original_files:files,complete_encoded_chunks:used,complete_encoded_characters:totalChars,all_original_file_bytes_recovered:true,checks,new_Python_executed_by_reader:false,new_HIA_executed_by_reader:false,new_native_executed_by_reader:false,runtime_qualified:false,full_PyTorch_rewrite_complete:false};
}