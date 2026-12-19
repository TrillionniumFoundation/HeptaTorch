async function replayAdamNative16RosterCorrection(ready,fetchRaw,U) {
 const seen=new Map(),pending=new Map(),checks=[];
 const need=(v,label)=>{if(!v)throw Error(label);checks.push({label,pass:true});};
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=s=>U.identity(s);
 async function get(p) {
  if(pending.has(p.blob_sha))return pending.get(p.blob_sha);
  const task=(async()=>{const raw=await fetchRaw(p.blob_sha);need(typeof raw==="string","whole UTF8 input "+p.blob_sha);
   need(eq(id(raw),{bytes:p.bytes,sha256:p.sha256}),"whole identity "+p.blob_sha);
   seen.set(p.blob_sha,{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});return raw;})();
  pending.set(p.blob_sha,task);return task;
 }
 const old=JSON.parse(await get(ready.original_complete_draft_ready));
 need(old.execution_disabled===true&&old.actual_new_runtime_image===null,"complete disabled original draft retained");
 const packet=JSON.parse(await get(ready.correction_capsule));
 need(eq(packet.original_complete_draft_ready,ready.original_complete_draft_ready),"whole correction bound to original draft");
 const I={};
 const pairs=await Promise.allSettled(Object.entries(ready.complete_input_roster).map(async([k,p])=>[k,await get(p)]));
 for(const p of pairs){if(p.status!=="fulfilled")throw p.reason;I[p.value[0]]=p.value[1];}
 const code=await get(ready.generator),expected=await get(ready.report);
 const output=new Function(code+"\nreturn repairAdamNativeRosterInterface;")()(I,U),raw=JSON.stringify(output.report)+"\n";
 need(raw===expected,"complete370 source correction result byte equality");
 need(eq(output.files,packet.complete_new_files),"all four complete corrected files equal frozen capsule");
 need(ready.production_files.length===42&&new Set(ready.production_files.map(p=>p.path)).size===42,"all42 unique final files");
 const prior=new Map(ready.original_production_files.map(p=>[p.path,p]));
 const production=[];
 for(let at=0;at<ready.production_files.length;at+=6){
  const rows=await Promise.allSettled(ready.production_files.slice(at,at+6).map(async p=>{
   const actual=await get(p),oldPin=prior.get(p.path);need(!!oldPin,"same original production path "+p.path);
   if(Object.prototype.hasOwnProperty.call(output.files,p.path))need(actual===output.files[p.path],"whole corrected file "+p.path);
   else {need(eq({bytes:p.bytes,sha256:p.sha256},{bytes:oldPin.bytes,sha256:oldPin.sha256})&&p.blob_sha===oldPin.blob_sha,"same immutable old file "+p.path);need(actual===await get(oldPin),"all unchanged bytes "+p.path);}
   return {path:p.path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256,changed:Object.prototype.hasOwnProperty.call(output.files,p.path)};
  }));
  for(const r of rows){if(r.status!=="fulfilled")throw r.reason;production.push(r.value);}
 }
 need(production.filter(r=>r.changed).length===4&&production.filter(r=>!r.changed).length===38,"only four necessary source/pin outputs changed");
 const N="tools/current_runtime/main3777_adam_order_native_v1",A="tests/main3777_adam_order_public16_v1";
 need(JSON.parse(output.files[N+"/contract.json"]).native_execution_enabled===false&&JSON.parse(output.files[A+"/contract.json"]).execution_enabled===false,"both original disabled switches remain false");
 need(output.files[".github/workflows/hia-main3777-adam-order-native16.yml"].includes('    if: "false"\n'),"workflow remains disabled");
 const result={schema:"heptatorch.adam-native16.roster-correction.complete-replay.v1",status:"PASS_COMPLETE_DISABLED_ROSTER_CORRECTION_REPLAY",
  source_checks:output.report.checks,loader_checks:checks.length,complete_checks:checks.slice().sort((a,b)=>a.label<b.label?-1:a.label>b.label?1:0),complete_source_result:id(raw),
  complete_production:production,complete_received_unique_inputs:[...seen.values()].sort((a,b)=>a.blob_sha.localeCompare(b.blob_sha)),
  original_draft_and_all_original_source_audits_preserved:true,old_derivation_not_reexecuted_in_this_delta:true,
  all_original_38_files_whole_equal:true,all_four_new_files_whole_equal:true,activation_enabled:false,
  Python_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
 return result;
}