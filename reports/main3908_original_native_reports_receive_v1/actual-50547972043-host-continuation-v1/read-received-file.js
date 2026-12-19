async function readNative3908Original85StoredFile(file, ready, readBlobRawString) {
"use strict";
const U=new Function(ready.complete_utilities.identity.raw)(),UTF8=new Function(ready.complete_utilities.utf8.raw+"\nreturn createStrictUtf8;")()(),Git=new Function("return ("+ready.complete_utilities.git_identity.raw+");")()(UTF8);
function need(v,m){if(!v)throw Error("original3908 stored file: "+m);}
for(const x of Object.values(ready.complete_utilities).concat([ready.complete_strict_JSON])){const id=U.identity(x.raw);need(id.bytes===x.pin.bytes&&id.sha256===x.pin.sha256&&Git.gitBlob(U.utf8(x.raw))===x.pin.blob_sha,"complete unchanged utility");}
const parseJSON=new Function(ready.complete_strict_JSON.raw)(),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
async function read(pin){const raw=await readBlobRawString(pin.blob_sha);need(typeof raw==="string","whole remote raw string");const id=U.identity(raw);need(id.bytes===pin.bytes&&id.sha256===pin.sha256&&Git.gitBlob(U.utf8(raw))===pin.blob_sha,"whole immutable bytes/SHA/Git");return raw;}
need(file.complete_remote_readback===true&&file.complete_identity.bytes<=16777216,"one bounded original received file");
const iraw=await read(file.index),q=parseJSON(iraw);need(q.stats.complete_parse&&q.stats.duplicate_keys_rejected,"whole lossless index");
const index=q.value;need(index.schema==="heptatorch.main3908.original85-host.complete-file-index.v1"&&index.path===file.path&&same(index.complete_identity,file.complete_identity)&&same(index.parts,file.parts),"entire indexed original partition");
need(index.complete_UTF8_reconstruction===true&&index.whole_file_captured_before_remote_IO===true&&index.maximum_part_bytes===675000&&index.all_parts_complete_remote_readback===true,"original captured storage contract");
const pieces=[];let end=0;
for(let k=0;k<file.parts.length;k++){const p=file.parts[k];need(p.index===k&&p.start===end&&p.end_exclusive===end+p.bytes&&p.bytes<=675000,"complete ordered bounded ranges");const raw=await read(p),bytes=U.utf8(raw);need(bytes.length===p.bytes&&UTF8.decode(bytes)===raw,"complete strict UTF8 part");pieces.push(raw);end=p.end_exclusive;}
need(file.parts.length>0&&end===file.complete_identity.bytes,"whole exact EOF");const raw=pieces.join("");need(same(U.identity(raw),file.complete_identity),"whole original received file SHA");
return{raw,index,complete_identity:file.complete_identity,complete_remote_readback:true,compressed_streams_redecoded:false,original_archive_downloaded:false,native_or_Torch_executed:false};
}
