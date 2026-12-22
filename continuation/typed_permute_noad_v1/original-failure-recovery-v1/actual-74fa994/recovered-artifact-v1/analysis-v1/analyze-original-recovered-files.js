function jsonValueSpan(text,path){
const ws=i=>{while(i<text.length&&/\s/.test(text[i]))i++;return i;};
const qe=i=>{if(text[i]!=='"')throw Error("JSON string");for(i++;i<text.length;i++){if(text[i]==='\\'){i++;continue;}if(text[i]==='"')return i+1;}throw Error("JSON string end");};
const ve=i=>{i=ws(i);if(text[i]==='"')return qe(i);if(text[i]==='{'||text[i]==='['){const stack=[text[i]==='{'?'}':']'];for(i++;i<text.length;i++){const c=text[i];if(c==='"'){i=qe(i)-1;continue;}if(c==='{'||c==='[')stack.push(c==='{'?'}':']');else if(c==='}'||c===']'){if(stack.pop()!==c)throw Error("JSON delimiter");if(!stack.length)return i+1;}}throw Error("JSON container end");}let j=i;while(j<text.length&&!/[\s,\]}]/.test(text[j]))j++;if(j===i)throw Error("empty JSON");return j;};
let start=ws(0),end=ve(start);for(const key of path){let i=ws(start+1),found=false;
if(typeof key==="string"){if(text[start]!=="{")throw Error("JSON object");while(i<end&&text[i]!=="}"){const ke=qe(i),name=JSON.parse(text.slice(i,ke));i=ws(ke);if(text[i++]!==":")throw Error("JSON colon");const vs=ws(i),last=ve(vs);if(name===key){start=vs;end=last;found=true;break;}i=ws(last);if(text[i]===",")i=ws(i+1);else if(text[i]!=="}")throw Error("JSON object comma");}}
else{if(!Number.isInteger(key)||key<0||text[start]!=="[")throw Error("JSON array");let ordinal=0;while(i<end&&text[i]!=="]"){const last=ve(i);if(ordinal===key){start=i;end=last;found=true;break;}ordinal++;i=ws(last);if(text[i]===",")i=ws(i+1);else if(text[i]!=="]")throw Error("JSON array comma");}}
if(!found)throw Error("JSON path missing "+key);}return{start,end,raw:text.slice(start,end)};}

