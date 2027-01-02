(async function transferA79OriginalFiles(limit){
const C=eval(load("source:codec:raw")),D=eval(load("a79:viewDecoder").raw),up=eval("("+load("source:upload")+")");
const rows=load("a79:rows"),prefix=load("a79:prefix"),base="/home/qq/HeptaTorch-work/root-a79-recovery-r68-v1/complete-originals-custody-v1",stage="/home/qq/HeptaTorch-work/root-git-cp269-v1/a79-custody-stage-v1";
const source=(row)=>{if(!row.path.startsWith(prefix+"/"))throw Error("fixed install prefix");const n=row.path.slice(prefix.length+1);if(/^parts\/[0-9]{4}\.json$/.test(n)||n==="INDEX.json")return base+"/"+n;if(n==="CAPTURE_REPORT.json")return base+"/REPORT.json";const map={"PREPARE_A79_GIT_OBJECTS.py":"PREPARE_A79_GIT_OBJECTS.py","STAGING_REQUEST.json":"REQUEST.json","READBACK_REPORT.json":"READBACK_REPORT.json","COMPLETE_DELIVERY.json":"COMPLETE_DELIVERY.json"};if(!map[n])throw Error("unmapped original source role");return stage+"/"+map[n]};
const done=new Map((load("a79:completedRows")||[]).map(r=>[r.path,r]));
for(const r of rows){const p=load("a79:created:"+r.sha);if(p)done.set(r.path,p);}
const missing=rows.filter(r=>!done.has(r.path));missing.sort((a,b)=>Number(/\/parts\//.test(a.path))-Number(/\/parts\//.test(b.path))||a.path.localeCompare(b.path));
const picked=missing.slice(0,limit),started=Date.now();
for(let i=0;i<picked.length;i+=2){
 const group=picked.slice(i,i+2);
 const result=await Promise.allSettled(group.map(async row=>{
  const path=source(row),request={path:"ssh://ai395"+path,full:true};
  const r=await tools.mcp__codex_apps__h_view(request);
  if(r.isError||r.content?.length!==1||r.content[0].type!=="text"){const errorBody=r.content?.filter(x=>x.type==="text").map(x=>x.text).join("\n")||JSON.stringify(r);const errorPin=await up(errorBody);store("a79:refusedView:"+row.sha,{request,errorPin,isError:r.isError===true});throw Error("complete original H view refused "+path+"; original response "+errorPin.sha);}
  const d=D(r.content[0].text,row,C);const p=await up(d.raw);
  if(p.sha!==row.sha||p.bytes!==row.bytes||p.sha256!==row.sha256)throw Error("original source/Git whole body mismatch");
  const rr={...row,whole_Git_readback_equal:true,source_path:path,transport_method:"complete_H_view_exact_full_original_pin",view_request:request,view_observation:d.observation,physical_file_version_not_inferred:true};
  store("a79:created:"+row.sha,rr);return rr;
 }));
 let error=null;for(const r of result){if(r.status==="fulfilled")done.set(r.value.path,r.value);else error=String(r.reason?.stack||r.reason);}
 const complete=rows.filter(r=>done.has(r.path)).map(r=>done.get(r.path));store("a79:completedRows",complete);
 if(complete.length%8===0||i+2>=picked.length||error){const p={schema:"heptatorch.a79.remote-Git-original-custody-progress.v1",stage_report:load("a79:REPORT.json").pin,decoder:load("a79:viewDecoder").pin,complete:complete.length,expected:rows.length,whole_Git_readback_payload_bytes:complete.reduce((n,r)=>n+r.bytes,0),rows:complete,original_executions_repeated:false,remote_refs_written:false,error};const textBody=JSON.stringify(p,null,2)+"\n";const pin=await up(textBody);store("a79:progressPin",pin);store("a79:progressRaw",textBody);}
 notify({a79_complete:complete.length,expected:rows.length,remaining:rows.length-complete.length,elapsed_batch_ms:Date.now()-started,checkpoint:load("a79:progressPin")});
 if(error)throw Error(error);
}
return {complete:done.size,expected:rows.length,progress:load("a79:progressPin"),elapsed_ms:Date.now()-started};
})