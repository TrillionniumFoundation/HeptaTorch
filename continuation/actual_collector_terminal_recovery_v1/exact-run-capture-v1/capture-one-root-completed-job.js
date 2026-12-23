async function captureOneRootCompletedJob(E, R, J, getLog, IO, H, load, store) {
  const need=(v,m)=>{if(!v)throw new Error(m);};
  need(E.owner==="/root" && E.maximum_new_log_capture_attempts===1,
       "explicit exact-run owner and one-attempt limit");
  need(R.id===E.run_id && R.head_sha===E.head && R.path===E.workflow &&
       R.run_attempt===1 && ((R.status==="completed" && typeof R.conclusion==="string") ||
        (E.completed_job_in_active_run===true && ["queued","pending","in_progress"].includes(R.status) && R.conclusion===null)),
       "complete observed run identity and explicit completed-job scope before log GET");
  need(J.id===E.job_id && J.run_id===E.run_id && J.head_sha===E.head &&
       J.status==="completed" && typeof J.conclusion==="string",
       "complete terminal job identity before log GET");
  const key="TerminalOnce:"+E.run_id+":"+E.job_id;
  need(!load(key), "terminal request already reserved or attempted; do not retry");
  const intent={schema:"heptatorch.exact-run.single-terminal-log-intent.v1",
    owner:E.owner,run_id:E.run_id,job_id:E.job_id,head:E.head,
    workflow:E.workflow,run_attempt:R.run_attempt,run_conclusion:R.conclusion,
    job_conclusion:J.conclusion,maximum_attempts:1,capture_attempts:1,
    state:"RESERVED_BEFORE_ONE_LOG_GET",complete_observed_run:R,complete_terminal_job:J};
  store(key,intent);
  const intentPin=await IO.json(E.prefix+"single-terminal-log-intent.json",intent);
  store(key,{...intent,intent_pin:intentPin});
  async function persistText(path,raw){
    need(typeof raw==="string","text payload");
    const whole=H.identity(raw),parts=[];
    if(whole.bytes<=600000){
      const pin=await IO.put(path,raw);
      return {kind:"whole-file",pin,complete_identity:whole};
    }
    let at=0,offset=0,ordinal=0;
    while(at<raw.length){
      let end=Math.min(raw.length,at+600000);
      if(end<raw.length && /[\uD800-\uDBFF]/.test(raw[end-1]))end--;
      let part=raw.slice(at,end);
      if(H.utf8(part).length>600000){
        let lo=at+1,hi=end;
        while(lo<hi){
          const mid=lo+Math.ceil((hi-lo)/2);
          if(H.utf8(raw.slice(at,mid)).length<=600000)lo=mid;
          else hi=mid-1;
        }
        end=lo;
        if(end<raw.length && /[\uD800-\uDBFF]/.test(raw[end-1]))end--;
        part=raw.slice(at,end);
      }
      need(end>at && H.utf8(part).length<=600000,"bounded complete UTF8 part");
      const pin=await IO.put(path+".parts/part-"+String(ordinal).padStart(5,"0")+".txt",part);
      parts.push({ordinal,offset_bytes:offset,pin});
      offset+=pin.bytes;at=end;ordinal++;
      store(key+":parts:"+path,{complete_identity:whole,complete:false,parts});
    }
    need(offset===whole.bytes,"complete byte count");
    const manifest={schema:"heptatorch.complete-UTF8-parts.v1",path,
      complete_identity:whole,part_count:parts.length,part_bytes_bound:600000,
      complete:true,parts};
    const pin=await IO.json(path+".parts-manifest.json",manifest);
    store(key+":parts:"+path,manifest);
    return {kind:"complete-parts",pin,complete_identity:whole,parts};
  }
  let returned,thrown=null;
  try {
    returned=await getLog({job_id:E.job_id,repo_full_name:"TrillionniumFoundation/HeptaTorch"});
    store(key+":complete-tool-return",returned);
  } catch(error) {
    thrown={name:String(error?.name),message:String(error?.message),stack:String(error?.stack),
      complete_own_properties:Object.fromEntries(Object.getOwnPropertyNames(error??{}).map(k=>[k,String(error[k])]))};
    store(key+":complete-thrown-transport-error",thrown);
  }
  const result={schema:"heptatorch.exact-run.single-terminal-log-capture.v1",
    intent:intentPin,capture_attempts:1,maximum_attempts:1,source:E,
    tool_returned:thrown===null,automatic_retry_allowed:false,
    experiment_status_inferred_from_transport:false};
  if(thrown!==null){
    result.status="TERMINAL_LOG_TRANSPORT_THROWN_STOP";
    result.complete_transport_exception=thrown;
  } else {
    const wrapper=JSON.stringify(returned,null,2)+"\n";
    result.complete_tool_wrapper=await persistText(E.prefix+"complete-job-log-tool-return.json",wrapper);
    const raw=returned?.structuredContent?.content;
    if(returned?.isError || typeof raw!=="string"){
      result.status="TERMINAL_LOG_TOOL_FAILURE_STOP";
    } else {
      result.complete_terminal=await persistText(E.prefix+"complete-terminal.txt",raw);
      result.status="COMPLETE_ORIGINAL_TERMINAL_PRESERVED_NOT_YET_DECODED";
    }
  }
  const resultPin=await IO.json(E.prefix+"single-terminal-log-capture.json",result);
  store(key+":complete-capture",{pin:resultPin,value:result});
  store(key,{...intent,intent_pin:intentPin,state:result.status,capture_result:resultPin});
  return {pin:resultPin,value:result};
}