// Full-terminal analysis of the actual nested pre-compiler workflow-name failure.
function createNestedActivationFailureEvidence(U) {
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
 const checks=[],raws={},observations=[];
 const need=(ok,m)=>{if(!ok)throw Error(m);checks.push(m);};
 need(I.schema==="heptatorch.nested-sub.actual-activation-failure-input.v1","fixed input schema");
 for(const role of Object.keys(I.sources).sort()){
  const pin=I.sources[role],raw=await readWhole(pin),id=U.identity(raw);
  for(const k of ["blob_sha","bytes","sha256"])need(pin[k]===id[k],"whole "+role+" "+k);
  raws[role]=raw;observations.push({role,pin,complete_read:true});
 }
 const j=r=>JSON.parse(raws[r]);
 const R=j("run"),J=j("jobs"),A=j("artifacts"),C=j("config"),V=j("inverse"),B=j("basis"),M=j("manifest");
 need(R.id===51052186140&&R.head_sha==="9b9b3e68fe9345b661fd149df96a814bac976d00"&&R.status==="completed"&&R.conclusion==="failure","actual completed failed run and exact head");
 need(R.path===".github/workflows/hia-nested-sub-native-qualification.yml"&&R.name==="Nested Sub isolated native qualification"&&R.event==="push","actual original workflow path and display name");
 need(J.total_count===1&&J.jobs.length===1,"complete single job metadata");
 const job=J.jobs[0];
 need(job.id===157626807640&&job.head_sha===R.head_sha&&job.run_id===R.id&&job.status==="completed"&&job.conclusion==="failure","actual failed job bound to same run and head");
 need(equal(job.steps.map(s=>s.number),[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,37,38,39]),"complete original steps including post actions");
 for(const s of job.steps)need(s.status==="completed"&&s.conclusion===(s.number===6?"failure":s.number>=7&&s.number<=17?"skipped":"success"),"exact completed outcome for step "+s.number);
 need(job.steps.find(s=>s.number===6).name==="Execute complete own4005 SOURCE and activate only its three contract fields","actual failure is original source activation");
 need(B.actual_commit.sha===R.head_sha&&B.actual_commit.tree.sha==="b53739ce31330f1df6b588864df6ec7c604c9ddc"&&B.complete_actual_before_paths.length===3,"whole original actual commit source basis");
 for(const row of B.complete_actual_before_paths)need(row.actual_tree_entry.sha===row.pin.blob_sha&&row.whole_body_verified&&["workflow","activation","config"].some(r=>equal(I.sources[r],row.pin)),"whole committed original before "+row.pin.path);
 need(C.workflow_name==="Unified4005 F64 MSE scalar view44 native"&&C.workflow_name!==R.name,"actual workflow name differs from unchanged fixed configuration");
 need(raws.workflow.startsWith("name: "+R.name+"\n")&&raws.workflow.includes("\njobs:\n  native:\n"),"actual workflow declares that name and correct native job key");
 need(raws.activation.includes('and os.environ.get("GITHUB_WORKFLOW") == config["workflow_name"]')&&raws.activation.includes('and os.environ.get("GITHUB_JOB") == "native"'),"original strict runtime workflow and job predicates are present");
 need(C.activation_controller.blob_sha===I.sources.activation.blob_sha&&C.activation_controller.sha256===I.sources.activation.sha256&&C.activation_controller.bytes===I.sources.activation.bytes,"configuration binds entire original actual activation module");
 need(M.part_count===1&&M.parts.length===1&&M.parts[0].ordinal===0&&M.parts[0].offset_bytes===0&&equal(M.parts[0].pin,I.sources.terminal)&&equal(M.complete_terminal,U.identity(raws.terminal)),"full single-part terminal manifest");
 need(j("tool").structuredContent.content===raws.terminal,"entire fetched tool output contains exact complete saved terminal");
 const p=parseTerminal(raws.terminal),actualLines=p.lines.filter(x=>!x.text.includes("\u001b"));
 const errors=actualLines.filter(x=>x.text==="ValueError: one explicitly bound current GitHub job and commit");
 need(errors.length===1,"one exact actual exception outside echoed colored script");
 const errorLine=errors[0].line,trace=p.lines.slice(errorLine-11,errorLine).map(x=>x.original);
 need(trace.some(x=>x.includes('line 279, in main'))&&trace.some(x=>x.includes('line 35, in current_context'))&&trace.some(x=>x.includes('raise ValueError(message)')),"complete actual traceback frames identify unchanged context guard");
 const statuses=p.objects.map(x=>x.value.status);
 need(statuses.includes("PASS_REPORTING_SUCCESSOR_FINITE_CPYTHON_NON_NATIVE")&&statuses.includes("PASS_FINITE_SOURCE_ACTIVATION_CONTROLS")&&statuses.includes("PASS_FINITE_CONSUMER_SOURCE_ONLY")&&statuses.includes("PASS_COMPLETE_FIXTURE_FOUR_PYTHON_SOURCES_AND_ORIGINAL_NATIVE_COPY_ONLY"),"actual preceding Python and finite fixture checks");
 need(!statuses.some(x=>typeof x==="string"&&(/PASS_NATIVE_BUILD|PASS_UNIFIED4005_TWO_COLD|PASS_ACTUAL4005_SOURCE_BOUND|PASS_NESTED_SUB_TWO_COLD|PASS_STATE_COPY_NATIVE/.test(x))),"no actual SOURCE activation or HIA native pass before failure");
 need(V.before_utf8===raws.workflow&&V.after_utf8===raws.repaired&&equal(V.before,I.sources.workflow)&&equal(V.after,I.sources.repaired),"complete forward inverse preserves actual before and proposed after");
 need(V.edits.length===1&&V.edits[0].offset===0&&V.edits[0].occurrences===1,"exact one first-line edit");
 const edit=V.edits[0];
 need(edit.before==="name: "+R.name+"\n"&&edit.after==="name: "+C.workflow_name+"\n","only actual mismatching display name is corrected");
 need(raws.workflow===edit.before+raws.repaired.slice(edit.after.length)&&raws.repaired===edit.after+raws.workflow.slice(edit.before.length),"complete byte-for-byte forward and inverse");
 need(raws.repaired.slice(edit.after.length)===raws.workflow.slice(edit.before.length),"entire remaining workflow preserved");
 need(A.total_count===1&&A.artifacts.length===1,"complete artifact metadata page");
 const artifact=A.artifacts[0];
 need(artifact.id===17543499932&&artifact.size_in_bytes===500366&&artifact.workflow_run.id===R.id&&artifact.workflow_run.head_sha===R.head_sha&&artifact.digest==="sha256:98b347c121c66229b8ee76bdbfc4589962848c1b003e5f43a8dbb25f723aca1d","actual failed-run artifact identity");
 need(p.lines.some(x=>x.text==="SHA256 digest of uploaded artifact zip is "+artifact.digest.slice(7)),"full terminal upload digest matches independent artifact metadata");
 return {schema:"heptatorch.nested-sub.actual-activation-failure-evidence.v1",status:"OBSERVED_FAILURE_BEFORE_HIA_COMPILER_OR_NESTED_EXECUTION",run_id:R.id,job_id:job.id,head_sha:R.head_sha,workflow_path:R.path,run_url:R.html_url,complete_inputs:observations,checks,complete_steps:job.steps,complete_terminal:{identity:U.identity(raws.terminal),line_count:p.line_count,complete_JSON_observations:p.objects,complete_plain_pass_observations:p.plain_pass,exact_failure_traceback_lines:trace},cause:{actual_workflow_name:R.name,required_workflow_name:C.workflow_name,exception:errors[0],source:I.sources.activation,unchanged_guard:'os.environ.get("GITHUB_WORKFLOW") == config["workflow_name"]'},proposed_change:{before:I.sources.workflow,after:I.sources.repaired,complete_inverse:I.sources.inverse,only_first_display_name_line:true,actual_repaired_workflow_executed:false},qualifications:{actual_CPython_preflight:true,complete_HIA_SOURCE:false,actual_HIA_compiler:false,actual_nested_native:false,actual_Torch:false,all27_cases_skipped:true,full_PyTorch_compatibility:false},artifact_metadata:artifact,artifact_downloaded:false,ref_writes:false};
}
return {run,parseTerminal,encode};
}
