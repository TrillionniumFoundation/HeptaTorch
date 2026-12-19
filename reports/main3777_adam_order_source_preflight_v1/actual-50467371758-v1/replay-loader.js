async function replayCompleteAdamSourcePreflightActual(packet,readBlobRawString,U,onProgress){
"use strict";
const checks=[],rawByBlob=new Map(),readRows=[];
const identityOnly=p=>({bytes:p.bytes,sha256:p.sha256});
const same=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
function need(ok,label){if(!ok)throw Error("Adam actual full replay: "+label);checks.push(label);}
need(packet&&packet.schema==="heptatorch.main3777-adam-order.actual-source-replay-input.v1","exact replay input schema");
need(typeof readBlobRawString==="function"&&U&&typeof U.identity==="function","raw-string reader and identity interface");
need(packet.tuple.run===50467371758&&packet.tuple.job===155720445999&&packet.tuple.head==="2c5eaa3896d196dfab99487bf7d9fb116ec9c217"&&packet.tuple.attempt===1,"fixed actual successful source-only tuple");
async function read(pin,role){
need(pin&&/^[0-9a-f]{40}$/.test(pin.blob)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[0-9a-f]{64}$/.test(pin.sha256),"complete immutable pin "+role);
let raw=rawByBlob.get(pin.blob);
if(raw===undefined){raw=await readBlobRawString(pin.blob);need(typeof raw==="string","whole raw UTF8 supplied "+role);rawByBlob.set(pin.blob,raw);}
need(same(U.identity(raw),pin),"whole raw bytes and SHA "+role);
readRows.push({role,blob:pin.blob,...identityOnly(pin)});
return raw;
}
const capsule=JSON.parse(await read(packet.dependencies.codec_capsule,"complete original codec capsule"));
need(same(U.identity(capsule.identity.source),capsule.identity.identity)&&same(U.identity(capsule.codec.source),capsule.codec.identity),"original full identity and codec inner pins");
const ownU=new Function(capsule.identity.source)();
need(typeof ownU.identity==="function"&&same(ownU.identity(capsule.codec.source),capsule.codec.identity),"original independent identity interface");
const codec=new Function(capsule.codec.source)();
const utf8Raw=await read(packet.dependencies.strict_utf8,"complete original strict UTF8");
const strictRaw=await read(packet.dependencies.strict_json,"complete original lossless strict JSON");
const UTF8=new Function(utf8Raw+"\nreturn createStrictUtf8();")();
const parseJSON=new Function(strictRaw)();
need(typeof codec.decodeBase64==="function"&&typeof codec.inflateZlib==="function"&&typeof UTF8.decode==="function"&&typeof UTF8.encode==="function"&&typeof parseJSON==="function","complete original decoder API");
const sources={};
need(packet.complete_source_inputs.length===21,"exact21 complete source inputs");
for(const p of packet.complete_source_inputs){need(typeof p.path==="string"&&!Object.hasOwn(sources,p.path),"unique source path "+p.path);sources[p.path]=await read(p,"source "+p.path);}
const official={};
need(Object.keys(packet.complete_official_inputs).sort().join(",")==="artifacts,jobs,log,run","exact complete official input set");
for(const[k,p]of Object.entries(packet.complete_official_inputs))official[k]=await read(p,"official "+k);
const receiverRaw=await read(packet.programs.receiver,"complete transport receiver");
const semanticRaw=await read(packet.programs.semantic_reviewer,"complete independent semantic reviewer");
const expectedTransport=await read(packet.expected.transport_report,"complete original transport result");
const expectedSemantic=await read(packet.expected.semantic_report,"complete original semantic result");
const expectedExport=await read(packet.expected.complete_export,"complete original export inventory");
const originalFiles=new Map();
need(packet.complete_original_reports.length===20,"exact20 complete original reports");
for(const p of packet.complete_original_reports){need(typeof p.path==="string"&&!originalFiles.has(p.path),"unique original report path "+p.path);originalFiles.set(p.path,p);}
const input={...official,
manifest:sources["tools/current_runtime/main3777_adam_order_source_v1/preflight-inputs.json"],
controller:sources["tools/current_runtime/main3777_adam_order_source_v1/preflight.py"],
workflow:sources[".github/workflows/hia-main3777-adam-order-source-preflight.yml"]};
if(onProgress)await onProgress({phase:"fixed-inputs-bound",sources:21,official:4,unique_blobs:rawByBlob.size});
const receive=new Function(receiverRaw+"\nreturn receiveAdamSourcePreflightActual;")();
const seen=[];
const restored=await receive(input,ownU,codec,UTF8,parseJSON,async(path,raw,expected)=>{
const p=originalFiles.get(path);need(!!p,"decoded file belongs to original20 "+path);
need(same(p,expected),"decoded declared whole identity equals preserved original "+path);
const preserved=await read(p,"preserved original "+path);
need(raw===preserved,"every original decoded character equals separately preserved file "+path);
seen.push(path);return{blob:p.blob,bytes:p.bytes,sha256:p.sha256};
},onProgress?async p=>{if(p.files%5===0)await onProgress({phase:"complete-original-report-replay",...p});}:undefined);
const transportRaw=JSON.stringify(restored.report,null,2)+"\n";
need(transportRaw===expectedTransport,"complete876 transport result byte equal");
need(restored.report.checks===876&&restored.report.actual_files===20&&restored.report.actual_streams===28&&restored.report.actual_chunks===123&&restored.report.actual_total_report_bytes===10868211,"actual entire transport census");
need(restored.complete_export_raw===expectedExport,"complete original inventory byte equal");
need(seen.length===20&&new Set(seen).size===20&&Object.keys(restored.raw_files).length===20,"all original reports compared exactly once");
if(onProgress)await onProgress({phase:"full-semantic-review-start",whole_reports:20,bytes:10868211});
const review=new Function(semanticRaw+"\nreturn reviewCompleteAdamActual;")();
const semantic=review({sources,reports:restored.raw_files,transport_report:transportRaw},ownU,parseJSON);
const resultRaw=JSON.stringify(semantic,null,2)+"\n";
need(semantic.status==="PASS_COMPLETE_ACTUAL_ADAM_ORDER_CPYTHON_SOURCE_PREFLIGHT_ONLY"&&semantic.checks===138620,"complete actual source-only semantic verdict");
need(resultRaw===expectedSemantic,"complete138620 semantic result byte equal");
need(semantic.native_executed_by_this_review===false&&semantic.Python_executed_by_this_review===false&&semantic.HIA_VM_executed===false&&semantic.Torch_executed===false&&semantic.actual_new_native_image===null,"replay does not create runtime evidence");
const receipt={schema:"heptatorch.main3777-adam-order.complete-actual-source-replay.v1",
status:"PASS_COMPLETE_FROZEN_ACTUAL_SOURCE_PREFLIGHT_REPLAY_ONLY",tuple:packet.tuple,
transport_report:ownU.identity(transportRaw),semantic_report:ownU.identity(resultRaw),
original_export:ownU.identity(restored.complete_export_raw),transport_checks:restored.report.checks,
semantic_checks:semantic.checks,whole_reports:20,whole_report_bytes:10868211,streams:28,chunks:123,
complete_original_reports:packet.complete_original_reports,complete_source_inputs:packet.complete_source_inputs,
complete_read_boundaries:readRows,unique_blobs_read:rawByBlob.size,
source:semantic.source,parent_source:semantic.parent_source,Owner_source:semantic.Owner_source,
original_missing:semantic.original_export_missing,actual_source_semantic_admission:semantic.source_semantic_admission,
actual_original_CPython_source_preflight:semantic.original_actual_CPython_source_preflight_executed,
transport_replays_of_frozen_input_this_invocation:1,semantic_replays_of_frozen_input_this_invocation:1,
new_CI_runs:0,new_native_children:0,new_Torch_processes:0,HIA_VM_executed:false,
archive_ZIP_received:false,runtime_qualification:false,numerical_qualification:false,
scope:"Complete frozen official metadata and log,20 original JSON reports and21 full static source inputs are re-read by immutable blob and compared without truncation. This replays only decoding and independent source-report review. It does not re-run the original CPython producer, download the archive, re-read82MB source inputs or12MB aggregate, or grant native or Adam numerical qualification.",
checks:checks.length,complete_checks:checks};
if(onProgress)await onProgress({phase:"complete",checks:checks.length,transport_checks:876,semantic_checks:138620});
return receipt;
}