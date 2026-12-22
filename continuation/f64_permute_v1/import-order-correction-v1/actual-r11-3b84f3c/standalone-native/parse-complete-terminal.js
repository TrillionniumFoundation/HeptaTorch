// Parse the complete actual current-view44 GitHub terminal, preserving every source span.
// No HIA execution or numerical result is created by this parser.
function createView44TerminalEvidenceParser(U) {
  "use strict";
  const ordered=x=>Array.isArray(x)?x.map(ordered):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,ordered(x[k])])):x;
  const encode=x=>JSON.stringify(ordered(x),null,2)+"\n";
  const equal=(a,b)=>encode(a)===encode(b);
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
      for(;last<Math.min(i+128,lines.length);last++){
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
    const checks=[],inputs={},observations=[];
    function need(ok,m){if(!ok)throw Error(m);checks.push(m);}
    need(I.schema==="heptatorch.actual-view44-native-terminal-evidence-input.v1","fixed evidence input schema");
    for(const role of Object.keys(I.sources).sort()){
      const pin=I.sources[role],raw=await readWhole(pin),actual=U.identity(raw);
      need(typeof raw==="string","whole body "+role);
      for(const key of ["blob_sha","bytes","sha256"])need(pin[key]===actual[key],"whole "+role+" "+key);
      inputs[role]={pin,raw};observations.push({role,pin,complete_read:true});
    }
    const value=role=>JSON.parse(inputs[role].raw);
    const R=value("run"),J=value("jobs"),A=value("artifacts"),N=value("native"),S=value("source"),config=value("config"),cases=value("cases");
    need(R.id===51048085682&&R.head_sha==="3b84f3c88f16295ee29aa0de4a888ec7c9dbe57b"&&R.status==="completed"&&R.conclusion==="success","actual run identity head and success");
    need(R.path===".github/workflows/hia-unified4005-f64-mse-scalar-view44-native.yml"&&R.event==="push","exact current view44 workflow");
    need(J.total_count===J.jobs.length&&J.jobs.length===1,"complete latest job metadata page");
    const job=J.jobs[0];
    need(job.id===157612935265&&job.run_id===R.id&&job.head_sha===R.head_sha&&job.status==="completed"&&job.conclusion==="success","actual native job identity head and success");
    need(equal(job.steps.map(s=>s.number),[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,29,30,31]),"all original job steps including post actions");
    for(const step of job.steps)need(step.status==="completed"&&step.conclusion===(step.number===14?"skipped":"success"),"actual step "+step.number+" complete outcome");
    need(job.steps.find(s=>s.number===14).name==="Emit complete bounded failed compiler and native process text","only failure-diagnostic step skipped on success");

    const basisRaw=await readWhole(I.complete_source_basis),basisIdentity=U.identity(basisRaw),basis=JSON.parse(basisRaw);
    need(["blob_sha","bytes","sha256"].every(k=>basisIdentity[k]===I.complete_source_basis[k]),"whole actual source-basis identity");
    need(basis.actual_run_head===R.head_sha&&basis.actual_commit.sha===R.head_sha&&basis.actual_commit.tree.sha==="7e8cc61f66fefc1be0854bc5ead65257610ffe6a"&&basis.complete_actual_before_paths.length===10,"actual3b84f3c whole immutable view44 source tree basis");
    for(const row of basis.complete_actual_before_paths)need(!!inputs[row.role]&&equal(row.pin,inputs[row.role].pin)&&row.actual_tree_entry.sha===row.pin.blob_sha&&row.actual_tree_entry.type==="blob"&&row.whole_body_verified===true,"actual committed whole view44 path "+row.role);
    observations.push({role:"complete_source_basis",pin:I.complete_source_basis,complete_read:true});
    const manifest=value("terminal_manifest");
    need(manifest.schema==="heptatorch.actual-terminal-complete-parts.v1"&&manifest.part_count===1&&manifest.parts.length===1&&manifest.parts[0].ordinal===0&&manifest.parts[0].offset_bytes===0&&equal(manifest.parts[0].pin,inputs.terminal.pin)&&equal(manifest.complete_terminal,U.identity(inputs.terminal.raw)),"one entire actual terminal part and complete manifest identity");
    const parsed=parseTerminal(inputs.terminal.raw),objects=parsed.objects;
    const by=status=>objects.filter(r=>r.value.status===status);
    function one(status){const rows=by(status);need(rows.length===1,"one actual terminal observation "+status);return rows[0];}
    const reporting=one("PASS_REPORTING_SUCCESSOR_FINITE_CPYTHON_NON_NATIVE");
    need(reporting.value.checks===17&&reporting.value.actual_native===false,"actual seventeen reporting SOURCE controls");
    const activation=one("PASS_FINITE_SOURCE_ACTIVATION_CONTROLS");
    need(activation.value.controls===25&&activation.value.configuration_controls===9&&activation.value.actual_native===false,"actual original twenty-five activation controls and nine strict configuration binder controls");
    const consumer=one("PASS_FINITE_CONSUMER_SOURCE_ONLY");
    need(consumer.value.checks===32&&consumer.value.actual_native===false,"actual original thirty-two consumer checks");
    const activated=one("PASS_ACTUAL4005_SOURCE_BOUND_ACTIVE_TEMPLATE_ONLY"),prepared=one("PASS_ORIGINAL4005_SOURCE_ADMISSION_BEFORE_COMPILER");
    need(activated.value.phase==="activate"&&prepared.value.phase==="prepared"&&activated.value.native_qualification_granted===false&&prepared.value.native_qualification_granted===false,"complete source admission does not alone grant image qualification");
    const source=one("PASS_COMPLETE_MSE_SCALAR_VIEW44_NATIVE_SOURCE_PREPARATION_ONLY");
    need(equal(source.value.source,{bytes:13330061,sha256:"d378a6a060a0589d8a3e1e11eef764611951dc55d9a7cc9dcf0e6de9ea2102a1"}),"whole actual current-view44 source identity");
    need(equal(source.value.source,N.candidate_source)&&equal(S.complete_source_identity,{blob_sha:"3558dd2360990e340fb16b5c2376a1caebf2cc73",...source.value.source})&&equal(config.candidate_source,source.value.source),"actual source matches all exact committed producer inputs");
    need(equal(N.source_contract,inputs.source.pin)&&equal(config.native_template,inputs.native.pin),"native and config bind entire committed SOURCE/template");
    need(S.complete_counts.core_functions===4005&&S.complete_counts.objects===64&&S.complete_counts.all_calls===45297&&S.complete_counts.external_calls===31738,"actual current view44 main source population");
    need(S.qualification_only_counts.all_calls===45305&&S.qualification_only_counts.external_calls===31745,"separate qualification probe source population");

    const refs=by("PASS_COMPLETE_REFERENCE_DEPENDENCIES_AND_ACTUAL_IMPORT");
    need(refs.length===2&&refs.every(x=>x.value.torch_git_commit==="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"&&x.value.torch_version==="2.15.0+cpu"&&x.value.wheels===11),"both actual complete fixed reference environments");
    const phases=by("PASS_FRESH_TOOLCHAIN_PHASE");
    need(equal(phases.map(r=>r.value.phase),["bootstrap","session","runtime"]),"three actual fresh toolchain phases in order");
    for(const status of ["PASS_SINGLE_UNIT_COMPILE_ONLY","PASS_SINGLE_UNIT_COMPILE_AND_COMPLETE_SUPERVISION_ONLY","PASS_STATE_COPY_FIXED_REFERENCE41_ONLY"])
      need(parsed.plain_pass.filter(r=>r.exact_text===status).length===1,"one actual plain terminal outcome "+status);
    const unit49=objects.filter(r=>r.value.role==="compiler.stdout");
    need(unit49.length===1&&equal(unit49[0].value.identity,{bytes:489488,sha256:"b8ca0ebbf17810ae4af84e5e4b3022ae96f1363feec0e5d316b69561dadb7ad8"}),"actual single-unit compiler output identity");
    need(parsed.markers.some(x=>x.exact_text==="UNIT49_COMPLETE_TEXT_BEGIN compiler.stderr 0 e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")&&
      parsed.markers.some(x=>x.exact_text==="UNIT49_COMPLETE_TEXT_END compiler.stderr"),"complete actual empty unit49 compiler stderr");

    const builds=by("PASS_NATIVE_BUILD_ONLY");
    need(builds.length===2&&builds.every(r=>r.value.source_sha256===source.value.source.sha256&&r.value.functions===4005&&r.value.units_planned===64&&r.value.runtime_qualified===false),"two actual complete 64-object source-bound cold builds");
    const built=one("PASS_UNIFIED4005_TWO_COLD_AND_OWNED_ENTRY_PREPARATION"),gate=one("PASS_UNIFIED4005_LOWLEVEL_NATIVE_GATE_ONLY");
    const image={bytes:14901248,sha256:"b1ff2948d09e209a9a38cecc73b4fb0c8cb7dfca0356f1499e4d5c531778470b"};
    need(equal(built.value.image,image)&&equal(gate.value.image,image)&&builds.every(r=>r.value.native_sha256===image.sha256),"two cold and final actual gate have the same entire image identity");
    const native=by("PASS_STATE_COPY_NATIVE55_ONLY");
    need(native.length===2&&equal(native.map(r=>r.value.side),["a","b"])&&native.every(r=>r.value.cases===55),"actual fifty-five cases on each cold image");
    const owned=one("PASS_STATE_COPY_ORIGINAL_OWNED_ENTRY17_ONLY"),joined=one("PASS_STATE_COPY_NATIVE_AND_PINNED_REFERENCE_SUBSET_ONLY");
    need(owned.value.native_processes===17&&joined.value.exact_common_comparisons===82,"actual seventeen owned-entry and eighty-two exact reference comparisons");
    need(cases.state_copy_cases.length===50&&cases.AD_lifetime_cases.length===5,"exact complete original fifty plus five declared cases");
    need(new Set([...cases.state_copy_cases,...cases.AD_lifetime_cases].map(r=>r.id)).size===55,"all fifty-five unique declared case identifiers");
    const successes=cases.state_copy_cases.filter(r=>r.status===0),refusals=cases.state_copy_cases.filter(r=>r.status!==0);
    need(successes.length===36&&refusals.length===14,"original thirty-six copy successes and fourteen primitive-specific refusals");
    need(N.regression_population.native_cases_per_cold_image===55&&N.regression_population.cold_images===2&&
      N.regression_population.pinned_reference_cases===41&&N.regression_population.complete_cross_execution_comparisons===82&&
      N.regression_population.owned_entry_processes===17,"actual terminal populations equal exact committed native contract");
    const gateRaw=inputs.native_gate.raw,joinRaw=inputs.join.raw;
    need(gateRaw.includes('C.need(result["status"] == "PASS_STATE_COPY_NATIVE55_ONLY"')&&gateRaw.includes('result["native"] == built["image"]')&&
      gateRaw.includes('receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True')&&
      gateRaw.includes('C.need(raw == b"", "strict clean actual process stderr")'),"executed exact gate requires same image and complete strict process supervision");
    for(const literal of ['("shape", "strides", "numel", "offset", "requires_grad", "physical_hex")',
      'after["version"] == before["version"] + 1','before["storage"] == after["storage"]',
      'before["version_handle"] == after["version_handle"]','before["token"] == after["token"]',
      '"14 primitive-specific refusals remain native-only, not silently discarded"'])
      need(joinRaw.includes(literal),"executed original exact-reference predicate "+literal);
    need(inputs.workflow.raw.includes("tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/native_gate.py")&&
      inputs.workflow.raw.includes(inputs.native.pin.sha256)&&inputs.workflow.raw.includes(inputs.config.pin.sha256),
      "whole actual workflow binds this current view44 entrypoint");
    need(N.scope.full_Torch_compatibility===false&&N.scope.unified_training_application_qualification===false&&
      N.scope.F64_MSE_scalar_broadcast_application_qualification===false,"declared low-level scope does not include all Torch or application qualification");
    need(A.total_count===A.artifacts.length&&A.artifacts.length===1,"complete artifact metadata page");
    const artifact=A.artifacts[0];
    need(artifact.id===17545798348&&artifact.name==="unified4005-scalar-view44-native-51048085682-1"&&artifact.size_in_bytes===6421839213&&
      artifact.digest==="sha256:a5a08bbc87fede956fac9694fee13924e89c07a651ad60b8c331c004c12f03c6"&&artifact.expired===false,
      "exact complete artifact metadata");
    need(artifact.workflow_run.id===R.id&&artifact.workflow_run.head_sha===R.head_sha,"independent artifact metadata carries the exact actual run and head");
    need(parsed.lines.some(r=>r.text==="SHA256 digest of uploaded artifact zip is "+artifact.digest.slice(7))&&
      parsed.lines.some(r=>r.text==="Artifact download URL: https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51048085682/artifacts/17545798348"),
      "actual terminal upload identity matches the independent artifact metadata");
    return {schema:"heptatorch.actual-view44-native-terminal-evidence.v1",status:"PASS_ACTUAL_CURRENT_VIEW44_LOWLEVEL_NATIVE_ONLY",
      run_id:R.id,job_id:job.id,head_commit:R.head_sha,workflow_path:R.path,run_url:R.html_url,
      complete_inputs:observations,checks,complete_steps:job.steps,
      terminal:{identity:U.identity(inputs.terminal.raw),line_count:parsed.line_count,complete_JSON_observations:objects,complete_plain_pass_observations:parsed.plain_pass,complete_unit49_markers:parsed.markers},
      observed_source:source.value.source,committed_source_contract:inputs.source.pin,committed_native_template:inputs.native.pin,
      complete_declared_main_population:S.complete_counts,complete_declared_probe_population:S.qualification_only_counts,
      observed_native_image:image,observed_unit49_object:unit49[0].value.identity,
      observed_successful_gate_population:{cold_images:2,native_cases_per_cold:55,native_application_sessions:110,owned_entry_processes:17,pinned_reference_cases:41,exact_reference_comparisons:82},
      declared_case_catalog:{state_copy:cases.state_copy_cases.map(r=>({id:r.id,kind:r.kind,expected_status:r.status})),AD_lifetime:cases.AD_lifetime_cases,copy_successes:36,primitive_refusals:14,
        expected_values_basis:cases.expected_values,observed_per_case_values_in_this_terminal:false},
      fixed_reference:{torch_git_commit:refs[0].value.torch_git_commit,torch_version:refs[0].value.torch_version,complete_dependency_environments:2,wheels_per_environment:11},
      artifact_metadata:artifact,artifact_archive_downloaded:false,artifact_archive_contents_independently_replayed:false,
      per_case_native_and_reference_report_bodies_available_in_terminal:false,
      qualifications:{current_view44_lowlevel_gate_passed:true,current_source_import_order_fix_passed:true,strict_configuration_binder_controls_passed:true,
        public_training_and_retained_Saved_suites:false,public_permute_27_cases:false,nested_binary_cases:false,F64_MSE_scalar_application:false,all4005_functions_numerically_tested:false,full_PyTorch_compatibility:false},
      actual_CPython_from_observed_job:true,actual_HIA_compiler_from_observed_job:true,actual_native_from_observed_job:true,actual_Torch_from_observed_job:true,
      this_parser_executes_no_CPython_no_HIA_no_Torch:true,ref_writes:false};
  }
  return {run,parseTerminal,encode};
}
