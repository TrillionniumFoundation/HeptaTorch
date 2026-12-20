async function replayOriginal402IndependentSourcePeer(packet,readRaw,U){
"use strict";
if(typeof readRaw!=="function"||typeof U?.identity!=="function")throw Error("fixed readRaw and identity required");
const checks=[],reads=[],cache=new Map();let G=null;
function need(ok,description){checks.push({check:description,passed:!!ok});if(!ok)throw Error("original402 independent replay: "+description);}
function pinOf(p){return{blob_sha:p.blob_sha??p.blob,bytes:p.bytes,sha256:p.sha256};}
function same(a,b){if(a===b)return true;if(!a||!b||typeof a!=="object"||typeof b!=="object"||Array.isArray(a)!==Array.isArray(b))return false;const ak=Object.keys(a).sort(),bk=Object.keys(b).sort();return ak.length===bk.length&&ak.every((k,i)=>k===bk[i]&&same(a[k],b[k]));}
async function get(role,pin){
const p=pinOf(pin);need(/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256)&&Number.isSafeInteger(p.bytes)&&p.bytes>=0,"complete immutable locator "+role);
const reused=cache.has(p.blob_sha),raw=reused?cache.get(p.blob_sha):await readRaw(p,role);
need(typeof raw==="string","whole raw string "+role);
const id=U.identity(raw);need(id.bytes===p.bytes&&id.sha256===p.sha256,"whole bytes/SHA "+role);
if(G)need(G.gitBlobSha(raw)===p.blob_sha,"whole Git identity "+role);
cache.set(p.blob_sha,raw);reads.push({role,...p,reused_complete_text:reused});return raw;
}
need(packet.schema==="heptatorch.main3908.original402.independent-source-peer-replay.v1","fixed replay schema");
const inputRaw=await get("final-input",packet.final_input),input=JSON.parse(inputRaw);
need(input.identity===packet.complete_identity_source,"complete original identity implementation");
const UTF8=new Function(input.utf8+";return createStrictUtf8();")();
G=new Function(input.git+";return createMain3908MetadataPublisher;")()(U,UTF8,{},()=>undefined,()=>undefined);
need(G.gitBlobSha(inputRaw)===pinOf(packet.final_input).blob_sha,"whole final input Git identity");
const reviewer=await get("reviewer",packet.reviewer);
const expectedRaw=await get("expected-final-result",packet.expected_result),expected=JSON.parse(expectedRaw);
const rootRaw=await get("root-exact-two-edit-record",packet.root_patch),root=JSON.parse(rootRaw);
const oldInputRaw=await get("original-input",packet.original_input),oldInput=JSON.parse(oldInputRaw);
const oldResultRaw=await get("original-gap-result",packet.original_result),oldResult=JSON.parse(oldResultRaw);
const recommendationRaw=await get("complete-original-recommendation",packet.recommendation),recommendation=JSON.parse(recommendationRaw);
const historyRaw=await get("peer-authoring-history",packet.history),history=JSON.parse(historyRaw);
need(oldResult.status==="SOURCE_INTERFACES_REVIEWED_WITH_EXPLICIT_COVERAGE_GAPS"&&oldResult.complete_coverage_gaps.length===2&&oldResult.checks===590,"whole original SOURCE gaps retained; not an actual run failure");
need(root.complete_before===oldInput.sources.host&&root.complete_after===input.sources.host&&root.whole_forward===true&&root.whole_reverse===true&&root.whole_second_forward===true,"Root complete original/final and all three source directions");
need(root.complete_edits.length===2&&same(input.complete_host_edits,recommendation.complete_edits),"exact two complete agreed edit bodies");
let rootText=root.complete_before;
for(const [i,row]of root.complete_edits.entries()){
const agreed=input.complete_host_edits[i];
need(same(Object.keys(row).sort(),["ordinal","character_offset","byte_offset","before","after","complete_input","complete_output"].sort()),"all Root coordinate-record fields "+i);
need(row.ordinal===i&&agreed.ordinal===i&&agreed.count===1&&row.before===agreed.before&&row.after===agreed.after,"whole exact edit identity across coordinate/count schemas "+i);
need(same(U.identity(rootText),row.complete_input)&&rootText.indexOf(row.before)===row.character_offset&&rootText.split(row.before).length===2&&U.identity(rootText.slice(0,row.character_offset)).bytes===row.byte_offset,"full Root input and unique character/byte coordinates "+i);
rootText=rootText.slice(0,row.character_offset)+row.after+rootText.slice(row.character_offset+row.before.length);
need(same(U.identity(rootText),row.complete_output),"full Root output identity "+i);
}
need(rootText===root.complete_after,"Root full coordinate forward output");
for(const row of root.complete_edits.slice().reverse()){
need(rootText.slice(row.character_offset,row.character_offset+row.after.length)===row.after,"exact full reverse body at original coordinate "+row.ordinal);
rootText=rootText.slice(0,row.character_offset)+row.before+rootText.slice(row.character_offset+row.after.length);
}
need(rootText===root.complete_before,"Root full coordinate reverse output");
need(same(root.original_checker,input.pins.checker)&&same(root.original_oracle,input.pins.oracle),"Root full checker and oracle identities");
need(root.actual_original402_log_read===false&&root.synthetic_current402_success_constructed===false&&history.actual_original402_log_read===false&&history.current402_success_constructed===false,"no actual402 log or fabricated current402 success");
const rebuilt={...oldInput,pins:{...oldInput.pins,host:input.pins.host},sources:{...oldInput.sources,host:input.sources.host}};
need(JSON.stringify(rebuilt,null,2)+"\n"===inputRaw,"complete final input differs only in full host identity and body");
for(const [role,p]of Object.entries(input.pins)){
const remote=await get("complete-source/"+role,p);
need(remote===input.sources[role],"whole fresh source/data equals embedded input "+role);
}
const run=new Function(reviewer+";return reviewOriginal402HostSources;")();
const actual=await run(input),actualRaw=JSON.stringify(actual,null,2)+"\n";
need(actualRaw===expectedRaw,"complete597 SOURCE/formatter result byte-equal");
need(actual.status==="PASS_LIMITED_COMPLETE_SOURCE_INTERFACES_ONLY"&&actual.checks===597&&actual.complete_coverage_gaps.length===0,"final finite SOURCE scope only");
need(same(root.complete_original_guard_keys,actual.complete_original_guard_refusal_names)&&same(root.complete_original_provenance_names,actual.complete_original_provenance_names),"all original eight guards and eleven provenance names bound");
need(actual.complete_current402_success_constructed===false&&actual.actual_original402_log_read===false&&actual.actual_original402_report_received===false&&actual.native402_qualified===false&&actual.active402_qualification_transferred===false&&actual.old_native_qualification_inherited===false,"all actual/source/runtime qualification boundaries retained");
return{schema:"heptatorch.main3908.original402.independent-source-peer-fresh-replay.v1",
status:"PASS_LIMITED_COMPLETE_SOURCE_INTERFACES_ONLY",checks:checks.length,complete_checks:checks,
complete_read_roster:reads,complete_unique_blobs:cache.size,
complete_fresh_source_result:actual,complete_fresh_source_result_identity:U.identity(actualRaw),
complete_original_gap_result_identity:U.identity(oldResultRaw),complete_root_patch_identity:U.identity(rootRaw),
actual_original402_log_read:false,actual_original402_report_received:false,current402_success_constructed:false,
native402_qualified:false,active402_qualified:false,production_sources_written:false};
}