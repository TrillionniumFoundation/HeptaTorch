
function fns(){return eval("(function(){"+load("C84_orchestrator")+"\nreturn {normal,publish};})()");}
function shq(s){return "'"+String(s).replace(/'/g,"'\\''")+"'";}
async function acceptBatch(value){
 const ck=load("original76_v5_download_checkpoint"), files=value.files;
 if(value.truncated||!Array.isArray(files))throw Error("invalid whole H batch");
 const rs=await Promise.allSettled(files.map(async file=>{
  const meta={...file};delete meta.text;
  const r=await tools.exec_command({cmd:"python3 -I -S -B /workspace/scratch/d5c0a953b5f8/HeptaTorch-original76-v5-publication-v1/accept_h_part.py "+shq(JSON.stringify(meta))+" "+shq(file.text),max_output_tokens:1800});
  if(r.exit_code!==0)throw Error(r.output);
  const row=JSON.parse(r.output),i=row.offset/48000;
  if(ck.records[String(i)]&&JSON.stringify(ck.records[String(i)])!==JSON.stringify(row))throw Error("changed download record");
  ck.records[String(i)]=row;store("original76_v5_download_checkpoint",ck);return i;
 }));
 const errors=rs.filter(r=>r.status==="rejected");if(errors.length)throw Error(errors.map(r=>String(r.reason)).join("\n"));
 const p=await tools.exec_command({cmd:"python3 -I -S -B /workspace/scratch/d5c0a953b5f8/HeptaTorch-original76-v5-publication-v1/checkpoint.py",max_output_tokens:1500});if(p.exit_code!==0)throw Error(p.output);
 return {accepted:rs.map(x=>x.value),checkpoint:JSON.parse(p.output)};
}
async function pullNext(){
 const ck=load("original76_v5_download_checkpoint"), missing=[];
 for(let i=0;i<243&&missing.length<4;i++)if(!ck.records[String(i)])missing.push(i);
 if(!missing.length)return {complete:true};
 const paths=missing.map(i=>"/var/tmp/HeptaTorch-root-original76-NG3951-getters-v5/publication-transport-v1/base64-parts-v1/part-"+String(i).padStart(4,"0")+".b64");
 const response=await tools.mcp__codex_apps__h_read_multiple_files({host:"ai395",paths,max_file_bytes:65536,max_response_bytes:262144});
 store("original76_v5_Hbatch_"+missing.join("_"),response);
 let value;try{value=fns().normal(response);}catch(e){return {missing,error:String(e).slice(0,1400)};}
 if(value.files.length!==paths.length||value.files.some(x=>!paths.includes(x.path)))throw Error("wrong H whole batch");
 return acceptBatch(value);
}
async function publishReady(count=8){
 const rows=Object.values(load("original76_v5_download_checkpoint").records).sort((a,b)=>a.offset-b.offset).map(r=>({path:"tools/current_runtime/original76_ng3951_v1/transport/"+r.part,source:r.source,mode:"100644",bytes:r.bytes,sha256:r.sha256,git_blob:r.git_blob}));
 const result=await fns().publish(rows,load("original76_v5_published")||{},"original76_v5_published",count);
 return {published:result.total_done,downloaded:rows.length};
}

