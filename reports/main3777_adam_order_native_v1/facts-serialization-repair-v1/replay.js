async function replayAdam16FactsRepair(packet,readBlobRawString) {
"use strict";
if(packet.schema!=="heptatorch.adam16.facts-repair-complete-replay-input.v1")throw Error("exact replay packet");
const identityRaw=await readBlobRawString(packet.dependencies.identity.blob_sha);
const U=new Function(identityRaw)();
const loaded={},readback=[];
async function get(name){const p=packet.dependencies[name],raw=name==="identity"?identityRaw:await readBlobRawString(p.blob_sha);const actual=U.identity(raw);if(actual.bytes!==p.bytes||actual.sha256!==p.sha256)throw Error("whole dependency "+name);loaded[name]=raw;readback.push({dependency:name,blob_sha:p.blob_sha,...actual});return raw;}
await get("identity");
for(const name of Object.keys(packet.dependencies).filter(n=>n!=="identity").sort())await get(name);
const parse=new Function(loaded.lossless_json)(),utf8=new Function(loaded.strict_utf8+"\nreturn createStrictUtf8;")()(),codec=new Function(loaded.codec)(),stream=new Function(loaded.stream_sha+"\nreturn createStreamingSHA256;")()();
const identity=v=>typeof v==="string"?U.identity(v):({bytes:v.length,sha256:U.digest(v)});
const T=new Function(loaded.transport+"\nreturn createShort32FailureReceiver;")()(identity,codec,parse,stream);
const receive=new Function("return ("+loaded.receive+");")();
const received=receive({log:loaded.log,log_identity:{bytes:packet.dependencies.log.bytes,sha256:packet.dependencies.log.sha256}},U,T,utf8,parse);
const fileRoster=JSON.parse(loaded.received_file_roster),byPath=new Map(fileRoster.map(r=>[r.path,r]));
if(received.files.length!==fileRoster.length)throw Error("complete actual file roster");
for(const f of received.files){const p=byPath.get(f.path);if(!p||f.identity.bytes!==p.bytes||f.identity.sha256!==p.sha256)throw Error("original report whole byte identity "+f.path);}
const capsule=JSON.parse(loaded.patch_capsule);
const diagnose=new Function("return ("+loaded.diagnostic+");")();
const result=diagnose({patch_capsule:capsule,facts_raw:loaded.facts,plan_raw:loaded.plan,producer_raw:loaded.producer,builder_raw:loaded.builder,actual_files:received.files,original_head:packet.original_head},U,parse);
const actualRaw=JSON.stringify(result,null,2)+"\n";if(actualRaw!==loaded.expected_diagnosis)throw Error("entire actual diagnosis byte equality");
const officialRun=parse(loaded.run).value,jobs=parse(loaded.jobs).value,artifacts=parse(loaded.artifacts).value,registry=parse(received.files.find(x=>x.path==="run.json").raw).value;
let officialChecks=0;function need(x,m){officialChecks++;if(!x)throw Error(m);}
need(officialRun.id===50473945585&&officialRun.run_attempt===1&&officialRun.head_sha===packet.original_head&&officialRun.status==="completed"&&officialRun.conclusion==="failure","fixed original terminal failed run");
need(jobs.total_count===1&&jobs.jobs.length===1,"full original job population");
const job=jobs.jobs[0];need(job.id===155741029198&&job.run_id===officialRun.id&&job.head_sha===packet.original_head&&job.status==="completed"&&job.conclusion==="failure","fixed completed failed original job");
const steps=new Map(job.steps.map(x=>[x.number,x]));need(steps.get(5).conclusion==="failure","actual source phase fails at step5");
for(let n=6;n<=12;n++)need(steps.get(n).conclusion==="skipped","no native/compiler/application execution step"+n);
for(const n of[13,14,16,18])need(steps.get(n).conclusion==="success","original custody/archive/upload/finalization step"+n);
need(artifacts.total_count===1&&artifacts.artifacts.length===1,"whole original artifact metadata population");
const a=artifacts.artifacts[0];need(a.id===17306059793&&a.size_in_bytes===27243034&&a.digest==="sha256:3e3add56c9f34cfff7e4197c438317babc7563685cf992f07a4bcabaeae8f7b6"&&a.workflow_run.id===officialRun.id&&a.workflow_run.head_sha===packet.original_head,"official original artifact fixed; ZIP bytes not received");
need(registry.context.GITHUB_SHA===packet.original_head&&registry.context.GITHUB_RUN_ID==="50473945585"&&registry.context.GITHUB_RUN_ATTEMPT==="1"&&registry.context.GITHUB_JOB===job.name,"actual exported registry and official tuple");
need(registry.status==="INCOMPLETE_OR_FAILED"&&registry.runtime_qualified===false&&registry.application_executed===false&&registry.Torch_executed===false,"original failed run not upgraded");
const metadata={run:{blob_sha:packet.dependencies.run.blob_sha,...U.identity(loaded.run)},jobs:{blob_sha:packet.dependencies.jobs.blob_sha,...U.identity(loaded.jobs)},artifacts:{blob_sha:packet.dependencies.artifacts.blob_sha,...U.identity(loaded.artifacts)},whole_log:{blob_sha:packet.dependencies.log.blob_sha,...U.identity(loaded.log)}};
return {schema:"heptatorch.adam16.facts-repair-entire-replay.v1",status:"PASS_COMPLETE_ACTUAL_FAILURE_TRANSPORT_AND_SOURCE_REPAIR_REPLAY",transport_checks:received.checks,diagnostic_checks:result.checks,official_checks:officialChecks,complete_readbacks:readback,complete_official_sources:metadata,complete_original_reports:fileRoster,original_report_count:received.files.length,original_report_bytes:received.whole_selected_bytes,original_export_index:U.identity(received.complete_plan_raw),complete_actual_diagnosis:result,complete_diagnosis_byte_identity:U.identity(actualRaw),complete_production_roster:capsule.production_roster,old_failure_preserved:true,new_Python_or_HIA_or_native_execution:false,ZIP_bytes_received:false,qualification:"HOLD_PENDING_ACTUAL_REPAIRED_RUN"};
}