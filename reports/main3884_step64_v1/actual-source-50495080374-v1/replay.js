async function replayMain3884ActualSourceReady(ready,read,U){
"use strict";
const received=[];
async function get(p){const raw=await read(p.blob),id=U.identity(raw);if(id.bytes!==p.bytes||id.sha256!==p.sha256)throw Error("complete actual source replay input "+p.path);received.push(p);return raw;}
if(ready.schema!=="heptatorch.main3884.actual-source.ready.v1"||ready.native_qualification!==false)throw Error("fixed actual source replay scope");
const input={};for(const[k,p]of Object.entries(ready.complete_inputs))input[k]=await get(p);
const roster=JSON.parse(await get(ready.complete_original_report_roster)),raws={};
for(const f of roster.complete_original_files){let raw="",at=0;for(const[i,p]of f.complete_parts.entries()){if(p.index!==i||p.start!==at)throw Error("complete original part order");const part=await get(p.storage),id=U.identity(part);if(id.bytes!==p.identity.bytes||id.sha256!==p.identity.sha256||p.end-p.start!==id.bytes)throw Error("whole original source part");raw+=part;at=p.end;}const id=U.identity(raw);if(at!==f.identity.bytes||id.bytes!==f.identity.bytes||id.sha256!==f.identity.sha256)throw Error("whole original source report");raws[f.path]=raw;}
const transport=await get(ready.complete_transport_receipt),source=await get(ready.complete_semantic_reviewer),expected=await get(ready.complete_semantic_result),result=new Function(source)()(input,raws,transport,U),raw=JSON.stringify(result,null,2)+"\n";
if(raw!==expected)throw Error("complete actual source semantic result differs");
return {schema:"heptatorch.main3884.actual-source.fresh-replay.v1",status:"PASS_COMPLETE_ORIGINAL13_SOURCE_REPORTS_AND_SEMANTIC_REPLAY",complete_original_files:roster.complete_original_files.length,whole_original_bytes:roster.original_bytes,predicates:result.predicate_count,entire_original_semantic_result_identity:U.identity(raw),complete_readbacks:received,native_qualification:false};
}
return replayMain3884ActualSourceReady;
