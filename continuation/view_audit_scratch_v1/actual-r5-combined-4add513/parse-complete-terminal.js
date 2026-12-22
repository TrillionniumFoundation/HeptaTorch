// Complete fixed R5 terminal/projection reader. It does not execute a native program.
function createR5CombinedEvidenceParser(U) {
  "use strict";
  const ordered=x=>Array.isArray(x)?x.map(ordered):x&&typeof x==="object"?Object.fromEntries(Object.keys(x).sort().map(k=>[k,ordered(x[k])])):x;
  const encode=x=>JSON.stringify(ordered(x),null,2)+"\n",equal=(a,b)=>encode(a)===encode(b);
  async function run(I,readWhole) {
    const checks=[],inputs={},reads=[];
    const need=(x,m)=>{if(!x)throw Error(m);checks.push(m);};
    need(I.schema==="heptatorch.actual-r5-combined.fixed-terminal-input.v1","fixed R5 evidence schema");
    for(const role of Object.keys(I.sources).sort()){
      const p=I.sources[role],raw=await readWhole(p),id=U.identity(raw);
      need(typeof raw==="string","complete UTF8 "+role);
      for(const k of ["blob_sha","bytes","sha256"])need(id[k]===p[k],"whole "+role+" "+k);
      inputs[role]={pin:p,raw};reads.push({role,pin:p,complete_read:true});
    }
    const value=r=>JSON.parse(inputs[r].raw),R=value("run"),J=value("jobs"),A=value("artifacts");
    need(R.id===50988887569&&R.head_sha==="4add513c35e1c81c8e33bf430c328d158df23b91"&&R.status==="completed"&&R.conclusion==="failure","actual old R5 run final identity and failure");
    need(R.path===".github/workflows/hia-unified3997-f64-mse-reductions-loan-native.yml","actual combined workflow path");
    need(J.total_count===1&&J.jobs.length===1,"entire final job metadata page");
    const job=J.jobs[0];
    need(job.id===157420568630&&job.run_id===R.id&&job.head_sha===R.head_sha&&job.status==="completed"&&job.conclusion==="failure","actual completed R5 native job");
    const failed=job.steps.filter(x=>x.conclusion==="failure"),skipped=job.steps.filter(x=>x.conclusion==="skipped");
    need(equal(failed.map(x=>x.number),[47,52,53,54,55,56]),"exact six actual failed computational steps");
    need(equal(skipped.map(x=>x.number),[48,49,50,51,61]),"exact four blocked dependent computations and unneeded artifact retry");
    need(job.steps.every(x=>x.status==="completed"),"every actual job step terminal");
    for(const step of job.steps.filter(x=>x.number<=46))need(step.conclusion==="success","actual original lower/native/dtype/install step "+step.number);
    need(job.steps.find(x=>x.number===62).conclusion==="success"&&job.steps.find(x=>x.number===65).conclusion==="success","artifact finalization and final preservation completed without changing computation failures");

    const lines=inputs.terminal.raw.split("\n").map((original,i)=>({line:i+1,original,text:original.replace(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+Z /,"")}));
    const outside=[];let depth=0;
    for(const line of lines){if(line.text.startsWith("##[group]")){depth++;continue;}if(line.text.startsWith("##[endgroup]")){need(depth>0,"balanced complete command group");depth--;continue;}if(depth===0)outside.push(line);}
    need(depth===0,"entire command group stream closed");
    const traces=[];
    for(let i=0;i<outside.length;i++){
      if(outside[i].text!=="Traceback (most recent call last):")continue;
      let last=i+1;while(last<outside.length&&outside[last].text!=="Traceback (most recent call last):"&&!outside[last].text.startsWith("##[error]")&&outside[last].line===outside[last-1].line+1)last++;
      const rows=outside.slice(i,last);
      traces.push({start_line:rows[0].line,end_line:rows.at(-1).line,
        exact_timestamp_stripped_text:rows.map(x=>x.text).join("\n"),
        original_log_lines:rows.map(x=>x.original).join("\n")});
      i=last-1;
    }
    need(traces.length===9,"all nine complete actual traceback records");
    const namedTrace=(needle)=>{const found=traces.filter(x=>x.exact_timestamp_stripped_text.includes(needle));need(found.length===1,"unique actual traceback "+needle);return found[0];};
    const parameter=namedTrace("RuntimeError: HeptaTorch Tensor: native Parameter detach and leaf flag are one complete Owner frame");
    const savedTrace=namedTrace("all actual native request/response events have complete original terminals");
    const viewTrace=namedTrace("heptatorch.tensors.NativeError: HIA tensor request refused with status 9 for opcodes (57,)");
    const proofTraces=[
      ["sub12","public_tensor_f64_sub_v1/run.py"],
      ["sub18","public_tensor_f64_sub_one_sided_v1/run.py"],
      ["MSE20","public_tensor_mse_binary_queue_v1/run.py"]
    ].map(([role,path])=>{const trace=namedTrace(path);need(trace.exact_timestamp_stripped_text.includes('report["complete_new_image_admission_before"]=C.write(out/"new-image-before.json",image["proof"])')&&
      trace.exact_timestamp_stripped_text.includes("ValueError: Unified training source: complete new record retains original16MiB member cap"),"actual pre-numerical proof-member refusal "+role);return{role,trace};});
    const prefix="PUBLIC4005_DIAGNOSTIC ";
    const diagnostic=outside.filter(x=>x.text.startsWith(prefix)).map(x=>({line:x.line,raw:x.text,value:JSON.parse(x.text.slice(prefix.length))}));
    need(diagnostic.length===104,"entire original selected-field diagnostic transport population");
    const projections=[];
    for(const role of ["original135","retained-root-Saved","view5","sub12"]){
      const begin=diagnostic.filter(x=>x.value.role===role&&x.value.event==="BEGIN_COMPLETE_SELECTED_FIELDS"),
        end=diagnostic.filter(x=>x.value.role===role&&x.value.event==="END_COMPLETE_SELECTED_FIELDS"),
        chunks=diagnostic.filter(x=>x.value.role===role&&x.value.event==="SELECTED_FIELDS_CHUNK");
      need(begin.length===1&&end.length===1&&chunks.length===end[0].value.chunks&&chunks.every((x,i)=>x.value.index===i),"complete ordered chunks "+role);
      const raw=chunks.map(x=>x.value.text).join(""),id=U.identity(raw),expected=begin[0].value.complete_projection;
      need(id.bytes===expected.bytes&&id.sha256===expected.sha256&&equal(expected,end[0].value.complete_projection),"whole original projected bytes "+role);
      need(raw===inputs["projection:"+role].raw,"entire saved projection equals actual terminal "+role);
      const v=JSON.parse(raw);
      need(v.qualification_granted_by_transporter===false&&v.transport_scope==="complete selected fields; full original report retained in artifact","projection scope and no result upgrade "+role);
      projections.push({role,pin:inputs["projection:"+role].pin,complete_original_report_identity_reported:begin[0].value.complete_original_report,
        complete_original_report_downloaded:false,complete_projection_identity:expected,chunks:chunks.length,start_line:begin[0].line,end_line:end[0].line});
    }
    const transport=diagnostic.filter(x=>x.value.event==="TRANSPORT_COMPLETE");
    need(transport.length===1,"one complete diagnostic transport terminal");
    const selected=diagnostic.filter(x=>["BEGIN_COMPLETE_SELECTED_FIELDS","SELECTED_FIELDS_CHUNK","END_COMPLETE_SELECTED_FIELDS"].includes(x.value.event));
    need(U.identity(selected.map(x=>x.raw+"\n").join("")).bytes===transport[0].value.logged_bytes&&transport[0].value.logged_bytes===396688,"entire selected-field transport byte count");
    need(transport[0].value.original_exit_codes_reclassified===false&&transport[0].value.original_reports_modified===false&&transport[0].value.qualification_granted===false,"transport preserves all actual original failures");
    const missing=diagnostic.filter(x=>x.value.event==="REPORT_NOT_CREATED");
    need(equal(missing.map(x=>x.value.role),["typed126","MSE-shared","reductions19","scalar61"]),"all four dependent reports absent as actually observed");
    const saved=value("projection:retained-root-Saved"),view=value("projection:view5"),sub=value("projection:sub12"),original=value("projection:original135");
    const source={bytes:13317010,sha256:"043936f96e8d901c14ff51b41d58b2e48cb4324e645de6340304836133e7d8bb"},
      image={bytes:14888960,sha256:"c8dee2f67a853240bd8644cb65fa39f589547b881d2662742e159fa2810637b7"};
    for(const [role,v]of [["Saved",saved],["view",view],["Sub12",sub]])
      need(equal(v.source,source)&&equal(v.native,image)&&v.status==="FAIL"&&v.actual_comparisons===0,"actual old same-image failed diagnostic "+role);
    need(saved.complete_selected_process_records.length===1&&view.complete_selected_process_records.length===1,"complete one attempted side for both independent diagnostics");
    const sw=saved.complete_selected_process_records[0].complete_worker_terminal_before_validation,
      vw=view.complete_selected_process_records[0].complete_worker_terminal_before_validation;
    need(sw.complete_primary.message==="Unified training source: all actual native request/response events have complete original terminals"&&sw.status==="FAIL","Saved worker fails journal completeness after actual observation");
    need(sw.complete_component_result.complete===true&&sw.complete_component_result.complete_observations.length===1,"entire retained-root native diagnostic observation preserved");
    const so=sw.complete_component_result.complete_observations[0];
    need(so.backward_error.native_status===6&&equal(so.backward_error.native_opcodes,[57])&&
      equal(so.retained_root_gradient.words,["bfe8000000000000"])&&so.input_gradient===null&&so.target_gradient===null,
      "actual Saved-version refusal and retained root seed without leaf gradients");
    need(so.mutation.role==="target"&&so.mutation.complete_before.target.version_decimal==="0"&&so.mutation.complete_after.target.version_decimal==="1",
      "actual intentional target mutation increments the Saved version");
    need(saved.actual_diagnostic_Torch_complete===false&&saved.actual_diagnostic_native_complete===false,
      "complete case observation is not a passed native-versus-Torch diagnostic");
    const progress=vw.complete_component_retention.component.progress;
    need(vw.complete_primary.message==="HIA tensor request refused with status 9 for opcodes (57,)"&&progress.ordinal===0&&progress.phase==="BEFORE_BACKWARD"&&
      progress.row.id==="scalar-to-one-independent-target-none-nonzero"&&progress.row.backward_error.native_status===9,
      "first actual nonzero view case stops at backward refusal9");
    need(sub.failure.message==="Unified training source: complete new record retains original16MiB member cap"&&sub.actual_comparisons===0,"Sub12 fails before its numerical comparisons");
    need(A.total_count===3&&A.artifacts.length===3,"all three finalized artifact metadata records");
    for(const artifact of A.artifacts)need(typeof artifact.digest==="string"&&artifact.digest.startsWith("sha256:")&&artifact.size_in_bytes>0&&!artifact.expired,"actual finalized artifact "+artifact.id);
    return {schema:"heptatorch.actual-r5-combined.complete-terminal-evidence.v1",status:"COMPLETE_ACTUAL_OLD_R5_FAILURE_EVIDENCE",
      run_id:R.id,job_id:job.id,head_commit:R.head_sha,run_url:R.html_url,complete_inputs:reads,checks,
      complete_steps:job.steps,failed_computational_steps:failed,skipped_steps:skipped,
      raw_terminal_identity:U.identity(inputs.terminal.raw),raw_line_count:lines.length,complete_actual_tracebacks:traces,
      complete_projection_checks:projections,original_transport_terminal:transport[0].value,missing_dependent_reports:missing.map(x=>({line:x.line,...x.value})),
      source,native_image:image,
      observed_failures:{
        Parameter:{step:47,exception:"RuntimeError",message:"HeptaTorch Tensor: native Parameter detach and leaf flag are one complete Owner frame",trace:parameter},
        Saved:{step:52,worker_primary:sw.complete_primary,supervisor_primary:saved.complete_primary,diagnostic_comparisons:0,
          completed_native_observations:1,observed_backward_status:6,observed_backward_opcodes:[57],mutation_role:"target",target_version_before:"0",target_version_after:"1",
          retained_root_gradient_words:so.retained_root_gradient.words,input_gradient:null,target_gradient:null,
          expected_Saved_version_refusal_not_reclassified_as_the_worker_failure:true,complete_native_Torch_equivalence_established:false,trace:savedTrace},
        view:{step:53,worker_primary:vw.complete_primary,case_id:progress.row.id,ordinal:progress.ordinal,phase:progress.phase,
          diagnostic_comparisons:0,observed_backward_status:9,observed_backward_opcodes:[57],trace:viewTrace},
        proof_admission:{steps:[54,55,56],message:sub.failure.message,Sub12_actual_comparisons:0,Sub18_comparison_count_in_terminal:null,MSE20_comparison_count_in_terminal:null,
          actual_failure_stage:"write complete new-image-before proof prior to numerical phase",complete_traces:proofTraces}},
      artifacts:A.artifacts,artifact_archives_downloaded:false,full_original_large_reports_downloaded:false,
      runtime_numeric_qualification_granted:false,R7_or_R8_validation_claimed:false,current_R8_result_inferred:false,ref_writes:false};
  }
  return {run,encode};
}
