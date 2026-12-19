async function replayMain3908PerformanceReady(ready,fetchRaw){
  const U=new Function(ready.complete_identity_source)(), checks=[],cache=new Map(),rows=new Map();
  function need(ok,label){checks.push({label,pass:!!ok});if(!ok)throw Object.assign(new Error(label),{complete_checks:checks});}
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  function get(pin){
    need(pin&&/^[0-9a-f]{40}$/.test(pin.blob)&&Number.isSafeInteger(pin.bytes)&&/^[0-9a-f]{64}$/.test(pin.sha256),"complete immutable replay input locator");
    if(!cache.has(pin.blob)){
      const promise=(async()=>{
        const raw=await fetchRaw(pin.blob);
        if(typeof raw!=="string")throw Error("complete UTF8 Git blob required "+pin.blob);
        const actual=U.identity(raw);
        if(actual.bytes!==pin.bytes||actual.sha256!==pin.sha256)throw Error("whole immutable input mismatch "+pin.blob);
        rows.set(pin.blob,{blob:pin.blob,...actual,complete_bytes_read:true});
        return raw;
      })();
      cache.set(pin.blob,promise);
    }
    return cache.get(pin.blob).then(raw=>{
      const a=U.identity(raw);if(a.bytes!==pin.bytes||a.sha256!==pin.sha256)throw Error("whole requested input "+pin.blob);return raw;
    });
  }
  need(ready.schema==="heptatorch.main3908.same-host-performance-ready.v1","exact source-only performance ready");
  const keys=Object.keys(ready.replay_inputs),out=await Promise.allSettled(keys.map(k=>get(ready.replay_inputs[k])));
  const raw={};out.forEach((v,i)=>{if(v.status!=="fulfilled")throw v.reason;raw[keys[i]]=v.value;});
  const input=JSON.parse(raw.assembly_input),saved=JSON.parse(raw.assembly_result);
  const generator=new Function("return ("+raw.assembler+");")();
  const actual=generator(input,U),actualRaw=JSON.stringify(actual,null,2)+"\n";
  need(actualRaw===raw.assembly_result,"whole source assembly245 result byte-for-byte reproduced");
  need(actual.actual_CPython_controls_executed===false&&actual.native_executed===false&&actual.application_executed===false&&actual.performance_measured===false,"source replay never became execution");
  const review=new Function("return ("+raw.reviewer+");")()(input,actual,U),reviewRaw=JSON.stringify(review,null,2)+"\n";
  need(reviewRaw===raw.review_result,"whole independent1099 interface review byte-for-byte reproduced");
  const production=JSON.parse(raw.production_roster);
  need(Array.isArray(production)&&production.length===7&&new Set(production.map(x=>x.path)).size===7,"entire seven-file production roster");
  const bodies=await Promise.allSettled(production.map(x=>get(x)));
  for(let i=0;i<production.length;i++){
    if(bodies[i].status!=="fulfilled")throw bodies[i].reason;
    const row=production[i],body=bodies[i].value;
    need(actual.complete_files[row.path]===body,"entire immutable generated production file "+row.path);
  }
  const before=JSON.parse(raw.beforeimages);
  need(before.existing_production_replacements.length===0&&before.new_production_paths.length===7,"all original production untouched");
  for(const [key,row]of Object.entries(before.original_component_files)){
    const src=input.complete_original_component_sources[key];
    need(src.path===row.path&&src.original_blob===row.blob&&src.publication===row.publication&&same(src.identity,row.identity)&&same(U.identity(src.complete_source),row.identity),"complete original beforeimage "+key);
  }
  const ledgerKeys=["run_refinement","interpreter_refinement","phase_rows_refinement","archive_refinement","upload_refinement","reviewer_correction","reviewer_documentation_refinement"];
  const ledgerReport={};
  for(const key of ledgerKeys){
    const value=JSON.parse(raw[key]),edits=value.edits||[value.edit];
    let forward=value.complete_before;
    for(const [index,e]of edits.entries()){
      need(forward.slice(e.at,e.at+e.before.length)===e.before&&forward.split(e.before).length===2,"one exact complete authored refinement "+key+"/"+index);
      if(e.before_source)need(same(U.identity(forward),e.before_source),"whole refinement before pin "+key+"/"+index);
      forward=forward.slice(0,e.at)+e.after+forward.slice(e.at+e.before.length);
      if(e.after_source)need(same(U.identity(forward),e.after_source),"whole refinement after pin "+key+"/"+index);
    }
    need(forward===value.complete_after,"whole authored refinement output "+key);
    let coordinate=forward,global=forward;
    for(const [index,e]of [...edits].reverse().entries()){
      need(coordinate.slice(e.at,e.at+e.after.length)===e.after&&global.split(e.after).length===2,"two complete inverse contexts "+key+"/"+index);
      coordinate=coordinate.slice(0,e.at)+e.before+coordinate.slice(e.at+e.after.length);
      global=global.replace(e.after,e.before);
    }
    need(coordinate===value.complete_before&&global===value.complete_before,"whole coordinate and global source inverses "+key);
    ledgerReport[key]={before:U.identity(value.complete_before),after:U.identity(value.complete_after),edits:edits.length,both_whole_inverses:true};
  }
  const ns="tools/current_runtime/main3908_performance_v1";
  need(JSON.parse(raw.run_refinement).complete_after===JSON.parse(raw.interpreter_refinement).complete_before
    &&JSON.parse(raw.interpreter_refinement).complete_after===JSON.parse(raw.phase_rows_refinement).complete_before
    &&JSON.parse(raw.phase_rows_refinement).complete_after===actual.complete_files[ns+"/run.py"],"entire retained driver evolution ends at exact final production");
  need(JSON.parse(raw.archive_refinement).complete_after===actual.complete_files[ns+"/archive.py"],"entire archive refinement ends at final production");
  need(JSON.parse(raw.upload_refinement).complete_after===raw.assembler,"entire upload-only generator refinement ends at exact assembler");
  need(JSON.parse(raw.reviewer_correction).complete_after===JSON.parse(raw.reviewer_documentation_refinement).complete_before
    &&JSON.parse(raw.reviewer_documentation_refinement).complete_after===raw.reviewer,"complete source-reader correction chain");
  const failure=JSON.parse(raw.reader_first_failure);
  need(failure.status==="SOURCE_READER_FAILED_NOT_PYTHON_OR_NATIVE"&&failure.production_modified===false&&failure.error==="Error: whole original dependency checkout 1","original source-reader newline failure preserved");
  need(raw.author_writer_failure.length>0,"original pre-dispatch writer failure retained as its complete frozen report");
  const result={
    schema:"heptatorch.main3908.performance-source-fresh-replay.v1",
    status:"PASS_SOURCE_ONLY_FRESH_REPLAY",
    assembly_checks:actual.check_count,interface_checks:review.check_count,
    complete_assembly_output:U.identity(actualRaw),complete_interface_output:U.identity(reviewRaw),
    production_files:production,complete_beforeimage_map:U.identity(raw.beforeimages),
    complete_authored_refinement_inverses:ledgerReport,
    all_complete_received_unique_inputs:[...rows.values()].sort((a,b)=>a.blob.localeCompare(b.blob)),
    original_production_modified:false,actual_CPython_controls_executed:false,
    native_executed:false,application_executed:false,performance_measured:false,
    qualification:"SOURCE_ONLY_HOLD_COMPLETE_ACTUAL_ORIGINAL48_RECEIPT",
    check_count:checks.length,complete_checks:checks
  };
  if(ready.expected_replay_identity){
    const pin=U.identity(JSON.stringify(result,null,2)+"\n");
    if(!same(pin,ready.expected_replay_identity))throw Error("whole ready replay result mismatch");
  }
  return result;
}