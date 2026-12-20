return function replayDptrMetadataSources(IO,fixed,U,gitBlob){
 "use strict";
 return (async()=>{
 const reads=[],cache=new Map(),need=(v,s)=>{if(!v)throw Error("dptr metadata replay: "+s);};
 const get=async row=>{const sha=row.blob_sha||row.blob;if(cache.has(sha)){const value=cache.get(sha);need(U.identity(value).bytes===row.bytes&&U.identity(value).sha256===row.sha256,"duplicate immutable expected identity");return value;}
 const r=await IO.readBlob(sha);const text=typeof r==="string"?r:r?.structuredContent?.content;if(typeof text!=="string"){if(IO.preserveReadFailure)await IO.preserveReadFailure(sha,r);throw Error("complete immutable body absent "+sha);}
 const id=U.identity(text);need(id.bytes===row.bytes&&id.sha256===row.sha256&&gitBlob(text,U)===sha,"whole immutable byte/SHA/Git "+sha);cache.set(sha,text);reads.push({blob_sha:sha,...id});return text;};
 const inputRaw=await get(fixed.input),deriveSource=await get(fixed.derive),reviewSource=await get(fixed.reviewer),expectedRaw=await get(fixed.expected_derivation),expectedReview=await get(fixed.expected_review),productionRaw=await get(fixed.production_roster);
 const input=JSON.parse(inputRaw),prod=JSON.parse(productionRaw);
 // Stable declared order is independent of tool completion order.
 for(const[key,s]of Object.entries(input.complete_sources)){const full=await get(s.origin);need(full===s.raw,"entire embedded original source "+key);}
 const derive=new Function(deriveSource)(),review=new Function(reviewSource)();
 const result=derive(input,U),actualRaw=JSON.stringify(result,null,2)+"\n";need(actualRaw===expectedRaw,"entire complete source derivation byte for byte");
 const reviewed=review(input,result,U),reviewedRaw=JSON.stringify(reviewed,null,2)+"\n";need(reviewedRaw===expectedReview,"entire complete finite source review byte for byte");
 need(prod.length===13,"whole thirteen production records");for(const row of prod){const raw=await get(row);need(raw===result.complete_files[row.path],"entire produced file "+row.path);}
 const sourceKeys=Object.keys(result.complete_files);need(sourceKeys.length===prod.length&&sourceKeys.every(path=>prod.some(r=>r.path===path)),"exact production path population");
 return {schema:"heptatorch.main3908.dptr-inline.original48.complete-source-replay.v1",status:"PASS_COMPLETE_SOURCE_REPLAY_AND_ALL13_PRODUCTION_BYTES",qualification:"SOURCE_ONLY",complete_source_input:U.identity(inputRaw),complete_derivation:U.identity(actualRaw),complete_finite_review:U.identity(reviewedRaw),construction_checks:result.check_count,finite_review_checks:reviewed.check_count,receiver_coordinate_edits:result.receiver_edits.length,all_complete_derived_bytes_equal:true,all_complete_review_bytes_equal:true,all13_production_bytes_equal:true,complete_read_roster:reads,unique_whole_blobs:reads.length,whole_read_bytes:reads.reduce((a,r)=>a+r.bytes,0),actual_ZIP_downloaded:false,actual_report_decoding:false,actual_TAR_opened:false,Python_executed:false,native_executed:false,Torch_executed:false,original_global_failure_reclassified:false,publication_by_root_only:true};
 })();
};
