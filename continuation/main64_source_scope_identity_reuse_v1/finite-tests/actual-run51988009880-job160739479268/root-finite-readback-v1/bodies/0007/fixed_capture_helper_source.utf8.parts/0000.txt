function createCompletedJobCaptureFactory(H,IO,G,fetchLog,load,store,allowedSpecs,notify=()=>{}){
 const repo="TrillionniumFoundation/HeptaTorch";
 const equal=(a,b)=>a.bytes===b.bytes&&a.sha256===b.sha256&&a.blob_sha===b.blob_sha;
 async function saveComplete(prefix,name,raw){
  const id=H.identity(raw),pins=[];
  if(id.bytes<=550000){const pin=await IO.put(prefix+name,raw);return {value:{identity:id,storage:"whole-file",pin},pins:[pin]};}
  const chunks=[];let start=0,size=0;
  for(let i=0;i<raw.length;){const cp=raw.codePointAt(i),units=cp>65535?2:1,bytes=cp<128?1:cp<2048?2:cp<65536?3:4;
   if(size+bytes>400000){chunks.push(raw.slice(start,i));start=i;size=0;}size+=bytes;i+=units;}
  if(start<raw.length)chunks.push(raw.slice(start));
  let offset=0;const rows=[];
  for(let start=0;start<chunks.length;start+=4){const batch=chunks.slice(start,start+4);const results=await Promise.allSettled(batch.map((part,j)=>IO.put(prefix+name+".parts/"+String(start+j).padStart(4,"0")+".txt",part)));for(let j=0;j<results.length;j++){const result=results[j];if(result.status!=="fulfilled")throw result.reason;const pin=result.value;pins.push(pin);rows.push({ordinal:start+j,byte_offset:offset,pin});offset+=pin.bytes;}}
  if(offset!==id.bytes||chunks.join("")!==raw||!equal(H.identity(chunks.join("")),id))throw Error("whole UTF8 physical parts mismatch");
  const manifest={schema:"heptatorch.complete-UTF8-physical-parts.v1",logical_path:prefix+name,whole_identity:id,parts:rows,whole_forward_join_verified:true,partial_body_not_substituted:true};
  const pin=await IO.json(prefix+name+".complete-manifest.json",manifest);pins.push(pin);
  return {value:{identity:id,storage:"complete-UTF8-parts",manifest:pin,parts:rows},pins};
 }
 return async function capture(spec){
  const authorized=allowedSpecs.find(x=>x.run===spec.run&&x.job===spec.job&&x.head===spec.head&&x.workflow_path===spec.workflow_path&&x.job_name===spec.job_name&&x.prefix===spec.prefix);
  if(!authorized)throw Error("unregistered exact completed-job capture");
  if((load("R92:LogGETStops")??[]).includes(spec.run))throw Error("closed legacy run budget");
  const jobKey=String(spec.run)+":"+String(spec.job);
  const key="R309:JobCapture:"+jobKey,existing=load(key);
  if(existing)return {capture:existing.capture,status:existing.status,terminal:existing.terminal,reused:true};
  if(load("R309:JobCaptureIntent:"+jobKey))throw Error("existing durable job intent: no retry");
  const stops=load("R309:JobLogGETStops")??[];
  if(stops.includes(jobKey))throw Error("one-log-GET stop for exact job "+jobKey);
  if((load("R92:LogGETStops")??[]).some(x=>String(x)===String(spec.run)))throw Error("closed legacy run transport "+spec.run);
  const meta=await Promise.allSettled([G.getJSON("/actions/runs/"+spec.run),G.getJSON("/actions/runs/"+spec.run+"/jobs?per_page=100")]);
  if(meta.some(x=>x.status!=="fulfilled"))throw Error("terminal metadata unavailable");
  const run=meta[0].value,job=meta[1].value.jobs?.find(x=>x.id===spec.job);
  if(!job)throw Error("exact terminal job missing from run jobs");
  if(run.id!==spec.run||run.head_sha!==spec.head||job.head_sha!==spec.head||job.run_id!==spec.run
     ||run.path!==spec.workflow_path||job.name!==spec.job_name||job.status!=="completed"
     ||!["in_progress","completed"].includes(run.status)||run.run_attempt!==1||job.run_attempt!==run.run_attempt)
    throw Error("exact terminal run/job/head/workflow required");
  const intent={schema:"heptatorch.actual-completed-job.one-GET-intent.v1",repository:repo,...spec,maximum_log_GETs:1,qualification_claimed:false,run_metadata:run,job_metadata:job,
    interrupted_after_intent_requires_transport_stop_without_retry:true};
  const intentPin=await IO.json(spec.prefix+"capture-intent.json",intent);
  const latestStops=load("R309:JobLogGETStops")??[];
  if(latestStops.includes(jobKey)||load("R309:JobCaptureIntent:"+jobKey))throw Error("job transport reserved during metadata retention "+jobKey);
  if((load("R92:LogGETStops")??[]).some(x=>String(x)===String(spec.run)))throw Error("legacy run transport closed during metadata retention "+spec.run);
  store("R309:JobLogGETStops",[...new Set([...latestStops,jobKey])]);store("R309:JobCaptureIntent:"+jobKey,intentPin);
  notify({terminal_capture_intent:intentPin,run:spec.run,job:spec.job,maximum_log_GETs:1});
  let response,transportError=null;
  try{response=await fetchLog({repo_full_name:repo,job_id:spec.job});}
  catch(error){transportError=String(error);response={isError:true,transport_error:transportError};}
  store("R309:JobCaptureResponse:"+jobKey,response);
  const wrapper=await saveComplete(spec.prefix,"complete-tool-response.json",JSON.stringify(response,null,2)+"\n");
  let terminal=null,pins=[intentPin,...wrapper.pins],status,reason=null;
  const raw=response.structuredContent?.content;
  if(response.isError||typeof raw!=="string"||raw.length===0){
    status="TRANSPORT_STOP_NO_QUALIFICATION";reason=transportError??"tool error or missing complete raw UTF8 terminal";
  }else{
    const retained=await saveComplete(spec.prefix,"complete-terminal.txt",raw);
    terminal=retained.value;pins.push(...retained.pins);store("R309:JobTerminalRaw:"+jobKey,raw);
    status="COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION";
  }
  const summary={schema:"heptatorch.actual-completed-job.capture.v1",run:spec.run,job:spec.job,head:spec.head,
    workflow_path:spec.workflow_path,job_name:spec.job_name,run_attempt:run.run_attempt,status,qualification_claimed:false,
    observed_run_status:run.status,other_jobs_need_not_be_complete:true,legacy_run_budgets_unchanged:true,
    maximum_log_GETs:1,prefix:spec.prefix,intent:intentPin,wrapper:wrapper.value,terminal,
    transport_stop_reason:reason,original_run_conclusion:run.conclusion,original_job_conclusion:job.conclusion,
    original_failure_steps:job.steps.filter(s=>s.conclusion==="failure"),
    log_GET_count:1};
  const capturePin=await IO.json(spec.prefix+"capture.json",summary);pins.push(capturePin);
  const full={...summary,capture:capturePin,pins};store(key,full);
  return {capture:capturePin,status,terminal,pin_count:pins.length,original_failure_steps:summary.original_failure_steps};
 };
}