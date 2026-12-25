
return async function review(IO,H) {
 const C={"fixed":{"capture":{"path":"continuation/actual_collector_terminal_recovery_v1/activation-v969/765ce98aebd4e467f5ce387bc544fb4a5847dc47/159929639920capture.json","blob_sha":"9912b102f970c4078a61f68b96c48f2bb91cc0c3","bytes":7957,"sha256":"4e53bbc6f62c76dedb1a1ab8b10df87989abcf174a70f67d4416bbb9c54e87a4"},"decoder":{"path":"continuation/actual_collector_terminal_recovery_v1/whole-binary-frame-v1/decode.js","blob_sha":"c68f14a0fbaecd5320ea9d30a325b64d85ce5265","bytes":4185,"sha256":"6f8ed4009b8f6f57a17681369bafbfbbf29a74e8ea6eb9e1950740bef5dd43b8"},"number":{"path":"continuation/actual_collector_terminal_recovery_v1/actual-power-source-v1/strict_number_json.js","blob_sha":"d71afe3c33ec76534d196951a98409513fd7d636","bytes":9309,"sha256":"be894ddb8320a2b4d0222e6bdc40cd6243896a34daa918e4d9e93451dba9846c"}},"workflow_input":{"blob_sha":"eadcd30761f6f2e4da6e9af7488832756de48270","bytes":113917,"path":"continuation/integrated_root_seed_profile_v1/actual-f64-v1/workflow-input.json","sha256":"6f51bfa974a410d22f2f03b1cc6bb7b04a58195d57f62273cebb6f4ccfb936d8"},"cases":{"blob_sha":"0e7c7995a148ef176d83c7976a3e38522d693ed7","bytes":13332,"path":"continuation/public_backward_retain_none_v1/native-v1/cases.py","sha256":"6918eb54889ad46afc5e19e95e51eda46f7c18ddfb8b14032c1b2cd2546ed1e1"},"programs":[{"path":"continuation/integrated_root_seed_profile_v1/native-f64-v1/native_backward.py","blob_sha":"f460cef6db5c1e02bc1446f8040af58266e845a6","bytes":72225,"sha256":"5e7531bd0cba75c3560fa9fe9acc6d724b1dc9dae3f6830199c361d39e2e06b2"},{"path":"continuation/integrated_root_seed_profile_v1/native-f64-v1/native-input.json","blob_sha":"59c3de58ecfbf721a6a8a3215b0aa8da35f441e9","bytes":3555,"sha256":"34f5bcfa9ff5f97edcd086bcfab4276a0a2f40598108610b80ed18fe0fccda87"},{"path":"continuation/integrated_root_seed_profile_v1/actual-f64-v1/run_workflow.py","blob_sha":"b3770df38fa26c949c45d3ebc86c3d2a2ca508f2","bytes":35730,"sha256":"17014fc1f232ad0e3d053f42ccc7906f3aa48050545f60cdc6e62640a174b783"}],"capture_expected":{"run":51734103577,"job":159929639920,"head":"765ce98aebd4e467f5ce387bc544fb4a5847dc47","job_name":"f64-leaf-version"},"native_case_ordinals":[0,1,2,3,4,5,11,12,14,15,16,17,18,19,25,26],"comparison_ordinals":{"a":[0,1,2,15,16,27],"b":[0,1,2,16,27]},"profile":"operator-inputs-gc-f64-root-seed-i64-power-heaviside-v1","source_runtime":{"blob_sha":"86c827b0aca6be4d5d16339d5561e58e693a7b3c","bytes":14699158,"sha256":"a6db68ebca65cdb42885885a1c56202950eebe3ef5c8f215fd11990d36dc6c12"},"binary":{"blob_sha":"ff71fd4839257ec9ab1445b3351c47aa10045fa2","bytes":16236544,"sha256":"108730aa4f4e899e5c0f3c610976f0e44ed6d0e217c634da9b77120c765bad15"},"prefix":"continuation/actual_collector_terminal_recovery_v1/actual-integrated86-F64-success-v1/peer-numeric-readback-v1/","smoke":{"path":"continuation/integrated_root_seed_profile_v1/python-v1/functional_smoke.py","blob_sha":"b71d28fe4cfc3f34ad9aebfa03d755d3807259ed","bytes":12044,"sha256":"f93fdb0efcf8d749c48f1d4d696e2b62d66d12e35e3c813143e0c969b2bf5f79"}};
 const checks=[],reads=[],bodies=new Map();
 function need(v,m){if(!v)throw Error("integrated86-observed: "+m);checks.push(m);}
 function canonical(v){if(Array.isArray(v))return v.map(canonical);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])]));return v;}
 function same(a,b){return JSON.stringify(canonical(a))===JSON.stringify(canonical(b));}
 function eq(a,b,m){need(same(a,b),m);}
 function id(v){return {blob_sha:v.blob_sha,bytes:v.bytes,sha256:v.sha256};}
 async function read(p){if(bodies.has(p.blob_sha))return bodies.get(p.blob_sha);const raw=await IO.read(p);eq(H.identity(raw),id(p),"whole immutable "+p.path);reads.push(p);bodies.set(p.blob_sha,raw);return raw;}
 const cr=await read(C.fixed.capture),dr=await read(C.fixed.decoder),nr=await read(C.fixed.number);
 const codec=Function(nr+";return createStoppedDiagnosticSourceDecoder")()(H),parse=raw=>codec.parseBody(raw);
 const capture=parse(cr).value;
 for(const k of ["run","job","head","job_name"])eq(capture[k],C.capture_expected[k],"actual capture "+k);
 eq(capture.log_GET_count,1,"existing sole capture GET count");eq(capture.original_job_conclusion,"success","captured job succeeded");
 eq(capture.original_run_conclusion,"success","captured run succeeded");eq(capture.original_failure_steps,[],"captured no failure steps");
 need(capture.qualification_claimed===false,"capture itself does not grant qualification");
 const manifest=parse(await read(capture.terminal.manifest)).value;
 eq(manifest.parts,capture.terminal.parts,"complete terminal part inventory");
 eq(manifest.whole_identity,capture.terminal.identity,"whole terminal pin in both original records");
 let offset=0,terminal="";for(let i=0;i<capture.terminal.parts.length;i++){const q=capture.terminal.parts[i];eq(q.ordinal,i,"part ordinal "+i);eq(q.byte_offset,offset,"part offset "+i);const raw=await read(q.pin);terminal+=raw;offset+=q.pin.bytes;}
 eq(H.identity(terminal),capture.terminal.identity,"whole six-part terminal rejoined");eq(offset,2230206,"complete terminal length");
 const decoded=Function(dr+";return decoderFactory")()(H).decode(terminal,"OWNED_LEAF");
 eq([decoded.rows.length,decoded.binary.length,decoded.indexes.length,decoded.missing.length],[200,6,117,17],"exact complete/index/missing populations");
 const rows=new Map(decoded.rows.map(x=>[x.role,x])),binary=new Map(decoded.binary.map(x=>[x.role,x]));
 const headerRows=[],headerLexemes=[],jsonLexemes=[],jsonValues=new Map(),jsonLines=new Map(),jsonKinds={};
 for(const original of terminal.split("\n")){
  const line=original.replace(/\x1b\[[0-9;]*m/g,"").replace(/^\ufeff?\d{4}-\d\d-\d\dT\S+Z /,""),m=/^OWNED_LEAF-(COMPLETE|PART|INDEX_ONLY|MISSING) (.*)$/.exec(line);
  if(!m)continue;const out=parse(m[2]);headerRows.push({kind:m[1],value:out.value});
  if(out.unsafe_integer_lexemes.length)headerLexemes.push({ordinal:headerRows.length-1,kind:m[1],role:out.value.role,lexemes:out.unsafe_integer_lexemes});
 }
 const headers=headerRows.filter(x=>x.kind!=="PART"),indexRows=headers.filter(x=>x.kind==="INDEX_ONLY"),missingRows=headers.filter(x=>x.kind==="MISSING");
 eq(headers.length,340,"all complete/index/missing roles retained");need(new Set(headers.map(x=>x.value.role)).size===340,"all emitted roles unique");
 eq(headerRows.filter(x=>x.kind==="PART").length,220,"all complete payload parts parsed with strict integer codec");
 for(const h of headers){
  const v=h.value;if(h.kind==="COMPLETE")eq(id((rows.get(v.role)||binary.get(v.role)).identity),v.identity,"strict complete identity "+v.role);
  if(h.kind==="INDEX_ONLY")need(v.complete_file_read===true&&v.complete_local_file_retained===true&&v.partial_payload_emitted===false,"INDEX_ONLY remains metadata "+v.role);
  if(h.kind==="MISSING")need(v.complete_file_retained===false,"MISSING remains absent "+v.role);
 }
 const jsonlNames=new Set(["profile-recovery-parent-runner.stdout","profile-recovery-driver-runner.stdout",...decoded.rows.filter(x=>x.role.endsWith("jsonl")).map(x=>x.role)]);
 for(const r of decoded.rows){
  const t=r.raw.trim();if(jsonlNames.has(r.role)){
   need(r.raw.endsWith("\n"),"complete JSON-lines newline "+r.role);
   const values=r.raw.trimEnd().split("\n").map((raw,line)=>{const out=parse(raw);if(out.unsafe_integer_lexemes.length)jsonLexemes.push({role:r.role,line,lexemes:out.unsafe_integer_lexemes});return out.value;});
   jsonLines.set(r.role,values);jsonKinds[r.role]="json-lines";continue;
  }
  if(t.startsWith("{")||t.startsWith("[")){const out=parse(r.raw);jsonValues.set(r.role,out.value);jsonKinds[r.role]="json";if(out.unsafe_integer_lexemes.length)jsonLexemes.push({role:r.role,lexemes:out.unsafe_integer_lexemes});}
  else jsonKinds[r.role]=r.raw.length?"whole-text":"empty";
 }
 eq(jsonValues.size,160,"all160 complete JSON documents parsed");eq(jsonLines.size,5,"all five existing JSON-line streams parsed");
 function val(role){need(jsonValues.has(role),"whole JSON available "+role);return jsonValues.get(role);}
 function rowid(role){need(rows.has(role)||binary.has(role),"whole bytes available "+role);return id((rows.get(role)||binary.get(role)).identity);}
 function indexed(role){const q=indexRows.find(x=>x.value.role===role);need(!!q,"only indexed bytes for "+role);return q.value;}
 function referencedIdentity(pin,role){eq(id(pin),rowid(role),"report pin matches complete role "+role);}
 const W=parse(await read(C.workflow_input)).value,casesRaw=await read(C.cases);
 const nativeRaw=await read(C.programs[0]),NI=parse(await read(C.programs[1])).value,workflowRaw=await read(C.programs[2]);
 eq(W.programs.native,C.programs[0],"actual native program bound by input");
 eq(W.inputs.native,C.programs[1],"actual native input bound");
 eq(W.programs.workflow,C.programs[2],"actual controller bound");
 eq(NI.cases,C.cases,"original finite case code bound");eq(NI.programs.native,C.programs[0],"native input names same program");
 eq(W.source_runtime,C.source_runtime,"fixed86 source aggregate identity");
 eq(W.source_counts,{blocks:43460,functions:4230,instructions:199786},"fixed86 source counts");
 eq(W.original_population,{cases:28,backward_attempts_each:46,original_None_refusals_each:2,cold_images:2},"fixed original population unchanged");
 eq([NI.case_count,NI.backward_attempts,NI.before_None_refusals],[28,46,2],"native input finite counts");
 need(casesRaw.includes('return {name: record[name] for name in ("case", "status", "snapshots", "steps")}'),"original complete comparable projection read");
 need(nativeRaw.includes('A.same(K.comparable(value), K.comparable(expected))')&&nativeRaw.includes('complete_comparable_equality=A.same(K.comparable(actual), K.comparable(expected))'),"original complete equality and observation writer read");
 need(nativeRaw.includes('str(error) == "retain_graph must be bool"')&&nativeRaw.includes('start == len(live.records) and memory_before.raw == memory_after.raw'),"original None before counterexample gate read");
 const report=val("workflow-report"),summary=val("workflow-summary"),context=val("current-job");
 eq(report.profile,C.profile,"workflow exact profile");eq(summary.profile,C.profile,"summary exact profile");
 eq(id(report.input),id(C.workflow_input),"actual workflow input pin");
 eq(report.current_job,context,"whole current context same as report");eq(val("installed-current-job"),context,"installation uses same original current context");
 eq(context.GITHUB_RUN_ID,String(C.capture_expected.run),"real run context");eq(context.GITHUB_SHA,C.capture_expected.head,"real head context");eq(context.GITHUB_JOB,C.capture_expected.job_name,"real job context");eq(context.GITHUB_RUN_ATTEMPT,"1","original attempt");
 eq([report.finite_case_count_each,report.backward_attempts_each,report.original_before_None_refusals_each],[28,46,2],"reported28/46/before2 scope");
 eq(report.status,"PASS_ACTUAL_F64_PRIVATE_LEAF_FIXED28_TWO_COLD","original nine-phase status");
 eq(summary.status,report.status,"summary status equals report");
 eq(report.native_failures,[],"no reported native failure");eq(report.retention_failures,[],"no reported retention failure");
 eq(report.native_image_qualified,{"native-a":true,"native-b":true},"reported per-image finite qualification");
 eq(report.native_image_observations,{"native-a":true,"native-b":true},"reported per-image observations");
 need(report.full_PyTorch_qualification===false&&report.historical_qualification_transferred===false,"whole PyTorch and history not granted");
 const phaseNames=["client-source","reference-source","runtime-controls","build","read","reference-prepare","actual-reference","native-a","native-b"];
 eq(report.phases.map(x=>x.label),phaseNames,"original nine actual phases");eq(report.phases.map(x=>x.seconds),[600,600,600,4200,600,2040,2040,600,600],"original phase bounds");
 const stopped=[],streamLimits=[];
 function checkReceipt(role,r){
  need(r.started===true&&r.exit_code===0&&r.forced_cleanup===false,"successful stopped receipt "+role);
  eq(r.cleanup_errors,[],"empty cleanup errors "+role);eq(r.running_descendants_after_cleanup,[],"no surviving tracked descendant "+role);
  need(r.stdout_EOF===true&&r.stderr_EOF===true,"both actual EOFs "+role);
  need(Array.isArray(r.argv)&&Array.isArray(r.tracked_processes)&&r.tracked_processes.length>0,"complete original process argv/tracking "+role);
  const names=role==="private-reference-child-json"?["private-reference-child-stdout","private-reference-child-stderr"]:[role.replace(/\.json$/,".stdout"),role.replace(/\.json$/,".stderr")];
  for(let i=0;i<2;i++){const name=names[i],kind=i?"stderr":"stdout",want={bytes:r[kind+"_bytes"],sha256:r[kind+"_sha256"]};
   if(rows.has(name)){const got=rowid(name);eq({bytes:got.bytes,sha256:got.sha256},want,"whole original stream "+name);}
   else{const got=indexed(name).fact.identity;eq({bytes:got.bytes,sha256:got.sha256},want,"indexed stream identity only "+name);streamLimits.push(name);}
  }
  stopped.push({role,identity:rowid(role),timeout_seconds:r.timeout_seconds,elapsed_seconds:r.elapsed_seconds,tracked_processes:r.tracked_processes.length,stdout_EOF:true,stderr_EOF:true,exit_code:0});
 }
 for(const [role,r]of jsonValues)if(r&&Array.isArray(r.argv)&&typeof r.started==="boolean")checkReceipt(role,r);
 eq(stopped.length,20,"twenty complete original supervisor receipts");
 eq(streamLimits,["stage-reference-prepare-runner.stdout"],"one supervisor stdout remains indexed");
 for(const phase of report.phases){eq(phase.status,"PASS","original phase pass "+phase.label);const role="stage-"+phase.label+"-runner.json";eq(phase.terminal.value,val(role),"full phase receipt body "+phase.label);referencedIdentity(phase.terminal.receipt,role);need(phase.terminal.all_exact_incarnations_stopped===true,"reported exact process stop "+phase.label);eq(phase.seconds,val(role).timeout_seconds,"phase timeout actual "+phase.label);
  if(rows.has("stage-"+phase.label+"-runner.stdout"))referencedIdentity(phase.terminal.complete_streams.stdout,"stage-"+phase.label+"-runner.stdout");
  referencedIdentity(phase.terminal.complete_streams.stderr,"stage-"+phase.label+"-runner.stderr");
  if(phase.label==="native-a"||phase.label==="native-b"){
   eq(phase.stdout.status,"PASS_COMPLETE_STOPPED_PUBLIC_BACKWARD28_46","reported finite native readback "+phase.label);
   eq(id(phase.stdout.report),indexed(phase.label+"-report").fact.identity,"native whole report only indexed "+phase.label);
   need(!!phase.post_child_complete_profile_and_reference,"reported post-child profile/reference read "+phase.label);
  }
 }
 const transportFacts=[];
 function transport(role,t,before){
  need(t.process_stopped===true&&t.clean_eof===true&&t.exit_code===0&&t.error===null&&t.automatic_request_retry===false,"stopped native transport "+role);
  eq(t.cleanup_errors,[],"native transport no cleanup errors "+role);eq(t.attempted_frames,t.completed_frames,"all attempted frames complete "+role);
  for(const k of ["binary_before","binary_after"])eq(t[k],{bytes:C.binary.bytes,sha256:C.binary.sha256},"fixed binary at "+role+" "+k);
  for(const k of ["stderr","stdout_after_responses"])eq(t[k],{bytes:0,sha256:H.identity("").sha256},"empty native stream "+role+" "+k);
  transportFacts.push({role,identity:rowid(role),attempted_frames:t.attempted_frames,completed_frames:t.completed_frames,pid:t.pid,binary:t.binary_before,raw_main_frames_read:false});
 }
 for(const side of ["a","b"]){for(const time of ["before","after"])transport("native-"+side+"-"+time+"-transport",val("native-"+side+"-"+time+"-transport"),time==="before");}
 for(const side of ["a","b"]){const r=val("profile-cold-"+side+"-runner.stdout");eq(r.status,"PASS_NATIVE_BUILD_ONLY","cold producer success "+side);eq(r.source_sha256,C.source_runtime.sha256,"cold86 source hash "+side);eq([r.functions,r.units_planned],[4230,53],"cold4230/53 "+side);eq(r.native_sha256,C.binary.sha256,"two cold reported same native image "+side);need(r.runtime_qualified===false,"cold alone unqualified "+side);}

 const metadataKeys=["dtype","width","shape","strides","offset","storage_bytes","numel","logical_hex","physical_hex","requires_grad","is_leaf","version"].sort();
 const metadatas=[];function metadata(v,label){
  eq(Object.keys(v).sort(),metadataKeys,"complete original12 metadata "+label);
  need([0,4].includes(v.dtype)&&v.width===(v.dtype===0?4:8),"F32/F64 exact width "+label);
  need(Array.isArray(v.shape)&&Array.isArray(v.strides)&&v.shape.length===v.strides.length&&v.shape.length<=1,"original scalar/vector rank "+label);
  need([...v.shape,...v.strides,v.offset,v.storage_bytes,v.numel,v.version].every(x=>Number.isSafeInteger(x)&&x>=0),"exact safe finite metadata integers "+label);
  need(typeof v.requires_grad==="boolean"&&typeof v.is_leaf==="boolean","original boolean metadata "+label);
  need(/^(?:[0-9a-f]{2})*$/.test(v.logical_hex)&&/^(?:[0-9a-f]{2})*$/.test(v.physical_hex),"whole canonical value byte strings "+label);
  need(v.logical_hex.length===v.numel*v.width*2&&v.physical_hex.length===v.storage_bytes*2&&v.shape.reduce((n,x)=>n*x,1)===v.numel,"all original physical/logical bytes "+label);
  metadatas.push({label,dtype:v.dtype,version:v.version,logical_hex:v.logical_hex});
 }
 function record(r,label){
  eq(Object.keys(r).sort(),["case","original_errors","snapshots","status","steps"],"full original record keys "+label);
  eq(r.status,"PASS_ACTUAL_PUBLIC_BACKWARD_CASE","complete case status "+label);
  eq(r.steps.length,r.case.steps.length,"complete chronology "+label);
  eq(Object.keys(r.snapshots),["after-forward"],"original forward snapshot domain "+label);
  for(const [n,v]of Object.entries(r.snapshots["after-forward"]))metadata(v,label+"/forward/"+n);
  const errors=[];
  for(let i=0;i<r.steps.length;i++){const e=r.steps[i],want=r.case.steps[i];eq(e.ordinal,i,"step ordinal "+label+"/"+i);eq(e.request,want,"exact requested operation "+label+"/"+i);
   if(want.kind==="backward"){
    eq(e.outcome,want.expected==="success"?"success":"RuntimeError","actual original outcome "+label+"/"+i);
    if(want.expected!=="success")errors.push(i);
    const names=["x",...(r.case.z===null?[]:["z"])].sort();
    for(const k of ["gradients","gradient_public_identity_relationship","leaves"])eq(Object.keys(e[k]).sort(),names,"all original leaf keys "+label+"/"+i+"/"+k);
   }else if(want.kind==="mutate-no-grad")eq(e.outcome,"success","original no-grad mutation "+label+"/"+i);
   else{eq(want.kind,"reset-grad","only original reset operation "+label+"/"+i);need(e.outcome==="success"&&e.binding_cleared===true,"original reset successful "+label+"/"+i);}
   for(const k of ["gradients","leaves"])for(const [n,v]of Object.entries(e[k]||{}))if(v!==null)metadata(v,label+"/"+i+"/"+k+"/"+n);
   for(const k of ["leaf","old_public_gradient"])if(e[k])metadata(e[k],label+"/"+i+"/"+k);
  }
  eq(r.original_errors.map(x=>x.step),errors,"all original expected errors retained "+label);
  for(const e of r.original_errors)need(typeof e.type==="string"&&typeof e.module==="string"&&typeof e.message==="string","actual error text retained without cross-provider equality "+label);
 }
 function comparable(r){return {case:r.case,status:r.status,snapshots:r.snapshots,steps:r.steps};}
 const ref=val("reference-child-report");
 eq(ref.status,"PASS_ACTUAL_FIXED_TORCH_BACKWARD28_46_CHILD","actual reference child pass");
 need(ref.actual_Torch_executed===true&&ref.native_HIA_executed===false&&ref.full_PyTorch_qualification===false,"original reference observation scope");
 eq(ref.primary_failure,null,"reference no primary failure");eq(ref.retention_failures,[],"reference no retention failures");
 eq(ref.cases_source,C.cases,"actual fixed case source pin");
 eq(ref.actual_oracle_build_commit,"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","observed wheel build commit d0f2");
 eq(ref.source_semantics_commit,"31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457","separate source-semantics commit");
 eq(ref.torch_identity.git_version,ref.actual_oracle_build_commit,"actual import reports d0f2");
 eq(ref.torch_identity.version,"2.15.0+cpu","actual finite reference version");
 need(ref.actual_oracle_build_commit!==ref.source_semantics_commit&&W.original_reference_identity.source_and_actual_build_equality_claimed===false,"no frozen31a identity transfer");
 eq(ref.cases.length,28,"all28 original reference results");eq(ref.case_files.length,28,"all28 reference file identities");
 const referenceFacts=[],attempts=[];
 for(let i=0;i<28;i++){const role="reference-case-"+String(i).padStart(2,"0"),r=val(role);eq(r,ref.cases[i],"reference report full case body "+i);referencedIdentity(ref.case_files[i],role);record(r,role);
  attempts.push(...r.case.steps.filter(x=>x.kind==="backward"));referenceFacts.push({ordinal:i,id:r.case.id,identity:rowid(role),backward_attempts:r.case.steps.filter(x=>x.kind==="backward").length});
 }
 eq([attempts.length,attempts.filter(x=>x.expected==="success").length,attempts.filter(x=>x.expected==="released-graph-error").length,attempts.filter(x=>x.expected==="saved-version-error").length,attempts.filter(x=>x.argument==="None").length],[46,34,8,4,22],"original reference46 population and22 None attempts");
 referencedIdentity(val("private-reference-child-stdout").report,"reference-child-report");
 const rp=val("reference-private-readback").actual_process;eq(rp.flags.no_site,0,"actual Torch reference remains site enabled");need(rp.flags.isolated===1&&rp.flags.ignore_environment===1&&rp.flags.dont_write_bytecode===1,"actual reference original isolation flags");
 eq(rp.script.sha256,W.programs.reference.sha256,"actual reference script bound");eq(rp.pid,val("private-reference-child-json").pid,"actual reference receipt pid");
 const caseFacts=[],comparisonFacts=[],beforeFacts=[],errorFacts=[],visibleBySide={};
 for(const side of ["a","b"]){
  const beforeRole="native-"+side+"-before-report",before=val(beforeRole);eq(before.status,"PASS_COMPLETE_ACTUAL_BACKWARD_SESSION","original before completed "+side);need(before.actual_native_HIA===true,"before actually used native "+side);eq(id(before.binary),C.binary,"before fixed binary "+side);eq(before.primary_failure,null,"before no primary failure "+side);eq(before.retention_failures,[],"before no retention failure "+side);
  eq(before.cases.length,2,"two original before None counterexamples "+side);
  for(let i=0;i<2;i++){const role="native-"+side+"-before-case-"+String(i).padStart(2,"0"),r=val(role);eq(r,before.cases[i],"whole before case in report "+side+"/"+i);
   eq(r.case,ref.cases[i===0?0:14].case,"old scalar case identity "+side+"/"+i);
   eq(r.error,{type:"TypeError",message:"retain_graph must be bool"},"original exact None refusal "+side+"/"+i);
   need(r.new_frames===0&&r.whole_owner_unchanged===true,"reported before no native request "+side+"/"+i);
   for(const k of ["pointer","length","live","raw","compressed"])eq(r.owner_before[k],r.owner_after[k],"same reported owner fact "+side+"/"+i+"/"+k);
   eq(r.cleanup.empty_eight_tables,[0,0,0,0,0,0,0,0],"recorded before cleanup zero "+side+"/"+i);
   eq(r.actual_snapshot_facts,[],"before has no numerical observations "+side+"/"+i);
   const file=before.complete_files_before_report["case-"+String(i).padStart(2,"0")+".json"];referencedIdentity(file.identity,role);
   beforeFacts.push({side,ordinal:i,identity:rowid(role),case:r.case.id,error:r.error,new_frames:0,owner_identity_unchanged:true,raw_owner_read:false,cleanup_reported_zero:true});
  }
  eq(before.complete_records.length,20,"twenty recorded before native exchanges "+side);
  for(let j=0;j<before.complete_records.length;j++){const r=before.complete_records[j];eq([r.frame_start,r.frame_end],[j+1,j+2],"original before recorded chronology "+side+"/"+j);need(r.status===0&&r.error===null,"before setup/release exchanges successful "+side+"/"+j);}
  const actualOrd=decoded.rows.filter(x=>new RegExp("^native-"+side+"-after-case-\\d+$").test(x.role)).map(x=>+x.role.slice(-2));eq(actualOrd,C.native_case_ordinals,"exact16 complete native case ordinals "+side);
  const observed=new Map();
  for(const i of C.native_case_ordinals){const role="native-"+side+"-after-case-"+String(i).padStart(2,"0"),r=val(role),reference=ref.cases[i];record(r.case_result,role);
   eq(comparable(r.case_result),comparable(reference),"independent whole numeric/layout/version/lifecycle equality "+role);
   eq(r.actual_reference,reference,"complete fixed reference embedded "+role);
   need(r.full_comparable_equality===true&&r.exact_error_text_qualified===false,"original result equality flag with distinct errors "+role);
   eq(r.cleanup.empty_eight_tables,[0,0,0,0,0,0,0,0],"complete visible reported eight-table zero "+role);
   need(r.cleanup.actual_public_audit===true,"actual public cleanup audit recorded "+role);
   for(const s of r.actual_snapshot_facts){const a=/^forward-(.+)$/.exec(s.label),b=/^step-(\d+)-(value|leaf|mutated)-(.+)$/.exec(s.label);let expected;
    if(a)expected=r.case_result.snapshots["after-forward"][a[1]];
    else if(b){const e=r.case_result.steps[+b[1]];expected=b[2]==="value"?e.gradients[b[3]]:b[2]==="leaf"?e.leaves[b[3]]:e.leaf;}
    need(expected!==undefined,"original visible snapshot label mapped "+role+"/"+s.label);eq(s.metadata,expected,"snapshot metadata equals comparable "+role+"/"+s.label);
   }
   for(const e of r.actual_error_facts){const f=e.complete_backward_frame;eq(e.kind,"saved-version-error","only visible version-error kind "+role);eq(e.original_native_error,6,"original semantic version refusal code "+role);
    if(r.case_result.case.dtype_code===0){eq(f.expected_opcodes,[57],"F32 atomic opcode57 "+role);eq([f.status,f.rows.length,f.error.status],[6,0,6],"F32 atomic version refusal "+role);}
    else{eq(f.expected_opcodes,[58],"F64 partial opcode58 "+role);eq(f.status,0,"F64 transport succeeds "+role);eq(f.error,null,"F64 partial no transport error "+role);eq(f.rows.map(x=>[x.opcode,x.value,x.payload_hex]),[[58,6,"0600000000000000000000000000000000000000000000000300000000000000"]],"whole F64 partial version payload "+role);}
    errorFacts.push({role,kind:e.kind,dtype:r.case_result.case.dtype,status:f.status,opcodes:f.expected_opcodes,semantic_error:e.original_native_error,complete_saved_error_record:true,raw_owner_read:false});
   }
   observed.set(i,r.case_result);
   caseFacts.push({side,ordinal:i,id:r.case_result.case.id,identity:rowid(role),whole_comparable_equal:true,complete_snapshots:r.actual_snapshot_facts.length,backward_attempts:r.case_result.steps.filter(e=>e.request.kind==="backward").length,reported_cleanup_zero:true,raw_owner_read:false});
  }
  const co=decoded.rows.filter(x=>new RegExp("^native-"+side+"-after-comparison-\\d+$").test(x.role)).map(x=>+x.role.slice(-2));eq(co,C.comparison_ordinals[side],"exact whole comparison ordinals "+side);
  for(const i of co){const role="native-"+side+"-after-comparison-"+String(i).padStart(2,"0"),v=val(role);eq(v.ordinal,i,"comparison ordinal "+role);eq(v.case,ref.cases[i].case,"comparison case identity "+role);
   eq(v.expected,ref.cases[i],"comparison expected whole actual reference "+role);eq(v.actual_comparable,comparable(v.actual),"stored actual comparable recomputed "+role);eq(v.expected_comparable,comparable(v.expected),"stored expected comparable recomputed "+role);
   eq(comparable(v.actual),comparable(ref.cases[i]),"independent comparison full equality "+role);
   need(v.complete_comparable_equality===true&&v.original_assertion_unchanged===true,"original precomparison equality flags "+role);
   need(v.native_numeric_qualification===false&&v.full_PyTorch_qualification===false,"precomparison alone not qualification "+role);
   if(observed.has(i))eq(v.actual,observed.get(i),"independent case/comparison agree "+role);else{record(v.actual,role);observed.set(i,v.actual);}
   comparisonFacts.push({side,ordinal:i,id:v.case.id,identity:rowid(role),actual_full_equal_reference:true,standalone_case_whole:rows.has("native-"+side+"-after-case-"+String(i).padStart(2,"0"))});
  }
  visibleBySide[side]=[...observed.keys()].sort((a,b)=>a-b);eq(visibleBySide[side].length,17,"17 distinct actual comparable cases visible "+side);
  const c14=observed.get(14);eq(c14.steps[0].gradients.x.version,1,"case14 actual gradient version1 "+side);eq(c14.steps[0].gradients.x.logical_hex,"0000000000001040","case14 actual gradient4 bytes "+side);
  const c27=observed.get(27);eq(c27.steps[0].gradients.x.version,0,"case27 x gradient version0 "+side);eq(c27.steps[0].gradients.z.version,0,"case27 z gradient version0 "+side);
  eq(c27.steps[0].gradients.x.logical_hex,"0000000000001040","case27 actual x gradient4 bytes "+side);eq(c27.steps[0].gradients.z.logical_hex,"0000000000000040","case27 actual z gradient2 bytes "+side);
 }
 eq(caseFacts.length,32,"all32 complete native after case files independently compared");eq(comparisonFacts.length,11,"all11 complete comparison files independently compared");eq(errorFacts.length,8,"eight complete visible version-refusal records");

 const smokeRaw=await read(C.smoke),installed=val("installed-functional-report"),installedWorkflow=val("installed-workflow-report"),installedSummary=val("installed-workflow-summary");
 eq(C.smoke.sha256,installed.program.sha256,"actual installed smoke fixed program");eq(installed.profile,C.profile,"actual installed profile domain");
 need(smokeRaw.includes('values=[2.0], loss=4.0, gradient=[4.0]')&&smokeRaw.includes('values=[1.5, -2.0], loss=6.25, gradient=[3.0, -4.0]')&&smokeRaw.includes('values=[-3.0, 0.0, 2.0], loss=13.0, gradient=[-6.0, 0.0, 4.0]'),"original three finite smoke values read");
 eq(installed.status,"PASS_INSTALLED_PROFILE_FUNCTIONAL_SMOKE","original installed three status");
 eq(installed.passed_cases,3,"only original three installed examples");eq(installed.native_processes_observed,3,"original three actual native processes");
 need(installed.actual_Torch_execution===false&&installed.full_PyTorch_qualification===false&&installed.complete_native_workload_qualification===false,"installed smoke has no Torch/full qualification");
 need(installed.new_memory_stress_cases===false&&installed.new_protocol_test_cases===false,"no added test population");
 need(installed.profile_context_closed_normally===true,"public profile context closed");eq(installed.profile_qualification_before,installed.profile_qualification_after,"public profile qualification unchanged");
 eq(id(installed.profile_binary),C.binary,"installed binary matches both native images");
 const originalSmoke=[
  {name:"f32_square_sum_default_backward",dtype:"float32",format:"f",values:[2],loss:4,gradient:[4],selected:false},
  {name:"f64_square_sum_default_backward",dtype:"float64",format:"d",values:[1.5,-2],loss:6.25,gradient:[3,-4],selected:false},
  {name:"f32_square_sum_selected_leaf_backward",dtype:"float32",format:"f",values:[-3,0,2],loss:13,gradient:[-6,0,4],selected:true}
 ];
 eq(installed.expected_case_names,originalSmoke.map(x=>x.name),"same original three smoke names");
 const b64=Function("need",dr.slice(dr.indexOf(" function b64"),dr.indexOf(" function utf8"))+";return b64")(need);
 function floathex(values,width){const a=new Uint8Array(values.length*width),v=new DataView(a.buffer);for(let i=0;i<values.length;i++){if(width===4)v.setFloat32(i*width,values[i],true);else v.setFloat64(i*width,values[i],true);}return [...a].map(x=>x.toString(16).padStart(2,"0")).join("");}
 const smokeFacts=[];
 for(let i=0;i<3;i++){const wanted=originalSmoke[i],prefix="installed-case-"+wanted.name+"-native-",caseRole="installed-case-"+wanted.name+"-case.json",r=val(caseRole),copy={...installed.cases[i]};delete copy.complete_case_report;
  eq(copy,r,"complete installed case equals report "+wanted.name);eq(r.expected,wanted,"original finite expected example "+wanted.name);
  eq({bytes:rowid(caseRole).bytes,sha256:rowid(caseRole).sha256},{bytes:installed.cases[i].complete_case_report.bytes,sha256:installed.cases[i].complete_case_report.sha256},"whole installed case pin "+wanted.name);
  need(r.status==="PASS"&&r.error===null&&r.retention_errors.length===0&&r.session_closed_after_context===true,"original installed case stopped and successful "+wanted.name);
  need(Object.values(r.checks).every(v=>v===true)&&Object.values(r.transport.checks).every(v=>v===true),"original installed check booleans "+wanted.name);
  const o=r.observed,width=wanted.format==="f"?4:8;
  eq(o.loss_dtype,wanted.dtype,"installed loss dtype "+wanted.name);eq(o.gradient_dtype,wanted.dtype,"installed gradient dtype "+wanted.name);
  eq(o.loss_shape,[],"installed scalar loss shape "+wanted.name);eq(o.gradient_shape,[wanted.values.length],"installed full gradient shape "+wanted.name);
  eq(o.loss_bytes_hex,floathex([wanted.loss],width),"independent exact original smoke loss bytes "+wanted.name);
  eq(o.gradient_bytes_hex,floathex(wanted.gradient,width),"independent exact original smoke gradient bytes "+wanted.name);
  need(o.backward_returned_none===true&&o.gradient_present===true,"actual installed public backward result "+wanted.name);
  const tr=val(prefix+"transport.json");eq(tr,r.transport.original_report,"installed transport whole record "+wanted.name);
  transport(prefix+"transport.json",tr,false);eq(tr.pid,r.pid,"installed actual PID "+wanted.name);
  const fs=jsonLines.get(prefix+"frames.jsonl");eq(fs.length,tr.completed_frames,"all original installed frames "+wanted.name);
  for(const [file,field]of [["frames.jsonl","frames.jsonl"],["requests.frames.bin","requests.frames.bin"],["responses.frames.bin","responses.frames.bin"],["stderr.bin","stderr"],["stdout-after-responses.bin","stdout_after_responses"]]){
   const got=rowid(prefix+file);eq({bytes:got.bytes,sha256:got.sha256},tr[field],"complete installed trace stream "+wanted.name+"/"+file);eq(r.transport.complete_trace_files[file],tr[field],"case retained trace identity "+wanted.name+"/"+file);
  }
  for(const direction of ["request","response"]){
   const bytes=b64(binary.get(prefix+direction+"s.frames.bin").base64);let off=0;
   for(let j=0;j<fs.length;j++){const f=fs[j];eq(f.frame,j+1,"original frame ordinal "+wanted.name+"/"+j);eq(f.status,0,"actual successful frame status "+wanted.name+"/"+j);
    const n=f[direction].bytes;need(Number.isSafeInteger(n)&&n>0&&off+n<=bytes.length,"original frame span "+wanted.name+"/"+direction+"/"+j);
    const got=H.identity(bytes.slice(off,off+n));eq({bytes:got.bytes,sha256:got.sha256},f[direction],"whole original frame bytes "+wanted.name+"/"+direction+"/"+j);off+=n;
   }
   eq(off,bytes.length,"entire native trace consumed "+wanted.name+"/"+direction);
  }
  smokeFacts.push({name:wanted.name,identity:rowid(caseRole),expected:wanted,observed:o,frames:fs.length,complete_request_and_response_bytes:true,context_closed:true});
 }
 eq(transportFacts.length,7,"four lifecycle plus three installed native transport reports");
 eq(installedWorkflow.status,"PASS_COMPLETE_F64_FIXED28_AND_INSTALLED_SOURCE21_FUNCTIONAL3","original combined installed report");
 need(installedWorkflow.original28_46_passed===true&&installedWorkflow.installed_source21_passed===true&&installedWorkflow.installed_functional3_passed===true,"original combined reported phase status");
 need(installedWorkflow.same_profile_reused===true&&installedWorkflow.second_cold_build===false,"same profile reused without second cold pair");
 eq(installedWorkflow.current_job,context,"installed actual context same");eq(installedSummary.status,installedWorkflow.status,"installed summary same status");
 eq(installedWorkflow.stages.map(x=>x.label),["python-install","python-loader-source","installed-functional","installation-complete-read"],"original four installed phases");
 eq(installedWorkflow.stages.map(x=>x.seconds),[600,300,600,600],"original installation bounds");
 for(const s of installedWorkflow.stages){const role="installed-stage-"+s.label+"-runner.json";eq(s.status,"PASS","actual installed phase success "+s.label);eq(s.terminal.value,val(role),"installed receipt complete body "+s.label);referencedIdentity(s.terminal.receipt,role);need(s.terminal.all_exact_incarnations_stopped===true,"installed original stopped scope "+s.label);}
 const source21=val("installed-source21");eq(source21.total,21,"original21 loader SOURCE controls");eq(source21.controls.length,21,"complete21 control records");
 need(source21.source_only===true&&source21.actual_HIA_execution===false&&source21.actual_Torch_execution===false,"SOURCE21 kept separate from actual3");eq(val("installed-stage-evidence-python-loader-source").value,source21,"complete SOURCE21 retained copy");
 const binaryInventory=decoded.binary.map(x=>({role:x.role,identity:x.identity,encoding:x.encoding}));
 const visibleInventory=decoded.rows.map(x=>({role:x.role,identity:x.identity,format:jsonKinds[x.role]}));
 const indexedInventory=indexRows.map(x=>({role:x.value.role,identity:x.value.fact.identity,path:x.value.fact.path,complete_local_file_retained:x.value.complete_local_file_retained,body_read:false}));
 const missingInventory=missingRows.map(x=>({role:x.value.role,path:x.value.path,body_read:false}));
 const unsafe_header_count=headerLexemes.reduce((n,x)=>n+x.lexemes.length,0),unsafe_body_count=jsonLexemes.reduce((n,x)=>n+x.lexemes.length,0);
 eq(unsafe_header_count,234,"all234 unsafe frame-header integer lexemes preserved");eq(unsafe_body_count,30,"all30 unsafe body integer lexemes preserved");
 const afterInvisible=Array.from({length:28},(_,i)=>i).filter(i=>!visibleBySide.a.includes(i));

 return {
  schema:"heptatorch.actual-integrated86-f64-success.peer-numeric-readback.v1",
  status:"PASS_COMPLETE_VISIBLE_RECORDED_NUMERICS_VERSIONS_AND_STOPPED_OBSERVATIONS",
  scope:"Read-only verification of already retained originals. No execution, artifact retrieval, native-memory reconstruction, or new test population.",
  author_disclosure:{
   integrated_source_combination_author:true,earlier_smoke_caller_one_literal_fix_author:true,
   this_review_independence:"Independent readback of immutable actual observation bytes and their complete visible equality; not an independent authorship claim for preceding source composition or smoke correction.",
   no_claim_that_this_observation_qualifies_current4395_or4396:true
  },
  original_capture:C.fixed.capture,terminal:capture.terminal.identity,terminal_manifest:capture.terminal.manifest,
  context,original_conclusion:{run:capture.original_run_conclusion,job:capture.original_job_conclusion},
  consumed_whole_git_objects:reads,whole_git_read_count:reads.length,whole_git_read_bytes:reads.reduce((n,x)=>n+x.bytes,0),
  hosted_readback_checks:checks.length,check_labels_identity:H.identity(JSON.stringify(checks)+"\n"),
  complete_frame_counts:{utf8:200,binary:6,index_only:117,missing:17,complete_payload_parts:220},
  strict_integer_handling:{parser:C.fixed.number,unsafe_header_integer_count:unsafe_header_count,unsafe_body_integer_count:unsafe_body_count,
   exact_marker:"__exact_decimal_integer__",all_original_raw_bytes_retained_in_pinned_terminal:true,
   original_integer_lexemes:{frame_metadata:headerLexemes,whole_json_bodies:jsonLexemes}},
  complete_utf8_inventory:visibleInventory,complete_binary_inventory:binaryInventory,index_only_inventory:indexedInventory,missing_inventory:missingInventory,
  reported_original_scope:{profile:C.profile,source_runtime:C.source_runtime,source_counts:W.source_counts,modules:53,cases_each:28,attempts_each:46,before_None_refusals_each:2,
   finite_native_status:report.status,native_image_qualified:report.native_image_qualified,
   native_whole_reports_and_whole_stopped_replay:"INDEX_ONLY: report flags are retained observations, not independently reconstructed complete28 native numerical transcripts.",
   cold_builds:{actual_receipts_whole:true,build_json_bodies:"INDEX_ONLY",both_reported_same_binary:C.binary}},
  reference:{actual_Torch_observed:ref.actual_Torch_executed,actual_wheel_build_commit:ref.actual_oracle_build_commit,version:ref.torch_identity.version,
   source_semantics_commit:ref.source_semantics_commit,identical_to_source_commit_claimed:false,
   complete_reference_case_count:28,complete_original_attempts:46,success:34,released_graph_refusals:8,version_refusals:4,None_attempts:22,cases:referenceFacts},
  native_complete_readback:{case_files:caseFacts,precomparison_files:comparisonFacts,case_files_count:32,precomparison_count:11,
   complete_unique_actual_case_ordinals:visibleBySide,whole_native_body_not_available:afterInvisible,
   unique_actual_comparable_count_each:17,complete_visible_reference_equality:true,
   case14:{dtype:"float64",graph:"scalar-square",both_actual_gradient_x_hex:"0000000000001040",both_actual_gradient_x_value:4,both_actual_gradient_x_version:1,reference_version:1},
   case27:{dtype:"float64",graph:"add-mul",both_full_comparison_records_observed:true,standalone_case_body:"INDEX_ONLY",gradient_x_value:4,gradient_z_value:2,gradient_x_version:0,gradient_z_version:0,complete_comparable_equals_reference:true},
   before_None_refusals:beforeFacts,visible_saved_version_errors:errorFacts,
   recorded_cleanup_zero_case_files:32,raw_Owner_payloads_read:false,all28_cleanup_replayed_here:false,
   error_text_equivalence_claimed:false,freed_Saved_native_failures_independently_observed:false},
  actual_process_stops:stopped,stream_body_not_available:streamLimits,native_transport_reports:transportFacts,
  installed_original_SOURCE21:{status:source21.status,count:21,actual_native:false,actual_Torch:false},
  installed_original_three_smokes:smokeFacts,
  boundary:{no_new_test_execution:true,no_logs_or_artifact_GET:true,no_refs_written:true,no_INDEX_ONLY_body_reconstruction:true,no_missing_body_reconstruction:true,
   whole_PyTorch_qualification:false,frozen31a_CPU_qualification:false,new4395_or4396_qualification:false,new_Heaviside52_or_power111_qualification:false,
   complete_actual_binary_bytes_read:false,raw_main_before_after_transport_read:false,raw_Owner_memory_read:false,
   limited_numeric_conclusion:"All complete visible native comparables equal their original complete reference records; both case14 versions are1, and both case27 full precomparisons equal reference. Whole28/46 PASS is reported by the original runner and not fully independently replayable from this bounded console."}
 };
}
