async function runMainF32Current86AdamWEntry(IO,H) {
 const REVIEW={"path":"continuation/main_f32_current86_adamw_v1/review_source.js","blob_sha":"125cbcec9abd4534fd9a9722a01989c7785325b6","bytes":26586,"sha256":"39d1e93f8e351b39851a3a23a9763f06350adfd08c340bdeb6b16dbd49aaf5aa"},SEALED={"path":"continuation/main_f32_current86_adamw_v1/complete-hosted-finding.json","blob_sha":"c9a4c3cb13feee051ed4ea227cc8ff4a342233b2","bytes":153044,"sha256":"86466405e20309af609d592e856a0a62b9de66971931ab88fb997ec1f9a9de5e"};
 const code=await IO.read(REVIEW),sealed=await IO.read(SEALED);
 const value=await Function(code+";return runMainF32Current86AdamWReview")()(IO,H);
 const raw=JSON.stringify(value,null,2)+"\n";
 if(raw!==sealed)throw Error("complete independent AdamW source finding differs");
 const got=H.identity(raw);
 if(got.blob_sha!==SEALED.blob_sha||got.bytes!==SEALED.bytes||got.sha256!==SEALED.sha256)throw Error("complete AdamW source finding identity differs");
 return {status:"PASS_COMPLETE_ROOT_REPLAY",review:REVIEW,finding:SEALED,check_count:value.check_count,whole_read_count:value.whole_read_count,whole_read_bytes:value.whole_read_bytes,functions:4394,units:64,external_calls:24330,prior_parent_review_reexecuted:false,prior_source_peer_reexecuted:false,actual_CPython:false,actual_compiler:false,actual_linker:false,actual_native:false,numerical_qualification:false,compatibility_qualification:false};
}
