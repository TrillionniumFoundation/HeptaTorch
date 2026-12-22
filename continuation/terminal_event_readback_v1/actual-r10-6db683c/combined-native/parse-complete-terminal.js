// Parse the complete actual scalar-baseline GitHub terminal, preserving every source span.
// No HIA execution or numerical result is created by this parser.
function createR10CombinedFailureParser(U) {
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
  async function run(I,readWhole){
    const checks=[],seen={};
    function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
    need(I.schema==="heptatorch.r10.actual-combined-source-failure-input.v1","fixed actual input schema");
    for(const[role,pin]of Object.entries(I.sources)){const raw=await readWhole(pin),id=U.identity(raw);for(const k of ["blob_sha","bytes","sha256"])need(id[k]===pin[k],"complete "+role+" "+k);seen[role]={pin,raw};}
    const R=JSON.parse(seen.run.raw),J=JSON.parse(seen.jobs.raw),A=JSON.parse(seen.artifacts.raw),M=JSON.parse(seen.manifest.raw);
    need(R.id===51029091089&&R.head_sha==="6db683cf0d09b29b0ae16fd56ebdf4c7956c7868","actual run and R10 head");
    need(R.status==="completed"&&R.conclusion==="failure"&&R.event==="push","actual completed failed push");
    need(R.path===".github/workflows/hia-unified3997-f64-mse-reductions-loan-native.yml","actual combined workflow path");
    need(J.total_count===1&&J.jobs.length===1,"complete one-job metadata");
    const job=J.jobs[0];
    need(job.id===157574175065&&job.run_id===R.id&&job.head_sha===R.head_sha,"actual job identity and head");
    need(job.status==="completed"&&job.conclusion==="failure","actual job failure");
    need(equal(job.steps.map(s=>s.number),[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48,49,50,51,52,53,54,55,56,57,58,59,60,61,62,63,64,65,66,67,68,133,134,135,136,137]),"all seventy-three actual steps");
    for(const s of job.steps)need(s.status==="completed"&&s.conclusion===(s.number===9?"failure":(s.number>=10&&s.number<=56)||s.number===61||s.number===66?"skipped":"success"),"exact actual step "+s.number);
    need(M.part_count===1&&M.parts.length===1&&M.parts[0].ordinal===0&&M.parts[0].offset_bytes===0,"one full terminal part");
    for(const k of ["blob_sha","bytes","sha256"])need(M.complete_terminal[k]===U.identity(seen.terminal.raw)[k]&&M.parts[0].pin[k]===M.complete_terminal[k],"whole terminal manifest "+k);
    const parsed=parseTerminal(seen.terminal.raw);
    need(parsed.line_count===2386&&parsed.objects.length===6,"full terminal line and observed object census");
    function one(status){const a=parsed.objects.filter(r=>r.value.status===status);need(a.length===1,"one actual "+status);return a[0];}
    const reporting=one("PASS_REPORTING_SUCCESSOR_FINITE_CPYTHON_NON_NATIVE");
    const activation=one("PASS_FINITE_SOURCE_ACTIVATION_CONTROLS");
    const consumers=one("PASS_FINITE_CONSUMER_SOURCE_ONLY");
    need(reporting.value.checks===17&&reporting.value.actual_native===false,"actual 17 finite reporting checks");
    need(activation.value.controls===25&&activation.value.configuration_controls===9&&activation.value.actual_native===false,"actual 25 transition and nine binder controls");
    need(consumers.value.checks===32&&consumers.value.actual_native===false,"actual 32 consumer controls");
    const tb=parsed.lines.map((r,i)=>r.text==="Traceback (most recent call last):"?i:-1).filter(i=>i>=0);
    need(tb.length===1,"exactly one actual traceback outside echoed code");
    let end=tb[0];while(end<parsed.lines.length&&!parsed.lines[end].text.startsWith("ValueError:"))end++;
    need(end<parsed.lines.length,"complete traceback terminal exception");
    const trace=parsed.lines.slice(tb[0],end+1);
    need(trace[trace.length-1].text==="ValueError: actual complete local DFS, export/import order and earlier module providers","exact actual source-gate predicate");
    need(trace.some(r=>r.text.includes("check_source.py")&&r.text.includes("line 554, in run")),"actual checker run frame 554");
    need(trace.some(r=>r.text.trim()==='need(local_order == list(parsed["definitions"])'),"actual local-order guard source frame");
    need(trace.some(r=>r.text.includes("activate_source_workspace.py")&&r.text.includes("line 186, in original_source")),"actual workspace activation caller 186");
    need(parsed.lines.some(r=>r.text==="##[error]Process completed with exit code 1."),"actual process exit one");
    const diagnostics=parsed.lines.filter(r=>r.text.startsWith("MSE4005_DIAGNOSTIC ")).map(r=>({line:r.line,original_log_line:r.original,exact_text:r.text,value:JSON.parse(r.text.slice("MSE4005_DIAGNOSTIC ".length))}));
    const completions=diagnostics.filter(r=>r.value.event==="DIAGNOSTIC_COMPLETION_ONLY");
    need(completions.length===1&&completions[0].value.native_qualification_granted===false&&completions[0].value.emitted===0,"diagnostic-only output carries no native qualification");
    need(A.total_count===4&&A.artifacts.length===4,"complete four-artifact metadata");
    need(I.expected_artifacts.length===4,"four exact artifact bindings");
    for(const artifact of A.artifacts){
      const expected=I.expected_artifacts.find(r=>r.id===artifact.id);
      need(!!expected&&artifact.name===expected.name&&artifact.size_in_bytes===expected.size_in_bytes&&artifact.digest===expected.digest&&artifact.expired===false,"actual whole artifact size/digest "+artifact.id);
      need(artifact.workflow_run.id===R.id&&artifact.workflow_run.head_sha===R.head_sha,"actual retained artifact run/head "+artifact.id);
      need(parsed.lines.some(r=>r.text==="SHA256 digest of uploaded artifact zip is "+artifact.digest.slice(7)),"actual complete artifact terminal digest "+artifact.id);
      need(parsed.lines.some(r=>r.text==="Artifact download URL: https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/"+R.id+"/artifacts/"+artifact.id),"actual complete artifact terminal ID "+artifact.id);
    }
    const archives=parsed.objects.filter(r=>r.value.status==="PASS_COMPLETE_MODE_PRESERVING_ARCHIVE_READBACK");
    need(archives.length===3&&archives.every(r=>r.value.qualification==="transport-only"),"three full archive readbacks are transport only");
    need(job.steps.find(r=>r.number===46).conclusion==="skipped"&&job.steps.find(r=>r.number===66).conclusion==="skipped","actual public installation and all27 permute execution skipped");
    const outcome={schema:"heptatorch.actual-r10-combined-source-failure.v1",status:"ACTUAL_FAILURE_SOURCE_ACTIVATION_BEFORE_HIA_COMPILER",
      run_id:R.id,job_id:job.id,head_sha:R.head_sha,workflow_path:R.path,run_status:R.status,run_conclusion:R.conclusion,
      job_status:job.status,job_conclusion:job.conclusion,started_at:job.started_at,completed_at:job.completed_at,
      failed_step:job.steps.find(s=>s.number===9),actual_CPython_finite_controls:{reporting:17,activation_transitions:25,configuration_binding:9,consumer:32},
      complete_current_SOURCE_admitted:false,actual_HIA_compiler_started:false,actual_native_started:false,actual_Torch_started:false,
      source_failure:{exception:trace[trace.length-1].text,traceback:trace.map(r=>r.text).join("\n"),start_line:trace[0].line,end_line:trace[trace.length-1].line,
       exact_module_or_disjunct_identified_in_terminal:false,old_bind_config_failure:false},
      source_scope:"Current R9 SOURCE S7f8 and native N948 are unchanged by R10 public event fix; this actual failure does not qualify current HIA or numerical execution.",
      retained_artifacts:A.artifacts.map(artifact=>({...artifact,downloaded:false,content_claimed:false})),
      complete_steps:job.steps,terminal:I.sources.terminal,terminal_manifest:I.sources.manifest,checks_count:checks.length,
      actual_qualification_transferred:false};
    return {schema:"heptatorch.complete-r10-combined-failure-analysis.v1",outcome,checks,checks_count:checks.length,
      inputs:I.sources,complete_observed_JSON:parsed.objects,complete_diagnostic_lines:diagnostics,
      complete_traceback_original_lines:trace.map(r=>r.original).join("\n"),full_terminal_line_count:parsed.line_count};
  }
  return {run,parseTerminal,encode};
}
