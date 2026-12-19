async function reviewNative3908Original85HostSource(input, programs, producer, official, readBlobRawString, U) {
"use strict";
let checks=0;const need=(v,m)=>{if(!v)throw Error("fixed85 source review: "+m);checks++;};
const parse=new Function(programs["strict-json.js"])();
const J=new Function(programs["exact-json.js"]+"\nreturn createNative3908HostJSON;")()();
for(const[name,p]of Object.entries(input.host_sources)){const raw=programs[name];need(typeof raw==="string","full host program "+name);const id=U.identity(raw);need(id.bytes===p.bytes&&id.sha256===p.sha256,"whole fixed host program pin "+name);}
const B=new Function(programs["bindings.js"]+"\nreturn createNative3908ReportBindings;")()(U,J,parse),admitted=B.prepare(input,producer,official);
const c=new Function(parse(programs["codec-capsule.json"]).value.codec.source)();
const sha=new Function(programs["streaming-sha256.js"]+"\nreturn createStreamingSHA256;")()();
const decoder=new Function(programs["strict12-receiver.js"]+"\nreturn createShort32FailureReceiver;")()(U.identity,c,parse,sha);
need(typeof decoder.decodeChunks==="function"&&typeof sha.create==="function","unchanged strict decoder and incremental whole identity API");
const scan=new Function(programs["log-census.js"]+"\nreturn scanNative3908WindowLog;")();
const receive=new Function(programs["receive-original85.js"]+"\nreturn receiveNative3908Original85;")();
need(typeof receive==="function"&&receive.length===11,"complete receiving entry explicit dependency ABI");
const executor=new Function(programs["execute-actual.js"]+"\nreturn executeNative3908Original85;")();
need(typeof executor==="function"&&executor.length===2,"actual executor ready/context ABI");
const exactFixture='{"st_mtime_ns":1797685553986579978,"st_ctime_ns":1797685553986580000,"ratio":0.100000000000000005,"exponent":1e400,"list":[-9007199254740993,1,true]}';
const parsed=parse(exactFixture),encoded=J.write(parsed.value);
need(encoded.includes("1797685553986579978")&&encoded.includes("1797685553986580000")&&encoded.includes("0.100000000000000005")&&encoded.includes("1e400")&&encoded.includes("-9007199254740993"),"all original integer and decimal lexemes retained without Number conversion");
need(J.equal(parse(encoded).value,parsed.value),"complete lossless numeric writer reparse");
need(!J.equal({st_nlink:1},{st_nlink:true})&&!J.equal({st_mtime_ns:{exact_integer:"1797685553986579978"}},{st_mtime_ns:{exact_integer:"1797685553986579979"}}),"typed link-count and one-nanosecond difference reject");
let rejected=false;try{J.write({bad:2**54});}catch{rejected=true;}need(rejected,"unsafe Number cannot silently enter output metadata");
const E=programs["execute-actual.js"],R=programs["receive-original85.js"],T=producer["transport.py"],P=producer["receive.py"];
need(E.indexOf('context.store(prefix+"PENDING_FILE",pending)')<E.indexOf("const parts=split(raw)"),"complete current raw capture occurs before its first IO");
need(E.indexOf('context.store(prefix+"COMPLETE_RESULT_RAW",raw)')<E.indexOf('state.receiver_calls=1;'),"complete result callback defined before sole receive call");
need(E.includes('const startPin=await freeze(')&&E.indexOf('const startPin=await freeze(')<E.indexOf('state.receiver_calls=1;'),"durable full-readback START precedes only receiver invocation");
need((E.match(/await receive\(/g)||[]).length===1&&!E.includes("context.mode=\"decode-and-persist\""),"one explicit actual call and no automatic decoding restart");
need(E.includes('context.mode==="persist-captured-only"')&&E.includes("readonly expected SHA, no repeat create")&&E.includes("automatic_retries:0"),"captured-only storage and unknown mutation scope");
need(R.includes("let bytes=new Uint8Array(row.complete_identity.bytes)")&&R.includes("row.complete_identity.bytes<=16777216")&&R.includes("if(row.admitted_original_report)UTF8.decode(got.bytes)"),"whole-file bounded byte assembly and metadata raw ranges remain unnormalized");
need(T.includes('MAX_STREAM = 1 << 20')&&T.includes('MAX_ENCODED = 4 << 20')&&T.includes('CHUNK = 16384')&&T.includes('RAW_PART = 900000'),"source-owned unmodified transport limits");
need(T.includes('original_encoded + metadata_encoded <= limits["maximum_encoded_characters"]')&&T.includes('metadata_encoded += sum(len(row["encoded"]) for row in inventory_streams)'),"original complete inventory inside whole-window budget");
need(P.includes('complete_original_physical')&&P.includes('extracted_physical_records_are_new_not_historical=True'),"original/current full physical records distinguished by producer");
const census=[];
for(const p of input.logs){
 const raw=await readBlobRawString(p.blob_sha);
 const q=scan(raw,p,U,parse).summary,id=U.identity(J.write(q)+"\n");
 need(id.bytes===p.source_log_census.bytes&&id.sha256===p.source_log_census.sha256,"full current source log census exactly replayed "+p.window);
 need(J.equal(q.complete_BOM_prefix_rows,p.expected_BOM_prefix_rows),"all actual optional BOM prefix rows "+p.window);
 census.push({window:p.window,original_log:{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256},complete_source_census:p.source_log_census,complete_log_lines:q.complete_lines,chunks:q.complete_chunk_records,streams:q.complete_stream_count,encoded:q.complete_encoded_characters,checks:q.checks,whole_inventory:q.complete_terminal.value.inventory});
}
need(census.reduce((n,x)=>n+x.chunks,0)===687&&census.reduce((n,x)=>n+x.streams,0)===210&&census.reduce((n,x)=>n+x.encoded,0)===8980016,"full fixed actual chunk/stream/encoded census");
return{schema:"heptatorch.main3908.original85-host.source-review.v1",status:"PASS_COMPLETE_FIXED_ORIGINAL85_HOST_SOURCE_AND_LOG_RECORDS_ONLY",source_admission:admitted.proof,finite_source_and_exact_JSON_checks:checks,complete_actual_log_census:census,total_log_record_checks:census.reduce((n,x)=>n+x.checks,0),actual_decoder_calls:0,START_created:false,original_report_payloads_inflated:false,original_ZIP_TAR_received_by_host:false,new_native_or_Torch_execution:false,native_qualification:"HOLD"};
}