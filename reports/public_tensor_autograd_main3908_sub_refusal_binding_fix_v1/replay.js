async function replaySubRefusalCensusRepair(packet,readBlobRawString,capture){
"use strict";
if(typeof readBlobRawString!=="function")throw Error("complete immutable raw reader required");
if(capture!==undefined&&typeof capture!=="function")throw Error("capture callback must be a function");
const reads=[],checks=[];let U,T,G;
function slot(label){const n=checks.length;checks.push({label,pass:null});return n;}
function need(value,label){const n=slot(label);checks[n].pass=!!value;if(!value)throw Error(label);}
function eq(a,b){return JSON.stringify(a)===JSON.stringify(b);}
async function batch(promises){const settled=await Promise.allSettled(promises);for(const item of settled)if(item.status!=="fulfilled")throw item.reason;return settled.map(item=>item.value);}
async function get(pin,label,bootstrap){
 const n=reads.length;reads.push({label,...pin});const c=[slot("complete raw text "+label),slot("whole bytes/SHA "+label),slot("whole Git blob "+label)];
 const raw=await readBlobRawString(pin.blob_sha);
 if(bootstrap)return {raw,pin,label,c};
 validate(raw,pin,label,c);return raw;
}
function validate(raw,pin,label,c){
 checks[c[0]].pass=typeof raw==="string";if(!checks[c[0]].pass)throw Error("complete raw "+label);
 const id=U.identity(raw);checks[c[1]].pass=id.bytes===pin.bytes&&id.sha256===pin.sha256;
 if(!checks[c[1]].pass)throw Error("bytes/SHA "+label);
 checks[c[2]].pass=G.gitBlob(T.encode(raw))===pin.blob_sha;if(!checks[c[2]].pass)throw Error("Git blob "+label);
}
const bootstrap=await batch(["identity","utf8","git"].map(k=>get(packet.dependencies[k],k,true)));
U=new Function(bootstrap[0].raw)();T=new Function("return ("+bootstrap[1].raw+");")()();G=new Function("return ("+bootstrap[2].raw+");")()(T);
for(const b of bootstrap)validate(b.raw,b.pin,b.label,b.c);
need(packet.schema==="heptatorch.sub-refusal-repair.fixed-source-replay-input.v1","exact fixed input schema");
need(packet.parent_publication==="abbf621eb5a8d0fa10e1902fbfc290340e93a879","exact published Sub parent");
async function whole(storage,label){
 const manifestRaw=await get(storage.manifest,label+" manifest"),m=JSON.parse(manifestRaw);
 need(eq(m.whole,storage.whole),"whole source manifest identity "+label);
 const pieces=await batch(m.parts.map((p,i)=>get(p,label+" part "+i)));
 let bytes=0,characters=0,raw="";
 for(let i=0;i<m.parts.length;i++){const p=m.parts[i],piece=pieces[i];need(p.ordinal===i&&p.byte_offset===bytes&&p.character_offset===characters&&p.character_end===characters+piece.length&&p.bytes<=900000,"contiguous complete UTF8 part "+label+" "+i);bytes+=p.bytes;characters+=piece.length;raw+=piece;}
 need(bytes===storage.whole.bytes&&characters===raw.length,"complete source extent "+label);
 need(eq(U.identity(raw),{bytes:storage.whole.bytes,sha256:storage.whole.sha256})&&G.gitBlob(T.encode(raw))===storage.whole.blob_sha,"whole reconstructed byte/SHA/Git "+label);
 return raw;
}
const P=packet.paths,before={},expectedAfter={};
for(const key of ["readback","lineage","contract","workflow"]){before[P[key]]=null;expectedAfter[P[key]]=null;}
const ordinary=["readback","contract","workflow"];
const oldLineageRaw=await whole(packet.before_lineage,"old full lineage");
const newLineageRaw=await whole(packet.after_lineage,"new full lineage");
const tasks=[
 get(packet.generator,"generator"),
 get(packet.expected_report,"expected complete source report"),
 get(packet.fixture,"complete unchanged fixture"),
 Promise.resolve(oldLineageRaw),
 Promise.resolve(newLineageRaw),
 ...ordinary.map(k=>get(packet.before[P[k]],"before "+k)),
 ...ordinary.map(k=>get(packet.after[P[k]],"after "+k)),
 ...packet.unchanged_sources.map(r=>get(r,"unchanged "+r.path))
];
const values=await batch(tasks),generatorRaw=values[0],expectedReportRaw=values[1],fixtureRaw=values[2];before[P.lineage]=values[3];expectedAfter[P.lineage]=values[4];
ordinary.forEach((k,i)=>{before[P[k]]=values[5+i];expectedAfter[P[k]]=values[8+i];});
const identities={};for(const path of Object.values(P))identities[path]=U.identity(before[path]);
const input={paths:P,parent_publication:packet.parent_publication,complete_before:before,before_identities:identities,complete_fixture_raw:fixtureRaw,fixture_identity:{bytes:packet.fixture.bytes,sha256:packet.fixture.sha256}};
const generated=new Function("return ("+generatorRaw+");")()(input,U),generatedReportRaw=JSON.stringify(generated.complete_report,null,2)+"\n";
if(capture){await capture("generated-complete-source-report",generatedReportRaw);for(const path of Object.values(P))await capture("generated-source:"+path,generated.complete_after[path]);}
need(generatedReportRaw===expectedReportRaw,"whole generated source report captured before exact comparison");
for(const path of Object.values(P))need(generated.complete_after[path]===expectedAfter[path],"whole generated production source "+path);
const contract=JSON.parse(expectedAfter[P.contract]),afterIDs={};for(const path of Object.values(P))afterIDs[path]=U.identity(expectedAfter[path]);
need(eq(contract.production_files[P.readback],afterIDs[P.readback])&&eq(contract.production_files[P.lineage],afterIDs[P.lineage])&&eq(contract.source_derivations,afterIDs[P.lineage]),"all three exact current contract pins");
const wf=expectedAfter[P.workflow];for(const path of [P.readback,P.lineage,P.contract])need(wf.split(JSON.stringify(path)+":"+JSON.stringify(afterIDs[path])).length===2,"single complete current workflow pin "+path);
const unchanged={};packet.unchanged_sources.forEach((r,i)=>{unchanged[r.path]=values[11+i];});
const sl=unchanged[packet.source_lineage_path];need(sl.includes('contract["source_derivations"]')&&sl.includes('row["complete_current"].encode("utf-8")')&&sl.includes('c.whole(root / row["path"], row["current_identity"])')&&sl.includes('transform(c, row["complete_parent"], row["complete_current"], row["complete_edits"], path)'),"unchanged source checker retains full current text and all forward/reverse records");
for(const row of packet.unchanged_sources)for(const path of [P.readback,P.lineage,P.contract])need(!unchanged[row.path].includes(packet.before[path].sha256),"unchanged consumer has no stale whole pin "+row.path+" -> "+path);
need(checks.every(c=>c.pass===true),"every reserved read and source check completed");
return {schema:"heptatorch.sub-refusal-repair.complete-fresh-source-replay.v1",status:"PASS_SOURCE_ONLY",parent_publication:packet.parent_publication,complete_source_report_identity:U.identity(generatedReportRaw),source_checks:generated.complete_report.complete_source_checks.length,complete_before_sources:packet.before,complete_after_sources:packet.after,complete_unchanged_sources:packet.unchanged_sources,complete_read_roster:reads,complete_replay_checks:checks,actual_scope:{SOURCE_ONLY:true,Python_executed:false,native_executed:false,old_failure_unchanged:true,original_six_prefix_and_all_predicates_preserved:true,changed_production_files:4,whole_lineage_fetched:false,full_lineage_reconstructed_from_exact_parts:true}};
}