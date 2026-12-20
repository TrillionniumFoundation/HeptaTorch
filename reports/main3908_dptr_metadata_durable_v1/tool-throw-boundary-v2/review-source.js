async function reviewDptrToolThrowSource(input) {
 "use strict";
 const by=Object.fromEntries(input.complete_sources.map(r=>[r.role,r])),U=new Function(by.identity.raw)(),G=new Function(by.git.raw+";return gitBlobSha;")(),git=raw=>G(raw,U);
 const parse=new Function(by.json.raw)(),UTF8=new Function(by.utf8.raw+";return createStrictUtf8;")()(),S=new Function(by.support.raw+";return createDptrMetadataSupport;")()(U,parse,UTF8,G);
 const checks=[],need=(v,m)=>{if(!v)throw Error("Dptr tool-throw SOURCE: "+m);checks.push(m);},same=(a,b)=>S.canonical(a)===S.canonical(b),cache=new Map(),readEvents=[];
 function identityOnly(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
 for(const r of [...input.complete_sources,...input.complete_host_sources]){
  need(r.pin.blob_sha!=="6c9febadc4d667c3be2fa36a3c4551e79854460e","SOURCE excludes actual frozen log "+r.role);
  need(git(r.raw)===r.pin.blob_sha&&same(U.identity(r.raw),{bytes:r.pin.bytes,sha256:r.pin.sha256}),"complete immutable bytes "+r.role);
  need(!cache.has(r.pin.blob_sha)||cache.get(r.pin.blob_sha)===r.raw,"one complete raw per identity "+r.role);cache.set(r.pin.blob_sha,r.raw);
 }
 const json=role=>S.parse(by[role].raw,"complete "+role).value;
 const manifest=json("manifest"),prior=json("prior_manifest"),proof=json("proof"),config=json("configuration"),roster=json("source_roster"),parent=json("prior_ready"),oldRoster=json("prior_roster"),legacy=json("legacy_result"),nativeFailure=json("native_counterexample");
 need(parent.complete_durable_adapter.blob_sha===by.prior_adapter.pin.blob_sha&&parent.source_manifest.blob_sha===by.prior_manifest.pin.blob_sha,"immutable prior Ready still binds original failed adapter");
 need(oldRoster.files.length===24&&oldRoster.file_count===24,"complete original24 roster remains");
 need(nativeFailure!==null&&by.native_counterexample.pin.blob_sha==="b0d5a5e6259041b691df525139c6170e00faf35a","entire independent null-GET counterexample retained");
 let edited=0;
 for(const r of proof.complete_revisions){
  let raw=r.before;
  for(const e of r.edits){need(raw.slice(e.offset,e.offset+e.before.length)===e.before,"whole forward edit "+r.name);raw=raw.slice(0,e.offset)+e.after+raw.slice(e.offset+e.before.length);edited++;}
  need(raw===r.after,"complete afterimage "+r.name);
  for(const e of r.edits.slice().reverse()){need(raw.slice(e.offset,e.offset+e.after.length)===e.after,"whole inverse edit "+r.name);raw=raw.slice(0,e.offset)+e.before+raw.slice(e.offset+e.after.length);}
  need(raw===r.before,"complete beforeimage "+r.name);
 }
 need(edited===9&&proof.edit_count===9&&proof.complete_revisions.length===6,"all six complete stages and nine precise edits");
 const rev=Object.fromEntries(proof.complete_revisions.map(r=>[r.name,r]));
 need(rev["adapter-record-before-external-capture"].before===by.prior_adapter.raw&&rev["adapter-record-before-external-capture"].after===rev["adapter-native-Error-stack-accessor"].before&&rev["adapter-native-Error-stack-accessor"].after===by.adapter.raw,"complete two-stage adapter chain");
 need(rev["legacy-control-original-exception-descriptor"].after===by.controls.raw&&rev["boundary-control-wrapper-location"].after===by.tool_throw_controls.raw,"both final complete control programs");
 need(rev["complete-manifest-exact-pin-cascade"].before===by.prior_manifest.raw&&rev["complete-manifest-exact-pin-cascade"].after===by.manifest.raw&&rev["complete-README-append-only"].after===by.readme.raw,"whole manifest and README final bytes");
 for(const [role,p]of Object.entries(manifest.programs)){
  need(by[role]&&same(identityOnly(p),identityOnly(by[role].pin)),"every current runtime pin "+role);
  if(role!=="adapter")need(same(p,prior.programs[role]),"unchanged entire runtime source locator "+role);
 }
 const expected=S.parse(by.prior_manifest.raw,"independent exact prior manifest").value;
 expected.programs.adapter={...expected.programs.adapter,...identityOnly(by.adapter.pin)};
 expected.complete_non_native_controls={...expected.complete_non_native_controls,...identityOnly(by.controls.pin)};
 expected.complete_tool_throw_controls={path:"tools/host_receivers/main3908_dptr_metadata_durable_v1/check-tool-throws.js",...identityOnly(by.tool_throw_controls.pin)};
 expected.complete_original_tool_throw_values_retained_before_external_capture=true;expected.base_IO_tool_exceptions_normalized_with_distinct_wrapper=true;
 need(same(expected,manifest),"only declared manifest pins and tool-throw declarations changed");
 need(manifest.base_IO_unchanged&&by.base_io.pin.blob_sha==="fcf6895c3a26fbf6e7ccaeebc5a8b8530ae9b5af"&&same(manifest.bootstrap,prior.bootstrap),"base and complete Root bootstrap remain unchanged");
 need(config.source_read_roster.length===35&&same(config.source_read_roster,roster.sources)&&same(input.complete_host_sources.map(r=>r.pin),roster.sources)&&roster.total_bytes===688371,"all35 unchanged original source bytes and order");
 need(config.publication_plan.length===48&&config.publication_plan.filter(r=>r.kind==="complete-original-raw-part").length===25&&config.maximum_raw_part_bytes===675000&&config.maximum_encoded_blob_bytes===1048576&&config.maximum_whole_file_bytes===2687657,"all original storage counts and bounds unchanged");
 need(legacy.schema==="heptatorch.main3908.dptr-inline.reexecuted-binary-controls.v2"&&legacy.complete_summary.check_count===132&&legacy.complete_summary.status==="PASS_EXPLICIT_NON_NATIVE_IO_CONTROLS"&&legacy.current_adapter.blob_sha===by.adapter.pin.blob_sha&&legacy.current_controls.blob_sha===by.controls.pin.blob_sha,"complete author reexecution of132 current binary controls is retained");
 need(legacy.complete_summary.all_real_Git_tools_used===false&&legacy.complete_summary.original_metadata_decoder_called===false,"stored132 result is explicit non-native evidence only");
 const memory=new Map(),tools={mcp__codex_apps__github_fetch_blob:async a=>{
  need(a.repository_full_name==="TrillionniumFoundation/HeptaTorch"&&a.blob_sha!=="6c9febadc4d667c3be2fa36a3c4551e79854460e"&&cache.has(a.blob_sha),"SOURCE bootstrap only whole-verified current sources");
  readEvents.push(a.blob_sha);return {isError:false,structuredContent:{sha:a.blob_sha,content:cache.get(a.blob_sha)},content:[{type:"text",text:"SOURCE_ONLY_COMPLETE_VERIFIED_BYTES"}]};
 },mcp__codex_apps__github_create_blob:async()=>{throw Error("SOURCE_ONLY_NO_ACTUAL_CREATES");}};
 const runner=await new Function(by.bootstrap.raw+";return prepareDptrMetadataDurableRoot;")()(by.manifest.pin,tools,{get:k=>memory.get(k),set:(k,v)=>memory.set(k,v)});
 const prepared=await runner.sourceOnly(),prospective=runner.expectedControls();
 need(prepared.complete_source_count===35&&prepared.complete_source_bytes===688371&&prepared.actual_receiver_invocations===0&&prepared.original_log_reads===0,"unchanged Root entry loads current adapter and35 sources without execution");
 need(prospective.runner_start===null&&same(prospective.root_authorization.durable_io_binding.complete_programs,manifest.programs)&&prospective.root_authorization.durable_io_binding.source_manifest.blob_sha===by.manifest.pin.blob_sha,"future separate Root GO binds corrected complete manifest");
 need(![...memory.keys()].some(k=>k.includes(":actual-guard")),"SOURCE bootstrap creates no actual guard");
 const tested=await new Function(by.tool_throw_controls.raw+";return reviewDptrRecordedToolThrows;")()(Object.fromEntries(["identity","git","json","utf8","support","capture","adapter","base_io"].map(k=>[k,by[k].raw])));
 need(tested.result.check_count===96&&tested.result.complete_cases.length===12&&tested.result.real_tools_called===false&&tested.result.metadata_decoder_called===false,"all96 new non-native checks and12 precise failure scenarios");
 return {result:{schema:"heptatorch.main3908.dptr-inline.tool-throw-source-followup-result.v1",status:"PASS_SOURCE_AND_NON_NATIVE_TOOL_THROW_BOUNDARY_ONLY",
  source_check_count:checks.length,complete_source_checks:checks,complete_tool_throw_controls:tested.result,
  prior_complete_SOURCE_ready:by.prior_ready.pin,prior_complete_SOURCE_result:parent.complete_source_result,
  complete_current132_control_result:by.legacy_result.pin,current132_controls_reexecuted_by_this_reviewer:false,
  complete_current_manifest:by.manifest.pin,complete_current_adapter:by.adapter.pin,complete_prospective_control_templates:prospective,
  complete_SOURCE_bootstrap:prepared,complete_cache_read_order:readEvents,complete_original_failure:by.native_counterexample.pin,
  complete_failure_engine_stacks_retained_separately:true,actual_START:null,actual_GO:null,actual_log_read:false,metadata_decoder_called:false,native_executed:false,Torch_executed:false,refs_changed:false,whole_project_status:"HOLD"},
  complete_cases_with_engine_stacks:tested.complete_cases_with_engine_stacks};
}