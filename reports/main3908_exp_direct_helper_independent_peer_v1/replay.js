async function replayExpDirectHelperIndependentPeer(fixedRaw, readRaw) {
"use strict";
const F=JSON.parse(fixedRaw),reads=[];
if(F.schema!=="heptatorch.exp.direct-helper.independent-peer-replay-input.v1")throw Error("fixed independent peer replay input");
const early=await readRaw(F.identity),U=new Function(early)();
const utf=await readRaw(F.utf8),T=new Function(utf+";return createStrictUtf8();")();
const git=await readRaw(F.git),G=new Function(git+";return createReceiptGitBlobIdentity;")()(T);
function exact(s,p){const d=U.identity(s);if(d.bytes!==p.bytes||d.sha256!==p.sha256||G.gitBlob(T.encode(s))!==p.blob_sha)throw Error("entire source identity "+p.blob_sha);reads.push(p);}
exact(early,F.identity);exact(utf,F.utf8);exact(git,F.git);
async function read(p){const raw=await readRaw(p);exact(raw,p);return raw;}
const source=await read(F.program),input=await read(F.input),expected=await read(F.expected);
const parsed=JSON.parse(input),allowed=new Map(parsed.source_pins.concat(parsed.publication_pins,[parsed.author_ready,parsed.author_roster,parsed.author_source_input,parsed.ledger,parsed.author_expected,parsed.author_replay]).map(p=>[(p.repository||parsed.repository)+":"+p.blob_sha,p]));
const result=await new Function("return ("+source+");")()(input,async p=>{
 const key=(p.repository||parsed.repository)+":"+p.blob_sha,want=allowed.get(key);
 if(!want||want.bytes!==p.bytes||want.sha256!==p.sha256)throw Error("fixed SOURCE dependency allowlist");
 return read(p);
},U,s=>G.gitBlob(T.encode(s)));
const actual=JSON.stringify(result,null,2)+"\n";
if(actual!==expected)throw Error("entire independent SOURCE result differs");
return {schema:"heptatorch.exp.direct-helper.independent-peer-fresh-replay.v1",
 status:"PASS_ENTIRE_INDEPENDENT_SOURCE_RESULT_BYTES_EQUAL",checks:result.check_count,
 controls:result.complete_non_native_controls.length,complete_result_identity:U.identity(actual),
 complete_result:result,complete_reads:reads,whole_read_count:reads.length,
 SOURCE_only:true,CPython_executed:false,native_executed:false,image_read:false,actual_START_created:false,refs_written:false,overall:"HOLD"};
}