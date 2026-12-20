async function replayAbsFullIntegration(input, readBlobRawString, onPhase) {
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),N="tools/public_tensor_autograd_main3908_frontend_v1/",T="tests/public_tensor_autograd_main3908_frontend_v1/";
 function need(ok,label){if(!ok)throw Error("abs full source replay: "+label);}
 need(input.schema==="heptatorch.public.abs-integration-replay-inputs.v1"&&input.source_only===true,"exact immutable source input schema");
 const cache=new Map(),reads=[];
 async function seed(pin){const raw=await readBlobRawString(pin.blob_sha);need(typeof raw==="string","complete utility source");cache.set(pin.blob_sha,raw);return raw;}
 const identityRaw=await seed(input.identity_factory),U=new Function(identityRaw)();
 const utf8Raw=await seed(input.UTF8_factory),UTF8=new Function(utf8Raw+"\nreturn createStrictUtf8;")()();
 const gitRaw=await seed(input.Git_factory),G=new Function("return ("+gitRaw+");")()(UTF8);
 function exact(raw,pin,label){const b=UTF8.encode(raw),id=U.identity(b);need(id.bytes===pin.bytes&&id.sha256===pin.sha256&&G.gitBlob(b)===pin.blob_sha,"whole UTF8/SHA/Git "+label);}
 for(const [pin,role]of [[input.identity_factory,"identity"],[input.UTF8_factory,"UTF8"],[input.Git_factory,"Git"]]){
  exact(cache.get(pin.blob_sha),pin,role);reads.push({ordinal:reads.length,role,blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256});
 }
 async function read(pin,role){
  need(pin&&/^[0-9a-f]{40}$/.test(pin.blob_sha)&&Number.isSafeInteger(pin.bytes)&&pin.bytes>0&&/^[0-9a-f]{64}$/.test(pin.sha256),"exact input locator "+role);
  if(cache.has(pin.blob_sha)){const raw=cache.get(pin.blob_sha),id=U.identity(raw);need(id.bytes===pin.bytes&&id.sha256===pin.sha256,"cached identity "+role);return raw;}
  const raw=await readBlobRawString(pin.blob_sha);need(typeof raw==="string","complete raw "+role);exact(raw,pin,role);
  cache.set(pin.blob_sha,raw);reads.push({ordinal:reads.length,role,blob_sha:pin.blob_sha,bytes:pin.bytes,sha256:pin.sha256});return raw;
 }
 const warningReady=JSON.parse(await read(input.complete_warning_parent_ready,"warning-parent-ready")),warningRoster=JSON.parse(await read(input.complete_warning_parent_roster,"warning-parent-roster"));
 need(same(warningReady.production_roster,input.complete_warning_parent_roster),"warning Ready joins exact complete roster");
 need(warningReady.required_current_before_publication==="536caffa5d1ca10e1e19f432e3444b4488d64042"&&warningRoster.required_current_before_publication===warningReady.required_current_before_publication,"exact published Neg parent");
 await read(input.complete_component_ready,"abs-component-ready");await read(input.complete_component_roster,"abs-component-roster");
 const parent={};for(const [path,pin]of Object.entries(input.complete_parent_sources))parent[path]=await read(pin,"parent:"+path);
 for(const row of warningRoster.files){if(!(row.path in parent))continue;const p=input.complete_parent_sources[row.path];need(row.blob_sha===p.blob_sha&&row.bytes===p.bytes&&row.sha256===p.sha256,"exact warning afterimage parent "+row.path);}
 if(onPhase)await onPhase({phase:"complete-fixed-parents",files:Object.keys(parent).length,unique_reads:reads.length});
 const aSource=await read(input.phase_A_generator,"phase-A-generator"),aInput=JSON.parse(await read(input.phase_A_input,"phase-A-input"));
 const a=new Function("return ("+aSource+");")()(aInput,U),aRaw=JSON.stringify(a,null,2)+"\n";
 need(aRaw===await read(input.complete_expected_phase_A_result,"complete-phase-A-result"),"whole phase-A generator output exact");
 if(onPhase)await onPhase({phase:"phase-A-complete",files:Object.keys(a.files).length,unique_reads:reads.length});
 const storage=JSON.parse(await read(input.lineage_storage_manifest,"lineage-storage-manifest")),sourceReader=await read(input.lineage_storage_reader,"lineage-storage-reader");
 const restored=await new Function("return ("+sourceReader+");")()(storage,async sha=>{
  const pin=storage.parts.find(p=>p.blob_sha===sha);need(!!pin,"only fixed bounded source pieces");return read(pin,"lineage-source-part:"+pin.ordinal);
 },U,UTF8,G);
 need(JSON.stringify(restored.receipt,null,2)+"\n"===await read(input.lineage_storage_receipt,"lineage-readback-receipt"),"whole original bounded readback receipt exact");
 need(restored.receipt.direct_large_blob_single_response_readback===false,"original single-response failure remains");
 exact(restored.raw,input.complete_production_sources[N+"source-derivations.json"],"whole logical lineage production");
 const current={};for(const [path,pin]of Object.entries(input.complete_production_sources))current[path]=path===N+"source-derivations.json"?restored.raw:await read(pin,"current:"+path);
 const bSource=await read(input.phase_B_generator,"phase-B-generator"),b=new Function("return ("+bSource+");")()({complete_parent_sources:parent,complete_phase_A:a},U);
 need(Object.keys(b.files).length===25&&same(Object.keys(b.files).sort(),Object.keys(input.complete_production_sources).sort()),"all25 production names and order");
 for(const [path,raw]of Object.entries(b.files))need(raw===current[path],"whole frozen afterimage "+path);
 if(onPhase)await onPhase({phase:"phase-B-complete",files:25,unique_reads:reads.length});
 const m=JSON.parse(await read(input.complete_metadata_derivations_storage,"complete-metadata-ledger-storage"));
 need(m.schema==="heptatorch.abs.complete-metadata-derivations-storage.v1"&&m.max_piece_bytes===900000&&m.parts.length===8&&m.whole_Git_blob_created===false,"complete metadata ledger storage scope");
 const pieces=[];let bytes=0,characters=0;
 for(let ordinal=0;ordinal<m.parts.length;ordinal++){
  const pin=m.parts[ordinal];need(pin.ordinal===ordinal&&pin.byte_offset===bytes&&pin.character_offset===characters&&pin.characters===pin.character_end-pin.character_offset&&pin.bytes>0&&pin.bytes<=900000,"exact contiguous ledger range "+ordinal);
  const raw=await read(pin,"metadata-ledger-part:"+ordinal);need(raw.length===pin.characters,"complete ledger characters "+ordinal);
  pieces.push(raw);bytes+=pin.bytes;characters+=raw.length;
 }
 const ledgerRaw=pieces.join(""),ledgerIdentity=U.identity(ledgerRaw);
 need(bytes===m.whole.bytes&&characters===m.whole_characters&&ledgerIdentity.bytes===m.whole.bytes&&ledgerIdentity.sha256===m.whole.sha256,"all complete metadata edit text reassembled");
 const metadata=Object.fromEntries(Object.entries(b.complete_file_derivations).filter(([path])=>!(path in a.complete_file_derivations)));
 const generated=JSON.stringify({schema:"heptatorch.abs.complete-metadata-derivations.v1",complete_file_derivations:metadata,files:Object.keys(metadata).length,complete_edits:Object.values(metadata).reduce((n,d)=>n+d.complete_edits.length,0),all_complete_before_and_after_edit_text_retained:true},null,2)+"\n";
 need(generated===ledgerRaw,"all8 whole metadata derivations and complete before/after text exact");
 const repair=JSON.parse(await read(input.abs_guard_pair_shape_repair,"preserved-guard-source-pair-shape-repair")),e=repair.complete_edit;
 need(repair.scope==="SOURCE_ONLY_BEFORE_ANY_PYTHON_EXECUTION"&&repair.Python_executed===false&&repair.complete_after===current[T+"abs_source.py"],"original author source repair scope and whole result");
 need(repair.complete_before.slice(e.offset,e.offset+e.before.length)===e.before&&repair.complete_after.slice(e.offset,e.offset+e.after.length)===e.after,"exact original repair spans");
 need(repair.complete_before.slice(0,e.offset)+e.after+repair.complete_before.slice(e.offset+e.before.length)===repair.complete_after&&repair.complete_after.slice(0,e.offset)+e.before+repair.complete_after.slice(e.offset+e.after.length)===repair.complete_before,"whole original repair forward and inverse");
 const failure=JSON.parse(await read(input.original_lineage_readback_failure,"preserved-large-response-failure"));
 need(failure.whole_remote_readback_completed===false&&failure.create_repeated===false&&failure.expected.blob_sha===storage.whole.blob_sha,"complete original storage failure preserved");
 const baseline=await read(input.complete_baseline,"original-baseline8"),reviewer=await read(input.complete_integration_reviewer,"complete-integration-reviewer");
 const reviewed=new Function("return ("+reviewer+");")()({complete_parent_sources:parent,complete_result:b,expected_parent_identities:input.complete_parent_sources,expected_production_identities:input.complete_production_sources,complete_baseline:baseline,baseline_identity:input.complete_baseline},U);
 need(JSON.stringify(reviewed,null,2)+"\n"===await read(input.complete_expected_review_result,"complete-original-review"),"whole604-check review result exact");
 if(onPhase)await onPhase({phase:"complete-source-review",checks:reviewed.checks,unique_reads:reads.length});
 return {schema:"heptatorch.public.abs-complete-integration-fresh-replay.v1",status:"PASS_COMPLETE_ABS_INTEGRATION_FRESH_SOURCE_REPLAY_ONLY",
  complete_unique_blob_reads:reads,unique_blob_reads:reads.length,complete_read_bytes:reads.reduce((n,row)=>n+row.bytes,0),
  complete_parent_source_count:Object.keys(parent).length,complete_current_source_count:Object.keys(current).length,
  complete_phase_A_result:input.complete_expected_phase_A_result,complete_metadata_ledger:m.whole,complete_bounded_lineage_readback:restored.receipt,
  complete_current_production_roster:b.complete_production_roster,complete_source_review:reviewed,
  complete_original_large_response_failure_retained:true,large_lineage_direct_single_response_readback_claimed:false,
  component_HIA_and_fixture_math_replayed:false,CPython_executed:false,native_executed:false,Torch_executed:false,workflow_dispatched:false,refs_written:false};
}