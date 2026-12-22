// Complete actual R8 GitHub terminal evidence parser. This does not execute HIA or create numerical outcomes.
function createR8ActualTerminalParser(U) {
  "use strict";
  const ordered=x=>Array.isArray(x)?x.map(ordered):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,ordered(x[k])])):x;
  const encode=x=>JSON.stringify(ordered(x),null,2)+"\n";
  const equal=(a,b)=>encode(a)===encode(b);
// Complete decoded terminal scanner. Commands inside GitHub groups are excluded from observations; source spans remain complete.
  function parseTerminal(raw) {
    const lines=raw.split("\n").map((original,index)=>({line:index+1,original,text:original.replace(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+Z /,"")}));
    const objects=[],plain_pass=[],markers=[];let depth=0;
    for(let i=0;i<lines.length;i++){
      const line=lines[i],text=line.text;
      if(text.startsWith("##[group]")){depth++;continue;}
      if(text.startsWith("##[endgroup]")){if(depth<1)throw Error("unbalanced complete GitHub group");depth--;continue;}
      if(depth!==0)continue;
      if(/^PASS_[A-Z0-9_]+$/.test(text))plain_pass.push({line:line.line,exact_text:text,original_log_line:line.original});
      if(/^UNIT49_COMPLETE_TEXT_(BEGIN|END) /.test(text))markers.push({line:line.line,exact_text:text,original_log_line:line.original});
      if(!text.trimStart().startsWith("{"))continue;
      let candidate="",last=i;
      for(;last<lines.length;last++){
        if(lines[last].text.startsWith("##["))break;
        candidate+=(last===i?"":"\n")+lines[last].text;
        try{
          const value=JSON.parse(candidate);
          if(!value||typeof value!=="object"||Array.isArray(value))break;
          objects.push({start_line:i+1,end_line:last+1,exact_timestamp_stripped_JSON:candidate,
            original_log_lines:lines.slice(i,last+1).map(x=>x.original).join("\n"),value});
          i=last;break;
        }catch(error){if(!(error instanceof SyntaxError))throw error;}
      }
    }
    if(depth!==0)throw Error("unclosed complete GitHub log group");
    return {line_count:lines.length,objects,plain_pass,markers,lines};
  }

  async function run(I,readWhole) {
    const checks=[],inputs={},reads=[];
    function need(ok,message){if(!ok)throw Error(message);checks.push(message);}
    need(I.schema==="heptatorch.actual-r8-native-terminal-evidence-input.v1","fixed R8 input schema");
    need(I.expected.head==="49c0dc2b6e9c203ab6a8109383d6f9185736e654","actual published R8 head");
    for(const role of Object.keys(I.sources).sort()) {
      const pin=I.sources[role],raw=await readWhole(pin),id=U.identity(raw);
      need(typeof raw==="string","whole input "+role);
      for(const key of ["blob_sha","bytes","sha256"])need(pin[key]===id[key],"complete "+role+" "+key);
      inputs[role]={pin,raw};reads.push({role,pin,complete_read:true});
    }
    const val=role=>JSON.parse(inputs[role].raw);
    const R=val("run"),J=val("jobs"),A=val("artifacts"),N=val("native"),S=val("source"),C=val("config"),M=val("terminal_manifest");
    need(R.id===I.expected.run_id&&R.head_sha===I.expected.head&&R.path===I.expected.workflow_path&&R.event==="push","independent actual run identity and exact workflow");
    need(R.status==="completed"&&typeof R.conclusion==="string","actual run terminal without forced success");
    need(J.total_count===J.jobs.length&&J.jobs.length===1,"entire latest job metadata page");
    const job=J.jobs[0];
    need(job.id===I.expected.job_id&&job.run_id===R.id&&job.head_sha===R.head_sha&&job.status==="completed"&&typeof job.conclusion==="string","actual job identity and terminal outcome");
    need(job.steps.every(x=>x.status==="completed")&&new Set(job.steps.map(x=>x.number)).size===job.steps.length,"every complete original step outcome and unique number");
    need(R.conclusion===job.conclusion,"one-job run and job conclusions agree");
    need(M.schema==="heptatorch.actual-terminal-complete-parts.v1"&&M.part_count===M.parts.length&&M.parts.length>0,"complete terminal manifest");
    let raw="",offset=0;
    for(let i=0;i<M.parts.length;i++){
      const part=M.parts[i],role="terminal_part:"+String(i).padStart(4,"0");
      need(part.ordinal===i&&part.offset_bytes===offset&&equal(part.pin,inputs[role].pin),"ordered actual terminal part "+i);
      raw+=inputs[role].raw;offset+=part.pin.bytes;
    }
    need(equal(U.identity(raw),M.complete_terminal),"entire actual terminal reconstructed triple identity");
    const parsed=parseTerminal(raw),objects=parsed.objects;
    const outside=[];let depth=0;
    for(const row of parsed.lines){if(row.text.startsWith("##[group]")){depth++;continue;}if(row.text.startsWith("##[endgroup]")){depth--;continue;}if(depth===0)outside.push(row);}
    need(depth===0,"complete command groups remain closed");
    const traces=[];
    for(let i=0;i<outside.length;i++){
      if(outside[i].text!=="Traceback (most recent call last):")continue;
      let last=i+1;while(last<outside.length&&outside[last].text!=="Traceback (most recent call last):"&&!outside[last].text.startsWith("##[error]")&&outside[last].line===outside[last-1].line+1)last++;
      const rows=outside.slice(i,last);traces.push({start_line:rows[0].line,end_line:rows.at(-1).line,exact_timestamp_stripped_text:rows.map(x=>x.text).join("\n"),original_log_lines:rows.map(x=>x.original).join("\n")});i=last-1;
    }
    const by=status=>objects.filter(x=>x.value.status===status);
    const activation=by("PASS_FINITE_SOURCE_ACTIVATION_CONTROLS");
    if(activation.length){
      need(activation.length===1&&activation[0].value.controls===25&&activation[0].value.configuration_controls===9&&activation[0].value.actual_native===false,"actual original25 and real binder9 SOURCE controls");
      if(I.expected.kind==="combined")need(activation[0].value.checkout_controls===12,"actual original12 workspace controls");
      else need(!Object.hasOwn(activation[0].value,"checkout_controls"),"fresh activation has its original finite scope");
    }
    const candidate={bytes:13317527,sha256:"ef9d4a34d9b09aa9f5f963924f47776aa01ae3290d1744f4c7f1cd76bde33ad4"};
    need(equal(N.candidate_source,candidate)&&equal(C.candidate_source,candidate),"complete R8 candidate source pair in actual committed config and native contract");
    need(equal(N.source_contract,inputs.source.pin)&&equal(C.native_template,inputs.native.pin),"whole SOURCE/native producer binding");
    need(S.complete_counts.core_functions===4005&&S.complete_counts.objects===64&&S.complete_counts.all_calls===45256&&S.complete_counts.external_calls===31701,"complete R8 main SOURCE population");
    need(S.qualification_only_counts.all_calls===45264&&S.qualification_only_counts.external_calls===31708,"complete R8 separate probe population");
    need(inputs.workflow.raw.includes(inputs.config.pin.sha256)&&inputs.workflow.raw.includes("native_gate.py"),"actual workflow binds complete config and native gate entry");
    const prepared=by("PASS_COMPLETE_MSE_SCALAR_VIEW44_NATIVE_SOURCE_PREPARATION_ONLY");
    for(const row of prepared)need(equal(row.value.source,candidate),"actual prepared SOURCE is exactly R8");
    const gate=by("PASS_UNIFIED4005_LOWLEVEL_NATIVE_GATE_ONLY");
    need(gate.length<=1,"at most one original low-level gate result");
    let lowlevel=null;
    if(gate.length===1){
      const phase=objects.filter(x=>x.end_line<=gate[0].end_line),pby=status=>phase.filter(x=>x.value.status===status);
      const builds=pby("PASS_NATIVE_BUILD_ONLY").filter(x=>x.value.source_sha256===candidate.sha256);
      need(builds.length===2&&builds.every(x=>x.value.functions===4005&&x.value.units_planned===64&&x.value.runtime_qualified===false),"two entire R8-bound64-object cold builds");
      const built=pby("PASS_UNIFIED4005_TWO_COLD_AND_OWNED_ENTRY_PREPARATION"),native=pby("PASS_STATE_COPY_NATIVE55_ONLY"),owned=pby("PASS_STATE_COPY_ORIGINAL_OWNED_ENTRY17_ONLY"),joined=pby("PASS_STATE_COPY_NATIVE_AND_PINNED_REFERENCE_SUBSET_ONLY");
      need(built.length===1&&equal(built[0].value.image,gate[0].value.image)&&builds.every(x=>x.value.native_sha256===gate[0].value.image.sha256),"two cold images and actual gate share complete image identity");
      need(native.length===2&&equal(native.map(x=>x.value.side),["a","b"])&&native.every(x=>x.value.cases===55),"actual55 cases on each cold image");
      need(owned.length===1&&owned[0].value.native_processes===17&&joined.length===1&&joined[0].value.exact_common_comparisons===82,"actual17 owned-entry and82 exact reference comparisons");
      need(N.regression_population.native_cases_per_cold_image===55&&N.regression_population.cold_images===2&&N.regression_population.pinned_reference_cases===41&&N.regression_population.complete_cross_execution_comparisons===82&&N.regression_population.owned_entry_processes===17,"actual low-level population equals unchanged committed contract");
      const nativeStep=job.steps.find(x=>x.number===(I.expected.kind==="combined"?17:13));
      need(nativeStep?.conclusion==="success","original whole low-level step succeeded");
      const refs=pby("PASS_COMPLETE_REFERENCE_DEPENDENCIES_AND_ACTUAL_IMPORT");
      need(refs.length===2&&refs.every(x=>x.value.torch_git_commit==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"&&x.value.torch_version==="2.15.0+cpu"&&x.value.wheels===11),"two actual original pinned reference environments");
      const phases=pby("PASS_FRESH_TOOLCHAIN_PHASE");
      need(equal(phases.map(x=>x.value.phase),["bootstrap","session","runtime"]),"three actual fresh original toolchain phases");
      lowlevel={source:candidate,image:gate[0].value.image,complete_native_cases_per_image:55,cold_images:2,application_sessions:110,owned_entry_processes:17,pinned_reference_cases:41,exact_common_comparisons:82,gate_observation:gate[0],both_complete_build_observations:builds,both_native_observations:native,owned_entry_observation:owned[0],reference_join_observation:joined[0]};
    }
    const prefix="PUBLIC4005_DIAGNOSTIC ",diagnostic=outside.filter(x=>x.text.startsWith(prefix)).map(x=>({line:x.line,raw:x.text,value:JSON.parse(x.text.slice(prefix.length))})),projections=[];
    for(const begin of diagnostic.filter(x=>x.value.event==="BEGIN_COMPLETE_SELECTED_FIELDS")){
      const role=begin.value.role,ends=diagnostic.filter(x=>x.value.role===role&&x.value.event==="END_COMPLETE_SELECTED_FIELDS"),chunks=diagnostic.filter(x=>x.value.role===role&&x.value.event==="SELECTED_FIELDS_CHUNK");
      need(ends.length===1&&chunks.length===ends[0].value.chunks&&chunks.every((x,i)=>x.value.index===i),"complete ordered selected-field chunks "+role);
      const projected=chunks.map(x=>x.value.text).join(""),id=U.identity(projected),expected=begin.value.complete_projection;
      need(id.bytes===expected.bytes&&id.sha256===expected.sha256&&equal(expected,ends[0].value.complete_projection),"complete actual selected-field projection "+role);
      const value=JSON.parse(projected);
      need(value.qualification_granted_by_transporter===false&&value.transport_scope==="complete selected fields; full original report retained in artifact","actual projection no qualification upgrade "+role);
      projections.push({role,complete_projected_text:projected,projection_identity:id,complete_original_report_identity_reported:begin.value.complete_original_report,complete_original_report_downloaded:false,chunks:chunks.length,start_line:begin.line,end_line:ends[0].line,value});
    }
    if(diagnostic.length){
      const end=diagnostic.filter(x=>x.value.event==="TRANSPORT_COMPLETE"),selected=diagnostic.filter(x=>["BEGIN_COMPLETE_SELECTED_FIELDS","SELECTED_FIELDS_CHUNK","END_COMPLETE_SELECTED_FIELDS"].includes(x.value.event));
      need(end.length===1&&U.identity(selected.map(x=>x.raw+"\n").join("")).bytes===end[0].value.logged_bytes,"whole actual selected-field transport byte count");
      need(end[0].value.original_exit_codes_reclassified===false&&end[0].value.original_reports_modified===false&&end[0].value.qualification_granted===false,"diagnostic transport preserves actual failures");
    }
    need(A.total_count===A.artifacts.length,"complete artifact metadata page");
    for(const artifact of A.artifacts)need(artifact.workflow_run?.id===R.id&&artifact.workflow_run?.head_sha===R.head_sha,"exact actual artifact run/head "+artifact.id);
    need(N.scope.full_Torch_compatibility===false&&N.scope.unified_training_application_qualification===false&&N.scope.F64_MSE_scalar_broadcast_application_qualification===false,"declared native scope remains limited");
    return {schema:"heptatorch.actual-r8-native-terminal-evidence.v1",status:"COMPLETE_ACTUAL_R8_TERMINAL_PARSED",kind:I.expected.kind,run_id:R.id,job_id:job.id,head_commit:R.head_sha,workflow_path:R.path,run_url:R.html_url,run_conclusion:R.conclusion,job_conclusion:job.conclusion,complete_inputs:reads,checks,complete_steps:job.steps,failed_steps:job.steps.filter(x=>x.conclusion==="failure"),skipped_steps:job.steps.filter(x=>x.conclusion==="skipped"),terminal:{identity:U.identity(raw),line_count:parsed.line_count,complete_JSON_observations:objects,complete_plain_pass_observations:parsed.plain_pass,complete_compiler_markers:parsed.markers,complete_tracebacks:traces,complete_error_lines:outside.filter(x=>x.text.startsWith("##[error]"))},complete_public_diagnostic_transport:diagnostic,complete_selected_field_projections:projections,lowlevel_native:lowlevel,complete_artifact_metadata:A,scope:{actual_R8_terminal:true,source_activation_controls_observed:activation.length===1,complete_R8_source_preparation_observed:prepared.length>0,original_lowlevel_gate_observed:lowlevel!==null,selected_field_projections_are_not_full_original_reports:true,artifact_bodies_downloaded:false,all_PyTorch_qualification:false,all4005_function_numerical_qualification:false,native_success_transferred_from_other_runs:false}};
  }
  return {run,parseTerminal};
}
