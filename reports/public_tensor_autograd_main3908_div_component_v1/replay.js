async function replayMain3908DivisionComponent(packet,readBlobRawString,onEvent){
"use strict";
const reads=[],checks=[],cache=new Map();
function need(v,label,slot){if(!v)throw Error(label);if(slot===undefined){checks.push({label,pass:true});}else{const reserved=checks[slot];if(!reserved||reserved.label!==label||reserved.pass!==false)throw Error("invalid reserved source check slot: "+label);checks[slot]={label,pass:true};}}
function event(value){if(onEvent){const result=onEvent(value);if(result!==undefined)throw Error("source capture callback must synchronously return undefined");}}
function capture(stage,raw){event({phase:"generated-before-comparison",stage,complete_raw:raw,identity:U.identity(raw)});}
need(packet.schema==="heptatorch.public.tensor-main3908.division-component-replay-input.v1","exact fixed replay schema");
need(packet.parent_publication==="abbf621eb5a8d0fa10e1902fbfc290340e93a879","real published Sub parent");
need(typeof readBlobRawString==="function"&&(onEvent===undefined||typeof onEvent==="function"),"read-only whole raw callback");
const U=new Function(packet.complete_identity_source)();
need(JSON.stringify(U.identity(packet.complete_identity_source))===JSON.stringify({bytes:packet.helpers.identity.bytes,sha256:packet.helpers.identity.sha256}),"complete identity implementation");
const [utfRaw,gitRaw]=await Promise.all([readBlobRawString(packet.helpers.utf8.blob_sha),readBlobRawString(packet.helpers.git.blob_sha)]);
need(typeof utfRaw==="string"&&typeof gitRaw==="string","full UTF8 and Git implementation text");
const T=new Function(utfRaw+";return createStrictUtf8;")()(),G=new Function("return ("+gitRaw+");")()(T);
function verify(raw,p,label,slots){need(typeof raw==="string",label+" raw text",slots&&slots[0]);const x=U.identity(raw);need(x.bytes===p.bytes&&x.sha256===p.sha256,label+" full bytes/SHA256",slots&&slots[1]);need(G.gitBlob(T.encode(raw))===p.blob_sha,label+" original Git blob identity",slots&&slots[2]);return raw;}
function seeded(label,p,raw){verify(raw,p,label);cache.set(p.blob_sha,Promise.resolve(raw));reads.push({label,...p,whole_readback:true});}
seeded("identity",packet.helpers.identity,packet.complete_identity_source);
seeded("utf8",packet.helpers.utf8,utfRaw);seeded("git",packet.helpers.git,gitRaw);
async function read(p,label){
 if(cache.has(p.blob_sha))return cache.get(p.blob_sha);
 const ordinal=reads.length;reads.push({label,...p,whole_readback:false});
 const slots=[" raw text"," full bytes/SHA256"," original Git blob identity"].map(suffix=>{const slot=checks.length;checks.push({label:label+suffix,pass:false});return slot;});
 const promise=(async()=>{const raw=verify(await readBlobRawString(p.blob_sha),p,label,slots);reads[ordinal]={label,...p,whole_readback:true};event({phase:"whole-source",label,bytes:p.bytes});return raw;})();cache.set(p.blob_sha,promise);return promise;
}
async function batch(entries){const all=await Promise.allSettled(entries.map(([label,p])=>read(p,label)));const out={};for(let i=0;i<all.length;i++){if(all[i].status!=="fulfilled")throw all[i].reason;out[entries[i][0]]=all[i].value;}return out;}
const code=await batch(Object.entries(packet.programs));
const inputs=await batch([["composition",packet.composition_input],["cutmap",packet.source_cut_inputs],...Object.entries(packet.parent).map(([k,v])=>["parent/"+k,v]),["additions",packet.new_cases]]);
const data=JSON.parse(inputs.composition);
need(data.parent_publication===packet.parent_publication,"composition parent is exactly published");
for(const k of ["API","profile","fixture","baseline"])need(data[k]===inputs["parent/"+k],"complete original beforeimage "+k);
need(data.additions===inputs.additions,"entire authored additions raw");
const author=new Function("return ("+code.case_author+");")(),serialize=new Function("return ("+code.serializer+");")();
need(serialize(author())+"\n"===inputs.additions,"fresh author and lossless signed-zero serializer reproduce full additions");
const compose=new Function("return ("+code.compose+");")();
const compositionRaw=JSON.stringify(compose(data,U),null,2)+"\n";
capture("composition",compositionRaw);
need(compositionRaw===await read(packet.expected.composition,"expected/composition"),"whole exact composition output");
const composed=JSON.parse(compositionRaw);
for(const [label,p]of Object.entries(packet.candidates))need(composed.complete_after[label]===await read(p,"candidate/"+label),"entire candidate text "+label);
const cmap=JSON.parse(inputs.cutmap);
need(cmap.parent_publication===packet.parent_publication,"cut map parent exact");
const cutBasis=await batch([["plan",cmap.plan],["ABI",cmap.ABI],["prior",cmap.prior]]);
const groups=[];
for(let start=0;start<cmap.groups.length;start+=4){
 const section=cmap.groups.slice(start,start+4),raws=await batch(section.map(g=>[g.pin.name,g.pin]));
 for(const g of section)groups.push({pin:g.pin,names:g.names,raw:raws[g.pin.name]});
}
const cutInput={parent_publication:cmap.parent_publication,...cutBasis,groups};
const cutBuilder=new Function("return ("+code.source_cut+");")(),cutRaw=JSON.stringify(cutBuilder(cutInput,U),null,2)+"\n";
capture("source_cut",cutRaw);
need(cutRaw===await read(packet.expected.source_cut,"expected/source-cut"),"whole exact source cut with all211 complete functions");
for(const g of groups){cache.delete(g.pin.blob_sha);g.raw=null;}
const fixtureReview=new Function("return ("+code.fixture_review+");")(),fixtureRaw=JSON.stringify(fixtureReview(inputs.additions,U),null,2)+"\n";
capture("fixture_review",fixtureRaw);
need(fixtureRaw===await read(packet.expected.fixture_review,"expected/fixture-review"),"whole exact finite fixture source review");
const review=new Function("return ("+code.component_review+");")(),reviewRaw=JSON.stringify(review(compositionRaw,cutRaw,fixtureRaw,U),null,2)+"\n";
capture("component_review",reviewRaw);
need(reviewRaw===await read(packet.expected.component_review,"expected/component-review"),"whole exact component source review");
const correction=JSON.parse(await read(packet.history.source_reader_correction,"history/source-reader-correction"));
const firstSource=await read(packet.history.first_source,"history/first-source"),firstFailure=JSON.parse(await read(packet.history.first_failure,"history/first-failure"));
need(correction.before===firstSource&&correction.after===code.source_cut&&firstFailure.source===firstSource,"whole original failed source and exact correction retained");
const edit=correction.edit;
need(correction.before.slice(edit.offset,edit.offset+edit.before.length)===edit.before&&correction.before.slice(0,edit.offset)+edit.after+correction.before.slice(edit.offset+edit.before.length)===correction.after,"complete correction forward");
need(correction.after.slice(0,edit.offset)+edit.before+correction.after.slice(edit.offset+edit.after.length)===correction.before&&correction.production_changed===false,"complete source-reader correction inverse, production unchanged");
const analysis=JSON.parse(await read(packet.source_analysis,"source-analysis"));
need(analysis.parent_publication===packet.parent_publication&&analysis.status==="SOURCE_ANALYSIS_ONLY","complete source analysis with actual parent");
const results={composition:JSON.parse(compositionRaw),source_cut:JSON.parse(cutRaw),fixture_review:JSON.parse(fixtureRaw),component_review:JSON.parse(reviewRaw)};
need(results.composition.complete_source_checks.length===69&&results.source_cut.complete_source_checks.length===2434&&results.fixture_review.complete_source_checks.length===848&&results.component_review.complete_source_checks.length===257,"complete bounded SOURCE check populations");
need(results.component_review.execution.consumer_integration_complete===false&&results.component_review.execution.native_executed===false&&results.component_review.execution.Torch_executed===false,"no actual qualification introduced");
need(reads.every(r=>r.whole_readback===true),"every read was complete");
const out={schema:"heptatorch.public.tensor-main3908.division-component-fresh-replay.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_ONLY",parent_publication:packet.parent_publication,complete_replayed_outputs:{composition:{...U.identity(compositionRaw),whole_byte_equal:true,checks:69},source_cut:{...U.identity(cutRaw),whole_byte_equal:true,checks:2434},fixture_review:{...U.identity(fixtureRaw),whole_byte_equal:true,checks:848},component_review:{...U.identity(reviewRaw),whole_byte_equal:true,checks:257}},complete_candidate_identities:results.component_review.complete_candidate_identities,complete_population:results.component_review.complete_population,complete_source_read_roster:reads,complete_replay_checks:checks,scope:{all_calls_read_only:true,Git_mutations:0,Python_execution:false,HIA_execution:false,Torch_execution:false,source_fixture_algebra_only:true,full_frontend_qualified:false,consumer_integration_complete:false}};
capture("fresh_replay_result",JSON.stringify(out,null,2)+"\n");event({phase:"complete",status:out.status,sources:reads.length});return out;
}
