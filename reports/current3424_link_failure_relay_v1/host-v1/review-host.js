function reviewCurrent3424LinkFailureHost(files,sources,identity){
"use strict";
const checks=[];
function need(ok,label,detail=null){if(!ok)throw Error("current3424 host source review: "+label);checks.push({label,pass:true,detail});}
function canon(x){if(Array.isArray(x))return "["+x.map(canon).join(",")+"]";if(x!==null&&typeof x==="object")return "{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}";return JSON.stringify(x);}
const eq=(a,b)=>canon(a)===canon(b),ns="tools/current3424_link_failure_host_v1",raw=files[ns+"/receive.js"],construction=JSON.parse(files[ns+"/source-construction.json"]),dependencies=JSON.parse(files[ns+"/dependencies.json"]),expectedControls=JSON.parse(files[ns+"/controls.json"]);
const expectedFiles=["receive.js","source-construction.json","dependencies.json","controls.json","README.md"].map(n=>ns+"/"+n).sort();
need(eq(Object.keys(files).sort(),expectedFiles),"all and only five complete new host files");
need(construction.schema==="heptatorch.current3424.link-failure.host-construction.v1"&&dependencies.schema==="heptatorch.current3424.link-failure.host-dependencies.v1","complete isolated schemas");
need(eq(Object.keys(sources).sort(),Object.keys(dependencies.complete_input_pins).sort())&&Object.keys(sources).length===27,"all27 full original inputs");
for(const[n,p]of Object.entries(dependencies.complete_input_pins))need(typeof sources[n]==="string"&&eq(identity(sources[n]),p),"whole fixed input "+n,p);
need(dependencies.complete_input_roster.length===27&&new Set(dependencies.complete_input_roster.map(r=>r.path)).size===27,"all27 distinct immutable input locators");
for(const row of dependencies.complete_input_roster)need(eq({bytes:row.bytes,sha256:row.sha256},dependencies.complete_input_pins[row.path])&&/^[0-9a-f]{40}$/.test(row.blob)&&/^[0-9a-f]{40}$/.test(row.ref),"whole fixed blob/path binding "+row.path);
need(eq(identity(files[ns+"/source-construction.json"]),dependencies.complete_source_construction),"entire source construction pinned by dependency file");
need(construction.complete_original_parent===sources[construction.parent.path]&&eq(identity(construction.complete_original_parent),{bytes:construction.parent.bytes,sha256:construction.parent.sha256}),"whole original parent host source");
function definitions(text){
 const positions=[...text.matchAll(/^function ([A-Za-z_][A-Za-z0-9_]*)\(/gm)].map(m=>({name:m[1],at:m.index})).slice(1),out={};
 for(let i=0;i<positions.length;i++){const end=i+1<positions.length?positions[i+1].at:text.indexOf("return Object.freeze({admitSources",positions[i].at);need(end>positions[i].at&&!Object.hasOwn(out,positions[i].name),"complete host function boundary "+positions[i].name);out[positions[i].name]=text.slice(positions[i].at,end);}
 return out;
}
const old=definitions(construction.complete_original_parent),current=definitions(raw);
need(eq(construction.copied_original_function_names,["need","canon","eq","pin","fact","one","metadata","binaryPopulation","u64"]),"exact nine copied original helpers");
for(const name of construction.copied_original_function_names)need(old[name]===current[name]&&old[name]===construction.complete_copied_original_functions[name],"entire unchanged original helper "+name,identity(old[name]));
const segments=construction.new_complete_segments;
need(eq(Object.keys(segments),["admission","archive","ELF","receive","controls"]),"all five complete new segments in source order");
const reconstructed=construction.complete_header+construction.copied_original_function_names.map(n=>construction.complete_copied_original_functions[n]).join("")+Object.values(segments).join("")+construction.complete_footer;
need(reconstructed===raw,"complete new host constructed byte for byte");
function transaction(t,label){
 let positional=t.complete_original,global=t.complete_original;
 need(eq(identity(positional),t.ledger.original),"whole transaction original "+label);
 for(const e of t.ledger.edits){
  need(typeof e.before==="string"&&typeof e.after==="string"&&e.before.length>0&&e.after.length>0&&Number.isSafeInteger(e.at)&&e.at>=0,"entire edit records "+label);
  need(eq(identity(positional),e.original)&&positional.slice(e.at,e.at+e.before.length)===e.before&&global.split(e.before).length===2,"whole positional/global edit premise "+label);
  positional=positional.slice(0,e.at)+e.after+positional.slice(e.at+e.before.length);global=global.replace(e.before,e.after);
  need(positional===global&&eq(identity(positional),e.current),"whole forward equality "+label);
 }
 need(positional===t.current&&eq(identity(positional),t.ledger.current),"whole final transaction "+label);
 for(const e of [...t.ledger.edits].reverse()){
  need(positional.slice(e.at,e.at+e.after.length)===e.after&&global.split(e.after).length===2,"complete positional/global inverse premise "+label);
  positional=positional.slice(0,e.at)+e.before+positional.slice(e.at+e.after.length);global=global.replace(e.after,e.before);
  need(positional===global&&eq(identity(positional),e.original),"whole inverse step equality "+label);
 }
 need(positional===t.complete_original,"whole exact restored source "+label);
}
transaction(construction.complete_whole_source_derivation,"complete host");
need(construction.complete_whole_source_derivation.complete_original===construction.complete_original_parent&&construction.complete_whole_source_derivation.current===raw,"whole host transaction binds both complete sources");
transaction(construction.complete_controls_derivation,"original generic controls");
need(construction.complete_controls_derivation.complete_original===old.controls&&construction.complete_controls_derivation.current===current.controls,"all original2/13 controls represented by the complete controls derivation");
for(let i=0;i<construction.complete_prepublication_repairs.length;i++)transaction(construction.complete_prepublication_repairs[i],"prepublication repair "+i);
need(construction.complete_prepublication_repairs.length===4,"all four exact prepublication source refinements retained");
need(construction.observed_prepublication_admission_failure.message==="retained3215 complete report host: all twenty distinct literal workflow input pins","observed early pin-literal formatting failure retained without qualification");
need(dependencies.current_receiving_head==="ad357cec2b4a175bd3b5c17a06862f30879b32a1"&&dependencies.original_failed_run===50328845936&&dependencies.original_failed_job===155250850243&&dependencies.original_failed_artifact===17251502116,"fixed current receiving head and sole original failed artifact");
const api=new Function("return ("+raw+")")()(identity),actual=api.controls(sources);
need(eq(actual,expectedControls),"every actual source/control result value matches frozen evidence");
need(actual.positive_count===2&&actual.rejection_count===13&&actual.complete_rejections.length===13&&actual.generic_envelopes_not_decompressed===true&&actual.actual_original_report_positive_received===false,"original generic finite control scope and counts preserved");
need(actual.Python_executed===false&&actual.native_executed===false&&actual.public_qualification==="HOLD","source controls are not actual artifact or runtime qualification");
const producer="tools/current3424_link_failure_relay_v1",contract=JSON.parse(sources[producer+"/source-contract.json"]);
need(contract.required_members.length===76&&contract.complete_ELF_report_paths.length===62&&contract.complete_receiving_proof_paths.length===12&&contract.complete_stream_count===152,"whole exact original stream populations");
need(contract.complete_original_file_count===2628&&Object.keys(contract.known_original_pins).length===75&&Object.keys(contract.original_source_pins).length===248,"all2628 original records,75 independently known member identities,248 source identity records");
const names=contract.required_members.map(n=>"original-tar/"+n).concat(["original-zip/complete-archive.json"],contract.complete_ELF_report_paths.map(n=>"current-proof/"+n),contract.complete_receiving_proof_paths.map(n=>"current-proof/"+n),["current-proof/complete-export-inventory.json"]);
need(names.length===152&&new Set(names).size===152,"all152 distinct exact producer-order names",identity(JSON.stringify(names)));
need(contract.limits.maximum_encoded_characters===16777216&&contract.limits.chunk_characters===16384&&contract.limits.maximum_member_bytes===16777216&&contract.limits.maximum_selected_original_bytes===67108864&&contract.limits.maximum_total_export_bytes===100663296&&contract.limits.maximum_complete_log_bytes===33554432,"all original codec/raw/log capacities unchanged");
need(current.verifyObject.includes("row[4]<=15")&&!current.verifyObject.includes("row[4]&"),"ELF unsigned effects are compared exactly without32bit coercion");
need(current.wholeRequest.includes('report.status==="OBSERVED_ORIGINAL_OBJECT_READER_REFUSAL"')&&current.wholeRequest.includes("bytesEqual(hexBytes(report.complete_object_hex),object)")&&current.wholeRequest.includes("complete_actual_relocation_count:null"),"actual refused object bytes preserved without inventing complete relocation count");
need(current.wholeRequest.includes("global_relocation_ordinal===32768")&&current.wholeRequest.includes("original_relocation_capacity:32768")&&current.wholeRequest.includes("first_native_linker_refusal_proven:false"),"original relocation capacity and first-refusal uncertainty preserved");
need(current.receive.includes("whole_original_archive_received_by_host:false")&&current.receive.includes("original2628_raw_payloads_received_by_host:false")&&current.receive.includes("all_original248_source_payloads_identified_within_TAR:false"),"selected original bytes and original complete source identity records are not mislabeled as whole archive/source-payload receipt");
need(current.tarHeader.includes('pax.path===undefined?s.utf8.decode')&&current.wholeArchive.includes('eq(tar.complete_original_archive_metadata_identity,identity(bytes["original-zip/complete-archive.json"]))'),"whole PAX path handling and metadata identity are bound");
need(files[ns+"/README.md"].includes("necessary rejection condition")&&files[ns+"/README.md"].includes("first native refusal"),"reader uncertainty is explicit in complete documentation");
const originalCopied=Object.fromEntries(construction.copied_original_function_names.map(n=>[n,identity(old[n])]));
return{schema:"heptatorch.current3424.link-failure.complete-host-source-review.v1",status:"PASS_COMPLETE_STRICT_HOST_SOURCE_ONLY",checks:checks.length,complete_checks:checks,complete_host_files:Object.fromEntries(Object.entries(files).map(([n,r])=>[n,identity(r)])),complete_source_inputs:dependencies.complete_input_pins,complete_copied_original_helpers:originalCopied,complete_actual_controls:actual,complete_original_stream_order:names,planned_complete_original_file_count:2628,planned_complete_streams:152,whole_actual_ZIP_received:false,whole_actual_ELF_received:false,first_native_linker_refusal_proven:false,Python_executed:false,compiler_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}
