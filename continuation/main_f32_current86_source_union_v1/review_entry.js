async function runMainF32Current86UnionEntry(IO,H) {
 const REVIEW={"path":"continuation/main_f32_current86_source_union_v1/review_source.js","blob_sha":"ef6a265f961da9eaae893de528f40fb404016ba1","bytes":20531,"sha256":"fcf45653f753b96f77ad9538a05686228a75007411a5f92fa57d8827c78fdbc5"}, SEALED={"path":"continuation/main_f32_current86_source_union_v1/complete-hosted-finding.json","blob_sha":"dbb1eb061aa2f065b9279a373984efb63bb52bdd","bytes":287912,"sha256":"b14a9b35572f52f3c23739d1da3177fb33d1234d8b3ebc3744654217dc53e51e"};
 const reviewRaw=await IO.read(REVIEW),sealedRaw=await IO.read(SEALED);
 const value=await Function(reviewRaw+";return runMainF32Current86UnionReview")()(IO,H);
 const raw=JSON.stringify(value,null,2)+"\n";
 if(raw!==sealedRaw)throw Error("complete independent main64/current86 union finding differs");
 const id=H.identity(raw);
 if(id.blob_sha!==SEALED.blob_sha||id.bytes!==SEALED.bytes||id.sha256!==SEALED.sha256)throw Error("complete sealed union identity differs");
 return {status:"PASS_COMPLETE_ROOT_REPLAY",review:REVIEW,finding:SEALED,check_count:value.check_count,whole_read_count:value.whole_read_count,whole_read_bytes:value.whole_read_bytes,source_only:true,actual_CPython:false,actual_compiler:false,actual_linker:false,actual_native:false,numerical_qualification:false,public_API_merge_complete:false};
}
