function createBoundNLLReferenceArtifactIO(host) {
"use strict";
const SCHEMA="heptatorch.nll252.reference-artifact.bound-no-cache-caller.v1";
const MODULE={"path":"continuation/nll252_reference_artifact_return_v1/hosted-readback-v1/root-no-cache-io-v1/create.js","blob_sha":"71a54c5cb04350df0ccb3e4ecdbd43bfc3d78a38","bytes":6381,"sha256":"bdee2e7b70995cd6971baeeaab1feb47bb8c90748b6a9e2149ad2a2b3497fa76"};
const TARGET={"repository":"TrillionniumFoundation/HeptaTorch","ref":"refs/heads/hia/continuation-20261215","head_sha":"1e19637e4eed8a9fa6dff5798b1527ae2f431678","run_id":51906495055,"job_id":160481662778,"run_attempt":1,"workflow_path":".github/workflows/hia-nll252-reference-artifact-return.yml","workflow_name":"Fixed original NLL252 reference artifact byte return","job_name":"return-fixed-reference-artifact","capture_prefix":"continuation/nll252_reference_artifact_return_v1/actual-return-run51906495055-job160481662778/capture/1e19637e4eed8a9fa6dff5798b1527ae2f431678/160481662778/"};
const SPEC={"run":51906495055,"job":160481662778,"head":"1e19637e4eed8a9fa6dff5798b1527ae2f431678","workflow_path":".github/workflows/hia-nll252-reference-artifact-return.yml","job_name":"return-fixed-reference-artifact","prefix":"continuation/nll252_reference_artifact_return_v1/actual-return-run51906495055-job160481662778/capture/1e19637e4eed8a9fa6dff5798b1527ae2f431678/160481662778/"};
const OUTPUT="continuation/nll252_reference_artifact_return_v1/actual-return-run51906495055-job160481662778/root-original-readback-v1/";
function need(ok,message){if(!ok)throw Error("bound-reference-artifact-IO: "+message);}
function object(v){return !!v&&typeof v==="object"&&!Array.isArray(v);}
function fields(v,keys,label){need(object(v)&&Object.keys(v).length===keys.length&&keys.every(k=>Object.hasOwn(v,k)),label);}
function path(p){return typeof p==="string"&&p!==""&&!p.startsWith("/")&&!p.includes("\\")&&!p.includes("\0")&&p.split("/").every(x=>x!==""&&x!=="."&&x!=="..");}
function pin(p){fields(p,["path","blob_sha","bytes","sha256"],"exact physical four-field pin");need(path(p.path)&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&p.bytes<=1048576,"physical pin identity and bound");return {path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function idSame(a,b){return ["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);}
function sync(result,label){need(!result||typeof result.then!=="function",label+" must be synchronous");}
need(host&&host.H&&typeof host.H.identity==="function"&&typeof host.H.utf8==="function"&&host.tools&&typeof host.tools.mcp__codex_apps__github_fetch_blob==="function"&&typeof host.tools.mcp__codex_apps__github_create_blob==="function","fixed identity and direct Git blob tools");
need(typeof host.load==="function"&&typeof host.store==="function"&&typeof host.notify==="function","explicit synchronous metadata journal and immediate notification");
const journalKeys=Object.freeze({capture:"NLLReferenceArtifact:51906495055:160481662778:capture-pin-journal",reader:"NLLReferenceArtifact:51906495055:160481662778:reader-pin-journal"});
function prior(channel){const v=host.load(journalKeys[channel]);need(v===undefined||Array.isArray(v),"journal is absent or a metadata array");return v===undefined?[]:v;}
function append(channel,event){
 const p=pin(event.pin),prefix=channel==="capture"?TARGET.capture_prefix:OUTPUT;
 need(p.path.startsWith(prefix),"pin inside exact target channel namespace");
 need(typeof event.kind==="string"&&event.kind.length>0&&event.kind.length<=200,"bounded pin kind");
 if(channel==="capture")fields(event,["kind","pin"],"capture notification shape");
 else fields(event,["schema","ordinal","kind","pin"],"reader notification shape");
 const previous=prior(channel);
 if(channel==="reader")need(event.schema==="heptatorch.nll252.reference-artifact.hosted-readback.v1.sealed-pin"&&Number.isSafeInteger(event.ordinal)&&event.ordinal===previous.length,"single reader ordinal without replay");
 const record={schema:SCHEMA+".pin-journal",channel,sequence:previous.length,run_id:TARGET.run_id,job_id:TARGET.job_id,head_sha:TARGET.head_sha,kind:event.kind,pin:p,reader_ordinal:channel==="reader"?event.ordinal:null};
 // No await separates load, append/store, and notify. Up to four capture
 // completions are serialized by this synchronous JavaScript section.
 // Store and notifications contain pin metadata only, never any body.
 sync(host.store(journalKeys[channel],previous.concat([record])),"journal store");
 sync(host.notify(record),"pin notification");
 return undefined;
}
const onCapturePin=event=>append("capture",event);
const onReaderPin=event=>append("reader",event);
const T=Object.freeze({
 fetch:args=>host.tools.mcp__codex_apps__github_fetch_blob(args),
 create:args=>host.tools.mcp__codex_apps__github_create_blob(args)
});
return (async()=>{
 const response=await T.fetch({repository_full_name:TARGET.repository,blob_sha:MODULE.blob_sha});
 need(response&&!response.isError&&typeof response.structuredContent?.content==="string","complete fixed no-cache IO module");
 const raw=response.structuredContent.content;
 need(idSame(host.H.identity(raw),MODULE),"complete no-cache IO module three identities");
 const factories=Function(raw+";return {createReferenceArtifactNoCacheIO,createReferenceArtifactMetadataOnlyCaptureStore};")();
 const readerIO=factories.createReferenceArtifactNoCacheIO(host.H,T,{write_prefixes:[TARGET.capture_prefix,OUTPUT]});
 const captureStore=factories.createReferenceArtifactMetadataOnlyCaptureStore(host.load,host.store);
 need(readerIO.evidence_cache_policy.raw_body_cache_bytes===0&&readerIO.evidence_cache_policy.functions_store_evidence_bodies===false,"reviewed zero global raw evidence cache");
 return Object.freeze({target:TARGET,spec:SPEC,module:MODULE,journal_keys:journalKeys,readerIO,captureIO:readerIO.forCapture(onCapturePin),captureStore,onCapturePin,onReaderPin,
  assertReaderJournalEmpty:()=>need(prior("reader").length===0,"reader pin journal already used; root must not replay"),
  stats:()=>readerIO.stats(),
  original_capture_not_called:true,external_persistent_once_remains_root_responsibility:true});
})();
}
