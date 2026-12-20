async function reviewMain3908GlobalDurableSource(input,U,G){
 "use strict";
 const checks=[],need=(v,m)=>{if(!v)throw Error("global durable SOURCE review: "+m);checks.push(m);};
 const git=raw=>G(raw,U),id=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256}),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const required=["identity","git","json_types","lossless_json","capture","root_runner","bootstrap","durable_IO","old_durable_IO","NON_NATIVE_controls","initial_NON_NATIVE_controls","capture_parent","capture_derivation","runner_history","controls_derivation","profile","fixed_source_map","original_executor","original_prepare","saved_files","global_reader","manifest","source_roster","source_bootstrap_result","root_IO_derivation","root_IO_controls","root_IO_result"];
 need(Object.keys(input.complete_sources).sort().join("|")===required.slice().sort().join("|"),"exact27 complete review dependencies");
 const S=Object.create(null),sourcePins={};
 for(const role of required){const row=input.complete_sources[role];need(row&&typeof row.raw==="string"&&git(row.raw)===row.pin.blob_sha&&same(U.identity(row.raw),{bytes:row.pin.bytes,sha256:row.pin.sha256}),"whole source identity "+role);S[role]=row.raw;sourcePins[role]=id(row.pin);}
 const P=new Function("return ("+S.json_types+");")()(U),canonical=v=>P.canonical(v)+"\n";
 const equal=(a,b)=>canonical(a)===canonical(b);
 const M=JSON.parse(S.manifest),profile=JSON.parse(S.profile),fixed=JSON.parse(S.fixed_source_map),roster=JSON.parse(S.source_roster),actual=JSON.parse(S.source_bootstrap_result);
 need(M.schema==="heptatorch.main3908.complete-global.durable-source-manifest.v1"&&M.status==="SOURCE_ONLY_PENDING243_AND_SEPARATE_ROOT_GO","new wrapper remains SOURCE-only");
 for(const k of ["actual_START","actual_GO","actual_input"])need(M[k]===null,"no manufactured current "+k);
 need(M.global_qualification==="HOLD"&&M.actual_log_or_archive_read===false&&M.actual_native_or_Torch_execution===false&&M.refs_changed===false,"current source-only scope unchanged");
 const programNames=["bootstrap","capture","capture_JSON","durable_IO","root_runner"],roleFor={bootstrap:"bootstrap",capture:"capture",capture_JSON:"lossless_json",durable_IO:"durable_IO",root_runner:"root_runner"};
 need(Object.keys(M.programs).sort().join("|")===programNames.sort().join("|"),"only exact five executable wrapper dependencies");
 for(const k of programNames)need(equal(id(M.programs[k]),sourcePins[roleFor[k]]),"whole program manifest pin "+k);
 need(equal(id(M.source_profile),sourcePins.profile)&&equal(id(M.fixed_source_inputs),sourcePins.fixed_source_map)&&equal(id(M.complete_source_read_roster),sourcePins.source_roster),"whole source profile/fixed map/roster pins");
 need(profile.complete_sources.executor.blob_sha==="bd14f92f6c52ab178ae95005a9056dadfae521fe"&&profile.complete_sources.prepare_environment.blob_sha==="26aa703d8e6d71d9f69d6b7a97eebc6ded3e7fe6"&&sourcePins.profile.blob_sha==="9a89c68f1f4357b44ea75549d2e05836db6fd556","original profile, executor, preparation immutable");
 need(equal(id(profile.complete_sources.executor),sourcePins.original_executor)&&equal(id(profile.complete_sources.prepare_environment),sourcePins.original_prepare)&&equal(id(profile.complete_sources.savedfiles),sourcePins.saved_files)&&equal(id(profile.complete_sources.review_global),sourcePins.global_reader),"all original invocation/read boundaries are exact full sources");
 need(sourcePins.durable_IO.blob_sha==="4e7c306761895df10954a0fd722e0bfe0b4bb1b6"&&sourcePins.lossless_json.blob_sha==="851945886d191bd33ef28657c50041462abdf29b","corrected IO and original lossless parser");
 need(profile.execution_enabled===false&&profile.actual_START===null&&profile.pending_whole_file_receipts===243&&profile.new_original_reads===847&&profile.complete_inherited_case_members===224&&profile.complete_prior_case_results===32,"exact original population and unexecuted suffix");
 need(equal(profile.complete_global_plan,M.complete_global_plan)&&equal(profile.complete_read_schedule,M.complete_read_schedule)&&equal(profile.complete_fixed_source_inputs,M.fixed_source_inputs),"all full original plan/schedule/fixed maps unchanged");
 const expectedRows=[{role:"source-profile",pin:M.source_profile},{role:"fixed-source-inputs",pin:M.fixed_source_inputs},
  {role:"complete-plan",pin:M.complete_global_plan},{role:"complete-read-schedule",pin:M.complete_read_schedule},{role:"pending-input",pin:M.pending_input},
  ...Object.entries(profile.complete_sources).map(([role,pin])=>({role:"reader/"+role,pin})),
  ...Object.entries(fixed.complete_inputs).map(([role,pin])=>({role:"fixed/"+role,pin})),
  ...Object.entries(M.programs).map(([role,pin])=>({role:"wrapper/"+role,pin}))];
 need(Object.keys(profile.complete_sources).length===25&&Object.keys(fixed.complete_inputs).length===25&&expectedRows.length===60,"all25 reader programs/25 fixed source metadata and ten wrapper roots");
 need(equal(roster.rows,expectedRows)&&roster.whole_source_row_count===60&&roster.whole_source_row_bytes===expectedRows.reduce((n,r)=>n+r.pin.bytes,0)&&roster.original_payloads_included===false,"exact complete60 SOURCE read roster and total");
 need(Array.isArray(input.complete_source_readbacks)&&input.complete_source_readbacks.length===60,"fresh complete source readback rows");
 for(let i=0;i<expectedRows.length;i++)need(equal(input.complete_source_readbacks[i],{role:expectedRows[i].role,pin:expectedRows[i].pin,complete_whole_identity_verified:true}),"fresh full fixed SOURCE row "+i);
 const pending=new Function(S.lossless_json)()(M.complete_pending_input_raw).value;
 need(pending.execute_actual_saved_original_bytes===false&&pending.execution_id===null&&pending.execution_start===null&&pending.prior_global_execution===null&&pending.complete_added_saved_whole_receipts.length===0,"whole original pending input contains no actual permission or fabricated suffix");
 need(equal(U.identity(M.complete_pending_input_raw),{bytes:M.pending_input.bytes,sha256:M.pending_input.sha256})&&git(M.complete_pending_input_raw)===M.pending_input.blob_sha,"complete pending bytes and Git pin");
 need(equal(profile.limits,{original_part_bytes:675000,canonical_base64_bytes:900000,whole_ordinary_original_bytes:16777216,complete_report_bytes:16777216,complete_case_result_bytes:8388608,complete_case_original_bytes:657886,whole_oversized_original_buffer_allowed:false,all1071_original_buffer_allowed:false,actual_JS_heap_peak_measured:false}),"entire original resource bounds unchanged");
 need(equal(profile.complete_fixed_streaming_exceptions.map(x=>[x.ordinal,x.identity.bytes]),[[827,16940568],[841,25578109]])&&equal(profile.execution_policy.finite_context_originals_reread_for_global_context,[815,713,775]),"only original two streaming exceptions and three explicit context rereads");
 need(equal(profile.complete_expected_population,{cases:96,cycles:768,snapshots:18880,fields:226560,frames:75968}),"all96 public12 numeric/wire obligations remain source obligations");
 function reversible(before,after,edits,label){
  let forward=before;
  for(let i=0;i<edits.length;i++){const e=edits[i],at=e.offset??e.character_offset,b=e.before??e.complete_before,a=e.after??e.complete_after;
   need(Number.isSafeInteger(at)&&forward.slice(at,at+b.length)===b,label+" exact before range "+i);
   if(e.before_whole)need(equal(U.identity(forward),e.before_whole),label+" whole input "+i);
   forward=forward.slice(0,at)+a+forward.slice(at+b.length);
   if(e.after_whole)need(equal(U.identity(forward),e.after_whole),label+" whole output "+i);
  }
  need(forward===after,label+" complete forward bytes");
  for(let i=edits.length-1;i>=0;i--){const e=edits[i],at=e.offset??e.character_offset,b=e.before??e.complete_before,a=e.after??e.complete_after;need(forward.slice(at,at+a.length)===a,label+" exact after range "+i);forward=forward.slice(0,at)+b+forward.slice(at+a.length);}
  need(forward===before,label+" complete inverse bytes");
 }
 const cap=JSON.parse(S.capture_derivation);need(cap.before===S.capture_parent&&cap.after===S.capture,"complete original Dptr capture and exact new global copy");reversible(cap.before,cap.after,cap.edits,"reversible typed capture");
 const history=JSON.parse(S.runner_history);need(history.stages.length===4&&history.complete_final_source===S.root_runner&&history.actual_executor_calls===0,"entire new runner construction history");
 let current=history.complete_initial_source;for(const stage of history.stages){need(stage.before===current,"continuous runner stage "+stage.name);reversible(stage.before,stage.after,stage.edits,"runner "+(stage.name||stage.label));current=stage.after;}need(current===S.root_runner,"final runner exact whole");
 const cd=JSON.parse(S.controls_derivation);need(cd.before===S.initial_NON_NATIVE_controls&&cd.after===S.NON_NATIVE_controls,"complete original and final NON_NATIVE control sources");reversible(cd.before,cd.after,cd.edits,"multi-part storage control");
 const bd=JSON.parse(S.root_IO_derivation);need(equal(id(bd.source_before),sourcePins.old_durable_IO)&&equal(id(bd.source_after),sourcePins.durable_IO),"Root IO repair source identities");
 reversible(S.old_durable_IO,S.durable_IO,bd.source_edits,"Root five-edit null/undefined IO repair");
 const br=JSON.parse(S.root_IO_result);need(br.status==="PASS_FOURTEEN_SYNTHETIC_IO_CONTROLS_ONLY"&&br.checks===62,"Root original14/62 NON_NATIVE result is retained, not reexecuted here");
 const boot=new Function(S.bootstrap+";return {identity:GLOBAL_ROOT_IDENTITY_SOURCE,git:GLOBAL_ROOT_GIT_SOURCE,json:GLOBAL_ROOT_JSON_SOURCE};")();
 need(boot.identity===S.identity&&boot.git===S.git&&boot.json===S.lossless_json,"all three embedded bootstrap utility sources exact");
 need(S.bootstrap.includes('Object.keys(profile.complete_sources).length===25')&&S.bootstrap.includes('roster.rows.length===60')&&S.bootstrap.includes('cache.clear()'),"bounded whole SOURCE loader and raw cache release are explicit");
 need(S.root_runner.includes('canon(authorization)===canon(expectedGrant)')&&S.root_runner.includes('need(pending.missing_whole_receipts===0'),"strict complete GO scalar equality and missing receipts gate");
 for(const phrase of ["no further publication or probe after unknown IO or failed capture","no further original read after unknown IO or failed capture","stopped IO cannot claim","no original or prior case-result read before both complete durable records","new original START created and fully read back; old START never reused","inherited224 case originals forbidden","complete-original-executor-return-before-wrapper-storage","one terminal persistence attempt, never retry unknown writes"])
  need(S.root_runner.includes(phrase),"explicit wrapper boundary "+phrase);
 const persist=S.root_runner.slice(S.root_runner.indexOf("async function persistCapturedOnly()"));
 need(!persist.includes("E.execute(")&&persist.includes("offset+=675000")&&persist.includes("whole.bytes<=16777216")&&persist.includes("expected.bytes<=1048576"),"persistence-only cannot execute reader and preserves complete part/report/index bounds");
 need(actual.status==="HOLD_MISSING243_AND_SEPARATE_ROOT_GO"&&actual.original_executor_actual_calls===0&&actual.actual_STARTs===0&&actual.original_or_prior_case_result_reads===0,"author actual SOURCE preparation remains pending with zero actual calls");
 need(equal(id(actual.complete_manifest),sourcePins.manifest)&&equal(actual.complete_source_preparation.complete_sources,profile.complete_sources)&&equal(actual.complete_source_preparation.complete_fixed_inputs,fixed.complete_inputs),"complete real SOURCE preparation report joins all original dependencies");
 need(actual.complete_source_preparation.whole_source_checks===70&&actual.complete_source_preparation.complete_plan_checks===9580&&actual.complete_source_preparation.complete_read_schedule_checks===1800&&actual.complete_source_preparation.source_constructor_checks===946,"unchanged preparation ran source predicates70/9580/1800/946 only");
 const pendingReport=actual.complete_original_pending;
 need(pendingReport.status==="HOLD_MISSING_COMPLETE_ORIGINAL_RECEIPTS"&&equal(pendingReport.pending_whole_receipt_ordinals,Array.from({length:243},(_,i)=>828+i))&&pendingReport.actual_STARTs===0&&pendingReport.actual_case_comparisons===0,"entire243 exact pending suffix and zero case comparison");
 const wanted=new Map([[sourcePins.manifest.blob_sha,sourcePins.manifest],[sourcePins.source_roster.blob_sha,sourcePins.source_roster],...expectedRows.map(r=>[r.pin.blob_sha,id(r.pin)])]);
 const bootReport=actual.complete_bootstrap;need(bootReport.complete_reads.length===wanted.size&&bootReport.unique_whole_source_reads===62&&bootReport.whole_source_row_count===60,"all62 real SOURCE whole reads including manifest and roster");
 for(const [i,row]of bootReport.complete_reads.entries()){need(row.ordinal===i&&wanted.has(row.pin.blob_sha)&&equal(id(row.pin),wanted.get(row.pin.blob_sha))&&row.status==="WHOLE_SOURCE_VERIFIED"&&row.complete_response===null&&equal(row.verified_immutable_body,id(row.pin)),"complete successful SOURCE read custody "+i);wanted.delete(row.pin.blob_sha);}
 need(wanted.size===0&&bootReport.unique_whole_source_bytes===25355382&&bootReport.actual_original_or_prior_result_reads===0&&bootReport.actual_STARTs===0,"complete SOURCE byte sum and no original data");
 const controls=await new Function(S.NON_NATIVE_controls+";return reviewMain3908GlobalDurableControls;")()({identity:S.identity,git:S.git,json_types:S.json_types,lossless_json:S.lossless_json,capture:S.capture,durable_IO:S.durable_IO,root_runner:S.root_runner,executor:S.original_executor});
 need(controls.status==="PASS_NON_NATIVE_GLOBAL_WRAPPER_BOUNDARIES"&&controls.checks===74&&controls.scenario_count===11&&controls.real_Git_tool_calls===0&&controls.actual_STARTs===0,"all74 focused fake-IO controls,11 scenarios,zero actual");
 const controlSummary={schema:controls.schema,status:controls.status,checks:controls.checks,complete_checks:controls.complete_checks,
  complete_scenarios:controls.complete_scenarios.map(s=>{const r=s.complete_return?.returned||s.complete_return,snap=s.complete_snapshot;
   return{name:s.name,status:r?.status??null,original_executor_status:r?.complete_original_executor_return?.status??null,
    original_executor_calls:snap?.original_executor_actual_calls??0,phase:snap?.phase??null,stopped:snap?.stopped??false,
    fake_GETs:(s.complete_tool_calls||[]).filter(c=>c.operation==="GET").length,fake_CREATEs:(s.complete_tool_calls||[]).filter(c=>c.operation==="CREATE").length,
    fake_review_entries:s.complete_fake_review_entries||[],complete_capture_labels:(snap?.complete_capture_slots||[]).map(c=>c.label),
    complete_state_failure_keys:(snap?.complete_state_write_failures||[]).map(c=>c.key),unknown_creates:snap?.complete_base_IO?.unknown_creates?.length??0,
    optional_readonly_recovery_probes:(snap?.complete_base_IO?.complete_IO||[]).filter(c=>c.label.startsWith("readonly-unknown-create-recovery/")).length,
    terminal_storage_parts:s.complete_return?.stored?.parts.map(p=>({index:p.index,byte_offset:p.byte_offset,character_offset:p.character_offset,bytes:p.bytes}))??null};}),
  real_Git_tool_calls:0,actual_STARTs:0,original_logs_or_payloads_read:0,native_or_Torch_executed:false,global_qualification:"HOLD"};
 const result={schema:"heptatorch.main3908.complete-global.durable-SOURCE-review.v1",status:"PASS_SOURCE_AND_NON_NATIVE_WRAPPER_ONLY",
  source_checks:checks.length,complete_source_checks:checks,complete_review_source_pins:sourcePins,
  complete_source_read_roster:roster,complete_NON_NATIVE_controls:controlSummary,
  complete_real_SOURCE_preparation_identity:sourcePins.source_bootstrap_result,
  original_environment_preparation_reexecuted_by_reviewer:false,original_global_reader_executed:false,actual_STARTs:0,actual_GO:null,missing_receipts:243,
  original_logs_archives_or_case_bodies_read:false,native_or_Torch_executed:false,refs_changed:false,global_qualification:"HOLD"};
 return{result,complete_NON_NATIVE_controls:controls};
}
