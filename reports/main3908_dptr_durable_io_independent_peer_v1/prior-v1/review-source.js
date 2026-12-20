async function reviewDptrDurableSourceInterfaces(input,U,G){
 "use strict";
 const checks=[],need=(v,m)=>{if(!v)throw Error("Dptr independent IO peer: "+m);checks.push(m);};
 const sources=Object.create(null),pins=Object.create(null),git=raw=>G(raw,U);
 for(const row of input.complete_sources){
  need(!Object.hasOwn(sources,row.role),"unique whole source "+row.role);
  const id=U.identity(row.raw);
  need(id.bytes===row.pin.bytes&&id.sha256===row.pin.sha256&&git(row.raw)===row.pin.blob_sha,"entire source identity "+row.role);
  sources[row.role]=row.raw;pins[row.role]=row.pin;
 }
 const parse=new Function(sources.json)(),UTF8=new Function(sources.utf8+";return createStrictUtf8;")()();
 const S=new Function(sources.support+";return createDptrMetadataSupport;")()(U,parse,UTF8,G);
 const C=new Function(sources.capture+";return createDptrMetadataCaptureCodec;")()(U,parse);
 const same=(a,b)=>S.canonical(a)===S.canonical(b),clone=v=>C.unpack(C.pack(v));
 const manifest=S.parse(sources.manifest,"whole manifest").value,config=S.parse(sources.configuration,"whole configuration").value,roster=S.parse(sources.source_roster,"whole source roster").value;
 need(manifest.schema==="heptatorch.main3908.dptr-inline.durable-runner-source-manifest.v1","fixed manifest schema");
 const runtime=["identity","git","json","utf8","support","base_io","capture","adapter","runner","host_loader"];
 need(Object.keys(manifest.programs).sort().join(",")===runtime.slice().sort().join(","),"ten exact runtime roles");
 for(const role of runtime){
  const p=manifest.programs[role];need(p.blob_sha===pins[role].blob_sha&&p.bytes===pins[role].bytes&&p.sha256===pins[role].sha256,"complete manifest runtime link "+role);
 }
 for(const [key,role]of [["configuration","configuration"],["source_read_roster","source_roster"]]){
  const p=manifest[key];need(p.blob_sha===pins[role].blob_sha&&p.bytes===pins[role].bytes&&p.sha256===pins[role].sha256,"whole manifest metadata link "+role);
 }
 need(pins.base_io.blob_sha==="fcf6895c3a26fbf6e7ccaeebc5a8b8530ae9b5af","original base IO immutable");
 need(pins.host_loader.blob_sha==="63daf4c55ee7c8ab0e5230148473c0688cf88af4","original full host loader unchanged");
 need(pins["runtime/execution"].blob_sha==="4303222aaa0a58bc60c420e509e41895a37a6f26"&&pins["runtime/transport"].blob_sha==="c184d7abaf02f7b67b31ac3e47528ef9abdacee7","original execution and transport unchanged");
 need(config.host_source_publication==="4a909ad458cfe429b901421fb3334befc47bc3d9"&&manifest.host_source_publication===config.host_source_publication,"fixed actual host source publication");
 need(roster.count===35&&roster.sources.length===35&&roster.total_bytes===688371&&roster.original_log_excluded===true,"all35 source identities and688371 bytes");
 need(same(config.source_read_roster,roster.sources),"exact ordered35 source roster");
 need(new Set(roster.sources.map(r=>r.blob_sha)).size===35,"all35 immutable source locators unique");
 for(const [i,row]of roster.sources.entries()){
  need(row.blob_sha!==config.frozen_log.blob_sha,"source row "+i+" excludes frozen actual log");
  need(/^[0-9a-f]{40}$/.test(row.blob_sha)&&Number.isSafeInteger(row.bytes)&&row.bytes>=0&&row.bytes<=1048576&&/^[0-9a-f]{64}$/.test(row.sha256),"source row "+i+" complete bounded pin");
 }
 need(same(config.metadata_run,{run_id:50577550262,job_id:156063223818,head:"94e298b5d6efc00c36fc47bdf9d2c2642de398ee",attempt:1})&&config.metadata_workflow_id===460998830,"complete fixed metadata official tuple");
 need(config.frozen_log.blob_sha==="6c9febadc4d667c3be2fa36a3c4551e79854460e"&&config.frozen_log.bytes===584822&&config.frozen_log.sha256==="e93f609d3657adb5b40d6c69c520fff178422febe8ea0b876f4bf0ca787fc58c","whole fixed log descriptor only, not read");
 for(const [role,value]of [["configuration",config],["manifest",manifest]])
  for(const field of ["actual_START","actual_Root_authorization","actual_runner_START"])need(value[field]===null,role+" null "+field);
 const derive=new Function(sources.configuration_generator+";return deriveDptrDurableConfiguration;")();
 const inputConfig=JSON.parse(sources.configuration_input),derived=derive(inputConfig,S,U,git);
 need(derived.configuration_raw===sources.configuration&&derived.source_roster_raw===sources.source_roster,"pure complete configuration and35roster regenerate byte-for-byte");
 const fixed=S.parse(inputConfig.fixed.raw,"whole fixed input").value;
 need(fixed.expected_files.length===22&&fixed.expected_header_streams.length===26,"22 complete files and26 streams");
 let count=0,partCount=0,total=0,binary=0,empty=0;
 const plan=config.publication_plan;
 need(plan.length===48&&plan[0].kind==="complete-original-inventory"&&plan[0].bytes===16299,"one inventory plus25parts plus22whole publications");
 let at=1;
 for(const [ordinal,file]of fixed.expected_files.entries()){
  let offset=0;const expectedParts=[];
  for(const part of file.parts){
   const row=plan[at++];
   need(row.kind==="complete-original-raw-part"&&row.file_ordinal===ordinal&&row.file_path===file.path,"part "+partCount+" exact original file binding");
   need(row.bytes===part.raw_identity.bytes&&row.part.start===offset&&row.part.end===offset+row.bytes&&row.bytes<=675000,"part "+partCount+" exact contiguous bounded interval");
   need(same(row.identity,part.raw_identity)&&row.part.member===part.member&&row.part.role===part.role,"part "+partCount+" full raw identity/member/role");
   expectedParts.push({index:part.index,start:part.start,end:part.end,identity:part.raw_identity,storage_path:row.path});offset=part.end;partCount++;
  }
  const whole=plan[at++];
  need(whole.kind==="complete-original-file"&&whole.file_ordinal===ordinal&&whole.path===file.path&&whole.bytes===offset&&offset===file.bytes,"whole "+ordinal+" complete EOF/identity extent");
  need(same(whole.parts,expectedParts),"whole "+ordinal+" exact prior saved-part mapping");
  total+=file.bytes;if(!file.bytes)empty++;count++;
 }
 need(at===48&&count===22&&partCount===25&&total===3156234&&empty===2,"entire fixed publication census including two empty originals");
 need(config.maximum_raw_part_bytes===675000&&config.maximum_encoded_blob_bytes===1048576&&config.maximum_whole_file_bytes===2687657,"675k/1MiB/fixed maximum complete file bounds");
 need(config.maximum_total_captured_binary_bytes===2*(16299+2*total)&&config.maximum_total_captured_binary_bytes===12657534,"complete binary capture accounting includes both original and readback of inventory/parts/wholefiles");
 const revisions=JSON.parse(sources.revisions),revisionProof=[];
 for(const r of revisions.complete_revisions){
  let current=r.before;const steps=[];
  for(const [i,e]of r.edits.entries()){
   need(current.slice(e.offset,e.offset+e.before.length)===e.before,r.name+" edit "+i+" complete before");
   const before=U.identity(current);current=current.slice(0,e.offset)+e.after+current.slice(e.offset+e.before.length);
   steps.push({edit:e,before,after:U.identity(current)});
  }
  need(current===r.after,r.name+" complete forward");
  for(let i=r.edits.length-1;i>=0;i--){const e=r.edits[i];need(current.slice(e.offset,e.offset+e.after.length)===e.after,r.name+" inverse "+i);current=current.slice(0,e.offset)+e.before+current.slice(e.offset+e.after.length);}
  need(current===r.before,r.name+" entire inverse");
  revisionProof.push({name:r.name,complete_before_identity:U.identity(r.before),complete_after_identity:U.identity(r.after),steps});
 }
 need(revisionProof.length===7&&revisionProof.reduce((n,r)=>n+r.steps.length,0)===17,"all original seven revision layers and17 exact edits");
 const includes=(role,text,label)=>need(sources[role].includes(text),label);
 includes("adapter","S.same(p.receipt.complete_publication,prior.receipt","wholefile consumes nested host complete_publication");
 includes("adapter",'S.keys(p,["file_ordinal","file_path","index","start","end","identity","receipt"]',"all saved-part row fields retained");
 includes("adapter","const raw=await readPublished(prior.receipt)","wholefile independently reads exact saved part");
 includes("adapter",'large_whole_blob_created:false',"wholefile index does not create unbounded aggregate Git object");
 includes("adapter","bytes=new Uint8Array(core.identity.bytes)","only fixed bounded complete file assembled");
 includes("adapter","need(at===bytes.length","complete saved-parts final EOF");
 includes("adapter","need(identity.bytes<=16777216","complete captured record16MiB");
 includes("adapter","need(captures.length<256","capture population256");
 includes("adapter","captureRaws.set(key,raw);captures.push(row);binaryCaptureBytes+=added;","host capture raw stored before external state");
 includes("adapter","const packed=Capture.pack(value);fallback.set(key,packed);","complete IO value locally packed before external state");
 includes("adapter","retainOriginalIOFailure(key,value,packed);","primary IO retained before external state");
 includes("adapter","need(savedCaptureStorage!==null","release requires previously saved complete index");
 includes("adapter","S.same(storage,savedCaptureStorage","release exact complete storage receipt");
 includes("adapter","complete_capture_index:clone(storage.index)","released raw retains full immutable index");
 includes("adapter","captureRaws.delete(row.key)","explicit duplicate release");
 includes("adapter","readEvents.push({role:\"ORIGINAL_LOG_COMPLETE_REMOTE\"","one original full log event");
 includes("adapter",'need(admitted&&logReads===0',"log only once after source/control admission");
 includes("adapter",'claimSpent=true;',"actual local guard spent before any actual control read");
 includes("adapter",'old START/guard is retained and cannot be restarted',"existing local actual guard rejected");
 includes("adapter",'cross_runtime_resume_permitted:false',"no automatic cross-runtime continuation claim");
 includes("runtime/transport","receipt:saved","original transport retains complete host saved part receipt");
 includes("runtime/transport","complete_saved_parts:storedParts","original transport passes all saved-part rows");
 includes("runtime/execution","const result={path,identity,complete_publication:receipt,full_remote_byte_readback_verified:true}","original host wrapper shape matches adapter nested receipt");
 includes("runtime/execution","receipt=await io.publishOriginal(path,original.slice(),S.clone(details))","original arbitrary binary publication callback");
 includes("runtime/execution","const readback=await io.readPublished(receipt)","original complete remote readback callback");
 includes("runtime/execution",'readback instanceof Uint8Array',"original readback requires binary, not UTF8 text");
 includes("runtime/transport","raw_part_bytes===675000","original raw stream part size unchanged");
 includes("runtime/transport","maximumPayloadBytes:1048576,maximumEncodedCharacters:4194304","original strict12 raw/encoded limits unchanged");
 includes("runtime/transport","encoded<=4194304","inventory included in whole4MiB encoded budget");
 includes("bootstrap",'need(pin.blob_sha!==forbiddenLog',"bootstrap never reads actual log");
 includes("bootstrap","localState.push(row);","bootstrap complete pending value retained before state capture");
 includes("bootstrap","row.complete_tool_response=response;row.status=\"COMPLETE_RESPONSE_CAPTURED_LOCALLY\"","bootstrap complete response saved locally before external state");
 includes("bootstrap","complete_secondary_capture_error=err(secondary)","bootstrap secondary capture error distinct");
 includes("runner",'timer=setTimeout(()=>reject(Error("45 second immutable Git IO outcome unknown; no automatic retry")),45000)',"explicit bounded IO timeout preserves unknown outcome");
 const sourceOnly=sources.runner.slice(sources.runner.indexOf(" async function sourceOnly()"),sources.runner.indexOf(" async function execute(bindings)"));
 need(!sourceOnly.includes("loadHost(")&&!sourceOnly.includes("io.admit(")&&sourceOnly.includes("actual_receiver_invocations:0"),"source-only entry does not instantiate or run original host");
 const sequence=["const admission=await io.admit();","const loadHost=new Function(hostLoaderRaw","hostCalls++;","hostResult=await loadHost","complete-root-host-return-before-terminal-storage","await io.persistCaptured()","io.releaseCapturedCopies(captureStorage)","complete-root-return-before-caller-freeze"];
 let previous=-1;for(const s of sequence){const i=sources.runner.indexOf(s);need(i>previous,"actual runner exact sequencing "+s);previous=i;}
 includes("runner",'need(!invocationSpent,"one Root actual invocation; never repeat after failure");invocationSpent=true',"single invocation flag before validation/IO");
 includes("runner",'complete_local_state_fallback=io.stateRows()',"complete fallback on runner failure");
 includes("runner",'...io.captureValue(row.key)',"failure saves resident raw or exact released storage backpointer");
 need((sources.runner.match(/native_qualified:false,source_image_qualified:false,full_original_qualification:false,refs_changed:false/g)||[]).length===2,"success and failure both retain false qualification/refs");
 const Runner=new Function(sources.runner+";return createDptrMetadataRootRunner;")();
 const inert=()=>{throw Error("NON_NATIVE_SOURCE_ONLY_FORBIDDEN_EXECUTION");};
 const runner=Runner(S,U,git,C,inert,inert,sources.host_loader,manifest,pins.manifest,config,{mcp__codex_apps__github_fetch_blob:inert,mcp__codex_apps__github_create_blob:inert},{get:inert,set:inert},{NON_NATIVE_SOURCE_ONLY:true});
 const controls=runner.expectedControls();
 const Execution=new Function(sources["runtime/execution"]+";return createDptrMetadataExecution;")()(S,U,fixed,null,null);
 const context={profile_pin:config.profile,fixed_inputs_pin:config.fixed_inputs,bare_input_identity:config.bare_input_identity};
 need(same(controls.host_start,Execution.expectedStart(context)),"complete proposed host START matches original Execution expectedStart");
 need(controls.root_authorization.status==="GO_EXACTLY_ONCE_COMPLETE_METADATA"&&controls.root_authorization.prior_actual_attempt===null&&controls.root_authorization.actual_executor==="root","exact prospective Root authority and single first-attempt scope");
 need(controls.runner_start===null&&controls.templates_only_not_published===true,"source templates do not fabricate published START");
 need(same(controls.root_authorization.durable_io_binding.complete_programs,manifest.programs),"Root GO binds every exact adapter/runtime source");
 need(same(controls.root_authorization.durable_io_binding.source_manifest,pins.manifest),"Root GO binds complete source manifest");
 const controlPin=v=>({blob_sha:git(S.canonical(v)+"\n"),...U.identity(S.canonical(v)+"\n")});
 const proposed={host_start:controlPin(controls.host_start),root_authorization:controlPin(controls.root_authorization)},withRunner=runner.expectedControls(proposed);
 need(same(withRunner.runner_start.complete_host_START,proposed.host_start)&&same(withRunner.runner_start.complete_Root_authorization,proposed.root_authorization),"prospective runner START links complete host START and Root GO");
 need(withRunner.runner_start.cross_runtime_resume_permitted===false&&withRunner.runner_start.prior_actual_attempt===null,"runner START does not claim global cross-runtime lock");
 const captured={bytes:Uint8Array.from([0,255,128,254]),empty:new Uint8Array(0),physical:{exact_integer:"1797685553986579978"},decimal:{exact_decimal:"1.0000000000000001e-30"},bigint:1797685553986579978n,negative:-0,absent:undefined,raw:'{"st_ctime_ns":1797685553986579978}'};
 const packed=C.pack(captured),rendered=C.render(packed),restored=C.parse(rendered);
 need(restored.bytes instanceof Uint8Array&&restored.bytes.length===4&&restored.bytes[1]===255&&restored.bytes[2]===128,"arbitrary nonUTF8 bytes survive capture");
 need(restored.empty instanceof Uint8Array&&restored.empty.length===0,"empty original bytes survive capture");
 need(restored.physical.exact_integer===captured.physical.exact_integer&&restored.decimal.exact_decimal===captured.decimal.exact_decimal&&restored.raw===captured.raw,"all original unsafe integer/decimal/raw lexemes remain exact");
 need(restored.bigint===captured.bigint&&Object.is(restored.negative,-0)&&Object.hasOwn(restored,"absent")&&restored.absent===undefined,"all typed scalar distinctions preserved");
 return {schema:"heptatorch.main3908.dptr-durable-independent-source-core.v1",status:"PASS_COMPLETE_SOURCE_INTERFACES_WITH_TOOL_THROW_DELTA_REVIEW_REQUIRED",complete_checks:checks,check_count:checks.length,complete_source_roster:input.complete_sources.map(({role,pin})=>({role,...pin})),complete_original_revision_proof:revisionProof,complete_configuration_derivation:{configuration:derived.configuration,source_roster:derived.source_roster},complete_prospective_control_templates:controls,complete_prospective_runner_template:withRunner,complete_capture_example:{raw:rendered,identity:U.identity(rendered)},runtime_cross_process_guard_claimed:false,root_single_attempt_custody_remains_required:true,original_host_loader_invocations:0,original_frozen_log_reads:0,original_codec_calls:0,actual_START_publications:0,native_or_Torch_execution:false,refs_changed:false};
}