function makeTerminalCapture(H,IO,G,T,load,store){
  const repo="TrillionniumFoundation/HeptaTorch",limit=550000;
  function chunks(text){
    if(typeof text!=="string")throw Error("whole UTF-8 string required");
    let start=0,n=0,parts=[];
    for(let at=0;at<text.length;){
      const cp=text.codePointAt(at),wide=cp>65535?2:1;
      if(cp>=55296&&cp<=57343)throw Error("unpaired Unicode surrogate");
      const count=cp<128?1:cp<2048?2:cp<65536?3:4;
      if(n+count>limit){parts.push(text.slice(start,at));start=at;n=0;}
      n+=count;at+=wide;
    }
    parts.push(text.slice(start));return parts;
  }
  return async function capture(spec){
    const key="TerminalOnce:"+spec.run+":"+spec.job;
    if(load(key))throw Error("terminal GET already reserved or stopped: "+key);
    if(!spec.prefix.endsWith("/")||!spec.workflow_path||!spec.head)throw Error("fixed complete capture identity missing");
    const read=await Promise.allSettled([G.getJSON("/actions/runs/"+spec.run),G.getJSON("/actions/runs/"+spec.run+"/jobs?per_page=100")]);
    for(const x of read)if(x.status!=="fulfilled")throw Error("metadata read failed before reservation");
    const run=read[0].value,jobs=read[1].value,job=jobs.jobs.find(j=>j.id===spec.job);
    if(run.id!==spec.run||run.head_sha!==spec.head||run.path!==spec.workflow_path||run.run_attempt!==1||run.status!=="completed"||!job||job.status!=="completed"||job.run_id!==spec.run||(job.head_sha&&job.head_sha!==spec.head)||(job.run_attempt&&job.run_attempt!==1))throw Error("terminal fixed tuple mismatch");
    const pins=[];
    async function save(path,raw){
      const identity=H.identity(raw),parts=chunks(raw);
      if(parts.length===1){const pin=await IO.put(spec.prefix+path,raw);pins.push({...pin,before:null});return {identity,storage:"whole-file",pin};}
      const rows=[];
      for(let i=0;i<parts.length;i++){const p=await IO.put(spec.prefix+path+".part"+String(i).padStart(4,"0")+".utf8",parts[i]);pins.push({...p,before:null});rows.push({ordinal:i,...p});}
      const value={schema:"heptatorch.complete-utf8-parts.v1",logical_name:path,identity,part_count:rows.length,parts:rows};
      const manifest=await IO.put(spec.prefix+path+".complete-parts.json",JSON.stringify(value,null,2)+"\n");pins.push({...manifest,before:null});
      return {identity,storage:"whole-ordered-utf8-parts",manifest,parts:rows};
    }
    const state={schema:"heptatorch.root-terminal-capture-once.v1",run:spec.run,job:spec.job,head:spec.head,workflow_path:spec.workflow_path,run_attempt:1,status:"RESERVED_BEFORE_LOG_GET",qualification_claimed:false,maximum_log_GETs:1,prefix:spec.prefix};
    store(key,state);
    const intent=await save("capture-intent.json",JSON.stringify({...state,complete_run:run,complete_jobs:jobs,complete_target_job:job},null,2)+"\n");
    state.intent=intent;store(key,state);
    let response,thrown=null;
    state.status="LOG_GET_DISPATCHED_NO_RETRY";store(key,state);
    try {response=await T({job_id:spec.job,repo_full_name:repo});}
    catch(e){thrown={name:e?.name||"Error",message:String(e?.message||e)};response={transport_exception:thrown};}
    state.complete_response=response;store(key,state);
    const wrapper=await save("complete-tool-response.json",JSON.stringify(response,null,2)+"\n");
    const raw=response?.structuredContent?.content;
    let terminal=null,reason=null;
    if(thrown)reason="THROWN_TRANSPORT_ERROR";
    else if(response?.isError)reason="TOOL_ERROR";
    else if(typeof raw!=="string")reason="MISSING_COMPLETE_UTF8_CONTENT";
    else {try{terminal=await save("complete-terminal.txt",raw);}catch(e){state.status="COMPLETE_RESPONSE_RETAINED_TERMINAL_PERSIST_FAILED_STOP";state.persistence_error=String(e);store(key,state);throw e;}}
    const result={...state,status:reason?"TERMINAL_TRANSPORT_STOP_NO_RETRY":"COMPLETE_TERMINAL_CAPTURED_NO_QUALIFICATION",intent,wrapper,terminal,transport_stop_reason:reason,complete_response:undefined,original_run_conclusion:run.conclusion,original_job_conclusion:job.conclusion,original_failure_steps:job.steps.filter(s=>s.conclusion==="failure"||s.conclusion==="cancelled"),log_GET_count:1};
    const capture=await IO.put(spec.prefix+"capture.json",JSON.stringify(result,null,2)+"\n");pins.push({...capture,before:null});
    const output={...result,capture,pins};store(key,output);store("R81:Capture:"+spec.run,output);
    if(terminal)store("R81:TerminalRaw:"+spec.run,raw);
    return {capture,status:result.status,terminal:terminal?{identity:terminal.identity,storage:terminal.storage,part_count:terminal.parts?.length||1}:null,pin_count:pins.length,original_failure_steps:result.original_failure_steps};
  };
}
