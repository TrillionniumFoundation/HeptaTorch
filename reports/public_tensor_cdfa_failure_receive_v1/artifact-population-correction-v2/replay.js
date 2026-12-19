async function replayCorrectedCdfaReceiverReady(ready,readBlob,U){
 const cache=new Map(),received=new Map(),checks=[],need=(ok,label)=>{if(!ok)throw Error("cdfa corrected replay: "+label);checks.push(label)};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 async function read(sha){if(!cache.has(sha))cache.set(sha,Promise.resolve().then(()=>readBlob(sha)));return cache.get(sha);}
 async function get(pin){const raw=await read(pin.blob);if(typeof raw!=="string"||!same(U.identity(raw),{bytes:pin.bytes,sha256:pin.sha256}))throw Error("cdfa corrected replay: whole extra source "+pin.blob);received.set(pin.blob,{blob:pin.blob,...U.identity(raw),whole_readback:true});return raw;}
 const baseReplay=new Function("return ("+ready.complete_base_replay_source+");")();
 need(same(U.identity(ready.complete_base_replay_source),ready.base_replay_identity),"complete base replay source");
 const base=await baseReplay(ready,read,U);
 const [derivationRaw,defectRaw,previousRaw]=await Promise.all([get(ready.complete_correction_derivation),get(ready.recorded_source_defect),get(ready.previous_source_ready)]);
 const derivation=JSON.parse(derivationRaw),defect=JSON.parse(defectRaw),previous=JSON.parse(previousRaw);
 const inputRaw=await read(ready.complete_input.blob),input=JSON.parse(inputRaw),publication=JSON.parse(await read(ready.expected_publication.blob));
 need(defect.status==="SOURCE_FAILED_ORIGINAL_DRAFT_PRESERVED"&&defect.old_limited_source_check_passes_retained===true&&defect.archive_received===false,"old confirmed source defect remains preserved");
 need(derivation.complete_source_changes.length===7&&derivation.complete_production_changes.length===9,"complete seven source and nine production deltas");
 for(const row of [...derivation.complete_source_changes,...derivation.complete_production_changes]){
  if(row.kind==="add"){need(row.before===null&&same(U.identity(row.after),row.after_identity),"complete new source addition "+row.label);continue;}
  need(same(U.identity(row.complete_before),row.before_identity)&&same(U.identity(row.complete_after),row.after_identity),"full before and after "+row.label);
  need(row.complete_before.slice(row.offset_UTF16,row.offset_UTF16+row.before.length)===row.before&&row.complete_after.slice(row.offset_UTF16,row.offset_UTF16+row.after.length)===row.after,"exact delta coordinates "+row.label);
  need(row.complete_before.slice(0,row.offset_UTF16)+row.after+row.complete_before.slice(row.offset_UTF16+row.before.length)===row.complete_after,"full forward "+row.label);
  need(row.complete_after.slice(0,row.offset_UTF16)+row.before+row.complete_after.slice(row.offset_UTF16+row.after.length)===row.complete_before,"full inverse "+row.label);
 }
 const changes=derivation.complete_source_changes,restored=JSON.parse(inputRaw);
 restored.complete_composer=changes[0].complete_before;
 restored.complete_workflow_template=changes[2].complete_before;
 restored.complete_profile_READMEs.autograd=changes[3].complete_before;
 restored.complete_profile_READMEs.tensor=changes[4].complete_before;
 delete restored.complete_source_controls;
 need(same(U.identity(JSON.stringify(restored)),{bytes:previous.complete_input.bytes,sha256:previous.complete_input.sha256}),"entire original input restored including every untouched fixed source and contract");
 need(same(U.identity(changes[1].complete_before),{bytes:previous.assembler.bytes,sha256:previous.assembler.sha256})&&same(U.identity(changes[6].complete_before),{bytes:previous.reviewer.bytes,sha256:previous.reviewer.sha256}),"complete original assembler and reviewer identities");
 const oldFiles={...publication.complete_files};
 for(const row of derivation.complete_production_changes){
  if(row.kind==="add"){need(oldFiles[row.label]===row.after,"whole added production "+row.label);delete oldFiles[row.label];}
  else {need(oldFiles[row.label]===row.complete_after,"whole changed production "+row.label);oldFiles[row.label]=row.complete_before;}
 }
 const originalRosterRaw=await get(previous.production_roster),originalRoster=JSON.parse(originalRosterRaw);
 need(originalRoster.files.length===55&&Object.keys(oldFiles).length===55,"entire old 55-file population reconstructed");
 for(const row of originalRoster.files)need(same(U.identity(oldFiles[row.path]),{bytes:row.bytes,sha256:row.sha256}),"complete original production beforeimage "+row.path);
 need(base.source_check_count===480&&base.actual_new_receipts===null&&ready.actual_generated_Python_controls_executed===false,"hosted source result and unexecuted actual Python boundary");
 const all=new Map(base.complete_received_unique_inputs.map(x=>[x.blob,x]));for(const row of received.values())all.set(row.blob,row);
 const result={schema:"heptatorch.public.tensor-cdfa.artifact-correction-ready-replay.v1",status:"PASS_SOURCE_CORRECTION_ACTUAL_CPYTHON_CONTROLS_PENDING",complete_base_replay:base,complete_derivation:U.identity(derivationRaw),complete_defect:U.identity(defectRaw),complete_previous_ready:U.identity(previousRaw),complete_previous_roster:U.identity(originalRosterRaw),correction_check_count:checks.length,complete_correction_checks:checks,complete_received_unique_inputs:[...all.values()].sort((a,b)=>a.blob<b.blob?-1:a.blob>b.blob?1:0),old_source_failure_preserved:true,actual_generated_Python_controls_executed:false,required_controls_per_profile:{positive:1,refusals:10},archive_received:false,original_native_reexecuted:false,refs_written:false};
 if(ready.expected_fresh_replay&&!same(U.identity(JSON.stringify(result)),{bytes:ready.expected_fresh_replay.bytes,sha256:ready.expected_fresh_replay.sha256}))throw Error("cdfa corrected replay: complete fresh correction replay identity");
 return result;
}