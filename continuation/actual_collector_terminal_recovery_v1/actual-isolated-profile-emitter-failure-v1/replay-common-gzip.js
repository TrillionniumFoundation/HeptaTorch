(async function(IO,H){
const C={"capture":{"path":"continuation/actual_collector_terminal_recovery_v1/activation-v1045/9b576fb707955371b647234eee2fdd2e8955f951/159956958235/capture.json","blob_sha":"7cbf21901c01fd8e05b512a5b2769f36e3662301","bytes":8270,"sha256":"e0effd56c27b633bc20f20f5a4b56d87fe2762cfd837ad8285e78711bc915e57"},"manifest":{"path":"continuation/actual_collector_terminal_recovery_v1/activation-v1045/9b576fb707955371b647234eee2fdd2e8955f951/159956958235/complete-terminal.txt.complete-manifest.json","blob_sha":"38da446c38d0a0d1f3d287a50e49f68bcc5b6f95","bytes":3132,"sha256":"0ed00c308e8bfe8487af806d1bdb025ffa37c0b5748ac9bf1e623cc9556d3b34"},"decoder":{"path":"continuation/actual_collector_terminal_recovery_v1/whole-binary-frame-v1/decode.js","blob_sha":"c68f14a0fbaecd5320ea9d30a325b64d85ce5265","bytes":4185,"sha256":"6f8ed4009b8f6f57a17681369bafbfbbf29a74e8ea6eb9e1950740bef5dd43b8"},"gzip":{"blob_sha":"004596938dc3331a1357e644cb56e78acadb3e8a","bytes":10717,"path":"continuation/installed_profile_isolated_reader_v1/actual-workflow-v1/read_common_profile.js","sha256":"31f87d8ad87cacbaa458e03754d320d323df27479d3a54d965202ea7bc0aa29f"},"finding":{"path":"continuation/actual_collector_terminal_recovery_v1/actual-isolated-profile-emitter-failure-v1/complete-common-gzip-observation.json","blob_sha":"db92e291a616ad624444583c04a8d6c4144d36fa","bytes":6662,"sha256":"272ec88305db18a8908b0d59fc2bc4e46281b185e29264d9f653a16c6a0c8c68"}};
function need(ok,message){if(!ok)throw Error(message);}
function id3(p){return{blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function eq(a,b){return JSON.stringify(a)===JSON.stringify(b);}
async function read(p){const r=await IO.read(p);need(eq(H.identity(r),id3(p)),"complete pinned original");return r;}
const manifest=JSON.parse(await read(C.manifest));let terminal="",offset=0;
for(const p of manifest.parts){need(p.byte_offset===offset,"complete part order");terminal+=await read(p.pin);offset+=p.pin.bytes;}
need(eq(H.identity(terminal),manifest.whole_identity),"entire terminal original");
const decoder=Function((await read(C.decoder))+";return decoderFactory")()(H);
const decoded=decoder.decode(terminal,"OWNED_LEAF"),gzip=decoded.binary.find(x=>x.role==="common-profile-readback-gzip"),alias=decoded.rows.find(x=>x.role==="common-readback-alias");
need(gzip&&alias,"existing complete binary gzip and complete alias");
const G=Function("return "+await read(C.gzip))()(H),whole=G.verifyCommonReadback(alias.raw,gzip.base64);
const observation={schema:"heptatorch.actual-isolated-profile.complete-common-gzip-observation.v1",status:"PASS_COMPLETE_EXISTING_GZIP_AND_ORIGINAL_THREE_IDENTITIES",source_capture:C.capture,gzip_reader:C.gzip,compressed_identity:whole.compressed_identity,original_identity:whole.identity,complete_alias:whole.complete_alias,all_five_complete_identities_bound:true,original_raw_not_reserialized:true,new_log_or_artifact_GET:false,seven_index_only_reports_not_reconstructed:true,numeric_qualification_granted:false,large_decode_window_released:true};
need(JSON.stringify(observation,null,2)+"\n"===await read(C.finding),"complete sealed expansion observation replay");
return{status:"PASS_WHOLE_EXISTING_GZIP_ORIGINAL_REPLAY",compressed:whole.compressed_identity,original:whole.identity,finding:C.finding,whole_original_reconstructed:true,missing_reports_reconstructed:false};
})
