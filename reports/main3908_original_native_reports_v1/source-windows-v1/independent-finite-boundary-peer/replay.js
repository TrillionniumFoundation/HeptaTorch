async function replayNative3908WindowBoundaryPeer(ready,readBlobRawString){
"use strict";
function need(v,m){if(!v)throw Error("3908 independent peer replay: "+m);}
const U=new Function(ready.complete_utilities.identity.raw)(),UTF8=new Function(ready.complete_utilities.utf8.raw+"\nreturn createStrictUtf8;")()(),Git=new Function("return ("+ready.complete_utilities.git_identity.raw+");")()(UTF8),cache=new Map(),reads=[];
function verify(raw,p,label){need(typeof raw==="string","whole raw "+label);const q=U.identity(raw);need(q.bytes===p.bytes&&q.sha256===p.sha256&&Git.gitBlob(U.utf8(raw))===p.blob_sha,"entire source identity "+label);return raw;}
for(const[name,x]of Object.entries(ready.complete_utilities))verify(x.raw,x.pin,name);
async function read(p,label){if(cache.has(p.blob_sha))return verify(cache.get(p.blob_sha),p,label);const raw=verify(await readBlobRawString(p.blob_sha),p,label);cache.set(p.blob_sha,raw);reads.push({label,...p});return raw;}
const input=JSON.parse(await read(ready.complete_fixed_input,"complete fixed source input")),resolved={complete_utilities:input.complete_utilities};
need(JSON.stringify(input.complete_utilities)===JSON.stringify(ready.complete_utilities),"same whole fixed utility definitions");
for(const key of ["complete_json_types","subject_ready","subject_roster","finite_input","original_archive_manifest","archive_derivation"])resolved[key]={raw:await read(input[key],key),pin:input[key]};
const program=await read(ready.complete_reviewer,"whole independent peer program");
const result=new Function(program+"\nreturn reviewNative3908WindowBoundarySource;")()(resolved),raw=JSON.stringify(result,null,2)+"\n";
need(raw===await read(ready.complete_result,"whole frozen peer result"),"complete independent result byte-for-byte equal");
need(result.status==="PASS_FINITE_SOURCE_BOUNDARIES_ONLY"&&result.checks===803&&result.confirmed_new_production_blockers.length===0,"same finite source-only result");
return {schema:"heptatorch.main3908.original-native-report-window.peer-fresh-replay.v1",status:"PASS_COMPLETE_PEER_SOURCE_REPLAY_ONLY",complete_source_reads:reads,complete_source_read_count:reads.length,complete_source_bytes:reads.reduce((n,x)=>n+x.bytes,0),complete_result:U.identity(raw),complete_result_byte_equal:true,finite_source_checks:result.checks,original85reports_selected_once:true,new_metadata_inventory_inside_original4MiB:true,Python_executed:false,ZIP_gzip_TAR_decoded:false,native_or_Torch_executed:false,author4092_reexecuted:false};
}
