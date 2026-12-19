async function receiveAdamSourcePreflightActual(input,U,codec,UTF8,parseJSON,saveFile,onProgress){
"use strict";
const checks=[];
function need(v,s){if(!v)throw Error("Adam source receipt: "+s);checks.push(s);}
function canon(v){if(v===null||typeof v!=="object")return JSON.stringify(v);if(Array.isArray(v))return "["+v.map(canon).join(",")+"]";return "{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canon(v[k])).join(",")+"}";}
const eq=(a,b)=>canon(a)===canon(b),id=x=>U.identity(x);
const pins={
run:{bytes:13768,sha256:"7e9f2f3a60d863bacd66e8ef9a54d6de464569d9b92cb022e77c24a1fcd0fb0c"},
jobs:{bytes:3462,sha256:"6f9b9d70381b99bd896f59c5fc3303b9c3f7ff4a5842e6543fe21bf093f95d45"},
artifacts:{bytes:799,sha256:"cb11dcf4358c838a7f3b65d6da7f43b65a4643df8141bae945f122d04a2da71a"},
log:{bytes:1796889,sha256:"2f4589a7cbb37a16c0baff1434709a6dfb1cd303eb903b951dd2411cdd2ec40d"},
manifest:{bytes:41198,sha256:"53cb5bdc9b98761d88db7b2f7358248618bc2eb169813e9ab1d49e0f305ec7be"},
controller:{bytes:27780,sha256:"a672708110de6a80fac8f4be7533338d778fff10f78445027772f1472c9b37e8"},
workflow:{bytes:22986,sha256:"f655fa384f2df9732ebfc7502cd1f558db0d62aa706f8e2e9a2cc021b5439348"}};
const js={};for(const[k,p]of Object.entries(pins)){need(typeof input[k]==="string"&&eq(id(input[k]),p),"whole fixed "+k);if(!["log","controller","workflow"].includes(k))js[k]=parseJSON(input[k]).value;}
const M=js.manifest,R=js.run,J=js.jobs,A=js.artifacts,head="2c5eaa3896d196dfab99487bf7d9fb116ec9c217",run=50467371758,job=155720445999;
need(R.id===run&&R.run_attempt===1&&R.head_sha===head&&R.event==="push"&&R.status==="completed"&&R.conclusion==="success"&&R.workflow_id===460194721&&R.path===".github/workflows/hia-main3777-adam-order-source-preflight.yml","exact terminal source-only run");
need(J.total_count===1&&J.jobs.length===1,"whole attempt job population");const jr=J.jobs[0];
need(jr.id===job&&jr.run_id===run&&jr.run_attempt===1&&jr.head_sha===head&&jr.name==="source_preflight"&&jr.status==="completed"&&jr.conclusion==="success","exact terminal job");
const steps=[[1,"Set up job"],[2,"Checkout exact Adam successor and all185 complete fixed source inputs"],[3,"Verify complete new controller and every original and successor source input"],[4,"Execute the unchanged original3777 two-parent source producer"],[5,"Run original four patch controls then compose and check every current source function"],[6,"Execute unchanged original independent63-unit builder with check-only"],[7,"Verify all complete current reports two-body inverses63 units and unchanged input custody"],[8,"Export all complete original and successor source reports and failures"],[9,"Preserve complete sources units reports and original failures"],[10,"Record complete source-preflight artifact identity"],[20,"Post Checkout exact Adam successor and all185 complete fixed source inputs"],[21,"Complete job"]];
need(jr.steps.length===steps.length,"entire actual step census");
for(let i=0;i<steps.length;i++){const s=jr.steps[i],e=steps[i];need(s.number===e[0]&&s.name===e[1]&&s.status==="completed"&&s.conclusion==="success","successful actual step "+s.number);}
need(A.total_count===1&&A.artifacts.length===1,"whole official artifact census");const ar=A.artifacts[0];
need(ar.id===17301178722&&ar.name==="main3777-adam-order-source-preflight-50467371758-1"&&ar.size_in_bytes===14197984&&ar.digest==="sha256:11bdda72f0ed636909d8007fabd7465d49b6e2745bc4e7ac89f9faa87aaf69dd"&&ar.expired===false&&ar.workflow_run.id===run&&ar.workflow_run.head_sha===head,"exact finalized archive metadata only");
const names=["input-custody-before.json","ancestor/composition.json","ancestor/composition.json.parts.json","ancestor/source-admission.json","ancestor/source-admission.json.parts.json","focused-patch.json","source/composition.json","source/composition.json.parts.json","source/source-admission.json","source/source-admission.json.parts.json","source/partition.json","source/partition.json.parts.json","source/manifest.json","source/facts.json","source/reference-composition.json","independent/build.json","independent/manifest.json","input-custody-after.json","result.json","workflow-context.json"];
need(names.every(x=>input.controller.includes('"'+x+'"')),"every selected name present in original full producer");
const limits={single_report_bytes:8388608,total_report_bytes:33554432,part_bytes:900000,chunk_characters:16384,total_encoded_characters:16777216};
need(eq(M.limits,limits),"all original five transport limits");
const docs=[],errors=[];for(const[i,line]of input.log.split(/\r?\n/).entries()){
const text=line.replace(/^\uFEFF?\d{4}-\d\d-\d\dT[0-9:.]+Z /,"");
if(/##\[error\]|^Traceback \(most recent call last\):|^AssertionError(?::|$)|^ValueError(?::|$)/.test(text))errors.push({line:i+1,text});
if(text.startsWith("{"))docs.push({line:i+1,value:parseJSON(text).value,raw:text});
}
need(errors.length===0,"no actual error marker in full successful log");
const invs=docs.filter(x=>x.value.schema==="heptatorch.main3777-adam-order.source-preflight.complete-export.v1"),ends=docs.filter(x=>x.value.status==="COMPLETE_MAIN3777_ADAM_ORDER_SOURCE_PREFLIGHT_EXPORT_EOF"),chunks=docs.filter(x=>x.value.schema==="heptatorch.main3777-adam-order.source-preflight.complete-chunk.v1");
need(invs.length===1&&ends.length===1,"one exact original export and EOF");
const inventory=invs[0].value,eof=ends[0].value;
need(eq(Object.keys(inventory).sort(),["files","limits","missing","native_executed","result_exists","schema","status","total_encoded_characters","total_report_bytes"].sort()),"entire inventory field set");
need(inventory.status==="COMPLETE_MAIN3777_ADAM_ORDER_SOURCE_PREFLIGHT_REPORT_EXPORT"&&inventory.result_exists===true&&inventory.native_executed===false,"original successful result and no native");
need(eq(inventory.limits,limits)&&eq(inventory.files.map(x=>x.path),names)&&eq(inventory.missing,["source/failure.json"]),"whole ordered original names and unchanged missing declaration");
need(inventory.total_report_bytes===10868211&&inventory.total_report_bytes<=limits.total_report_bytes&&inventory.total_encoded_characters===1703132&&inventory.total_encoded_characters<=limits.total_encoded_characters,"actual complete bounded totals");
need(eof.files===20&&eof.all_exported_bytes_unchanged===true&&invs[0].line<chunks[0].line&&chunks.at(-1).line<ends[0].line,"ordered full export EOF");
function sorted(v){if(Array.isArray(v))return v.map(sorted);if(v&&typeof v==="object"){const o={};for(const k of Object.keys(v).sort())o[k]=sorted(v[k]);return o;}return v;}
const inventoryRaw=JSON.stringify(sorted(inventory),null,2)+"\n";
need(eq(id(inventoryRaw),eof.manifest),"complete original manifest bytes recovered to EOF SHA");
const rawFiles=Object.create(null),saved=[],streams=[];let ci=0,totalRaw=0,totalEncoded=0;
const fields=["st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink"];
for(const[fi,file]of inventory.files.entries()){
need(eq(Object.keys(file).sort(),["path","identity","physical","parts"].sort()),"complete file fields "+file.path);
need(file.identity.bytes>0&&file.identity.bytes<=limits.single_report_bytes&&/^[0-9a-f]{64}$/.test(file.identity.sha256),"whole bounded report pin "+file.path);
need(eq(Object.keys(file.physical).sort(),fields.slice().sort())&&fields.every(k=>typeof file.physical[k]==="string"&&/^(?:0|[1-9][0-9]*)$/.test(file.physical[k])),"seven exact physical strings "+file.path);
need(file.physical.st_size===String(file.identity.bytes)&&file.physical.st_nlink==="1"&&(BigInt(file.physical.st_mode)&0xf000n)===0x8000n,"whole regular single-link physical report "+file.path);
const whole=new Uint8Array(file.identity.bytes);let offset=0;
need(file.parts.length===Math.ceil(file.identity.bytes/limits.part_bytes),"complete exact part population "+file.path);
for(let pi=0;pi<file.parts.length;pi++){
const p=file.parts[pi],label=file.path+" part "+pi;
need(eq(Object.keys(p).sort(),["index","start","end","identity","compressed_identity","encoded_characters","chunk_count"].sort()),"exact part schema "+label);
need(p.index===pi&&p.start===offset&&p.end===Math.min(offset+limits.part_bytes,file.identity.bytes)&&p.identity.bytes===p.end-p.start&&p.identity.bytes>0,"contiguous bounded original part "+label);
need(Number.isSafeInteger(p.encoded_characters)&&p.encoded_characters>0&&p.encoded_characters%4===0&&p.chunk_count===Math.ceil(p.encoded_characters/limits.chunk_characters),"complete encoded part extent "+label);
let encoded="",firstLine=null,lastLine=null;
for(let n=0;n<p.chunk_count;n++){
const row=chunks[ci++];need(!!row,"present chunk "+label+"/"+n);const c=row.value;
need(eq(Object.keys(c).sort(),["schema","path","part","index","count","encoding","data"].sort()),"all seven original chunk fields "+label+"/"+n);
need(c.path===file.path&&c.part===pi&&c.index===n&&c.count===p.chunk_count&&c.encoding==="base64-zlib","exact ordered chunk binding "+label+"/"+n);
need(typeof c.data==="string"&&c.data.length===Math.min(limits.chunk_characters,p.encoded_characters-encoded.length)&&/^[A-Za-z0-9+/]*={0,2}$/.test(c.data),"whole bounded encoded chunk "+label+"/"+n);
if(firstLine===null)firstLine=row.line;lastLine=row.line;encoded+=c.data;
}
need(encoded.length===p.encoded_characters,"whole encoded concat "+label);totalEncoded+=encoded.length;
const compressed=codec.decodeBase64(encoded);need(eq(id(compressed),p.compressed_identity),"whole compressed hash "+label);
const bytes=codec.inflateZlib(compressed,p.identity.bytes);need(eq(id(bytes),p.identity),"whole decoded hash "+label);
whole.set(bytes,offset);offset=p.end;
streams.push({path:file.path,part:pi,start:p.start,end:p.end,identity:p.identity,compressed_identity:p.compressed_identity,encoded_characters:p.encoded_characters,chunks:p.chunk_count,first_line:firstLine,last_line:lastLine,complete_zlib_EOF_and_Adler32_checked:true});
}
need(offset===file.identity.bytes&&eq(id(whole),file.identity),"complete original file SHA and EOF "+file.path);
const raw=UTF8.decode(whole);need(eq(id(UTF8.encode(raw)),file.identity),"lossless strict UTF8 "+file.path);
const parsed=parseJSON(raw);need(parsed.stats.complete_parse&&parsed.stats.exact_nonfinite_number_tokens===0,"complete duplicate-free finite JSON "+file.path);
rawFiles[file.path]=raw;totalRaw+=file.identity.bytes;let location=null;
if(saveFile){location=await saveFile(file.path,raw,file.identity);need(location&&eq({bytes:location.bytes,sha256:location.sha256},file.identity)&&/^[0-9a-f]{40}$/.test(location.blob),"whole durable report readback "+file.path);}
saved.push({path:file.path,identity:file.identity,physical:file.physical,parts:file.parts.length,parse:parsed.stats,location});
if(onProgress)await onProgress({files:fi+1,total_files:20,streams:streams.length,chunks:ci,bytes:totalRaw});
}
need(ci===chunks.length&&chunks.length===123&&streams.length===28&&totalRaw===inventory.total_report_bytes&&totalEncoded===inventory.total_encoded_characters,"complete20 consumed every original byte and chunk");
const report={schema:"heptatorch.main3777-adam-order.actual-source-transport.v1",status:"PASS_COMPLETE_ACTUAL_SOURCE_REPORT_TRANSPORT_ONLY",tuple:{run,job,head,attempt:1},complete_inputs:pins,complete_original_export_manifest:eof.manifest,files:saved,complete_streams:streams,original_missing:inventory.missing,actual_total_report_bytes:totalRaw,actual_total_encoded_characters:totalEncoded,actual_files:saved.length,actual_streams:streams.length,actual_chunks:chunks.length,all_original_limits:limits,complete_export_EOF:{line:ends[0].line,value:eof},observed_status_records:docs.filter(x=>x.value.schema===undefined&&x.value.status!==undefined).map(x=>({line:x.line,value:x.value})),official_artifact_metadata:ar,artifact_ZIP_received:false,source_semantic_admission:false,native_qualification:false,checks:checks.length,complete_checks:checks};
return{report,raw_files:rawFiles,complete_export_raw:inventoryRaw};
}