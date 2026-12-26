async function verifyReferenceArtifactNoCacheIOSynthetic(H, source) {
"use strict";
const exported=Function(source+";return {createReferenceArtifactNoCacheIO,createReferenceArtifactMetadataOnlyCaptureStore};")();
const events=[],backend=new Map(),assertions=[],cases=[];
let corrupt=false,wrongCreate=false;
function check(name,ok){assertions.push({name,pass:!!ok});if(!ok)throw Error("synthetic-no-cache-IO: "+name);}
async function rejected(action){try{await action();return false;}catch{return true;}}
const T={create:async a=>{events.push("create");const id=H.identity(a.content);backend.set(id.blob_sha,a.content);return {structuredContent:{sha:wrongCreate?"0".repeat(40):id.blob_sha}};},
fetch:async a=>{events.push("get");return {structuredContent:{content:corrupt?"synthetic corruption":backend.get(a.blob_sha)}};}};
const scope="continuation/nll252_reference_artifact_return_v1/hosted-readback-v1/root-no-cache-io-v1/SYNTHETIC/";
const io=exported.createReferenceArtifactNoCacheIO(H,T,{write_prefixes:[scope]});
const text="synthetic UTF8 🙂\n",p=await io.put(scope+"text.txt",text);
check("CREATE does not preempt caller journal with GET",events.join(",")==="create");
check("whole returned pin identity",p.sha256===H.identity(text).sha256&&p.bytes===H.utf8(text).length);
check("first complete GET",await io.read(p)===text);
check("second independent complete GET",await io.read(p)===text);
check("read never serves cached body",events.join(",")==="create,get,get");
check("declared zero raw-body cache",io.evidence_cache_policy.raw_body_cache_bytes===0&&io.evidence_cache_policy.functions_store_evidence_bodies===false);
cases.push("uncached UTF8 roundtrip");
const empty=await io.put(scope+"empty.txt","");
check("real empty original accepted",empty.bytes===0&&(await io.read(empty))==="");
cases.push("real empty original");
corrupt=true;check("changed returned body rejected by full identities",await rejected(()=>io.read(p)));corrupt=false;
cases.push("corrupt full response");
let n=events.length;check("write outside exact scope refused",await rejected(()=>io.put("continuation/outside/no.txt","x")));check("no CREATE on scope rejection",events.length===n);
cases.push("write scope");
n=events.length;check("unregistered large aggregate refused",await rejected(()=>io.read({...p,bytes:1048577})));check("no GET on unrelated aggregate",events.length===n);
cases.push("large source admission");
const capture=io.forCapture(async row=>{check("journal has immutable pin metadata",row.pin.path.startsWith(scope)&&row.pin.sha256.length===64);events.push("seal");});
n=events.length;const cp=await capture.put(scope+"capture.txt","capture original\n");
check("capture exact CREATE journal GET order",events.slice(n).join(",")==="create,seal,get");
check("capture final immutable identity",cp.sha256===H.identity("capture original\n").sha256);
cases.push("journal before readback");
const failed=io.forCapture(async()=>{events.push("seal-failed");throw Error("synthetic journal failure");});
n=events.length;check("journal failure propagated",await rejected(()=>failed.put(scope+"failed.txt","failed journal original\n")));
check("journal failure stops before GET",events.slice(n).join(",")==="create,seal-failed");
cases.push("journal failure");
const metadata=new Map(),store=exported.createReferenceArtifactMetadataOnlyCaptureStore(k=>metadata.get(k),(k,v)=>metadata.set(k,v));
metadata.set("R309:JobTerminalRaw:synthetic","must not be read");
check("blocked existing raw-body load omitted",store.load("R309:JobTerminalRaw:synthetic")===undefined);
store.store("R309:JobCaptureResponse:synthetic",{content:"raw must not enter global store"});
store.store("R309:JobTerminalRaw:synthetic","raw must not enter global store");
check("tool body excluded from store",metadata.get("R309:JobCaptureResponse:synthetic").raw_body_cache_omitted===true);
check("terminal body excluded from store",metadata.get("R309:JobTerminalRaw:synthetic").raw_body_cache_omitted===true);
store.store("R309:JobLogGETStops",["synthetic-closed"]);check("once-budget metadata preserved",store.load("R309:JobLogGETStops")[0]==="synthetic-closed");
cases.push("metadata-only capture store");
wrongCreate=true;n=events.length;check("wrong CREATE Git identity rejected",await rejected(()=>io.put(scope+"wrong.txt","wrong SHA")));wrongCreate=false;check("wrong CREATE has no followup GET",events.slice(n).join(",")==="create");
cases.push("wrong CREATE identity");
n=events.length;check("incomplete source pin rejected",await rejected(()=>io.read({blob_sha:p.blob_sha})));check("incomplete source pin performs no GET",events.length===n);
cases.push("complete source pin admission");
return {schema:"heptatorch.reference-artifact.no-cache-IO.synthetic-checks.v1",status:"PASS_TEN_NEW_SYNTHETIC_IO_FIXTURES_ONLY",cases,case_count:cases.length,assertions,assertion_count:assertions.length,
source: H.identity(source),synthetic_backend_events:events,declared_IO_stats:io.stats(),
real_Git_blob_or_network_calls:0,original_log_GETs:0,artifact_GETs:0,reader_or_consumer_calls:0,source_wheel_read:false,actual_qualification:false};
}
