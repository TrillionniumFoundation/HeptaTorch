async function executeRetainedInt643439Run2(tools,load,store,notify) {
 "use strict";
 const repo=load("repo"),p=load("retainedRun2:packet"),preparation=load("retainedRun2:preparation"),wrapper=load("retainedRun2:wrapper");
 const I=new Function(load("identityCode"))(),freeze=new Function("tools","load","store","return "+load("rootFreezeCode"))(tools,load,store);
 const ns="retainedInt643439Run2",base="reports/retained_bool_ordinary57_int64_3439_v1/literal-owner-run2";
 const prepPin={blob:preparation.blob,bytes:preparation.bytes,sha256:preparation.sha256},wrapperPin={blob:wrapper.blob,bytes:wrapper.bytes,sha256:wrapper.sha256};
 if(!load(ns+":driver-locator"))throw Error("execution host driver not frozen");
 store(ns+":rows",[load(ns+":driver-locator")]);store(ns+":indexes",[]);store(ns+":status","RUNNING");
 async function freezeRaw(raw,label){
  if(typeof raw!=="string")throw Error("raw capture required");
  const whole=I.identity(raw),parts=[],slug=label.replace(/[^A-Za-z0-9._-]/g,"-");let bytes=0;
  for(let off=0,n=0;off<raw.length;off+=2500000,n++){
   const part=raw.slice(off,off+2500000),row=await freeze(base+"/"+slug+"/part-"+String(n).padStart(2,"0")+".jsonpart",part,ns);
   parts.push({...row,part:n,offset_bytes:bytes,offset_characters:off});bytes+=row.bytes;
   const rows=load(ns+":rows");rows.push(row);store(ns+":rows",rows);
  }
  if(bytes!==whole.bytes)throw Error("capture byte extent");
  const index={schema:"heptatorch.retained-int64-3439.complete-execution-parts.v1",label,whole,parts,preparation_commit:"77cccb53a37c51efb02d87d8f017a0cb9ce69823",source:p.complete_candidate_source_index.source,execution_host:load(ns+":driver-locator"),complete_raw_json_preserved:true,native_executed:false,Torch_executed:false};
  const row=await freeze(base+"/"+slug+"/index.json",JSON.stringify(index,null,2)+"\n",ns);
  const rows=load(ns+":rows");rows.push(row);store(ns+":rows",rows);
  const indexes=load(ns+":indexes");indexes.push({label,row,whole,parts:parts.length});store(ns+":indexes",indexes);
  if(label==="final")store(ns+":final-raw",raw);
  notify({retained_run2_frozen:label,index:row,whole,parts:parts.length});
  return {...row,whole,parts:parts.length};
 }
 const run=new Function("return ("+wrapper.raw+");")();
 const result=await run({packet:p,preparation_locator:prepPin,wrapper_locator:wrapperPin,
 readBlobRawString:async blob=>{const g=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:repo,blob_sha:blob});const raw=g.structuredContent?.content;if(g.isError||typeof raw!=="string")throw Error("whole source blob unavailable");return raw;},
 freezeRaw,notifyProgress:message=>{store(ns+":progress",message);notify({retained_run2_progress:message});}});
 store(ns+":result",result);const final=JSON.parse(load(ns+":final-raw")),report=final.complete_report;
 store(ns+":status",report?.status||final.status||"FINAL_REQUIRES_REVIEW");
 return{result,status:report?.status||final.status,frames:report?.complete_public_histories?.length,states:report?Object.keys(report.complete_states).length:0,observations:report?.complete_tensor_observations?.length,boundaries:report?.complete_retained_boundaries?.length,error:report?.error||final.error};
}