// Parse the complete actual scalar-baseline GitHub terminal, preserving every source span.
// No HIA execution or numerical result is created by this parser.
function createR10StandaloneFailureParser(U) {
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
    need(I.schema==="heptatorch.r10.actual-standalone-source-failure-input.v1","fixed actual input schema");
    for(const[role,pin]of Object.entries(I.sources)){const raw=await readWhole(pin),id=U.identity(raw);for(const k of ["blob_sha","bytes","sha256"])need(id[k]===pin[k],"complete "+role+" "+k);seen[role]={pin,raw};}
    const R=JSON.parse(seen.run.raw),J=JSON.parse(seen.jobs.raw),A=JSON.parse(seen.artifacts.raw),M=JSON.parse(seen.manifest.raw);
    need(R.id===51029090930&&R.head_sha==="6db683cf0d09b29b0ae16fd56ebdf4c7956c7868","actual run and R10 head");
    need(R.status==="completed"&&R.conclusion==="failure"&&R.event==="push","actual completed failed push");
    need(R.path===".github/workflows/hia-unified4005-f64-mse-scalar-view44-native.yml","actual standalone workflow path");
    need(J.total_count===1&&J.jobs.length===1,"complete one-job metadata");
    const job=J.jobs[0];
    need(job.id===157549705282&&job.run_id===R.id&&job.head_sha===R.head_sha,"actual job identity and head");
    need(job.status==="completed"&&job.conclusion==="failure","actual job failure");
    need(equal(job.steps.map(s=>s.number),[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,29,30,31]),"all eighteen actual steps");
    for(const s of job.steps)need(s.status==="completed"&&s.conclusion===(s.number===5?"failure":s.number>=6&&s.number<=13?"skipped":"success"),"exact actual step "+s.number);
    need(M.part_count===1&&M.parts.length===1&&M.parts[0].ordinal===0&&M.parts[0].offset_bytes===0,"one full terminal part");
    for(const k of ["blob_sha","bytes","sha256"])need(M.complete_terminal[k]===U.identity(seen.terminal.raw)[k]&&M.parts[0].pin[k]===M.complete_terminal[k],"whole terminal manifest "+k);
    const parsed=parseTerminal(seen.terminal.raw);
    need(parsed.line_count===1111&&parsed.objects.length===3,"full terminal line and observed object census");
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
    need(trace.some(r=>r.text.includes("activate_source.py")&&r.text.includes("line 132, in original_source")),"actual activation caller 132");
    need(parsed.lines.some(r=>r.text==="##[error]Process completed with exit code 1."),"actual process exit one");
    const diagnostics=parsed.lines.filter(r=>r.text.startsWith("MSE4005_DIAGNOSTIC ")).map(r=>({line:r.line,original_log_line:r.original,exact_text:r.text,value:JSON.parse(r.text.slice("MSE4005_DIAGNOSTIC ".length))}));
    const completions=diagnostics.filter(r=>r.value.event==="DIAGNOSTIC_COMPLETION_ONLY");
    need(completions.length===1&&completions[0].value.native_qualification_granted===false&&completions[0].value.emitted===0,"diagnostic-only output carries no native qualification");
    need(A.total_count===1&&A.artifacts.length===1,"complete one-artifact metadata");
    const artifact=A.artifacts[0];
    need(artifact.id===17535342354&&artifact.workflow_run.id===R.id&&artifact.workflow_run.head_sha===R.head_sha,"actual retained artifact run/head");
    need(artifact.size_in_bytes===2278418&&artifact.digest==="sha256:494a29c9b67b79fe850f5062c6157b084d2b013710b6ea4f149e32ae6d65fd10","actual artifact complete size/digest");
    need(parsed.lines.some(r=>r.text.includes("Final size is 2278418 bytes. Artifact ID is 17535342354")),"artifact upload terminal corroboration");
    need(parsed.lines.some(r=>r.text==="SHA256 digest of uploaded artifact zip is 494a29c9b67b79fe850f5062c6157b084d2b013710b6ea4f149e32ae6d65fd10"),"artifact terminal digest corroboration");
    const outcome={schema:"heptatorch.actual-r10-standalone-source-failure.v1",status:"ACTUAL_FAILURE_SOURCE_ACTIVATION_BEFORE_HIA_COMPILER",
      run_id:R.id,job_id:job.id,head_sha:R.head_sha,workflow_path:R.path,run_status:R.status,run_conclusion:R.conclusion,
      job_status:job.status,job_conclusion:job.conclusion,started_at:job.started_at,completed_at:job.completed_at,
      failed_step:job.steps.find(s=>s.number===5),actual_CPython_finite_controls:{reporting:17,activation_transitions:25,configuration_binding:9,consumer:32},
      complete_current_SOURCE_admitted:false,actual_HIA_compiler_started:false,actual_native_started:false,actual_Torch_started:false,
      source_failure:{exception:trace[trace.length-1].text,traceback:trace.map(r=>r.text).join("\n"),start_line:trace[0].line,end_line:trace[trace.length-1].line,
       exact_module_or_disjunct_identified_in_terminal:false,old_bind_config_failure:false},
      source_scope:"Current R9 SOURCE S7f8 and native N948 are unchanged by R10 public event fix; this actual failure does not qualify current HIA or numerical execution.",
      retained_artifact:{...artifact,downloaded:false,content_claimed:false},
      complete_steps:job.steps,terminal:I.sources.terminal,terminal_manifest:I.sources.manifest,checks_count:checks.length,
      actual_qualification_transferred:false};
    return {schema:"heptatorch.complete-r10-standalone-failure-analysis.v1",outcome,checks,checks_count:checks.length,
      inputs:I.sources,complete_observed_JSON:parsed.objects,complete_diagnostic_lines:diagnostics,
      complete_traceback_original_lines:trace.map(r=>r.original).join("\n"),full_terminal_line_count:parsed.line_count};
  }
  return {run,parseTerminal,encode};
}
