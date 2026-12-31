async function(batchCount){
 const freezer=eval("("+load("numeric:physical_failure:freezer_v3")+")");
 const rows=load("numeric:physical_failure:zip_part_rows");
 const q=s=>"'"+s.replace(/'/g,"'\\''")+"'";
 for(let batch=0;batch<batchCount;batch++){
  const start=load("numeric:physical_failure:next_part");
  if(start>=rows.length)break;
  const r=await Promise.allSettled(rows.slice(start,start+4).map(row=>freezer(row)));
  store("numeric:physical_failure:batch_results:"+start,r.map(x=>x.status==="fulfilled"?x:{status:x.status,reason:String(x.reason)}));
  if(r.some(x=>x.status!=="fulfilled"))throw Error("incomplete batch "+start+": "+JSON.stringify(r.map(x=>x.status)));
  const journal={schema:"heptatorch.original-artifact-complete-git-transport-batch-journal.v1",run_id:52979186692,artifact_id:18337414349,start_offset:16+start,previous_journal:load("numeric:physical_failure:last_journal"),files:r.map(x=>x.value)};
  const raw=JSON.stringify(journal,null,2)+"\n", n="zip-v3-journals/batch-"+String(start).padStart(4,"0")+".json", p="/workspace/heptatorch-physical-formal-failure-audit-v1/"+n;
  const wrote=await tools.apply_patch("*** Begin Patch\n*** Add File: "+p+"\n+"+raw.trimEnd().split("\n").join("\n+")+"\n*** End Patch");
  if(wrote.isError)throw Error("journal write failed");
  const py="from pathlib import Path\nimport hashlib,json\np=Path("+JSON.stringify(p)+");b=p.read_bytes()\nprint(json.dumps({'name':"+JSON.stringify(n)+",'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\\0'+b).hexdigest()}))";
  const rr=await tools.exec_command({cmd:"python -I -S -B -c "+q(py),workdir:"/tmp",max_output_tokens:1500});
  if(rr.exit_code!==0)throw Error("journal pin failed");
  const jr=await freezer(JSON.parse(rr.output));
  store("numeric:physical_failure:last_journal",jr.git_blob_sha);store("numeric:physical_failure:next_part",start+r.length);store("numeric:physical_failure:journal:"+start,jr);
  if(batch===batchCount-1||start+r.length===rows.length)text({complete_parts:start+r.length,total:rows.length,journal:jr.git_blob_sha});
 }
}
