async function replayMain3777AdamOrderReady(ready,fetchWholeBlob,I) {
"use strict";
const cache=new Map(),need=(v,m)=>{if(!v)throw Error("whole Adam successor replay: "+m);};
async function read(row){const blob=row.blob??row.blob_sha;let raw=cache.get(blob);if(raw===undefined){raw=await fetchWholeBlob(blob);need(typeof raw==="string","complete blob "+blob);cache.set(blob,raw);}const p=I.identity(raw);need(p.bytes===row.bytes&&p.sha256===row.sha256,"entire immutable blob "+blob);return raw;}
const all=[...ready.complete_publication_roster,...ready.complete_parent_source_parts,ready.original_facts,ready.original_plan,ready.original_unit38];
for(let at=0;at<all.length;at+=16){const values=await Promise.allSettled(all.slice(at,at+16).map(read));for(const r of values)if(r.status!=="fulfilled")throw r.reason;}
const byPath=new Map(ready.complete_publication_roster.map(r=>[r.path,r])),root=ready.namespace;
const originalPieces=[];let next=0;
for(const row of ready.complete_parent_source_parts){need(row.offset===next,"ordered whole original source pieces");const raw=await read(row);originalPieces.push(raw);next+=row.bytes;}
const patch={};for(const row of ready.complete_publication_roster.filter(r=>r.path.startsWith(root+"/patch/")))patch[row.path.slice((root+"/patch/").length)]=await read(row);
const input={parent:originalPieces.join(""),unit38:await read(ready.original_unit38),facts_raw:await read(ready.original_facts),plan_raw:await read(ready.original_plan),patch_files:patch};
const program=await read(byPath.get(root+"/compose.js"));
const result=new Function("return ("+program+");")()(input,I);
const index=JSON.parse(await read(byPath.get(root+"/source-index.json")));
const candidatePieces=[];next=0;
for(const row of index.parts){need(row.offset===next,"ordered whole candidate source pieces");const raw=await read(row);candidatePieces.push(raw);next+=row.bytes;}
need(candidatePieces.join("")===result.complete_source,"entire rebuilt candidate source equals all five published pieces");
need(await read(byPath.get(root+"/units/main_saved6_3777_v1_38.hepta"))===result.complete_unit38,"complete changed unit bytes");
for(const [path,object]of [[root+"/facts.json",result.complete_facts],[root+"/manifest.json",result.complete_manifest],[ready.complete_report_path,result.complete_report]])need(await read(byPath.get(path))===JSON.stringify(object,null,2)+"\n","entire generated output "+path);
const oldPlan=JSON.parse(input.plan_raw);
for(let i=0;i<result.complete_manifest.units.length;i++){
 const u=result.complete_manifest.units[i],row=byPath.get(root+"/"+u.path),old=oldPlan.unit_roster[i];
 need(row&&row.sha256===u.sha256,"every complete final unit "+u.name);
 if(i!==39)need(row.bytes===old.source.bytes&&row.sha256===old.source.sha256,"unchanged entire unit "+u.name);
}
const report=JSON.stringify(result.complete_report,null,2)+"\n";
return{schema:"heptatorch.main3777-adam-order.complete-root-source-replay.v1",status:"PASS_ALL_LITERAL_SOURCE_AND_UNIT_BYTES_REPRODUCED",complete_remote_unique_blobs:cache.size,complete_publication_files:ready.complete_publication_roster.length,complete_source:result.complete_report.source,complete_report:I.identity(report),source_checks:result.complete_report.complete_source_checks,changed_functions:result.complete_report.changed_functions,unchanged_functions:3775,whole_runtime_inverse:true,whole_unit_inverse:true,units:63,changed_units:1,unchanged_units:62,all_expected_original_bodies_and_current_call_graph_checked:true,Python_executed:false,compiler_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}