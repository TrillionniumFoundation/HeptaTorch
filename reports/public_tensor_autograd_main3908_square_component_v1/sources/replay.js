async function replayMain3908SquareComponent(packet,readBlobRawString,onEvent){
"use strict";
const checks=[],reads=[],cache=new Map(),captures=[];
function need(v,label,slot){if(!v)throw Error(label);if(slot===undefined)checks.push({label,pass:true});else{if(!checks[slot]||checks[slot].label!==label||checks[slot].pass!==false)throw Error("reserved check slot");checks[slot]={label,pass:true};}}
function event(x){if(onEvent){const ret=onEvent(x);if(ret!==undefined)throw Error("capture callback must return undefined synchronously");}}
need(packet.schema==="heptatorch.public.tensor-main3908.square-component-replay-input.v1","exact square replay schema");
need(packet.logical_Div_ready==="b14fc408073ca56b5da9b80cf6c91045bae62d80"&&packet.Div_publication===null,"exact unpublished logical Div candidate parent");
need(typeof readBlobRawString==="function"&&(onEvent===undefined||typeof onEvent==="function"),"read-only source interface");
const U=new Function(packet.complete_identity_source)();
need(JSON.stringify(U.identity(packet.complete_identity_source))===JSON.stringify({bytes:packet.helpers.identity.bytes,sha256:packet.helpers.identity.sha256}),"whole identity helper");
const boot=await Promise.allSettled([packet.helpers.utf8,packet.helpers.git].map(p=>readBlobRawString(p.blob_sha)));
for(const r of boot)if(r.status!=="fulfilled")throw r.reason;
const T=new Function("return ("+boot[0].value+");")()(),G=new Function("return ("+boot[1].value+");")()(T);
function verify(raw,p,label,slots){
 need(typeof raw==="string",label+" whole text",slots?.[0]);
 const x=U.identity(raw);need(x.bytes===p.bytes&&x.sha256===p.sha256,label+" whole bytes SHA",slots?.[1]);
 need(G.gitBlob(T.encode(raw))===p.blob_sha,label+" whole Git",slots?.[2]);return raw;
}
function seed(label,p,raw){verify(raw,p,label);cache.set(p.blob_sha,Promise.resolve(raw));reads.push({label,...p,whole_readback:true});}
seed("identity",packet.helpers.identity,packet.complete_identity_source);seed("utf8",packet.helpers.utf8,boot[0].value);seed("git",packet.helpers.git,boot[1].value);
async function read(p,label){
 if(cache.has(p.blob_sha))return cache.get(p.blob_sha);
 const ordinal=reads.length;reads.push({label,...p,whole_readback:false});
 const slots=[" whole text"," whole bytes SHA"," whole Git"].map(s=>{const n=checks.length;checks.push({label:label+s,pass:false});return n;});
 const promise=(async()=>{const raw=verify(await readBlobRawString(p.blob_sha),p,label,slots);reads[ordinal]={label,...p,whole_readback:true};event({phase:"whole-source-read",label,identity:p});return raw;})();
 cache.set(p.blob_sha,promise);return promise;
}
async function batch(entries){const out=Object.fromEntries(entries.map(([k])=>[k,null]));const results=await Promise.allSettled(entries.map(([k,p])=>read(p,k)));for(let i=0;i<results.length;i++){if(results[i].status!=="fulfilled")throw results[i].reason;out[entries[i][0]]=results[i].value;}return out;}
function capture(stage,raw){const row={phase:"generated-before-comparison",stage,identity:{blob_sha:G.gitBlob(T.encode(raw)),...U.identity(raw)},complete_raw:raw};event(row);captures.push({stage,identity:row.identity,complete_raw_captured_before_comparison:true});}
async function whole(manifestPin,label){
 const raw=await read(manifestPin,label+"/manifest"),m=JSON.parse(raw);
 need(m.schema==="heptatorch.public.tensor-main3908.square-component.ordered-UTF8-parts.v1"&&m.separator===""&&m.whole_aggregate_created===false,label+" explicit uncreated whole storage");
 need(m.part_maximum_bytes===800000&&m.complete_parts.length===2,label+" exact two bounded parts");
 let offset=0;for(let i=0;i<m.complete_parts.length;i++){const p=m.complete_parts[i];need(p.ordinal===i&&p.start===offset&&p.end===p.start+p.bytes&&p.bytes>0&&p.bytes<=800000,label+" consecutive complete part "+i);offset=p.end;}
 need(offset===m.whole.bytes,label+" whole byte extent");
 const rows=await batch(m.complete_parts.map((p,i)=>[label+"/part-"+i,p])),joined=m.complete_parts.map((p,i)=>rows[label+"/part-"+i]).join("");
 verify(joined,m.whole,label+"/reconstructed-whole");return joined;
}
const code=await batch(Object.entries(packet.programs)),raws=await batch([["composition-input",packet.composition_input],["source-selection",packet.source_selection],["additions",packet.additions],["baseline",packet.baseline],...Object.entries(packet.parent).map(([k,p])=>["parent/"+k,p]),...Object.entries(packet.candidates).map(([k,p])=>["candidate/"+k,p])]);
const compInput=JSON.parse(raws["composition-input"]);
for(const k of Object.keys(packet.parent))need(compInput[k]===raws["parent/"+k],"complete composition beforeimage "+k);
need(compInput.baseline===raws.baseline&&compInput.additions===raws.additions,"whole baseline and additions joined");
const expectedComp=await whole(packet.expected.composition,"composition"),expectedCut=await whole(packet.expected.source_cut,"source-cut"),expectedReview=await read(packet.expected.review,"component-review/expected");
const makeAdd=new Function("return ("+code.fixture_author+");")(),pretty=new Function("return ("+code.pretty+");")();
const madeAdd=pretty(makeAdd());capture("fixture-additions",madeAdd);need(madeAdd===raws.additions,"complete fixture author result");
const comp=new Function("return ("+code.composer+");")()(compInput,U),compRaw=JSON.stringify(comp)+"\n";capture("composition",compRaw);need(compRaw===expectedComp,"complete forward and reverse composition result");
for(const k of Object.keys(packet.candidates))need(comp.complete_after[k]===raws["candidate/"+k],"complete fixed candidate "+k);
const selection=JSON.parse(raws["source-selection"]),src=await batch([["plan",selection.plan],["ABI",selection.current_ABI],["Div_cut",selection.Div_cut],["Owner",selection.Owner]]);
const modules=Object.fromEntries(selection.module_pins.map(p=>[p.name,null]));
for(let i=0;i<selection.module_pins.length;i+=6){const rows=selection.module_pins.slice(i,i+6),got=await batch(rows.map(p=>["module/"+p.name,p]));for(const p of rows)modules[p.name]=got["module/"+p.name];}
const cutInput={selection:raws["source-selection"],plan:src.plan,ABI:src.ABI,Div_cut:src.Div_cut,Owner:src.Owner,modules};
const cut=new Function("return ("+code.source_cut+");")()(cutInput,U,T,G),cutRaw=JSON.stringify(cut)+"\n";capture("source-cut",cutRaw);need(cutRaw===expectedCut,"complete original source-cut result");
const reviewInput={composition:compRaw,source_cut:cutRaw,additions:raws.additions,baseline:raws.baseline};
const review=new Function("return ("+code.reviewer+");")()(reviewInput,U),reviewRaw=JSON.stringify(review)+"\n";capture("review",reviewRaw);need(reviewRaw===expectedReview,"complete finite and preservation reviewer result");
need(reads.every(r=>r.whole_readback===true)&&checks.every(r=>r.pass===true),"every reserved read and check filled");
return{
schema:"heptatorch.public.tensor-main3908.square-component-fresh-replay.v1",status:"PASS_SOURCE_REPLAY_ONLY",
logical_Div_ready:packet.logical_Div_ready,Div_publication:null,
complete_read_roster:reads,unique_complete_inputs:reads.length,complete_input_bytes:reads.reduce((n,r)=>n+r.bytes,0),
complete_replay_checks:checks,complete_generated_captures:captures,
source_check_counts:{composition:comp.complete_source_checks.length,source_cut:cut.complete_source_checks.length,review:review.complete_checks.length},
complete_finite_component_review:review,
runtime_scope:{native_executed:false,Python_executed:false,Torch_executed:false,actual_lifecycle_qualified:false,nonfinite_actual_qualified:false,consumer_integration:false}
};
}