async function analyzeRecoveredTypedOriginals(I,readWhole,H,onProgress=null){
  const checks=[],boundInputs=[],partCache=new Map(),files=new Map(),fileRows=[],partReferences=[];
  const identityMemo=new Map();function wholeIdentity(raw){if(!identityMemo.has(raw))identityMemo.set(raw,H.identity(raw));return identityMemo.get(raw);}
  const canonical=v=>Array.isArray(v)?v.map(canonical):v&&typeof v==="object"?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v;
  const same=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
  function ck(name,value,evidence){if(!value)throw Error("original Typed analysis: "+name);checks.push({name,status:"PASS",...(evidence===undefined?{}:{evidence})});if(onProgress&&checks.length%50===0)onProgress({completed_checks:checks.length,last_check:name});}
  function idMatches(actual,expected){return ["bytes","sha256","blob_sha"].every(k=>expected[k]===undefined||actual[k]===expected[k]);}
  async function read(pin,label){const raw=await readWhole(pin);ck(label+" complete identity",typeof raw==="string"&&idMatches(wholeIdentity(raw),pin),wholeIdentity(raw));boundInputs.push({role:label,pin,identity:wholeIdentity(raw)});return raw;}
  function tokens(raw){let out="",quoted=false,escaped=false;for(const ch of raw){if(quoted){out+=ch;if(escaped)escaped=false;else if(ch==="\\")escaped=true;else if(ch==='"')quoted=false;}else if(ch==='"'){quoted=true;out+=ch;}else if(!/\s/.test(ch))out+=ch;}if(quoted)throw Error("unterminated original JSON string");return out;}
  function rawFile(path){const raw=files.get(path);if(raw===undefined)throw Error("missing recovered original "+path);return raw;}
  function parsed(path){return JSON.parse(rawFile(path));}
  function span(path,jsonPath){const raw=rawFile(path),v=jsonValueSpan(raw,jsonPath);return{source_file:path,source_identity:wholeIdentity(raw),json_path:jsonPath,offset_bytes:H.utf8(raw.slice(0,v.start)).length,identity:wholeIdentity(v.raw),complete_original_raw:v.raw};}
  const manifestRaw=await read(I.manifest,"complete immutable transfer manifest"),m=JSON.parse(manifestRaw);
  const transferInputRaw=await read(I.transfer_input,"fixed actual transfer input"),transferInput=JSON.parse(transferInputRaw);
  await read(I.transfer_program,"fixed actual transfer program");
  const suiteSource=await read(I.original_suite,"original actual suite");
  const planRaw=await read(I.original_plan,"original actual plan"),plan=JSON.parse(planRaw);
  const fixtureRaw=await read(I.original_fixture,"original actual fixture"),fixture=JSON.parse(fixtureRaw);
  const meta={};for(const k of ["Run","Jobs","Artifacts"])meta[k]=JSON.parse(await read(I.transfer_metadata[k],"terminal transfer metadata "+k));
  ck("fixed transfer manifest/input/repository",m.schema==="heptatorch.typed-recovery.immutable-blob-transfer-manifest.v1"&&m.repository===I.repository&&same(m.fixed_input,transferInput)&&idMatches(wholeIdentity(transferInputRaw),m.input_identity));
  ck("transfer original failure and non-execution boundary",m.status==="PASS_COMPLETE_FIXED_RECOVERY_FILES_TRANSFERRED_AS_IMMUTABLE_BLOBS"&&m.original_failure_preserved===true&&m.qualification_granted===false&&m.new_Torch_execution===false&&m.original_native_reexecuted===false&&m.original_terminal_log_requests===0&&m.recovery_terminal_log_requests===0&&m.ref_or_commit_or_tree_mutations===0&&m.old_2921948655_byte_archive_redownloaded===false);
  ck("terminal actual transfer exact head success",meta.Run.id===I.expected.transfer_run&&meta.Run.head_sha===I.expected.transfer_head&&meta.Run.status==="completed"&&meta.Run.conclusion==="success"&&meta.Run.run_attempt===1);
  const transferJob=meta.Jobs.jobs.find(x=>x.id===I.expected.transfer_job);
  ck("one exact terminal transfer job",!!transferJob&&transferJob.run_id===I.expected.transfer_run&&transferJob.status==="completed"&&transferJob.conclusion==="success"&&transferJob.head_sha===I.expected.transfer_head);
  const transferArtifact=meta.Artifacts.artifacts.find(x=>x.id===I.expected.transfer_artifact);
  ck("artifact name transports the complete manifest SHA",!!transferArtifact&&transferArtifact.name==="typed-recovery-blobs-"+I.expected.recovery_artifact+"-"+I.manifest.blob_sha+"-"+I.expected.transfer_run&&transferArtifact.workflow_run.id===I.expected.transfer_run&&transferArtifact.workflow_run.head_sha===I.expected.transfer_head);
  ck("original recovery and fixed21MB archive identity",m.fixed_input.recovery_run.id===I.expected.recovery_run&&m.fixed_input.recovery_job.id===I.expected.recovery_job&&m.fixed_input.artifact.id===I.expected.recovery_artifact&&m.archive_identity.bytes===m.fixed_input.artifact.bytes&&m.archive_identity.sha256===m.fixed_input.artifact.sha256&&m.archive_identity.bytes===21062979);
  ck("exact26 complete files and20 selected original members",m.files.length===I.expected.logical_files&&m.selected_original_member_count===20&&m.absent_original_member_count===0&&m.absent_original_members.length===0&&m.original_twenty_selector_population_complete===true);
  const logicalNames=new Set(),physicalPaths=new Set();
  for(const f of m.files){
    ck("unique safe logical file "+f.logical_path,!logicalNames.has(f.logical_path)&&!f.logical_path.startsWith("/")&&!f.logical_path.split("/").includes("..")&&f.state==="WHOLE_ORIGINAL_FILE_BLOBS_VERIFIED"&&f.parts.length===f.part_count);
    logicalNames.add(f.logical_path);
    let offset=0,raw="";
    for(let j=0;j<f.parts.length;j++){
      const p=f.parts[j];
      ck("ordered bounded part "+f.logical_path+" #"+j,p.ordinal===j&&p.offset_bytes===offset&&p.bytes>=0&&p.bytes<=I.expected.part_bytes_bound&&!physicalPaths.has(p.suggested_path)&&p.suggested_path.startsWith(m.suggested_publication_prefix)&&!p.suggested_path.split("/").includes(".."));
      physicalPaths.add(p.suggested_path);
      let part=partCache.get(p.blob_sha);
      if(part===undefined){part=await readWhole(p);partCache.set(p.blob_sha,part);}
      const identity=wholeIdentity(part);ck("whole actual part identity "+f.logical_path+" #"+j,idMatches(identity,p),identity);
      raw+=part;offset+=identity.bytes;
      partReferences.push({path:p.suggested_path,blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256,logical_file:f.logical_path,ordinal:p.ordinal,offset_bytes:p.offset_bytes});
    }
    ck("reassembled exact whole original "+f.logical_path,idMatches(wholeIdentity(raw),f.identity)&&offset===f.identity.bytes&&f.parts.length>=1,{identity:wholeIdentity(raw),part_count:f.part_count,role:f.role});
    files.set(f.logical_path,raw);fileRows.push({logical_path:f.logical_path,role:f.role,archive_member:f.archive_member,identity:wholeIdentity(raw),part_count:f.part_count});
  }
  ck("all physical and logical byte totals",partReferences.length===I.expected.part_references&&partCache.size===I.expected.unique_parts&&fileRows.reduce((n,r)=>n+r.identity.bytes,0)===I.expected.logical_bytes&&[...partCache.values()].reduce((n,r)=>n+wholeIdentity(r).bytes,0)===I.expected.unique_part_bytes);
  const diagnostic=parsed("complete-diagnostic-report.json"),scopeIndex=parsed("complete-original-scope-index.json"),zipInventory=parsed("complete-recovery-ZIP-inventory.json");
  ck("recorded diagnostic preserves exact failed original run",diagnostic.schema==="heptatorch.typed-permute-original-failure-recovery.v1"&&diagnostic.status==="COMPLETE_ORIGINAL_TYPED_PERMUTE_DIAGNOSTICS_RECOVERED_ONLY"&&diagnostic.original_run_id===I.expected.original_run&&diagnostic.original_job_id===I.expected.original_job&&diagnostic.original_head===I.expected.original_head&&diagnostic.original_outcome==="failure");
  ck("recorded diagnostic never executes or reclassifies original",diagnostic.new_native_execution===false&&diagnostic.new_Torch_execution===false&&diagnostic.original_files_modified===false&&diagnostic.original_exit_codes_reclassified===false&&diagnostic.qualification_granted===false&&diagnostic.original_terminal_log_requests===0&&diagnostic.member_errors.length===0&&diagnostic.absent_original_members.length===0);
  ck("complete original scope index retained",Array.isArray(scopeIndex)&&scopeIndex.length===1281&&idMatches(wholeIdentity(rawFile("complete-original-scope-index.json")),diagnostic.complete_original_scope_member_index.identity));
  ck("recorded original recovery ZIP inventory budget",Array.isArray(zipInventory)&&zipInventory.length===61&&m.archive_inventory_budget_observation.entry_count===61&&m.archive_inventory_budget_observation.declared_expanded_bytes===21054155&&m.archive_inventory_budget_observation.largest_declared_member_bytes===5361213&&m.archive_inventory_budget_observation.within_original_complete_expanded_budget===true);
  ck("all20 original diagnostic member roles",diagnostic.members.length===20&&new Set(diagnostic.members.map(x=>x.role)).size===20);
  for(const row of diagnostic.members){
    const fixed=m.fixed_input.original_selected_members.find(x=>x.role===row.role);
    ck("original member whole identity and recorded CRC "+row.role,!!fixed&&row.selected_member_CRC_verified===true&&row.original_member===diagnostic.exact_original_upload_member_prefix+fixed.relative&&idMatches(wholeIdentity(rawFile("members/"+row.role)),row.complete_file.identity),{original_member:row.original_member,identity:row.complete_file.identity,recorded_ZIP_CRC32:row.ZIP_CRC32});
  }
  for(const row of diagnostic.metadata)ck("complete original metadata whole identity "+row.role,idMatches(wholeIdentity(rawFile("metadata/"+row.role+".json")),row.complete_file.identity));
  const originalRun=parsed("metadata/run.json"),originalJob=parsed("metadata/job.json"),originalArtifact=parsed("metadata/artifact.json");
  ck("original failed run/job are exact and terminal",originalRun.id===I.expected.original_run&&originalRun.head_sha===I.expected.original_head&&originalRun.status==="completed"&&originalRun.conclusion==="failure"&&originalJob.id===I.expected.original_job&&originalJob.run_id===I.expected.original_run&&originalJob.status==="completed"&&originalJob.conclusion==="failure");
  ck("original2.922GB artifact binding",originalArtifact.id===I.expected.original_artifact&&originalArtifact.size_in_bytes===diagnostic.archive_identity.bytes&&originalArtifact.digest==="sha256:"+diagnostic.archive_identity.sha256&&originalArtifact.workflow_run.id===I.expected.original_run&&originalArtifact.workflow_run.head_sha===I.expected.original_head);
  ck("fixed original70/15/16 plan and140 expected comparisons",plan.paired_case_count===70&&plan.paired_cases.length===70&&plan.native_only_controls.length===15&&plan.native_empty_owner_proofs_per_cold_execution===16&&fixture.paired_cases===70&&fixture.native_only_controls===15&&fixture.full_comparisons_planned===140&&fixture.empty_owner_proofs_per_cold_execution===16&&idMatches(wholeIdentity(planRaw),fixture.plan));
  const collection=parsed("members/collection-report.json");
  ck("original collection FAIL with zero complete comparisons",collection.schema==="heptatorch.typed-permute.noad.actual-collection.v1"&&collection.status==="FAIL_ISOLATED_TYPED_PERMUTE_NOAD_ACTUAL_QUALIFICATION"&&collection.complete_comparisons.length===I.expected.actual_comparisons&&collection.complete_processes.length===3&&collection.primary_present===true&&collection.complete_primary.type==="ValueError"&&collection.complete_primary.message==="complete original normal process/EOF/cleanup");
  ck("original collection has not admitted candidate or changed installation",collection.canonical_installation_modified===false&&collection.candidate_installation_admitted===false&&collection.full_PyTorch_qualification===false&&collection.Tensor_methods_simulated===false&&collection.complete_package_before_and_after_rechecked===true);
  const sourcePreflight=collection.complete_source_preflight.value;
  ck("original actual SOURCE population remains SOURCE-only",sourcePreflight.status==="PASS_COMPLETE_TYPED_PERMUTE_SOURCE_AND_ACTUAL_PROCESS_CALLER_ONLY"&&sourcePreflight.controlled_process_fixtures===32&&sourcePreflight.typed_permute_SOURCE_controls===26&&sourcePreflight.actual_supervised_smoke_processes===1&&sourcePreflight.actual_typed_permute_source_control_processes===1&&sourcePreflight.actual_CPython===true&&sourcePreflight.actual_Torch===false&&sourcePreflight.actual_native===false);
  const resultSides={},failureSpans={};
  for(const side of ["torch","native-a","native-b"]){
    const suitePath="members/"+side+"-suite-report.json",childPath="members/"+side+"-child-report.json",runnerPath="members/"+side+"-runner.json";
    const suite=parsed(suitePath),child=parsed(childPath),runner=parsed(runnerPath),processIndex=collection.complete_processes.findIndex(x=>x.name===side),process=collection.complete_processes[processIndex];
    ck("exact original suite/progress raw bytes "+side,rawFile(suitePath)===rawFile("members/"+side+"-suite-progress.json"));
    ck("original child copied completely into collection "+side,processIndex>=0&&tokens(jsonValueSpan(rawFile("members/collection-report.json"),["complete_processes",processIndex,"complete_child_report","value"]).raw)===tokens(rawFile(childPath))&&idMatches(wholeIdentity(rawFile(childPath)),process.complete_child_report.fact.identity));
    ck("original supervisor copied completely into collection "+side,tokens(jsonValueSpan(rawFile("members/collection-report.json"),["complete_processes",processIndex,"complete_original_supervisor"]).raw)===tokens(rawFile(runnerPath)));
    ck("original exact streams and completed non-timeout exit1 "+side,runner.started===true&&runner.exit_code===1&&runner.timeout_seconds===600&&runner.forced_cleanup===false&&runner.stdout_EOF===true&&runner.stderr_EOF===true&&runner.cleanup_errors.length===0&&runner.running_descendants_after_cleanup.length===0&&runner.stdout_bytes===wholeIdentity(rawFile("members/"+side+"-runner.stdout")).bytes&&runner.stdout_sha256===wholeIdentity(rawFile("members/"+side+"-runner.stdout")).sha256&&runner.stderr_bytes===wholeIdentity(rawFile("members/"+side+"-runner.stderr")).bytes&&runner.stderr_sha256===wholeIdentity(rawFile("members/"+side+"-runner.stderr")).sha256);
    ck("original all three child verdicts remain failed "+side,child.status==="FAIL_ACTUAL_FINITE_CANDIDATE_CHILD"&&child.primary_present===true&&child.suite_entered===true&&child.suite_returned===false&&child.Tensor_methods_simulated===false&&child.candidate_installation_admitted===false&&child.full_PyTorch_qualification===false&&suite.status==="FAIL_ACTUAL_TYPED_PERMUTE_NOAD"&&process.status==="FAIL_COMPLETE_ACTUAL_CHILD_OR_READBACK");
    const rawErrors=[span(childPath,["complete_primary"]),span(childPath,["complete_retention_errors"]),span(suitePath,["error"])];
    if(side==="torch"){
      ck("Torch stopped at first scalar empty-varargs permute",suite.backend==="torch"&&suite.paired_cases.length===1&&suite.paired_cases[0].name==="float32/scalar"&&suite.paired_cases[0].status==="FAIL"&&suite.native_only_controls.length===0&&child.actual_Torch===true&&child.actual_native===false&&child.complete_primary.type==="TypeError"&&child.complete_primary.message==='permute() missing 1 required positional arguments: "dims"'&&suite.error.includes("value = parent.permute(*axes)"));
      ck("Torch private original boundary closed and11 predicates recomputed",child.boundary_begin_returned===true&&child.boundary_finish_returned===true&&child.original_eleven_predicates_recomputed===true);
      failureSpans[side]=rawErrors.concat([span(suitePath,["paired_cases",0]),span(suitePath,["diagnostics",0])]);
    }else{
      ck("native70 original local rows passed in unchanged fixed order "+side,suite.backend==="native"&&suite.paired_cases.length===70&&suite.paired_cases.every((r,i)=>r.name===plan.paired_cases[i].name&&r.status==="PASS")&&child.actual_native===true&&child.actual_Torch===false);
      ck("native first6 controls pass and7th float16 root-first fails "+side,suite.native_only_controls.length===7&&suite.native_only_controls.every((r,i)=>r.name===plan.native_only_controls[i].name&&r.status===(i<6?"PASS":"FAIL"))&&suite.native_only_controls[6].name==="float16/root-first");
      ck("exact actual opcode41 status9 primary "+side,child.complete_primary.type==="NativeError"&&child.complete_primary.message==="HIA tensor request refused with status 9 for opcodes (41,)"&&suite.error.includes("api.close(root)")&&suite.error.includes("_exchange_locked([(41, handle)])"));
      ck("native final original Runtime and dtype cleanup retained "+side,child.original_Runtime_closed===true&&child.original_dtype_closed===true&&child.isolated_candidate_modules_removed===true&&suite.cleanup.length===77&&suite.cleanup.every(r=>r.status==="PASS"));
      ck("native only7 of16 original empty proofs witnessed "+side,suite.empty_after_all_paired_cases.status==="PASS_ORIGINAL_EMPTY_PUBLIC_AND_GRAPH"&&suite.native_only_controls.slice(0,6).every(r=>r.actual_original_empty_Owner.status==="PASS_ORIGINAL_EMPTY_PUBLIC_AND_GRAPH")&&!Object.prototype.hasOwnProperty.call(suite.native_only_controls[6],"actual_original_empty_Owner"));
      ck("native before-close checkpoint and failure retention boundary "+side,suite.checkpoints.length===25&&suite.checkpoints[24].name==="float16/root-first/before-close"&&suite.observations.length===723&&child.complete_retention_errors.length===2&&child.complete_retention_errors[0].stage==="whole-original-native-readback"&&child.complete_retention_errors[1].stage==="complete-suite-return");
      const paths=[["native_only_controls",6],["checkpoints",24],["cleanup",76]];
      for(let i=0;i<suite.observations.length;i++)if(String(suite.observations[i].name).startsWith("float16/root-first"))paths.push(["observations",i]);
      for(let i=0;i<suite.diagnostics.length;i++)if(suite.diagnostics[i].name==="float16/root-first")paths.push(["diagnostics",i]);
      failureSpans[side]=rawErrors.concat(paths.map(path=>span(suitePath,path)));
    }
    resultSides[side]={original_suite_status:suite.status,original_child_status:child.status,original_process_status:process.status,entered_paired_cases:suite.paired_cases.length,local_paired_passes:suite.paired_cases.filter(r=>r.status==="PASS").length,complete_case_names_and_statuses:suite.paired_cases.map(r=>({name:r.name,status:r.status})),entered_native_controls:suite.native_only_controls.length,complete_native_control_names_and_statuses:suite.native_only_controls.map(r=>({name:r.name,status:r.status})),cleanup_records:suite.cleanup.length,cleanup_all_local_PASS:suite.cleanup.every(r=>r.status==="PASS"),observations:suite.observations.length,checkpoints:suite.checkpoints.length,empty_proofs_observed:side==="torch"?0:7,supervisor_summary:{pid:runner.pid,elapsed_seconds:runner.elapsed_seconds,exit_code:runner.exit_code,timeout_seconds:runner.timeout_seconds,stdout_EOF:runner.stdout_EOF,stderr_EOF:runner.stderr_EOF,forced_cleanup:runner.forced_cleanup},suite_identity:wholeIdentity(rawFile(suitePath)),progress_identity:wholeIdentity(rawFile("members/"+side+"-suite-progress.json")),child_identity:wholeIdentity(rawFile(childPath)),runner_identity:wholeIdentity(rawFile(runnerPath))};
  }
  const a=jsonValueSpan(rawFile("members/native-a-suite-report.json"),["paired_cases"]).raw,b=jsonValueSpan(rawFile("members/native-b-suite-report.json"),["paired_cases"]).raw;
  ck("two native complete paired arrays are byte-identical",a===b,wholeIdentity(a));
  const profile=collection.complete_candidate_copy.value.candidate_profile;
  ck("actual original candidate source/image remain build-only",profile.schema==="heptatorch.typed-permute.noad.isolated-runtime-profile.v1"&&profile.status==="ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_THIS_PUBLIC_SUITE"&&profile.old_image_qualification_transferred===false&&profile.source.blob_sha==="228cb921d489fbfea0a7a7d1d078a95585f6b384"&&profile.native.sha256==="11909985f9440daf1a53a326ee65520f8e718f3aadd8096049324082de24cf14");
  const scalarLine="            value = parent.permute(*axes)";
  ck("original suite contains the real failing scalar call",suiteSource.split("\n")[304]===scalarLine&&suiteSource.includes("api.close(root)")&&plan.paired_cases[0].shape.length===0&&plan.paired_cases[0].permutations.length===1&&plan.paired_cases[0].permutations[0].length===0);
  const preflightLocator=span("members/collection-report.json",["complete_source_preflight"]);delete preflightLocator.complete_original_raw;preflightLocator.complete_raw_retained_in_original_part_manifest=true;
  return {
    schema:"heptatorch.typed-permute.complete-recovered-original-analysis.v1",
    status:"PASS_COMPLETE_ORIGINAL_FILE_READBACK_AND_FAILURE_ANALYSIS_ONLY",
    original_qualification_status:collection.status,original_failure_preserved:true,original_complete_comparisons:collection.complete_comparisons.length,
    original_execution:{run_id:originalRun.id,job_id:originalJob.id,head:originalRun.head_sha,conclusion:originalRun.conclusion,artifact:{id:originalArtifact.id,bytes:originalArtifact.size_in_bytes,digest:originalArtifact.digest}},
    actual_transfer:{run_id:meta.Run.id,job_id:transferJob.id,head:meta.Run.head_sha,status:meta.Run.status,conclusion:meta.Run.conclusion,artifact:{id:transferArtifact.id,name:transferArtifact.name,bytes:transferArtifact.size_in_bytes,digest:transferArtifact.digest},manifest:I.manifest},
    complete_bound_inputs:boundInputs,complete_reassembled_files:fileRows,complete_physical_part_references:partReferences,
    unique_part_count:partCache.size,part_reference_count:partReferences.length,logical_file_count:fileRows.length,
    logical_bytes:fileRows.reduce((n,r)=>n+r.identity.bytes,0),unique_part_bytes:[...partCache.values()].reduce((n,r)=>n+wholeIdentity(r).bytes,0),
    complete_original_failure_spans:failureSpans,
    complete_original_collection_primary:span("members/collection-report.json",["complete_primary"]),
    original_source_preflight_locator:preflightLocator,
    complete_original_candidate_profile:span("members/collection-report.json",["complete_candidate_copy","value","candidate_profile"]),
    actual_sides:resultSides,
    native_cold_pair_repeatability:{complete_paired_arrays_byte_identical:true,identity:wholeIdentity(a),Torch_comparison:false},
    fixed_expected_population:{paired_per_native:70,native_controls_per_native:15,empty_proofs_per_native:16,complete_cross_backend_comparisons:140},
    source_causal_boundary:{original_suite:I.original_suite,line:305,complete_line:scalarLine,axes_for_first_original_case:plan.paired_cases[0].permutations[0],scalar_case_name:plan.paired_cases[0].name,source_fix_executed:false,HIA_release_fix_executed:false},
    observation_limits:{original_Owner_and_wire_facts_present:true,raw_Owner_CAS_bodies_transferred:false,raw_wire_frames_transferred:false,after_failed_close_empty_Owner_proof_present:false,rollback_claimed:false,full_native_and_Torch_qualification_claimed:false,numerical_values_recomputed:false,original_numeric_lexemes_in_spans_preserved:true,custody_JSON_join_ignores_only_whitespace_outside_strings:true,original_source_reports_or_values_modified:false},
    new_CPython_execution:false,new_HIA_compilation:false,new_native_execution:false,new_Torch_execution:false,new_archive_download:false,new_original_log_requests:0,new_ref_mutations:0,
    actual_Hosted_JavaScript_full_part_and_whole_readback:true,
    check_count:checks.length,complete_checks:checks
  };
}
