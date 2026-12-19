async function replaySaved6BodyPublication(ready,fetchWholeBlob,U){
 const readback=[],cache=new Map();
 function need(v,m){if(!v)throw Error("Saved6 body publication replay: "+m);}
 const equal=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256;
 async function get(pin){
  need(pin&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&/^[0-9a-f]{64}$/.test(pin.sha256),"complete fixed source locator");
  let raw;
  if(cache.has(pin.blob_sha))raw=cache.get(pin.blob_sha);
  else {raw=await fetchWholeBlob(pin.blob_sha);need(typeof raw==="string","full fetched source text");cache.set(pin.blob_sha,raw);readback.push({blob_sha:pin.blob_sha,...U.identity(raw)});}
  need(equal(U.identity(raw),pin),"whole input bytes and SHA "+pin.blob_sha);
  return raw;
 }
 const recipe=JSON.parse(await get(ready.input_recipe));
 const originalSources={};
 for(let start=0;start<recipe.complete_parent_source_roster.length;start+=8){
  const rows=recipe.complete_parent_source_roster.slice(start,start+8);
  const values=await Promise.allSettled(rows.map(row=>get(row)));
  for(let i=0;i<rows.length;i++){need(values[i].status==="fulfilled","complete original source fetch "+rows[i].path);originalSources[rows[i].path]=values[i].value;}
 }
 need(Object.keys(originalSources).length===32,"all32 fixed original input files");
 const orderedSources=Object.fromEntries(recipe.complete_parent_source_key_order.map(path=>{need(typeof originalSources[path]==="string","exact parent source key "+path);return[path,originalSources[path]];}));
 const selection=await get(recipe.complete_actual_selection);
 const all={...recipe.complete_small_input,complete_original_sources:orderedSources,complete_selection_raw:selection};
 need(Object.keys(all).length===recipe.complete_input_key_order.length&&new Set(recipe.complete_input_key_order).size===Object.keys(all).length,"complete reconstructed input key population");
 const input=Object.fromEntries(recipe.complete_input_key_order.map(key=>{need(Object.prototype.hasOwnProperty.call(all,key),"complete original input field "+key);return[key,all[key]];}));
 need(equal(U.identity(JSON.stringify(input,null,2)+"\n"),recipe.complete_reconstructed_input_identity),"exact whole reconstructed publication input");
 const assembly=await get(ready.assembly_program),reviewer=await get(ready.source_reviewer);
 const publication=new Function(assembly+"\nreturn assembleSaved6BodyPublication;")()(input,U);
 need(equal(U.identity(JSON.stringify(publication,null,2)+"\n"),ready.complete_generator_result),"whole generation output exact");
 const {complete_files,...report}=publication;
 const index=JSON.parse(await get(ready.complete_assembly_report_index));
 let whole="",cursor=0;
 for(let i=0;i<index.parts.length;i++){const row=index.parts[i];need(row.index===i&&row.start===cursor&&row.end===row.start+row.bytes,"complete source report contiguous parts");whole+=await get(row);cursor=row.end;}
 need(cursor===index.whole.bytes&&equal(U.identity(whole),index.whole),"complete whole assembly source report through EOF");
 need(JSON.stringify(report,null,2)+"\n"===whole,"entire fresh5308 source result exact original");
 const review=new Function(reviewer+"\nreturn reviewSaved6BodyPublication;")()(input,publication,U);
 const reviewRaw=await get(ready.source_review_result);
 need(JSON.stringify(review,null,2)+"\n"===reviewRaw,"entire fresh164 interface result exact original");
 const roster=JSON.parse(await get(ready.production_roster));
 need(roster.file_count===roster.files.length&&roster.files.length===34&&Object.keys(complete_files).length===34,"all34 complete candidate sources");
 for(const row of roster.files){need(typeof complete_files[row.path]==="string"&&complete_files[row.path]===await get(row),"each generated whole file equals immutable production source "+row.path);}
 return {schema:"heptatorch.saved6-native22.body-publication.complete-replay.v1",status:"PASS_SOURCE_ONLY",
  complete_input:recipe.complete_reconstructed_input_identity,complete_generator_result:ready.complete_generator_result,
  complete_assembly_report:index.whole,complete_source_review:U.identity(reviewRaw),
  construction_checks:publication.check_count,interface_checks:review.check_count,
  complete_production_roster:roster,complete_received_unique_inputs:readback,unique_inputs:readback.length,
  original_global_selection_failed_bounds:publication.original_global_selection_failed_bounds,
  combined_encoded_total:null,combined_32MiB_encoded_bound_passed:null,
  original_reports_received:false,Python_executed:false,archive_received:false,native_executed:false,Torch_executed:false,
  references_updated:false,qualification:"HOLD"};
}
