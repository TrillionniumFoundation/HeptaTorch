async function replayActualInt64Recovery(readCompleteRaw,I){
"use strict";
const manifestRaw=await readCompleteRaw("fixed-inputs.json"),mid=I.identity(manifestRaw);
if(mid.bytes!==54658||mid.sha256!=="f402202be9002152209ae3bf6f90871bd0f919b09003fb0f7153e069aececac7")throw Error("entire fixed Int64 replay input manifest");
const manifest=JSON.parse(manifestRaw),raws={};
for(const row of manifest.complete_inputs){const raw=await readCompleteRaw(row.name,row),id=I.identity(raw);if(id.bytes!==row.bytes||id.sha256!==row.sha256)throw Error("whole immutable replay input "+row.name);raws[row.name]=raw;}
const parse=new Function(raws["primitives/strict-json.js"])(),codec=new Function(raws["primitives/codec.js"])(),utf8=new Function(raws["primitives/strict-utf8.js"]+"\nreturn createStrictUtf8();")(),makeChunkReader=new Function(raws["primitives/original-chunk-receiver.js"]+"\nreturn createShort32FailureReceiver;")();
const strict=raw=>{const x=parse(raw);if(!x.stats.complete_parse||!x.stats.duplicate_keys_rejected)throw Error("entire duplicate-free replay JSON");return x.value;},equal=(a,b,m)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error(m);};
equal(strict(manifestRaw),manifest,"strict entire fixed replay input manifest");
const li=strict(raws["complete-job.log.index.json"]);let log="",at=0,chars=0;
for(const part of li.parts){if(part.ordinal!==li.parts.indexOf(part)||part.offset!==at||part.offset_utf16!==chars)throw Error("original log contiguous part coordinates");const s=raws["logs/complete-job.log.part-"+String(part.ordinal).padStart(3,"0")],id=I.identity(s);if(id.bytes!==part.bytes||id.sha256!==part.sha256)throw Error("complete original log part");log+=s;at+=id.bytes;chars+=s.length;}
equal(I.identity(log),li.whole,"complete entire original job log SHA256 and byte count");
const receiveDerivative=new Function("return ("+raws["receiver-deriver.js"]+");")()(raws["original-receiver.js"],I);
equal(receiveDerivative,strict(raws["receiver-derivation.json"]),"every receive-source edit and both full inverses");if(receiveDerivative.complete_source!==raws["receiver.js"])throw Error("full current receiver source");
const nativeDerivative=new Function("return ("+raws["native-review-deriver.js"]+");")()(raws["original-native-review.js"],I);
equal(nativeDerivative,strict(raws["native-review-derivation.json"]),"every actual report reviewer edit and both full inverses");if(nativeDerivative.complete_source!==raws["native-review.js"])throw Error("full current native report review source");
const official={run_raw:raws["official/run.json"],jobs_raw:raws["official/jobs.json"],artifacts_raw:raws["official/artifacts.json"],log_raw:log};
const sourceInput={workflow_raw:raws["fixed-producer/recovery-workflow.json"],...official,complete_producer_sources:Object.fromEntries(manifest.producer_source_names.map(n=>[n,raws["fixed-producer/"+n]]))};
const source=new Function("return ("+raws["source-admission.js"]+");")()(sourceInput,I,parse,makeChunkReader,codec);
equal(source,strict(raws["source-admission.json"]),"complete actual published source-admission result");
const received=new Function("return ("+raws["receiver.js"]+");")()(official,{identity:I,codec,parse,utf8,makeChunkReader});
equal(received.report,strict(raws["actual-receipt.json"]),"entire actual original58 report receipt");
if(received.inventoryRaw!==raws["complete-export-inventory.json"])throw Error("entire actual original inventory bytes");
const custody=strict(raws["complete-original-custody.json"]);if(custody.complete_original_file_count!==58||custody.complete_original_part_count!==74||custody.complete_original_bytes!==17840860)throw Error("complete original saved custody counts");
let completeBytes=0,partCount=0;
for(const f of manifest.complete_original_files){const raw=received.rawFiles[f.path];if(typeof raw!=="string")throw Error("missing complete decoded original "+f.path);const bytes=I.utf8(raw);equal({bytes:bytes.length,sha256:I.digest(bytes)},f.identity,"complete original decoded identity "+f.path);let at=0;
const saved=custody.complete_original_files.find(x=>x.ordinal===f.ordinal);if(!saved||saved.path!==f.path||saved.parts.length!==f.parts.length)throw Error("stored file custody mapping");equal(saved.identity,f.identity,"whole file custody identity");
for(const part of f.parts){if(part.part!==f.parts.indexOf(part)||part.start!==at||part.end-part.start!==part.bytes)throw Error("saved original part coordinates");const s=await readCompleteRaw(part.name,part),id=I.identity(s);if(id.bytes!==part.bytes||id.sha256!==part.sha256||s!==utf8.decode(bytes.slice(part.start,part.end)))throw Error("complete original persisted byte range "+part.name);
const q=saved.parts[part.part];if(q.blob!==part.blob||q.start!==part.start||q.end!==part.end||q.bytes!==id.bytes||q.sha256!==id.sha256||q.complete_remote_readback_equal!==true)throw Error("complete original range custody binding");at=part.end;partCount++;}
if(at!==bytes.length)throw Error("every original stored file byte covered once");completeBytes+=bytes.length;}
if(Object.keys(received.rawFiles).length!==58||completeBytes!==17840860||partCount!==74)throw Error("complete original saved and decoded population");
const native=new Function("return ("+raws["native-review.js"]+");")()(received.rawFiles,I,parse);
equal(native,strict(raws["native-review.json"]),"entire actual Int64 cold/source/process report review");
return{schema:"heptatorch.retained-int64-3439.actual-complete-replay.v1",status:"PASS_COMPLETE_ORIGINAL_REPORT_BYTES_AND_ACTUAL_BUILD_REPORT_BINDINGS_ONLY",source_admission:source,transport:received.report,native_report_review:native,complete_original_files:received.rawFiles,complete_original_inventory:received.inventoryRaw,complete_saved_files_equal:true,complete_saved_parts:partCount,complete_saved_bytes:completeBytes,new_native_executed:false,new_Torch_executed:false,original_workflow_failure_preserved:true,actual_ELF_bytes_received_in_this_host:false,qualification:"HOLD"};
}