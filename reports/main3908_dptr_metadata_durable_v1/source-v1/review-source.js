async function reviewDptrDurableSource(input) {
 "use strict";
 const by=Object.fromEntries(input.complete_sources.map(r=>[r.role,r]));
 const U=new Function(by.identity.raw)(),G=new Function(by.git.raw+";return gitBlobSha;")(),git=raw=>G(raw,U),parse=new Function(by.json.raw)();
 const UTF8=new Function(by.utf8.raw+";return createStrictUtf8;")()(),S=new Function(by.support.raw+";return createDptrMetadataSupport;")()(U,parse,UTF8,G);
 const checks=[],need=(v,m)=>{if(!v)throw Error("dptr durable SOURCE review: "+m);checks.push(m);};
 const same=(a,b)=>S.canonical(a)===S.canonical(b),cache=new Map(),readEvents=[];
 for(const r of [...input.complete_sources,...input.complete_host_sources]){
  need(r.pin.blob_sha!=="6c9febadc4d667c3be2fa36a3c4551e79854460e","original frozen log excluded from SOURCE input "+r.role);
  const actual=U.identity(r.raw);need(actual.bytes===r.pin.bytes&&actual.sha256===r.pin.sha256&&git(r.raw)===r.pin.blob_sha,"whole immutable SOURCE bytes "+r.role);
  const old=cache.get(r.pin.blob_sha);need(old===undefined||old===r.raw,"duplicate locator has exactly one complete body "+r.role);cache.set(r.pin.blob_sha,r.raw);
 }
 const manifest=S.parse(by.manifest.raw,"complete final manifest").value,configuration=S.parse(by.configuration.raw,"complete final configuration").value;
 const roster=S.parse(by.source_roster.raw,"all35 ordered reads").value,revision=S.parse(by.revisions.raw,"all exact source edits").value;
 need(manifest.programs.adapter.blob_sha===by.adapter.pin.blob_sha&&manifest.programs.runner.blob_sha===by.runner.pin.blob_sha&&manifest.bootstrap.blob_sha===by.bootstrap.pin.blob_sha,"final runner/adapter/bootstrap pins match manifest");
 for(const [role,p] of Object.entries(manifest.programs))need(by[role]&&same(U.identity(by[role].raw),{bytes:p.bytes,sha256:p.sha256})&&git(by[role].raw)===p.blob_sha,"all actual runtime dependency bytes "+role);
 need(manifest.base_IO_unchanged===true&&by.base_io.pin.blob_sha==="fcf6895c3a26fbf6e7ccaeebc5a8b8530ae9b5af","exact proven base durable IO is unmodified");
 need(manifest.programs.host_loader.blob_sha==="63daf4c55ee7c8ab0e5230148473c0688cf88af4"&&manifest.host_source_publication==="4a909ad458cfe429b901421fb3334befc47bc3d9","unchanged published complete host loader");
 need(configuration.source_read_roster.length===35&&roster.count===35&&roster.total_bytes===688371&&same(configuration.source_read_roster,roster.sources),"entire fixed35 source population and order");
 const completeReadPins=input.complete_host_sources.map(r=>r.pin);
 need(same(completeReadPins,configuration.source_read_roster),"all35 source rows entirely available and no original log");
 const derivationInput=S.parse(by.configuration_input.raw,"complete config derivation inputs").value;
 const derived=new Function(by.configuration_generator.raw+";return deriveDptrDurableConfiguration;")()(derivationInput,S,U,git);
 need(derived.configuration_raw===by.configuration.raw&&derived.source_roster_raw===by.source_roster.raw,"complete configuration and35 source roster regenerate byte for byte");
 for(const r of revision.complete_revisions){
  let raw=r.before;
  for(const e of r.edits){need(raw.slice(e.offset,e.offset+e.before.length)===e.before,"exact complete forward source range "+r.name);raw=raw.slice(0,e.offset)+e.after+raw.slice(e.offset+e.before.length);}
  need(raw===r.after,"entire forward source image "+r.name);
  for(const e of r.edits.slice().reverse()){need(raw.slice(e.offset,e.offset+e.after.length)===e.after,"exact complete inverse source range "+r.name);raw=raw.slice(0,e.offset)+e.before+raw.slice(e.offset+e.after.length);}
  need(raw===r.before,"entire inverse source image "+r.name);
 }
 const newBodies={adapter:by.adapter.raw,runner:by.runner.raw,fixture:by.fixture.raw,controls:by.controls.raw};
 for(const [role,last] of [["adapter","adapter-memory-edits"],["runner","runner-memory-edits"],["fixture","fixture-failure-edits"],["controls","controls-release-edits"]])need(revision.complete_revisions.find(r=>r.name===last).after===newBodies[role],"final complete revision afterimage "+role);
 const kinds=configuration.publication_plan.reduce((o,p)=>(o[p.kind]=(o[p.kind]||0)+1,o),{});
 need(kinds["complete-original-inventory"]===1&&kinds["complete-original-raw-part"]===25&&kinds["complete-original-file"]===22,"inventory25parts22whole sequence");
 need(configuration.maximum_raw_part_bytes===675000&&configuration.maximum_encoded_blob_bytes===1048576&&configuration.maximum_whole_file_bytes===2687657,"unaltered bounded binary storage limits");
 need(configuration.expected_empty_binary_paths.join(",")==="original-original-inline.stderr,original-original-inline.stdout","both zero-byte original files retained");
 const state=new Map(),tools={
  mcp__codex_apps__github_fetch_blob:async args=>{
   need(args.repository_full_name==="TrillionniumFoundation/HeptaTorch"&&args.blob_sha!=="6c9febadc4d667c3be2fa36a3c4551e79854460e","SOURCE replay read is in the pinned repository and excludes log");
   need(cache.has(args.blob_sha),"only a whole-verified immutable SOURCE cache body may be read");
   readEvents.push(args.blob_sha);return {isError:false,structuredContent:{sha:args.blob_sha,content:cache.get(args.blob_sha)},content:[{type:"text",text:"SOURCE_ONLY_WHOLE_VERIFIED_IMMUTABLE_BYTES"}]};
  },
  mcp__codex_apps__github_create_blob:async()=>{throw Error("SOURCE replay cannot create any START/GO/actual blob");}
 };
 const prepare=new Function(by.bootstrap.raw+";return prepareDptrMetadataDurableRoot;")();
 const runner=await prepare(by.manifest.pin,tools,{get:k=>state.get(k),set:(k,v)=>state.set(k,v)});
 const sourceResult=await runner.sourceOnly(),templates=runner.expectedControls();
 need(sourceResult.complete_source_count===35&&sourceResult.complete_source_bytes===688371&&sourceResult.actual_receiver_invocations===0&&sourceResult.original_log_reads===0,"source-only preparation reads35 and makes no receiver call");
 need(![...state.keys()].some(k=>k.includes(":actual-guard"))&&templates.runner_start===null,"SOURCE preparation creates no actual guard or complete runner START");
 const executionRow=input.complete_host_sources.find(r=>r.pin.role==="runtime/execution"),fixedRow=input.complete_host_sources.find(r=>r.pin.role==="fixed-inputs");
 const fixed=S.parse(fixedRow.raw,"complete unchanged host fixed input").value;
 const pureExecution=new Function(executionRow.raw+";return createDptrMetadataExecution;")()(S,U,fixed,Object.freeze({}),Object.freeze({}));
 const originalStart=pureExecution.expectedStart({profile_pin:configuration.profile,fixed_inputs_pin:configuration.fixed_inputs,bare_input_identity:configuration.bare_input_identity});
 need(same(templates.host_start,originalStart)&&pureExecution.localGuardSpent()===false,"pure expected START exactly matches unchanged host without invocation");
 need(templates.root_authorization.durable_io_binding.source_manifest.blob_sha===by.manifest.pin.blob_sha&&same(templates.root_authorization.durable_io_binding.complete_programs,manifest.programs),"prospective Root GO binds every exact runtime program and whole manifest");
 need(templates.root_authorization.prior_actual_attempt===null&&templates.root_authorization.durable_io_binding.cross_runtime_resume_permitted===false,"no implicit previous attempt or cross-runtime resume");
 const controlInput=Object.fromEntries(["identity","git","utf8","json","support","capture","adapter","base_io","fixture"].map(role=>[role,by[role].raw]));
 const tested=await new Function(by.controls.raw+";return reviewDptrMetadataDurableIO;")()(controlInput);
 need(tested.summary.status==="PASS_EXPLICIT_NON_NATIVE_IO_CONTROLS"&&tested.summary.all_real_Git_tools_used===false&&tested.summary.original_metadata_decoder_called===false,"complete explicit non-native IO controls only");
 function stackIndependent(v){
  if(v===null||typeof v!=="object")return v;
  if(Array.isArray(v))return v.map(stackIndependent);
  const out=Object.create(null);
  for(const [key,value] of Object.entries(v))out[key]=(key==="stack"||key==="complete_stack")&&typeof value==="string"?{complete_engine_stack_preserved_in_separate_diagnostics:true}:stackIndependent(value);
  return out;
 }
 const result={schema:"heptatorch.main3908.dptr-inline.complete-durable-IO-source-review.v1",status:"PASS_SOURCE_AND_EXPLICIT_NON_NATIVE_IO_CONTROLS_ONLY",
  source_check_count:checks.length,non_native_IO_check_count:tested.summary.check_count,complete_source_checks:checks,
  complete_non_native_IO_controls:tested.summary,complete_failure_diagnostic_values:stackIndependent(tested.complete_failure_diagnostics),
  complete_failure_engine_stacks_retained_separately:true,complete_source_only_preparation:sourceResult,
  complete_SOURCE_cache_read_order:readEvents,complete_fixed35_inputs:completeReadPins,
  complete_original_dptr_host_programs_unchanged:true,actual_START_created:false,actual_GO_created:false,original_log_read:false,original_metadata_decoder_called:false,
  native_executed:false,Torch_executed:false,refs_changed:false,actual_metadata_receipt:null,whole_project_status:"HOLD"};
 return {result,complete_original_non_native_failure_diagnostics:tested.complete_failure_diagnostics};
}