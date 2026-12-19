async function reviewAdam16DurableExecutorSource(input){
"use strict";
const U=new Function(input.complete_identity_source)();
const source=input.complete_executor,checks=[];
const need=(ok,name)=>{if(!ok)throw Error("Adam16 durable executor source: "+name);checks.push(name);};
need(typeof new Function("return ("+source+");")()==="function","complete async hosted executor parses");
const start=source.indexOf('const alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZ'),end=source.indexOf("\nasync function binaryArtifact",start);
need(start>=0&&end>start,"complete new base64 encoder source interval");
const encode=new Function(source.slice(start,end)+"\nreturn base64;")();
const codec=new Function("return ("+input.complete_codec+");")()();
const UTF8=new Function("return ("+input.complete_UTF8+");")()();
const vectors=[["",""],["f","Zg=="],["fo","Zm8="],["foo","Zm9v"],["foob","Zm9vYg=="],["fooba","Zm9vYmE="],["foobar","Zm9vYmFy"]];
for(const [text,want]of vectors){const bytes=UTF8.encode(text),got=encode(bytes);need(got===want,"exact base64 source vector "+text.length);need(U.digest(codec.decodeBase64(got))===U.digest(bytes),"exact original binary restored from text vector "+text.length);}
const all=Uint8Array.from({length:256},(_,i)=>i);need(U.digest(codec.decodeBase64(encode(all)))===U.digest(all),"all 256 binary values preserved by new representation encoder");
const textStart=source.indexOf("async function textArtifact("),textEnd=source.indexOf('\nconst alphabet=',textStart);
need(textStart>=0&&textEnd>textStart,"complete actual UTF8 splitter source interval");
const rawPieces=[];
const split=new Function("UTF8","need","pin","rawBlob","return (async()=>{"+source.slice(textStart,textEnd)+"\nreturn textArtifact;})();")(UTF8,need,U.identity,async(name,raw)=>{rawPieces.push({name,raw});return{name,blob_sha:"0".repeat(40),...U.identity(raw)};});
const splitter=await split,edge="a".repeat(899999)+"中🙂"+"z";
const emitted=await splitter("source-only-UTF8-boundary",edge);
need(emitted.complete_parts.length===2&&emitted.complete_parts[0].bytes===899999&&emitted.complete_parts[1].bytes===8,"actual UTF8 splitter retains whole multi-byte codepoints at original 900000-byte boundary");
need(rawPieces.map(v=>v.raw).join("")===edge&&emitted.whole.sha256===U.digest(edge),"source-only complete split text bytes and whole hash unchanged");
for(const phrase of ['reread===raw&&same(pin(reread),wanted)','whole_binary_readback_verified:true','complete_immutable_readback:true','complete_case_source_saved:true','original_application_qualification:"HOLD"','complete.case_reader_failures','no_new_Python_native_or_Torch_execution:true','actualInput.expected.run===50506952078','Number.isSafeInteger(actualInput.expected.job)','Number.isSafeInteger(actualInput.expected.workflow)'])need(source.includes(phrase),"explicit immutable receipt gate "+phrase);
return {schema:"heptatorch.adam16.actual50498695624.durable-host-source-review.v1",status:"PASS_FINITE_DURABLE_ADAPTER_SOURCE_ONLY",source:U.identity(source),check_count:checks.length,complete_checks:checks,encoding_vectors:vectors,utf8_control:{input:U.identity(edge),complete_parts:emitted.complete_parts.map(({blob_sha,...v})=>v),no_real_blob_written:true},old_generic_codec_controls_reexecuted:false,actual_archive_received:false,actual_process_executed:false,actual_F64_failure_cause:null};
}