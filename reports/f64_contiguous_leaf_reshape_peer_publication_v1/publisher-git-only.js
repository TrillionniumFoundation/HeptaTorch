async function completeExec(args){let r=await tools.exec_command(args),output=r.output;while(r.session_id){r=await tools.write_stdin({session_id:r.session_id,chars:"",yield_time_ms:1000,max_output_tokens:args.max_output_tokens||1000});output+=r.output;}return {...r,output};}
const P="/workspace/scratch/d5c0a953b5f8/HeptaTorch-compatibility776-numeric-review-publication-v2";
const all=load("numericPeerFinalRows"), verified=load("numericPeerVerifiedGit")||{};
let cursor=load("numericPeerUploadCursor")||0;
for(let block=0;block<20 && cursor<all.length;block++){
 const cache=load("numericPeerBodyCache")||{};
 const wanted=all.slice(cursor,cursor+6);
 let rows;
 if(wanted.every(r=>cache[r.path]?.git_blob===r.git_blob)){rows=wanted.map(r=>cache[r.path]);}
 else{const read=await completeExec({cmd:"python3 -I -S -B "+P+"/read_upload_rows.py --rows "+P+"/prepared-rows.json --start "+cursor+" --count 6",yield_time_ms:10000,max_output_tokens:400000});
 if(read.exit_code!==0)throw Error("read incomplete at "+cursor+" "+JSON.stringify({exit:read.exit_code,session:read.session_id,output:read.output.slice(0,2000)}));
 rows=JSON.parse(read.output);for(const row of rows)cache[row.path]=row;store("numericPeerBodyCache",cache);}
 const records=[];
 for(let k=0;k<rows.length;k+=3){
  const group=await Promise.allSettled(rows.slice(k,k+3).map(async row=>{
   if(verified[row.path]?.git_blob===row.git_blob)return {row:{path:row.path,bytes:row.bytes,sha256:row.sha256,git_blob:row.git_blob},ok:true,reused:true,prior:verified[row.path]};
   const rec={row:{path:row.path,bytes:row.bytes,sha256:row.sha256,git_blob:row.git_blob},ok:false};
   try{
    rec.created=await tools.mcp__codex_apps__github_create_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",encoding:"utf-8",content:row.content});
    if(rec.created.isError||rec.created.structuredContent?.sha!==row.git_blob)throw Error("create SHA mismatch");
    rec.fetched=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:row.git_blob});
    if(rec.fetched.isError||rec.fetched.structuredContent?.content!==row.content)throw Error("complete readback mismatch");
    rec.ok=true;
   }catch(e){rec.error=String(e);}
   return rec;
  }));
  for(const q of group)records.push(q.status==="fulfilled"?q.value:{ok:false,error:String(q.reason)});
 }
 store("numericPeerPendingFullSdk", {cursor, records});
 store("numericPeerFullSdkBatch"+String(cursor).padStart(5,"0"), records);
 const raw=JSON.stringify(records,null,2)+"\n";
 const created=await tools.mcp__codex_apps__github_create_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",encoding:"utf-8",content:raw});
 if(created.isError||!created.structuredContent?.sha)throw Error("SDK create failed");
 store("numericPeerGitOnlyPendingSdkCreate",{cursor,raw,created});
 const fetched=await tools.mcp__codex_apps__github_fetch_blob({repository_full_name:"TrillionniumFoundation/HeptaTorch",blob_sha:created.structuredContent.sha});
 if(fetched.isError||fetched.structuredContent?.content!==raw)throw Error("SDK readback mismatch");
 const sdks=load("numericPeerGitOnlySdkObjects")||[];
 sdks.push({path:"git-sdk/batch-"+String(cursor).padStart(5,"0")+".json",git_blob:created.structuredContent.sha,raw,whole_git_readback:true,create:created,readback:fetched});
 store("numericPeerGitOnlySdkObjects",sdks);
 for(const rec of records)if(rec.ok)verified[rec.row.path]={...rec.row,whole_git_readback:true,sdk_git_blob:created.structuredContent.sha};
 store("numericPeerVerifiedGit",verified);
 if(records.some(x=>!x.ok))throw Error("Git operation rejected; complete attempts saved as SDK Git blob");
 cursor+=rows.length;store("numericPeerUploadCursor",cursor);
 if((block+1)%5===0)notify({cursor,total:all.length,whole_git_readbacks:Object.keys(verified).length});
}
text({cursor,total:all.length,whole_git_readbacks:Object.keys(verified).length});
