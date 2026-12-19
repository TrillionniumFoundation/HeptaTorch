function reviewNative3908ReceivedStorage(files, originalStorage, continuationStorage) {
"use strict";
let checks=0;function need(v,m){if(!v)throw Error("native3908 actual storage: "+m);checks++;}
const all=new Map(originalStorage.concat(continuationStorage).map(x=>[x.path,x]));
if(files.length!==139||new Set(files.map(x=>x.path)).size!==139)throw Error("exact complete139 original file population");
for(const row of files){need(row.complete_remote_readback===true&&row.complete_identity.bytes<=16777216,"bounded complete original file");const x=all.get(row.index.path);need(x&&x.blob_sha===row.index.blob_sha&&x.bytes===row.index.bytes&&x.sha256===row.index.sha256,"complete exact index in immutable storage");let end=0;
for(const p of row.parts){const q=all.get(p.path);need(q&&q.blob_sha===p.blob_sha&&q.bytes===p.bytes&&q.sha256===p.sha256&&p.start===end&&p.end_exclusive===end+p.bytes&&p.bytes<=675000,"whole original ordered raw part");end=p.end_exclusive;}need(end===row.complete_identity.bytes,"complete whole original range EOF");}
return{schema:"heptatorch.main3908.original85-host.actual-storage-binding.v1",status:"PASS_ALL139_COMPLETE_ORIGINAL_FILE_STORAGE_BINDINGS_ONLY",checks,complete_original_files:files.length,original_storage_paths:originalStorage.length,continuation_storage_paths:continuationStorage.length,complete_original_file_bytes:files.reduce((n,x)=>n+x.complete_identity.bytes,0),complete_original_parts:files.reduce((n,x)=>n+x.parts.length,0),compressed_streams_redecoded:false,numerical_qualification:"HOLD"};
}
