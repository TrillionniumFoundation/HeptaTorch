async function runMainF32Current86FourteenEntry(IO,H) {
 const REVIEW={"path":"continuation/main_f32_current86_fourteen_forward_v1/review_source.js","blob_sha":"e0aa69d34ad1d2ab0d951f73d40dd25df41fd3ff","bytes":29335,"sha256":"0dca8509ae518f525f90056b4a79fc9a0ea8d1bfdd6ab1803befd45907937606"},SEALED={"path":"continuation/main_f32_current86_fourteen_forward_v1/complete-hosted-finding.json","blob_sha":"818ef6d36161e8536bcf62ce69cb3ad98e395569","bytes":169668,"sha256":"7d6949c8f56c50ca869fd6adb9d506886622a9706f34e20ea2a2cd494a15a0bb"};
 const code=await IO.read(REVIEW),sealed=await IO.read(SEALED);
 const value=await Function(code+";return runMainF32Current86FourteenReview")()(IO,H);
 const raw=JSON.stringify(value,null,2)+"\n";
 if(raw!==sealed)throw Error("complete independent fourteen-forward source finding differs");
 const got=H.identity(raw);
 if(got.blob_sha!==SEALED.blob_sha||got.bytes!==SEALED.bytes||got.sha256!==SEALED.sha256)throw Error("complete fourteen-forward source finding identity differs");
 return {status:"PASS_COMPLETE_ROOT_REPLAY",review:REVIEW,finding:SEALED,check_count:value.check_count,whole_read_count:value.whole_read_count,whole_read_bytes:value.whole_read_bytes,functions:4395,units:64,external_calls:24285,prior_parent_review_reexecuted:false,prior_source_peer_reexecuted:false,actual_CPython:false,actual_compiler:false,actual_linker:false,actual_native:false,numerical_qualification:false,compatibility_qualification:false};
}
return runMainF32Current86FourteenEntry;
