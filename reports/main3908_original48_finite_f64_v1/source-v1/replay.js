async function replayMain3908FiniteF64SourceReady(I,readBlobRawString){
"use strict";
if(!I||I.schema!=="heptatorch.main3908.finite-F64.whole-source-replay-input.v1"||typeof readBlobRawString!=="function")throw Error("fixed F64 source replay input");
const U=new Function(I.complete_bootstrap.identity.raw)(),T8=new Function(I.complete_bootstrap.utf8.raw+";return createStrictUtf8;")()(),G=new Function("return ("+I.complete_bootstrap.git.raw+");")()(T8),git=s=>G.gitBlob(T8.encode(s)),checks=[],reads=[],cache=new Map(),phases=[];
const need=(v,m)=>{checks.push(m);if(!v)throw Error("finite F64 source replay: "+m);},id=p=>({bytes:p.bytes,sha256:p.sha256}),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),pin=s=>({blob_sha:git(s),...U.identity(s)}),pretty=x=>JSON.stringify(x,null,2)+"\n",factory=(s,n)=>new Function(s+"\nreturn "+n+";")();
for(const[n,d]of Object.entries(I.complete_bootstrap))need(same(pin(d.raw),d.pin),"whole embedded bootstrap "+n);
async function read(p,label){need(p&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0&&/^[0-9a-f]{64}$/.test(p.sha256),"complete immutable source locator "+label);if(cache.has(p.blob_sha)){const s=cache.get(p.blob_sha);need(same(U.identity(s),id(p)),"cached whole source identity "+label);return s;}const s=await readBlobRawString(p,label);need(typeof s==="string"&&same(pin(s),{blob_sha:p.blob_sha,...id(p)}),"entire source raw read "+label);cache.set(p.blob_sha,s);reads.push({ordinal:reads.length,label,pin:p});return s;}
async function doc(p,label){return JSON.parse(await read(p,label));}
async function expected(p,value,label){const raw=pretty(value),old=await read(p,label);need(raw===old,"complete generated result byte equality "+label);return pin(raw);}
const prepDeriver=factory(await read(I.prepare.deriver,"preparation-deriver"),"deriveMain3908FiniteF64Preparation"),prepInput=await doc(I.prepare.derivation_input,"preparation-derivation-input");
const pd=prepDeriver(prepInput,U,git);phases.push({phase:"preparation-source-inverse",checks:pd.checks,result:await expected(I.prepare.derivation_expected,pd,"complete-preparation-derivation")});
const pm=await doc(I.prepare.input_map,"fixed-preparation-input-map"),pi={};
for(const[n,p]of Object.entries(pm.complete_inputs))pi[n]={pin:p,raw:await read(p,"metadata/"+n)};
pi.reference_receipt=pm.reference_receipt;pi.reference_receipt_publication=pm.reference_receipt_publication;
need(pi.reference_receipt===null&&pi.reference_receipt_publication===null,"reference829 actual receipt remains absent");
const P=factory(await read(pm.unchanged_json_types,"unchanged-JSON-types"),"createWide840JsonTypes")(U),T=factory(await read(pm.unchanged_public_trace,"unchanged-public-trace"),"createMain3908Original48PublicTrace")(U,P,"f64step16"),parseJSON=new Function(await read(pm.strict_metadata_parser,"unchanged-lossless-metadata"))();
const prepareRaw=await read(pm.complete_preparer,"complete-preparer");need(prepareRaw===pd.complete_after,"deriver/preparer whole source identity");
const plan=factory(prepareRaw,"prepareMain3908IncrementalF64Plan")(pi,U,parseJSON,git,T);
phases.push({phase:"complete-fixed-metadata-plan",checks:plan.source_checks,original_trace_fixture_checks:T.checks(),result:await expected(I.prepare.plan_expected,plan,"complete-F64-plan")});

const rm=await doc(I.runtime.input_map,"runtime-input-map"),ri={...rm,complete_inputs:{}};
for(const[n,p]of Object.entries(rm.complete_inputs))ri.complete_inputs[n]={pin:p,raw:await read(p,"runtime-parent/"+n)};
const runtime=factory(await read(I.runtime.deriver,"complete-runtime-deriver"),"deriveMain3908FiniteF64Runtime")(ri,U,git);
phases.push({phase:"complete-runtime-and-profile-inverse",checks:runtime.checks,result:await expected(I.runtime.expected,runtime,"complete-runtime-derivation")});
for(const[n,o]of Object.entries(runtime.complete_output_files)){const actual=await read(o.pin,"generated-production/"+n);need(actual===o.raw,"whole generated production "+n);}
const reviewMap=await doc(I.review.input_map,"focused-review-input-map"),reviewInput={schema:reviewMap.schema,complete_inputs:{}};
for(const[n,p]of Object.entries(reviewMap.complete_inputs))reviewInput.complete_inputs[n]={pin:p,raw:await read(p,"review-whole/"+n)};
const reviewer=factory(await read(I.review.program,"complete-focused-reviewer"),"reviewMain3908FiniteF64Sources"),review=await reviewer(reviewInput,U,git);
phases.push({phase:"focused-source-and-genuine-pending",checks:review.checks,result:await expected(I.review.expected,review,"complete-focused-source-review")});
need(review.actual_original_payload_reads===0&&review.actual_STARTs===0&&review.actual_F64_numeric_comparisons===0&&review.global_qualification==="HOLD","review cannot promote actual F64 qualification");
const pending=JSON.parse(reviewInput.complete_inputs.expected_pending.raw);
need(pending.status==="HOLD_MISSING_COMPLETE_REFERENCE829_RECEIPT"&&pending.actual_execution_requested===false,"whole pending output remains disabled");
cache.clear();
return{schema:"heptatorch.main3908.finite-F64.complete-source-replay.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY_ACTUAL_F64_HOLD",checks:checks.length,complete_checks:checks,complete_unique_read_roster:reads,complete_phase_results:phases,production_outputs:Object.fromEntries(Object.entries(runtime.complete_output_files).map(([n,o])=>[n,o.pin])),plan:pin(pretty(plan)),pending:I.pending,source_population:plan.expected_population,actual_original_payload_reads:0,actual_STARTs:0,actual_F64_numeric_comparisons:0,actual_native_source_and_image_bound:false,global_qualification:"HOLD",reference829_complete_receipt:null,reference829_publication:null,Root_GO:null};
}
