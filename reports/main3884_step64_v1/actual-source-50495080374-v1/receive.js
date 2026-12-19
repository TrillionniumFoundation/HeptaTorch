async function receiveMain3884ActualSource(input,U,persist,onFile){
"use strict";
const PINS={
runRaw:{bytes:13770,sha256:"73b9eab1c5d4bc61f1df2d36135903ceaa02a5d2c822fa876f4f1b7874a0d934"},
jobsRaw:{bytes:3008,sha256:"fc33bcee7170a5e35fb5c462c181154ebaa810d98aa17322a5d316e8edada975"},
artifactsRaw:{bytes:793,sha256:"821aa2e571f5b680d161ed248a03736211e9a1f7f7228725602fa4be2f0d7582"},
logRaw:{bytes:786588,sha256:"986b0341cc5e46ba73784bb4d9e5c0a584802c8651d07977382dbd05bc09537c"},
producerRaw:{bytes:18469,sha256:"dcdd2aaca6d7564aca843b4a8bece62c09c19b8200a59612717d336cb5aac02b"},
pinsRaw:{bytes:25375,sha256:"20bb0ef1e90a7a1ac5bfc27dc02fcbcc8e008c0f785903d47e74d8b73f10b4aa"},
workflowRaw:{bytes:15395,sha256:"f7db34f35e3d0707e0c1dac397daf4ae4201d1acff05c1beb3db702181ffb3f1"},
codecRaw:{bytes:11642,sha256:"88197775b17eb7910bb0636e9810b1ba33ae2a25f0d9f5fa5d77494b5c19761f"},
jsonRaw:{bytes:2852,sha256:"92b2851d6a877f5e55fd29c3b85531446cebe5f1f46e0d0dc649788be73f7212"},
unitRosterRaw:{bytes:23664,sha256:"0937d6dd2d0bd94b907578cc59324451db0ee165c839244812ce542c66145d8c"},
frozenManifestRaw:{bytes:12095,sha256:"36e3f4009fe32bd143659fe680f5692b86ce16f980024f005f7f51ae01631380"}
};
const checks=[],need=(ok,label)=>{checks.push({check:label,passed:!!ok});if(!ok)throw Error("Main3884 actual source: "+label);};
function canonical(v){if(v===null||typeof v!=="object")return JSON.stringify(v);if(Array.isArray(v))return"["+v.map(canonical).join(",")+"]";return"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}";}
const eq=(a,b,label)=>need(canonical(a)===canonical(b),label),id=b=>({bytes:b.length,sha256:U.digest(b)});
eq(Object.keys(input).sort(),Object.keys(PINS).sort(),"all fixed complete raw inputs");
for(const[k,p]of Object.entries(PINS)){need(typeof input[k]==="string","whole raw input "+k);eq(U.identity(input[k]),p,"whole fixed input "+k);}
need(typeof persist==="function"&&typeof onFile==="function","complete-byte preservation callbacks");
const parse=new Function(input.jsonRaw)(),document=raw=>{const x=parse(raw);need(x.stats.complete_parse&&x.stats.duplicate_keys_rejected&&x.stats.all_unsafe_numeric_lexemes_preserved,"complete lossless JSON");return x.value;};
const codec=new Function(JSON.parse(input.codecRaw).codec.source)(),run=document(input.runRaw),jobs=document(input.jobsRaw),artifacts=document(input.artifactsRaw),wf=document(input.workflowRaw),pins=document(input.pinsRaw),roster=document(input.unitRosterRaw);
const HEAD="6c9506951a174155f13de471ee8fb4a9abf98000",RUN=50495080374,JOB=155805965089,WF=".github/workflows/hia-main3884-step64-source-preflight.yml";
need(run.id===RUN&&run.run_attempt===1&&run.head_sha===HEAD&&run.workflow_id===460410161&&run.path===WF&&run.event==="push"&&run.status==="completed"&&run.conclusion==="success"&&run.repository.full_name==="TrillionniumFoundation/HeptaTorch"&&run.head_repository.full_name===run.repository.full_name,"complete original source producing run");
need(jobs.total_count===1&&jobs.jobs.length===1,"whole official one-job population");
const job=jobs.jobs[0],steps=wf.jobs.source_preflight.steps;
need(job.id===JOB&&job.run_id===RUN&&job.head_sha===HEAD&&job.run_attempt===1&&job.name==="source_preflight"&&job.status==="completed"&&job.conclusion==="success"&&steps.length===7&&job.steps.length===10,"complete actual source job");
eq(job.steps.map(s=>s.name),["Set up job",...steps.map(s=>s.name),"Post "+steps[0].name,"Complete job"],"all exact original source steps");
need(job.steps.every(s=>s.status==="completed"&&s.conclusion==="success"),"all original source steps successful");
eq(job.steps.map(s=>s.number),[1,2,3,4,5,6,7,8,16,17],"all exact original step ordinals");
need(artifacts.total_count===1&&artifacts.artifacts.length===1,"whole source artifact list");
const artifact=artifacts.artifacts[0];
need(artifact.id===17312837758&&artifact.name==="step-word3884-source-preflight-50495080374-1"&&artifact.size_in_bytes===13966774&&artifact.digest==="sha256:2815747f4e3e40b676aa4de19d0519e158dedd28b37da3fa71ee597f99a20eab"&&artifact.expired===false&&artifact.workflow_run.id===RUN&&artifact.workflow_run.head_sha===HEAD,"whole original source artifact identity only");
const records=[];for(const[index,line]of input.logRaw.split("\n").entries()){const m=/^\uFEFF?(\d{4}-\d\d-\d\dT[\d:.]+Z) (\{.*\})$/.exec(line);if(m)records.push({line:index+1,timestamp:m[1],raw:m[2],value:document(m[2])});}
function one(status){const found=records.filter(r=>r.value.status===status);need(found.length===1,"one complete actual "+status);return found[0];}
const er=one("COMPLETE_MAIN3884_SOURCE_PREFLIGHT_REPORT_EXPORT"),e=er.value,eof=one("COMPLETE_MAIN3884_SOURCE_PREFLIGHT_EXPORT_EOF"),finalized=one("COMPLETE_MAIN3884_SOURCE_PREFLIGHT_ARTIFACT");
need(finalized.value.RECEIVED_ARTIFACT_ID===String(artifact.id)&&"sha256:"+finalized.value.RECEIVED_ARTIFACT_DIGEST===artifact.digest,"actual final artifact equals complete official identity");
const expectedPaths=["input-custody-before.json","prepared/source/composition.json","prepared/source/source-admission.json","prepared/source/source-admission.json.parts/index.json","prepared/partition/manifest.json","prepared/partition/partition.json","prepared/independent-check-only/build.json","prepared/independent-check-only/manifest.json","prepared/report.json","prepared/report.json.parts/index.json","input-custody-after.json","result.json","workflow-context.json"];
need(e.schema==="heptatorch.main3884.source-preflight.complete-export.v1"&&e.result_exists===true&&e.native_executed===false&&eof.value.all_exported_bytes_unchanged===true&&eof.value.files===13,"whole original export status and EOF");
eq(e.files.map(f=>f.path),expectedPaths,"all thirteen exact original report paths");
eq(e.missing,["prepared/failure.json"],"original success-path failure report absent");
eq(e.limits,pins.limits,"all original export limits");
eq(e.limits,{chunk_characters:16384,part_bytes:900000,single_report_bytes:8388608,total_encoded_characters:16777216,total_report_bytes:33554432},"unchanged original report and stream budgets");
const manifestRaw=JSON.stringify(e,null,2)+"\n";eq(U.identity(manifestRaw),eof.value.manifest,"exact producer manifest bytes reconstructed and matched to original whole identity");
const chunks=records.filter(r=>r.value.schema==="heptatorch.main3884.source-preflight.complete-chunk.v1");
need(chunks.length===55,"complete original55 chunks");
const anyChunks=records.filter(r=>Object.hasOwn(r.value,"data")||r.value.schema==="heptatorch.main3884.source-preflight.complete-chunk.v1");
need(anyChunks.length===chunks.length,"no malformed or undeclared chunk discarded");
let expectedChunks=0,expectedBytes=0,encodedBytes=0,streamCount=0;const owned=[];
for(const f of e.files){
 need(Number.isSafeInteger(f.identity.bytes)&&f.identity.bytes>0&&f.identity.bytes<=e.limits.single_report_bytes&&/^[0-9a-f]{64}$/.test(f.identity.sha256),"complete bounded original report");
 const fields=["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"];eq(Object.keys(f.physical).sort(),fields.sort(),"all original physical fields");
 need(fields.every(k=>typeof f.physical[k]==="string"&&/^(?:0|[1-9][0-9]*)$/.test(f.physical[k]))&&BigInt(f.physical.st_size)===BigInt(f.identity.bytes)&&BigInt(f.physical.st_ino)>0n&&BigInt(f.physical.st_nlink)===1n&&(BigInt(f.physical.st_mode)&61440n)===32768n,"whole exact original physical row");
 need(f.parts.length===Math.ceil(f.identity.bytes/900000),"all complete original part intervals");
 let at=0;const bytes=new Uint8Array(f.identity.bytes),parts=[];
 for(const[i,p]of f.parts.entries()){
  need(p.index===i&&p.start===at&&p.end-p.start===p.identity.bytes&&p.identity.bytes===Math.min(900000,f.identity.bytes-at)&&p.chunk_count===Math.ceil(p.encoded_characters/16384)&&p.encoded_characters===4*Math.ceil(p.compressed_identity.bytes/3),"whole exact part geometry and compressed extent");
  const group=chunks.filter(r=>r.value.path===f.path&&r.value.part===i);need(group.length===p.chunk_count,"complete original chunk population");
  let encoded="";for(const[j,g]of group.entries()){const v=g.value;need(v.index===j&&v.count===group.length&&v.encoding==="base64-zlib"&&typeof v.data==="string"&&v.data.length===Math.min(16384,p.encoded_characters-j*16384),"exact original ordered whole chunk");encoded+=v.data;owned.push(g.line);}
  need(encoded.length===p.encoded_characters,"complete original encoded extent");
  const compressed=codec.decodeBase64(encoded);eq(id(compressed),p.compressed_identity,"whole original compressed stream");
  const decoded=codec.inflateZlib(compressed,p.identity.bytes);eq(id(decoded),p.identity,"whole original inflated part");bytes.set(decoded,p.start);
  const raw=codec.ascii(decoded);eq(U.identity(raw),p.identity,"entire exact original ASCII report part");
  const row=await persist(f.path,i,raw,p.identity,f.parts.length);need(row&&/^[0-9a-f]{40}$/.test(row.blob||row.blob_sha)&&row.bytes===p.identity.bytes&&row.sha256===p.identity.sha256,"whole original part durable readback");
  parts.push({index:i,start:p.start,end:p.end,identity:p.identity,storage:row,compressed_identity:p.compressed_identity,complete_original_chunk_lines:group.map(g=>g.line)});
  at=p.end;expectedChunks+=p.chunk_count;encodedBytes+=encoded.length;streamCount++;
 }
 need(at===f.identity.bytes,"complete original report EOF");eq(id(bytes),f.identity,"complete original report entire hash");
 const raw=codec.ascii(bytes);const parsed=document(raw);await onFile({path:f.path,raw,value:parsed,identity:f.identity,complete_parts:parts,complete_original_physical:f.physical});
 expectedBytes+=bytes.length;
}
need(new Set(owned).size===chunks.length&&chunks.every(g=>owned.includes(g.line)),"all actual chunks consumed exactly once");
need(expectedChunks===55&&streamCount===16&&expectedBytes===3503615&&expectedBytes===e.total_report_bytes&&expectedBytes<=e.limits.total_report_bytes&&encodedBytes===724360&&encodedBytes===e.total_encoded_characters&&encodedBytes<=e.limits.total_encoded_characters,"complete exact original report totals");
return {schema:"heptatorch.main3884.actual-source.complete-transport.v1",status:"PASS_COMPLETE_13_ORIGINAL_SOURCE_REPORT_BYTES",complete_input_pins:PINS,complete_official_run:run,complete_official_jobs:jobs,complete_official_artifacts:artifacts,complete_original_export:e,complete_original_export_log_line:er.line,complete_export_EOF:eof,complete_final_artifact:finalized,complete_report_bytes:expectedBytes,complete_streams:streamCount,complete_chunks:expectedChunks,complete_checks:checks,check_count:checks.length,original_failure_missing_preserved:true,full_artifact_ZIP_received:false,source_semantic_replay_pending:true,native_executed:false,Torch_executed:false,runtime_qualification:false};
}
return receiveMain3884ActualSource;
