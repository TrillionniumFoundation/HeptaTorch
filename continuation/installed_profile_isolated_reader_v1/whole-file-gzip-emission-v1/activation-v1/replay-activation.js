(async function(IO,H){
const R={"path":"continuation/installed_profile_isolated_reader_v1/whole-file-gzip-emission-v1/activation-v1/review-activation.js","blob_sha":"824b1ca503a854ce5c5fdd9760e8b23d5bc1ab39","bytes":12660,"sha256":"2863138dc7157a96378d383cac09cd044006292a2c9e1682dc22d6b5ac4ab505"},F={"path":"continuation/installed_profile_isolated_reader_v1/whole-file-gzip-emission-v1/activation-v1/activation-findings.json","blob_sha":"737e3f8a1da20d6beaec8aa4c4b09cc030d6c232","bytes":627343,"sha256":"80664fb6497c5828cd70dc47af8917b97a354b0c57c23b715e669f81ac947f7e"};
function need(ok,message){if(!ok)throw Error(message);}
function id3(p){return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
const raw=await IO.read(R);need(JSON.stringify(H.identity(raw))===JSON.stringify(id3(R)),"whole activation reviewer");
const result=await Function("return "+raw)()(IO,H),sealed=await IO.read(F);
need(JSON.stringify(H.identity(sealed))===JSON.stringify(id3(F)),"whole sealed activation finding");
need(JSON.stringify(result,null,2)+"\n"===sealed,"complete activation and component replay equals sealed result");
return{status:"PASS_COMPLETE_ACTIVATION_WIRING_REPLAY",checks:result.checks,component_checks:result.component_replay.checks,whole_files:result.whole_file_count,whole_bytes:result.whole_file_bytes,finding:F,no_ref_or_run:true,no_large_common_expansion:true};
})
