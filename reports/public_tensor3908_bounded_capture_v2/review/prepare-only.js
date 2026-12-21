async function replayTensor188CaptureV2SourcePreparation(E){
"use strict";
const {U,G,prepareSource,input,expectedSources,readSource}=E,seen=[],allowed=new Map(expectedSources.map(p=>[p.blob_sha,p]));
const identity=s=>({blob_sha:G(s),...U.identity(s)}),same=(a,b)=>a.blob_sha===b.blob_sha&&a.bytes===b.bytes&&a.sha256===b.sha256;
const read=async(p,role)=>{if(!allowed.has(p.blob_sha)||!same(allowed.get(p.blob_sha),p))throw Error("fixed complete SOURCE closure only");const raw=await readSource(p,role);if(typeof raw!=="string"||!same(identity(raw),p))throw Error("complete SOURCE callback identity");seen.push({ordinal:seen.length,role,pin:identity(raw)});return raw;};
const prepare=new Function(prepareSource+";return prepareTensor188FiniteCoordinator;")(),v=await prepare(input,read);
const pending=await v.template(v.default_request,null);
if(v.source.actual_tools!==0||v.source.actual_payload_reads!==0||v.source.actual_GO_or_START_created!==false||pending.status!=="HOLD_REAL_PARENT_AND_BOTH_SOURCE_PUBLICATIONS"||v.capture_store.attemptCount()!==0)throw Error("fixed SOURCE-only pending result");
if(seen.length!==expectedSources.length||new Set(seen.map(x=>x.pin.blob_sha)).size!==expectedSources.length)throw Error("entire SOURCE callback set");
return{schema:"heptatorch.tensor188.capture-v2.source-prepare-algorithmic-result.v1",source:v.source,default_request:v.default_request,pending,capture_schema:v.capture_store.schema,capture_bounds:v.capture_store.bounds,capture_source_exact:same(identity(v.capture_store.implementationSource()),allowed.get(identity(v.capture_store.implementationSource()).blob_sha)),capture_attempts:v.capture_store.attemptCount(),complete_callback_reads:seen,actual_payload_reads:0,actual_member_invocations:0,GO_START_or_ref_mutations:0,remote_source_read_transport_reported_separately:true};
}
