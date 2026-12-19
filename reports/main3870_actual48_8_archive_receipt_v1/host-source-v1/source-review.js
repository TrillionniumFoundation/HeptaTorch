async function reviewMain3870Original840Source(input,U){
 "use strict";
 const checks=[],refusals=[],controls=[];
 function check(ok,label){if(!ok)throw Error("fixed840 finite source review: "+label);checks.push(label);}
 function same(a,b){return a.bytes===b.bytes&&a.sha256===b.sha256;}
 const exInput=input.execution_input,raw=input.complete_executor_source,bundle=JSON.parse(exInput.complete_source_bundle.raw);
 const S=new Function(exInput.complete_sources.support.raw+"\nreturn createMain3870Original840Support;")()(U,bundle);
 const R=new Function(exInput.complete_sources.receiver.raw+"\nreturn createMain3870Original840Receiver;")()(S);
 const E=new Function(raw+"\nreturn createMain3870Original840DurableExecutor;")()(exInput,U);
 const reader=new Function(exInput.complete_sources.stored_reader.raw+"\nreturn createMain3870Original840StoredReader;")()(S);
 const src=bundle.complete_sources,receiver=exInput.complete_sources.receiver.raw,support=exInput.complete_sources.support.raw,stored=exInput.complete_sources.stored_reader.raw;
 check(S.sourceAdmission.status==="PASS_FIXED840_HOST_SOURCES_AND_OFFICIAL_METADATA_ONLY"&&S.sourceAdmission.checks===1207,"complete frozen source and official metadata admission");
 check(S.sourceAdmission.original_byte_payloads_decoded===false&&S.sourceAdmission.original_application_semantics_recomputed===false,"source admission makes no decoded or semantic claim");
 check(S.fixed.expected_actual_receipt_status==="PASS_COMPLETE_ORIGINAL840_APPLICATION_BYTES_ONLY"&&S.fixed.actual_receipt_status===null,"defined successful transport output status remains distinct from pending actual receipt");
 check(Object.keys(R).join(",")==="receive,bindMetadata,checkRange,metadataNames","one narrow original840 receiver API");
 check(Object.keys(E).join(",")==="execute,planStorage,splitUTF8,accountCapture,captureLimits,outputNamespace,sessionPrefix","one fixed capture/persist executor API");
 check(typeof reader.open==="function","independent complete stored-file reader API");
 check(R.metadataNames.length===22&&new Set(R.metadataNames).size===22,"exact22 metadata names");
 const producerPaths=/paths = (\[[\s\S]+?\])\n    paths \+=/.exec(src["receive.py"]);check(!!producerPaths,"full original metadata literal present");
 for(const name of R.metadataNames.slice(0,14))check(producerPaths[1].includes('"'+name+'"'),"complete original metadata source path "+name);
 for(const phase of ["before","after"])for(const name of ["run","jobs","artifacts","artifact"])check(R.metadataNames.includes("official/"+phase+"/"+name+".json"),"all complete original before/after official sources "+phase+"/"+name);
 for(const [name,text]of [["support",support],["receiver",receiver],["executor",raw],["stored_reader",stored]])check(!/\b(?:fetch|XMLHttpRequest|require)\s*\(\s*["'](?:http|child_process)/.test(text),"no hidden network/process execution in "+name);
 check(!receiver.includes("tools.")&&!receiver.includes("create_blob")&&!receiver.includes("Git")&&!receiver.includes("io."),"decoder has no Git/tool IO");
 check(raw.includes('state.phase="CAPTURED_COMPLETE_RESULT"')&&raw.indexOf('session.store(KEY+"events/"+ordinal,event)')<raw.indexOf('state.events.push('),"complete callback event stored before capture index advances");
 check(raw.includes('const result=await receiver.receive')&&raw.indexOf('phase="PLANNING_STORAGE"')>raw.indexOf('const captured=session.load(KEY+"events/"+state.complete_result_event).result'),"full result captured and matched before any result storage planning");
 check(raw.includes('session.store(KEY+"complete-persistence-plan",plan)')&&raw.indexOf('phase="PERSISTING"')>raw.indexOf('session.store(KEY+"complete-persistence-plan",plan)'),"all exact persistence values captured before remote persistence");
 check(raw.includes('if(prior){')&&raw.includes('"read-only probe "+row.pin.blob_sha')&&raw.includes('"prior complete/unknown write independently recovered in full; never blindly recreate"'),"uncertain and completed immutable writes are probed read-only");
 check(raw.includes('explicit_execution_mode:"decode-and-persist"')&&!raw.includes('explicit_execution_mode:mode'),"terminal identity remains stable on explicit storage-only continuation");
 check(raw.includes('mode==="persist-captured-only"')&&raw.includes('state.receiver_calls===1&&state.phase==="CAPTURED_COMPLETE_RESULT"'),"storage continuation cannot replay the archive");
 check(raw.includes('MAX=675000,IO_MS=45000')&&raw.includes('output.every(x=>x.pin.bytes<=MAX)'),"every output body and index bounded to675000 UTF8 bytes; IO45seconds");
 check(raw.includes('require(!state&&!session.load(KEY+"START")'),"one explicit execution namespace guard");
 check(raw.includes('receiver_calls:state.receiver_calls')&&raw.includes('blind_mutating_retries:0'),"actual single decoder and no blind mutating retry reported separately");
 check(raw.includes('text+=e.encoded')&&!raw.includes("deflate")&&!raw.includes("compress("),"storage retains exact original encoded strings without new compression");
 check(stored.includes('S.codec.inflateZlib(compressed,stream.complete_identity.bytes)')&&stored.includes('whole.finish()'),"stored reader verifies bounded original zlib and whole-file SHA");
 check(stored.includes('same(U.identity(bytes),before,"consumer did not mutate restored original range")'),"stored range callback cannot alter independently checked bytes");
 check(receiver.includes('S.strict.decodeChunks')&&support.includes("createShort32FailureReceiver")&&same(U.identity(bundle.complete_dependency_sources.strictChunks),S.fixed.dependencies.strictChunks),"whole original strict12-field decoder reused unchanged");
 check(bundle.complete_dependency_sources.strictChunks.includes('log.replace(/^\\uFEFF(?=[0-9]{4}-[0-9]{2}-[0-9]{2}T\\S+Z )/gm, "")'),"original decoder already has the single timestamp-prefix BOM rule");
 check(S.fixed.exact_BOM_prefix_rows.length===2&&S.fixed.exact_BOM_prefix_rows.map(x=>x.line).join(",")==="539,668","only the two independently observed original BOM lines selected");
 check(support.includes('equal(bom,expected')&&!receiver.includes('.replace(/'),"host verifies exact BOM prefix census; no payload normalization");
 for(const [needle,label]of [
  ['complete_files:files,complete_original_file_count:files.length','full original window document structure'],
  ['equal(document,expected','every original window document field'],
  ['file.path===S.selectedPaths[file.ordinal]','every one of840 exact selected names'],
  ['file.ordinal===completeFiles.length','all file ordinals contiguous'],
  ['file.parts.length===Math.max(1,Math.ceil(file.identity.bytes/L.maximum_part_bytes))','all deterministic original parts including empty files'],
  ['part.end_exclusive===Math.min(total,at+L.maximum_part_bytes)','exact900000-byte intervals'],
  ['same(hash.finish(),file.identity','whole original file hash, not fragment hash'],
  ['same(U.identity(rendered),descriptor.complete_stream_file','entire original canonical JSONL stream identity'],
  ['equal([...new Set(log.chunks.map','no unconsumed window streams'],
  ['complete_stream_receipts:streamReceipts','all complete per-stream evidence retained'],
  ['original_window2_finalization_failure_preserved:true','original failed finalization preserved'],
  ['host_independently_received_original_ZIP:false','host does not claim complete ZIP read'],
  ['host_independently_received_entire_TAR:false','host does not claim entire TAR read'],
  ['original_application_semantics_recomputed:false','transport does not claim numeric qualification'],
  ['original_full_report_links:originalRelationship','entire original relationship report including UNKNOWN'],
  ['complete_case_file_count:784','all112 cases times7 original files'],
  ['complete_context_file_count:56','all56 full context/reference files']
 ])check(receiver.includes(needle),label);
 const declared=S.fixed.expected_census;
 check(declared.window_chunks+declared.metadata_chunks===1336&&declared.window_streams+declared.metadata_streams===930,"actual total1336 chunks and930 streams");
 check(declared.window_encoded_characters+declared.metadata_encoded_characters===10441084,"all actual original encoded characters");
 check(S.official["run.json"].conclusion==="failure"&&S.official["jobs.json"].jobs.filter(x=>x.conclusion==="failure").length===1,"terminal run failure and sole original window2 job failure retained");
 const failure=S.index.complete_window_stdout[2].original_finalization;
 check(failure.status==="FAIL_OR_INCOMPLETE_FINALIZATION"&&failure.complete_failure.endsWith("urllib.error.HTTPError: HTTP Error 404: Not Found\n"),"whole original window2 finalization404 preserved");
 check(S.official["artifacts.json"].artifacts.some(x=>x.id===17320930958),"independent later artifact page includes uploaded window2 artifact");
 check(receiver.includes('sourceInputCount:Object.keys(expectedInputs).length')&&receiver.includes('equal(Object.keys(inputs).sort(),Object.keys(expectedInputs).sort()'),"all original producer inputs exactly reconstructed");
 check(receiver.includes('physical(row.stat,pin.bytes')&&receiver.includes('physical(file.extracted_physical,file.identity.bytes'),"original and extracted physical rows remain distinct and complete");
 check(receiver.includes('equal(selection,{schema:')&&receiver.includes('equal(diag,{schema:'),"entire logical selection and manifest-only diagnostic independently reconstructed");
 check(receiver.includes('equal(sp,rowOne(log.records')&&receiver.includes('equal(custody,{schema:'),"complete source report and original official before/after custody bind");
 check(receiver.includes('metadata=null;prepare=null')&&!receiver.includes("Uint8Array(112578843)"),"release prepare DOM and avoid entire112MB raw application buffer");
 const rev=input.complete_executor_revisions;let current=rev.complete_original_source;
 check(same(U.identity(current),rev.edits[0].input),"whole original executor draft retained");
 for(const e of rev.edits){check(same(U.identity(current),e.input),"complete executor edit input "+e.index);check(current.indexOf(e.before)===e.character_offset&&current.indexOf(e.before,e.character_offset+1)<0,"unique whole executor edit "+e.index);const next=current.replace(e.before,e.after);check(same(U.identity(next),e.output),"whole executor edit output "+e.index);check(next.replace(e.after,e.before)===current&&next.slice(0,e.character_offset)+e.before+next.slice(e.character_offset+e.after.length)===current,"complete global/coordinate inverses "+e.index);current=next;}
 check(current===raw&&current===rev.complete_final_source,"all final executor bytes equal both explicit edits");
 for(const fixture of [{name:"empty",raw:""},{name:"ascii675001",raw:"x".repeat(675001)},{name:"multibyte-at-boundary",raw:"a".repeat(674999)+"€😀z"},{name:"two-complete-euro-boundaries",raw:"€".repeat(225001)}]){
  const pieces=E.splitUTF8(fixture.raw),before=U.identity(fixture.raw);check(pieces.map(x=>x.raw).join("")===fixture.raw,"new storage control full reconstruction "+fixture.name);let at=0;
  for(const p of pieces){check(p.index>=0&&p.start===at&&p.end_exclusive-p.start===p.identity.bytes&&p.identity.bytes<=675000&&same(U.identity(p.raw),p.identity),"new storage control complete interval "+fixture.name+"/"+p.index);at=p.end_exclusive;}
  check(at===before.bytes,"new storage control whole EOF "+fixture.name);
  controls.push({fixture:fixture.name,input:before,parts:pieces.map(({raw,...p})=>p),actual_archive:false});
 }
 function reject(label,operation){try{operation();throw Error("ACCEPTED");}catch(e){if(String(e.message)==="ACCEPTED")throw Error("source negative accepted: "+label);refusals.push({label,error:String(e),actual_archive:false});}}
 async function rejectAsync(label,operation){try{await operation();throw Error("ACCEPTED");}catch(e){if(String(e.message)==="ACCEPTED")throw Error("source negative accepted: "+label);refusals.push({label,error:String(e),actual_archive:false});}}
 let calls=0;const noIO={readBlobRaw:()=>{calls++;throw Error("unexpected IO");},createBlobUTF8:()=>{calls++;throw Error("unexpected IO");}},memory=new Map(),session={load:k=>memory.get(k),store:(k,v)=>memory.set(k,v)};
 await rejectAsync("unauthorized execution string before any input or mutating IO",()=>E.execute("decode-and-persist",noIO,session,"not-root-reviewed"));
 await rejectAsync("storage-only continuation cannot fabricate a captured result",()=>E.execute("persist-captured-only",noIO,session,"ROOT_REVIEWED_FIXED840_SINGLE_RECEIVE_V1"));
 check(calls===0,"both lifecycle refusals precede all IO and all archive decoding");
 check(E.captureLimits.maximum_events===1812&&E.captureLimits.maximum_serialized_callback_bytes===201326592&&E.captureLimits.maximum_one_serialized_callback_bytes===67108864,"explicit fixed callback counts and serialized-content bounds");
 check(E.captureLimits.maximum_original_encoded_characters===10441084&&E.captureLimits.maximum_metadata_raw_bytes===67108864&&E.captureLimits.maximum_index_raw_bytes===9437184,"separate exact encoded/metadata/index retained-content limits");
 check(Object.values(E.captureLimits.expected_kinds).reduce((a,b)=>a+b,0)===1812,"all original callback category counts sum exactly1812");
 check(raw.includes('function eventAt(row)')&&!raw.includes('state.events.map(row=>session.load('),"storage planner reloads one complete callback at a time");
 check(raw.includes('V8_heap_usage_not_measured:true'),"no false exact V8 heap measurement claim");
 const captured=E.accountCapture(null,{kind:"start",finite_source_control:true});
 check(captured.events===1&&captured.kinds.start===1&&captured.serialized_callback_bytes===U.identity(JSON.stringify({kind:"start",finite_source_control:true})).bytes,"new capture-accounting positive complete serialized identity");
 reject("unknown callback category",()=>E.accountCapture(null,{kind:"not-an-original-callback"}));
 reject("duplicate original start callback",()=>E.accountCapture(captured,{kind:"start"}));
 reject("total serialized callback content over192MiB",()=>E.accountCapture({...captured,serialized_callback_bytes:201326592},{kind:"original_stream",encoded:""}));
 reject("original encoded capture exceeds fixed10441084",()=>E.accountCapture({...captured,original_encoded_characters:10441084},{kind:"original_stream",encoded:"A"}));
 reject("complete metadata capture exceeds original64MiB",()=>E.accountCapture({...captured,metadata_raw_bytes:67108864},{kind:"complete_metadata_file",raw:"x"}));
 reject("whole index capture exceeds nine1MiB streams",()=>E.accountCapture({...captured,index_raw_bytes:9437184},{kind:"complete_window_index",raw:"x"}));

 const clone=x=>JSON.parse(JSON.stringify(x)),makeSupport=x=>new Function(exInput.complete_sources.support.raw+"\nreturn createMain3870Original840Support;")()(U,x);
 for(const name of ["maximum_member_bytes","maximum_selected_file_count","maximum_encoded_characters","maximum_part_bytes","maximum_original_stream_bytes","maximum_all_window_original_bytes"]){
  const changed=clone(bundle);changed.complete_profile.unchanged_limits[name]++;
  reject("changed original limit "+name,()=>makeSupport(changed));
 }
 for(const [name,mutate]of [
  ["changed receiving run conclusion",r=>{r.conclusion="success";}],
 ]){
  const changed=clone(bundle),r=JSON.parse(changed.complete_official_raw["run.json"]);mutate(r);const altered=JSON.stringify(r);changed.complete_official_raw["run.json"]=altered;Object.assign(changed.complete_profile.official_sources["run.json"],U.identity(altered));reject(name,()=>makeSupport(changed));
 }
 const base={index:0,start:0,end_exclusive:900000,member:"metadata-only-range-control",role:"source-control",identity:{bytes:900000,sha256:"0".repeat(64)},compressed_identity:{bytes:100,sha256:"1".repeat(64)},encoded_characters:136,chunk_count:1};
 check(R.checkRange(base,0,0,900001,true)===900000,"new range geometry control900000 exact first interval only");
 for(const [name,change]of [["wrong ordinal",{index:1}],["gap",{start:1}],["short nonfinal range",{end_exclusive:899999}],["oversized range",{end_exclusive:900001}],["wrong declared raw extent",{identity:{bytes:1,sha256:"0".repeat(64)}}]])reject("range geometry "+name,()=>R.checkRange({...base,...change},0,0,900001,true));
 return {schema:"heptatorch.main3870.original840.finite-host-source-review.v1",status:"PASS_FIXED840_COMPLETE_SOURCE_INTERFACES_AND_NEW_STORAGE_CONTROLS_ONLY",complete_source_admission:S.sourceAdmission,checks:checks.length,complete_checks:checks,refusal_count:refusals.length,complete_refusals:refusals,complete_new_storage_controls:controls,complete_source_files:Object.fromEntries(Object.entries(exInput.complete_sources).map(([name,row])=>[name,row.pin])),complete_executor:U.identity(raw),complete_executor_revisions:U.identity(JSON.stringify(rev,null,2)+"\n"),old_generic_codec_controls_reexecuted:false,original_logs_read_or_decoded:false,original840_receipt_invoked:false,original_ZIP_TAR_received:false,native_reexecuted:false,Torch_reexecuted:false,actual_qualification:"HOLD"};
}