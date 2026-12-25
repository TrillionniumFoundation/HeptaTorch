async function runMainF32Current86ClientEntry(IO,H) {
 const REVIEW={"path":"continuation/main_f32_current86_client_union_v1/review_client.js","blob_sha":"25ed474651c3a9bea73a272e07f5dce701e663fd","bytes":14903,"sha256":"1ae224d9b28852a609d43459c837e04a2d40e5c141ffe538383cf2e62f323e97"}, SEALED={"path":"continuation/main_f32_current86_client_union_v1/complete-hosted-finding.json","blob_sha":"be2a1e8df1147489cee8a7f4f9376ada292e88b8","bytes":609358,"sha256":"77bbd9ff6099469f50128b8eaccd3def70e869e28802a00b0567aac77d31b658"};
 const code=await IO.read(REVIEW),sealed=await IO.read(SEALED);
 const value=await Function(code+";return runMainF32Current86PublicClientReview")()(IO,H);
 const raw=JSON.stringify(value,null,2)+"\n";
 if(raw!==sealed)throw Error("complete independent public client composition differs");
 const got=H.identity(raw);
 if(got.blob_sha!==SEALED.blob_sha||got.bytes!==SEALED.bytes||got.sha256!==SEALED.sha256)throw Error("complete public client finding identity differs");
 return {status:"PASS_COMPLETE_ROOT_REPLAY",review:REVIEW,finding:SEALED,check_count:value.check_count,whole_read_count:value.whole_read_count,whole_read_bytes:value.whole_read_bytes,source_public_client_merge_complete:true,actual_CPython:false,actual_compiler:false,actual_linker:false,actual_native:false,numerical_qualification:false,compatibility_qualification:false};
}
