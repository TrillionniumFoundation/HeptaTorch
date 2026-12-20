async function replayFinalTwoWindowSource(I,readBlob,capture){
"use strict";
if(!I||I.schema!=="heptatorch.main3908.fixed1071.windows14and15.replay-input.v1"||typeof readBlob!=="function"||typeof capture!=="function")throw Error("complete fixed input, whole source reader and capture required");
if(!Array.isArray(I.complete_sources)||I.complete_sources.length!==42)throw Error("exact 42 whole SOURCE and saved metadata inputs");
const rows=I.complete_sources,raws=new Array(rows.length),checks=[],reads=new Array(rows.length);
function need(v,m){if(!v)throw Error("W14/W15 fresh SOURCE: "+m);checks.push(m);}
for(let n=0;n<3;n++){raws[n]=await readBlob(rows[n].pin);if(typeof raws[n]!=="string")throw Error("complete bootstrap text");}
need(rows[0].label==="original_identity"&&rows[1].label==="original_utf8"&&rows[2].label==="git","fixed complete bootstrap order");
const U=new Function(raws[0])(),T=new Function("return ("+raws[1]+");")()(),G=new Function("return ("+raws[2]+");")()(T);
function verify(n){const r=rows[n],raw=raws[n];need(typeof raw==="string"&&U.identity(raw).bytes===r.pin.bytes&&U.identity(raw).sha256===r.pin.sha256&&G.gitBlob(T.encode(raw))===r.pin.blob_sha,"complete immutable source "+r.label);reads[n]={index:n,label:r.label,...r.pin};}
for(let n=0;n<3;n++)verify(n);
for(let base=3;base<rows.length;base+=4){const stop=Math.min(base+4,rows.length),jobs=[];for(let n=base;n<stop;n++)jobs.push((async()=>{raws[n]=await readBlob(rows[n].pin);})());const outcomes=await Promise.allSettled(jobs);for(let n=base;n<stop;n++){const result=outcomes[n-base];if(result.status!=="fulfilled")throw result.reason;verify(n);}}
const byLabel=new Map(),bySHA=new Map();for(let n=0;n<rows.length;n++){need(!byLabel.has(rows[n].label),"one fixed source label "+rows[n].label);byLabel.set(rows[n].label,raws[n]);const old=bySHA.get(rows[n].pin.blob_sha);need(old===undefined||old===raws[n],"repeated content identity "+rows[n].label);bySHA.set(rows[n].pin.blob_sha,raws[n]);}
const get=label=>{if(!byLabel.has(label))throw Error("missing fixed source "+label);return byLabel.get(label);};
const P=new Function(get("original_json"))();
const generator=new Function("return ("+get("generator")+");")();
const derived=generator(P(get("generator_input")).value,U,raw=>G.gitBlob(T.encode(raw)));
const derivedRaw=JSON.stringify(derived,null,2)+"\n";await capture("complete-generated-derivation-before-comparison",derivedRaw);
need(derivedRaw===get("derivation"),"entire 5-edit factory derivation exactly replayed");
need(derived.complete_after_source===get("factory"),"entire candidate equals generator output");
const factory=new Function("return ("+get("factory")+");")()(U,T,G,P);
const prep=await factory.prepare(P(get("source_input")).value,async p=>{const raw=bySHA.get(p.blob_sha);if(typeof raw!=="string"||U.identity(raw).bytes!==p.bytes||U.identity(raw).sha256!==p.sha256)throw Error("SOURCE allowlist missing full pin");return raw;});
const prepRaw=JSON.stringify(prep,null,2)+"\n";await capture("complete-preparation-before-comparison",prepRaw);
need(prepRaw===get("preparation"),"entire 510-check SOURCE preparation exactly replayed");
const material={complete_sources:rows.slice(0,39).map((r,n)=>({label:r.label,pin:r.pin,raw:raws[n]}))};
const review=new Function("return ("+get("reviewer")+");")();
const result=await review(material,U,T,G,P,capture),resultRaw=JSON.stringify(result,null,2)+"\n";
await capture("complete-interface-result-before-comparison",resultRaw);
need(resultRaw===get("expected_review"),"entire 547-check interface result exactly replayed");
const out={schema:"heptatorch.main3908.fixed1071.windows14and15.complete-source-replay.v1",status:"PASS_FULL_IMMUTABLE_SOURCE_REPLAY_ACTUAL_HOLD",checks:checks.length,complete_checks:checks,complete_read_roster:reads,whole_reads:reads.length,read_bytes:reads.reduce((a,r)=>a+r.bytes,0),complete_generated_derivation_identity:U.identity(derivedRaw),complete_preparation_identity:U.identity(prepRaw),complete_interface_review:result,all_full_expected_outputs_equal:true,old_W13_failure_unchanged:true,W13_actual_parent:null,W14_actual_parent:null,actual_logs:{"14":null,"15":null},original_loader_calls:0,Plan_admit_calls:0,codec_calls:0,actual_tools:0,actual_START:0,refs_written:false};
await capture("complete-fresh-output-before-comparison",JSON.stringify(out,null,2)+"\n");return out;
}