async function replayMain3908SubComponentPeer(inputRaw,inputPin,readWhole,U,G){
"use strict";
const roster=[],checks=[];
const need=(ok,label)=>{checks.push({ordinal:checks.length,label,pass:!!ok});if(!ok)throw Error(label);};
function verify(raw,p,label){need(typeof raw==="string","complete source text "+label);const id=U.identity(raw);need(id.bytes===p.bytes&&id.sha256===p.sha256&&G(raw,U)===p.blob_sha,"whole immutable source identity "+label);return raw;}
async function one(p,label){const raw=verify(await readWhole(p),p,label);roster.push({ordinal:roster.length,label,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});return raw;}
verify(inputRaw,inputPin,"replay-input");const input=JSON.parse(inputRaw);
need(input.schema==="heptatorch.main3908.subtraction-independent-peer-replay-input.v1"&&input.source_only===true&&input.actual_payload_reads===0&&input.actual_log_reads===0&&input.native_execution===false&&input.Torch_execution===false&&input.refs_written===false,"source-only immutable replay scope");
const coreRaw=await one(input.core_input,"complete-core-input"),core=JSON.parse(coreRaw);
need(core.sources.length===53&&core.parent_publication==="083f40522eb8d0913e22e1f9e035ec594739596e","exact published parent and53 source inputs");
need(input.additional_whole_original_sources.length===2&&input.additional_whole_original_sources[0].alias==="abs-inputmap"&&input.additional_whole_original_sources[1].alias==="original-observer","two original observer census sources");
const sourcePins=core.sources.concat(input.additional_whole_original_sources),raws={},seen=new Set();
need(sourcePins.length===input.expected.source_objects&&sourcePins.length===55,"complete55 source objects");
for(let start=0;start<sourcePins.length;start+=4){
 const batch=sourcePins.slice(start,start+4);
 for(const p of batch){need(!seen.has(p.alias),"unique source alias "+p.alias);seen.add(p.alias);}
 const got=await Promise.allSettled(batch.map(p=>readWhole(p)));
 for(let n=0;n<got.length;n++){const p=batch[n],r=got[n];if(r.status!=="fulfilled")throw Error("source-only read rejected "+p.alias+": "+String(r.reason));raws[p.alias]=verify(r.value,p,p.alias);roster.push({ordinal:roster.length,label:p.alias,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});}
}
const identityRaw=await one(input.identity_factory,"identity-factory"),gitRaw=await one(input.git_factory,"git-factory");
const localU=new Function(identityRaw)(),localG=new Function("return ("+gitRaw+");")();
need(localU.identity(inputRaw).sha256===inputPin.sha256&&localG(inputRaw,localU)===inputPin.blob_sha,"frozen whole identity helpers agree");
const sourceProgram=await one(input.source_reviewer,"source-reviewer"),fixtureProgram=await one(input.fixture_reviewer,"fixture-reviewer");
const expectedSource=await one(input.expected_complete_source_result,"expected-source-result"),expectedFixture=await one(input.expected_complete_fixture_result,"expected-fixture-result"),expectedCombined=await one(input.expected_complete_combined_result,"expected-combined-result");
const coreRaws={};for(const p of core.sources)coreRaws[p.alias]=raws[p.alias];
const source=new Function("return ("+sourceProgram+");")()(core,coreRaws,localU,localG),fixture=new Function("return ("+fixtureProgram+");")()(raws,localU);
const sourceRaw=JSON.stringify(source,null,2)+"\n",fixtureRaw=JSON.stringify(fixture,null,2)+"\n";
need(source.status==="PASS_INDEPENDENT_SUB_COMPONENT_SOURCE_ONLY"&&source.checks===2773,"complete independent source route review passes2773");
need(fixture.status==="PASS_INDEPENDENT_EIGHT_SUB_SOURCE_FIXTURES_ONLY"&&fixture.checks===1010,"complete independent fixture review passes1010");
need(sourceRaw===expectedSource,"entire independent source result byte-equal");
need(fixtureRaw===expectedFixture,"entire independent fixture result byte-equal");
const combined={schema:"heptatorch.main3908.subtraction-independent-component-peer.v1",status:"PASS_INDEPENDENT_COMPLETE_SUB_COMPONENT_SOURCE_REVIEW",parent_publication:"083f40522eb8d0913e22e1f9e035ec594739596e",component_ready:core.sources.find(p=>p.alias==="ready"),checks:source.checks+fixture.checks,complete_source_review:source,complete_fixture_review:fixture,scope:{source_review_only:true,actual_Python_executed:false,actual_HIA_native_executed:false,actual_Torch_executed:false,original_payload_reads:0,actual_job_log_reads:0,refs_written:false,production_mutated:false,full_frontend_qualified:false,integration_review_pending:true},conclusion:"No confirmed component source blocker. The original public2/op2 tracked-kind2 route, canonical91 lifetime, all72 existing methods and original48/baseline8 cases are preserved; all8 new finite dyadic source expectations and31 negative-zero lexemes agree. Actual execution and final consumer integration remain separate gates."};
const combinedRaw=JSON.stringify(combined,null,2)+"\n";
need(combined.checks===input.expected.total_checks&&combined.checks===3783,"complete combined check population");
need(combinedRaw===expectedCombined,"entire combined result byte-equal");
return{schema:"heptatorch.main3908.subtraction-independent-peer-fresh-replay.v1",status:"PASS_COMPLETE_FRESH_SOURCE_REPLAY_ONLY",checks:checks.length,complete_checks:checks,complete_read_roster:roster,read_count:roster.length,read_bytes:roster.reduce((s,p)=>s+p.bytes,0),complete_result:combined,complete_result_identity:localU.identity(combinedRaw),complete_result_git_blob:localG(combinedRaw,localU),source_only:true,actual_payload_reads:0,actual_log_reads:0,Python_HIA_Torch_execution:false,refs_written:false};
}