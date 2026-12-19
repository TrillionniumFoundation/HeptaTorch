async function receiveSaved6Native3445Actual(input,dep,persist){
"use strict";
const I=dep.identity,parse=dep.parse,utf8=dep.utf8,codec=dep.codec;
const identity=x=>typeof x==="string"?I.identity(x):{bytes:x.length,sha256:I.digest(x)};
const checks=[],ck=(x,m)=>{if(!x)throw Error("Saved6 actual receipt: "+m);checks.push({label:m,pass:true});};
const same=(a,b,m)=>ck(a&&b&&a.bytes===b.bytes&&a.sha256===b.sha256,m);
const pj=(raw,label)=>{const p=parse(raw);ck(p.stats.complete_parse&&p.stats.duplicate_keys_rejected,label+" strict complete JSON");return p.value;};
const run=pj(input.run_raw,"run"),jobs=pj(input.jobs_raw,"jobs"),artifacts=pj(input.artifacts_raw,"artifacts");
same(identity(input.log_raw),{bytes:3252578,sha256:"6f3457c473c023d18472cf83781062cd03ec4217be01390629c9221cba83ac29"},"complete immutable official job log");
ck(run.id===50448104649&&run.head_sha==="9032108337b80ec7e4123495d5a5622302b643a2"&&run.run_attempt===1&&run.workflow_id===460064251&&run.event==="push"&&run.path===".github/workflows/hia-saved6-prefix3445-native.yml"&&run.status==="completed"&&run.conclusion==="success","exact original official completed run");
ck(jobs.total_count===1&&jobs.jobs.length===1,"entire one-job official metadata");
const job=jobs.jobs[0];ck(job.id===155659763975&&job.run_id===run.id&&job.head_sha===run.head_sha&&job.run_attempt===1&&job.status==="completed"&&job.conclusion==="success","exact actual completed job");
const wf=pj(input.workflow_raw,"complete fixed workflow"),steps=wf.jobs.native.steps;
ck(steps.length===13&&job.steps.length===18,"complete workflow and official post-step population");
for(let i=0;i<steps.length;i++)ck(job.steps[i+1].number===i+2&&job.steps[i+1].name===steps[i].name&&job.steps[i+1].status==="completed"&&job.steps[i+1].conclusion==="success","whole actual source step "+i);
ck(job.steps[0].number===1&&job.steps[0].name==="Set up job"&&job.steps[0].conclusion==="success","actual setup");
for(let i=0;i<3;i++)ck(job.steps[14+i].number===26+i&&job.steps[14+i].name==="Post "+steps[2-i].name&&job.steps[14+i].conclusion==="success","actual exact checkout post-step "+i);
ck(job.steps[17].number===29&&job.steps[17].name==="Complete job"&&job.steps[17].conclusion==="success","actual complete job");
const artifact=artifacts.artifacts[0];
ck(artifacts.total_count===1&&artifacts.artifacts.length===1&&artifact.id===17295092950&&artifact.name==="hia-saved6-prefix3445-native-50448104649-1"&&artifact.size_in_bytes===183189712&&artifact.digest==="sha256:93f2aa7842645f2ef050b1f7c29a5626f08e9613b23d40b1f4d42153976a9741"&&artifact.expired===false&&artifact.workflow_run.id===run.id&&artifact.workflow_run.head_sha===run.head_sha,"entire exact original artifact metadata");
const reader=dep.makeChunkReader(identity,codec,parse,null),records=reader.records(input.log_raw);
const unique=status=>{const a=records.filter(r=>r.value.status===status);ck(a.length===1,"one complete "+status);return a[0].value;};
const parent=unique("COMPLETE_LEGACY3434_SOURCE_PROOF_EXPORT"),native=unique("COMPLETE_SAVED6_PREFIX3445_NATIVE_PROOF_EXPORT"),archive=unique("PASS_COMPLETE_MODE_PRESERVING_ATTEMPTED_EVIDENCE_ARCHIVE"),upload=unique("CURRENT3445_SAVED6_PREFIX_NATIVE_ARTIFACT_IDENTITY");
ck(records.length===286&&records.filter(r=>r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK").length===251,"whole actual parsed record and chunk census");
ck(parent.streams.length===21&&native.streams.length===69&&parent.complete_encoded_characters===555920&&native.complete_encoded_characters===2374824,"both exact complete source/native stream directories");
ck(parent.native_executed===false&&parent.Torch_executed===false&&parent.public_qualification==="HOLD"&&native.application_executed===false&&native.Torch_executed===false&&native.qualification==="HOLD","source/build/application outcome boundaries preserved");
same(archive.archive,{bytes:184386611,sha256:"ceb6a177ce2896c9dde0426276f0bc11e3f8fb9d67c0b1e6580705c33bda6d3d"},"actual original complete archive identity");
ck(archive.complete_files===3631&&archive.application_executed===false&&archive.qualification==="HOLD","whole original archive census and scope");
ck(upload.NATIVE_ARTIFACT_ID===String(artifact.id)&&upload.NATIVE_ARTIFACT_DIGEST===artifact.digest.slice(7)&&upload.NATIVE_ARTIFACT_URL==="https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50448104649/artifacts/17295092950","official artifact identity equals actual workflow output");
const format={chunkCharacters:16384,chunkMetadata:true,maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304};
const rawStreams={},streamProofs=[],persisted=[],used=new Set();let rawBytes=0,encoded=0,chunkCount=0;
for(const group of [{label:"parent3434",value:parent,prefix:"legacy3434-source/",role:"legacy3434-complete-source-proof"},{label:"native3445",value:native,prefix:"saved6_prefix3445-native/",role:"saved6_prefix3445-complete-native-proof"}]){
 let count=0;
 for(const row of group.value.streams){
  ck(Object.keys(row).sort().join("|")==="chunks|compressed_identity|encoded_characters|identity|path"&&typeof row.path==="string"&&row.path.length>0&&!row.path.startsWith("/")&&!row.path.includes("\\")&&!row.path.split("/").some(x=>!x||x==="."||x===".."),"complete canonical directory "+group.label+"/"+row.path);
  const member=group.prefix+row.path;ck(!used.has(member),"unique original stream "+member);used.add(member);
  ck(Number.isSafeInteger(row.identity.bytes)&&row.identity.bytes>=0&&row.identity.bytes<=1048576&&Number.isSafeInteger(row.chunks)&&row.chunks>0,"original whole stream bound "+member);
  const d=reader.decodeChunks(records,member,group.role,row.identity,format);
  same(d.proof.compressed_identity,row.compressed_identity,"whole compressed original "+member);
  ck(d.chunks.length===row.chunks&&d.chunks.reduce((s,x)=>s+x.value.encoded.length,0)===row.encoded_characters,"all exact original chunks "+member);
  const raw=utf8.decode(d.bytes);same(identity(raw),row.identity,"strict UTF8 whole original "+member);
  if(row.path.endsWith(".json"))pj(raw,"original "+member);
  const ordinal=streamProofs.length;
  const proof={ordinal,group:group.label,path:row.path,original_member:member,role:group.role,identity:row.identity,compressed_identity:row.compressed_identity,chunk_count:row.chunks,encoded_characters:row.encoded_characters,complete_chunk_proof:d.proof};
  if(persist){const saved=await persist({ordinal,member,group:group.label,path:row.path,raw,identity:row.identity});same(saved,row.identity,"entire immutable remote saved stream "+member);ck(saved.complete_remote_readback_equal===true&&typeof saved.blob==="string","remote full byte equality "+member);persisted.push(saved);}
  rawStreams[member]=raw;streamProofs.push(proof);count+=row.encoded_characters;encoded+=row.encoded_characters;rawBytes+=row.identity.bytes;chunkCount+=row.chunks;
 }
 ck(count===group.value.complete_encoded_characters&&count<=4194304,"whole unchanged per-producer encoded cap "+group.label);
}
const allChunks=records.filter(r=>r.value.status==="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK");
ck(allChunks.every(r=>used.has(r.value.original_member))&&used.size===90&&encoded===2930744&&encoded<=4194304&&chunkCount===251&&rawBytes===11769458,"all complete official chunks consumed without extras, omissions or cap increase");
const parentNames=["result.json","literal-composition.json","original-source-gates.json","complete-input-identities.json","candidate-custody.json","original65/manifest.json","packed62/manifest.json","packed62/partition.json","independent-source-check/build.json"];
for(const phase of ["compose","original65","packed62","independent-source-check"])for(const name of ["process.json","stdout.bin","stderr.bin"])parentNames.push("process-"+phase+"/"+name);
ck(JSON.stringify(parent.streams.map(x=>x.path))===JSON.stringify(parentNames),"entire original3434 source export directory in original order");
function originalNames(){
 const names=["run.json","admission/result.json","cold/result.json","custody/result.json"];
 for(const phase of ["source","toolchain","linker32","linker16","cold","custody"])for(const name of ["runner.json","runner.stdout","runner.stderr","controller-failure.txt"])names.push("processes/"+phase+"/"+name);
 for(const stage of ["toolchain","linker32","linker16"])names.push(stage+"/build.json");
 for(const side of ["a","b"])for(const name of ["build.json","complete-native-argument-derivation.json"])names.push("cold/"+side+"/native/"+name);
 for(const side of ["a","b"])names.push("cold/"+side+"/source/partition.json");
 for(const name of ["result.json","failure.json","literal-composition.json","original-source-gates.json","complete-input-identities.json","original65/manifest.json","packed62/manifest.json","packed62/partition.json","independent-source-check/build.json"])names.push("admission/complete-source/"+name);
 for(const phase of ["compose","original65","packed62","independent-source-check"])for(const name of ["process.json","stdout.bin","stderr.bin"])names.push("admission/complete-source/process-"+phase+"/"+name);
 for(const name of ["baseline-first-fit-result.json","affinity62/manifest.json","affinity62/partition.json","affinity-independent/build.json"])names.push("admission/"+name);
 for(const phase of ["affinity-partition","affinity-independent"])for(const name of ["runner.json","runner.stdout","runner.stderr"])names.push("admission/processes/"+phase+"/"+name);
 names.push("admission/int64-composition/source-admission.json");
 for(const name of ["runner.json","runner.stdout","runner.stderr"])names.push("admission/processes/int64-compose/"+name);
 return names;
}
const names=originalNames(),extra=names.filter(n=>n.startsWith("admission/")).map(n=>"admission/original3439/"+n.slice(10));
extra.push("admission/saved6-composition/source-admission.json","admission/complete-source/strict-source.json","admission/affinity63/manifest.json","admission/affinity63/partition.json");
for(const name of ["runner.json","runner.stdout","runner.stderr"])extra.push("admission/processes/saved6-compose/"+name);
names.push(...extra);ck(new Set(names).size===names.length,"complete original producer inline namespace");
const nativePaths=new Set(native.streams.map(x=>x.path)),expanded=[],files={},fileProofs=[],missing=[],nativePrefix="saved6_prefix3445-native/";
for(const name of names){
 const direct=rawStreams[nativePrefix+name],prefix="inline-proof-parts/"+name+".parts",indexName=prefix+"/index.json";
 if(direct!==undefined){ck(identity(direct).bytes<=1048576&&!nativePaths.has(indexName),"one direct original report representation "+name);files[name]=direct;expanded.push(name);fileProofs.push({path:name,identity:identity(direct),complete_parts:[{path:name,offset:0,identity:identity(direct)}],source:"direct-complete-stream"});continue;}
 if(!nativePaths.has(indexName)){missing.push(name);continue;}
 const index=pj(rawStreams[nativePrefix+indexName],"entire split index "+name),keys=Object.keys(index).sort().join("|");
 ck(keys==="encoding|join|maximum_part_bytes|original_member|original_single_payload_limit|parts|parts_count|schema|whole|whole_physical_file"&&index.schema==="heptatorch.complete-native-inline-report-parts.v1"&&index.original_member===name&&index.encoding==="utf-8"&&index.maximum_part_bytes===900000&&index.original_single_payload_limit===1048576&&index.join==="concatenate complete part bytes in ordinal order without separators"&&index.parts_count===index.parts.length&&index.parts_count>1,"complete unchanged split report contract "+name);
 const whole=index.whole,physical=index.whole_physical_file;
 ck(Number.isSafeInteger(whole.bytes)&&whole.bytes>1048576&&whole.bytes<=16777216&&physical.bytes===whole.bytes&&physical.sha256===whole.sha256&&physical.stat.st_size===whole.bytes,"original whole report/physical identity "+name);
 expanded.push(indexName);let result="",offset=0;const parts=[];
 for(let j=0;j<index.parts.length;j++){const row=index.parts[j],partName=prefix+"/part-"+String(j).padStart(3,"0")+".txt";
  ck(row.ordinal===j&&row.offset===offset&&row.path===partName&&Number.isSafeInteger(row.bytes)&&row.bytes>0&&row.bytes<=900000&&typeof rawStreams[nativePrefix+partName]==="string","complete ordered original part "+name+":"+j);
  const raw=rawStreams[nativePrefix+partName];same(identity(raw),row,"whole part identity "+name+":"+j);result+=raw;offset+=row.bytes;expanded.push(partName);parts.push({path:partName,offset:row.offset,identity:{bytes:row.bytes,sha256:row.sha256}});
 }
 ck(offset===whole.bytes,"all original report bytes once "+name);same(identity(result),whole,"whole reassembled original report "+name);pj(result,"complete reassembled report "+name);files[name]=result;fileProofs.push({path:name,identity:whole,complete_parts:parts,source:"complete-original-index",complete_index:index,original_physical_record:physical});
}
ck(JSON.stringify(expanded)===JSON.stringify(native.streams.map(x=>x.path)),"every emitted original stream exactly matches the unchanged producer member expansion");
for(const name of ["run.json","admission/result.json","cold/result.json","custody/result.json","toolchain/build.json","linker32/build.json","linker16/build.json","admission/original3439/result.json","admission/saved6-composition/source-admission.json","admission/complete-source/strict-source.json","admission/affinity63/manifest.json","admission/affinity63/partition.json"])ck(typeof files[name]==="string","complete essential original producer "+name);
for(const side of ["a","b"])for(const suffix of ["native/build.json","native/complete-native-argument-derivation.json","source/partition.json"])ck(typeof files["cold/"+side+"/"+suffix]==="string","complete original cold "+side+"/"+suffix);
const parents=Object.fromEntries(parentNames.map(n=>[n,rawStreams["legacy3434-source/"+n]]));
const report={schema:"heptatorch.saved6-prefix3445.actual-complete-native-report-transport.v1",status:"PASS_COMPLETE_ORIGINAL_SOURCE_AND_NATIVE_REPORT_BYTES_ONLY",run:run.id,job:job.id,head:run.head_sha,attempt:1,artifact,whole_log:identity(input.log_raw),checks:checks.length,complete_checks:checks,chunk_count:chunkCount,complete_stream_count:streamProofs.length,complete_stream_bytes:rawBytes,encoded_characters:encoded,complete_native_reports:Object.keys(files).length,complete_parent_source_reports:parentNames.length,complete_stream_proofs:streamProofs,complete_original_report_proofs:fileProofs,absent_producer_candidate_paths:missing,complete_original_export_summaries:{parent,native},original_archive_status:archive,complete_persisted_streams:persisted,original_ZIP_or_TAR_downloaded_here:false,actual_ELF_bytes_received:false,source_or_native_or_Torch_reexecuted:false,qualification:"HOLD_PENDING_SEPARATE_ACTUAL_REPORT_SEMANTIC_REVIEW"};
return {report,rawStreams,nativeReports:files,parentReports:parents};
}