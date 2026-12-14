function makeCreateOnlyPlan(V,files){
 const checks=[],plans=[];
 for(const row of files){
  const raw=V.utf8(row.text);if(raw.length!==row.bytes||V.sha256(raw)!==row.sha256||V.git(row.text)!==row.git_blob_sha1)throw Error("Whole C input "+row.kind);
  const upload_id="scope-own1565-closure-source-v3-"+row.kind+"-"+row.sha256.slice(0,16),chunks=[];
  for(let offset=0;offset<raw.length;offset+=65536){
   const part=raw.slice(offset,Math.min(offset+65536,raw.length));
   const req={action:"chunk",host:"ai395",path:row.path,upload_id,offset,data_base64:V.b64(part),size:raw.length,sha256:row.sha256,expected_version:"absent"};
   chunks.push({request:req,decoded_bytes:part.length,chunk_sha256:V.sha256(part)});
  }
  plans.push({kind:row.kind,path:row.path,input:{bytes:raw.length,sha256:row.sha256,git_blob_sha1:row.git_blob_sha1},expected_absent:true,positive_mode_required:384,positive_nlink_required:1,upload_id,chunk_requests:chunks,commit_request:{action:"commit",host:"ai395",path:row.path,upload_id,size:raw.length,sha256:row.sha256,expected_version:"absent"},independent_file_info_request:{host:"ai395",path:row.path},whole_readback:{host:"ai395",path:row.path,chunk_limit:65536,version:"bind to the independent positive file_info; every page must match this exact version",whole_bytes:raw.length,whole_sha256:row.sha256,whole_git_blob_sha1:row.git_blob_sha1}});
  checks.push({kind:row.kind,bytes:raw.length,chunks:chunks.length,upload_id});
 }
 return {schema:"scope.own1565.exact-create-only-four-C-plan.v3",files:plans,checks,chunk_limit:65536,total_decoded_bytes:files.reduce((s,r)=>s+r.bytes,0),total_chunk_requests:plans.reduce((s,r)=>s+r.chunk_requests.length,0),commit_requests:4,all_paths_expected_absent:true,mandatory_same_version_whole_readback:true,H_authorized:false,C_authorized:false,do_not_replay_unknown_commit_or_write:true};
}
