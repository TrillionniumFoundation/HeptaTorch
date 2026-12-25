async function runMainF32Current86ConvEntry(IO,H) {
 const REVIEW={"path":"continuation/main_f32_current86_conv_pair_v1/review_source.js","blob_sha":"ceafd5bf9a05f616d66c50b8eea2b4ced7a2ba1e","bytes":43626,"sha256":"7c79867fc52f11492f0555311746dd2b2f72861ee837d955a81b19dbd10a5c07"},SEALED={"path":"continuation/main_f32_current86_conv_pair_v1/complete-hosted-finding.json","blob_sha":"c68e3881f4b234edf1626898ea67a904620bb009","bytes":189848,"sha256":"8af57e217f64c1e9be0d10dedd330d3a1ab2ab93889c0e0927d78d0e69358761"};
 const code=await IO.read(REVIEW),sealed=await IO.read(SEALED);
 const value=await Function(code)()(IO,H);
 const raw=JSON.stringify(value,null,2)+"\n";
 if(raw!==sealed)throw Error("complete independent Conv-pair source finding differs");
 const got=H.identity(raw);
 if(got.blob_sha!==SEALED.blob_sha||got.bytes!==SEALED.bytes||got.sha256!==SEALED.sha256)throw Error("complete Conv-pair source finding identity differs");
 return {status:"PASS_COMPLETE_ROOT_REPLAY",review:REVIEW,finding:SEALED,check_count:value.check_count,whole_read_count:value.whole_read_count,whole_read_bytes:value.whole_read_bytes,functions:4396,units:64,external_calls:24247,prior_parent_review_reexecuted:false,prior_source_peer_reexecuted:false,actual_CPython:false,actual_compiler:false,actual_linker:false,actual_native:false,numerical_qualification:false,compatibility_qualification:false};
}
return runMainF32Current86ConvEntry;
